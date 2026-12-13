"""Nghiệp vụ thư viện ảnh: giữ chỗ quota, nhận từng tệp, xem ảnh, cấp URL (U006, U007, U015).

Không giữ giao dịch DB khi gọi Storage. Luồng một mục tải lên:
  1. Giao dịch ngắn: khóa mục, nếu cần giữ chỗ lại thì khóa users và kiểm quota, đặt UPLOADING.
  2. Ngoài giao dịch: kiểm số byte, giải mã ảnh, ghi bản gốc + thumbnail vào Storage.
  3. Giao dịch ngắn: khóa users rồi mục, cấp tên không trùng, ghi photos + image_jobs + used_bytes,
     chuyển mục sang STORED và ghi tiến độ yêu cầu. Lỗi ở bước 3 thì xóa tệp vừa ghi và trả giữ chỗ.
Mục đã STORED gửi lại cùng byte (SHA-256) trả cùng photoId; khác byte trả 409.
"""

from __future__ import annotations

import base64
import json
import re
from contextlib import AbstractContextManager
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import BinaryIO, Protocol
from uuid import UUID, uuid4

import psycopg

from api.core.requests import begin_request, update_request
from . import repository as repo
from .cleanup import DEFAULT_BACKOFF_SECONDS, CleanupReaper, CleanupScheduler
from .errors import (
    LibraryError,
    database_unavailable,
    idempotency_conflict,
    invalid_cursor,
    invalid_image,
    invalid_upload,
    item_conflict,
    item_not_found,
    photo_not_found,
    quota_exceeded,
    storage_unavailable,
    too_large,
)
from .images import CheckedImage, check_image, make_thumbnail
from .requests_port import UploadRequests, default_upload_requests
from .storage import StorageError, StorageGateway

VIETNAM_TZ = timezone(timedelta(hours=7))
ALLOWED_EXTENSIONS = (".jpg", ".jpeg", ".png")
MAX_ITEMS_PER_REQUEST = 100
UPLOAD_STALE_SECONDS = 600  # Mục UPLOADING quá 10 phút (giờ DB) coi như luồng cũ đã chết.
_BAD_NAME = re.compile(r"[\\/\x00-\x1f\x7f]")
_RETRYABLE_CODES = {"STORAGE_UNAVAILABLE", "DATABASE_UNAVAILABLE"}
_ITEM_STATUS = {
    "RESERVED": "PENDING",
    "UPLOADING": "UPLOADING",
    "STORED": "STORED",
    "CLEANUP_PENDING": "FAILED",
    "FAILED": "FAILED",
}


class UnitOfWork(Protocol):
    """Cùng hình dạng với PostgresUnitOfWork của Cương: transaction() trả connection dict_row."""

    def transaction(self, *, read_only: bool = False) -> AbstractContextManager: ...


@dataclass(frozen=True)
class LibraryConfig:
    upload_max_file_bytes: int = 20 * 1024 * 1024
    signed_url_ttl_seconds: int = 600
    max_image_pixels: int = 64_000_000
    upload_stale_seconds: int = UPLOAD_STALE_SECONDS
    cleanup_interval_seconds: float = 30.0
    cleanup_lease_seconds: int = 120
    cleanup_backoff_seconds: tuple[int, ...] = DEFAULT_BACKOFF_SECONDS

    @classmethod
    def from_env(cls, env) -> LibraryConfig:
        return cls(
            upload_max_file_bytes=int(env.get("UPLOAD_MAX_FILE_BYTES") or cls.upload_max_file_bytes),
            signed_url_ttl_seconds=int(env.get("SIGNED_URL_TTL_SECONDS") or cls.signed_url_ttl_seconds),
            max_image_pixels=int(env.get("WORKER_MAX_IMAGE_PIXELS") or cls.max_image_pixels),
        )


def _iso(value: datetime | None) -> str | None:
    return value.astimezone(VIETNAM_TZ).isoformat() if value else None


