"""Đổi tên (U012 luồng 2), thêm/gỡ ảnh (U013) và xóa album (U014) trên fake giao dịch."""

from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from threading import Barrier
from uuid import UUID, uuid4

import pytest

from api.albums.domain import AlbumError
from api.albums.memory import MemoryAlbumRepository
from .conftest import OWNER_A, OWNER_B, PHOTO_A, PHOTO_B, PHOTO_UNPROCESSED


PHOTO_A2 = UUID("00000000-0000-4000-8000-000000000024")


@pytest.fixture
def rig(album_rig):
    album_rig.photos.photos[PHOTO_A2] = (OWNER_A, "ACTIVE", "SUCCEEDED")
    return album_rig


def create(rig, name="Du lịch", photos=(), owner=OWNER_A):
    return UUID(rig.service.create_album(owner, name, uuid4(), list(photos))["album"]["albumId"])


def album_names(rig):
    return {album.album_id: album.name for album in rig.uow.state.albums.values()}


def expect_error(code, status, call, *args):
    with pytest.raises(AlbumError) as caught:
        call(*args)
    assert (caught.value.code, caught.value.status) == (code, status)
    return caught.value


# ---------- U012 luồng 2: đổi tên ----------

def test_u012_rename_trims_and_keeps_photos_links_and_other_albums(rig):
    album = create(rig, photos=[PHOTO_A, PHOTO_UNPROCESSED])
    other = create(rig, "Gia đình", [PHOTO_A])
    links = deepcopy(rig.uow.state.links)
    photos = deepcopy(rig.photos.photos)
    calls = len(rig.photos.calls)
    result = rig.service.rename_album(OWNER_A, album, "  Đà  Lạt  ", uuid4())
    assert result["album"]["name"] == "Đà  Lạt"
    assert result["album"]["photoCount"] == 2
    assert result["album"]["albumId"] == str(album)
    assert rig.uow.state.links == links
    assert rig.photos.photos == photos
    assert len(rig.photos.calls) == calls
    assert album_names(rig)[other] == "Gia đình"
    assert rig.service.get(OWNER_A, album)["name"] == "Đà  Lạt"


@pytest.mark.parametrize("name", ["", " ", "\t\n", " ", " ", "a" * 256, "a\x00b"])
def test_u012_invalid_new_name_keeps_saved_name(rig, name):
    album = create(rig)
    expect_error("INVALID_ALBUM_NAME", 422, rig.service.rename_album, OWNER_A, album, name, uuid4())
    assert album_names(rig) == {album: "Du lịch"}


def test_u012_rename_length_is_checked_after_trim(rig):
    album = create(rig)
    result = rig.service.rename_album(OWNER_A, album, " " + "ắ" * 255 + " ", uuid4())
    assert result["album"]["name"] == "ắ" * 255


def test_u012_duplicate_name_is_case_and_accent_sensitive_and_owner_scoped(rig):
    album = create(rig)
    create(rig, "Đà Lạt")
    create(rig, "Hội An", owner=OWNER_B)
    expect_error("ALBUM_NAME_EXISTS", 409, rig.service.rename_album, OWNER_A, album, "  Đà Lạt ", uuid4())
    assert album_names(rig)[album] == "Du lịch"
    for name in ("đà lạt", "Da Lat", "Hội An"):
        assert rig.service.rename_album(OWNER_A, album, name, uuid4())["album"]["name"] == name


def test_u012_rename_to_current_name_succeeds_without_change(rig):
    album = create(rig, photos=[PHOTO_A])
    before = deepcopy(rig.uow.state.albums)
    assert rig.service.rename_album(OWNER_A, album, "Du lịch", uuid4())["album"]["name"] == "Du lịch"
    assert rig.uow.state.albums == before


def test_u012_other_owner_or_missing_album_is_not_found_and_unchanged(rig):
    album = create(rig)
    for target in (album, uuid4()):
        error = expect_error("ALBUM_NOT_FOUND", 404, rig.service.rename_album, OWNER_B, target, "Mới", uuid4())
        assert str(OWNER_A) not in error.message
    assert album_names(rig) == {album: "Du lịch"}


