"""Idempotency primitives for module services. Call inside their business transaction.

Lock order: users, domain proposal if applicable, processing_requests, business rows.
Callbacks must only do database work, never external I/O while holding these locks.
"""

import hashlib
import json
from uuid import UUID

from psycopg.types.json import Jsonb

from api.core.errors import ApiError, request_not_found

TERMINAL = frozenset({"SUCCEEDED", "PARTIAL", "FAILED"})
ITEM_STATES = frozenset({"PENDING", "SUCCEEDED", "FAILED", "UNAVAILABLE"})
SECRET_FIELDS = frozenset({"password", "passwordhash", "accesstoken", "refreshtoken", "idtoken"})


def _assert_public(value):
    if isinstance(value, dict):
        for key, child in value.items():
            if key.replace("_", "").lower() in SECRET_FIELDS:
                raise ValueError("Không lưu bí mật xác thực trong yêu cầu nghiệp vụ.")
            _assert_public(child)
    elif isinstance(value, list):
        for child in value:
            _assert_public(child)


def validate_error(error):
    if error is not None and (
        not isinstance(error, dict)
        or set(error) != {"code", "message", "retryable"}
        or not isinstance(error["code"], str)
        or not isinstance(error["message"], str)
        or not isinstance(error["retryable"], bool)
    ):
        raise ValueError("error phải theo hợp đồng code, message, retryable.")
    return error


def _progress_conflict():
    return ApiError(
        409,
        "REQUEST_PROGRESS_CONFLICT",
        "Tiến độ không khớp yêu cầu hoặc thay đổi mục đã hoàn tất.",
    )


def normalize_items(items, targets):
    """Validate the immutable target list and normalize legacy error_code-only items."""
    if not isinstance(items, list) or len(items) != len(targets):
        raise _progress_conflict()
    normalized = []
    for position, (item, target) in enumerate(zip(items, targets, strict=True), 1):
        if not isinstance(item, dict):
            raise _progress_conflict()
        try:
            target_id = str(UUID(str(item["target_id_history"])))
            expected_id = str(UUID(str(target["target_id_history"])))
        except (KeyError, ValueError, AttributeError):
            raise _progress_conflict() from None
        if (
            type(item.get("position")) is not int
            or item["position"] != position
            or item.get("target_type") != target["target_type"]
            or item["target_type"] not in {"photo", "album", "upload"}
            or target_id != expected_id
            or item.get("status") not in ITEM_STATES
            or not isinstance(item.get("can_retry"), bool)
        ):
            raise _progress_conflict()
        error = validate_error(item.get("error"))
        code = item.get("error_code")
        if code is not None and not isinstance(code, str):
            raise _progress_conflict()
        if error is not None:
            if code is not None and code != error["code"]:
                raise _progress_conflict()
            code = error["code"]
        elif code is not None:
            error = {
                "code": code,
                "message": "Không thể xử lý mục này.",
                "retryable": item["can_retry"],
            }
        if (item["status"] in {"SUCCEEDED", "UNAVAILABLE"} and item["can_retry"]) or (
            item["status"] == "SUCCEEDED" and error is not None
        ):
            raise _progress_conflict()
        normalized.append(
            {
                **item,
                "position": position,
                "target_id_history": target_id,
                "error": error,
                "error_code": code,
            }
        )
    return normalized


def canonical_input(operation: str, snapshot: dict) -> tuple[dict, str]:
    _assert_public(snapshot)
    body = json.loads(json.dumps(snapshot, allow_nan=False, default=str))
    if body.get("action_type", operation) != operation:
        raise ValueError("action_type phải khớp loại thao tác.")
    body.setdefault("action_type", operation)
    encoded = json.dumps(
        body,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    )
    return body, hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def get_request(conn, owner_id: UUID, request_id: UUID) -> dict:
    row = conn.execute(
        """SELECT r.* FROM processing_requests r WHERE r.owner_id = %s AND
           (r.request_id = %s OR r.request_id = (
               SELECT canonical_request_id FROM processing_request_aliases
               WHERE owner_id = %s AND alias_request_id = %s))""",
        (owner_id, request_id, owner_id, request_id),
    ).fetchone()
    if row is None:
        raise request_not_found()
    return row


