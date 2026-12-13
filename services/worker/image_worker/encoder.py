"""Client HTTP gọi dịch vụ mô hình dùng chung để mã hóa ảnh.

Giao thức đã đối chiếu contracts/model.yaml của Huy tại e625945 (xem README):
    POST {MODEL_SERVICE_URL}/encode/image
    Content-Type: image/jpeg | image/png, thân là byte ảnh.
    200 -> {"vector": [1024 số thực], "model": str, "revision": str}
    Lỗi -> {"code": str, "message": str, "retryable": bool}; OOM là MODEL_OUT_OF_MEMORY.

Client chỉ gọi URL loopback đã cấu hình, không gửi ảnh tới bên thứ ba. Không log
byte ảnh, vector hoặc thân phản hồi. transport có thể tiêm để test bằng fake.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from urllib.parse import urlparse

import httpx

from .errors import (
    MODEL_BAD_RESPONSE,
    MODEL_MISMATCH,
    MODEL_OUT_OF_MEMORY,
    MODEL_REJECTED_INPUT,
    MODEL_TIMEOUT,
    MODEL_UNAVAILABLE,
    WORKER_CONFIG,
    ProcessingError,
)

_LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "::1"}
_MAX_RESPONSE_BYTES = 512 * 1024  # 1024 số float dạng JSON chỉ khoảng 25 KB.


@dataclass(frozen=True)
class EncodingResult:
    vector: tuple[float, ...]
    model_name: str
    model_version: str


@dataclass(frozen=True)
class ExpectedModel:
    name: str
    revision: str
    dimension: int = 1024


def validate_service_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme != "http" or parsed.hostname not in _LOOPBACK_HOSTS:
        raise ProcessingError(
            WORKER_CONFIG, "MODEL_SERVICE_URL phải là http loopback (ví dụ http://127.0.0.1:8002)."
        )
    return url.rstrip("/")


def validate_encoding(payload: object, expected: ExpectedModel) -> EncodingResult:
    """Kiểm tra vector hữu hạn, đúng số chiều, đúng model/revision trước khi cho ghi DB."""
    if not isinstance(payload, dict):
        raise ProcessingError(MODEL_BAD_RESPONSE, "Phản hồi không phải JSON object.")
    vector = payload.get("vector")
    model = payload.get("model")
    revision = payload.get("revision")
    if not isinstance(vector, list):
        raise ProcessingError(MODEL_BAD_RESPONSE, "Thiếu vector.")
    if len(vector) != expected.dimension:
        raise ProcessingError(MODEL_BAD_RESPONSE, f"Vector có {len(vector)} chiều, cần {expected.dimension}.")
    values: list[float] = []
    for value in vector:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ProcessingError(MODEL_BAD_RESPONSE, "Vector chứa phần tử không phải số.")
        number = float(value)
        if not math.isfinite(number):
            raise ProcessingError(MODEL_BAD_RESPONSE, "Vector chứa NaN hoặc vô cực.")
        values.append(number)
    if model != expected.name or revision != expected.revision:
        raise ProcessingError(
            MODEL_MISMATCH,
            "Model/revision của dịch vụ khác định danh được worker chấp nhận.",
        )
    return EncodingResult(vector=tuple(values), model_name=model, model_version=revision)


class ModelServiceClient:
    def __init__(
        self,
        base_url: str,
        expected: ExpectedModel,
        *,
        timeout_seconds: float = 60.0,
        connect_timeout_seconds: float = 3.0,
        transport: httpx.BaseTransport | None = None,
    ):
        if not expected.revision or expected.revision.startswith("<"):
            raise ProcessingError(WORKER_CONFIG, "Chưa cấu hình MODEL_REVISION đã kiểm chứng.")
        if not 0 < timeout_seconds <= 300:
            raise ProcessingError(WORKER_CONFIG, "Timeout gọi mô hình phải trong (0, 300] giây.")
        self.base_url = validate_service_url(base_url)
        self.expected = expected
        self._client = httpx.Client(
            timeout=httpx.Timeout(timeout_seconds, connect=connect_timeout_seconds),
            transport=transport,
            follow_redirects=False,
            trust_env=False,  # Không đi qua proxy hệ thống cho lời gọi loopback.
        )

    def close(self) -> None:
        self._client.close()

    def encode_image(self, image_bytes: bytes, content_type: str) -> EncodingResult:
        try:
            response = self._client.post(
                self.base_url + "/encode/image",
                content=image_bytes,
                headers={"Content-Type": content_type, "Accept": "application/json"},
            )
        except httpx.TimeoutException:
            raise ProcessingError(MODEL_TIMEOUT, "Dịch vụ mô hình quá thời gian chờ.", True) from None
        except httpx.TransportError:
            raise ProcessingError(MODEL_UNAVAILABLE, "Không kết nối được dịch vụ mô hình.", True) from None
        if len(response.content) > _MAX_RESPONSE_BYTES:
            raise ProcessingError(MODEL_BAD_RESPONSE, "Phản hồi mô hình quá lớn.")
        if response.status_code == 200:
            try:
                payload = response.json()
            except ValueError:
                raise ProcessingError(MODEL_BAD_RESPONSE, "Phản hồi mô hình không phải JSON.") from None
            return validate_encoding(payload, self.expected)
        return self._error(response)

    @staticmethod
    def _error(response: httpx.Response):
        code = None
        retryable = None
        try:
            body = response.json()
            if isinstance(body, dict):
                code = body.get("code") if isinstance(body.get("code"), str) else None
                retryable = body.get("retryable") if isinstance(body.get("retryable"), bool) else None
        except ValueError:
            pass
        status = response.status_code
        if code == MODEL_OUT_OF_MEMORY:
            raise ProcessingError(MODEL_OUT_OF_MEMORY, "Dịch vụ mô hình thiếu bộ nhớ GPU.", False)
        if 400 <= status < 500 and status not in (408, 429):
            raise ProcessingError(MODEL_REJECTED_INPUT, f"Dịch vụ mô hình từ chối ảnh (HTTP {status}).")
        transient = status in (408, 429) or status >= 500
        raise ProcessingError(
            MODEL_UNAVAILABLE,
            f"Dịch vụ mô hình lỗi HTTP {status}" + (f" ({code})" if code else "") + ".",
            transient if retryable is None else (retryable and transient),
        )