def test_u012_rename_replay_conflict_and_cross_operation_request_id(rig):
    album = create(rig)
    request = uuid4()
    first = rig.service.rename_album(OWNER_A, album, " Đà Lạt ", request)
    rig.service.rename_album(OWNER_A, album, "Huế", uuid4())
    # Gửi lại cùng mã sau khi mất phản hồi: trả kết quả đã lưu, không đổi tên lần nữa.
    assert rig.service.rename_album(OWNER_A, album, "Đà Lạt", request) == first
    assert album_names(rig)[album] == "Huế"
    expect_error("IDEMPOTENCY_CONFLICT", 409, rig.service.rename_album, OWNER_A, album, "Khác", request)
    expect_error("IDEMPOTENCY_CONFLICT", 409, rig.service.delete_album, OWNER_A, album, request)
    assert album in rig.uow.state.albums


def test_u012_failed_rename_is_replayed_even_after_name_is_freed(rig):
    album = create(rig)
    blocker = create(rig, "Đà Lạt")
    request = uuid4()
    expect_error("ALBUM_NAME_EXISTS", 409, rig.service.rename_album, OWNER_A, album, "Đà Lạt", request)
    rig.service.delete_album(OWNER_A, blocker, uuid4())
    expect_error("ALBUM_NAME_EXISTS", 409, rig.service.rename_album, OWNER_A, album, "Đà Lạt", request)
    assert album_names(rig) == {album: "Du lịch"}


def test_u012_concurrent_renames_to_same_name_only_one_wins(rig):
    albums = [create(rig, "Một"), create(rig, "Hai")]
    gate = Barrier(2)

    def rename(album):
        gate.wait(timeout=5)
        try:
            return rig.service.rename_album(OWNER_A, album, "Chung", uuid4())
        except AlbumError as error:
            return error.code

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = [call.result(timeout=10) for call in [pool.submit(rename, a) for a in albums]]
    assert sum(isinstance(result, dict) for result in results) == 1
    assert results.count("ALBUM_NAME_EXISTS") == 1
    winner = next(index for index, result in enumerate(results) if isinstance(result, dict))
    assert album_names(rig) == {albums[winner]: "Chung", albums[1 - winner]: ["Một", "Hai"][1 - winner]}


# ---------- U014: xóa album ----------

def test_u014_delete_removes_album_and_only_its_links(rig):
    album = create(rig, photos=[PHOTO_A, PHOTO_UNPROCESSED])
    other = create(rig, "Gia đình", [PHOTO_A])
    photos = deepcopy(rig.photos.photos)
    calls = len(rig.photos.calls)
    request = uuid4()
    result = rig.service.delete_album(OWNER_A, album, request)
    assert result == {"requestId": str(request), "albumId": str(album)}
    assert album not in rig.uow.state.albums
    assert set(rig.uow.state.links) == {(other, PHOTO_A)}
    assert rig.photos.photos == photos
    assert len(rig.photos.calls) == calls
    expect_error("ALBUM_NOT_FOUND", 404, rig.service.get, OWNER_A, album)
    assert [item["albumId"] for item in rig.service.list(OWNER_A)["items"]] == [str(other)]


def test_u014_replay_after_delete_returns_saved_success_new_request_gets_404(rig):
    album = create(rig, photos=[PHOTO_A])
    request = uuid4()
    first = rig.service.delete_album(OWNER_A, album, request)
    assert rig.service.delete_album(OWNER_A, album, request) == first
    expect_error("ALBUM_NOT_FOUND", 404, rig.service.delete_album, OWNER_A, album, uuid4())
    expect_error("IDEMPOTENCY_CONFLICT", 409, rig.service.delete_album, OWNER_A, uuid4(), request)


def test_u014_other_owner_cannot_delete(rig):
    album = create(rig, photos=[PHOTO_A])
    before = deepcopy((rig.uow.state.albums, rig.uow.state.links))
    expect_error("ALBUM_NOT_FOUND", 404, rig.service.delete_album, OWNER_B, album, uuid4())
    assert (rig.uow.state.albums, rig.uow.state.links) == before


