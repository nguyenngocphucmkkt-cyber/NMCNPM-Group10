"""U018 orchestration; request/album/item progress commits survive later failures."""
from copy import deepcopy
from dataclasses import replace
from datetime import timedelta
from uuid import UUID, uuid4

import psycopg

from api.albums.domain import normalize_name, validate_name
from .domain import AssistantError, wire_state
from .proposals import CreateAlbumProposal, selection
from .service import now_local, require_conversation


def interrupted(error):
    """Lỗi tạm thời ghi vào tiến độ khi một đơn vị thực thi dừng ngoài dự kiến."""
    if isinstance(error, AssistantError) and error.retryable:
        return error
    return AssistantError("EXECUTION_INTERRUPTED",
                          "Thực hiện bị gián đoạn; thử lại phần chưa xong bằng mã yêu cầu gốc.", 503, True)


class ProposalService:
    def __init__(self, repository, conversations, requests, uow, albums, photos, tools,
                 *, clock=now_local, new_id=uuid4, ttl_minutes=30):
        if ttl_minutes != 30:
            raise ValueError("Proposal TTL must follow the initial 30 minute design")
        self.repository, self.conversations, self.requests = repository, conversations, requests
        self.uow, self.albums, self.photos, self.tools = uow, albums, photos, tools
        self.clock, self.new_id, self.ttl = clock, new_id, timedelta(minutes=ttl_minutes)

    def _get(self, owner, proposal_id, tx, *, lock=False):
        p = self.repository.get(owner, proposal_id, tx, lock=lock)
        if p is None:
            raise AssistantError("PROPOSAL_NOT_FOUND", "Không tìm thấy đề xuất.", 404)
        return p

    def get(self, owner, proposal_id):
        with self.uow.transaction(read_only=True) as tx:
            p = self._get(owner, proposal_id, tx)
            value = p.as_dict()
            if p.status == "PENDING" and self.clock() >= p.expires_at:
                value["status"] = "EXPIRED"
            return value

    def album_available(self, owner, album_id, tx):
        """Album còn tồn tại và thuộc owner (dùng trước khi coi selectedAlbumId là đã chọn)."""
        return self.albums.repository.get(owner, album_id, tx) is not None

    def current_pending(self, owner, proposal_id, tx):
        """Đề xuất còn PENDING và còn hạn, ngược lại None; bản quá hạn được ghi EXPIRED."""
        if proposal_id is None:
            return None
        p = self.repository.get(owner, proposal_id, tx, lock=True)
        if p is None or p.status != "PENDING":
            return None
        if self.clock() >= p.expires_at:
            p.status, p.updated_at = "EXPIRED", self.clock()
            self.repository.put(p, tx)
            return None
        return p

    def supersede(self, owner, conversation_id, tx):
        for p in self.repository.pending(owner, conversation_id, tx):
            p.status, p.updated_at = "EXPIRED", self.clock()
            self.repository.put(p, tx)

    def cancel_pending(self, owner, conversation_id, tx):
        for proposal in self.repository.pending(owner, conversation_id, tx):
            proposal.status, proposal.updated_at = "CANCELLED", self.clock()
            self.repository.put(proposal, tx)

    def prepare(self, owner, conversation, state, intent, accept_partial, permit, tx, *, focus_status=None):
        if state.currentTask != "CREATE_ALBUM":
            raise AssistantError("ACTION_NOT_SUPPORTED", "Loại đề xuất chưa được nối.", 422)
        # Đề xuất hết hạn/không còn chờ được coi như không có: lập đề xuất mới.
        previous = self.current_pending(owner, state.pendingProposalId, tx)
        name = intent.albumName or (previous.album_name if previous else None)
        if not name:
            raise AssistantError("ALBUM_NAME_REQUIRED", "Cần tên album trước khi lập đề xuất.", 422)
        name = self.albums.validate_proposal_name(owner, name, tx)
        ids = state.selectedPhotoIds or state.focusPhotoIds
        partial = previous.based_on_partial_search if previous else False
        if not ids:
            result = self.tools.invoke("search", owner, {"criteria": state.criteria.model_dump()}, permit=permit)
            if result.status == "FAILED":
                raise AssistantError("SEARCH_FAILED", "Chưa có kết quả tìm hợp lệ.", 503, True)
            ids, partial = result.photo_ids, result.status == "PARTIAL"
        elif not previous:
            # Trạng thái tìm của focus được lưu bền trên hội thoại, giữ qua các lượt hỏi lại.
            partial = focus_status == "PARTIAL"
        if partial and not accept_partial:
            raise AssistantError("PARTIAL_RESULTS_CONSENT_REQUIRED", "Cần đồng ý dùng kết quả chưa đầy đủ.", 409)
        ids = selection(ids)
        self.photos.require_available(owner, ids, tx)
        if previous:
            previous.edit(name, ids, self.clock(), self.ttl)
            p = previous
        else:
            self.supersede(owner, conversation.conversation_id, tx)
            now = self.clock()
            p = CreateAlbumProposal(self.new_id(), owner, conversation.conversation_id, name,
                                    ids, now, now, now+self.ttl, based_on_partial_search=partial)
        self.repository.put(p, tx)
        return p.as_dict(), list(ids)

    def _lock_conversation(self, p, tx):
        if p.conversation_id is None:
            raise AssistantError("CONVERSATION_NOT_FOUND", "Hội thoại không còn tồn tại.", 404)
        c = require_conversation(self.conversations, p.owner_id, p.conversation_id, tx, lock=True, message_limit=10)
        for record in self.requests.pending_turns(p.owner_id, p.conversation_id, tx):
            if not any(m["requestId"] == str(record.request_id) for m in c.messages):
                self.conversations.append_turn(p.owner_id, p.conversation_id, record.result["turn"], tx)
        return require_conversation(self.conversations, p.owner_id, p.conversation_id, tx, lock=True, message_limit=10)

    def _sync_state(self, p, tx, *, clear=False):
        c = self._lock_conversation(p, tx)
        c.state.pendingProposalId = None if clear else p.proposal_id
        c.memory.album_name = None if clear else p.album_name
        if not clear:
            c.state.focusPhotoIds = list(p.photo_ids)
            c.state.selectedPhotoIds = []
            c.focus_search_status = "PARTIAL" if p.based_on_partial_search else None
        c.updated_at = self.clock()
        self.conversations.update_state(c, tx)

    def edit(self, owner, proposal_id, expected_version, request_id, *, album_name=None, photo_ids=None):
        if album_name is None and photo_ids is None:
            raise AssistantError("INVALID_INPUT", "Cần tên hoặc danh sách ảnh mới.", 422)
        changes = {}
        if album_name is not None:
            changes["albumName"] = normalize_name(album_name)
        if photo_ids is not None:
            changes["photoIds"] = [str(p) for p in photo_ids]
        return self._change(owner, proposal_id, expected_version, request_id, changes, cancel=False)

    def cancel(self, owner, proposal_id, expected_version, request_id):
        return self._change(owner, proposal_id, expected_version, request_id, {}, cancel=True)

    def _change(self, owner, proposal_id, version, request_id, changes, *, cancel):
        operation = {"action_type": "CANCEL_PROPOSAL" if cancel else "EDIT_PROPOSAL", "targets": [],
                     "parameters": {"proposalId": str(proposal_id), "expectedVersion": version, **changes},
                     "proposal": None}
        with self.uow.transaction() as tx:
            record = self.requests.begin(owner, request_id, operation, tx)
            p = self._get(owner, proposal_id, tx)
            self._lock_conversation(p, tx)
            p = self._get(owner, proposal_id, tx, lock=True)
            if record.result is not None:
                return deepcopy(record.result)
            p.check_pending(version, self.clock())
            if cancel:
                p.status, p.updated_at = "CANCELLED", self.clock()
            else:
                name = changes.get("albumName", p.album_name)
                self.albums.validate_proposal_name(owner, name, tx)
                ids = selection(changes.get("photoIds", p.photo_ids))
                self.photos.require_available(owner, ids, tx)
                p.edit(name, ids, self.clock(), self.ttl)
            self.repository.put(p, tx)
            self._sync_state(p, tx, clear=cancel)
            result = p.as_dict()
            self.requests.save(replace(record, result=result, http_status=200), tx)
        return result

    @staticmethod
    def _match_confirm(record, proposal_id, version):
        operation = record.operation_input
        p = operation.get("proposal")
        if operation["action_type"] in {"CONFIRM_ALIAS", "CONFIRM_REVIEW"}:
            p = operation["parameters"]["confirmedProposal"]
        if p != {"id": str(proposal_id), "version": version}:
            raise AssistantError("IDEMPOTENCY_CONFLICT", "requestId đã dùng cho đầu vào khác.", 409)

    def confirm(self, owner, proposal_id, version, request_id):
        review_error = None
        # This lock spans commits. DB unique(owner, proposal, version) is still required.
        with self.requests.proposal_lock(owner, proposal_id, version):
            with self.uow.transaction() as tx:
                existing = self.requests.get(owner, request_id, tx)
                if existing:
                    self._match_confirm(existing, proposal_id, version)
                    stored = (existing.result or {}).get("error")
                    if stored:
                        # Phát lại đúng câu trả lời "cần duyệt lại" đã trả cho requestId này.
                        raise AssistantError(stored["code"], stored["message"], existing.http_status,
                                             stored["retryable"])
                    return self._read_result(owner, request_id, tx)
                p = self._get(owner, proposal_id, tx)
                official = self.requests.find_proposal(owner, proposal_id, version, tx)
                if official:
                    # Persist an alias without a proposal FK, retaining requestId conflict protection.
                    alias_input = {"action_type": "CONFIRM_ALIAS", "targets": [], "proposal": None,
                                   "parameters": {"confirmedProposal": {"id": str(proposal_id), "version": version},
                                                  "officialRequestId": str(official.request_id)}}
                    alias = self.requests.begin(owner, request_id, alias_input, tx)
                    self.requests.save(replace(alias, result={"officialRequestId": str(official.request_id)}, http_status=200), tx)
                    return self._read_result(owner, official.request_id, tx)
                self._lock_conversation(p, tx)
                p = self._get(owner, proposal_id, tx, lock=True)
                p.check_pending(version, self.clock())
                self.albums.validate_proposal_name(owner, p.album_name, tx)
                available = self.photos.available_ids(owner, p.photo_ids, tx)
                if len(available) != len(p.photo_ids):
                    remaining = [p_id for p_id in p.photo_ids if p_id in available]
                    if remaining:
                        p.edit(p.album_name, remaining, self.clock(), self.ttl)
                        self.repository.put(p, tx)
                        self._sync_state(p, tx)
                        review_error = AssistantError("PROPOSAL_REVIEW_REQUIRED",
                                                      "Ảnh không còn khả dụng; hãy duyệt lại phạm vi.", 409)
                    else:
                        review_error = AssistantError("EMPTY_SELECTION",
                                                      "Ảnh không còn khả dụng; hãy chọn lại ảnh.", 400)
                    # Lưu câu trả lời theo requestId (không chiếm khóa proposal/version chính thức).
                    review_input = {"action_type": "CONFIRM_REVIEW", "targets": [], "proposal": None,
                                    "parameters": {"confirmedProposal": {"id": str(proposal_id), "version": version}}}
                    record = self.requests.begin(owner, request_id, review_input, tx)
                    self.requests.save(replace(record, result={"error": review_error.as_dict()},
                                               http_status=review_error.status), tx)
                else:
                    record = self.requests.begin(owner, request_id, p.operation(), tx)
                    execution = {"requestId": str(request_id), "status": "RUNNING", "resultRef": None,
                                 "items": [{"position": i, "targetType": "photo", "targetId": str(p_id),
                                            "status": "PENDING", "error": None, "canRetry": True}
                                           for i, p_id in enumerate(p.photo_ids, 1)], "error": None}
                    self.requests.save(replace(record, result={"execution": execution, "turn": None}, http_status=200), tx)
                    self.requests.bind_proposal(record, tx)
                    p.status, p.updated_at = "RUNNING", self.clock()
                    self.repository.put(p, tx)
            if review_error:
                raise review_error
            self._execute(owner, request_id)
            return self.get_result(owner, request_id)

    def _record(self, owner, request_id, tx):
        record = self.requests.get(owner, request_id, tx)
        if record and record.operation_input.get("action_type") == "CONFIRM_ALIAS" and record.result:
            # Mã xác nhận thứ hai luôn phân giải về yêu cầu chính thức (INTEGRATION.md, handoff §4).
            record = self.requests.get(owner, UUID(record.result["officialRequestId"]), tx)
        if not record or not record.result or "execution" not in record.result:
            raise AssistantError("REQUEST_NOT_FOUND", "Không tìm thấy yêu cầu thực hiện.", 404)
        return record

    def _read_result(self, owner, request_id, tx):
        record = self._record(owner, request_id, tx)
        self._append_result(record, tx)
        return deepcopy(record.result["execution"])

    def get_result(self, owner, request_id):
        with self.uow.transaction() as tx:
            return self._read_result(owner, request_id, tx)

    def retry_incomplete(self, owner, request_id):
        with self.uow.transaction(read_only=True) as tx:
            original = self._record(owner, request_id, tx)
            official_id, p_ref = original.request_id, original.operation_input["proposal"]
        with self.requests.proposal_lock(owner, UUID(p_ref["id"]), p_ref["version"]):
            with self.uow.transaction() as tx:
                record = self._record(owner, official_id, tx)
                result = record.result["execution"]
                if result["status"] == "SUCCEEDED":
                    # Gửi lại retry sau khi đã xong: trả kết quả đã lưu, không chạy lại.
                    return self._read_result(owner, official_id, tx)
                can_retry = any(item["canRetry"] for item in result["items"]) or bool(
                    result["error"] and result["error"]["retryable"])
                # Đang giữ khóa execution nên RUNNING còn lại là lần chạy đã dừng giữa chừng.
                stale = result["status"] == "RUNNING"
                if not stale and (result["status"] not in {"PARTIAL", "FAILED"} or not can_retry):
                    raise AssistantError("NOT_RESUMABLE", "Yêu cầu không có phần được phép thử lại.", 409)
                if result["resultRef"] and not self.album_available(owner, UUID(result["resultRef"]), tx):
                    raise AssistantError("CONFIRMED_SCOPE_CHANGED", "Album kết quả không còn khả dụng; cần duyệt lại.", 409)
                result["status"], result["error"] = "RUNNING", None
                self._persist(record, tx)
            self._execute(owner, official_id)
            return self.get_result(owner, official_id)

    def _persist(self, record, tx):
        self.requests.update_execution(record, tx)
        ref = record.operation_input["proposal"]
        p = self._get(record.owner_id, UUID(ref["id"]), tx, lock=True)
        p.status, p.updated_at = record.result["execution"]["status"], self.clock()
        self.repository.put(p, tx)

    def _unit(self, work, on_error):
        """Một đơn vị thực thi trong một giao dịch.

        Lỗi bất kỳ thoát ra (kể cả khi ghi tiến độ lỗi) được ghi lại bằng giao dịch mới
        với lỗi tạm thời, để yêu cầu không kẹt RUNNING. Nếu cả bước ghi này lỗi, bản
        RUNNING còn lại được retry tiếp tục sau khi khóa execution được nhả.
        """
        try:
            with self.uow.transaction() as tx:
                return work(tx)
        except Exception as error:
            failure = interrupted(error)
        try:
            with self.uow.transaction() as tx:
                return on_error(tx, failure)
        except Exception:
            raise interrupted(None) from None

    def _execute(self, owner, request_id):
        # The caller owns the proposal execution lock until the final result commit.
        started = self._unit(lambda tx: self._start_album(owner, request_id, tx),
                             lambda tx, error: self._album_failed(owner, request_id, tx, error))
        if not started:
            return
        with self.uow.transaction(read_only=True) as tx:
            count = len(self._record(owner, request_id, tx).result["execution"]["items"])
        for index in range(count):
            self._unit(lambda tx: self._add_item(owner, request_id, index, tx),
                       lambda tx, error: self._item_failed(owner, request_id, index, tx, error))
        self._unit(lambda tx: self._finish(owner, request_id, tx),
                   lambda tx, error: self._finish_failed(owner, request_id, tx, error))

    def _start_album(self, owner, request_id, tx):
        record = self._record(owner, request_id, tx)
        result = record.result["execution"]
        if result["resultRef"] is not None:
            return True
        try:
            with self.uow.savepoint(tx):
                album_id = self.albums.start_confirmed_album(owner, record.operation_input["parameters"]["album_name"], tx)
                result["resultRef"] = str(album_id)
                self._persist(record, tx)
            return True
        except (AssistantError, psycopg.Error) as error:
            if isinstance(error, psycopg.Error):
                error = AssistantError("ALBUM_STORAGE_ERROR", "Không thể ghi album.", 503, True)
            # Savepoint rolled back both album and its resultRef/progress write.
            return self._album_failed(owner, request_id, tx, error)

    def _album_failed(self, owner, request_id, tx, error):
        record = self._record(owner, request_id, tx)
        execution = record.result["execution"]
        if execution["resultRef"] is not None:
            return True  # Album đã commit ở lần trước; tiếp tục các mục.
        execution["status"], execution["error"] = "FAILED", error.as_dict()
        if not error.retryable:
            for item in execution["items"]:
                item["canRetry"] = False
        self._conclude(record, tx)
        return False

    def _add_item(self, owner, request_id, index, tx):
        record = self._record(owner, request_id, tx)
        result = record.result["execution"]
        item = result["items"][index]
        if not item["canRetry"]:
            return
        try:
            with self.uow.savepoint(tx):
                self.albums.add_confirmed_photo(owner, UUID(result["resultRef"]), UUID(item["targetId"]), tx)
                item.update(status="SUCCEEDED", error=None, canRetry=False)
                self._persist(record, tx)
        except (AssistantError, psycopg.Error) as error:
            if isinstance(error, psycopg.Error):
                error = AssistantError("ALBUM_STORAGE_ERROR", "Không thể ghi liên kết ảnh.", 503, True)
            self._item_failed(owner, request_id, index, tx, error)

    def _item_failed(self, owner, request_id, index, tx, error):
        record = self._record(owner, request_id, tx)
        item = record.result["execution"]["items"][index]
        if item["status"] in {"SUCCEEDED", "UNAVAILABLE"}:
            return  # Mục đã hoàn tất là bất biến.
        item.update(status="UNAVAILABLE" if error.code == "PHOTO_UNAVAILABLE" else "FAILED",
                    error=error.as_dict(), canRetry=error.retryable)
        self._persist(record, tx)

    def _finish(self, owner, request_id, tx):
        record = self._record(owner, request_id, tx)
        result = record.result["execution"]
        result["status"] = "SUCCEEDED" if all(i["status"] == "SUCCEEDED" for i in result["items"]) else "PARTIAL"
        self._conclude(record, tx)

    def _finish_failed(self, owner, request_id, tx, error):
        # Chưa ghi được kết quả cuối: album đã có nên báo PARTIAL kèm lỗi tạm thời;
        # retry chỉ hoàn tất phần còn lại trên cùng resultRef, không tạo album mới.
        record = self._record(owner, request_id, tx)
        result = record.result["execution"]
        result["status"], result["error"] = "PARTIAL", error.as_dict()
        self._persist(record, tx)

    def _conclude(self, record, tx):
        """Ghi trạng thái cuối; lỗi lưu hội thoại không làm hỏng tiến độ nghiệp vụ."""
        turn = record.result.get("turn")
        try:
            with self.uow.savepoint(tx):
                self._buffer_result_turn(record, tx)
        except (AssistantError, psycopg.Error):
            record.result["turn"] = turn
        self._persist(record, tx)
        self._append_result(record, tx)

    def _buffer_result_turn(self, record, tx):
        # Keep an earlier response immutable on retry; live progress is read via request status.
        if record.result.get("turn"):
            return
        p = self._get(record.owner_id, UUID(record.operation_input["proposal"]["id"]), tx)
        c = self.conversations.get(record.owner_id, p.conversation_id, tx, lock=True) if p.conversation_id else None
        if not c:
            return  # A deleted conversation must never be recreated by an execution.
        for previous in self.requests.pending_turns(record.owner_id, p.conversation_id, tx):
            if not any(m["requestId"] == str(previous.request_id) for m in c.messages):
                self.conversations.append_turn(record.owner_id, p.conversation_id, previous.result["turn"], tx)
        c = self.conversations.get(record.owner_id, p.conversation_id, tx, lock=True)
        state = c.state.model_copy(deep=True)
        if state.pendingProposalId == p.proposal_id:
            state.pendingProposalId = None
        now, rid, sequence = self.clock().isoformat(), str(record.request_id), len(c.messages)+1
        result = record.result["execution"]
        content = f'{result["status"]}: {sum(i["status"] == "SUCCEEDED" for i in result["items"])} ảnh; album {result["resultRef"]}.'
        user = {"messageId": str(self.new_id()), "role": "user", "kind": "TEXT", "content": "Xác nhận đề xuất.",
                "requestId": rid, "sequenceNo": sequence, "createdAt": now, "proposalSnapshot": None}
        reply = {**user, "messageId": str(self.new_id()), "role": "assistant", "kind": "EXECUTION_RESULT",
                 "content": content, "sequenceNo": sequence+1}
        response = {"requestId": rid, "conversationId": str(c.conversation_id), "stateVersion": c.state_version+1,
                    "reply": reply, "state": wire_state(state), "photoIds": [], "unavailablePhotoIds": [],
                    "proposal": None, "conditionCard": None, "searchStatus": None}
        record.result["turn"] = {"conversationId": str(c.conversation_id), "expectedStateVersion": c.state_version,
                                 "userMessage": user, "response": response,
                                 "internal": {"focusSearchStatus": c.focus_search_status,
                                              "awaitingConditions": False}}

    def _append_result(self, record, tx):
        turn = record.result.get("turn")
        if not turn:
            return
        conversation_id = UUID(turn["conversationId"])
        try:
            with self.uow.savepoint(tx):
                if self.conversations.get(record.owner_id, conversation_id, tx, lock=True) is not None:
                    self.conversations.append_turn(record.owner_id, conversation_id, turn, tx)
        except (AssistantError, psycopg.Error):
            # Lượt đã nằm trong result.turn; lượt sau lưu bù, không chạy lại nghiệp vụ.
            return