def begin_request(
    conn,
    owner_id,
    request_id,
    operation,
    snapshot,
    *,
    proposal_id=None,
    proposal_version=None,
    conversation_id=None,
) -> tuple[dict, bool]:
    """Return the canonical row and whether it was created. Caller owns the transaction."""
    if not conn.info.transaction_status.name == "INTRANS":
        raise RuntimeError("begin_request phải chạy trong giao dịch nghiệp vụ.")
    body, digest = canonical_input(operation, snapshot)
    if (proposal_id is None) != (proposal_version is None):
        raise ValueError("proposal_id và proposal_version phải cùng có hoặc cùng trống.")
    owner = conn.execute(
        "SELECT user_id FROM users WHERE user_id = %s FOR UPDATE", (owner_id,)
    ).fetchone()
    if owner is None:
        raise request_not_found()
    existing = conn.execute(
        "SELECT * FROM processing_requests WHERE owner_id = %s AND request_id = %s FOR UPDATE",
        (owner_id, request_id),
    ).fetchone()
    if existing is None:
        existing = conn.execute(
            """SELECT r.* FROM processing_requests r JOIN processing_request_aliases a
               ON (r.owner_id, r.request_id) = (a.owner_id, a.canonical_request_id)
               WHERE a.owner_id = %s AND a.alias_request_id = %s FOR UPDATE OF r""",
            (owner_id, request_id),
        ).fetchone()
    if existing is None and proposal_id is not None:
        existing = conn.execute(
            """SELECT * FROM processing_requests WHERE owner_id = %s
               AND proposal_id = %s AND proposal_version = %s FOR UPDATE""",
            (owner_id, proposal_id, proposal_version),
        ).fetchone()
    if existing:
        if (
            existing["input_hash"] != digest
            or existing["input"] != body
            or existing["request_type"] != operation
            or existing["proposal_id"] != proposal_id
            or existing["proposal_version"] != proposal_version
            or existing["result"].get("request_context", {}).get("conversation_id")
            != (str(conversation_id) if conversation_id else None)
        ):
            raise ApiError(409, "IDEMPOTENCY_CONFLICT", "Mã yêu cầu đã được dùng với đầu vào khác.")
        if existing["request_id"] != request_id:
            conn.execute(
                """INSERT INTO processing_request_aliases(owner_id, alias_request_id, canonical_request_id)
                            VALUES (%s, %s, %s) ON CONFLICT DO NOTHING""",
                (owner_id, request_id, existing["request_id"]),
            )
        return existing, False
    items = [
        {"position": i, **target, "status": "PENDING", "error_code": None, "can_retry": True}
        for i, target in enumerate(body.get("targets", []), 1)
    ]
    row = conn.execute(
        """INSERT INTO processing_requests
           (owner_id, request_id, request_type, input, input_hash, status, result,
            proposal_id, proposal_version, conversation_id)
           VALUES (%s, %s, %s, %s, %s, 'RUNNING', %s, %s, %s, %s) RETURNING *""",
        (
            owner_id,
            request_id,
            operation,
            Jsonb(body),
            digest,
            Jsonb(
                {
                    "items": items,
                    "error_code": None,
                    "turn": None,
                    "request_context": {
                        "conversation_id": str(conversation_id) if conversation_id else None
                    },
                }
            ),
            proposal_id,
            proposal_version,
            conversation_id,
        ),
    ).fetchone()
    return row, True