def test_u014_storage_failure_keeps_album_and_links(rig):
    class FailingRepository(MemoryAlbumRepository):
        def delete(self, owner_id, album_id, transaction):
            super().delete(owner_id, album_id, transaction)
            raise AlbumError("ALBUM_STORAGE_ERROR", "Lỗi ghi thử nghiệm.", 503, True)

    album = create(rig, photos=[PHOTO_A])
    before = deepcopy((rig.uow.state.albums, rig.uow.state.links))
    rig.service.repository = FailingRepository()
    request = uuid4()
    error = expect_error("ALBUM_STORAGE_ERROR", 503, rig.service.delete_album, OWNER_A, album, request)
    assert error.retryable
    assert (rig.uow.state.albums, rig.uow.state.links) == before
    assert rig.uow.state.requests[(OWNER_A, request)].http_status == 503


# ---------- U013 luồng 1: thêm ảnh ----------

def test_u013_add_new_photos_and_skip_existing_link(rig):
    album = create(rig, photos=[PHOTO_A])
    original_link = rig.uow.state.links[(album, PHOTO_A)]
    later = rig.uow.state.albums[album].created_at.replace(hour=5)
    rig.service.clock = lambda: later
    request = uuid4()
    result = rig.service.add_photos(OWNER_A, album, [PHOTO_A2, PHOTO_A, PHOTO_UNPROCESSED], request)
    assert result["requestId"] == str(request)
    assert result["addedPhotoIds"] == [str(PHOTO_A2), str(PHOTO_UNPROCESSED)]
    assert result["skippedPhotoIds"] == [str(PHOTO_A)]
    assert result["album"]["photoCount"] == 3
    assert result["album"]["coverPhotoId"] == str(PHOTO_A)
    assert rig.uow.state.links[(album, PHOTO_A)] == original_link
    assert rig.uow.state.links[(album, PHOTO_A2)].added_at == later


def test_u013_photo_can_belong_to_several_albums_and_photo_data_is_untouched(rig):
    first, second = create(rig, photos=[PHOTO_A]), create(rig, "Gia đình")
    photos = deepcopy(rig.photos.photos)
    rig.service.add_photos(OWNER_A, second, [PHOTO_A], uuid4())
    assert {(first, PHOTO_A), (second, PHOTO_A)} <= set(rig.uow.state.links)
    assert rig.photos.photos == photos


@pytest.mark.parametrize("state", ["foreign", "missing", "deleting"])
def test_u013_unavailable_photo_rejects_whole_selection(rig, state):
    album = create(rig, photos=[PHOTO_A])
    bad = {"foreign": PHOTO_B, "missing": UUID(int=999), "deleting": PHOTO_A2}[state]
    if state == "deleting":
        rig.photos.photos[PHOTO_A2] = (OWNER_A, "DELETING", "SUCCEEDED")
    links = deepcopy(rig.uow.state.links)
    error = expect_error("PHOTO_UNAVAILABLE", 404, rig.service.add_photos,
                         OWNER_A, album, [PHOTO_UNPROCESSED, bad], uuid4())
    assert str(OWNER_B) not in error.message
    assert rig.uow.state.links == links


def test_u013_photo_check_runs_in_same_transaction_as_link_writes(rig):
    album = create(rig)
    seen = []

    class SpyRepository(MemoryAlbumRepository):
        def add_photo(self, owner_id, album_id, photo_id, added_at, transaction):
            seen.append(transaction)
            return super().add_photo(owner_id, album_id, photo_id, added_at, transaction)

    rig.service.repository = SpyRepository()
    rig.service.add_photos(OWNER_A, album, [PHOTO_A], uuid4())
    assert rig.photos.calls[-1][:2] == (OWNER_A, (PHOTO_A,))
    assert rig.photos.calls[-1][2] is seen[0]


@pytest.mark.parametrize("photo_ids", [[], [PHOTO_A, PHOTO_A]])
def test_u013_empty_or_duplicate_selection_is_rejected(rig, photo_ids):
    album = create(rig)
    for call in (rig.service.add_photos, rig.service.remove_photos):
        expect_error("INVALID_PHOTO_SELECTION", 422, call, OWNER_A, album, photo_ids, uuid4())
    assert not rig.uow.state.links


