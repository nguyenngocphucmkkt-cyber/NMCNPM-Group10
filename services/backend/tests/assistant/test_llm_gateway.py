import json
from types import SimpleNamespace as NS

try:
    import httpx2 as httpx
except ModuleNotFoundError:
    import httpx
from openai import APIConnectionError, APIStatusError, APITimeoutError, OpenAI
from pydantic import ValidationError
import pytest

from api.integrations.llm.gateway import FixedLlmGateway, LlmError, LlmSettings, OpenAIResponsesGateway
from api.integrations.llm.models import IntentContext, IntentState, ParsedIntent


def intent(**changes):
    return {"task": "SEARCH", "criteriaChanges": [{"field": "ocrKeyword", "value": "Đà Nẵng"}],
            "references": [], "missingInfo": [], "outOfScope": False, "albumName": None, **changes}


def context():
    return IntentContext(state=IntentState(), text='Tìm ảnh có chữ "Đà Nẵng"')


def response(value, **changes):
    content = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    return NS(status="completed", error=None, incomplete_details=None,
              output=[NS(type="message", role="assistant", status="completed",
                         content=[NS(type="output_text", text=content)])], **changes)


class FakeResponses:
    def __init__(self, value):
        self.value, self.calls = value, []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        if isinstance(self.value, Exception):
            raise self.value
        return self.value


def gateway(value):
    responses = FakeResponses(value)
    settings = LlmSettings(api_key="test-key", model="configured-intent-model",
                           translation_model="configured-translation-model", reasoning_effort="low",
                           translation_reasoning_effort="none", timeout_seconds=7)
    return OpenAIResponsesGateway(settings, client=NS(responses=responses)), responses


def test_intent_and_translation_use_distinct_configured_models_and_text_only_inputs():
    adapter, transport = gateway(response(intent()))
    parsed = adapter.parseIntent(context())
    assert isinstance(parsed, ParsedIntent)
    assert parsed.criteriaChanges[0].field == "ocrKeyword"
    assert parsed.criteriaChanges[0].value == "Đà Nẵng"
    call = transport.calls[0]
    assert call["model"] == "configured-intent-model"
    assert call["reasoning"] == {"effort": "low"}
    assert call["timeout"] == 7 and call["store"] is False
    assert call["text"]["format"]["strict"] is True
    assert call["text"]["format"]["schema"]["additionalProperties"] is False
    assert call["input"][0]["content"][0]["type"] == "input_text"
    assert "tools" not in call
    transport.value = response({"translation": " A beach at sunset "})
    assert adapter.translateDescription("Bãi biển lúc hoàng hôn") == "A beach at sunset"
    translated = transport.calls[-1]
    assert translated["model"] == "configured-translation-model"
    assert translated["reasoning"] == {"effort": "none"}
    assert translated["input"][0]["content"] == [{"type": "input_text", "text": "Bãi biển lúc hoàng hôn"}]
    assert "Đà Nẵng" not in translated["input"][0]["content"][0]["text"]


def test_usage_observer_and_configurable_output_budget_do_not_expose_content():
    from dataclasses import replace
    adapter, transport = gateway(response(intent(), usage=NS(input_tokens=42, output_tokens=18)))
    adapter.settings = replace(adapter.settings, max_output_tokens=777)
    events = []
    adapter.observer = events.append
    adapter.parseIntent(context())
    assert transport.calls[0]["max_output_tokens"] == 777
    assert events[0]["inputTokens"] == 42 and events[0]["outputTokens"] == 18
    assert "Đà Nẵng" not in json.dumps(events, ensure_ascii=False)
    def broken_observer(metrics):
        raise RuntimeError("observer down")
    adapter.observer = broken_observer
    assert adapter.parseIntent(context()).task == "SEARCH"


@pytest.mark.parametrize("invalid", ["not JSON", "{}", '[]', '{"translation":""}',
                                    '{"translation":42}', '{"translation":"ok","extra":1}',
                                    '{"translation":"a","translation":"b"}'])
def test_invalid_translation_never_becomes_a_valid_string(invalid):
    adapter, _ = gateway(response(invalid))
    with pytest.raises(LlmError) as caught:
        adapter.translateDescription("Bãi biển")
    assert caught.value.code == "LLM_INVALID_RESPONSE"


@pytest.mark.parametrize("changes", [{"task": "EXECUTE_SQL"}, {"outOfScope": "false"},
                                     {"unexpectedTool": "delete"},
                                     {"criteriaChanges": [{"field": "dateFrom", "value": "2026-02-30"}]},
                                     {"criteriaChanges": [{"field": "timeType", "value": "INVALID"}]},
                                     {"criteriaChanges": [{"field": "ocrKeyword", "value": "a"}] * 2},
                                     {"references": [{"kind": "PHOTO_POSITION", "position": 0, "name": None}]}])
def test_invalid_intent_is_rejected(changes):
    adapter, _ = gateway(response(intent(**changes)))
    with pytest.raises(LlmError) as caught:
        adapter.parseIntent(context())
    assert caught.value.code == "LLM_INVALID_RESPONSE"


@pytest.mark.parametrize("status", ["incomplete", "failed", "queued", "cancelled", None])
def test_incomplete_response_never_uses_apparently_valid_payload(status):
    value = response(intent())
    value.status = status
    adapter, _ = gateway(value)
    with pytest.raises(LlmError) as caught:
        adapter.parseIntent(context())
    assert caught.value.code == "LLM_INCOMPLETE_RESPONSE"


