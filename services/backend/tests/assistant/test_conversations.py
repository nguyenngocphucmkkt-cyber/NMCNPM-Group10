from concurrent.futures import ThreadPoolExecutor
from uuid import UUID, uuid4

import pytest

from api.albums.domain import AlbumError
from api.assistant.context import ContextBuilder
from api.assistant.ports import SearchResult
from api.integrations.llm.gateway import LlmError
from api.integrations.llm.models import IntentState
from services.backend.tests.assistant.helpers import OWNER_A, OWNER_B, PHOTO_A, PHOTO_A2, PHOTO_B, Counter, intent


def send(rig, value, text="Tìm ảnh", request_id=None, **kwargs):
    rig.parser.values.append(value)
    return rig.service.handle_message(OWNER_A, rig.conversation, text, request_id or uuid4(), **kwargs)


def test_followup_retains_unspecified_criteria_and_clears_explicit_null(rig):
    send(rig, intent(changes={"contentText": "biển", "ocrKeyword": "Đà Nẵng", "provinceCode": "79"}))
    reply = send(rig, intent(task=None, changes={"dateFrom": "2026-01-01"}))
    assert reply["state"]["criteria"]["contentText"] == "biển"
    assert rig.search.calls[-1][1]["ocrKeyword"] == "Đà Nẵng"
    reply = send(rig, intent(task=None, changes={"ocrKeyword": None}), text="Bỏ điều kiện chữ")
    assert reply["state"]["criteria"]["ocrKeyword"] is None
    assert reply["stateVersion"] == 3
    assert len(rig.service.get(OWNER_A, rig.conversation)["messages"]) == 6


def test_two_questions_then_card_conditions_bypass_parser_and_share_quota(rig):
    for expected in (1, 2):
        reply = send(rig, intent(missing=["DESCRIPTION"]))
        assert reply["state"]["clarificationCount"] == expected
        assert reply["conditionCard"] is None
    reply = send(rig, intent(task=None, missing=["DESCRIPTION"]))
    assert reply["conditionCard"]["missingInfo"] == ["DESCRIPTION"]
    calls = len(rig.parser.contexts)
    reply = rig.service.submit_conditions(OWNER_A, rig.conversation,
        {"criteria": {"ocrKeyword": "Hà Nội"}}, uuid4())
    assert reply["reply"]["kind"] == "SEARCH_RESULT"
    assert reply["state"]["clarificationCount"] == 0
    assert len(rig.parser.contexts) == calls
    assert len(rig.limiter.acquisitions) == 4
    assert rig.limiter.releases == rig.limiter.acquisitions
    owner, criteria, origin, permit = rig.search.calls[0]
    assert owner == OWNER_A and origin == "AGENT" and permit == rig.limiter.acquisitions[-1]
    assert criteria["ocrKeyword"] == "Hà Nội"


def test_bad_conditions_keep_card_and_valid_state(rig):
    for _ in range(3):
        send(rig, intent(missing=["TIME"]))
    reply = rig.service.submit_conditions(OWNER_A, rig.conversation,
        {"criteria": {"dateFrom": "2026-03-01", "dateTo": "2026-01-01"}}, uuid4())
    assert reply["conditionCard"]["fieldErrors"]
    assert reply["state"]["criteria"]["dateFrom"] is None
    assert not rig.search.calls
    reply = rig.service.submit_conditions(OWNER_A, rig.conversation,
        {"criteria": {"dateFrom": "2026-01-01", "dateTo": "2026-03-01"}}, uuid4())
    assert reply["reply"]["kind"] == "SEARCH_RESULT"
    assert reply["state"]["clarificationCount"] == 0


def test_null_and_whitespace_conditions_do_not_become_search(rig):
    for _ in range(3):
        send(rig, intent(missing=["DESCRIPTION"]))
    reply = rig.service.submit_conditions(OWNER_A, rig.conversation, {"criteria": None}, uuid4())
    assert reply["conditionCard"] is not None and not rig.search.calls
    reply = rig.service.submit_conditions(OWNER_A, rig.conversation,
        {"criteria": {"contentText": "   "}}, uuid4())
    assert reply["conditionCard"] is not None and not rig.search.calls


def test_replay_is_not_a_new_quota_turn_and_input_conflict_is_409(rig):
    request = uuid4()
    reply = send(rig, intent(changes={"contentText": "mèo"}), request_id=request)
    assert rig.service.handle_message(OWNER_A, rig.conversation, "Tìm ảnh", request) == reply
    with pytest.raises(AlbumError, match="requestId") as error:
        rig.service.handle_message(OWNER_A, rig.conversation, "khác", request)
    assert error.value.status == 409
    assert len(rig.search.calls) == len(rig.limiter.acquisitions) == 1


