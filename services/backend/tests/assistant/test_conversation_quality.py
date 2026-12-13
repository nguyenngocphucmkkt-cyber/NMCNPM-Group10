"""User journeys, including mistakes that an otherwise valid model response can make."""
from uuid import UUID, uuid4

import pytest

from api.assistant.context import LlmIntentParser
from api.assistant.language import can_clear, control_action
from api.assistant.ports import SearchResult
from api.integrations.llm.gateway import FixedLlmGateway, LlmError
from api.integrations.llm.models import IntentContext, IntentState
from services.backend.tests.assistant.helpers import OWNER_A, PHOTO_A, PHOTO_A2, PHOTO_B, intent


def send(rig, value, text="Tìm ảnh", **options):
    rig.parser.values.append(value)
    return rig.service.handle_message(OWNER_A, rig.conversation, text, uuid4(), **options)


def seed(rig):
    return send(rig, intent(changes={"contentText": "biển", "ocrKeyword": "HỘI AN", "dateFrom": "2026-01-01"}),
                "Tìm ảnh biển có chữ HỘI AN từ đầu năm 2026")


def test_new_subject_drops_unrelated_old_filters(rig):
    seed(rig)
    reply = send(rig, intent(changes={"contentText": "mèo"}), "Tìm ảnh mèo")
    assert reply["state"]["criteria"]["contentText"] == "mèo"
    assert reply["state"]["criteria"]["ocrKeyword"] is None
    assert reply["state"]["criteria"]["dateFrom"] is None


def test_explicit_new_search_asks_for_subject_instead_of_searching_for_khac(rig):
    seed(rig)
    calls = len(rig.search.calls)
    reply = send(rig, intent(task=None), "Tìm ảnh khác")
    assert reply["reply"]["kind"] == "CLARIFICATION"
    assert reply["state"]["focusPhotoIds"] == []
    assert len(rig.search.calls) == calls


def test_refinement_does_not_accept_a_model_resetting_the_search(rig):
    seed(rig)
    parsed = intent(task=None, changes={"provinceCode": "79"}).model_copy(update={"criteriaMode": "REPLACE"})
    reply = send(rig, parsed, "Chỉ lấy ảnh ở thành phố Hồ Chí Minh")
    assert reply["state"]["criteria"]["contentText"] == "biển"
    assert reply["state"]["criteria"]["ocrKeyword"] == "HỘI AN"


@pytest.mark.parametrize("text,field,allowed", [
    ("Bỏ điều kiện chữ, giữ thời gian", "ocrKeyword", True),
    ("Bỏ điều kiện chữ, giữ thời gian", "dateFrom", False),
    ("Không bỏ điều kiện thời gian", "dateFrom", False),
    ("Bỏ địa điểm", "contentText", False),
    ("Bỏ địa điểm", "provinceCode", True),
    ("Bo dieu kien chu", "ocrKeyword", True),
    ("Bỏ tất cả điều kiện", "contentText", True),
])
def test_filter_removal_guard_is_field_specific(text, field, allowed):
    assert can_clear(field, text) is allowed


def test_model_cannot_drop_other_filters_when_user_only_removes_text(rig):
    seed(rig)
    reply = send(rig, intent(task=None, changes={"ocrKeyword": None, "dateFrom": None, "contentText": None}),
                 "Bỏ điều kiện chữ, giữ thời gian")
    assert reply["state"]["criteria"]["ocrKeyword"] is None
    assert reply["state"]["criteria"]["contentText"] == "biển"
    assert reply["state"]["criteria"]["dateFrom"] == "2026-01-01"


def test_photo_ordinal_is_relative_to_display_not_selected_subset(rig):
    seed(rig)
    refs = [{"kind": "PHOTO_POSITION", "position": 2, "name": None}]
    calls = len(rig.search.calls)
    reply = send(rig, intent(task=None, references=refs), "Chọn ảnh thứ hai", selectedPhotoIds=[PHOTO_A])
    assert reply["state"]["selectedPhotoIds"] == [str(PHOTO_A2)]
    assert len(rig.search.calls) == calls


