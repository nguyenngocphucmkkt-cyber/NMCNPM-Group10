"""Adapter for the RequestStore protocol proposed on feature/assistant-albums.

record_factory may be api.albums.ports.RequestRecord when that module is merged.
No imports or file changes in another owner's module are required here.
"""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any
from uuid import UUID

from api.core.errors import ApiError, request_not_found
from api.core.requests import TERMINAL, begin_request, get_request, update_request, validate_error

EXECUTION_FIELDS = frozenset({"requestId", "status", "resultRef", "items", "error"})
RESULT_TYPES = {
    "CREATE_ALBUM": "album",
    "CREATE_EMPTY_ALBUM": "album",
    "CREATE_ALBUM_FROM_RESULTS": "album",
    "SEARCH": "search",
    "SEND_MESSAGE": "message",
}


@dataclass(frozen=True)
class CachedRequestRecord:
    owner_id: UUID
    request_id: UUID
    fingerprint: str
    operation_input: dict
    result: dict | None = None
    http_status: int | None = None


class PostgresRequestStore:
    def __init__(self, record_factory: Callable[..., Any] = CachedRequestRecord):
        self.record_factory = record_factory

    def _record(self, row):
        response = row["result"].get("http_response")
        return self.record_factory(
            owner_id=row["owner_id"],
            request_id=row["request_id"],
            fingerprint=row["input_hash"],
            operation_input=row["input"],
            result=response["body"] if response else None,
            http_status=response["status"] if response else None,
        )

    def begin(self, owner_id, request_id, operation_input, transaction):
        """Reserve first; callers return/replay record.result only AFTER their transaction commits."""
        proposal = operation_input.get("proposal")
        parameters = operation_input.get("parameters", {})
        row, created = begin_request(
            transaction,
            owner_id,
            request_id,
            operation_input["action_type"],
            operation_input,
            proposal_id=UUID(str(proposal["id"])) if proposal else None,
            proposal_version=proposal["version"] if proposal else None,
            conversation_id=UUID(str(parameters["conversation_id"]))
            if parameters.get("conversation_id")
            else None,
        )
        record = self._record(row)
        if not created and record.result is None:
            error = ApiError(
                409, "REQUEST_IN_PROGRESS", "Yêu cầu đã được nhận; hãy tra cứu tiến độ.", True
            )
            # Returning a non-executable result lets the caller commit the alias before
            # responding with 409. Raising here would roll that reservation back.
            return self.record_factory(
                owner_id=record.owner_id,
                request_id=record.request_id,
                fingerprint=record.fingerprint,
                operation_input=record.operation_input,
                result=error.body(),
                http_status=error.status,
            )
        return record

    def get(self, owner_id, request_id, transaction):
        return self._record(get_request(transaction, owner_id, request_id))

    def find_proposal(self, owner_id, proposal_id, version, transaction):
        row = transaction.execute(
            """SELECT * FROM processing_requests WHERE owner_id = %s
               AND proposal_id = %s AND proposal_version = %s""",
            (owner_id, proposal_id, version),
        ).fetchone()
        return self._record(row) if row else None

    def save(self, record, transaction, *, result_type=None):
        if not isinstance(record.result, dict) or type(record.http_status) is not int:
            raise ValueError("Phải có cả kết quả và HTTP status trước khi lưu phản hồi.")
        if record.result.get("code") == "REQUEST_IN_PROGRESS":
            raise ValueError("Không ghi phản hồi đang xử lý thành kết quả cuối của request.")
        row = transaction.execute(
            "SELECT * FROM processing_requests WHERE owner_id = %s AND request_id = %s FOR UPDATE",
            (record.owner_id, record.request_id),
        ).fetchone()
        if row is None:
            raise request_not_found()
        if row["input_hash"] != record.fingerprint or row["input"] != record.operation_input:
            raise ApiError(409, "IDEMPOTENCY_CONFLICT", "Đầu vào yêu cầu đã thay đổi.")
        response = {"status": record.http_status, "body": record.result}
        previous = row["result"].get("http_response")
        if previous:
            if previous != response:
                raise ApiError(409, "RESULT_ALREADY_ASSIGNED", "Phản hồi đã được lưu trước đó.")
            return
        body = record.result
        if "status" in body:
            status, ref, kind, items, error = self._execution_result(row, body, result_type)
        else:
            if record.http_status == 202:
                raise ValueError("Phản hồi 202 cần ExecutionResult để mô tả đúng tiến độ.")
            success = 200 <= record.http_status < 300
            error = None if success else validate_error(body)
            items = [
                item
                if item["status"] in {"SUCCEEDED", "UNAVAILABLE"}
                else {
                    **item,
                    "status": "SUCCEEDED" if success else "FAILED",
                    "error": error,
                    "error_code": None if success else error["code"],
                    "can_retry": bool(error and error["retryable"]),
                }
                for item in row["result"]["items"]
            ]
            ref, kind = row["result_ref"], row["result_type"]
            album = body.get("album")
            if success and isinstance(album, dict) and album.get("albumId"):
                ref, kind = UUID(str(album["albumId"])), "album"
            status = "SUCCEEDED" if success else ("PARTIAL" if ref else "FAILED")
        update_request(
            transaction,
            record.owner_id,
            record.request_id,
            status=status,
            result_ref=ref,
            result_type=kind,
            result_patch={"items": items, "error": error, "http_response": response},
        )

    @staticmethod
    def _execution_result(row, body, result_type):
        if not EXECUTION_FIELDS.issubset(body) or body["status"] not in TERMINAL | {"RUNNING"}:
            raise ValueError("Phản hồi phải đúng cấu trúc ExecutionResult.")
        if UUID(str(body["requestId"])) != row["request_id"] or not isinstance(body["items"], list):
            raise ValueError("ExecutionResult phải thuộc request chính thức và có danh sách items.")
        error = validate_error(body["error"])
        items = []
        for item in body["items"]:
            item_error = validate_error(item["error"])
            items.append(
                {
                    "position": item["position"],
                    "target_type": item["targetType"],
                    "target_id_history": str(UUID(str(item["targetId"]))),
                    "status": item["status"],
                    "error": item_error,
                    "error_code": item_error["code"] if item_error else None,
                    "can_retry": item["canRetry"],
                }
            )
        ref = UUID(str(body["resultRef"])) if body["resultRef"] is not None else None
        if ref is None and row["result_ref"] is not None:
            raise ApiError(409, "RESULT_ALREADY_ASSIGNED", "Không được bỏ mã kết quả đã lưu.")
        kind = None
        if ref is not None:
            kind = result_type or row["result_type"] or RESULT_TYPES.get(row["request_type"])
            if kind not in {"album", "search", "message"}:
                raise ValueError("Cần chỉ rõ result_type cho loại thao tác có resultRef này.")
        return body["status"], ref, kind, items, error
