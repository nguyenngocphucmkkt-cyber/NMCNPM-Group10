from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from uuid import UUID, uuid4

import pytest

from api.assistant.domain import AssistantError
from api.assistant.ports import SearchResult
from conftest import OWNER_A, OWNER_B, PHOTO_A, PHOTO_A2, PHOTO_B, intent


def prepare(rig, *, photos=None, name=" Du lịch "):
    rig.parser.values.append(intent(task="CREATE_ALBUM", changes={"contentText": "biển"}, name=name))
    options = {"selectedPhotoIds": photos} if photos is not None else {}
    reply = rig.service.handle_message(OWNER_A, rig.conversation, "Tạo album", uuid4(), **options)
    assert reply["reply"]["kind"] == "PROPOSAL", reply
    return UUID(reply["proposal"]["proposalId"])


def confirm(rig, p, version=1, request_id=None):
    return rig.proposals.confirm(OWNER_A, p, version, request_id or uuid4())


def test_tc_u018_01_no_album_before_confirmation_and_owned_photos_after(rig):
    p = prepare(rig)
    assert not rig.uow.state.albums and not rig.uow.state.links
    result = confirm(rig, p)
    assert result["status"] == "SUCCEEDED"
    album = rig.albums.get(OWNER_A, UUID(result["resultRef"]))
    assert album["name"] == "Du lịch" and set(album["photoIds"]) == {str(PHOTO_A), str(PHOTO_A2)}
    assert len(rig.uow.state.official_requests) == 1
    assert rig.proposals.get(OWNER_A, p)["status"] == "SUCCEEDED"
    assert rig.service.get(OWNER_A, rig.conversation)["messages"][-1]["kind"] == "EXECUTION_RESULT"


def test_tc_u018_02_cancel_and_replay_do_not_write_album(rig):
    p, request = prepare(rig), uuid4()
    result = rig.proposals.cancel(OWNER_A, p, 1, request)
    assert rig.proposals.cancel(OWNER_A, p, 1, request) == result
    with pytest.raises(AssistantError, match="không còn") as error:
        confirm(rig, p)
    assert error.value.code == "PROPOSAL_NOT_PENDING"
    assert not rig.uow.state.albums


def test_tc_u018_03_old_version_rejected_snapshots_and_items_immutable(rig):
    p = prepare(rig)
    old = rig.service.get(OWNER_A, rig.conversation)["messages"][-1]["proposalSnapshot"]
    edited = rig.proposals.edit(OWNER_A, p, 1, uuid4(), photo_ids=[PHOTO_A])
    assert edited["version"] == 2
    assert rig.uow.state.proposal_items[p, 1] == (PHOTO_A, PHOTO_A2)
    assert rig.uow.state.proposal_items[p, 2] == (PHOTO_A,)
    with pytest.raises(AssistantError) as error:
        confirm(rig, p)
    assert error.value.code == "PROPOSAL_VERSION_CONFLICT" and not rig.uow.state.albums
    result = confirm(rig, p, 2)
    assert rig.albums.get(OWNER_A, UUID(result["resultRef"]))["photoIds"] == [str(PHOTO_A)]
    assert rig.service.get(OWNER_A, rig.conversation)["messages"][1]["proposalSnapshot"] == old


def test_tc_u018_04_partial_commit_and_explicit_retry_use_same_album(rig, monkeypatch):
    p = prepare(rig)
    add, attempts = rig.album_repo.add_photo, []
    def failing(owner, album, photo, now, tx):
        # resultRef is already committed before the first photo unit starts.
        assert album in rig.uow.state.albums
        attempts.append(photo)
        if photo == PHOTO_A2 and attempts.count(photo) == 1:
            assert (album, PHOTO_A) in rig.uow.state.links
            raise AssistantError("TRANSIENT_IO", "Lỗi thử nghiệm.", 503, True)
        return add(owner, album, photo, now, tx)
    monkeypatch.setattr(rig.album_repo, "add_photo", failing)
    request = uuid4()
    partial = confirm(rig, p, request_id=request)
    assert partial["status"] == "PARTIAL" and partial["items"][1]["canRetry"]
    assert confirm(rig, p, request_id=request) == partial
    assert attempts == [PHOTO_A, PHOTO_A2]
    result = rig.proposals.retry_incomplete(OWNER_A, request)
    assert result["status"] == "SUCCEEDED" and result["resultRef"] == partial["resultRef"]
    assert attempts == [PHOTO_A, PHOTO_A2, PHOTO_A2]
    assert len(rig.uow.state.albums) == 1 and len(rig.uow.state.links) == 2
    assert rig.proposals.get(OWNER_A, p)["status"] == result["status"]