def photo_view(row: dict) -> dict:
    """DTO LibraryPhoto: không trả storage_key, thumbnail_key hay tọa độ."""
    return {
        "photoId": str(row["photo_id"]),
        "name": row["name"],
        "sizeBytes": row["size_bytes"],
        "lifecycle": row["lifecycle"],
        "metadataStatus": row["metadata_status"],
        "ocrStatus": row["ocr_status"],
        "embeddingStatus": row["embedding_status"],
        "uploadedAt": _iso(row["uploaded_at"]),
        "capturedAt": _iso(row["captured_at"]),
        "provinceCode": row["province_code"],
        "thumbnailAvailable": row["thumbnail_key"] is not None,
        "isFavorite": row["is_favorite"],
    }


def _item_error(item: dict) -> dict | None:
    if item["status"] not in ("FAILED", "CLEANUP_PENDING") or not item["last_error"]:
        return None
    code, _, message = item["last_error"].partition(": ")
    return {"code": code, "message": message or "Không thể lưu mục này.", "retryable": code in _RETRYABLE_CODES}


def item_view(item: dict) -> dict:
    return {
        "itemId": str(item["item_id"]),
        "name": item["stored_name"],
        "sizeBytes": item["expected_bytes"],
        "status": _ITEM_STATUS[item["status"]],
        "photoId": str(item["photo_id_history"]) if item["status"] == "STORED" else None,
        "error": _item_error(item),
    }


def validate_items(items: list[dict], max_file_bytes: int) -> list[dict]:
    if not 1 <= len(items) <= MAX_ITEMS_PER_REQUEST:
        raise invalid_upload(f"Mỗi lần tải 1–{MAX_ITEMS_PER_REQUEST} ảnh.")
    seen: set[UUID] = set()
    files = []
    for item in items:
        name = str(item["name"]).strip()
        if not name or len(name) > 255 or _BAD_NAME.search(name) or name in (".", ".."):
            raise invalid_upload("Tên ảnh không hợp lệ.")
        if not name.lower().endswith(ALLOWED_EXTENSIONS):
            raise invalid_upload("Chỉ nhận tệp .jpg, .jpeg hoặc .png.")
        item_id = UUID(str(item["itemId"]))
        if item_id in seen:
            raise invalid_upload("itemId bị trùng trong lô.")
        seen.add(item_id)
        size = int(item["sizeBytes"])
        if size <= 0:
            raise invalid_upload("sizeBytes phải lớn hơn 0.")
        if size > max_file_bytes:
            raise too_large()
        files.append({"item_id": str(item_id), "name": name, "size_bytes": size})
    return files


