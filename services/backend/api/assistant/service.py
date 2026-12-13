from copy import deepcopy
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
import json
import re
from hashlib import sha256
from uuid import UUID, uuid4

from api.integrations.llm.gateway import LlmError
from api.integrations.llm.models import CriteriaContext, ParsedIntent
from .domain import AssistantError, Conversation, wire_state
from .capabilities import SUPPORTED_TASKS, unsupported_message
from .runtime import check_deadline, consume, emit, span, turn_scope
from .ports import SearchResult
from .language import can_clear, control_action, fold, starts_new_search, wants_history
from .presentation import clarification, criteria_summary, suggestions


LOCAL_TZ = timezone(timedelta(hours=7))

# Trường thẻ bổ sung nhận theo tác vụ hiện tại (T2 §3.3.9 applyConditions);
# acceptPartialResults là đồng ý của người dùng, không phải điều kiện.
CONDITION_FIELDS = {
    "NONE": {"criteria"}, "SEARCH": {"criteria"},
    "CREATE_ALBUM": {"criteria", "albumName", "selectedPhotoIds"},
    "CREATE_EMPTY_ALBUM": {"albumName"},
    "RENAME": {"albumName", "selectedPhotoIds", "selectedAlbumId"},
    "ADD_PHOTOS": {"criteria", "selectedPhotoIds", "selectedAlbumId"},
    "REMOVE_PHOTOS": {"selectedPhotoIds", "selectedAlbumId"},
    "DELETE": {"selectedPhotoIds", "selectedAlbumId"},
    "GET_INFO": {"selectedPhotoIds", "selectedAlbumId"},
}


# Thông tin không hỏi lại theo tác vụ: tạo album mới không chọn album có sẵn, tìm ảnh không
# cần tên album. Tránh thẻ bổ sung đòi cùng lúc "Chọn album" và "Tên album".
NOT_ASKED = {
    "NONE": {"NEW_NAME", "ALBUM", "PHOTOS"}, "SEARCH": {"NEW_NAME", "ALBUM", "PHOTOS"},
    "CREATE_ALBUM": {"ALBUM"},
    "CREATE_EMPTY_ALBUM": {"ALBUM", "PHOTOS", "DESCRIPTION", "TIME", "LOCATION"},
}

# Câu của người dùng là căn cứ cuối cùng khi LLM phân loại lệch (kết quả LLM không ổn định).
_CREATE_ALBUM = re.compile(r"\bt[ạa]o\s+(?:(?:một|mot|1)\s+)?album\b|\balbum\s+m[ớo]i\b", re.IGNORECASE)
_PHOTO_REFERENCE = re.compile(
    r"\b(?:các|cac|những|nhung|mấy|may)\s+[ảa]nh\b|\b[ảa]nh\s+(?:này|nay|đó|do|vừa|vua|trên|tren)\b"
    r"|\bv[ừu]a\s+t[ìi]m\b", re.IGNORECASE)
_REMOVE_CRITERION = re.compile(
    r"\b(?:bỏ|bo|xóa|xoá|xoa|không cần|khong can|không lọc|khong loc|bất kỳ|bat ky|tất cả|tat ca)\b",
    re.IGNORECASE)


_PHOTO_QUERY = re.compile(
    r"^(?:tìm|tìm kiếm|cho (?:tôi|mình|tui) xem)\s+(?:(?:những|các|mấy)\s+)?"
    r"(?:tấm|ảnh|hình)(?:\s+(?:ảnh|hình))?\s+(.+?)[?.!]*$", re.IGNORECASE,
)
_CONTEXTUAL = re.compile(
    r"\b(?:hôm đó|hôm qua|hôm nay|năm|tháng|ngày|vừa rồi|ảnh này|ảnh đó|chụp ở|chụp tại|"
    r"chỉ giữ|chỉ lấy|gần đây|tuần|lúc đó|như trên|vừa nói|ở đó)\b", re.IGNORECASE,
)


