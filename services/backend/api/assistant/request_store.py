"""RequestStore bền vững cho hội thoại (U017) và thực thi đề xuất (U018).

Dùng lại processing_requests/begin_request/update_request của nền Backend:

- Lượt chat: snapshot lượt nằm ở `result.turn`, `result_ref` là mã tin trả lời.
- Xác nhận đề xuất: trạng thái, mục và `result_ref` (album) chính là dòng yêu cầu chính thức,
  nên GET /requests/{id} và SSE đọc đúng tiến độ mà không cần bản sao.
- Mã xác nhận thứ hai cho cùng proposal/version ghi vào processing_request_aliases, không tạo
  thêm dòng yêu cầu; tra mã nào cũng ra yêu cầu chính thức.

Thứ tự khóa: users -> hội thoại -> đề xuất -> yêu cầu. `get` trong giao dịch ghi khóa dòng users
trước để confirm/retry và lượt chat của cùng tài khoản không khóa chéo nhau.
"""

from contextlib import contextmanager
from uuid import UUID

from api.albums.ports import RequestRecord
from api.core.errors import ApiError, request_not_found
from api.core.request_store import PostgresRequestStore
from api.core.requests import begin_request, get_request, request_view, update_request

TURN_ACTIONS = frozenset({"SEND_MESSAGE", "SUBMIT_CONDITIONS"})


def _conflict(message="requestId đã dùng cho đầu vào khác."):
    return ApiError(409, "IDEMPOTENCY_CONFLICT", message)


