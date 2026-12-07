"""Lỗi xử lý ảnh và quy tắc có được tự thử lại hay không.

Một bước lỗi luôn được báo bằng ProcessingError(code, reason, retryable). Hàng đợi
chỉ tự thử lại khi retryable=True và còn lượt (tối đa 3 lần tính cả lần đầu).
Lỗi tệp hỏng, thiếu quyền, thiếu tệp và MODEL_OUT_OF_MEMORY luôn retryable=False
theo T2 §3.1.4 và §3.3.24.
"""

from __future__ import annotations

# Lỗi tệp ảnh: không tự thử lại vì đọc lại cùng byte vẫn hỏng.
IMAGE_CORRUPT = "IMAGE_CORRUPT"
IMAGE_UNSUPPORTED = "IMAGE_UNSUPPORTED"
IMAGE_TOO_LARGE = "IMAGE_TOO_LARGE"

# Storage: thiếu quyền/thiếu tệp không tự thử lại; lỗi mạng/5xx thì có.
STORAGE_FORBIDDEN = "STORAGE_FORBIDDEN"
STORAGE_NOT_FOUND = "STORAGE_NOT_FOUND"
STORAGE_UNAVAILABLE = "STORAGE_UNAVAILABLE"

# OCR chạy trong tiến trình worker.
OCR_UNAVAILABLE = "OCR_UNAVAILABLE"
OCR_FAILED = "OCR_FAILED"

# Dịch vụ mô hình dùng chung.
MODEL_OUT_OF_MEMORY = "MODEL_OUT_OF_MEMORY"
MODEL_UNAVAILABLE = "MODEL_UNAVAILABLE"
MODEL_TIMEOUT = "MODEL_TIMEOUT"
MODEL_REJECTED_INPUT = "MODEL_REJECTED_INPUT"
MODEL_BAD_RESPONSE = "MODEL_BAD_RESPONSE"
MODEL_MISMATCH = "MODEL_MISMATCH"

# Hàng đợi và vận hành.
WORKER_LEASE_EXPIRED = "WORKER_LEASE_EXPIRED"
WORKER_CONFIG = "WORKER_CONFIG"
PHOTO_DELETING = "PHOTO_DELETING"
INTERNAL_ERROR = "INTERNAL_ERROR"

# Mã luôn không tự thử lại, kể cả khi nơi phát sinh báo retryable=True.
NEVER_RETRY = frozenset(
    {
        IMAGE_CORRUPT,
        IMAGE_UNSUPPORTED,
        IMAGE_TOO_LARGE,
        STORAGE_FORBIDDEN,
        STORAGE_NOT_FOUND,
        MODEL_OUT_OF_MEMORY,
        MODEL_REJECTED_INPUT,
        MODEL_BAD_RESPONSE,
        MODEL_MISMATCH,
        WORKER_CONFIG,
        PHOTO_DELETING,
    }
)

_MAX_REASON = 500


class ProcessingError(Exception):
    """Lỗi của một bước. reason là mô tả ngắn, không chứa byte ảnh, URL ký, token hay OCR."""

    def __init__(self, code: str, reason: str, retryable: bool = False):
        super().__init__(code, reason)
        self.code = code
        self.reason = reason[:_MAX_REASON]
        # Mã trong NEVER_RETRY luôn không tự thử lại, kể cả khi nơi phát sinh báo ngược lại.
        self.retryable = bool(retryable) and code not in NEVER_RETRY

    def __str__(self) -> str:
        return f"{self.code}: {self.reason} (retryable={self.retryable})"

    def __repr__(self) -> str:
        return f"ProcessingError({self.code!r}, retryable={self.retryable})"


def unexpected(exc: BaseException, *, step: str) -> ProcessingError:
    """Lỗi chưa phân loại: cho thử lại có giới hạn, chỉ ghi tên lớp lỗi để không lộ dữ liệu."""
    return ProcessingError(INTERNAL_ERROR, f"Lỗi chưa phân loại ở bước {step}: {type(exc).__name__}", True)