def complete_search_description(data, text):
    """Recover a literal subject only when the parsed search lost every condition."""
    if data["task"] != "SEARCH" or data["criteriaChanges"] or data["references"] or starts_new_search(text):
        return
    match = _PHOTO_QUERY.fullmatch(text.strip())
    if not match or _CONTEXTUAL.search(match[1]):
        return
    subject = match[1].strip()
    lettering = re.fullmatch(r"(?:có|ghi|chứa) chữ\s+(.+)", subject, re.IGNORECASE)
    if lettering:
        field, value = "ocrKeyword", lettering[1].strip(' “”…"')
    else:
        field, value = "contentText", subject
    if value:
        data["criteriaChanges"] = [{"field": field, "value": value}]
        data["missingInfo"] = [item for item in data["missingInfo"] if item != "DESCRIPTION"]


def normalize_intent(intent, text, state):
    """Sửa các lỗi phân loại đã gặp khi chạy với LLM thật, dựa trên chính câu người dùng.

    - "tạo album X" luôn là tạo album mới tên X, không phải thêm ảnh vào album có sẵn X.
    - Với tác vụ tạo album, ALBUM_NAME là tên album mới; "các ảnh này" trỏ tới ảnh vừa tìm/chọn.
    - LLM chỉ được xóa điều kiện (giá trị null) khi người dùng nói rõ muốn bỏ điều kiện.
    """
    if intent.outOfScope:
        return intent
    data = intent.model_dump()
    data["criteriaChanges"] = [c for c in data["criteriaChanges"]
                              if c["value"] is not None or can_clear(c["field"], text)]
    if starts_new_search(text):
        data["task"], data["criteriaMode"] = "SEARCH", "REPLACE"
    elif re.match(r"^(chi |them |bo |giu |loc |van |doi |sua |khong can )", fold(text)):
        data["criteriaMode"] = "REFINE"
    complete_search_description(data, text)
    if state.criteria and data["task"] == "SEARCH" and _PHOTO_QUERY.fullmatch(text.strip()):
        subject = next((item["value"] for item in data["criteriaChanges"] if item["field"] == "contentText"), None)
        if subject and subject != state.criteria.contentText and not _CONTEXTUAL.search(text):
            data["criteriaMode"] = "REPLACE"
    creating = bool(_CREATE_ALBUM.search(text))
    if creating and data["task"] not in {"CREATE_ALBUM", "CREATE_EMPTY_ALBUM"} and not (
            data["task"] is None and state.currentTask in {"CREATE_ALBUM", "CREATE_EMPTY_ALBUM"}):
        data["task"] = "CREATE_ALBUM"
    if (data["task"] or state.currentTask) in {"CREATE_ALBUM", "CREATE_EMPTY_ALBUM"}:
        names = [r["name"] for r in data["references"] if r["kind"] == "ALBUM_NAME"]
        data["references"] = [r for r in data["references"] if r["kind"] != "ALBUM_NAME"]
        if names and not data["albumName"]:
            data["albumName"] = names[0]
        data["missingInfo"] = [m for m in data["missingInfo"] if m != "ALBUM"]
        if (creating and not data["references"] and _PHOTO_REFERENCE.search(text)
                and (state.selectedPhotoIds or state.focusPhotoIds)):
            kind = "SELECTED_PHOTOS" if state.selectedPhotoIds else "FOCUS_PHOTOS"
            data["references"] = [{"kind": kind, "position": None, "name": None}]
    return ParsedIntent.model_validate(data)


def now_local():
    return datetime.now(LOCAL_TZ)


