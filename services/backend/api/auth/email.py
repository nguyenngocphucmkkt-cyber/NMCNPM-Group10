"""Registration email gateway; no credentials, message bodies or provider errors are logged."""

from typing import Protocol
from uuid import UUID

import httpx

from api.core.errors import ApiError


class EmailSender(Protocol):
    def send_registration_code(self, email: str, code: str, delivery_id: UUID) -> None: ...


class ResendEmailSender:
    def __init__(self, settings, *, transport=None):
        self.settings = settings
        self.transport = transport

    def send_registration_code(self, email: str, code: str, delivery_id: UUID) -> None:
        key = self.settings.resend_api_key
        sender = self.settings.email_from
        if not key or not sender or "example.com" in sender or "xxxx" in key.get_secret_value():
            raise ApiError(
                503, "EMAIL_NOT_CONFIGURED", "Dịch vụ gửi email chưa được cấu hình.", True
            )
        try:
            with httpx.Client(
                timeout=10, transport=self.transport, follow_redirects=False
            ) as client:
                response = client.post(
                    "https://api.resend.com/emails",
                    headers={
                        "Authorization": "Bearer " + key.get_secret_value(),
                        "Idempotency-Key": "registration/" + str(delivery_id),
                    },
                    json={
                        "from": sender,
                        "to": [email],
                        "subject": "Mã xác thực đăng ký tài khoản Ảnh cá nhân",
                        "text": f"Mã xác thực của bạn là {code}. Mã có hiệu lực 5 phút. "
                        "Không chia sẻ mã này với người khác. Nếu bạn không đăng ký, hãy bỏ qua email này.",
                    },
                )
                response.raise_for_status()
                if not isinstance(response.json().get("id"), str):
                    raise ValueError("missing delivery ID")
        except (httpx.HTTPError, ValueError, AttributeError):
            raise ApiError(
                503, "EMAIL_DELIVERY_FAILED", "Chưa gửi được mã xác thực. Vui lòng thử lại.", True
            ) from None