def test_excluding_one_photo_does_not_select_the_excluded_photo(rig):
    seed(rig)
    parsed = intent(task=None, references=[{"kind": "PHOTO_POSITION", "position": 2, "name": None}])
    parsed.selectionMode = "EXCLUDE"
    reply = send(rig, parsed, "Bỏ ảnh thứ hai")
    assert reply["state"]["selectedPhotoIds"] == [str(PHOTO_A)]


def test_invalid_mixed_ordinals_do_not_apply_half_a_selection(rig):
    seed(rig)
    refs = [{"kind": "PHOTO_POSITION", "position": position, "name": None} for position in (1, 99)]
    reply = send(rig, intent(task=None, references=refs), "Chọn ảnh thứ nhất và 99", selectedPhotoIds=[PHOTO_A2])
    assert reply["reply"]["kind"] == "CLARIFICATION"
    assert reply["state"]["selectedPhotoIds"] == [str(PHOTO_A2)]


def test_changing_album_filters_refreshes_and_intersects_the_scope(rig):
    first = send(rig, intent(task="CREATE_ALBUM", name="Biển", changes={"contentText": "biển"}), "Tạo album Biển từ ảnh biển")
    old_id = UUID(first["proposal"]["proposalId"])
    rig.search.result = SearchResult("COMPLETE", (PHOTO_A2,))
    reply = send(rig, intent(task=None, changes={"dateFrom": "2026-01-01"}), "Chỉ lấy ảnh từ đầu năm 2026")
    assert reply["proposal"]["photoIds"] == [str(PHOTO_A2)]
    assert rig.uow.state.proposals[old_id].status == "EXPIRED"
    assert len(rig.search.calls) == 2


def test_empty_album_search_keeps_name_for_next_attempt(rig):
    rig.search.result = SearchResult("EMPTY")
    reply = send(rig, intent(task="CREATE_ALBUM", name="Biển", changes={"contentText": "biển"}), "Tạo album Biển")
    assert reply["searchStatus"] == "EMPTY" and reply["proposal"] is None
    assert rig.uow.state.conversations[rig.conversation].memory.album_name == "Biển"
    rig.search.result = SearchResult("COMPLETE", (PHOTO_A,))
    reply = send(rig, intent(task=None, changes={"contentText": "hoàng hôn"}), "Đổi sang ảnh hoàng hôn")
    assert reply["proposal"]["albumName"] == "Biển"


def test_undo_restores_filters_without_reviving_proposal_or_writing_albums(rig):
    seed(rig)
    send(rig, intent(task=None, changes={"provinceCode": "79"}), "Chỉ lấy ảnh ở thành phố Hồ Chí Minh")
    calls = len(rig.parser.contexts)
    reply = rig.service.handle_message(OWNER_A, rig.conversation, "Hoàn tác", uuid4())
    assert reply["state"]["criteria"]["provinceCode"] is None
    assert reply["state"]["criteria"]["ocrKeyword"] == "HỘI AN"
    assert reply["state"]["pendingProposalId"] is None and not rig.uow.state.albums
    assert len(rig.parser.contexts) == calls


def test_cancel_is_idempotent_and_works_with_a_stale_ui_selection(rig):
    reply = send(rig, intent(task="CREATE_ALBUM", name="Biển", changes={"contentText": "biển"}), "Tạo album Biển")
    proposal_id = UUID(reply["proposal"]["proposalId"])
    key = uuid4()
    cancelled = rig.service.handle_message(OWNER_A, rig.conversation, "Hủy yêu cầu", key, selectedPhotoIds=[PHOTO_B])
    assert cancelled["state"]["currentTask"] == "NONE"
    assert rig.uow.state.proposals[proposal_id].status == "CANCELLED"
    assert rig.service.handle_message(OWNER_A, rig.conversation, "Hủy yêu cầu", key, selectedPhotoIds=[PHOTO_B]) == cancelled