def test_u013_other_owners_album_is_not_found_before_photo_check(rig):
    album = create(rig, owner=OWNER_B)
    calls = len(rig.photos.calls)
    expect_error("ALBUM_NOT_FOUND", 404, rig.service.add_photos, OWNER_A, album, [PHOTO_A], uuid4())
    expect_error("ALBUM_NOT_FOUND", 404, rig.service.remove_photos, OWNER_A, album, [PHOTO_B], uuid4())
    assert len(rig.photos.calls) == calls
    assert not rig.uow.state.links


def test_u013_add_replay_does_not_recheck_or_duplicate_and_conflict_is_409(rig):
    album = create(rig)
    request = uuid4()
    first = rig.service.add_photos(OWNER_A, album, [PHOTO_A, PHOTO_A2], request)
    calls = len(rig.photos.calls)
    rig.photos.photos.clear()
    assert rig.service.add_photos(OWNER_A, album, [PHOTO_A, PHOTO_A2], request) == first
    assert len(rig.photos.calls) == calls
    assert len(rig.uow.state.links) == 2
    # Thứ tự ảnh là một phần của đầu vào đã hash.
    expect_error("IDEMPOTENCY_CONFLICT", 409, rig.service.add_photos, OWNER_A, album, [PHOTO_A2, PHOTO_A], request)
    expect_error("IDEMPOTENCY_CONFLICT", 409, rig.service.remove_photos, OWNER_A, album,
                 [PHOTO_A, PHOTO_A2], request)


def test_u013_failed_add_is_replayed_and_cannot_be_repurposed(rig):
    album = create(rig)
    request = uuid4()
    for _ in range(2):
        expect_error("PHOTO_UNAVAILABLE", 404, rig.service.add_photos, OWNER_A, album, [PHOTO_B], request)
    assert len([call for call in rig.photos.calls if call[1] == (PHOTO_B,)]) == 1
    expect_error("IDEMPOTENCY_CONFLICT", 409, rig.service.add_photos, OWNER_A, album, [PHOTO_A], request)


def test_u013_second_link_failure_rolls_back_first_link(rig):
    class FailingRepository(MemoryAlbumRepository):
        def add_photo(self, owner_id, album_id, photo_id, added_at, transaction):
            linked = super().add_photo(owner_id, album_id, photo_id, added_at, transaction)
            if photo_id == PHOTO_A2:
                raise AlbumError("ALBUM_STORAGE_ERROR", "Lỗi ghi thử nghiệm.", 503, True)
            return linked

    album = create(rig)
    rig.service.repository = FailingRepository()
    request = uuid4()
    expect_error("ALBUM_STORAGE_ERROR", 503, rig.service.add_photos, OWNER_A, album, [PHOTO_A, PHOTO_A2], request)
    assert not rig.uow.state.links
    assert rig.uow.state.requests[(OWNER_A, request)].http_status == 503


def test_u013_concurrent_adds_of_same_photo_create_one_link(rig):
    album = create(rig)
    gate = Barrier(2)

    def add():
        gate.wait(timeout=5)
        return rig.service.add_photos(OWNER_A, album, [PHOTO_A], uuid4())

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = [call.result(timeout=10) for call in [pool.submit(add) for _ in range(2)]]
    assert sorted(len(result["addedPhotoIds"]) for result in results) == [0, 1]
    assert list(rig.uow.state.links) == [(album, PHOTO_A)]


# ---------- U013 luồng 2: gỡ ảnh ----------

def test_u013_remove_only_unlinks_selected_photos_and_skips_absent(rig):
    album = create(rig, photos=[PHOTO_A, PHOTO_UNPROCESSED])
    other = create(rig, "Gia đình", [PHOTO_A])
    photos = deepcopy(rig.photos.photos)
    calls = len(rig.photos.calls)
    result = rig.service.remove_photos(OWNER_A, album, [PHOTO_A, PHOTO_A2, PHOTO_B], uuid4())
    assert result["removedPhotoIds"] == [str(PHOTO_A)]
    assert result["skippedPhotoIds"] == [str(PHOTO_A2), str(PHOTO_B)]
    assert result["album"]["photoIds"] == [str(PHOTO_UNPROCESSED)]
    assert set(rig.uow.state.links) == {(album, PHOTO_UNPROCESSED), (other, PHOTO_A)}
    assert album_names(rig) == {album: "Du lịch", other: "Gia đình"}
    assert rig.photos.photos == photos
    assert len(rig.photos.calls) == calls


