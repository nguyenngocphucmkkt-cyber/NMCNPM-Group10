from datetime import date
from typing import Literal, Protocol
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


Task = Literal["SEARCH", "CREATE_ALBUM", "CREATE_EMPTY_ALBUM", "RENAME", "ADD_PHOTOS",
               "REMOVE_PHOTOS", "DELETE", "GET_INFO"]
MissingInfo = Literal["DESCRIPTION", "NEW_NAME", "PHOTOS", "ALBUM", "TIME", "LOCATION"]
Criterion = Literal["contentText", "ocrKeyword", "timeType", "dateFrom", "dateTo", "provinceCode"]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class CriterionChange(StrictModel):
    field: Criterion
    value: str | None

    @model_validator(mode="after")
    def valid_value(self):
        if self.field == "timeType" and self.value not in {"CAPTURED", "UPLOADED"}:
            raise ValueError("timeType must be CAPTURED or UPLOADED")
        if self.field in {"dateFrom", "dateTo"} and self.value is not None:
            if date.fromisoformat(self.value).isoformat() != self.value:
                raise ValueError("Date must use YYYY-MM-DD")
        return self


class IntentReference(StrictModel):
    kind: Literal["PHOTO_POSITION", "ALBUM_NAME", "SELECTED_PHOTOS", "FOCUS_PHOTOS", "HISTORY_RESULT"]
    position: int | None
    name: str | None

    @model_validator(mode="after")
    def valid_reference(self):
        if self.kind in {"PHOTO_POSITION", "HISTORY_RESULT"}:
            if self.position is None or self.position < 1 or self.name is not None:
                raise ValueError("Photo position must be positive")
        elif self.kind == "ALBUM_NAME":
            if self.name is None or not self.name.strip() or self.position is not None:
                raise ValueError("Album reference requires a name")
        elif self.position is not None or self.name is not None:
            raise ValueError("Selection references have no arguments")
        return self


class ParsedIntent(StrictModel):
    # All output properties are required for Responses strict JSON Schema.
    # A null task means continuing the current task, not silently starting a new one.
    task: Task | None
    criteriaChanges: list[CriterionChange]
    references: list[IntentReference]
    missingInfo: list[MissingInfo]
    outOfScope: bool
    albumName: str | None
    criteriaMode: Literal["REFINE", "REPLACE"] = "REFINE"
    selectionMode: Literal["REPLACE", "ADD", "EXCLUDE"] = "REPLACE"

    @model_validator(mode="after")
    def valid_intent(self):
        fields = [change.field for change in self.criteriaChanges]
        if len(fields) != len(set(fields)) or len(self.missingInfo) != len(set(self.missingInfo)):
            raise ValueError("Duplicate changes or missing fields")
        if self.outOfScope and self.task is not None:
            raise ValueError("Out of scope intent cannot select a business task")
        if self.albumName is not None:
            name = self.albumName.strip()
            if not name or len(name) > 255 or "\x00" in name:
                raise ValueError("Invalid proposed album name")
            self.albumName = name
        return self


class Translation(StrictModel):
    translation: str

    @field_validator("translation")
    @classmethod
    def nonempty_translation(cls, value):
        if not value.strip() or "\x00" in value:
            raise ValueError("Empty translation")
        return value.strip()


class CriteriaContext(StrictModel):
    contentText: str | None = None
    ocrKeyword: str | None = None
    timeType: Literal["CAPTURED", "UPLOADED"] = "UPLOADED"
    dateFrom: str | None = None
    dateTo: str | None = None
    provinceCode: str | None = None


class IntentState(StrictModel):
    currentTask: Task | Literal["NONE"] = "NONE"
    criteria: CriteriaContext | None = None
    selectedPhotoIds: list[UUID] = Field(default_factory=list)
    selectedAlbumId: UUID | None = None
    focusPhotoIds: list[UUID] = Field(default_factory=list)
    pendingProposalId: UUID | None = None
    missingInfo: list[MissingInfo] = Field(default_factory=list)
    clarificationCount: int = Field(default=0, ge=0, le=2)


class ContextMessage(StrictModel):
    role: Literal["user", "assistant"]
    content: str


class ContextState(StrictModel):
    """Model-facing projection, separate from authoritative HTTP/database state."""
    currentTask: Task | Literal["NONE"] = "NONE"
    criteria: CriteriaContext | None = None
    selectedPhotoCount: int = 0
    focusPhotoCount: int = 0
    hasSelectedAlbum: bool = False
    hasPendingProposal: bool = False
    missingInfo: list[MissingInfo] = Field(default_factory=list)
    clarificationCount: int = 0
    albumName: str | None = None

    @classmethod
    def project(cls, state):
        return cls(currentTask=state.currentTask, criteria=state.criteria,
                   selectedPhotoCount=len(state.selectedPhotoIds), focusPhotoCount=len(state.focusPhotoIds),
                   hasSelectedAlbum=state.selectedAlbumId is not None,
                   hasPendingProposal=state.pendingProposalId is not None,
                   missingInfo=list(state.missingInfo), clarificationCount=state.clarificationCount)


class IntentContext(StrictModel):
    state: ContextState
    text: str = Field(min_length=1)
    recentMessages: list[ContextMessage] = Field(default_factory=list, max_length=10)
    historyCheckpoints: list[dict] = Field(default_factory=list, max_length=3)

    @field_validator("state", mode="before")
    @classmethod
    def project_state(cls, value):
        return ContextState.project(value) if isinstance(value, IntentState) else value


class LlmGateway(Protocol):
    def parseIntent(self, context: IntentContext) -> ParsedIntent: ...

    def translateDescription(self, text: str) -> str: ...