def test_control_words_inside_photo_query_are_data():
    assert control_action('Tìm ảnh có chữ "hủy yêu cầu"') is None
    assert control_action("Tìm ảnh về hoàn tác") is None


def test_older_than_eight_results_is_retrieved_from_durable_snapshots(rig):
    send(rig, intent(changes={"contentText": "biển"}), "Tìm ảnh biển")
    for index in range(12):
        send(rig, intent(changes={"contentText": f"cây {index}"}), f"Tìm ảnh cây {index}")
    assert all(item.sequence != 2 for item in rig.uow.state.conversations[rig.conversation].memory.checkpoints)
    refs = [{"kind": "HISTORY_RESULT", "position": 2, "name": None}]
    reply = send(rig, intent(task="CREATE_ALBUM", name="Biển cũ", references=refs),
                 "Tạo album Biển cũ từ kết quả biển ban đầu")
    assert reply["proposal"]["photoIds"] == [str(PHOTO_A), str(PHOTO_A2)]
    assert any(item["sequence"] == 2 for item in rig.parser.contexts[-1].historyCheckpoints)


def test_consent_reuses_intent_but_refreshes_search_results(rig):
    rig.search.result = SearchResult("PARTIAL", (PHOTO_A,))
    text = "Tạo album Biển từ ảnh biển"
    reply = send(rig, intent(task="CREATE_ALBUM", name="Biển", changes={"contentText": "biển"}), text)
    assert "PARTIAL_RESULTS_CONSENT_REQUIRED" in reply["reply"]["content"]
    rig.search.result = SearchResult("COMPLETE", (PHOTO_A, PHOTO_A2))
    result = rig.service.handle_message(OWNER_A, rig.conversation, text, uuid4(), acceptPartialResults=True)
    assert len(rig.parser.contexts) == 1
    assert result["proposal"]["photoIds"] == [str(PHOTO_A), str(PHOTO_A2)]
    assert len(rig.search.calls) == 2


def test_retry_metadata_is_authoritative_and_readable_clarification_hides_internal_fields(rig):
    reply = send(rig, LlmError("LLM_TIMEOUT", "Hết giờ", True))
    assert reply["recovery"] == {"code": "LLM_TIMEOUT", "retryable": True, "action": "RETRY_TURN"}
    reply = send(rig, intent(task="CREATE_ALBUM"), "Tạo album")
    assert "NEW_NAME" not in reply["reply"]["content"]
    assert "DESCRIPTION" not in reply["reply"]["content"]
    assert "Hủy yêu cầu" in reply["suggestedMessages"]


def test_transient_inference_retry_is_bounded_and_does_not_retry_refusals():
    context = IntentContext(state=IntentState(), text="Tìm ảnh biển")
    gateway = FixedLlmGateway(intents=[LlmError("LLM_UNAVAILABLE", "Tạm lỗi", True), intent()])
    assert LlmIntentParser(gateway).parse(context).task == "SEARCH"
    assert len(gateway.contexts) == 2
    gateway = FixedLlmGateway(intents=[LlmError("LLM_REFUSED", "Từ chối"), intent()])
    with pytest.raises(LlmError):
        LlmIntentParser(gateway).parse(context)
    assert len(gateway.contexts) == 1


def test_additive_selection_preserves_display_order(rig):
    seed(rig)
    parsed = intent(task=None, references=[{"kind": "PHOTO_POSITION", "position": 1, "name": None}])
    parsed.selectionMode = "ADD"
    result = send(rig, parsed, "Thêm ảnh thứ nhất", selectedPhotoIds=[PHOTO_A2])
    assert result["state"]["selectedPhotoIds"] == [str(PHOTO_A), str(PHOTO_A2)]


