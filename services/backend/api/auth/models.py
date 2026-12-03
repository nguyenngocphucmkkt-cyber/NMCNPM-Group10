import re
from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, SecretStr, field_validator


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