def require_conversation(repository, owner_id, conversation_id, transaction, *, lock=False, message_limit=None, message_page=None):
    options = {"lock": lock}
    if message_limit is not None:
        options["message_limit"] = message_limit
    if message_page is not None:
        options["message_page"] = message_page
    value = repository.get(owner_id, conversation_id, transaction, **options)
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
            c = require_conversation(self.conversations, owner_id, conversation_id, tx, message_page=page)
            available = self.photos.available_ids(owner_id, c.latest_photo_ids, tx)
            return {"conversation": c.as_dict(), "messages": deepcopy(c.messages),
                    "photoIds": [str(p) for p in c.latest_photo_ids if p in available],
                    "unavailablePhotoIds": [str(p) for p in c.latest_photo_ids if p not in available],
                    "page": page, "pageSize": 30, "hasMore": c.message_total > page*30}

    def handle_message(self, owner_id, conversation_id, text, request_id, **options):
        if not isinstance(text, str) or not text.strip() or "\x00" in text:
            raise AssistantError("INVALID_INPUT", "Tin nhắn không được trống.", 422)
        if len(text) > 8000:
            raise AssistantError("INVALID_INPUT", "Tin nhắn quá dài; hãy giới hạn trong 8.000 ký tự.", 422)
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
        self.rate_limiter.ensure_idle(owner_id)
        with self.uow.transaction() as tx:
            record = self.requests.begin(owner_id, request_id, operation, tx)
            c = require_conversation(self.conversations, owner_id, conversation_id, tx, lock=True, message_limit=10)
            # Recover earlier unsaved turns before allowing a subsequent request.
            for previous in self.requests.pending_turns(owner_id, conversation_id, tx):
                if not any(m["requestId"] == str(previous.request_id) for m in c.messages):
                    self._append(owner_id, conversation_id, previous.result["turn"], tx)
            c = require_conversation(self.conversations, owner_id, conversation_id, tx, lock=True, message_limit=10)
            if record.result is not None:
                return self._visible(owner_id, record.result["turn"]["response"], tx)
            # Lỗi đầu vào theo hợp đồng trả HTTP trước khi tính lượt: không trừ permit,
            # không gọi LLM và không lưu lượt (giao dịch rollback cả phần giữ requestId).
            if conditions and not c.awaiting_conditions:
                raise AssistantError("CONDITIONS_NOT_EXPECTED", "Hội thoại chưa chờ thẻ bổ sung điều kiện.", 409)
            if conditions or not control_action(text):
                self._check_selections(owner_id, options, tx)
            permit = self.rate_limiter.acquire(owner_id)
            try:
                with turn_scope(request_id):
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
        memory = c.memory.model_copy(deep=True)
        retrieval_memory = memory
        action = control_action(text) if not conditions else None
        if action:
            return self._control_turn(c, text, request_id, action, tx)
        focus_status, awaiting = c.focus_search_status, False
        card, proposal, photos, search_status = None, None, [], None
        kind, content = "TEXT", "Yêu cầu nằm ngoài các chức năng đã được cấp phép."
        recovery = None
        intent = None
        consent_key = sha256(json.dumps({"text": text, "selectedPhotoIds": options.get("selectedPhotoIds", []),
                                        "selectedAlbumId": options.get("selectedAlbumId")},
                                       sort_keys=True, default=str).encode("utf-8")).hexdigest()
        try:
            # Savepoint: lượt lỗi không để lại ghi nào (vô hiệu/hết hạn đề xuất...);
            # state và đề xuất giữ đúng bản đã commit, chỉ lưu cặp tin báo lỗi.
            with self.uow.savepoint(tx):
                rejected = {}
                if conditions:
                    allowed = CONDITION_FIELDS.get(state.currentTask, set()) | {"acceptPartialResults"}
                    rejected = {key: "Trường không thuộc tác vụ hiện tại." for key in options if key not in allowed}
                    options = {key: value for key, value in options.items() if key in allowed}
                    state.clarificationCount = 0
                    changes = options.get("criteria") or {}
                    intent = ParsedIntent(task=None, criteriaChanges=[], references=[],
                                          missingInfo=state.missingInfo, outOfScope=False,
                                          albumName=options.get("albumName"))
                else:
                    if wants_history(text):
                        with span("history_retrieval"):
                            found = self.requests.find_checkpoints(c.owner_id, c.conversation_id, text, tx)
                            retrieval_memory = memory.with_candidates(found, text)
                    context_state = state.model_copy(deep=True)
                    self._selections(context_state, options)
                    with span("context"):
                        context = self.context_builder.build(context_state, text, c.messages, memory=retrieval_memory)
                    emit("context", estimatedTokens=self.context_builder.counter.count(context.model_dump_json()),
                         recentMessages=len(context.recentMessages), checkpoints=len(context.historyCheckpoints))
                    prepared = memory.pending_intent
                    if (options.get("acceptPartialResults") is True and prepared
                            and prepared.get("key") == consent_key and prepared.get("version") == c.state_version):
                        intent = ParsedIntent.model_validate(prepared["intent"])
                        emit("consent_intent_reused")
                    else:
                        with span("intent"):
                            intent = self.parser.parse(context)
                    memory.pending_intent = None
                    if not isinstance(intent, ParsedIntent):
                        raise LlmError("LLM_INVALID_RESPONSE", "Ý định không hợp lệ.")
                    intent = normalize_intent(intent, text, state)
                    changes = {change.field: change.value for change in intent.criteriaChanges}
                if intent.outOfScope:
                    # No tool call and no changes interpreted as a business task.
                    content = "Tôi chỉ hỗ trợ tìm và quản lý ảnh, album của bạn."
                else:
                    if (intent.task or state.currentTask) not in SUPPORTED_TASKS | {"NONE"}:
                        raise AssistantError("ACTION_NOT_SUPPORTED", unsupported_message(), 422)
                    if intent.criteriaMode == "REPLACE":
                        if self.proposals:
                            self.proposals.supersede(c.owner_id, c.conversation_id, tx)
                        state.criteria = CriteriaContext()
                        state.focusPhotoIds, state.selectedPhotoIds = [], []
                        state.pendingProposalId = None
                        focus_status = None
                    recalled = self._recall(c, intent, tx, memory=retrieval_memory, text=text)
                    if intent.task is not None and intent.task != state.currentTask:
                        from_selection = bool(state.selectedPhotoIds)
                        uses_display = any(ref.kind in {"PHOTO_POSITION", "FOCUS_PHOTOS"} for ref in intent.references)
                        referenced = ((state.focusPhotoIds or state.selectedPhotoIds) if uses_display
                                      else (state.selectedPhotoIds or state.focusPhotoIds)) if intent.references else []
                        if self.proposals:
                            self.proposals.supersede(c.owner_id, c.conversation_id, tx)
                        state.currentTask = intent.task
                        state.pendingProposalId = None
                        state.clarificationCount = 0
                        memory.album_name = None
                        state.focusPhotoIds = []
                        state.selectedPhotoIds = []
                        state.selectedAlbumId = None
                        focus_status = None
                        if intent.task == "CREATE_ALBUM":
                            state.focusPhotoIds = list(referenced)
                            if from_selection and any(ref.kind == "SELECTED_PHOTOS" for ref in intent.references):
                                state.selectedPhotoIds = list(referenced)
                            if referenced and not from_selection:
                                focus_status = c.focus_search_status
                    if recalled is not None:
                        state.focusPhotoIds, focus_status, state.criteria = recalled
                        state.selectedPhotoIds = []
                    if state.currentTask == "CREATE_ALBUM":
                        memory.album_name = intent.albumName or memory.album_name
                        intent = intent.model_copy(update={"albumName": memory.album_name})
                    if state.pendingProposalId is not None and (
                            self.proposals is None
                            or self.proposals.current_pending(c.owner_id, state.pendingProposalId, tx) is None):
                        # Đề xuất đã hết hạn/không còn chờ không giữ tác vụ; lượt sau lập đề xuất mới.
                        state.pendingProposalId = None
                    criteria = state.criteria.model_dump() if state.criteria else CriteriaContext().model_dump()
                    previous_criteria = deepcopy(criteria)
                    criteria.update(changes)
                    filters_changed = criteria != previous_criteria
                    field_errors = self._criteria_errors(criteria)
                    if not field_errors:
                        state.criteria = CriteriaContext.model_validate(criteria)
                    field_errors.update(rejected)
                    selections = options if recalled is None else {key: value for key, value in options.items()
                                                                  if key != "selectedPhotoIds"}
                    self._selections(state, selections)
                    album_ok = (state.selectedAlbumId is not None
                                and self._album_owned(c.owner_id, state.selectedAlbumId, tx))
                    missing = list(intent.missingInfo)
                    unresolved = self._resolve(state, intent, missing, album_ok)
                    if state.currentTask == "CREATE_ALBUM" and not intent.albumName and not state.pendingProposalId:
                        missing.append("NEW_NAME")
                    if state.currentTask in {"SEARCH", "CREATE_ALBUM"} and not self._has_criteria(criteria):
                        if not (state.currentTask == "CREATE_ALBUM" and (state.selectedPhotoIds or state.focusPhotoIds)):
                            missing.append("DESCRIPTION")
                    if state.currentTask == "NONE":
                        missing.append("DESCRIPTION")
                    skipped = NOT_ASKED.get(state.currentTask, set())
                    missing = [m for m in self._remaining(state, intent, missing, criteria, album_ok)
                               if m not in skipped] + unresolved
                    state.missingInfo = list(dict.fromkeys(missing))
                    if field_errors or state.missingInfo:
                        kind = "CLARIFICATION"
                        if conditions or state.clarificationCount >= 2:
                            state.clarificationCount = 2
                            card = {"criteria": criteria, "missingInfo": state.missingInfo,
                                    "fieldErrors": field_errors}
                            awaiting = True
                            content = "Bổ sung điều kiện trên thẻ để tiếp tục."
                        else:
                            state.clarificationCount += 1
                            content = clarification(state.missingInfo, criteria)
                    elif state.currentTask == "SEARCH":
                        selection_only = (recalled is None and bool(intent.references) and not changes and
                                          all(ref.kind in {"PHOTO_POSITION", "SELECTED_PHOTOS", "FOCUS_PHOTOS"}
                                              for ref in intent.references))
                        if selection_only or recalled is not None and not intent.criteriaChanges:
                            result = SearchResult(focus_status or "COMPLETE", tuple(state.focusPhotoIds))
                        else:
                            result = self.tools.invoke("search", c.owner_id, {"criteria": criteria}, permit=permit)
                        if result.status == "FAILED":
                            raise AssistantError("SEARCH_FAILED", "Tìm kiếm tạm thời chưa thực hiện được. Bạn có thể thử lại.", 503, True)
                        photos = list(result.photo_ids)
                        self.photos.require_available(c.owner_id, photos, tx)
                        state.clarificationCount = 0
                        search_status = result.status
                        if result.status not in {"FAILED", "EMPTY"} and photos:
                            # focus chỉ đổi khi có kết quả tìm mới (T2 §3.2.6); FAILED giữ danh sách cũ và
                            # không thay bằng danh sách kết quả rỗng (T2 §4.2.13, focus_photo_ids).
                            state.focusPhotoIds = photos
                            focus_status = result.status
                            if not selection_only:
                                state.selectedPhotoIds = []
                        elif result.status == "EMPTY":
                            state.focusPhotoIds, state.selectedPhotoIds = [], []
                            focus_status = "EMPTY"
                        kind = "SEARCH_RESULT" if result.status != "FAILED" else "ERROR"
                        content = {"COMPLETE": f"Tìm thấy {len(photos)} ảnh.", "EMPTY": "Chưa có ảnh khớp tất cả điều kiện. Bạn có thể bỏ bớt bộ lọc hoặc đổi mô tả.",
                                   "PARTIAL": f"Tìm thấy {len(photos)} ảnh trong phần đã xử lý. " + " ".join(
                                       message for key, message in (
                                           ("indexing", "Một số ảnh đang được phân tích."),
                                           ("contentText", "Chưa tìm được theo mô tả ảnh."),
                                       ) if key in result.incomplete_sources
                                   ),
                                   "FAILED": "Tìm kiếm thất bại; chưa có kết quả hợp lệ."}[result.status]
                        if selection_only:
                            kind, content = "TEXT", f"Đã chọn {len(state.selectedPhotoIds)} ảnh. Bạn có thể nhờ tạo album từ các ảnh đã chọn."
                    elif self.proposals and state.currentTask in {"CREATE_ALBUM", "CREATE_EMPTY_ALBUM", "ADD_PHOTOS", "REMOVE_PHOTOS"}:
                        if filters_changed or not (state.selectedPhotoIds or state.focusPhotoIds):
                            scope = set(state.selectedPhotoIds or state.focusPhotoIds)
                            bounded = bool(scope) and bool(intent.references or state.pendingProposalId or state.selectedPhotoIds)
                            result = self.tools.invoke("search", c.owner_id, {"criteria": criteria}, permit=permit)
                            if result.status == "FAILED":
                                raise AssistantError("SEARCH_FAILED", "Chưa tìm được ảnh cho album; hãy thử lại.", 503, True)
                            if state.pendingProposalId:
                                self.proposals.supersede(c.owner_id, c.conversation_id, tx)
                                state.pendingProposalId = None
                            state.focusPhotoIds = [photo for photo in result.photo_ids if not bounded or photo in scope]
                            state.selectedPhotoIds = []
                            focus_status = result.status if state.focusPhotoIds else "EMPTY"
                        if not state.focusPhotoIds and not state.selectedPhotoIds:
                            kind, search_status = "SEARCH_RESULT", "EMPTY"
                            content = "Chưa có ảnh phù hợp để tạo album. Tên album đã được giữ; bạn có thể đổi hoặc bỏ bớt điều kiện."
                        else:
                            proposal, photos = self.proposals.prepare(
                                c.owner_id, c, state, intent, options.get("acceptPartialResults", False), permit, tx,
                                focus_status=focus_status)
                            state.pendingProposalId = UUID(proposal["proposalId"])
                            state.focusPhotoIds = list(photos)
                            state.clarificationCount = 0
                            focus_status = "PARTIAL" if proposal["basedOnPartialSearch"] else None
                            kind, content = "PROPOSAL", "Kiểm tra đề xuất và xác nhận trước khi thực hiện."
                    else:
                        kind, content = "ERROR", "Chức năng này chưa được nối qua cổng nghiệp vụ."
                check_deadline()
        except (LlmError, AssistantError) as error:
            # A failed interpretation/tool does not erase the last committed state.
            state = c.state.model_copy(deep=True)
            memory = c.memory.model_copy(deep=True)
            focus_status, awaiting = c.focus_search_status, c.awaiting_conditions
            card, proposal, photos, search_status = None, None, [], None
            kind, content = "ERROR", f"{error.code}: {error.message}"
            recovery = {"code": error.code, "retryable": error.retryable,
                        "action": "RETRY_TURN" if error.retryable else "EDIT_REQUEST"}
            if error.code in {"PARTIAL_RESULTS_CONSENT_REQUIRED", "PARTIAL_CONSENT_REQUIRED"} and intent is not None:
                memory.pending_intent = {"key": consent_key, "version": c.state_version+1,
                                         "intent": intent.model_dump(mode="json")}
            if error.code == "SEARCH_FAILED":
                search_status = "FAILED"
        if kind not in {"ERROR", "TEXT"} and (state != c.state or memory.album_name != c.memory.album_name):
            memory.push_undo(c)
        return self._make_turn(c, text, request_id, state, memory, focus_status, awaiting,
                               kind, content, card, proposal, photos, search_status, recovery)

    def _make_turn(self, c, text, request_id, state, memory, focus_status, awaiting,
                   kind, content, card=None, proposal=None, photos=(), search_status=None, recovery=None):
        emit("turn_result", kind=kind, code=recovery["code"] if recovery else None,
             retryable=bool(recovery and recovery["retryable"]), resultCount=len(photos))
        now = self.clock().isoformat()
        sequence = c.message_total + 1
        if kind in {"SEARCH_RESULT", "PROPOSAL"} and photos:
            memory.remember(sequence=sequence+1, request_id=request_id, state=state,
                            result_count=len(photos), search_status=search_status or focus_status)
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
                    "proposal": proposal, "conditionCard": card, "searchStatus": search_status,
                    "suggestedMessages": suggestions(state, kind, search_status, can_undo=bool(memory.undo),
                                                     retryable=bool(recovery and recovery["retryable"])),
                    "recovery": recovery}
        # "internal" chỉ nằm trong snapshot lượt (result.turn), không trả ra API.
        return {"conversationId": str(c.conversation_id), "expectedStateVersion": c.state_version,
                "userMessage": user, "response": response,
                "internal": {"focusSearchStatus": focus_status, "awaitingConditions": awaiting,
                             "harnessMemory": memory.model_dump(mode="json")}}

    def _control_turn(self, c, text, request_id, action, tx):
        memory = c.memory.model_copy(deep=True)
        memory.pending_intent = None
        state = c.state.model_copy(deep=True)
        focus_status = c.focus_search_status
        if action == "UNDO" and not memory.undo:
            content = "Chưa có thay đổi điều kiện nào để hoàn tác."
        else:
            if self.proposals:
                self.proposals.cancel_pending(c.owner_id, c.conversation_id, tx)
            if action == "UNDO":
                frame = memory.undo.pop()
                state = type(state).model_validate_json(json.dumps(frame.state))
                memory.album_name, focus_status = frame.album_name, frame.focus_status
                state.pendingProposalId = None  # An old confirmation can never be revived by undo.
                available = self.photos.available_ids(c.owner_id, state.focusPhotoIds + state.selectedPhotoIds, tx)
                state.focusPhotoIds = [photo for photo in state.focusPhotoIds if photo in available]
                state.selectedPhotoIds = [photo for photo in state.selectedPhotoIds if photo in available]
                content = "Đã khôi phục điều kiện trước. " + criteria_summary(state.criteria.model_dump() if state.criteria else {})
            else:
                memory.push_undo(c)
                memory.album_name = None
                state = type(state)()
                focus_status = None
                content = "Đã hủy yêu cầu đang chuẩn bị. Bạn có thể bắt đầu tìm ảnh khác."
        return self._make_turn(c, text, request_id, state, memory, focus_status, False, "TEXT", content,
                               photos=state.focusPhotoIds)

    def _recall(self, conversation, intent, tx, *, memory=None, text=""):
        references = [ref for ref in intent.references if ref.kind == "HISTORY_RESULT"]
        if not references:
            return None
        consume("tool")
        if len(references) != 1:
            raise AssistantError("HISTORY_AMBIGUOUS", "Hãy chọn một kết quả tìm trước để tiếp tục.", 422)
        if text and (memory or conversation.memory).ambiguous(text):
            raise AssistantError("HISTORY_AMBIGUOUS", "Có nhiều kết quả cũ phù hợp. Hãy nói thêm thời gian, địa điểm, hoặc chọn kết quả đầu tiên/gần nhất.", 422)
        checkpoint = next((item for item in (memory or conversation.memory).checkpoints
                           if item.sequence == references[0].position), None)
        if checkpoint is None:
            raise AssistantError("HISTORY_NOT_FOUND", "Không còn tham chiếu kết quả này; hãy tìm lại ảnh.", 422)
        record = self.requests.get(conversation.owner_id, checkpoint.request_id, tx)
        turn = (record.result or {}).get("turn") if record else None
        if not turn or turn.get("conversationId") != str(conversation.conversation_id):
            raise AssistantError("HISTORY_NOT_FOUND", "Không còn kết quả này trong hội thoại.", 422)
        if turn["response"]["reply"]["sequenceNo"] != checkpoint.sequence:
            raise AssistantError("HISTORY_NOT_FOUND", "Tham chiếu kết quả không khớp.", 422)
        ids = [UUID(item) for item in turn["response"]["photoIds"]]
        self.photos.require_available(conversation.owner_id, ids, tx)
        return ids, checkpoint.search_status, checkpoint.criteria.model_copy(deep=True) if checkpoint.criteria else None

    def _check_selections(self, owner, options, tx):
        """Kiểm tra lựa chọn trên giao diện trước khi acquire permit/gọi LLM.

        Lặp hoặc quá 100 ảnh là 422 (uniqueItems/maxItems); ảnh hoặc album không
        thuộc owner là 404 như các tài nguyên cá nhân khác.
        """
        if "selectedPhotoIds" in options:
            try:
                ids = [UUID(str(p)) for p in options["selectedPhotoIds"]]
            except ValueError:
                raise AssistantError("INVALID_PHOTO_SELECTION", "Danh sách ảnh không hợp lệ.", 422) from None
            if len(ids) != len(set(ids)) or len(ids) > 100:
                raise AssistantError("INVALID_PHOTO_SELECTION", "Danh sách ảnh không hợp lệ.", 422)
            self.photos.require_available(owner, ids, tx)
        if options.get("selectedAlbumId") is not None:
            try:
                album_id = UUID(str(options["selectedAlbumId"]))
            except ValueError:
                raise AssistantError("INVALID_INPUT", "Mã album không hợp lệ.", 422) from None
            if not self._album_owned(owner, album_id, tx):
                raise AssistantError("ALBUM_NOT_FOUND", "Không tìm thấy album.", 404)

    def _album_owned(self, owner, album_id, tx):
        # Không có cổng album thì không xác minh được quyền, nên không coi là đã chọn.
        return self.proposals is not None and self.proposals.album_available(owner, album_id, tx)

    @staticmethod
    def _selections(state, options):
        # Đã được _check_selections kiểm tra quyền/lặp trong cùng giao dịch.
        if "selectedPhotoIds" in options:
            state.selectedPhotoIds = [UUID(str(p)) for p in options["selectedPhotoIds"]]
        if "selectedAlbumId" in options:
            value = options["selectedAlbumId"]
            state.selectedAlbumId = UUID(str(value)) if value is not None else None

    @staticmethod
    def _resolve(state, intent, missing, album_ok):
        """Ánh xạ tham chiếu; trả các trường phải hỏi lại dù state đã có giá trị."""
        candidates = state.focusPhotoIds or state.selectedPhotoIds
        selected, unresolved = [], []
        for reference in intent.references:
            if reference.kind == "PHOTO_POSITION":
                if reference.position > len(candidates):
                    # Hỏi lại kèm danh sách hiện có; focus/lựa chọn chỉ đổi theo T2 §3.2.6.
                    unresolved.append("PHOTOS")
                else:
                    selected.append(candidates[reference.position-1])
            elif reference.kind == "ALBUM_NAME" and not album_ok:
                missing.append("ALBUM")
            elif reference.kind == "FOCUS_PHOTOS":
                if not state.focusPhotoIds:
                    unresolved.append("PHOTOS")
                else:
                    state.selectedPhotoIds = list(state.focusPhotoIds)
            elif reference.kind == "SELECTED_PHOTOS" and not state.selectedPhotoIds:
                unresolved.append("PHOTOS")
        if selected and not unresolved:
            if intent.selectionMode == "EXCLUDE":
                removed = set(selected)
                state.selectedPhotoIds = [photo for photo in (state.selectedPhotoIds or candidates) if photo not in removed]
                if not state.selectedPhotoIds:
                    state.focusPhotoIds = []
                    unresolved.append("PHOTOS")
            elif intent.selectionMode == "ADD":
                wanted = set(state.selectedPhotoIds) | set(selected)
                state.selectedPhotoIds = [photo for photo in candidates if photo in wanted]
            else:
                state.selectedPhotoIds = list(dict.fromkeys(selected))
        return unresolved

    @staticmethod
    def _has_criteria(criteria):
        return any(isinstance(criteria.get(k), str) and criteria[k].strip()
                   for k in ("contentText", "ocrKeyword", "dateFrom", "dateTo", "provinceCode"))

    @staticmethod
    def _remaining(state, intent, missing, criteria, album_ok):
        satisfied = {"DESCRIPTION": AgentService._has_criteria(criteria),
                     "TIME": bool(criteria.get("dateFrom") or criteria.get("dateTo")),
                     "LOCATION": bool(criteria.get("provinceCode")), "NEW_NAME": bool(intent.albumName),
                     "PHOTOS": bool(state.selectedPhotoIds or state.focusPhotoIds),
                     "ALBUM": album_ok}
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
