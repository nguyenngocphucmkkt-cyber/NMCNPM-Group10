import io
import sys
from pathlib import Path
from unittest.mock import MagicMock
import pytest
from fastapi.testclient import TestClient
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from encoder import ModelError, MODEL, REVISION
from server import create_app


@pytest.fixture
def endpoint():
    adapter = MagicMock()
    adapter.count.return_value = 33
    adapter.revision = REVISION
    adapter.encode.return_value = {"model": MODEL, "revision": REVISION, "vector": [1.0] + [0.0] * 1023}
    with TestClient(create_app(lambda: adapter)) as http:
        yield http, adapter


def test_text_and_oom(endpoint):
    http, model = endpoint
    assert http.post("/tokenize", json={"text": "a beach"}).json()["tokenCount"] == 33
    assert http.post("/encode/text", json={"text": " "}).status_code == 422
    assert len(http.post("/encode/text", json={"text": "a beach"}).json()["vector"]) == 1024
    model.encode.side_effect = ModelError("MODEL_OUT_OF_MEMORY", "Không đủ VRAM.", 503)
    response = http.post("/encode/text", json={"text": "a beach"})
    assert response.status_code == 503 and response.json()["retryable"] is False


def test_binary_media(endpoint):
    http, _ = endpoint
    img = io.BytesIO()
    Image.new("RGB", (8, 8)).save(img, format="PNG")
    for content, media, expected in [
        (img.getvalue(), "image/png", 200),
        (img.getvalue(), "image/jpeg", 422),
        (b"broken", "image/png", 422),
        (img.getvalue(), "text/plain", 415),
    ]:
        assert (
            http.post("/encode/image", content=content, headers={"Content-Type": media}).status_code
            == expected
        )


def test_phone_jpeg_with_embedded_second_image_is_accepted(endpoint):
    http, _ = endpoint
    img = io.BytesIO()
    Image.new("RGB", (8, 8)).save(img, "MPO", save_all=True, append_images=[Image.new("RGB", (4, 4))])
    assert Image.open(img).format == "MPO"
    for media, expected in [("image/jpeg", 200), ("image/png", 422)]:
        reply = http.post("/encode/image", content=img.getvalue(), headers={"Content-Type": media})
        assert reply.status_code == expected