class LibraryService:
    def __init__(
        self,
        uow: UnitOfWork,
        storage: StorageGateway,
        config: LibraryConfig | None = None,
        requests: UploadRequests | None = None,
    ):
        self.uow = uow
        self.storage = storage
        self.config = config or LibraryConfig()
        self.requests = requests or default_upload_requests()
        self.cleanup = CleanupReaper(
            uow,
            storage,
            stale_seconds=self.config.upload_stale_seconds,
            lease_seconds=self.config.cleanup_lease_seconds,
            backoff_seconds=self.config.cleanup_backoff_seconds,
            on_release=self._sync_request,
        )

    # ------------------------------------------------------------------ giữ chỗ
    def reserve_upload(self, owner_id: UUID, request_id: UUID, items: list[dict]) -> dict:
        files = validate_items(items, self.config.upload_max_file_bytes)
        snapshot = {
            "targets": [{"target_type": "upload", "target_id_history": f["item_id"]} for f in files],
            "parameters": {"files": files},
            "proposal": None,
        }
        with self.uow.transaction() as conn:
            owner = repo.lock_owner(conn, owner_id)
            if owner is None:
                raise item_not_found()
            _, created = self.requests.begin(conn, owner_id, request_id, snapshot)
            if created:
                if repo.item_ids_taken(conn, owner_id, [UUID(f["item_id"]) for f in files]):
                    raise idempotency_conflict()
                usage = repo.quota(conn, owner_id)
                total = sum(f["size_bytes"] for f in files)
                if usage["usedBytes"] + usage["reservedBytes"] + total > usage["limitBytes"]:
                    raise quota_exceeded()  # Giao dịch rollback: không giữ chỗ, không lưu yêu cầu.
                repo.insert_reserved_items(conn, owner_id, request_id, files)
            return self._batch(conn, owner_id, request_id)

    def _batch(self, conn, owner_id: UUID, request_id: UUID) -> dict:
        items = repo.request_items(conn, owner_id, request_id)
        statuses = {item["status"] for item in items}
        if statuses == {"STORED"}:
            status = "SUCCEEDED"
        elif statuses & {"RESERVED", "UPLOADING"}:
            status = "RUNNING"
        elif "STORED" in statuses:
            status = "PARTIAL"
        else:
            status = "FAILED"
        return {
            "requestId": str(request_id),
            "status": status,
            "items": [item_view(item) for item in items],
            "quota": repo.quota(conn, owner_id),
        }

    def _sync_request(self, conn, owner_id: UUID, request_id: UUID, *, retry: bool = False) -> None:
        batch = self._batch(conn, owner_id, request_id)
        items = []
        for position, item in enumerate(batch["items"], 1):
            stored = item["status"] == "STORED"
            failed = item["status"] == "FAILED"
            items.append(
                {
                    "position": position,
                    "target_type": "upload",
                    "target_id_history": item["itemId"],
                    "status": "SUCCEEDED" if stored else "FAILED" if failed else "PENDING",
                    "error": item["error"] if failed else None,
                    "error_code": item["error"]["code"] if failed and item["error"] else None,
                    "can_retry": not stored and (
                        not failed or bool(item["error"] and item["error"]["retryable"])
                    ),
                }
            )
        self.requests.update(conn, owner_id, request_id, batch["status"], items, retry=retry)

    # ------------------------------------------------------------------ nhận tệp
    def upload_item(
        self, owner_id: UUID, request_id: UUID, item_id: UUID, body: BinaryIO, size: int, sha256: str
    ) -> dict:
        item, attempt = self._claim_item(owner_id, request_id, item_id, size, sha256)
        if attempt is None:
            return item  # Gửi lại mục đã STORED cùng byte: trả kết quả cũ.
        original_key, thumbnail_key = item["storage_key"], item["_thumbnail_key"]
        if size != item["expected_bytes"]:
            self._fail_item(owner_id, request_id, item, attempt, invalid_image(), written=False)
        try:
            checked = check_image(body, declared_name=item["stored_name"], max_pixels=self.config.max_image_pixels)
        except LibraryError as error:
            self._fail_item(owner_id, request_id, item, attempt, error, written=False)
        try:
            self.storage.put(original_key, body, checked.content_type)
        except StorageError:
            # Có thể đã ghi một phần: coi như đã ghi để việc dọn của lượt này xử lý.
            self._fail_item(owner_id, request_id, item, attempt, storage_unavailable(), written=True)
        try:
            self.storage.put(thumbnail_key, _Bytes(make_thumbnail(body)), "image/jpeg")
        except Exception:  # noqa: BLE001 - thiếu thumbnail không làm hỏng ảnh gốc (T2 §3.3.22).
            self.storage.delete(thumbnail_key)  # Gỡ phần có thể đã ghi; key vẫn nằm trong việc dọn của lượt.
            thumbnail_key = None
        try:
            return self._commit_item(owner_id, request_id, item, attempt, checked, thumbnail_key, sha256)
        except LibraryError as error:
            self._fail_item(owner_id, request_id, item, attempt, error, written=True)
        except psycopg.Error:
            return self._resolve_commit_error(owner_id, request_id, item, attempt)

    def _claim_item(self, owner_id, request_id, item_id, size, sha256):
        """Cấp attempt_id mới và key riêng cho lượt này; gài việc dọn trong cùng giao dịch."""
        with self.uow.transaction(read_only=True) as conn:
            peek = repo.get_item(conn, owner_id, request_id, item_id)
        if peek is not None and peek["status"] == "CLEANUP_PENDING":
            self.cleanup.process_item(owner_id, item_id)  # Người dùng gửi lại: thử dọn ngay.
        superseded = None
        with self.uow.transaction() as conn:
            if repo.lock_owner(conn, owner_id) is None:
                raise item_not_found()
            item = repo.get_item(conn, owner_id, request_id, item_id, lock=True)
            if item is None:
                raise item_not_found()
            if item["status"] == "STORED":
                if item["content_sha256"] != sha256 or size != item["stored_bytes"]:
                    raise item_conflict()
                photo = repo.get_photo(conn, owner_id, item["photo_id_history"])
                if photo is None:
                    raise item_conflict("Ảnh của mục này đã bị xóa.")
                return {
                    "requestId": str(request_id),
                    "itemId": str(item_id),
                    "photo": photo_view(photo),
                    "quota": repo.quota(conn, owner_id),
                }, None
            if item["status"] == "UPLOADING":
                stale = conn.execute(
                    "SELECT %s < clock_timestamp() - make_interval(secs => %s) AS stale",
                    (item["updated_at"], self.config.upload_stale_seconds),
                ).fetchone()["stale"]
                if not stale:
                    raise item_conflict("Mục đang được truyền ở kết nối khác.")
                superseded = item["attempt_id"]  # Lượt cũ đã chết: key của nó được dọn, không đụng lượt mới.
            if item["status"] == "CLEANUP_PENDING":
                raise storage_unavailable("Mục đang dọn tệp của lần lỗi trước; thử lại sau.")
            retry = False
            if item["status"] == "FAILED":
                usage = repo.quota(conn, owner_id)
                if usage["usedBytes"] + usage["reservedBytes"] + item["expected_bytes"] > usage["limitBytes"]:
                    raise quota_exceeded()
                retry = True
            if superseded is not None:
                self.cleanup.make_due(conn, superseded)
            attempt = uuid4()
            original_key, thumbnail_key = repo.attempt_keys(
                owner_id, item["photo_id_history"], attempt, item["stored_name"]
            )
            item = repo.set_item(
                conn,
                owner_id,
                item_id,
                status="UPLOADING",
                attempt_id=attempt,
                storage_key=original_key,
                thumbnail_key=None,
                reserved_bytes=item["expected_bytes"],
                last_error=None,
                cleanup=_json({"original_deleted": False, "thumbnail_deleted": False}),
            )
            self.cleanup.arm(conn, owner_id, item_id, attempt, [original_key, thumbnail_key])
            self._sync_request(
                conn, owner_id, request_id, retry=retry and self._request_terminal(conn, owner_id, request_id)
            )
        return {**item, "_thumbnail_key": thumbnail_key}, attempt

    @staticmethod
    def _request_terminal(conn, owner_id, request_id) -> bool:
        row = conn.execute(
            "SELECT status FROM processing_requests WHERE owner_id = %s AND request_id = %s", (owner_id, request_id)
        ).fetchone()
        return row is not None and row["status"] in ("PARTIAL", "FAILED")

    def _commit_item(self, owner_id, request_id, item, attempt, checked: CheckedImage, thumbnail_key, sha256):
        lost = False
        with self.uow.transaction() as conn:
            repo.lock_owner(conn, owner_id)
            current = repo.get_item(conn, owner_id, request_id, item["item_id"], lock=True)
            if current is None or current["status"] != "UPLOADING" or current["attempt_id"] != attempt:
                lost = True
            else:
                # All photo commits for this owner already hold the user-row lock.
                if repo.has_content(conn, owner_id, sha256):
                    raise LibraryError(409, "DUPLICATE_IMAGE", "Ảnh này đã có trong thư viện của bạn.")
                name = repo.unique_name(conn, owner_id, current["stored_name"])
                photo = repo.insert_photo_and_jobs(
                    conn,
                    owner_id=owner_id,
                    photo_id=current["photo_id_history"],
                    name=name,
                    item=current,
                    checked=checked,
                    thumbnail_key=thumbnail_key,
                )
                repo.set_item(
                    conn,
                    owner_id,
                    current["item_id"],
                    status="STORED",
                    reserved_bytes=0,
                    stored_bytes=current["expected_bytes"],
                    photo_id=photo["photo_id"],
                    stored_name=name,
                    content_sha256=sha256,
                    thumbnail_key=thumbnail_key,
                )
                self.cleanup.mark_done(conn, attempt)  # Key của lượt thắng thuộc ảnh, không bao giờ bị dọn.
                self._sync_request(conn, owner_id, request_id)
                result = {
                    "requestId": str(request_id),
                    "itemId": str(current["item_id"]),
                    "photo": photo_view(photo),
                    "quota": repo.quota(conn, owner_id),
                }
        if lost:
            # Lượt này đã bị tiếp quản/rào: chỉ dọn key trong namespace của chính nó.
            with self.uow.transaction() as conn:
                self.cleanup.make_due(conn, attempt)
            self.cleanup.process(attempt, force=True)
            raise item_conflict("Mục đã được một lượt truyền khác tiếp quản.")
        return result

    def _resolve_commit_error(self, owner_id, request_id, item, attempt) -> dict:
        """DB lỗi quanh lúc commit: phân biệt commit đã thành công (mất phản hồi) với chưa commit."""
        try:
            with self.uow.transaction(read_only=True) as conn:
                current = repo.get_item(conn, owner_id, request_id, item["item_id"])
                if current is not None and current["status"] == "STORED" and current["attempt_id"] == attempt:
                    photo = repo.get_photo(conn, owner_id, current["photo_id_history"])
                    if photo is not None:
                        return {
                            "requestId": str(request_id),
                            "itemId": str(current["item_id"]),
                            "photo": photo_view(photo),
                            "quota": repo.quota(conn, owner_id),
                        }
        except psycopg.Error:
            # Chưa biết kết quả: không xóa gì. Việc dọn ARMED sẽ quyết định sau khi lượt bị coi là chết.
            raise database_unavailable() from None
        self._fail_item(owner_id, request_id, item, attempt, database_unavailable(), written=True)

    def _fail_item(self, owner_id, request_id, item, attempt, error: LibraryError, *, written: bool) -> None:
        """Ghi lỗi mục rồi ném error SAU khi giao dịch commit (ném trong giao dịch sẽ rollback trạng thái).

        Chưa ghi Storage: FAILED và trả giữ chỗ ngay. Đã (hoặc có thể đã) ghi: CLEANUP_PENDING, việc dọn
        đến hạn ngay và được chạy inline; giữ chỗ chỉ được trả khi xóa xong (có thể bởi luồng nền sau đó).
        """
        message = f"{error.code}: {error.message}"
        with self.uow.transaction() as conn:
            repo.lock_owner(conn, owner_id)
            current = repo.get_item(conn, owner_id, request_id, item["item_id"], lock=True)
            owned = current is not None and current["status"] == "UPLOADING" and current["attempt_id"] == attempt
            if owned and not written:
                repo.set_item(
                    conn,
                    owner_id,
                    item["item_id"],
                    status="FAILED",
                    reserved_bytes=0,
                    last_error=message,
                    cleanup=_json({"original_deleted": True, "thumbnail_deleted": True}),
                )
                self.cleanup.mark_done(conn, attempt)
                self._sync_request(conn, owner_id, request_id)
            elif owned:
                repo.set_item(conn, owner_id, item["item_id"], status="CLEANUP_PENDING", last_error=message)
                self.cleanup.make_due(conn, attempt)
                self._sync_request(conn, owner_id, request_id)
            elif written:
                self.cleanup.make_due(conn, attempt)  # Đã bị tiếp quản: chỉ dọn key của lượt này.
        if written:
            self.cleanup.process(attempt, force=True)
        raise error

    def retry_cleanup(self, owner_id: UUID, request_id: UUID, item_id: UUID) -> bool:
        """Dọn ngay các việc còn mở của một mục; True nếu mục không còn CLEANUP_PENDING."""
        self.cleanup.process_item(owner_id, item_id)
        with self.uow.transaction(read_only=True) as conn:
            item = repo.get_item(conn, owner_id, request_id, item_id)
        return item is not None and item["status"] != "CLEANUP_PENDING"

    def start_cleanup(self) -> CleanupScheduler:
        """Luồng nền dọn CLEANUP_PENDING/lượt bị bỏ dở; router tự gọi qua lifespan."""
        scheduler = CleanupScheduler(self.cleanup, self.config.cleanup_interval_seconds, self.resume_deletions)
        scheduler.start()
        return scheduler

    # ------------------------------------------------------------------ đọc
    def quota(self, owner_id: UUID) -> dict:
        with self.uow.transaction(read_only=True) as conn:
            return repo.quota(conn, owner_id)

    def get_photo(self, owner_id: UUID, photo_id: UUID) -> dict:
        with self.uow.transaction(read_only=True) as conn:
            row = repo.get_photo(conn, owner_id, photo_id)
        if row is None:
            raise photo_not_found()
        return photo_view(row)

    def edit_photo(self, owner_id, photo_id, name, favorite):
        if name is None and favorite is None:
            raise invalid_upload("Chọn tên ảnh hoặc trạng thái yêu thích.")
        if name is not None:
            name = name.strip()
            if not name or _BAD_NAME.search(name) or name in (".", ".."):
                raise invalid_upload("Tên ảnh không hợp lệ.")
        with self.uow.transaction() as conn:
            repo.lock_owner(conn, owner_id)
            current = repo.get_photo(conn, owner_id, photo_id)
            if current is None:
                raise photo_not_found()
            if name is not None and current["name"] != name and conn.execute(
                "SELECT 1 FROM photos WHERE owner_id=%s AND name=%s", (owner_id, name)
            ).fetchone():
                raise LibraryError(409, "PHOTO_NAME_TAKEN", "Đã có ảnh mang tên này.")
            row = conn.execute(
                "UPDATE photos SET name=COALESCE(%s,name), is_favorite=COALESCE(%s,is_favorite)"
                " WHERE owner_id=%s AND photo_id=%s AND lifecycle='ACTIVE' RETURNING *",
                (name, favorite, owner_id, photo_id),
            ).fetchone()
            if row is None:
                raise photo_not_found()
            return photo_view(row)

    def delete_photo(self, owner_id, photo_id, request_id):
        with self.uow.transaction() as conn:
            request, _ = begin_request(conn, owner_id, request_id, "DELETE_PHOTO", {"photoId": str(photo_id)})
            if request["status"] == "SUCCEEDED":
                return {"photoId": str(photo_id)}
            row = conn.execute("SELECT lifecycle,deletion_request_id FROM photos WHERE owner_id=%s"
                               " AND photo_id=%s FOR UPDATE", (owner_id, photo_id)).fetchone()
            if not row:
                raise photo_not_found()
            if row["lifecycle"] == "DELETING" and row["deletion_request_id"] != request_id:
                raise LibraryError(409, "DELETE_IN_PROGRESS", "Ảnh đang được xóa.", True)
            conn.execute("UPDATE photos SET lifecycle='DELETING', deletion_request_id=%s,"
                         " delete_progress=COALESCE(delete_progress,'{}'::jsonb) WHERE photo_id=%s",
                         (request_id, photo_id))
        self.finish_delete(owner_id, photo_id, request_id)
        return {"photoId": str(photo_id)}

    def finish_delete(self, owner_id, photo_id, request_id):
        with self.uow.transaction(read_only=True) as conn:
            row = conn.execute("SELECT storage_key,thumbnail_key FROM photos WHERE owner_id=%s"
                               " AND photo_id=%s AND deletion_request_id=%s",
                               (owner_id, photo_id, request_id)).fetchone()
        if not row:
            return  # Another caller completed the same deletion.
        for key in (row["storage_key"], row["thumbnail_key"]):
            if key and not self.storage.delete(key):
                raise storage_unavailable("Ảnh đang được xóa. Hệ thống sẽ kiểm tra và tiếp tục.")
        with self.uow.transaction() as conn:
            repo.lock_owner(conn, owner_id)
            removed = conn.execute("DELETE FROM photos WHERE owner_id=%s AND photo_id=%s"
                                   " AND deletion_request_id=%s RETURNING size_bytes",
                                   (owner_id, photo_id, request_id)).fetchone()
            if removed:
                conn.execute("UPDATE users SET used_bytes=used_bytes-%s WHERE user_id=%s",
                             (removed["size_bytes"], owner_id))
                update_request(conn, owner_id, request_id, status="SUCCEEDED")

    def resume_deletions(self):
        with self.uow.transaction(read_only=True) as conn:
            pending = conn.execute("SELECT owner_id,photo_id,deletion_request_id FROM photos"
                                   " WHERE lifecycle='DELETING' ORDER BY photo_id").fetchall()
        for row in pending:
            try:
                self.finish_delete(row["owner_id"], row["photo_id"], row["deletion_request_id"])
            except LibraryError as exc:
                if not exc.retryable:
                    raise

    def list_photos(self, owner_id: UUID, cursor: str | None, limit: int, collection="all") -> dict:
        after = _decode_cursor(cursor, owner_id, collection) if cursor else None
        with self.uow.transaction(read_only=True) as conn:
            rows = repo.list_photos(conn, owner_id, limit + 1, after, collection)
        page = rows[:limit]
        next_cursor = _encode_cursor(owner_id, page[-1], collection) if len(rows) > limit else None
        return {"items": [photo_view(row) for row in page], "nextCursor": next_cursor}

    def photo_url(self, owner_id: UUID, photo_id: UUID, variant: str) -> dict:
        with self.uow.transaction(read_only=True) as conn:
            row = repo.get_photo(conn, owner_id, photo_id)
        if row is None:
            raise photo_not_found("Ảnh hoặc thumbnail không khả dụng.")
        key = row["storage_key"] if variant == "original" else row["thumbnail_key"]
        if key is None:
            raise photo_not_found("Ảnh hoặc thumbnail không khả dụng.")
        ttl = self.config.signed_url_ttl_seconds
        expires_at = datetime.now(VIETNAM_TZ) + timedelta(seconds=ttl)  # Ước lượng sớm hơn hạn thật.
        url = self.storage.sign(key, ttl)
        return {
            "photoId": str(photo_id),
            "variant": variant,
            "url": url,
            "name": row["name"],
            "expiresAt": expires_at.replace(microsecond=0).isoformat(),
        }