def test_tc_u018_05_two_concurrent_request_ids_return_one_official_execution(rig):
    p, gate = prepare(rig), Barrier(2)
    def invoke(request):
        gate.wait(timeout=5)
        return confirm(rig, p, request_id=request)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(invoke, [uuid4(), uuid4()]))
    assert results[0] == results[1]
    assert len(rig.uow.state.albums) == len(rig.uow.state.official_requests) == 1
    assert rig.proposals.get_result(OWNER_A, UUID(results[0]["requestId"])) == results[0]
    assert len(rig.uow.state.links) == 2


def test_empty_edit_keeps_version_expiry_and_items(rig):
    p = prepare(rig)
    before = rig.proposals.get(OWNER_A, p)
    with pytest.raises(AssistantError) as error:
        rig.proposals.edit(OWNER_A, p, 1, uuid4(), photo_ids=[])
    assert error.value.code == "EMPTY_SELECTION"
    assert rig.proposals.get(OWNER_A, p) == before


def test_exact_30_minute_expiry_and_edit_refresh(rig):
    p = prepare(rig)
    start = rig.proposals.clock()
    rig.proposals.clock = lambda: start+timedelta(minutes=29)
    edited = rig.proposals.edit(OWNER_A, p, 1, uuid4(), album_name="Tên mới")
    assert edited["expiresAt"] == (start+timedelta(minutes=59)).isoformat()
    rig.proposals.clock = lambda: start+timedelta(minutes=59)
    assert rig.proposals.get(OWNER_A, p)["status"] == "EXPIRED"
    with pytest.raises(AssistantError) as error:
        confirm(rig, p, 2)
    assert error.value.code == "PROPOSAL_EXPIRED" and not rig.uow.state.albums


def test_confirm_replay_after_expiry_and_conversation_deletion(rig):
    p, request = prepare(rig), uuid4()
    result = confirm(rig, p, request_id=request)
    rig.proposals.clock = lambda: rig.service.clock()+timedelta(days=1)
    rig.uow.state.conversations[rig.conversation].deleted_at = rig.service.clock()
    assert confirm(rig, p, request_id=request) == result
    assert confirm(rig, p) == result


def test_request_id_conflicts_for_confirm_alias_and_other_operation(rig):
    p = prepare(rig)
    confirm(rig, p)
    alias = uuid4()
    confirm(rig, p, request_id=alias)
    with pytest.raises(AssistantError) as error:
        confirm(rig, p, version=2, request_id=alias)
    assert error.value.code == "IDEMPOTENCY_CONFLICT"
    with pytest.raises(AssistantError):
        rig.albums.create_album(OWNER_A, "khác", alias)


def test_disappeared_photo_before_confirm_creates_review_version_no_album(rig):
    p = prepare(rig)
    del rig.photos.owners[PHOTO_A2]
    with pytest.raises(AssistantError) as error:
        confirm(rig, p)
    assert error.value.code == "PROPOSAL_REVIEW_REQUIRED"
    assert not rig.uow.state.albums
    assert rig.proposals.get(OWNER_A, p)["version"] == 2
    assert rig.proposals.get(OWNER_A, p)["photoIds"] == [str(PHOTO_A)]
    assert confirm(rig, p, 2)["status"] == "SUCCEEDED"


def test_all_photos_gone_before_confirm_cannot_become_empty_album(rig):
    p = prepare(rig)
    rig.photos.owners.clear()
    with pytest.raises(AssistantError) as error:
        confirm(rig, p)
    assert error.value.code == "EMPTY_SELECTION" and not rig.uow.state.albums
    assert rig.proposals.get(OWNER_A, p)["version"] == 1


