from dataclasses import dataclass
from typing import Callable
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute
from pydantic import BaseModel, ConfigDict, Field, StrictStr
from starlette.exceptions import HTTPException

from .domain import AlbumError
from .ports import CurrentUser
from .service import AlbumService


class AlbumRoute(APIRoute):
    def get_route_handler(self):
        handler = super().get_route_handler()

        async def handle(request):
            try:
                return await handler(request)
            except AlbumError as error:
                return JSONResponse(status_code=error.status, content=error.as_dict())
            except RequestValidationError:
                error = AlbumError("INVALID_INPUT", "Body hoặc tham số không hợp lệ.", 422)
                return JSONResponse(status_code=422, content=error.as_dict())
            except HTTPException as error:
                detail = error.detail
                if (isinstance(detail, dict) and isinstance(detail.get("code"), str) and
                        isinstance(detail.get("message"), str) and type(detail.get("retryable")) is bool):
                    body = {key: detail[key] for key in ("code", "message", "retryable")}
                else:
                    code = {401: "SESSION_INVALID", 403: "ACCESS_DENIED", 404: "NOT_FOUND",
                            429: "RATE_LIMITED", 503: "SERVICE_UNAVAILABLE"}.get(error.status_code, "REQUEST_FAILED")
                    body = {"code": code, "message": "Yêu cầu không thể thực hiện.",
                            "retryable": error.status_code in {429, 503}}
                return JSONResponse(status_code=error.status_code, content=body, headers=error.headers)

        return handle


class CreateAlbumInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    requestId: UUID
    name: StrictStr
    photoIds: list[UUID] = Field(default_factory=list)


class RenameAlbumInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    requestId: UUID
    name: StrictStr


class DeleteAlbumInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    requestId: UUID


class AlbumPhotosInput(BaseModel):
    """Danh sách rỗng/lặp do service trả INVALID_PHOTO_SELECTION và lưu theo requestId."""

    model_config = ConfigDict(extra="forbid")

    requestId: UUID
    photoIds: list[UUID]


@dataclass(frozen=True)
class AlbumDependencies:
    service: AlbumService
    current_user: Callable[..., CurrentUser]


def create_router(deps: AlbumDependencies) -> APIRouter:
    router = APIRouter(prefix="/albums", tags=["albums"], route_class=AlbumRoute)

    @router.post("", status_code=201, operation_id="createAlbum")
    def create_album(body: CreateAlbumInput, user: CurrentUser = Depends(deps.current_user)):
        return deps.service.create_album(user.owner_id, body.name, body.requestId, body.photoIds)

    @router.get("", operation_id="listAlbums")
    def list_albums(page: int = Query(1, ge=1), user: CurrentUser = Depends(deps.current_user)):
        return deps.service.list(user.owner_id, page)

    @router.get("/{albumId}", operation_id="getAlbum")
    def get_album(albumId: UUID, page: int = Query(1, ge=1),
                  user: CurrentUser = Depends(deps.current_user)):
        return deps.service.get(user.owner_id, albumId, page)

    @router.patch("/{albumId}", operation_id="renameAlbum")
    def rename_album(albumId: UUID, body: RenameAlbumInput,
                     user: CurrentUser = Depends(deps.current_user)):
        return deps.service.rename_album(user.owner_id, albumId, body.name, body.requestId)

    @router.delete("/{albumId}", operation_id="deleteAlbum")
    def delete_album(albumId: UUID, body: DeleteAlbumInput,
                     user: CurrentUser = Depends(deps.current_user)):
        return deps.service.delete_album(user.owner_id, albumId, body.requestId)

    @router.post("/{albumId}/photos", operation_id="addAlbumPhotos")
    def add_album_photos(albumId: UUID, body: AlbumPhotosInput,
                         user: CurrentUser = Depends(deps.current_user)):
        return deps.service.add_photos(user.owner_id, albumId, body.photoIds, body.requestId)

    @router.delete("/{albumId}/photos", operation_id="removeAlbumPhotos")
    def remove_album_photos(albumId: UUID, body: AlbumPhotosInput,
                            user: CurrentUser = Depends(deps.current_user)):
        return deps.service.remove_photos(user.owner_id, albumId, body.photoIds, body.requestId)

    return router