class PostgresPhotoAccess:
    """PhotoReadPort/PhotoAccessPort cho Album/Tác nhân (Quân) và PhotoUrlSigner.

    Chạy trên connection giao dịch của bên gọi; FOR SHARE giữ ảnh không bị đánh dấu xóa tới commit.
    error_factory cho phép bên gọi nhận đúng lớp lỗi của mình (ví dụ AlbumError PHOTO_UNAVAILABLE/404).
    """

    def __init__(self, error_factory=None, service: LibraryService | None = None):
        self.error_factory = error_factory or (lambda: LibraryError(404, "PHOTO_UNAVAILABLE", "Ảnh không khả dụng."))
        self.service = service

    def require_available(self, owner_id, photo_ids, transaction) -> None:
        wanted = set(photo_ids)
        if len(repo.active_ids(transaction, owner_id, list(wanted), lock=True)) != len(wanted):
            raise self.error_factory()

    def available_ids(self, owner_id, photo_ids, transaction) -> set[UUID]:
        return repo.active_ids(transaction, owner_id, list(set(photo_ids)), lock=False)

    def sign(self, owner_id, photo_id, variant: str = "thumbnail") -> dict:
        if self.service is None:
            raise RuntimeError("Cần LibraryService để ký URL.")
        return self.service.photo_url(owner_id, photo_id, variant)


