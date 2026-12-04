"""Kiểm thử THẬT, chỉ chạy khi bật rõ: WORKER_LIVE_OCR=1 hoặc WORKER_LIVE_MODEL=1.

Ảnh có chữ được vẽ bằng code (không dùng ảnh cá nhân). Kết quả phụ thuộc mô hình thật nên
chỉ kiểm điều kiện tối thiểu; ghi lại đầu ra khi làm bằng chứng.
"""

import io
import os

import pytest
from PIL import Image, ImageDraw, ImageFont

from image_worker.config import WorkerSettings
from image_worker.encoder import ExpectedModel, ModelServiceClient
from image_worker.ocr import PaddleOcrEngine


def text_image(text: str) -> Image.Image:
    image = Image.new("RGB", (900, 160), "white")
    ImageDraw.Draw(image).text((20, 40), text, fill="black", font=ImageFont.load_default(size=64))
    return image


@pytest.mark.live_ocr
@pytest.mark.skipif(os.environ.get("WORKER_LIVE_OCR") != "1", reason="Chưa bật WORKER_LIVE_OCR=1")
def test_real_paddleocr_reads_synthetic_text():
    engine = PaddleOcrEngine(("vi", "en"))
    result = engine.recognize(text_image("OPEN 2025"))
    print("OCR thật:", repr(result.text))
    assert "2025" in result.normalized
    assert engine.recognize(Image.new("RGB", (300, 120), "white")).text == ""


@pytest.mark.live_model
@pytest.mark.skipif(os.environ.get("WORKER_LIVE_MODEL") != "1", reason="Chưa bật WORKER_LIVE_MODEL=1")
def test_real_model_service_encodes_one_image():
    settings = WorkerSettings.from_env()
    client = ModelServiceClient(
        settings.model_service_url,
        ExpectedModel(settings.model_name, settings.model_revision, settings.model_embedding_dim),
        timeout_seconds=settings.model_timeout_seconds,
    )
    buffer = io.BytesIO()
    text_image("BIEN").save(buffer, "PNG")
    result = client.encode_image(buffer.getvalue(), "image/png")
    print("Encoder thật:", result.model_name, result.model_version, len(result.vector))
    assert len(result.vector) == 1024 and result.model_version == settings.model_revision