def test_photo_gone_after_album_commit_reports_unavailable(rig, monkeypatch):
    p = prepare(rig)
    add = rig.albums.add_confirmed_photo
    def disappear(owner, album, photo, tx):
        if photo == PHOTO_A2:
            del rig.photos.owners[photo]
        add(owner, album, photo, tx)
    monkeypatch.setattr(rig.albums, "add_confirmed_photo", disappear)
    result = confirm(rig, p)
    assert result["status"] == "PARTIAL"
    assert result["items"][1]["status"] == "UNAVAILABLE" and not result["items"][1]["canRetry"]
    with pytest.raises(AssistantError) as error:
        rig.proposals.retry_incomplete(OWNER_A, UUID(result["requestId"]))
    assert error.value.code == "REQUEST_NOT_RETRYABLE"


def test_global_temporary_create_failure_retry_and_no_false_result_ref(rig, monkeypatch):
    p, start = prepare(rig), rig.albums.start_confirmed_album
    def failure(*args):
        raise AssistantError("TRANSIENT_IO", "Lỗi thử nghiệm.", 503, True)
    monkeypatch.setattr(rig.albums, "start_confirmed_album", failure)
    result = confirm(rig, p)
    assert result["status"] == "FAILED" and result["resultRef"] is None
    assert not rig.uow.state.albums
    monkeypatch.setattr(rig.albums, "start_confirmed_album", start)
    retried = rig.proposals.retry_incomplete(OWNER_A, UUID(result["requestId"]))
    assert retried["status"] == "SUCCEEDED" and len(rig.uow.state.albums) == 1


def test_progress_failure_rolls_back_link_and_marks_retryable(rig, monkeypatch):
    p, update = prepare(rig), rig.requests.update_execution
    failed = []
    def fail_once(record, tx):
        if record.result["execution"]["items"][0]["status"] == "SUCCEEDED" and not failed:
            failed.append(True)
            raise AssistantError("PROGRESS_IO", "Lỗi thử nghiệm.", 503, True)
        update(record, tx)
    monkeypatch.setattr(rig.requests, "update_execution", fail_once)
    result = confirm(rig, p)
    album = UUID(result["resultRef"])
    assert result["items"][0]["status"] == "FAILED" and (album, PHOTO_A) not in rig.uow.state.links
    assert (album, PHOTO_A2) in rig.uow.state.links


def test_retry_never_recreates_deleted_result_album(rig, monkeypatch):
    p = prepare(rig)
    monkeypatch.setattr(rig.albums, "add_confirmed_photo", lambda *args: (_ for _ in ()).throw(
        AssistantError("TRANSIENT", "Tạm lỗi", 503, True)))
    result = confirm(rig, p)
    del rig.uow.state.albums[UUID(result["resultRef"])]
    with pytest.raises(AssistantError) as error:
        rig.proposals.retry_incomplete(OWNER_A, UUID(result["requestId"]))
    assert error.value.code == "CONFIRMED_SCOPE_CHANGED" and not rig.uow.state.albums


def test_append_failure_replays_only_saved_turn(rig, monkeypatch):
    p, append = prepare(rig), rig.repo.append_turn
    monkeypatch.setattr(rig.repo, "append_turn", lambda *args: (_ for _ in ()).throw(
        AssistantError("STORAGE", "Tạm lỗi", 503, True)))
    result = confirm(rig, p)
    assert result["status"] == "SUCCEEDED" and len(rig.uow.state.albums) == 1
    monkeypatch.setattr(rig.repo, "append_turn", append)
    assert confirm(rig, p, request_id=UUID(result["requestId"])) == result
    assert len(rig.service.get(OWNER_A, rig.conversation)["messages"]) == 4


def test_followup_from_search_preserves_photo_references(rig):
    rig.parser.values.append(intent(changes={"contentText": "biển"}))
    rig.service.handle_message(OWNER_A, rig.conversation, "Tìm biển", uuid4())
    rig.parser.values.append(intent(task="CREATE_ALBUM", name="Biển", references=[
        {"kind": "FOCUS_PHOTOS", "position": None, "name": None}]))
    result = rig.service.handle_message(OWNER_A, rig.conversation, "Tạo album những ảnh này", uuid4())
    assert result["proposal"]["photoIds"] == [str(PHOTO_A), str(PHOTO_A2)]
    assert len(rig.search.calls) == 1 and not rig.uow.state.albums


