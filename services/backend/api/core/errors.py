from pydantic import BaseModel


class ErrorBody(BaseModel):
    code: str
    message: str
    retryable: bool


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str, retryable: bool = False):
        self.status = status
        self.code = code
        self.message = message
        self.retryable = retryable

    def body(self) -> dict:
        return {"code": self.code, "message": self.message, "retryable": self.retryable}


def invalid_session() -> ApiError:
    return ApiError(401, "INVALID_SESSION", "Phiên đăng nhập không còn hiệu lực.")


def request_not_found() -> ApiError:
    return ApiError(404, "REQUEST_NOT_FOUND", "Không tìm thấy yêu cầu.")
