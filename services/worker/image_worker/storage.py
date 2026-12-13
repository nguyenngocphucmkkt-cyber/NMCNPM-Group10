"""Đọc tệp ảnh gốc từ Supabase Storage. Worker chỉ đọc, không ghi hay xóa tệp.

Lưu ý quyền (T2 §3.1.5): khóa máy chủ Supabase không giới hạn chỉ đọc; việc "chỉ đọc"
ở đây là phân công trong mã, không phải quyền Storage bảo đảm.
"""

from __future__ import annotations

from typing import Protocol
from urllib.parse import quote, urlparse

import httpx

from .errors import (
    IMAGE_TOO_LARGE,
    STORAGE_FORBIDDEN,
    STORAGE_NOT_FOUND,
    STORAGE_UNAVAILABLE,
    WORKER_CONFIG,
    ProcessingError,
)


class StorageReader(Protocol):
    def read(self, storage_key: str, max_bytes: int) -> bytes: ...


def _auth_headers(service_key: str) -> dict[str, str]:
    # Cùng quy ước với storage_setup.py của Cương: khóa sb_secret_ chỉ đi trong apikey,
    # khóa service_role kiểu cũ (JWT) cần thêm Authorization: Bearer.
    headers = {"apikey": service_key}
    if not service_key.startswith("sb_secret_"):
        headers["Authorization"] = f"Bearer {service_key}"
    return headers


class SupabaseStorageReader:
    def __init__(
        self,
        supabase_url: str,
        service_key: str,
        bucket: str,
        *,
        timeout_seconds: float = 30.0,
        transport: httpx.BaseTransport | None = None,
    ):
        if urlparse(supabase_url).scheme != "https" or not service_key or not bucket or "/" in bucket:
            raise ProcessingError(WORKER_CONFIG, "Cần SUPABASE_URL HTTPS, khóa máy chủ và bucket hợp lệ.")
        self._base = supabase_url.rstrip("/") + "/storage/v1/object/" + quote(bucket, safe="")
        self._client = httpx.Client(
            timeout=httpx.Timeout(timeout_seconds, connect=5.0),
            headers=_auth_headers(service_key),
            transport=transport,
            follow_redirects=False,
        )

    def close(self) -> None:
        self._client.close()

    def read(self, storage_key: str, max_bytes: int) -> bytes:
        if not storage_key or storage_key.startswith("/") or ".." in storage_key.split("/"):
            raise ProcessingError(STORAGE_NOT_FOUND, "storage_key không hợp lệ.")
        url = self._base + "/" + quote(storage_key, safe="/")
        try:
            with self._client.stream("GET", url) as response:
                if response.status_code == 200:
                    chunks: list[bytes] = []
                    total = 0
                    for chunk in response.iter_bytes():
                        total += len(chunk)
                        if total > max_bytes:
                            raise ProcessingError(IMAGE_TOO_LARGE, "Tệp trong Storage lớn hơn giới hạn đọc.")
                        chunks.append(chunk)
                    return b"".join(chunks)
                status = response.status_code
        except httpx.TimeoutException:
            raise ProcessingError(STORAGE_UNAVAILABLE, "Storage quá thời gian chờ.", True) from None
        except httpx.TransportError:
            raise ProcessingError(STORAGE_UNAVAILABLE, "Không kết nối được Storage.", True) from None
        # Supabase có thể trả 400 kèm "not_found" cho đối tượng không tồn tại.
        if status in (400, 404):
            raise ProcessingError(STORAGE_NOT_FOUND, f"Không tìm thấy tệp gốc (HTTP {status}).")
        if status in (401, 403):
            raise ProcessingError(STORAGE_FORBIDDEN, f"Không có quyền đọc tệp (HTTP {status}).")
        raise ProcessingError(
            STORAGE_UNAVAILABLE, f"Storage lỗi HTTP {status}.", status >= 500 or status == 429
        )
