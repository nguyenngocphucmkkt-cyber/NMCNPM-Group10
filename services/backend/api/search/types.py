from datetime import date, datetime
from typing import Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, model_validator


class Wire(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Criteria(Wire):
    contentText: str | None = Field(default=None, min_length=1, max_length=4096)
    ocrKeyword: str | None = Field(default=None, min_length=1, max_length=4096)
    timeType: Literal["CAPTURED", "UPLOADED"] = "UPLOADED"
    dateFrom: date | None = None
    dateTo: date | None = None
    provinceCode: str | None = Field(default=None, min_length=1, max_length=20)

    @model_validator(mode="after")
    def validate_conditions(self):
        if not any((self.contentText, self.ocrKeyword, self.dateFrom, self.dateTo, self.provinceCode)):
            raise ValueError("Hãy nhập ít nhất một điều kiện tìm kiếm.")
        if self.dateFrom and self.dateTo and self.dateFrom > self.dateTo:
            raise ValueError("Ngày kết thúc phải bằng hoặc sau ngày bắt đầu.")
        return self


class SearchInput(Wire):
    requestId: UUID
    criteria: Criteria
    allowPartial: bool = False


class Item(Wire):
    photoId: UUID
    position: int
    available: bool


class Page(Wire):
    searchId: UUID | None
    historySaved: bool = True
    status: Literal["COMPLETE", "PARTIAL", "EMPTY"]
    missing: list[str]
    items: list[Item]
    total: int
    nextOffset: int | None


class Record(Wire):
    searchId: UUID
    createdAt: datetime
    criteria: Criteria
    status: str


class Failure(Exception):
    def __init__(self, code, message, status=422, retryable=False, retry_after=None):
        super().__init__(message)
        self.code, self.status = code, status
        self.retryable, self.retry_after = retryable, retry_after