class PostgresAssistantRequestStore(PostgresRequestStore):
    def __init__(self, pool):
        super().__init__(RequestRecord)
        self.pool = pool

    def _record(self, row):
        turn = row["result"].get("turn")
        if row["proposal_id"] is not None:
            result = {"execution": request_view(row), "turn": turn}
        elif row["request_type"] in TURN_ACTIONS and turn:
            result = {"turn": turn}
        else:
            return super()._record(row)
        return RequestRecord(
            row["owner_id"], row["request_id"], row["input_hash"], row["input"], result, 200
        )

    def begin(self, owner_id, request_id, operation_input, transaction):
        if operation_input["action_type"] == "CONFIRM_ALIAS":
            return self._begin_alias(owner_id, request_id, operation_input, transaction)
        proposal = operation_input.get("proposal")
        conversation_id = operation_input.get("parameters", {}).get("conversationId")
        row, created = begin_request(
            transaction,
            owner_id,
            request_id,
            operation_input["action_type"],
            operation_input,
            proposal_id=UUID(proposal["id"]) if proposal else None,
            proposal_version=proposal["version"] if proposal else None,
            conversation_id=UUID(conversation_id) if conversation_id else None,
        )
        if created:
            return RequestRecord(owner_id, request_id, row["input_hash"], row["input"])
        record = self._record(row)
        if record.result is None:
            raise ApiError(
                409, "REQUEST_IN_PROGRESS", "Yêu cầu đã được nhận; hãy tra cứu tiến độ.", True
            )
        return record

    @staticmethod
    def _begin_alias(owner_id, request_id, operation_input, transaction):
        official = UUID(operation_input["parameters"]["officialRequestId"])
        row = get_request(transaction, owner_id, official)
        used = transaction.execute(
            "SELECT 1 FROM processing_requests WHERE owner_id = %s AND request_id = %s",
            (owner_id, request_id),
        ).fetchone()
        inserted = None
        if used is None:
            inserted = transaction.execute(
                """INSERT INTO processing_request_aliases(owner_id, alias_request_id, canonical_request_id)
                   VALUES (%s, %s, %s) ON CONFLICT DO NOTHING RETURNING alias_request_id""",
                (owner_id, request_id, row["request_id"]),
            ).fetchone()
        if inserted is None:
            raise _conflict()
        return RequestRecord(owner_id, request_id, row["input_hash"], operation_input)

    def get(self, owner_id, request_id, transaction):
        mode = transaction.execute(
            "SELECT current_setting('transaction_read_only') AS read_only"
        ).fetchone()
        if mode["read_only"] == "off":
            transaction.execute("SELECT 1 FROM users WHERE user_id = %s FOR UPDATE", (owner_id,))
        try:
            return self._record(get_request(transaction, owner_id, request_id))
        except ApiError as error:
            if error.code == request_not_found().code:
                return None
            raise

    def pending_turns(self, owner_id, conversation_id, transaction):
        """Lượt đã có snapshot nhưng chưa thành tin nhắn, theo thứ tự xử lý gốc."""
        rows = transaction.execute(
            """SELECT r.* FROM processing_requests r
               WHERE r.owner_id = %(owner)s
                 AND (r.conversation_id = %(conversation)s OR r.proposal_id IS NOT NULL)
                 AND r.result -> 'turn' ->> 'conversationId' = %(conversation)s::text
                 AND NOT EXISTS (SELECT 1 FROM messages m
                                 WHERE m.conversation_id = %(conversation)s
                                   AND m.request_id = r.request_id)
               ORDER BY (r.result -> 'turn' ->> 'expectedStateVersion')::bigint, r.created_at""",
            {"owner": owner_id, "conversation": conversation_id},
        ).fetchall()
        return [self._record(row) for row in rows]

    def find_checkpoints(self, owner_id, conversation_id, text, transaction, *, limit=8):
        from .harness_memory import checkpoint_from_turn
        from .language import fold, search_terms
        if not 1 <= limit <= 8:
            raise ValueError("Invalid checkpoint limit")
        # No extension is needed for accent-insensitive matching. All values are parameters.
        accented = "àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ"
        source = "COALESCE((r.result -> 'turn' -> 'response' -> 'state' -> 'criteria')::text, '') || ' ' || COALESCE(r.result -> 'turn' -> 'response' -> 'proposal' ->> 'albumName', '')"
        expression = f"translate(lower(COALESCE({source}, '')), %s, %s)"
        terms = search_terms(text)
        match = " OR ".join(f"{expression} LIKE %s" for _ in terms) or "TRUE"
        params = [owner_id, conversation_id, conversation_id]
        for term in terms:
            params.extend((accented, "".join(fold(char) for char in accented), f"%{term}%"))
        earliest = "ban dau" in fold(text) or "dau tien" in fold(text)
        order = "ASC" if earliest else "DESC"
        params.append(limit)
        rows = transaction.execute(
            "SELECT r.request_id, r.result -> 'turn' AS turn FROM processing_requests r "
            "WHERE r.owner_id=%s AND (r.conversation_id=%s OR r.conversation_id IS NULL) "
            "AND r.request_type IN ('SEND_MESSAGE','SUBMIT_CONDITIONS') "
            "AND r.result -> 'turn' ->> 'conversationId'=%s::text "
            "AND r.result -> 'turn' -> 'response' -> 'reply' ->> 'kind' IN ('SEARCH_RESULT','PROPOSAL') "
            "AND jsonb_array_length(r.result -> 'turn' -> 'response' -> 'photoIds') > 0 "
            f"AND ({match}) ORDER BY (r.result -> 'turn' -> 'response' -> 'reply' ->> 'sequenceNo')::bigint {order} LIMIT %s", params,
        ).fetchall()
        return [checkpoint_from_turn(row["request_id"], row["turn"]) for row in rows]

    def save(self, record, transaction, *, result_type=None):
        if record.operation_input["action_type"] == "CONFIRM_ALIAS":
            return  # Ánh xạ đã nằm trong processing_request_aliases.
        result = record.result
        if "execution" in result:
            self._write_execution(record, transaction)
        elif "turn" in result:
            update_request(
                transaction,
                record.owner_id,
                record.request_id,
                status="SUCCEEDED",
                result_type="message",
                result_ref=UUID(result["turn"]["response"]["reply"]["messageId"]),
                result_patch={"turn": result["turn"]},
            )
        else:
            succeeded = 200 <= record.http_status < 300
            update_request(
                transaction,
                record.owner_id,
                record.request_id,
                status="SUCCEEDED" if succeeded else "FAILED",
                result_patch={
                    "error": None if succeeded else result["error"],
                    "http_response": {"status": record.http_status, "body": result},
                },
            )

    @contextmanager
    def proposal_lock(self, owner_id, proposal_id, version):
        """Khóa phiên trên connection riêng, giữ xuyên các giao dịch đơn vị của confirm/retry."""
        key = f"proposal:{owner_id}:{proposal_id}:{version}"
        with self.pool.connection() as connection:
            connection.execute("SELECT pg_advisory_lock(hashtextextended(%s, 18))", (key,))
            try:
                yield
            finally:
                connection.execute("SELECT pg_advisory_unlock(hashtextextended(%s, 18))", (key,))

    def bind_proposal(self, record, transaction):
        # begin đã ghi (owner, proposal, version) dưới chỉ mục duy nhất; chỉ kiểm lại.
        proposal = record.operation_input["proposal"]
        official = self.find_proposal(
            record.owner_id, UUID(proposal["id"]), proposal["version"], transaction
        )
        if official is None or official.request_id != record.request_id:
            raise _conflict("Phiên bản đã có yêu cầu chính thức.")

    def update_execution(self, record, transaction):
        row = transaction.execute(
            "SELECT * FROM processing_requests WHERE owner_id = %s AND request_id = %s FOR UPDATE",
            (record.owner_id, record.request_id),
        ).fetchone()
        if (
            row is None
            or row["input_hash"] != record.fingerprint
            or row["input"] != record.operation_input
        ):
            raise _conflict("Đầu vào yêu cầu đã thay đổi.")
        resumed = (
            row["status"] in {"PARTIAL", "FAILED"}
            and record.result["execution"]["status"] == "RUNNING"
        )
        if resumed:
            update_request(
                transaction, record.owner_id, record.request_id, status="RUNNING", retry=True
            )
            return
        self._write_execution(record, transaction, row)

    def _write_execution(self, record, transaction, row=None):
        if row is None:
            row = transaction.execute(
                "SELECT * FROM processing_requests WHERE owner_id = %s AND request_id = %s",
                (record.owner_id, record.request_id),
            ).fetchone()
        status, ref, kind, items, error = self._execution_result(
            row, record.result["execution"], "album"
        )
        update_request(
            transaction,
            record.owner_id,
            record.request_id,
            status=status,
            result_ref=ref,
            result_type=kind,
            result_patch={"items": items, "error": error, "turn": record.result.get("turn")},
        )
