from dataclasses import dataclass
from typing import Callable
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictStr

from api.albums.ports import CurrentUser
from api.albums.router import AlbumRoute
from .service import AgentService


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")
    requestId: UUID


class CreateConversationInput(Input):
    title: StrictStr | None = Field(None, max_length=255)


class MessageInput(Input):
    text: StrictStr = Field(min_length=1, pattern=r"\S")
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

    return router
