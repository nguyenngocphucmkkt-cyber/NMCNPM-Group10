"""Repository PostgreSQL cho hội thoại (U017) và đề xuất (U018) trên bảng migration 006.

`transaction` là connection psycopg do UnitOfWork chung cấp (xem api/albums/ports.py).
Repository không mở/commit giao dịch, không thay RequestStore/processing_requests của
Cương và không đọc bảng của owner khác (users/photos). Quy ước dữ liệu:

- Domain/API dùng camelCase; `state`, `payload`, `proposal_snapshot` trong DB dùng
  snake_case theo Template2 §4.2.13–4.2.16. `GET_INFO` nội bộ lưu là `INFO`.
  State có thêm hai khóa nội bộ `focus_search_status`, `awaiting_conditions`.
- Thời gian đọc ra được đổi về UTC+7 (LOCAL_TZ), không phụ thuộc timezone của phiên DB.
- `lock=True` dùng `SELECT … FOR UPDATE` trên đúng một dòng hội thoại/đề xuất.
- Mục đề xuất theo phiên bản chỉ được INSERT, không UPDATE/DELETE; sửa đề xuất là
  cập nhật dòng hiện tại lên version + 1 rồi chèn mục của version mới.
- Tin nhắn, state, state_version, latest_reply_id và conversation_results được ghi
  cùng giao dịch; constraint trigger trì hoãn của 006 kiểm tra liên kết khi commit.
"""
from contextlib import contextmanager
from datetime import datetime
import json
import re
from uuid import UUID

import psycopg
from psycopg.rows import tuple_row
from psycopg.types.json import Jsonb

from api.integrations.llm.models import IntentState
from .domain import FOCUS_SEARCH_STATUSES, AssistantError, Conversation, wire_state
from .proposals import CreateAlbumProposal
from .service import LOCAL_TZ
from .harness_memory import HarnessMemory


SUPPORTED_ACTIONS = {"CREATE_ALBUM", "CREATE_EMPTY_ALBUM"}
INTERNAL_STATE_KEYS = ("focus_search_status", "awaiting_conditions", "harness_memory")


def _rows(transaction, query, parameters=()):
    # Composition root có thể dùng dict_row; repository luôn đọc tuple.
    with transaction.cursor(row_factory=tuple_row) as cursor:
        cursor.execute(query, parameters)
        return cursor.fetchall() if cursor.description else []


@contextmanager
def _guarded(transaction):
    """Savepoint nội bộ: lỗi SQL chỉ hủy phần ghi này, giao dịch ngoài vẫn dùng được."""
    with transaction.transaction():
        yield


def _local(value: datetime | None) -> datetime | None:
    return value.astimezone(LOCAL_TZ) if value is not None else None


def _snake(name: str) -> str:
    return re.sub(r"(?<=[a-z0-9])([A-Z])", r"_\1", name).lower()


def _camel(name: str) -> str:
    head, *rest = name.split("_")
    return head + "".join(part[:1].upper() + part[1:] for part in rest)


def _keys(value, convert):
    """Đổi tên khóa object lồng nhau; giá trị chuỗi/UUID giữ nguyên."""
    if isinstance(value, dict):
        return {convert(k): _keys(v, convert) for k, v in value.items()}
    if isinstance(value, list):
        return [_keys(v, convert) for v in value]
    return value


def state_to_db(state: IntentState) -> dict:
    """IntentState → JSONB state snake_case (current_task dùng mã INFO như hợp đồng)."""
    return _keys(wire_state(state), _snake)


def conversation_state_to_db(conversation: Conversation) -> dict:
    """State JSONB của hội thoại: IntentState + hai khóa nội bộ của AgentService.

    `focus_search_status` (COMPLETE/PARTIAL/EMPTY/null) là trạng thái tìm đã tạo
    focus_photo_ids, `awaiting_conditions` cho biết thẻ bổ sung đã hiển thị. Hai khóa
    không thuộc ConversationState trên API; CHECK của 006 cho phép khóa bổ sung.
    """
    value = state_to_db(conversation.state)
    value["focus_search_status"] = conversation.focus_search_status
    value["awaiting_conditions"] = conversation.awaiting_conditions
    value["harness_memory"] = conversation.memory.model_dump(mode="json")
    return value


def internal_state_from_db(value) -> tuple[str | None, bool]:
    if not isinstance(value, dict):
        raise AssistantError("CONVERSATION_STATE_INVALID", "Trạng thái hội thoại không hợp lệ.", 503, True)
    status = value.get("focus_search_status")
    awaiting = value.get("awaiting_conditions", False)
    if status not in FOCUS_SEARCH_STATUSES or not isinstance(awaiting, bool):
        raise AssistantError("CONVERSATION_STATE_INVALID", "Trạng thái hội thoại không hợp lệ.", 503, True)
    return status, awaiting