def test_u013_remove_replay_returns_saved_result_and_conflict_is_409(rig):
    album = create(rig, photos=[PHOTO_A])
    request = uuid4()
    first = rig.service.remove_photos(OWNER_A, album, [PHOTO_A], request)
    rig.service.add_photos(OWNER_A, album, [PHOTO_A], uuid4())
    assert rig.service.remove_photos(OWNER_A, album, [PHOTO_A], request) == first
    assert (album, PHOTO_A) in rig.uow.state.links
    expect_error("IDEMPOTENCY_CONFLICT", 409, rig.service.remove_photos, OWNER_A, album, [PHOTO_A2], request)


def test_mutations_scope_request_id_by_owner(rig):
    album_a, album_b = create(rig), create(rig, owner=OWNER_B)
    request = uuid4()
    rig.service.rename_album(OWNER_A, album_a, "Mới", request)
    assert rig.service.rename_album(OWNER_B, album_b, "Mới", request)["album"]["albumId"] == str(album_b)


# ---------- HTTP ----------

A = {"x-test-actor": "A"}
B = {"x-test-actor": "B"}


def http_album(client, photos=(PHOTO_A,)):
    response = client.post("/v1/albums", headers=A, json={
        "requestId": str(uuid4()), "name": "Du lịch", "photoIds": [str(p) for p in photos]})
    return response.json()["album"]["albumId"]


def test_http_rename_add_remove_delete_flow(album_client, album_rig):
    album_rig.photos.photos[PHOTO_A2] = (OWNER_A, "ACTIVE", "SUCCEEDED")
    album = http_album(album_client)
    renamed = album_client.patch(f"/v1/albums/{album}", headers=A,
                                 json={"requestId": str(uuid4()), "name": " Đà Lạt "})
    assert renamed.status_code == 200 and renamed.json()["album"]["name"] == "Đà Lạt"
    added = album_client.post(f"/v1/albums/{album}/photos", headers=A,
                              json={"requestId": str(uuid4()), "photoIds": [str(PHOTO_A2), str(PHOTO_A)]})
    assert added.status_code == 200
    assert added.json()["addedPhotoIds"] == [str(PHOTO_A2)]
    assert added.json()["skippedPhotoIds"] == [str(PHOTO_A)]
    removed = album_client.request("DELETE", f"/v1/albums/{album}/photos", headers=A,
                                   json={"requestId": str(uuid4()), "photoIds": [str(PHOTO_A)]})
    assert removed.status_code == 200
    assert removed.json()["album"]["photoIds"] == [str(PHOTO_A2)]
    request = {"requestId": str(uuid4())}
    deleted = album_client.request("DELETE", f"/v1/albums/{album}", headers=A, json=request)
    assert deleted.status_code == 200 and deleted.json() == {**request, "albumId": album}
    replay = album_client.request("DELETE", f"/v1/albums/{album}", headers=A, json=request)
    assert replay.status_code == 200 and replay.json() == deleted.json()
    assert album_client.get(f"/v1/albums/{album}", headers=A).status_code == 404


@pytest.mark.parametrize("method,suffix,body", [
    ("PATCH", "", {"name": "Mới"}), ("DELETE", "", {}),
    ("POST", "/photos", {"photoIds": [str(PHOTO_A)]}), ("DELETE", "/photos", {"photoIds": [str(PHOTO_A)]}),
])
def test_http_other_owner_gets_same_404_as_missing_album(album_client, album_rig, method, suffix, body):
    album = http_album(album_client)
    before = deepcopy((album_rig.uow.state.albums, album_rig.uow.state.links))
    for target in (album, str(uuid4())):
        response = album_client.request(method, f"/v1/albums/{target}{suffix}", headers=B,
                                        json={"requestId": str(uuid4()), **body})
        assert response.status_code == 404
        assert response.json() == {"code": "ALBUM_NOT_FOUND", "message": "Không tìm thấy album.",
                                   "retryable": False}
    assert (album_rig.uow.state.albums, album_rig.uow.state.links) == before