def test_partial_search_requires_explicit_consent_even_from_focus(rig):
    rig.search.result = SearchResult("PARTIAL", (PHOTO_A,), ("OCR",))
    rig.parser.values.append(intent(changes={"contentText": "biển"}))
    rig.service.handle_message(OWNER_A, rig.conversation, "Tìm biển", uuid4())
    value = intent(task="CREATE_ALBUM", name="Biển", references=[
        {"kind": "FOCUS_PHOTOS", "position": None, "name": None}])
    rig.parser.values.append(value)
    result = rig.service.handle_message(OWNER_A, rig.conversation, "Tạo album", uuid4())
    assert result["proposal"] is None and not rig.uow.state.proposals
    rig.parser.values.append(value)
    result = rig.service.handle_message(OWNER_A, rig.conversation, "Đồng ý", uuid4(), acceptPartialResults=True)
    assert result["proposal"]["basedOnPartialSearch"]


def test_cross_owner_all_proposal_routes_and_result_are_404(client, rig):
    p = prepare(rig)
    for method, suffix, body in [("get", "", None), ("patch", "", {"expectedVersion": 1,"albumName": "khác"}),
            ("post", "/cancel", {"expectedVersion": 1}), ("post", "/confirm", {"version": 1})]:
        kwargs = {"headers": {"x-actor": "B"}}
        if body is not None:
            kwargs["json"] = {"requestId": str(uuid4()), **body}
        response = getattr(client, method)(f"/v1/proposals/{p}"+suffix, **kwargs)
        assert response.status_code == 404 and set(response.json()) == {"code", "message", "retryable"}
    result = confirm(rig, p)
    with pytest.raises(AssistantError) as error:
        rig.proposals.get_result(OWNER_B, UUID(result["requestId"]))
    assert error.value.status == 404


def test_router_confirm_and_old_version_error(client, rig):
    p = prepare(rig)
    base = f"/v1/proposals/{p}"
    response = client.patch(base, json={"requestId": str(uuid4()), "expectedVersion": 1, "photoIds": []})
    assert response.status_code == 409 and response.json()["code"] == "EMPTY_SELECTION"
    response = client.post(base+"/confirm", json={"requestId": str(uuid4()), "version": 1})
    assert response.status_code == 200 and response.json()["status"] == "SUCCEEDED"
    response = client.post(base+"/cancel", json={"requestId": str(uuid4()), "expectedVersion": 1})
    assert response.status_code == 409


def test_postgres_link_failure_becomes_retryable_progress(rig, monkeypatch):
    import psycopg
    p = prepare(rig)
    monkeypatch.setattr(rig.albums, "add_confirmed_photo", lambda *args: (_ for _ in ()).throw(
        psycopg.OperationalError("provider message must not leak")))
    result = confirm(rig, p)
    assert result["status"] == "PARTIAL" and result["resultRef"]
    assert all(i["canRetry"] and i["error"]["code"] == "ALBUM_STORAGE_ERROR" for i in result["items"])
    assert "provider" not in str(result)


def test_duplicate_or_foreign_edit_rolls_back_version(rig):
    p = prepare(rig)
    for ids in ([PHOTO_A, PHOTO_A], [PHOTO_B]):
        with pytest.raises(AssistantError):
            rig.proposals.edit(OWNER_A, p, 1, uuid4(), photo_ids=ids)
        assert rig.proposals.get(OWNER_A, p)["version"] == 1


def test_task_switch_invalidates_pending_proposal(rig):
    p = prepare(rig)
    rig.parser.values.append(intent(changes={"ocrKeyword": "vé"}))
    rig.service.handle_message(OWNER_A, rig.conversation, "Tìm ảnh khác", uuid4())
    assert rig.proposals.get(OWNER_A, p)["status"] == "EXPIRED"
    with pytest.raises(AssistantError) as error:
        confirm(rig, p)
    assert error.value.code == "PROPOSAL_NOT_PENDING"
