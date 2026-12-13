"""Local regressions for memory, compaction, recall, bounds and authorization."""
from copy import deepcopy
import json
from uuid import uuid4

import pytest

from api.adapters import EstimatedTokenCounter
from api.assistant.context import ContextBuilder
from api.assistant.harness_memory import HarnessMemory
from api.assistant.ports import SearchResult
from api.assistant.postgres import conversation_state_to_db, state_from_db
from api.assistant.runtime import TurnBudget
from api.integrations.llm.gateway import LlmError
from api.integrations.llm.models import IntentState
from services.backend.tests.assistant.helpers import OWNER_A, PHOTO_A, PHOTO_A2, intent


def send(rig, value, text, **options):
    rig.parser.values.append(value)
    return rig.service.handle_message(OWNER_A, rig.conversation, text, uuid4(), **options)


def test_album_name_is_retained_across_clarification_and_rebuilt_service_context(rig):
    first = send(rig, intent(task="CREATE_ALBUM", name="Kỳ nghỉ"), "Tạo album Kỳ nghỉ")
    assert first["state"]["missingInfo"] == ["DESCRIPTION"]
    saved = deepcopy(rig.uow.state.conversations[rig.conversation])
    encoded = conversation_state_to_db(saved)
    assert state_from_db(encoded) == saved.state
    saved.memory = HarnessMemory.model_validate(json.loads(json.dumps(encoded["harness_memory"])))
    rig.uow.state.conversations[rig.conversation] = saved
    result = send(rig, intent(task=None, changes={"contentText": "biển"}), "Lấy ảnh biển")
    assert rig.parser.contexts[-1].state.albumName == "Kỳ nghỉ"
    assert result["reply"]["kind"] == "PROPOSAL"
    assert result["proposal"]["albumName"] == "Kỳ nghỉ"
    assert not rig.uow.state.albums


def test_100_selected_and_focus_photos_fit_without_exposing_ids():
    ids = [uuid4() for _ in range(100)]
    state = IntentState(selectedPhotoIds=ids, focusPhotoIds=ids)
    counter = EstimatedTokenCounter()
    context = ContextBuilder(counter).build(state, "Tạo album từ ảnh này", [])
    assert context.state.selectedPhotoCount == context.state.focusPhotoCount == 100
    assert counter.count(context.model_dump_json()) < 1000
    assert all(str(value) not in context.model_dump_json() for value in ids)
    assert state.selectedPhotoIds == ids  # projection never alters authoritative state


def test_current_ui_selection_is_visible_to_parser_without_ids(rig):
    send(rig, intent(changes={"contentText": "biển"}), "Tìm ảnh biển", selectedPhotoIds=[PHOTO_A])
    context = rig.parser.contexts[-1]
    assert context.state.selectedPhotoCount == 1
    assert str(PHOTO_A) not in context.model_dump_json()


def test_old_result_can_be_recalled_after_sliding_window_without_search(rig):
    first = send(rig, intent(changes={"contentText": "biển"}), "Tìm ảnh biển")
    for index in range(6):
        rig.search.result = SearchResult("COMPLETE", (PHOTO_A2,))
        send(rig, intent(changes={"contentText": f"cây {index}"}), f"Tìm ảnh cây {index}")
    calls = len(rig.search.calls)
    reference = {"kind": "HISTORY_RESULT", "position": first["reply"]["sequenceNo"], "name": None}
    result = send(rig, intent(task="CREATE_ALBUM", name="Biển cũ", references=[reference]),
                  "Tạo album Biển cũ từ kết quả biển ban đầu")
    assert result["proposal"]["photoIds"] == [str(PHOTO_A), str(PHOTO_A2)]
    assert result["state"]["criteria"]["contentText"] == "biển"
    assert len(rig.search.calls) == calls
    context = rig.parser.contexts[-1]
    assert len(context.recentMessages) <= 10
    assert any(item["sequence"] == 2 for item in context.historyCheckpoints)
    assert str(PHOTO_A) not in context.model_dump_json()
    assert not rig.uow.state.albums


