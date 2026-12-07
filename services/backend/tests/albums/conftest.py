from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID

import pytest

from api.albums.domain import AlbumError
from api.albums.memory import MemoryAlbumRepository, MemoryRequestStore, MemoryUnitOfWork
from api.albums.service import AlbumService


OWNER_A = UUID("10000000-0000-4000-8000-000000000001")
OWNER_B = UUID("10000000-0000-4000-8000-000000000002")
PHOTO_A = UUID("00000000-0000-4000-8000-000000000002")
PHOTO_UNPROCESSED = UUID("00000000-0000-4000-8000-000000000016")
PHOTO_B = UUID("00000000-0000-4000-8000-000000000018")


@dataclass
class PhotoCatalog:
    photos: dict = field(default_factory=lambda: {
        PHOTO_A: (OWNER_A, "ACTIVE", "SUCCEEDED"),
        PHOTO_UNPROCESSED: (OWNER_A, "ACTIVE", "FAILED"),
        PHOTO_B: (OWNER_B, "ACTIVE", "SUCCEEDED"),
    })
    calls: list = field(default_factory=list)

    def require_available(self, owner_id, photo_ids, transaction):
        self.calls.append((owner_id, tuple(photo_ids), transaction))
        for photo_id in photo_ids:
            photo = self.photos.get(photo_id)
            if photo is None or photo[0] != owner_id or photo[1] != "ACTIVE":
                raise AlbumError("PHOTO_UNAVAILABLE", "Ảnh không khả dụng.", 404)


@dataclass
class AlbumRig:
    service: AlbumService
    uow: MemoryUnitOfWork
    repository: MemoryAlbumRepository
    requests: MemoryRequestStore
    photos: PhotoCatalog


@pytest.fixture
def album_rig():
    uow = MemoryUnitOfWork()
    repository = MemoryAlbumRepository()
    requests = MemoryRequestStore()
    photos = PhotoCatalog()
    service = AlbumService(repository, photos, requests, uow,
                           clock=lambda: datetime(2026, 12, 2, 2, tzinfo=timezone.utc))
    return AlbumRig(service, uow, repository, requests, photos)


@pytest.fixture
def album_client(album_rig):
    from fastapi import FastAPI, Header
    from fastapi.testclient import TestClient
    from api.albums.ports import CurrentUser
    from api.albums.router import AlbumDependencies, create_router

    def test_identity(x_test_actor: str | None = Header(None)):
        if x_test_actor not in {"A", "B"}:
            raise AlbumError("SESSION_INVALID", "Phiên không hợp lệ.", 401)
        return CurrentUser(OWNER_A if x_test_actor == "A" else OWNER_B)

    app = FastAPI()
    app.include_router(create_router(AlbumDependencies(album_rig.service, test_identity)), prefix="/v1")
    with TestClient(app) as client:
        yield client