def state_from_db(value) -> IntentState:
    """JSONB state → IntentState. Dữ liệu sai cấu trúc báo lỗi, không về state rỗng."""
    if not isinstance(value, dict):
        raise AssistantError("CONVERSATION_STATE_INVALID", "Trạng thái hội thoại không hợp lệ.", 503, True)
    data = _keys({k: v for k, v in value.items() if k not in INTERNAL_STATE_KEYS}, _camel)
    if data.get("currentTask") == "INFO":
        data["currentTask"] = "GET_INFO"
    # Chế độ JSON của Pydantic strict cho phép chuỗi UUID, giống Conversation.append.
    return IntentState.model_validate_json(json.dumps(data))


def snapshot_to_db(snapshot: dict | None) -> dict | None:
    return None if snapshot is None else _keys(snapshot, _snake)


def snapshot_from_db(snapshot: dict | None) -> dict | None:
    return None if snapshot is None else _keys(snapshot, _camel)


class PostgresConversationRepository:
    """ConversationRepository trên conversations/messages/conversation_results.

    `photos` (tùy chọn) là PhotoAccessPort của Phúc: nếu có, conversation_results.photo_id
    chỉ nhận ảnh còn khả dụng, ảnh mất giữ photo_id_history với photo_id = NULL
    (T2 §4.2.15). Khi chưa có port, photo_id = photo_id_history (trước migration 007).
    """

    _columns = ("SELECT conversation_id,owner_id,title,state,state_version,deleted_at,"
                "created_at,updated_at FROM conversations ")

    def __init__(self, photos=None):
        self.photos = photos

    def get(self, owner_id, conversation_id, transaction, *, lock=False, message_limit=None, message_page=None):
        rows = _rows(transaction, self._columns +
                     "WHERE owner_id=%s AND conversation_id=%s AND deleted_at IS NULL" +
                     (" FOR UPDATE" if lock else ""), (owner_id, conversation_id))
        if not rows:
            return None
        cid, owner, title, state, version, deleted_at, created_at, updated_at = rows[0]
        suffix = "ORDER BY sequence_no"
        parameters = (cid,)
        if message_limit is not None:
            if not 1 <= message_limit <= 30:
                raise ValueError("Invalid message limit")
            suffix = "ORDER BY sequence_no DESC LIMIT %s"
            parameters = (cid, message_limit)
        elif message_page is not None:
            if type(message_page) is not int or message_page < 1:
                raise ValueError("Invalid page")
            suffix = "ORDER BY sequence_no LIMIT 30 OFFSET %s"
            parameters = (cid, (message_page-1)*30)
        messages = [
            {"messageId": str(m[0]), "role": m[1], "kind": m[2], "content": m[3],
             "requestId": str(m[4]), "sequenceNo": m[5], "createdAt": _local(m[6]).isoformat(),
             "proposalSnapshot": snapshot_from_db(m[7])}
            for m in _rows(transaction,
                           "SELECT message_id,role,kind,content,request_id,sequence_no,created_at,"
                           "proposal_snapshot FROM messages WHERE conversation_id=%s "
                           + suffix, parameters)
        ]
        if message_limit is not None:
            messages.reverse()
        photo_ids = [r[0] for r in _rows(
            transaction, "SELECT photo_id_history FROM conversation_results "
            "WHERE conversation_id=%s ORDER BY position", (cid,))]
        focus_status, awaiting = internal_state_from_db(state)
        total = messages[-1]["sequenceNo"] if messages else 0
        if message_page is not None:
            total = _rows(transaction, "SELECT count(*) FROM messages WHERE conversation_id=%s", (cid,))[0][0]
        return Conversation(cid, owner, title, _local(created_at), _local(updated_at),
                            state_from_db(state), version, _local(deleted_at), messages, photo_ids,
                            focus_search_status=focus_status, awaiting_conditions=awaiting,
                            memory=HarnessMemory.model_validate(state.get("harness_memory", {})),
                            message_count=total)

    def insert(self, conversation, transaction):
        if conversation.messages or conversation.latest_photo_ids:
            raise ValueError("Hội thoại mới chưa có tin nhắn; dùng append_turn để ghi lượt.")
        try:
            with _guarded(transaction):
                transaction.execute(
                    "INSERT INTO conversations (conversation_id,owner_id,title,state,state_version,"
                    "deleted_at,created_at,updated_at) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
                    (conversation.conversation_id, conversation.owner_id, conversation.title,
                     Jsonb(conversation_state_to_db(conversation)), conversation.state_version,
                     conversation.deleted_at, conversation.created_at, conversation.updated_at))
        except psycopg.errors.UniqueViolation:
            raise AssistantError("CONVERSATION_EXISTS", "Hội thoại đã tồn tại.", 409) from None

    def append_turn(self, owner_id, conversation_id, turn, transaction):
        """Ghi cặp tin + state + latest_reply + kết quả; idempotent theo requestId."""
        conversation = self.get(owner_id, conversation_id, transaction, lock=True, message_limit=10)
        if conversation is None:
            raise AssistantError("CONVERSATION_NOT_FOUND", "Không tìm thấy hội thoại.", 404)
        if _rows(transaction, "SELECT 1 FROM messages WHERE conversation_id=%s AND request_id=%s LIMIT 1",
                 (conversation_id, UUID(turn["response"]["requestId"]))):
            return
        expected = conversation.state_version
        before = len(conversation.messages)
        # Domain kiểm tra requestId đã lưu, deleted_at và CAS state_version như bản nhớ.
        conversation.append(turn)
        added = conversation.messages[before:]
        if not added:
            return
        reply = added[-1]
        try:
            with _guarded(transaction):
                self._insert_messages(conversation.conversation_id, added, transaction)
                rows = _rows(transaction,
                             "UPDATE conversations SET state=%s,state_version=%s,latest_reply_id=%s,"
                             "updated_at=%s WHERE conversation_id=%s AND state_version=%s "
                             "AND deleted_at IS NULL RETURNING conversation_id",
                             (Jsonb(conversation_state_to_db(conversation)), conversation.state_version,
                              UUID(reply["messageId"]), conversation.updated_at,
                              conversation.conversation_id, expected))
                if not rows:
                    raise AssistantError("CONVERSATION_CHANGED", "Hội thoại đã thay đổi hoặc đã xóa.", 409)
                self._replace_results(conversation, UUID(reply["messageId"]), transaction)
        except psycopg.Error:
            # Snapshot vẫn nằm trong RequestStore; người gọi chỉ cần lưu bù cùng requestId.
            raise AssistantError("CONVERSATION_SAVE_FAILED",
                                 "Chưa lưu được lượt; gửi lại cùng requestId.", 503, True) from None

    @staticmethod
    def _insert_messages(conversation_id, messages, transaction):
        for m in messages:
            snapshot = snapshot_to_db(m.get("proposalSnapshot"))
            transaction.execute(
                "INSERT INTO messages (message_id,conversation_id,sequence_no,request_id,role,kind,"
                "content,proposal_id,proposal_version,proposal_snapshot,created_at) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                (UUID(m["messageId"]), conversation_id, m["sequenceNo"], UUID(m["requestId"]),
                 m["role"], m["kind"], m["content"],
                 UUID(snapshot["proposal_id"]) if snapshot else None,
                 snapshot["version"] if snapshot else None,
                 Jsonb(snapshot) if snapshot else None,
                 datetime.fromisoformat(m["createdAt"])))

    def _replace_results(self, conversation, message_id, transaction):
        # Kết quả rỗng vẫn thay danh sách cũ (T2 §4.2.15); focus_photo_ids nằm trong state.
        transaction.execute("DELETE FROM conversation_results WHERE conversation_id=%s",
                            (conversation.conversation_id,))
        ids = conversation.latest_photo_ids
        if not ids:
            return
        available = (self.photos.available_ids(conversation.owner_id, ids, transaction)
                     if self.photos is not None else set(ids))
        with transaction.cursor() as cursor:
            cursor.executemany(
                "INSERT INTO conversation_results (conversation_id,position,message_id,photo_id,"
                "photo_id_history) VALUES (%s,%s,%s,%s,%s)",
                [(conversation.conversation_id, position, message_id,
                  photo_id if photo_id in available else None, photo_id)
                 for position, photo_id in enumerate(ids, 1)])

    def update_state(self, conversation, transaction):
        """CAS state_version; chỉ đổi state/updated_at, giữ tin nhắn và kết quả đã hiển thị."""
        rows = _rows(transaction,
                     "UPDATE conversations SET state=%s,state_version=state_version+1,updated_at=%s "
                     "WHERE owner_id=%s AND conversation_id=%s AND state_version=%s "
                     "AND deleted_at IS NULL RETURNING conversation_id",
                     (Jsonb(conversation_state_to_db(conversation)), conversation.updated_at,
                      conversation.owner_id, conversation.conversation_id, conversation.state_version))
        if not rows:
            raise AssistantError("CONVERSATION_CHANGED", "Hội thoại đã thay đổi.", 409)