def test_compaction_keeps_only_eight_checkpoints_and_preserves_message_sequence(rig):
    for index in range(20):
        result = send(rig, intent(changes={"contentText": f"biển {index}"}), f"Tìm biển {index}")
    saved = rig.uow.state.conversations[rig.conversation]
    assert len(saved.memory.checkpoints) == 8
    assert result["reply"]["sequenceNo"] == 40
    assert len(saved.messages) == 40
    assert len(rig.parser.contexts[-1].recentMessages) <= 10
    page1 = rig.service.get(OWNER_A, rig.conversation, 1)
    page2 = rig.service.get(OWNER_A, rig.conversation, 2)
    assert len(page1["messages"]) == 30 and page1["hasMore"]
    assert len(page2["messages"]) == 10 and not page2["hasMore"]


@pytest.mark.parametrize("failure", ["missing", "deleted_photo", "foreign_conversation", "wrong_sequence"])
def test_recall_revalidates_snapshot_and_photos(rig, failure):
    send(rig, intent(changes={"contentText": "biển"}), "Tìm biển")
    saved = rig.uow.state.conversations[rig.conversation]
    checkpoint = saved.memory.checkpoints[0]
    position = checkpoint.sequence
    if failure == "missing":
        position += 100
    elif failure == "deleted_photo":
        del rig.photos.owners[PHOTO_A]
    else:
        record = rig.uow.state.requests[OWNER_A, checkpoint.request_id]
        if failure == "foreign_conversation":
            record.result["turn"]["conversationId"] = str(uuid4())
        else:
            record.result["turn"]["response"]["reply"]["sequenceNo"] += 2
    reference = {"kind": "HISTORY_RESULT", "position": position, "name": None}
    result = send(rig, intent(task="CREATE_ALBUM", name="Cũ", references=[reference]), "Tạo album Cũ")
    assert result["reply"]["kind"] == "ERROR"
    assert not rig.uow.state.albums and not rig.uow.state.proposals


def test_recalled_partial_result_still_requires_fresh_consent(rig):
    rig.search.result = SearchResult("PARTIAL", (PHOTO_A,))
    send(rig, intent(changes={"contentText": "biển"}), "Tìm biển")
    reference = {"kind": "HISTORY_RESULT", "position": 2, "name": None}
    result = send(rig, intent(task="CREATE_ALBUM", name="Biển", references=[reference]), "Tạo album Biển")
    assert "PARTIAL_RESULTS_CONSENT_REQUIRED" in result["reply"]["content"]
    assert not rig.uow.state.proposals


def test_explicit_history_reference_overrides_current_ui_photo_selection(rig):
    send(rig, intent(changes={"contentText": "biển"}), "Tìm biển")
    reference = {"kind": "HISTORY_RESULT", "position": 2, "name": None}
    reply = send(rig, intent(task="CREATE_ALBUM", name="Biển", references=[reference]),
                 "Tạo album Biển từ kết quả cũ", selectedPhotoIds=[PHOTO_A2])
    assert reply["proposal"]["photoIds"] == [str(PHOTO_A), str(PHOTO_A2)]


def test_refining_recalled_result_searches_again_before_creating_proposal(rig):
    send(rig, intent(changes={"contentText": "biển"}), "Tìm biển")
    rig.search.result = SearchResult("COMPLETE", (PHOTO_A2,))
    reference = {"kind": "HISTORY_RESULT", "position": 2, "name": None}
    reply = send(rig, intent(task="CREATE_ALBUM", name="Biển", references=[reference],
                             changes={"dateFrom": "2026-01-01"}), "Tạo album Biển từ kết quả cũ, chỉ lấy năm 2026")
    assert reply["proposal"]["photoIds"] == [str(PHOTO_A2)]
    assert len(rig.search.calls) == 2
    assert rig.search.calls[-1][1]["contentText"] == "biển"
    assert rig.search.calls[-1][1]["dateFrom"] == "2026-01-01"


