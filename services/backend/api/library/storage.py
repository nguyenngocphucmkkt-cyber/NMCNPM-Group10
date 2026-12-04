"""StorageGateway: ghi/xóa/ký URL trong bucket riêng tư.

SupabaseStorageGateway gọi Storage REST API bằng khóa máy chủ (chỉ ở Backend).
InMemoryStorageGateway là FAKE cho test/dev, không được dùng làm bằng chứng tích hợp Storage.
"""

from __future__ import annotations

from typing import BinaryIO, Protocol
from urllib.parse import quote, urlparse

import httpx

from .errors import storage_unavailable


class StorageError(Exception):
    """Lỗi Storage đã phân loại; retryable cho biết có nên cho client thử lại."""

    def __init__(self, reason: str, retryable: bool = True):
        super().__init__(reason)
        self.retryable = retryable


class StorageGateway(Protocol):
    def put(self, key: str, data: BinaryIO, content_type: str) -> None: ...
    def delete(self, key: str) -> bool: ...  # True nếu đã xóa hoặc vốn không tồn tại.
    def sign(self, key: str, ttl_seconds: int) -> str: ...


class SupabaseStorageGateway:
    def __init__(self, supabase_url: str, service_key: str, bucket: str, *, client: httpx.Client | None = None):
        if urlparse(supabase_url).scheme != "https" or not service_key or not bucket or "/" in bucket:
            raise ValueError("Cần SUPABASE_URL HTTPS, khóa máy chủ và bucket hợp lệ.")
        self._root = supabase_url.rstrip("/") + "/storage/v1"
        self._bucket = quote(bucket, safe="")
        headers = {"apikey": service_key}
        if not service_key.startswith("sb_secret_"):
            headers["Authorization"] = f"Bearer {service_key}"
        self._client = client or httpx.Client(timeout=httpx.Timeout(60, connect=5), follow_redirects=False)
        self._headers = headers

    def _object_url(self, key: str) -> str:
        return f"{self._root}/object/{self._bucket}/{quote(key, safe='/')}"

    def put(self, key: str, data: BinaryIO, content_type: str) -> None:
        data.seek(0)
        try:
            response = self._client.post(
                self._object_url(key),
                content=data.read(),
                headers={**self._headers, "Content-Type": content_type, "x-upsert": "true"},
            )
        except httpx.HTTPError:
            raise StorageError("Không kết nối được Storage.") from None
        if response.status_code not in (200, 201):
            raise StorageError(f"Storage trả HTTP {response.status_code}.", response.status_code >= 500)

    def delete(self, key: str) -> bool:
        try:
            response = self._client.request(
                "DELETE",
                f"{self._root}/object/{self._bucket}",
                json={"prefixes": [key]},
                headers=self._headers,
            )
        except httpx.HTTPError:
            return False
        return response.status_code in (200, 204, 404)

    def sign(self, key: str, ttl_seconds: int) -> str:
        try:
            response = self._client.post(
                f"{self._root}/object/sign/{self._bucket}/{quote(key, safe='/')}",
                json={"expiresIn": ttl_seconds},
                headers=self._headers,
            )
        except httpx.HTTPError:
            raise storage_unavailable("Không thể cấp URL lúc này.") from None
        if response.status_code != 200:
            raise storage_unavailable("Không thể cấp URL lúc này.")
        signed = response.json().get("signedURL") or response.json().get("signedUrl")
        if not isinstance(signed, str) or not signed:
            raise storage_unavailable("Storage không trả URL ký.")
        return signed if signed.startswith("https://") else self._root + "/" + signed.lstrip("/")


class InMemoryStorageGateway:
    """FAKE Storage trong bộ nhớ. fail_puts/fail_deletes để giả lập sự cố."""

    def __init__(self):
        self.objects: dict[str, tuple[bytes, str]] = {}
        self.fail_puts: set[str] = set()  # Hậu tố key sẽ lỗi khi put, ví dụ "original.jpg".
        self.fail_deletes = False

    def put(self, key: str, data: BinaryIO, content_type: str) -> None:
        if any(key.endswith(suffix) for suffix in self.fail_puts):
            raise StorageError("fake: put lỗi")
        data.seek(0)
        self.objects[key] = (data.read(), content_type)

    def delete(self, key: str) -> bool:
        if self.fail_deletes:
            return False
        self.objects.pop(key, None)
        return True

    def sign(self, key: str, ttl_seconds: int) -> str:
        if key not in self.objects:
            raise storage_unavailable("fake: không có tệp")
        return f"https://storage.invalid/fake-signed/{quote(key)}?ttl={ttl_seconds}"
