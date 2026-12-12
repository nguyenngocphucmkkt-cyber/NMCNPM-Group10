"""Router thư viện (6 operation trong contracts/openapi/library.yaml).

create_router(deps) không tự dựng xác thực: deps.current_owner là dependency FastAPI trả owner_id
từ phiên đã xác thực (khi ghép: dùng core.dependencies.current_identity của Cương). Mọi lời gọi
DB/Storage/Pillow đồng bộ chạy qua thread pool để không chặn event loop.
"""

import hashlib
import tempfile
from collections.abc import Callable
from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, Response
from pydantic import BaseModel, ConfigDict, Field, StrictBool
from starlette.concurrency import run_in_threadpool

from .errors import invalid_image, too_large, unsupported_media
from .service import LibraryService

SPOOL_IN_MEMORY_BYTES = 1024 * 1024  # Phần lớn hơn 1 MiB được ghi ra tệp tạm, không giữ cả ảnh trong RAM.


class UploadItemIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    itemId: UUID
    name: str = Field(min_length=1, max_length=255)
    sizeBytes: int = Field(ge=1)


class PhotoEditIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str | None = Field(default=None, min_length=1, max_length=255)
    isFavorite: StrictBool | None = None


class UploadRequestIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    requestId: UUID
    items: list[UploadItemIn] = Field(min_length=1)


@dataclass(frozen=True)
class LibraryDeps:
    service: LibraryService
    current_owner: Callable[..., UUID]
    # Chạy luồng nền dọn Storage (CLEANUP_PENDING, lượt truyền bị bỏ dở) trong vòng đời app.
    run_cleanup: bool = True


def create_router(deps: LibraryDeps) -> APIRouter:
    @asynccontextmanager
    async def lifespan(_app):
        # FastAPI gộp lifespan của router khi app.include_router(...), nên api/main.py không cần sửa.
        scheduler = deps.service.start_cleanup() if deps.run_cleanup else None
        try:
            yield
        finally:
            if scheduler is not None:
                await run_in_threadpool(scheduler.stop)

    router = APIRouter(tags=["Library"], lifespan=lifespan)
    Owner = Annotated[UUID, Depends(deps.current_owner)]
    service = deps.service

    @router.post("/uploads", operation_id="libraryReserveUpload")
    async def reserve_upload(body: UploadRequestIn, owner: Owner):
        items = [item.model_dump(mode="json") for item in body.items]
        return await run_in_threadpool(service.reserve_upload, owner, body.requestId, items)

    @router.put("/uploads/{requestId}/items/{itemId}", operation_id="libraryUploadItem")
    async def upload_item(requestId: UUID, itemId: UUID, request: Request, owner: Owner):
        content_type = (request.headers.get("content-type") or "").split(";")[0].strip().lower()
        if content_type not in ("image/jpeg", "image/png"):
            raise unsupported_media()
        limit = service.config.upload_max_file_bytes
        declared = request.headers.get("content-length")
        if declared is not None and declared.isdigit() and int(declared) > limit:
            raise too_large()
        with tempfile.SpooledTemporaryFile(max_size=SPOOL_IN_MEMORY_BYTES) as spool:
            digest = hashlib.sha256()
            size = 0
            async for chunk in request.stream():
                size += len(chunk)
                if size > limit:
                    raise too_large()
                digest.update(chunk)
                await run_in_threadpool(spool.write, chunk)
            if size == 0:
                raise invalid_image("Thân yêu cầu rỗng.")
            return await run_in_threadpool(
                service.upload_item, owner, requestId, itemId, spool, size, digest.hexdigest()
            )

    @router.get("/photos", operation_id="libraryListPhotos")
    async def list_photos(owner: Owner, cursor: str | None = None,
                          limit: Annotated[int, Query(ge=1, le=100)] = 30,
                          collection: Literal["all", "favorites", "memories"] = "all"):
        return await run_in_threadpool(service.list_photos, owner, cursor, limit, collection)

    @router.get("/photos/{id}", operation_id="libraryGetPhoto")
    async def get_photo(id: UUID, owner: Owner):
        return await run_in_threadpool(service.get_photo, owner, id)

    @router.patch("/photos/{id}", operation_id="libraryEditPhoto")
    async def edit_photo(id: UUID, body: PhotoEditIn, owner: Owner):
        return await run_in_threadpool(service.edit_photo, owner, id, body.name, body.isFavorite)

    @router.delete("/photos/{id}", operation_id="libraryDeletePhoto")
    async def delete_photo(id: UUID, requestId: UUID, owner: Owner):
        return await run_in_threadpool(service.delete_photo, owner, id, requestId)

    @router.get("/photos/{id}/url", operation_id="libraryGetPhotoUrl")
    async def get_photo_url(
        id: UUID, owner: Owner, response: Response, variant: Literal["original", "thumbnail"] = "original"
    ):
        response.headers["Cache-Control"] = "no-store"  # URL ký có hạn, không để proxy/app cache.
        return await run_in_threadpool(service.photo_url, owner, id, variant)

    @router.get("/me/quota", operation_id="libraryGetQuota")
    async def get_quota(owner: Owner):
        return await run_in_threadpool(service.quota, owner)

    return router