def test_refusal_and_unrequested_tool_call_are_rejected():
    value = response(intent())
    value.output[0].content = [NS(type="refusal", refusal="No")]
    adapter, transport = gateway(value)
    with pytest.raises(LlmError) as caught:
        adapter.parseIntent(context())
    assert caught.value.code == "LLM_REFUSED"
    transport.value = response(intent())
    transport.value.output.append(NS(type="function_call", name="create_album"))
    with pytest.raises(LlmError) as caught:
        adapter.parseIntent(context())
    assert caught.value.code == "LLM_INVALID_RESPONSE"


@pytest.mark.parametrize("error,code", [(TimeoutError("private data"), "LLM_TIMEOUT"),
    (APITimeoutError(request=httpx.Request("POST", "https://example.invalid")), "LLM_TIMEOUT"),
    (APIConnectionError(request=httpx.Request("POST", "https://example.invalid")), "LLM_UNAVAILABLE")])
def test_transport_errors_do_not_leak_or_fall_back(error, code):
    adapter, transport = gateway(error)
    for operation in [lambda: adapter.parseIntent(context()), lambda: adapter.translateDescription("Bãi biển")]:
        with pytest.raises(LlmError) as caught:
            operation()
        assert caught.value.code == code
        assert caught.value.retryable
        assert "private data" not in str(caught.value)
    assert len(transport.calls) == 2


@pytest.mark.parametrize("status,retryable", [(401, False), (400, False), (429, True), (503, True)])
def test_provider_errors_are_sanitized(status, retryable):
    error = APIStatusError("private provider body", response=httpx.Response(status,
                           request=httpx.Request("POST", "https://example.invalid")), body={})
    adapter, _ = gateway(error)
    with pytest.raises(LlmError) as caught:
        adapter.parseIntent(context())
    assert caught.value.code == "LLM_PROVIDER_ERROR"
    assert caught.value.retryable is retryable
    assert "private provider body" not in str(caught.value)


def test_context_rejects_image_credential_fields_and_raw_bytes():
    for invalid in [{"imageBytes": b"image"}, {"accessToken": "secret"}, {"imageUrl": "url"}]:
        with pytest.raises(ValidationError):
            IntentContext(state=IntentState(), text="Ảnh", **invalid)
    with pytest.raises(ValidationError):
        IntentContext(state=IntentState(), text=b"raw image bytes")
    adapter, transport = gateway(response(intent()))
    with pytest.raises(LlmError):
        adapter.parseIntent({"imageBytes": b"image"})
    assert transport.calls == []


def test_fixed_adapter_validates_fixtures_and_never_invents_missing_results():
    adapter = FixedLlmGateway(intents=[json.dumps(intent())], translations={"Biển": "Beach"})
    assert adapter.parseIntent(context()).task == "SEARCH"
    assert adapter.translateDescription("Biển") == "Beach"
    with pytest.raises(LlmError):
        adapter.parseIntent(context())
    with pytest.raises(LlmError):
        adapter.translateDescription("Missing fixture")
    with pytest.raises(LlmError):
        FixedLlmGateway(intents=["{} \n"]).parseIntent(context())


def test_settings_read_all_variables_without_exposing_key_in_repr():
    settings = LlmSettings.from_env({"OPENAI_API_KEY": "private-test-key", "LLM_MODEL": "intent-model",
        "TRANSLATION_MODEL": "translation-model", "LLM_REASONING_EFFORT": "high",
        "TRANSLATION_REASONING_EFFORT": "low", "LLM_TIMEOUT_SECONDS": "12.5"})
    assert settings.model == "intent-model" and settings.translation_model == "translation-model"
    assert settings.reasoning_effort == "high" and settings.translation_reasoning_effort == "low"
    assert settings.timeout_seconds == 12.5
    assert "private-test-key" not in repr(settings)


@pytest.mark.parametrize("changes", [{}, {"OPENAI_API_KEY": "key", "LLM_TIMEOUT_SECONDS": "nan"},
                                     {"OPENAI_API_KEY": "key", "LLM_TIMEOUT_SECONDS": "0"},
                                     {"OPENAI_API_KEY": "key", "LLM_REASONING_EFFORT": "invalid"}])
def test_invalid_configuration_fails_before_transport(changes):
    with pytest.raises(LlmError) as caught:
        LlmSettings.from_env(changes)
    assert caught.value.code == "LLM_CONFIGURATION_ERROR"


def test_actual_sdk_uses_mock_http_transport_and_strict_responses_body():
    requests = []

    def handle(request):
        requests.append(json.loads(request.content))
        assert request.url.path == "/v1/responses"
        return httpx.Response(200, json={"id": "resp_fixture", "object": "response",
            "created_at": 1, "status": "completed", "error": None, "incomplete_details": None,
            "output": [{"id": "msg_fixture", "type": "message", "role": "assistant",
                        "status": "completed", "content": [{"type": "output_text", "annotations": [],
                                                               "text": json.dumps(intent())}]}]})

    with OpenAI(api_key="fixture-only", max_retries=0,
                http_client=httpx.Client(transport=httpx.MockTransport(handle))) as client:
        adapter = OpenAIResponsesGateway(LlmSettings(api_key="fixture-only"), client=client)
        assert adapter.parseIntent(context()).task == "SEARCH"
    assert len(requests) == 1
    assert requests[0]["text"]["format"]["type"] == "json_schema"
    assert requests[0]["store"] is False
