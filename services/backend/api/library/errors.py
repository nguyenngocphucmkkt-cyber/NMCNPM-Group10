"""Lỗi của module thư viện theo hợp đồng {code, message, retryable}.

LibraryError là HTTPException có detail đúng ba khóa, nên handler HTTPException trong
api/main.py của Cương trả nguyên body mà không cần đăng ký handler mới.
"""

from __future__ import annotations

from fastapi import HTTPException


class LibraryError(HTTPException):
    def __init__(self, status: int, code: str, message: str, retryable: bool = False):
        super().__init__(status_code=status, detail={"code": code, "message": message, "retryable": retryable})
        self.code = code
        self.message = message
        self.retryable = retryable

    def body(self) -> dict:
        return dict(self.detail)


def invalid_upload(message: str = "Tên hoặc danh sách itemId không hợp lệ.") -> LibraryError:
    return LibraryError(422, "INVALID_UPLOAD", message)


def idempotency_conflict() -> LibraryError:
    return LibraryError(409, "IDEMPOTENCY_CONFLICT", "Mã yêu cầu đã được dùng với đầu vào khác.")


def quota_exceeded() -> LibraryError:
    return LibraryError(507, "QUOTA_EXCEEDED", "Không đủ dung lượng còn lại.")


def too_large() -> LibraryError:
    return LibraryError(413, "UPLOAD_TOO_LARGE", "Tệp vượt giới hạn.")


def item_not_found() -> LibraryError:
    return LibraryError(404, "UPLOAD_ITEM_NOT_FOUND", "Không tìm thấy mục tải lên.")


def item_conflict(message: str = "Mục đang được truyền hoặc đã lưu với byte khác.") -> LibraryError:
    return LibraryError(409, "UPLOAD_ITEM_CONFLICT", message)


def invalid_image(message: str = "Ảnh hỏng hoặc số byte khác sizeBytes đã khai báo.") -> LibraryError:
    return LibraryError(422, "INVALID_IMAGE", message)


def unsupported_media() -> LibraryError:
    return LibraryError(415, "UNSUPPORTED_MEDIA_TYPE", "Chỉ nhận JPEG/PNG.")


def photo_not_found(message: str = "Không tìm thấy ảnh có thể truy cập.") -> LibraryError:
    return LibraryError(404, "PHOTO_NOT_FOUND", message)


def storage_unavailable(message: str = "Storage tạm thời không sẵn sàng.") -> LibraryError:
    return LibraryError(503, "STORAGE_UNAVAILABLE", message, True)


def database_unavailable(message: str = "Chưa kết nối được dữ liệu.") -> LibraryError:
    return LibraryError(503, "DATABASE_UNAVAILABLE", message, True)


def invalid_cursor() -> LibraryError:
    return LibraryError(422, "INVALID_CURSOR", "Cursor không hợp lệ.")
