from dataclasses import dataclass
from typing import Callable
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictInt, StrictStr, model_validator

from api.albums.ports import CurrentUser
from api.albums.router import AlbumRoute
from .service import AgentService


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")
    requestId: UUID


class CreateConversationInput(Input):
    title: StrictStr | None = Field(None, max_length=255)


class MessageInput(Input):
    text: StrictStr = Field(min_length=1, max_length=8000, pattern=r"\S")
    selectedPhotoIds: list[UUID] = Field(default_factory=list, max_length=100)
    selectedAlbumId: UUID | None = None
    acceptPartialResults: StrictBool = False


class CriteriaPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    contentText: StrictStr | None = None
    ocrKeyword: StrictStr | None = None
    timeType: StrictStr = "UPLOADED"
    dateFrom: StrictStr | None = None
    dateTo: StrictStr | None = None
    provinceCode: StrictStr | None = None


class ConditionsInput(Input):
    criteria: CriteriaPatch | None = None
    albumName: StrictStr | None = None
    selectedPhotoIds: list[UUID] = Field(default_factory=list, max_length=100)
    selectedAlbumId: UUID | None = None
    acceptPartialResults: StrictBool = False


class ConfirmInput(Input):
    version: StrictInt = Field(ge=1)


class CancelInput(Input):
    expectedVersion: StrictInt = Field(ge=1)


class EditInput(CancelInput):
    albumName: StrictStr | None = Field(None, min_length=1, pattern=r"\S")
    photoIds: list[UUID] | None = Field(None, max_length=100)

    @model_validator(mode="after")
    def has_change(self):
        if self.albumName is None and self.photoIds is None:
            raise ValueError("No change supplied")
        return self


@dataclass(frozen=True)
class AssistantDependencies:
    service: AgentService
    current_user: Callable[..., CurrentUser]


def create_router(deps: AssistantDependencies) -> APIRouter:
    router = APIRouter(tags=["assistant"], route_class=AlbumRoute)

    @router.post("/conversations", status_code=201, operation_id="createConversation")
    def create(body: CreateConversationInput, user: CurrentUser = Depends(deps.current_user)):
        return deps.service.create_conversation(user.owner_id, body.requestId, body.title)

    @router.get("/conversations/{conversationId}", operation_id="getConversation")
    def get(conversationId: UUID, page: int = Query(1, ge=1),
            user: CurrentUser = Depends(deps.current_user)):
        return deps.service.get(user.owner_id, conversationId, page)

    @router.post("/conversations/{conversationId}/messages", operation_id="sendMessage")
    def message(conversationId: UUID, body: MessageInput, user: CurrentUser = Depends(deps.current_user)):
        options = body.model_dump(exclude_unset=True, exclude={"requestId", "text"})
        return deps.service.handle_message(user.owner_id, conversationId, body.text, body.requestId, **options)

    @router.post("/conversations/{conversationId}/conditions", operation_id="submitConditions")
    def conditions(conversationId: UUID, body: ConditionsInput, user: CurrentUser = Depends(deps.current_user)):
        options = body.model_dump(exclude_unset=True, exclude={"requestId"})
        return deps.service.submit_conditions(user.owner_id, conversationId, options, body.requestId)

    proposals = deps.service.proposals
    if proposals is None:
        return router

    @router.get("/proposals/{proposalId}", operation_id="getProposal")
    def proposal(proposalId: UUID, user: CurrentUser = Depends(deps.current_user)):
        return proposals.get(user.owner_id, proposalId)

    @router.patch("/proposals/{proposalId}", operation_id="editProposal")
    def edit(proposalId: UUID, body: EditInput, user: CurrentUser = Depends(deps.current_user)):
        return proposals.edit(user.owner_id, proposalId, body.expectedVersion, body.requestId,
                              album_name=body.albumName, photo_ids=body.photoIds)

    @router.post("/proposals/{proposalId}/cancel", operation_id="cancelProposal")
    def cancel(proposalId: UUID, body: CancelInput, user: CurrentUser = Depends(deps.current_user)):
        return proposals.cancel(user.owner_id, proposalId, body.expectedVersion, body.requestId)

    @router.post("/proposals/{proposalId}/confirm", operation_id="confirmProposal")
    def confirm(proposalId: UUID, body: ConfirmInput, user: CurrentUser = Depends(deps.current_user)):
        return proposals.confirm(user.owner_id, proposalId, body.version, body.requestId)

    @router.post("/assistant/requests/{requestId}/retry", operation_id="retryProposalExecution")
    def retry(requestId: UUID, body: Input, user: CurrentUser = Depends(deps.current_user)):
        from .domain import AssistantError
        if requestId != body.requestId:
            raise AssistantError("IDEMPOTENCY_CONFLICT", "Phải dùng mã yêu cầu gốc.", 409)
        return proposals.retry_incomplete(user.owner_id, requestId)

    return router
