from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from threading import Barrier
from uuid import UUID, uuid4

import pytest

from api.albums.domain import AlbumError
from api.albums.memory import MemoryAlbumRepository, MemoryRequestStore
from api.albums.service import AlbumService
from .conftest import OWNER_A, OWNER_B, PHOTO_A, PHOTO_B, PHOTO_UNPROCESSED


def test_u011_01_trim_and_include_photo_whose_analysis_failed(album_rig):
    before = deepcopy(album_rig.photos.photos)
    result = album_rig.service.create_album(OWNER_A, " \u00a0Du  lịch\u2003 ", uuid4(),
                                            [PHOTO_UNPROCESSED, PHOTO_A])
    assert result["album"]["name"] == "Du  lịch"
    assert result["album"]["photoIds"] == [str(PHOTO_A), str(PHOTO_UNPROCESSED)]
    assert result["album"]["photoCount"] == 2
    assert len(album_rig.uow.state.albums) == 1
    assert len(album_rig.uow.state.links) == 2
    assert album_rig.photos.photos == before


@pytest.mark.parametrize("name", ["", " ", "\t\n", "\u00a0", "\u2003", "a" * 256, "a\x00b"])
def test_u011_02_invalid_name_leaves_no_album(album_rig, name):
    with pytest.raises(AlbumError) as caught:
        album_rig.service.create_album(OWNER_A, name, uuid4(), [PHOTO_A])
    assert caught.value.code == "INVALID_ALBUM_NAME"
    assert not album_rig.uow.state.albums
    assert not album_rig.uow.state.links


def test_name_limit_after_trim_case_accent_and_owner_scope(album_rig):
    for owner, name in [(OWNER_A, " Du lịch "), (OWNER_A, "du lịch"),
                        (OWNER_A, "Du lich"), (OWNER_B, "Du lịch"),
                        (OWNER_A, " " + "ắ" * 255 + " ")]:
        album_rig.service.create_album(owner, name, uuid4())
    assert len(album_rig.uow.state.albums) == 5


def test_u011_03_duplicate_name_does_not_change_original(album_rig):
    album_rig.service.create_album(OWNER_A, "Du lịch", uuid4(), [PHOTO_A])
    before_albums = deepcopy(album_rig.uow.state.albums)
    before_links = deepcopy(album_rig.uow.state.links)
    with pytest.raises(AlbumError, match="Tên album đã tồn tại"):
        album_rig.service.create_album(OWNER_A, "  Du lịch  ", uuid4(), [PHOTO_UNPROCESSED])
    assert album_rig.uow.state.albums == before_albums
    assert album_rig.uow.state.links == before_links


@pytest.mark.parametrize("bad_photo", [PHOTO_B, UUID(int=999)])
def test_u011_04_foreign_or_missing_photo_rejects_entire_selection(album_rig, bad_photo):
    with pytest.raises(AlbumError) as caught:
        album_rig.service.create_album(OWNER_A, "Du lịch", uuid4(), [PHOTO_A, bad_photo])
    assert caught.value.code == "PHOTO_UNAVAILABLE"
    assert caught.value.status == 404
    assert str(OWNER_B) not in caught.value.message
    assert not album_rig.uow.state.albums
    assert not album_rig.uow.state.links


def test_deleting_photo_is_unavailable(album_rig):
    album_rig.photos.photos[PHOTO_A] = (OWNER_A, "DELETING", "SUCCEEDED")
    with pytest.raises(AlbumError) as caught:
        album_rig.service.create_album(OWNER_A, "Du lịch", uuid4(), [PHOTO_A])
    assert caught.value.code == "PHOTO_UNAVAILABLE"


def test_u011_05_replay_after_lost_response_and_new_service_instance(album_rig):
    request = uuid4()
    first = album_rig.service.create_album(OWNER_A, " Du lịch ", request, [PHOTO_A])
    # Discard the first HTTP response; a new service must rely on the request store.
    restarted = AlbumService(album_rig.repository, album_rig.photos,
                             album_rig.requests, album_rig.uow)
    album_rig.photos.photos.clear()
    again = restarted.create_album(OWNER_A, "Du lịch", request, [PHOTO_A])
    assert again == first
    assert len(album_rig.photos.calls) == 1
    assert len(album_rig.uow.state.albums) == len(album_rig.uow.state.links) == 1
    again["album"]["name"] = "Client mutation"
    assert restarted.create_album(OWNER_A, "Du lịch", request, [PHOTO_A]) == first
    with pytest.raises(AlbumError) as caught:
        restarted.create_album(OWNER_A, "Khác", request, [PHOTO_A])
    assert caught.value.code == "IDEMPOTENCY_CONFLICT"


def test_failed_request_is_replayed_and_cannot_be_repurposed(album_rig):
    request = uuid4()
    for _ in range(2):
        with pytest.raises(AlbumError) as caught:
            album_rig.service.create_album(OWNER_A, "Du lịch", request, [PHOTO_B])
        assert caught.value.code == "PHOTO_UNAVAILABLE"
    assert len(album_rig.photos.calls) == 1
    with pytest.raises(AlbumError) as caught:
        album_rig.service.create_album(OWNER_A, "Du lịch", request, [PHOTO_A])
    assert caught.value.code == "IDEMPOTENCY_CONFLICT"


