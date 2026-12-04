"""Ghi tiến độ yêu cầu tải lên vào processing_requests (bảng 002 của Cương).

Khi nền Backend của Cương có mặt (api.core.requests), dùng đúng begin_request/update_request
để cùng quy tắc idempotency, alias và event_version cho SSE. Khi chạy riêng trên nhánh chưa có
nền (dev hiện tại), dùng LocalUploadRequests: bản tối giản cùng hành vi cần cho upload
(cùng mã + cùng đầu vào trả bản cũ, khác đầu vào 409; ghi trạng thái từng mục).
"""

from __future__ import annotations

import hashlib
import json
from typing import Protocol
from uuid import UUID

from psycopg.types.json import Jsonb

from .errors import idempotency_conflict

OPERATION = "UPLOAD_PHOTOS"


class UploadRequests(Protocol):
    def begin(self, conn, owner_id: UUID, request_id: UUID, snapshot: dict) -> tuple[dict, bool]: ...
    def update(
        self, conn, owner_id: UUID, request_id: UUID, status: str, items: list[dict], *, retry: bool = False
    ) -> None: ...


def canonical(snapshot: dict) -> tuple[dict, str]:
    body = {**snapshot, "action_type": OPERATION}
    encoded = json.dumps(body, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return json.loads(encoded), hashlib.sha256(encoded.encode("utf-8")).hexdigest()


class LocalUploadRequests:
    """Chỉ dùng khi chưa có api.core.requests. Khóa users trước như begin_request của Cương."""

    def begin(self, conn, owner_id, request_id, snapshot):
        body, digest = canonical(snapshot)
        conn.execute("SELECT 1 FROM users WHERE user_id = %s FOR UPDATE", (owner_id,))
        existing = conn.execute(
            "SELECT * FROM processing_requests WHERE owner_id = %s AND request_id = %s FOR UPDATE",
            (owner_id, request_id),
        ).fetchone()
        if existing:
            if existing["input_hash"] != digest or existing["request_type"] != OPERATION:
                raise idempotency_conflict()
            return existing, False
        items = [
            {"position": i, **target, "status": "PENDING", "error_code": None, "can_retry": True}
            for i, target in enumerate(body["targets"], 1)
        ]
        row = conn.execute(
            """INSERT INTO processing_requests (owner_id, request_id, request_type, input, input_hash, status, result)
               VALUES (%s, %s, %s, %s, %s, 'RUNNING', %s) RETURNING *""",
            (
                owner_id,
                request_id,
                OPERATION,
                Jsonb(body),
                digest,
                Jsonb({"items": items, "error_code": None, "turn": None}),
            ),
        ).fetchone()
        return row, True

    def update(self, conn, owner_id, request_id, status, items, *, retry=False):
        conn.execute(
            """UPDATE processing_requests SET status = %s, result = result || %s,
                      event_version = event_version + 1, updated_at = clock_timestamp()
               WHERE owner_id = %s AND request_id = %s""",
            (status, Jsonb({"items": items}), owner_id, request_id),
        )


class CoreUploadRequests:
    """Adapter tới api.core.requests của Cương (khi đã ghép nhánh nền)."""

    def __init__(self, core_requests_module):
        self.core = core_requests_module

    def begin(self, conn, owner_id, request_id, snapshot):
        try:
            return self.core.begin_request(conn, owner_id, request_id, OPERATION, snapshot)
        except Exception as exc:
            if getattr(exc, "code", None) == "IDEMPOTENCY_CONFLICT":
                raise idempotency_conflict() from None
            raise

    def update(self, conn, owner_id, request_id, status, items, *, retry=False):
        if retry:
            self.core.resume_request(conn, owner_id, request_id)
        self.core.update_request(conn, owner_id, request_id, status=status, result_patch={"items": items})


def default_upload_requests() -> UploadRequests:
    try:
        from api.core import requests as core_requests  # Nền của Cương, nếu đã ghép.
    except ImportError:
        return LocalUploadRequests()
    return CoreUploadRequests(core_requests)