def test_failed_append_retries_snapshot_without_model_or_search(rig, monkeypatch):
    original = rig.repo.append_turn
    monkeypatch.setattr(rig.repo, "append_turn", lambda *args: (_ for _ in ()).throw(
        AlbumError("STORAGE", "tạm lỗi", 503, True)))
    request = uuid4()
    with pytest.raises(AlbumError) as error:
        send(rig, intent(changes={"contentText": "mèo"}), request_id=request)
    assert error.value.code == "CONVERSATION_SAVE_FAILED"
    assert not rig.uow.state.conversations[rig.conversation].messages
    assert rig.uow.state.requests[OWNER_A, request].result["turn"]
    monkeypatch.setattr(rig.repo, "append_turn", original)
    reply = rig.service.handle_message(OWNER_A, rig.conversation, "Tìm ảnh", request)
    assert reply["reply"]["kind"] == "SEARCH_RESULT"
    assert len(rig.parser.contexts) == len(rig.search.calls) == 1
    assert len(rig.uow.state.conversations[rig.conversation].messages) == 2


def test_new_turn_recovers_unsaved_turn_before_building_context(rig, monkeypatch):
    original = rig.repo.append_turn
    monkeypatch.setattr(rig.repo, "append_turn", lambda *args: (_ for _ in ()).throw(
        AlbumError("STORAGE", "tạm lỗi", 503, True)))
    with pytest.raises(AlbumError):
        send(rig, intent(changes={"contentText": "biển"}))
    monkeypatch.setattr(rig.repo, "append_turn", original)
    reply = send(rig, intent(task=None, changes={"provinceCode": "79"}))
    assert reply["stateVersion"] == 2
    assert rig.parser.contexts[-1].state.criteria.contentText == "biển"
    assert len(rig.uow.state.conversations[rig.conversation].messages) == 4


@pytest.mark.parametrize("failure", [LlmError("LLM_TIMEOUT", "Hết giờ", True),
                                     LlmError("LLM_INVALID_RESPONSE", "Sai cấu trúc")])
def test_llm_error_retains_text_state_and_releases_slot(rig, failure):
    reply = send(rig, failure, text="câu cần giữ")
    assert reply["reply"]["kind"] == "ERROR" and not rig.search.calls
    assert rig.uow.state.conversations[rig.conversation].messages[0]["content"] == "câu cần giữ"
    assert reply["state"]["currentTask"] == "NONE"
    assert rig.limiter.releases == rig.limiter.acquisitions


def test_focus_survives_clarification_but_display_is_empty(rig):
    send(rig, intent(changes={"contentText": "biển"}))
    reply = send(rig, intent(task=None, missing=["TIME"]))
    assert reply["photoIds"] == []
    assert reply["state"]["focusPhotoIds"] == [str(PHOTO_A), str(PHOTO_A2)]
    assert rig.service.get(OWNER_A, rig.conversation)["photoIds"] == []


@pytest.mark.parametrize("status", ["EMPTY", "PARTIAL", "FAILED"])
def test_search_status_is_not_conflated_with_empty(rig, status):
    rig.search.result = SearchResult(status, (PHOTO_A,) if status == "PARTIAL" else (), ("OCR",))
    reply = send(rig, intent(changes={"contentText": "biển"}))
    assert reply["searchStatus"] == status
    assert reply["reply"]["kind"] == ("ERROR" if status == "FAILED" else "SEARCH_RESULT")


def test_foreign_search_photos_never_enter_response_or_state(rig):
    rig.search.result = SearchResult("COMPLETE", (PHOTO_B,))
    reply = send(rig, intent(changes={"contentText": "biển"}))
    assert reply["photoIds"] == [] and reply["state"]["focusPhotoIds"] == []
    assert reply["reply"]["kind"] == "ERROR"


def test_out_of_scope_and_unapproved_tools_do_not_execute(rig):
    reply = send(rig, intent(task=None, out=True))
    assert reply["reply"]["kind"] == "TEXT" and not rig.search.calls
    with pytest.raises(AlbumError) as error:
        rig.service.tools.invoke("delete_sql", OWNER_A, {}, permit=None)
    assert error.value.code == "TOOL_NOT_ALLOWED"