class PostgresProposalRepository:
    """ProposalRepository trên action_proposals/proposal_items (phiên bản bất biến)."""

    _columns = ("SELECT proposal_id,owner_id,conversation_id,version,action_type,payload,status,"
                "expires_at,created_at,updated_at FROM action_proposals ")

    def get(self, owner_id, proposal_id, transaction, *, lock=False):
        rows = _rows(transaction, self._columns + "WHERE owner_id=%s AND proposal_id=%s" +
                     (" FOR UPDATE" if lock else ""), (owner_id, proposal_id))
        return self._proposal(rows[0], transaction) if rows else None

    def pending(self, owner_id, conversation_id, transaction):
        rows = _rows(transaction, self._columns +
                     "WHERE owner_id=%s AND conversation_id=%s AND status='PENDING' "
                     "ORDER BY created_at,proposal_id", (owner_id, conversation_id))
        return [self._proposal(row, transaction) for row in rows]

    @staticmethod
    def _items(proposal_id, version, transaction):
        return tuple(r[0] for r in _rows(
            transaction, "SELECT target_id_history FROM proposal_items "
            "WHERE proposal_id=%s AND proposal_version=%s ORDER BY position", (proposal_id, version)))

    def _proposal(self, row, transaction):
        pid, owner, cid, version, action, payload, status, expires_at, created_at, updated_at = row
        if action not in SUPPORTED_ACTIONS:
            raise AssistantError("ACTION_NOT_SUPPORTED", "Loại đề xuất chưa được hỗ trợ.", 422)
        return CreateAlbumProposal(
            pid, owner, cid, payload["album_name"], self._items(pid, version, transaction),
            _local(created_at), _local(updated_at), _local(expires_at), version=version,
            status=status, based_on_partial_search=payload.get("based_on_partial_search", False),
            action_type=action)

    def put(self, proposal, transaction):
        """Ghi phiên bản hiện tại; chèn mục có thứ tự của phiên bản mới, không sửa mục cũ."""
        current = _rows(transaction, "SELECT owner_id,version,payload,expires_at FROM action_proposals "
                        "WHERE proposal_id=%s FOR UPDATE", (proposal.proposal_id,))
        if not current:
            self._insert(proposal, transaction)
            return
        owner, version, payload, expires_at = current[0]
        if owner != proposal.owner_id:
            raise AssistantError("PROPOSAL_NOT_FOUND", "Không tìm thấy đề xuất.", 404)
        if proposal.version == version:
            if (self._items(proposal.proposal_id, version, transaction) != tuple(proposal.photo_ids)
                    or payload != proposal.parameters() or expires_at != proposal.expires_at):
                raise AssistantError("PROPOSAL_VERSION_CONFLICT", "Mục của phiên bản cũ bất biến.", 409)
            transaction.execute(
                "UPDATE action_proposals SET status=%s,updated_at=%s WHERE proposal_id=%s",
                (proposal.status, proposal.updated_at, proposal.proposal_id))
        elif proposal.version == version + 1:
            # Trigger 006 chỉ cho tăng đúng một phiên bản khi cả cũ và mới đều PENDING.
            with _guarded(transaction):
                transaction.execute(
                    "UPDATE action_proposals SET version=%s,payload=%s,expires_at=%s,status=%s,"
                    "updated_at=%s WHERE proposal_id=%s",
                    (proposal.version, Jsonb(proposal.parameters()), proposal.expires_at,
                     proposal.status, proposal.updated_at, proposal.proposal_id))
                self._insert_items(proposal, transaction)
        else:
            raise AssistantError("PROPOSAL_VERSION_CONFLICT", "Đề xuất đã đổi phiên bản; hãy duyệt lại.", 409)

    def _insert(self, proposal, transaction):
        try:
            with _guarded(transaction):
                transaction.execute(
                    "INSERT INTO action_proposals (proposal_id,owner_id,conversation_id,version,"
                    "action_type,payload,status,expires_at,created_at,updated_at) "
                    "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                    (proposal.proposal_id, proposal.owner_id, proposal.conversation_id,
                     proposal.version, proposal.action_type, Jsonb(proposal.parameters()),
                     proposal.status, proposal.expires_at, proposal.created_at, proposal.updated_at))
                self._insert_items(proposal, transaction)
        except psycopg.errors.UniqueViolation:
            # Trùng proposal_id hoặc hội thoại đã có một đề xuất PENDING khác.
            raise AssistantError("PROPOSAL_CONFLICT", "Hội thoại đã có đề xuất đang chờ khác.", 409) from None

    @staticmethod
    def _insert_items(proposal, transaction):
        target_type = "album" if proposal.action_type in {"RENAME_ALBUM", "DELETE_ALBUM"} else "photo"
        if not proposal.photo_ids:
            return
        with transaction.cursor() as cursor:
            cursor.executemany(
                "INSERT INTO proposal_items (proposal_id,proposal_version,position,target_type,"
                "target_id_history) VALUES (%s,%s,%s,%s,%s)",
                [(proposal.proposal_id, proposal.version, position, target_type, target)
                 for position, target in enumerate(proposal.photo_ids, 1)])
