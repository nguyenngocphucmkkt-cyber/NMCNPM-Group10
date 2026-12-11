"""Google's official signature/audience/issuer/expiry verifier, with cached public certificates."""

import re
from dataclasses import dataclass
from datetime import UTC, datetime
from threading import Lock
from typing import Protocol

import cachecontrol
import requests
from google.auth import exceptions
from google.auth.transport.requests import Request
from google.oauth2 import id_token

from api.core.errors import ApiError


def invalid_google_token():
    return ApiError(401, "INVALID_GOOGLE_TOKEN", "Thông tin đăng nhập Google không hợp lệ.")


@dataclass(frozen=True)
class GoogleIdentity:
    subject: str
    email: str
    name: str
    expires_at: datetime


class GoogleTokenVerifier(Protocol):
    def verify(self, token: str) -> GoogleIdentity: ...


class GoogleIdTokenVerifier:
    def __init__(self, settings, *, request=None):
        self.audiences = tuple(
            value.strip()
            for value in settings.google_oauth_client_ids.split(",")
            if re.fullmatch(r"[A-Za-z0-9_-]+\.apps\.googleusercontent\.com", value.strip())
        )
        self.session = cachecontrol.CacheControl(requests.Session())
        self._http = request or Request(session=self.session)
        self._lock = Lock()

    def _request(self, *args, **kwargs):
        # Bound external calls, and serialize access to the shared requests/cache session.
        kwargs["timeout"] = min(kwargs.get("timeout") or 10, 10)
        with self._lock:
            return self._http(*args, **kwargs)

    def verify(self, token: str) -> GoogleIdentity:
        if not self.audiences:
            raise ApiError(
                503, "GOOGLE_NOT_CONFIGURED", "Đăng nhập Google chưa được cấu hình.", True
            )
        try:
            claims = id_token.verify_oauth2_token(
                token, self._request, audience=list(self.audiences)
            )
            subject, email = claims.get("sub"), claims.get("email")
            if (
                not isinstance(subject, str)
                or not 1 <= len(subject) <= 255
                or any(ord(c) < 32 for c in subject)
                or not isinstance(email, str)
                or len(email) > 254
                or claims.get("email_verified") is not True
                or claims.get("aud") not in self.audiences
            ):
                raise ValueError("invalid Google identity claims")
            email = email.strip().lower()
            if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) or any(
                ord(c) < 32 for c in email
            ):
                raise ValueError("invalid Google email")
            expires_at = datetime.fromtimestamp(claims["exp"], UTC)
            name = claims.get("name")
            name = name if isinstance(name, str) else email.split("@")[0]
            name = "".join(c for c in name if ord(c) >= 32).strip()[:100] or "Người dùng Google"
            return GoogleIdentity(subject, email, name, expires_at)
        except exceptions.TransportError:
            raise ApiError(
                503, "GOOGLE_UNAVAILABLE", "Chưa xác minh được Google. Vui lòng thử lại.", True
            ) from None
        except (ValueError, TypeError, KeyError, OverflowError, exceptions.GoogleAuthError):
            raise invalid_google_token() from None

    def close(self):
        self.session.close()