def test_cross_owner_get_send_and_deleted_conversation_are_404(rig):
    with pytest.raises(AlbumError) as error:
        rig.service.get(OWNER_B, rig.conversation)
    assert error.value.status == 404
    with pytest.raises(AlbumError) as error:
        rig.service.handle_message(OWNER_B, rig.conversation, "abc", uuid4())
    assert error.value.status == 404
    rig.uow.state.conversations[rig.conversation].deleted_at = rig.service.clock()
    with pytest.raises(AlbumError) as error:
        rig.service.handle_message(OWNER_A, rig.conversation, "abc", uuid4())
    assert error.value.status == 404 and not rig.parser.contexts


def test_context_counts_entire_serialized_state_and_preserves_new_text():
    builder = ContextBuilder(Counter(), max_tokens=1000)
    messages = [{"role": "user", "content": "x"*80 + str(i)} for i in range(15)]
    context = builder.build(IntentState(), "câu mới", messages)
    assert len(context.recentMessages) <= 10
    assert Counter().count(context.model_dump_json()) <= 1000
    assert context.recentMessages[-1].content.endswith("14")
    with pytest.raises(AlbumError) as error:
        builder.build(IntentState(), "x"*1001, messages)
    assert error.value.code == "CONTEXT_TOO_LARGE"


def test_simultaneous_same_turn_creates_one_pair(rig):
    rig.parser.values.append(intent(changes={"contentText": "biển"}))
    request = uuid4()
    with ThreadPoolExecutor(max_workers=2) as workers:
        results = list(workers.map(lambda _: rig.service.handle_message(
            OWNER_A, rig.conversation, "abc", request), range(2)))
    assert results[0] == results[1]
    assert len(rig.parser.contexts) == 1
    assert len(rig.uow.state.conversations[rig.conversation].messages) == 2


def test_router_is_independent_and_rejects_body_owner(client, rig):
    base = f"/v1/conversations/{rig.conversation}"
    response = client.get(base, headers={"x-actor": "B"})
    assert response.status_code == 404
    assert set(response.json()) == {"code", "message", "retryable"}
    response = client.post(base+"/messages", json={"requestId": str(uuid4()), "text": "abc", "ownerId": str(OWNER_A)})
    assert response.status_code == 422
    rig.parser.values.append(intent(changes={"contentText": "biển"}))
    response = client.post(base+"/messages", json={"requestId": str(uuid4()), "text": "abc"})
    assert response.status_code == 200
    assert response.json()["reply"]["sequenceNo"] == 2


# --- Hồi quy review U017 (thẻ điều kiện, focus, lựa chọn, permit) ---

def show_card(rig, missing=("DESCRIPTION",)):
    for _ in range(3):
        reply = send(rig, intent(missing=list(missing)))
    assert reply["conditionCard"] is not None
    return reply


def test_conditions_not_expected_is_409_without_permit_or_turn(rig, client):
    stored = dict(rig.uow.state.requests)
    with pytest.raises(AlbumError) as error:
        rig.service.submit_conditions(OWNER_A, rig.conversation, {"criteria": {"ocrKeyword": "x"}}, uuid4())
    assert error.value.code == "CONDITIONS_NOT_EXPECTED" and error.value.status == 409
    assert not rig.limiter.acquisitions and rig.uow.state.requests == stored
    assert not rig.uow.state.conversations[rig.conversation].messages
    response = client.post(f"/v1/conversations/{rig.conversation}/conditions",
                           json={"requestId": str(uuid4()), "criteria": {"ocrKeyword": "x"}})
    assert response.status_code == 409 and response.json()["code"] == "CONDITIONS_NOT_EXPECTED"
    assert not rig.limiter.acquisitions


def test_conditions_rejected_until_card_actually_shown(rig):
    for _ in range(2):
        reply = send(rig, intent(missing=["DESCRIPTION"]))
    assert reply["state"]["clarificationCount"] == 2 and reply["conditionCard"] is None
    acquired = len(rig.limiter.acquisitions)
    with pytest.raises(AlbumError) as error:
        rig.service.submit_conditions(OWNER_A, rig.conversation, {"criteria": {"ocrKeyword": "x"}}, uuid4())
    assert error.value.code == "CONDITIONS_NOT_EXPECTED"
    assert len(rig.limiter.acquisitions) == acquired
    send(rig, intent(task=None, missing=["DESCRIPTION"]))
    reply = rig.service.submit_conditions(OWNER_A, rig.conversation, {"criteria": {"ocrKeyword": "x"}}, uuid4())
    assert reply["reply"]["kind"] == "SEARCH_RESULT"
    # Thẻ đã dùng xong: không nhận thêm điều kiện khi chưa hiện thẻ mới.
    with pytest.raises(AlbumError) as error:
        rig.service.submit_conditions(OWNER_A, rig.conversation, {"criteria": {"ocrKeyword": "y"}}, uuid4())
    assert error.value.code == "CONDITIONS_NOT_EXPECTED"