def test_album_and_all_links_roll_back_after_second_link_fails(album_rig):
    class FailingRepository(MemoryAlbumRepository):
        def add_photo(self, owner_id, album_id, photo_id, added_at, transaction):
            super().add_photo(owner_id, album_id, photo_id, added_at, transaction)
            if photo_id == PHOTO_UNPROCESSED:
                raise AlbumError("ALBUM_STORAGE_ERROR", "Lỗi ghi thử nghiệm.", 503, True)

    album_rig.service.repository = FailingRepository()
    request = uuid4()
    with pytest.raises(AlbumError):
        album_rig.service.create_album(OWNER_A, "Du lịch", request, [PHOTO_A, PHOTO_UNPROCESSED])
    assert not album_rig.uow.state.albums
    assert not album_rig.uow.state.links
    assert album_rig.uow.state.requests[(OWNER_A, request)].http_status == 503


def test_request_save_failure_rolls_back_album_and_links(album_rig):
    class FailingStore(MemoryRequestStore):
        def save(self, record, transaction):
            super().save(record, transaction)
            raise RuntimeError("Injected failure after request write")

    album_rig.service.requests = FailingStore()
    with pytest.raises(RuntimeError):
        album_rig.service.create_album(OWNER_A, "Du lịch", uuid4(), [PHOTO_A])
    assert not album_rig.uow.state.albums
    assert not album_rig.uow.state.links
    assert not album_rig.uow.state.requests


def test_two_concurrent_creates_with_same_request_only_create_once(album_rig):
    request = uuid4()
    gate = Barrier(2)

    def create():
        gate.wait(timeout=5)
        return album_rig.service.create_album(OWNER_A, "Du lịch", request, [PHOTO_A])

    with ThreadPoolExecutor(max_workers=2) as pool:
        calls = [pool.submit(create) for _ in range(2)]
        results = [call.result(timeout=10) for call in calls]
    assert results[0] == results[1]
    assert len(album_rig.uow.state.albums) == len(album_rig.uow.state.links) == 1
    assert len(album_rig.photos.calls) == 1


def test_concurrent_different_inputs_with_same_request_cannot_both_succeed(album_rig):
    request = uuid4()
    gate = Barrier(2)

    def create(name):
        gate.wait(timeout=5)
        try:
            return album_rig.service.create_album(OWNER_A, name, request)
        except AlbumError as error:
            return error.code

    with ThreadPoolExecutor(max_workers=2) as pool:
        calls = [pool.submit(create, name) for name in ("Album 1", "Album 2")]
        results = [call.result(timeout=10) for call in calls]
    assert sum(isinstance(result, dict) for result in results) == 1
    assert results.count("IDEMPOTENCY_CONFLICT") == 1
    assert len(album_rig.uow.state.albums) == 1


def test_concurrent_requests_with_same_name_only_create_one_album(album_rig):
    gate = Barrier(2)

    def create():
        gate.wait(timeout=5)
        try:
            return album_rig.service.create_album(OWNER_A, "Du lịch", uuid4())
        except AlbumError as error:
            return error.code

    with ThreadPoolExecutor(max_workers=2) as pool:
        calls = [pool.submit(create) for _ in range(2)]
        results = [call.result(timeout=10) for call in calls]
    assert sum(isinstance(result, dict) for result in results) == 1
    assert results.count("ALBUM_NAME_EXISTS") == 1
    assert len(album_rig.uow.state.albums) == 1


def test_open_other_owners_album_returns_not_found_and_list_is_isolated(album_rig):
    result = album_rig.service.create_album(OWNER_A, "Du lịch", uuid4())
    with pytest.raises(AlbumError) as caught:
        album_rig.service.get(OWNER_B, UUID(result["album"]["albumId"]))
    assert caught.value.code == "ALBUM_NOT_FOUND"
    assert caught.value.status == 404
    assert album_rig.service.list(OWNER_B)["items"] == []


def test_same_request_id_is_scoped_to_owner(album_rig):
    request = uuid4()
    a = album_rig.service.create_album(OWNER_A, "Du lịch", request)
    b = album_rig.service.create_album(OWNER_B, "Du lịch", request)
    assert a["album"]["albumId"] != b["album"]["albumId"]


def test_pagination_has_stable_tie_break_and_correct_empty_pages(album_rig):
    for number in range(31):
        album_rig.service.create_album(OWNER_A, str(number), uuid4())
    page1 = album_rig.service.list(OWNER_A)
    page2 = album_rig.service.list(OWNER_A, 2)
    assert len(page1["items"]) == 30 and page1["hasMore"]
    assert len(page2["items"]) == 1 and not page2["hasMore"]
    ids = [item["albumId"] for item in page1["items"] + page2["items"]]
    assert ids == sorted(set(ids))
    assert album_rig.service.list(OWNER_A, 3)["items"] == []


def test_photo_pagination_and_summary_share_total_count(album_rig):
    ids = [UUID(int=number + 100) for number in range(31)]
    album_rig.photos.photos.update({photo: (OWNER_A, "ACTIVE", "FAILED") for photo in ids})
    result = album_rig.service.create_album(OWNER_A, "Du lịch", uuid4(), list(reversed(ids)))
    album = result["album"]
    assert album["photoCount"] == 31
    assert album["photoIds"] == [str(photo) for photo in ids[:30]]
    assert album["hasMore"]
    next_page = album_rig.service.get(OWNER_A, UUID(album["albumId"]), 2)
    assert next_page["photoIds"] == [str(ids[-1])]
    assert next_page["photoCount"] == 31 and not next_page["hasMore"]

