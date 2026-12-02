from copy import deepcopy
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
import json
from uuid import UUID, uuid4

from api.integrations.llm.gateway import LlmError
from api.integrations.llm.models import CriteriaContext, ParsedIntent
from .domain import AssistantError, Conversation, wire_state


LOCAL_TZ = timezone(timedelta(hours=7))


def now_local():
    return datetime.now(LOCAL_TZ)


def require_conversation(repository, owner_id, conversation_id, transaction, *, lock=False):
    value = repository.get(owner_id, conversation_id, transaction, lock=lock)
    if value is None:
        raise AssistantError("CONVERSATION_NOT_FOUND", "Không tìm thấy hội thoại.", 404)
    return value


class AgentService:
    def __init__(self, conversations, requests, uow, parser, context_builder, tools,
                 rate_limiter, photos, criteria_validator, *, proposals=None,
                 clock=now_local, new_id=uuid4):
        self.conversations, self.requests, self.uow = conversations, requests, uow
        self.parser, self.context_builder, self.tools = parser, context_builder, tools
        self.rate_limiter, self.photos = rate_limiter, photos
        self.criteria_validator, self.proposals = criteria_validator, proposals
        self.clock, self.new_id = clock, new_id

    def create_conversation(self, owner_id, request_id, title=None):
        if title is not None and (not isinstance(title, str) or len(title) > 255 or "\x00" in title):
            raise AssistantError("INVALID_INPUT", "Tiêu đề không hợp lệ.", 422)
        operation = {"action_type": "CREATE_CONVERSATION", "targets": [],
                     "parameters": {"title": title}, "proposal": None}
        with self.uow.transaction() as tx:
            record = self.requests.begin(owner_id, request_id, operation, tx)
            if record.result is not None:
                return deepcopy(record.result)
            now = self.clock()
            conversation = Conversation(self.new_id(), owner_id, title, now, now)
            self.conversations.insert(conversation, tx)
            result = conversation.as_dict()
            self.requests.save(replace(record, result=result, http_status=201), tx)
        return result

    def get(self, owner_id, conversation_id, page=1):
        if type(page) is not int or page < 1:
            raise AssistantError("INVALID_INPUT", "Trang phải là số nguyên dương.", 422)
        with self.uow.transaction(read_only=True) as tx:
            c = require_conversation(self.conversations, owner_id, conversation_id, tx)
            available = self.photos.available_ids(owner_id, c.latest_photo_ids, tx)
            return {"conversation": c.as_dict(), "messages": deepcopy(c.messages[(page-1)*30:page*30]),
                    "photoIds": [str(p) for p in c.latest_photo_ids if p in available],
                    "unavailablePhotoIds": [str(p) for p in c.latest_photo_ids if p not in available],
                    "page": page, "pageSize": 30, "hasMore": len(c.messages) > page*30}

    def handle_message(self, owner_id, conversation_id, text, request_id, **options):
        if not isinstance(text, str) or not text.strip() or "\x00" in text:
            raise AssistantError("INVALID_INPUT", "Tin nhắn không được trống.", 422)
        return self._turn(owner_id, conversation_id, request_id, text, options, conditions=False)

    def submit_conditions(self, owner_id, conversation_id, conditions, request_id):
        return self._turn(owner_id, conversation_id, request_id,
                          json.dumps(conditions, ensure_ascii=False, default=str), conditions, conditions=True)

    def _turn(self, owner_id, conversation_id, request_id, text, options, *, conditions):
        # Input captures only caller fields, not mutable conversation state.
        parameters = json.loads(json.dumps({"conversationId": str(conversation_id),
                                           "text": text, **options}, default=str))
        operation = {"action_type": "SUBMIT_CONDITIONS" if conditions else "SEND_MESSAGE",
                     "targets": [], "parameters": parameters, "proposal": None}
        save_error = None
        with self.uow.transaction() as tx:
            record = self.requests.begin(owner_id, request_id, operation, tx)
            c = require_conversation(self.conversations, owner_id, conversation_id, tx, lock=True)
            # Recover earlier unsaved turns before allowing a subsequent request.
            for previous in self.requests.pending_turns(owner_id, conversation_id, tx):
                if not any(m["requestId"] == str(previous.request_id) for m in c.messages):
                    self._append(owner_id, conversation_id, previous.result["turn"], tx)
            c = require_conversation(self.conversations, owner_id, conversation_id, tx, lock=True)
            if record.result is not None:
                return self._visible(owner_id, record.result["turn"]["response"], tx)
            permit = self.rate_limiter.acquire(owner_id)
            try:
                turn = self._process(c, text, request_id, options, conditions, permit, tx)
                self.requests.save(replace(record, result={"turn": turn}, http_status=200), tx)
                try:
                    with self.uow.savepoint(tx):
                        self._append(owner_id, conversation_id, turn, tx)
                except AssistantError as error:
                    if not error.retryable:
                        raise
                    save_error = AssistantError("CONVERSATION_SAVE_FAILED",
                                                "Chưa lưu được lượt; gửi lại cùng requestId.", 503, True)
                response = self._visible(owner_id, turn["response"], tx)
            finally:
                self.rate_limiter.release(permit)
        if save_error:
            raise save_error
        return response

    def _append(self, owner_id, conversation_id, turn, tx):
        self.conversations.append_turn(owner_id, conversation_id, turn, tx)

    def _visible(self, owner_id, reply, tx):
        reply = deepcopy(reply)
        ids = [UUID(p) for p in reply["photoIds"]]
        available = self.photos.available_ids(owner_id, ids, tx)
        reply["photoIds"] = [str(p) for p in ids if p in available]
        reply["unavailablePhotoIds"] = [str(p) for p in ids if p not in available]
        return reply

    def _process(self, c, text, request_id, options, conditions, permit, tx):
        state = c.state.model_copy(deep=True)
        card, proposal, photos, search_status = None, None, [], None
        kind, content = "TEXT", "Yêu cầu nằm ngoài các chức năng đã được cấp phép."
        try:
            if conditions:
                if state.clarificationCount != 2:
                    raise AssistantError("CONDITIONS_NOT_EXPECTED", "Hội thoại chưa chờ thẻ điều kiện.", 409)
                state.clarificationCount = 0
                changes = options.get("criteria") or {}
                intent = ParsedIntent(task=None, criteriaChanges=[], references=[],
                                      missingInfo=state.missingInfo, outOfScope=False,
                                      albumName=options.get("albumName"))
            else:
                intent = self.parser.parse(self.context_builder.build(state, text, c.messages))
                if not isinstance(intent, ParsedIntent):
                    raise LlmError("LLM_INVALID_RESPONSE", "Ý định không hợp lệ.")
                changes = {change.field: change.value for change in intent.criteriaChanges}
            if intent.outOfScope:
                # No tool call and no changes interpreted as a business task.
                content = "Tôi chỉ hỗ trợ tìm và quản lý ảnh, album của bạn."
            else:
                if intent.task is not None and intent.task != state.currentTask:
                    referenced = (state.selectedPhotoIds or state.focusPhotoIds) if intent.references else []
                    if self.proposals:
                        self.proposals.supersede(c.owner_id, c.conversation_id, tx)
                    state.currentTask = intent.task
                    state.pendingProposalId = None
                    state.clarificationCount = 0
                    state.focusPhotoIds = []
                    state.selectedPhotoIds = []
                    state.selectedAlbumId = None
                    if intent.task == "CREATE_ALBUM":
                        state.focusPhotoIds = list(referenced)
                criteria = state.criteria.model_dump() if state.criteria else CriteriaContext().model_dump()
                criteria.update(changes)
                field_errors = self._criteria_errors(criteria)
                if not field_errors:
                    state.criteria = CriteriaContext.model_validate(criteria)
                self._selections(c.owner_id, state, options, tx)
                missing = list(intent.missingInfo)
                self._resolve(state, intent, missing)
                if state.currentTask == "CREATE_ALBUM" and not intent.albumName and not state.pendingProposalId:
                    missing.append("NEW_NAME")
                if state.currentTask in {"SEARCH", "CREATE_ALBUM"} and not self._has_criteria(criteria):
                    if not (state.currentTask == "CREATE_ALBUM" and (state.selectedPhotoIds or state.focusPhotoIds)):
                        missing.append("DESCRIPTION")
                if state.currentTask == "NONE":
                    missing.append("DESCRIPTION")
                missing = self._remaining(state, intent, missing, criteria)
                state.missingInfo = list(dict.fromkeys(missing))
                if field_errors or state.missingInfo:
                    kind = "CLARIFICATION"
                    if conditions or state.clarificationCount >= 2:
                        state.clarificationCount = 2
                        card = {"criteria": criteria, "missingInfo": state.missingInfo,
                                "fieldErrors": field_errors}
                        content = "Bổ sung điều kiện trên thẻ để tiếp tục."
                    else:
                        state.clarificationCount += 1
                        content = "Cần bổ sung: " + ", ".join(state.missingInfo) + ". Điều kiện đã giữ: " + json.dumps(criteria, ensure_ascii=False)
                elif state.currentTask == "SEARCH":
                    result = self.tools.invoke("search", c.owner_id, {"criteria": criteria}, permit=permit)
                    photos = list(result.photo_ids)
                    self.photos.require_available(c.owner_id, photos, tx)
                    state.focusPhotoIds = photos
                    state.clarificationCount = 0
                    search_status = result.status
                    kind = "SEARCH_RESULT" if result.status != "FAILED" else "ERROR"
                    content = {"COMPLETE": f"Tìm thấy {len(photos)} ảnh.", "EMPTY": "Không có ảnh phù hợp.",
                               "PARTIAL": "Kết quả chưa đầy đủ: " + ", ".join(result.incomplete_sources),
                               "FAILED": "Tìm kiếm thất bại; chưa có kết quả hợp lệ."}[result.status]
                elif self.proposals and state.currentTask in {"CREATE_ALBUM", "CREATE_EMPTY_ALBUM", "ADD_PHOTOS", "REMOVE_PHOTOS"}:
                    proposal, photos = self.proposals.prepare(c.owner_id, c, state, intent,
                                                             options.get("acceptPartialResults", False), permit, tx)
                    state.pendingProposalId = UUID(proposal["proposalId"])
                    state.focusPhotoIds = list(photos)
                    kind, content = "PROPOSAL", "Kiểm tra đề xuất và xác nhận trước khi thực hiện."
                else:
                    kind, content = "ERROR", "Chức năng này chưa được nối qua cổng nghiệp vụ."
        except LlmError as error:
            state = c.state.model_copy(deep=True)
            kind, content = "ERROR", f"{error.code}: {error.message}"
        except AssistantError as error:
            # A failed interpretation/tool does not erase the last committed state.
            state = c.state.model_copy(deep=True)
            kind, content = "ERROR", f"{error.code}: {error.message}"
        now = self.clock().isoformat()
        sequence = len(c.messages) + 1
        user = {"messageId": str(self.new_id()), "role": "user", "kind": "TEXT", "content": text,
                "requestId": str(request_id), "sequenceNo": sequence, "createdAt": now, "proposalSnapshot": None}
        snapshot = None
        if proposal:
            snapshot = {"proposalId": proposal["proposalId"], "version": proposal["version"],
                        "actionType": proposal["actionType"],
                        "parameters": {"albumName": proposal["albumName"],
                                       "basedOnPartialSearch": proposal["basedOnPartialSearch"]},
                        "targets": [{"targetType": "photo", "targetIdHistory": str(p)} for p in photos],
                        "expiresAt": proposal["expiresAt"]}
        reply = {"messageId": str(self.new_id()), "role": "assistant", "kind": kind, "content": content,
                 "requestId": str(request_id), "sequenceNo": sequence+1, "createdAt": now,
                 "proposalSnapshot": snapshot}
        response = {"requestId": str(request_id), "conversationId": str(c.conversation_id),
                    "stateVersion": c.state_version+1, "reply": reply, "state": wire_state(state),
                    "photoIds": [str(p) for p in photos], "unavailablePhotoIds": [],
                    "proposal": proposal, "conditionCard": card, "searchStatus": search_status}
        return {"conversationId": str(c.conversation_id), "expectedStateVersion": c.state_version,
                "userMessage": user, "response": response}

    def _selections(self, owner, state, options, tx):
        if "selectedPhotoIds" in options:
            ids = [UUID(str(p)) for p in options["selectedPhotoIds"]]
            if len(ids) != len(set(ids)) or len(ids) > 100:
                raise AssistantError("INVALID_PHOTO_SELECTION", "Danh sách ảnh không hợp lệ.", 422)
            self.photos.require_available(owner, ids, tx)
            state.selectedPhotoIds = ids
        if "selectedAlbumId" in options:
            # Album reference is checked by ProposalPort before any write proposal.
            value = options["selectedAlbumId"]
            state.selectedAlbumId = UUID(str(value)) if value is not None else None

    @staticmethod
    def _resolve(state, intent, missing):
        candidates = state.selectedPhotoIds or state.focusPhotoIds
        selected = []
        for reference in intent.references:
            if reference.kind == "PHOTO_POSITION":
                if reference.position > len(candidates):
                    missing.append("PHOTOS")
                    state.selectedPhotoIds = []
                    state.focusPhotoIds = []
                else:
                    selected.append(candidates[reference.position-1])
            elif reference.kind == "ALBUM_NAME" and state.selectedAlbumId is None:
                missing.append("ALBUM")
            elif reference.kind in {"FOCUS_PHOTOS", "SELECTED_PHOTOS"} and not candidates:
                missing.append("PHOTOS")
        if selected:
            state.selectedPhotoIds = list(dict.fromkeys(selected))

    @staticmethod
    def _has_criteria(criteria):
        return any(isinstance(criteria.get(k), str) and criteria[k].strip()
                   for k in ("contentText", "ocrKeyword", "dateFrom", "dateTo", "provinceCode"))

    @staticmethod
    def _remaining(state, intent, missing, criteria):
        satisfied = {"DESCRIPTION": AgentService._has_criteria(criteria),
                     "TIME": bool(criteria.get("dateFrom") or criteria.get("dateTo")),
                     "LOCATION": bool(criteria.get("provinceCode")), "NEW_NAME": bool(intent.albumName),
                     "PHOTOS": bool(state.selectedPhotoIds or state.focusPhotoIds),
                     "ALBUM": state.selectedAlbumId is not None}
        return [key for key in missing if not satisfied[key]]

    def _criteria_errors(self, criteria):
        try:
            CriteriaContext.model_validate(criteria)
            for field in ("dateFrom", "dateTo"):
                if criteria.get(field) and date.fromisoformat(criteria[field]).isoformat() != criteria[field]:
                    raise ValueError("Invalid date")
            if criteria.get("dateFrom") and criteria.get("dateTo") and criteria["dateFrom"] > criteria["dateTo"]:
                raise ValueError("Invalid range")
            self.criteria_validator.validate(criteria)
        except (ValueError, AssistantError):
            return {"criteria": "Điều kiện hoặc khoảng ngày không hợp lệ."}
        return {}