def test_conditions_only_accept_fields_of_current_task(rig):
    show_card(rig)
    reply = rig.service.submit_conditions(OWNER_A, rig.conversation,
        {"albumName": "Không thuộc tìm ảnh", "selectedPhotoIds": [PHOTO_A]}, uuid4())
    assert reply["conditionCard"]["fieldErrors"].keys() == {"albumName", "selectedPhotoIds"}
    assert reply["state"]["selectedPhotoIds"] == [] and not rig.search.calls
    reply = rig.service.submit_conditions(OWNER_A, rig.conversation, {"criteria": {"ocrKeyword": "vé"}}, uuid4())
    assert reply["reply"]["kind"] == "SEARCH_RESULT"


def test_out_of_range_position_keeps_focus_and_selection(rig):
    send(rig, intent(changes={"contentText": "biển"}))
    reply = send(rig, intent(task=None, references=[{"kind": "PHOTO_POSITION", "position": 5, "name": None}]))
    assert reply["reply"]["kind"] == "CLARIFICATION" and "PHOTOS" in reply["state"]["missingInfo"]
    assert reply["state"]["focusPhotoIds"] == [str(PHOTO_A), str(PHOTO_A2)]
    reply = send(rig, intent(task=None, references=[{"kind": "PHOTO_POSITION", "position": 2, "name": None}]))
    assert reply["state"]["selectedPhotoIds"] == [str(PHOTO_A2)] and reply["state"]["missingInfo"] == []


def test_failed_search_keeps_previous_focus(rig):
    send(rig, intent(changes={"contentText": "biển"}))
    rig.search.result = SearchResult("FAILED")
    reply = send(rig, intent(task=None, changes={"provinceCode": "79"}))
    assert reply["searchStatus"] == "FAILED" and reply["reply"]["kind"] == "ERROR"
    assert reply["state"]["focusPhotoIds"] == [str(PHOTO_A), str(PHOTO_A2)]
    assert rig.uow.state.conversations[rig.conversation].focus_search_status == "COMPLETE"


def test_empty_search_keeps_previous_focus(rig):
    # T2 §4.2.13: focus_photo_ids không thay bằng danh sách kết quả rỗng của phản hồi mới.
    send(rig, intent(changes={"contentText": "biển"}))
    rig.search.result = SearchResult("EMPTY")
    reply = send(rig, intent(task=None, changes={"provinceCode": "79"}))
    assert reply["searchStatus"] == "EMPTY" and reply["reply"]["kind"] == "SEARCH_RESULT"
    assert reply["state"]["focusPhotoIds"] == [str(PHOTO_A), str(PHOTO_A2)]
    assert rig.uow.state.conversations[rig.conversation].focus_search_status == "COMPLETE"


def test_invalid_selected_photos_rejected_before_llm_and_permit(rig, client):
    for photos, status in (([PHOTO_A, PHOTO_A], 422), ([PHOTO_B], 404)):
        with pytest.raises(AlbumError) as error:
            send(rig, intent(), selectedPhotoIds=photos)
        assert error.value.status == status
        rig.parser.values.clear()
    response = client.post(f"/v1/conversations/{rig.conversation}/messages",
                           json={"requestId": str(uuid4()), "text": "abc", "selectedPhotoIds": [str(PHOTO_B)]})
    assert response.status_code == 404
    assert not rig.parser.contexts and not rig.limiter.acquisitions
    assert not rig.uow.state.conversations[rig.conversation].messages


def test_selected_album_must_be_owned_before_it_satisfies_album(rig):
    other = rig.albums.create_album(OWNER_B, "Của B", uuid4())["album"]["albumId"]
    with pytest.raises(AlbumError) as error:
        send(rig, intent(task="GET_INFO"), selectedAlbumId=UUID(other))
    assert error.value.status == 404 and not rig.limiter.acquisitions
    rig.parser.values.clear()
    album = UUID(rig.albums.create_album(OWNER_A, "Của A", uuid4())["album"]["albumId"])
    reference = [{"kind": "ALBUM_NAME", "position": None, "name": "Của A"}]
    reply = send(rig, intent(task="GET_INFO", references=reference), selectedAlbumId=album)
    assert "ALBUM" not in reply["state"]["missingInfo"]
    del rig.uow.state.albums[album]  # album bị xóa: mã trong state không còn thỏa ALBUM
    reply = send(rig, intent(task=None, references=reference))
    assert reply["state"]["selectedAlbumId"] == str(album)
    assert reply["reply"]["kind"] == "CLARIFICATION" and reply["state"]["missingInfo"] == ["ALBUM"]
