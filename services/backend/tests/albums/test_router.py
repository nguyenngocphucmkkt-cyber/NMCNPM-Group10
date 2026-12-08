from uuid import uuid4

import pytest

from api.albums.domain import AlbumError
from .conftest import OWNER_B, PHOTO_A, PHOTO_B


def body(**changes):
    return {"requestId": str(uuid4()), "name": " Du lịch ", "photoIds": [str(PHOTO_A)], **changes}


def test_create_list_and_open_on_isolated_fastapi_app(album_client):
    response = album_client.post("/v1/albums", headers={"x-test-actor": "A"}, json=body())
    assert response.status_code == 201
    result = response.json()
    assert result["album"]["name"] == "Du lịch"
    album_id = result["album"]["albumId"]
    listing = album_client.get("/v1/albums", headers={"x-test-actor": "A"}).json()
    assert listing["items"][0]["albumId"] == album_id
    detail = album_client.get(f"/v1/albums/{album_id}", headers={"x-test-actor": "A"})
    assert detail.status_code == 200
    assert detail.json() == result["album"]
    assert "ownerId" not in result["album"]


def test_create_empty_album_is_valid(album_client):
    response = album_client.post("/v1/albums", headers={"x-test-actor": "A"}, json=body(photoIds=[]))
    assert response.status_code == 201
    album = response.json()["album"]
    assert album["photoIds"] == [] and album["photoCount"] == 0
    assert album["coverPhotoId"] is None and not album["hasMore"]


def test_auth_dependency_http_exception_still_uses_common_error(album_rig):
    from fastapi import FastAPI, HTTPException
    from fastapi.testclient import TestClient
    from api.albums.router import AlbumDependencies, create_router

    def expired_session():
        raise HTTPException(401, detail="Expired session", headers={"WWW-Authenticate": "Bearer"})

    app = FastAPI()
    app.include_router(create_router(AlbumDependencies(album_rig.service, expired_session)), prefix="/v1")
    with TestClient(app) as client:
        response = client.get("/v1/albums")
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    assert set(response.json()) == {"code", "message", "retryable"}
    assert response.json()["code"] == "SESSION_INVALID"


def test_other_owner_gets_same_404_as_missing_id(album_client):
    result = album_client.post("/v1/albums", headers={"x-test-actor": "A"}, json=body()).json()
    for album_id in (result["album"]["albumId"], str(uuid4())):
        response = album_client.get(f"/v1/albums/{album_id}", headers={"x-test-actor": "B"})
        assert response.status_code == 404
        assert response.json() == {"code": "ALBUM_NOT_FOUND", "message": "Không tìm thấy album.",
                                   "retryable": False}


@pytest.mark.parametrize("changes", [{"ownerId": str(OWNER_B)}, {"requestId": "bad-id"},
                                     {"name": 123}, {"photoIds": ["bad-id"]}])
def test_invalid_body_uses_common_error_and_creates_nothing(album_client, album_rig, changes):
    response = album_client.post("/v1/albums", headers={"x-test-actor": "A"}, json=body(**changes))
    assert response.status_code == 422
    assert set(response.json()) == {"code", "message", "retryable"}
    assert not album_rig.uow.state.albums


def test_whitespace_name_duplicate_photos_foreign_photo_and_unauthenticated(album_client):
    for changes, status, code in [({"name": "\u00a0\t "}, 422, "INVALID_ALBUM_NAME"),
                                  ({"photoIds": [str(PHOTO_A)] * 2}, 422, "INVALID_PHOTO_SELECTION"),
                                  ({"photoIds": [str(PHOTO_B)]}, 404, "PHOTO_UNAVAILABLE")]:
        response = album_client.post("/v1/albums", headers={"x-test-actor": "A"}, json=body(**changes))
        assert response.status_code == status
        assert response.json()["code"] == code
    response = album_client.post("/v1/albums", json=body())
    assert response.status_code == 401
    assert response.json()["code"] == "SESSION_INVALID"


def test_replay_and_conflict_through_http(album_client):
    request_body = body()
    first = album_client.post("/v1/albums", headers={"x-test-actor": "A"}, json=request_body)
    replay = album_client.post("/v1/albums", headers={"x-test-actor": "A"}, json=request_body)
    assert first.status_code == replay.status_code == 201
    assert first.json() == replay.json()
    request_body["name"] = "Khác"
    conflict = album_client.post("/v1/albums", headers={"x-test-actor": "A"}, json=request_body)
    assert conflict.status_code == 409
    assert conflict.json()["code"] == "IDEMPOTENCY_CONFLICT"


def test_storage_failure_is_not_reported_as_empty_list(album_client, album_rig, monkeypatch):
    def unavailable(*args):
        raise AlbumError("ALBUM_STORAGE_ERROR", "Không thể truy cập dữ liệu album.", 503, True)

    monkeypatch.setattr(album_rig.repository, "list", unavailable)
    response = album_client.get("/v1/albums", headers={"x-test-actor": "A"})
    assert response.status_code == 503
    assert response.json()["retryable"] is True
    assert "items" not in response.json()


@pytest.mark.parametrize("url", ["/v1/albums?page=0", "/v1/albums?page=x", "/v1/albums/bad-id"])
def test_invalid_query_or_path_has_common_error(album_client, url):
    response = album_client.get(url, headers={"x-test-actor": "A"})
    assert response.status_code == 422
    assert set(response.json()) == {"code", "message", "retryable"}
