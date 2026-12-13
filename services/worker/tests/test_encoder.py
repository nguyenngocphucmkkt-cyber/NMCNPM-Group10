"""Encoder client: chạy với httpx.MockTransport (dịch vụ giả), không gọi PE-Core thật."""

import json
import math

import httpx
import pytest

from image_worker.encoder import ExpectedModel, ModelServiceClient, validate_encoding
from image_worker.errors import (
    MODEL_BAD_RESPONSE,
    MODEL_MISMATCH,
    MODEL_OUT_OF_MEMORY,
    MODEL_REJECTED_INPUT,
    MODEL_TIMEOUT,
    MODEL_UNAVAILABLE,
    WORKER_CONFIG,
    ProcessingError,
)
from image_worker.steps import JobType, StepRunner

EXPECTED = ExpectedModel(name="PE-Core-L14-336", revision="rev-test-1")


def ok_body(**overrides):
    body = {"vector": [0.01] * 1024, "model": "PE-Core-L14-336", "revision": "rev-test-1"}
    body.update(overrides)
    return body


def client_with(handler) -> ModelServiceClient:
    return ModelServiceClient("http://127.0.0.1:8002", EXPECTED, transport=httpx.MockTransport(handler))


def test_success_sends_bytes_to_loopback_encode_image():
    seen = {}

    def handler(request):
        seen["url"] = str(request.url)
        seen["type"] = request.headers["content-type"]
        seen["body"] = request.content
        return httpx.Response(200, json=ok_body())

    result = client_with(handler).encode_image(b"\xff\xd8abc", "image/jpeg")
    assert seen == {"url": "http://127.0.0.1:8002/encode/image", "type": "image/jpeg", "body": b"\xff\xd8abc"}
    assert len(result.vector) == 1024 and result.model_version == "rev-test-1"


@pytest.mark.parametrize(
    "body, code",
    [
        (ok_body(vector=[0.0] * 1023), MODEL_BAD_RESPONSE),
        (ok_body(vector=[0.0] * 1023 + ["1"]), MODEL_BAD_RESPONSE),
        (ok_body(vector=[0.0] * 1023 + [True]), MODEL_BAD_RESPONSE),
        (ok_body(revision="rev-khac"), MODEL_MISMATCH),
        (ok_body(model="model-khac"), MODEL_MISMATCH),
        ({"vector": None}, MODEL_BAD_RESPONSE),
    ],
)
def test_invalid_vector_or_revision_rejected_without_retry(body, code):
    with pytest.raises(ProcessingError) as error:
        client_with(lambda request: httpx.Response(200, json=body)).encode_image(b"x", "image/png")
    assert error.value.code == code and error.value.retryable is False


@pytest.mark.parametrize("bad", [math.nan, math.inf, -math.inf])
def test_nan_or_infinity_in_json_is_rejected(bad):
    # json.dumps mặc định ghi NaN/Infinity; json.loads đọc lại được nên client phải tự chặn.
    raw = json.dumps(ok_body(vector=[0.0] * 1023 + [bad])).encode()
    with pytest.raises(ProcessingError) as error:
        client_with(lambda request: httpx.Response(200, content=raw)).encode_image(b"x", "image/png")
    assert error.value.code == MODEL_BAD_RESPONSE and not error.value.retryable


def test_out_of_memory_never_retried_even_if_service_says_retryable():
    body = {"code": "MODEL_OUT_OF_MEMORY", "message": "CUDA OOM", "retryable": True}
    with pytest.raises(ProcessingError) as error:
        client_with(lambda request: httpx.Response(507, json=body)).encode_image(b"x", "image/png")
    assert error.value.code == MODEL_OUT_OF_MEMORY and error.value.retryable is False


def test_timeout_is_retryable():
    def handler(request):
        raise httpx.ReadTimeout("slow", request=request)

    with pytest.raises(ProcessingError) as error:
        client_with(handler).encode_image(b"x", "image/png")
    assert error.value.code == MODEL_TIMEOUT and error.value.retryable


def test_connection_refused_and_5xx_are_retryable():
    def refused(request):
        raise httpx.ConnectError("refused", request=request)

    with pytest.raises(ProcessingError) as error:
        client_with(refused).encode_image(b"x", "image/png")
    assert error.value.code == MODEL_UNAVAILABLE and error.value.retryable
    with pytest.raises(ProcessingError) as error:
        client_with(lambda r: httpx.Response(503, json={"code": "MODEL_LOADING"})).encode_image(
            b"x", "image/png"
        )
    assert error.value.code == MODEL_UNAVAILABLE and error.value.retryable


def test_bad_request_is_not_retried():
    with pytest.raises(ProcessingError) as error:
        client_with(lambda r: httpx.Response(415, json={"code": "X"})).encode_image(b"x", "image/png")
    assert error.value.code == MODEL_REJECTED_INPUT and not error.value.retryable


@pytest.mark.parametrize("url", ["https://api.example.com", "http://10.0.0.5:8002", "ftp://127.0.0.1"])
def test_only_loopback_http_is_accepted(url):
    with pytest.raises(ProcessingError) as error:
        ModelServiceClient(url, EXPECTED)
    assert error.value.code == WORKER_CONFIG


def test_placeholder_revision_rejected():
    with pytest.raises(ProcessingError):
        ModelServiceClient(
            "http://127.0.0.1:8002", ExpectedModel("PE-Core-L14-336", "<revision-da-kiem-chung>")
        )


def test_validate_accepts_integers():
    assert validate_encoding(ok_body(vector=[0] * 1024), EXPECTED).vector[0] == 0.0


def test_embedding_step_end_to_end_with_fake_service(image_factory):
    runner = StepRunner(
        ocr_engine=None, encoder=client_with(lambda r: httpx.Response(200, json=ok_body())), max_pixels=10**7
    )
    result = runner.run(JobType.EMBEDDING, image_factory())
    assert result.summary() == {
        "step": "EMBEDDING",
        "dimension": 1024,
        "model": "PE-Core-L14-336",
        "revision": "rev-test-1",
    }


def test_corrupt_image_never_reaches_encoder():
    calls = []
    runner = StepRunner(
        ocr_engine=None,
        encoder=client_with(lambda r: calls.append(r) or httpx.Response(200, json=ok_body())),
        max_pixels=10**7,
    )
    with pytest.raises(ProcessingError) as error:
        runner.run(JobType.EMBEDDING, b"not an image")
    assert error.value.code == "IMAGE_CORRUPT" and calls == []