class _Bytes:
    """BinaryIO tối thiểu cho StorageGateway.put."""

    def __init__(self, data: bytes):
        self._data = data
        self._pos = 0

    def seek(self, position: int, whence: int = 0) -> int:
        self._pos = position
        return position

    def read(self, size: int = -1) -> bytes:
        chunk = self._data[self._pos :] if size < 0 else self._data[self._pos : self._pos + size]
        self._pos += len(chunk)
        return chunk


def _json(value: dict):
    from psycopg.types.json import Jsonb

    return Jsonb(value)


def _encode_cursor(owner_id: UUID, row: dict, collection="all") -> str:
    raw = json.dumps({"o": str(owner_id), "c": collection, "t": row["uploaded_at"].isoformat(), "p": str(row["photo_id"])})
    return base64.urlsafe_b64encode(raw.encode()).decode().rstrip("=")


def _decode_cursor(cursor: str, owner_id: UUID, collection="all") -> tuple[datetime, UUID]:
    try:
        padded = cursor + "=" * (-len(cursor) % 4)
        data = json.loads(base64.urlsafe_b64decode(padded.encode()))
        if data["o"] != str(owner_id) or data.get("c", "all") != collection:
            raise ValueError
        return datetime.fromisoformat(data["t"]), UUID(data["p"])
    except (ValueError, KeyError, TypeError, json.JSONDecodeError):
        raise invalid_cursor() from None