def test_deadline_after_preparing_proposal_rolls_back_business_changes(rig, monkeypatch):
    send(rig, intent(task="CREATE_ALBUM", name="Kỳ nghỉ"), "Tạo album Kỳ nghỉ")
    def expired():
        raise LlmError("TURN_TIMEOUT", "Timeout", True)
    monkeypatch.setattr("api.assistant.service.check_deadline", expired)
    reply = send(rig, intent(task=None, changes={"contentText": "biển"}), "Lấy ảnh biển")
    assert "TURN_TIMEOUT" in reply["reply"]["content"]
    assert not rig.uow.state.proposals and not rig.uow.state.albums
    assert rig.uow.state.conversations[rig.conversation].memory.album_name == "Kỳ nghỉ"


def test_failed_turn_and_replay_do_not_mutate_memory(rig):
    send(rig, intent(task="CREATE_ALBUM", name="Kỳ nghỉ"), "Tạo album Kỳ nghỉ")
    before = rig.uow.state.conversations[rig.conversation].memory.model_copy(deep=True)
    rig.parser.values.append(LlmError("LLM_TIMEOUT", "Timeout", True))
    request_id = uuid4()
    reply = rig.service.handle_message(OWNER_A, rig.conversation, "Lấy ảnh biển", request_id)
    replay = rig.service.handle_message(OWNER_A, rig.conversation, "Lấy ảnh biển", request_id)
    assert replay == reply
    assert rig.uow.state.conversations[rig.conversation].memory == before


def test_turn_budget_stops_additional_model_calls_and_expired_turn():
    budget = TurnBudget("request", max_model_calls=1)
    budget.consume("model")
    with pytest.raises(LlmError, match="giới hạn"):
        budget.consume("model")
    budget.started -= 91
    with pytest.raises(LlmError) as error:
        budget.consume("tool")
    assert error.value.code == "TURN_TIMEOUT"


def test_history_budget_keeps_whole_turn_pairs():
    builder = ContextBuilder(EstimatedTokenCounter(), max_tokens=700)
    messages = [{"role": role, "content": "x"*300, "requestId": str(index)}
                for index in range(5) for role in ("user", "assistant")]
    context = builder.build(IntentState(), "Câu mới", messages)
    assert context.recentMessages
    assert len(context.recentMessages) % 2 == 0
    assert context.recentMessages[0].role == "user"


def test_telemetry_contains_metadata_without_chat_or_photo_ids(rig, monkeypatch, caplog):
    monkeypatch.setenv("HARNESS_TELEMETRY", "1")
    caplog.set_level("INFO", logger="photo_harness")
    send(rig, intent(changes={"contentText": "PRIVATE_SUBJECT"}), "PRIVATE_CHAT", selectedPhotoIds=[PHOTO_A])
    assert "estimatedTokens" in caplog.text and "durationMs" in caplog.text
    assert "PRIVATE_SUBJECT" not in caplog.text and "PRIVATE_CHAT" not in caplog.text
    assert str(PHOTO_A) not in caplog.text and str(OWNER_A) not in caplog.text


def test_request_budget_counts_instructions_and_schema_before_transport():
    from types import SimpleNamespace
    from api.integrations.llm.gateway import LlmSettings, OpenAIResponsesGateway
    from api.integrations.llm.models import ParsedIntent
    calls = []
    adapter = OpenAIResponsesGateway(LlmSettings(api_key="fake", input_token_budget=1000),
                                     client=SimpleNamespace(responses=SimpleNamespace(create=lambda **kw: calls.append(kw))))
    with pytest.raises(LlmError) as error:
        adapter._request("configured", "none", "x"*3000, "short", ParsedIntent, "intent")
    assert error.value.code == "LLM_INPUT_TOO_LARGE" and not calls


def test_offline_evaluation_cases_run_through_the_harness():
    from pathlib import Path
    from tools.evaluate_harness import run_case
    root = Path(__file__).resolve().parents[4]
    cases = json.loads((root / "evals/harness/cases.json").read_text(encoding="utf-8"))
    reports = [run_case(case) for case in cases]
    assert all(report["passed"] for report in reports), reports