def update_request(
    conn,
    owner_id,
    request_id,
    *,
    status,
    result_patch=None,
    result_type=None,
    result_ref=None,
    retry=False,
) -> dict:
    """Persist progress with its business write; event_version is the durable SSE cursor."""
    if not conn.info.transaction_status.name == "INTRANS":
        raise RuntimeError("update_request phải chạy trong giao dịch nghiệp vụ.")
    if status not in TERMINAL | {"RUNNING"}:
        raise ValueError("Trạng thái yêu cầu không hợp lệ.")
    patch = result_patch or {}
    _assert_public(patch)
    if "error" in patch:
        error = validate_error(patch["error"])
        patch = {**patch, "error_code": error["code"] if error else None}
    old = conn.execute(
        "SELECT * FROM processing_requests WHERE owner_id = %s AND request_id = %s FOR UPDATE",
        (owner_id, request_id),
    ).fetchone()
    if old is None:
        raise request_not_found()
    targets = old["input"].get("targets", [])
    previous_items = normalize_items(old["result"]["items"], targets)
    if retry:
        if old["status"] not in {"PARTIAL", "FAILED"} or status != "RUNNING":
            raise ApiError(
                409, "REQUEST_STATE_CONFLICT", "Yêu cầu không ở trạng thái cho phép thử lại."
            )
        error = old["result"].get("error") or {}
        if not any(item["can_retry"] for item in previous_items) and not error.get("retryable"):
            raise ApiError(
                409, "REQUEST_NOT_RETRYABLE", "Yêu cầu không còn phần được phép thử lại."
            )
        resumed_items = [
            {**item, "status": "PENDING", "error": None, "error_code": None}
            if item["can_retry"]
            else item
            for item in previous_items
        ]
        patch = {**patch, "error": None, "error_code": None, "http_response": None}
        patch.setdefault("items", resumed_items)
    elif old["status"] != "RUNNING" and status != old["status"]:
        raise ApiError(
            409,
            "REQUEST_STATE_CONFLICT",
            "Chỉ thao tác retry rõ ràng được mở lại yêu cầu chưa hoàn tất.",
        )
    items = normalize_items(patch.get("items", previous_items), targets)
    for before, after in zip(previous_items, items, strict=True):
        if before["status"] in {"SUCCEEDED", "UNAVAILABLE"} and before != after:
            raise _progress_conflict()
    patch = {**patch, "items": items}
    if old["result_ref"] is not None:
        if result_ref is not None and (old["result_ref"], old["result_type"]) != (
            result_ref,
            result_type,
        ):
            raise ApiError(409, "RESULT_ALREADY_ASSIGNED", "Yêu cầu đã gắn với kết quả khác.")
        result_ref, result_type = old["result_ref"], old["result_type"]
    merged = {**old["result"], **patch}
    if status == "SUCCEEDED" and (
        any(item["status"] != "SUCCEEDED" for item in items)
        or merged.get("error") is not None
        or merged.get("error_code") is not None
    ):
        raise _progress_conflict()
    if status == "FAILED" and (
        result_ref is not None or any(item["status"] == "SUCCEEDED" for item in items)
    ):
        raise _progress_conflict()
    return conn.execute(
        """UPDATE processing_requests SET status = %s, result = result || %s,
           result_type = %s, result_ref = %s, event_version = event_version + 1,
           updated_at = clock_timestamp() WHERE owner_id = %s AND request_id = %s RETURNING *""",
        (status, Jsonb(patch), result_type, result_ref, owner_id, request_id),
    ).fetchone()


def resume_request(conn, owner_id, request_id):
    """Caller revalidates permissions/scope first; only one explicit retry may reopen a request."""
    return update_request(conn, owner_id, request_id, status="RUNNING", retry=True)


def request_view(row: dict) -> dict:
    items = [
        {
            "position": item["position"],
            "targetType": item["target_type"],
            "targetId": item["target_id_history"],
            "status": item["status"],
            "error": item.get("error")
            or (
                {
                    "code": item["error_code"],
                    "message": "Không thể xử lý mục này.",
                    "retryable": item["can_retry"],
                }
                if item.get("error_code")
                else None
            ),
            "canRetry": item["can_retry"],
        }
        for item in row["result"]["items"]
    ]
    code = row["result"].get("error_code")
    error = row["result"].get("error")
    return {
        "requestId": str(row["request_id"]),
        "status": row["status"],
        "resultRef": str(row["result_ref"]) if row["result_ref"] else None,
        "items": items,
        "error": error
        or (
            {
                "code": code,
                "message": "Yêu cầu chưa hoàn tất.",
                "retryable": any(i["canRetry"] for i in items),
            }
            if code
            else None
        ),
    }