@pytest.mark.parametrize("method,suffix,body", [
    ("PATCH", "", {"name": "Mới", "ownerId": str(OWNER_B)}), ("PATCH", "", {"name": 1}),
    ("PATCH", "", {"name": "Mới", "requestId": "bad-id"}), ("DELETE", "", {"requestId": None}),
    ("POST", "/photos", {}), ("POST", "/photos", {"photoIds": ["bad-id"]}),
    ("DELETE", "/photos", {"photoIds": [str(PHOTO_A)], "ownerId": str(OWNER_B)}),
])
def test_http_invalid_body_uses_common_error_and_changes_nothing(album_client, album_rig, method, suffix, body):
    album = http_album(album_client)
    before = deepcopy((album_rig.uow.state.albums, album_rig.uow.state.links))
    response = album_client.request(method, f"/v1/albums/{album}{suffix}", headers=A,
                                    json={"requestId": str(uuid4()), **body})
    assert response.status_code == 422
    assert set(response.json()) == {"code", "message", "retryable"}
    assert (album_rig.uow.state.albums, album_rig.uow.state.links) == before


def test_http_business_errors_and_unauthenticated(album_client):
    album = http_album(album_client)
    http_album_name = album_client.post("/v1/albums", headers=A, json={
        "requestId": str(uuid4()), "name": "Đà Lạt"}).json()["album"]["name"]
    cases = [
        ("PATCH", "", {"name": http_album_name}, 409, "ALBUM_NAME_EXISTS"),
        ("PATCH", "", {"name": "  "}, 422, "INVALID_ALBUM_NAME"),
        ("POST", "/photos", {"photoIds": [str(PHOTO_B)]}, 404, "PHOTO_UNAVAILABLE"),
        ("POST", "/photos", {"photoIds": []}, 422, "INVALID_PHOTO_SELECTION"),
        ("DELETE", "/photos", {"photoIds": [str(PHOTO_A)] * 2}, 422, "INVALID_PHOTO_SELECTION"),
    ]
    for method, suffix, body, status, code in cases:
        response = album_client.request(method, f"/v1/albums/{album}{suffix}", headers=A,
                                        json={"requestId": str(uuid4()), **body})
        assert (response.status_code, response.json()["code"]) == (status, code)
    response = album_client.request("DELETE", f"/v1/albums/{album}", json={"requestId": str(uuid4())})
    assert (response.status_code, response.json()["code"]) == (401, "SESSION_INVALID")


def test_http_replay_and_conflict(album_client):
    album = http_album(album_client)
    body = {"requestId": str(uuid4()), "name": "Đà Lạt"}
    first = album_client.patch(f"/v1/albums/{album}", headers=A, json=body)
    replay = album_client.patch(f"/v1/albums/{album}", headers=A, json=body)
    assert first.status_code == replay.status_code == 200 and first.json() == replay.json()
    conflict = album_client.patch(f"/v1/albums/{album}", headers=A, json={**body, "name": "Huế"})
    assert (conflict.status_code, conflict.json()["code"]) == (409, "IDEMPOTENCY_CONFLICT")


def test_router_operations_match_published_contract(album_rig):
    import json
    from pathlib import Path
    from fastapi import FastAPI
    from api.albums.router import AlbumDependencies, create_router

    app = FastAPI()
    app.include_router(create_router(AlbumDependencies(album_rig.service, lambda: None)))
    served = {(path, method, operation["operationId"])
              for path, methods in app.openapi()["paths"].items() for method, operation in methods.items()}
    contract = json.loads((Path(__file__).resolve().parents[4] / "contracts/openapi/albums.yaml")
                          .read_text(encoding="utf-8"))
    published = {(path, method, operation["operationId"])
                 for path, methods in contract["paths"].items() for method, operation in methods.items()}
    assert served == published