def test_ambiguous_historical_result_requires_a_choice(rig):
    send(rig, intent(changes={"contentText": "biển", "dateFrom": "2025-01-01"}), "Tìm ảnh biển năm 2025")
    send(rig, intent(changes={"contentText": "biển", "dateFrom": "2026-01-01"}), "Tìm ảnh biển năm 2026")
    ref = {"kind": "HISTORY_RESULT", "position": 2, "name": None}
    result = send(rig, intent(task="CREATE_ALBUM", name="Biển", references=[ref]), "Tạo album từ kết quả biển lúc trước")
    assert result["recovery"]["code"] == "HISTORY_AMBIGUOUS"
    assert not rig.uow.state.proposals


def test_consent_with_different_selection_does_not_reuse_an_old_intent(rig):
    rig.search.result = SearchResult("PARTIAL", (PHOTO_A, PHOTO_A2))
    text = "Tạo album Biển từ ảnh biển"
    send(rig, intent(task="CREATE_ALBUM", name="Biển", changes={"contentText": "biển"}), text)
    rig.parser.values.append(intent(task="CREATE_ALBUM", name="Một ảnh", references=[
        {"kind": "SELECTED_PHOTOS", "position": None, "name": None}]))
    reply = rig.service.handle_message(OWNER_A, rig.conversation, text, uuid4(),
                                       selectedPhotoIds=[PHOTO_A2], acceptPartialResults=True)
    assert len(rig.parser.contexts) == 2
    assert reply["proposal"]["albumName"] == "Một ảnh"
    assert reply["proposal"]["photoIds"] == [str(PHOTO_A2)]


def test_archived_lookup_never_reads_another_accounts_results(rig):
    from services.backend.tests.assistant.helpers import OWNER_B
    seed(rig)
    other = UUID(rig.service.create_conversation(OWNER_B, uuid4())["conversationId"])
    rig.search.result = SearchResult("COMPLETE", (PHOTO_B,))
    rig.parser.values.append(intent(changes={"contentText": "PRIVATE_SUBJECT"}))
    rig.service.handle_message(OWNER_B, other, "Tìm ảnh riêng", uuid4())
    with rig.uow.transaction() as tx:
        assert rig.requests.find_checkpoints(OWNER_A, rig.conversation, "PRIVATE_SUBJECT", tx) == []
        assert rig.requests.find_checkpoints(OWNER_B, rig.conversation, "biển", tx) == []
        assert rig.requests.find_checkpoints(OWNER_A, rig.conversation, "biển", tx)
        assert rig.requests.find_checkpoints(OWNER_B, other, "PRIVATE_SUBJECT", tx)


def test_http_reply_contract_accepts_new_recovery_and_suggestions(rig):
    from pathlib import Path
    import jsonschema
    import yaml
    from referencing import Registry, Resource
    from referencing.jsonschema import DRAFT202012
    source = Path(__file__).resolve().parents[4] / "contracts/openapi/assistant.yaml"
    registry = Registry().with_resources((path.as_uri(), Resource.from_contents(
        yaml.safe_load(path.read_text(encoding="utf-8")), default_specification=DRAFT202012))
        for path in (source, source.with_name("common.yaml")))
    validator = jsonschema.Draft202012Validator({"$ref": source.as_uri()+"#/components/schemas/AgentReply"}, registry=registry)
    validator.validate(seed(rig))
    validator.validate(send(rig, LlmError("LLM_TIMEOUT", "Hết giờ", True)))
    validator.validate(rig.service.handle_message(OWNER_A, rig.conversation, "Hoàn tác", uuid4()))


def test_overlong_message_is_rejected_before_model_quota_and_storage(rig):
    from api.assistant.domain import AssistantError
    before = len(rig.uow.state.requests)
    with pytest.raises(AssistantError) as error:
        rig.service.handle_message(OWNER_A, rig.conversation, "x"*8001, uuid4())
    assert error.value.status == 422
    assert not rig.parser.contexts and not rig.limiter.acquisitions
    assert len(rig.uow.state.requests) == before
