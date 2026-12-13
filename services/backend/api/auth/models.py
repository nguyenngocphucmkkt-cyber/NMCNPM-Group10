import re
from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, SecretStr, field_validator, model_validator


class LoginInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: str = Field(max_length=254)
    password: SecretStr = Field(min_length=1, max_length=1024)

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value):
        if not isinstance(value, str):
            raise ValueError("Email không hợp lệ.")
        value = value.strip().lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
            raise ValueError("Email không hợp lệ.")
        return value


class RefreshInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    refreshToken: SecretStr = Field(min_length=1, max_length=512)


class TokenResponse(BaseModel):
    sessionId: UUID
    accessToken: str
    refreshToken: str
    tokenType: Literal["Bearer"] = "Bearer"
    accessExpiresAt: datetime
    refreshExpiresAt: datetime


class MeResponse(BaseModel):
    userId: UUID
    email: str
    displayName: str
    hasPassword: bool
    googleLinked: bool


class LogoutResponse(BaseModel):
    loggedOut: Literal[True] = True


class RegisterInput(LoginInput):
    requestId: UUID
    displayName: str = Field(min_length=1, max_length=100)
    passwordConfirmation: SecretStr = Field(min_length=1, max_length=1024)

    @field_validator("displayName", mode="before")
    @classmethod
    def trim_name(cls, value):
        if isinstance(value, str) and any(ord(c) < 32 or ord(c) == 127 for c in value):
            raise ValueError("Tên không chứa ký tự điều khiển.")
        return value.strip() if isinstance(value, str) else value

    @field_validator("email")
    @classmethod
    def registration_email(cls, value):
        if any(ord(c) < 32 or ord(c) == 127 for c in value):
            raise ValueError("Email không hợp lệ.")
        return value

    @model_validator(mode="after")
    def registration_password(self):
        password = self.password.get_secret_value()
        if len(password) < 8 or not all(
            (
                any(c.isupper() for c in password),
                any(c.islower() for c in password),
                any(c.isdigit() for c in password),
            )
        ):
            raise ValueError("Mật khẩu cần ít nhất 8 ký tự, có chữ hoa, chữ thường và số.")
        if password != self.passwordConfirmation.get_secret_value():
            raise ValueError("Mật khẩu xác nhận không khớp.")
        return self


class RegistrationResendInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    challengeId: UUID
    requestId: UUID


class RegistrationVerifyInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    challengeId: UUID
    code: SecretStr = Field(min_length=6, max_length=6)

    @field_validator("code")
    @classmethod
    def numeric_code(cls, value):
        if not re.fullmatch(r"[0-9]{6}", value.get_secret_value()):
            raise ValueError("Mã xác thực gồm 6 chữ số.")
        return value


class RegistrationChallenge(BaseModel):
    challengeId: UUID
    email: str
    expiresAt: datetime
    resendAvailableAt: datetime


class RegistrationComplete(BaseModel):
    registered: Literal[True] = True


class GoogleLoginInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    idToken: SecretStr = Field(min_length=1, max_length=16384)


class GoogleLinkInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    linkChallengeId: UUID
    password: SecretStr = Field(min_length=1, max_length=1024)


class LinkRequiredResponse(BaseModel):
    code: Literal["LINK_REQUIRED"] = "LINK_REQUIRED"
    message: str = "Email này đã có tài khoản. Nhập mật khẩu để liên kết Google."
    retryable: Literal[False] = False
    linkChallengeId: UUID
    maskedEmail: str
    expiresAt: datetime
