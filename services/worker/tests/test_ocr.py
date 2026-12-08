"""OCR: test adapter bằng engine giả có nhãn rõ. Không chứng minh PaddleOCR thật đã chạy."""

import sys
import types

import pytest
from PIL import Image

from image_worker import ocr
from image_worker.errors import OCR_FAILED, OCR_UNAVAILABLE, ProcessingError
from image_worker.steps import JobType, StepRunner


class FakePaddleOCR:
    """Giả lập PaddleOCR 3.x: predict trả list dict có rec_texts. Đếm số lần khởi tạo."""

    instances = 0

    def __init__(self, **kwargs):
        FakePaddleOCR.instances += 1
        self.kwargs = kwargs
        self.seen_shapes = []

    def predict(self, image):
        self.seen_shapes.append(image.shape)
        if image.shape[0] == 13:
            raise RuntimeError("boom")
        if image.shape[0] == 7:
            return [{"rec_texts": [], "rec_scores": []}]
        return [{"rec_texts": ["Phở Hà Nội", "  ", "OPEN 24H"], "rec_scores": [0.9, 0.1, 0.8]}]


@pytest.fixture
def fake_paddle(monkeypatch):
    FakePaddleOCR.instances = 0
    module = types.ModuleType("paddleocr")
    module.PaddleOCR = FakePaddleOCR
    monkeypatch.setitem(sys.modules, "paddleocr", module)
    monkeypatch.setattr(ocr.PaddleOcrEngine, "_shared", {})
    return FakePaddleOCR


def test_normalize_supports_search_without_diacritics():
    assert ocr.normalize_text("  Đường  PHỐ\nCổ ") == "duong pho co"


def test_nul_characters_are_removed_before_db_write():
    result = ocr.build_result(["A\x00B", "\x00", "  "])
    assert result.text == "AB" and result.line_count == 1 and "\x00" not in result.normalized


def test_paddle_engine_initialized_once_per_process(fake_paddle):
    first = ocr.PaddleOcrEngine(("vi", "en"))
    second = ocr.PaddleOcrEngine(("vi", "en"))
    result = first.recognize(Image.new("RGB", (20, 10)))
    second.recognize(Image.new("RGB", (20, 10)))
    assert fake_paddle.instances == 1
    assert result.text == "Phở Hà Nội\nOPEN 24H"
    assert result.normalized == "pho ha noi open 24h"
    engine = ocr.PaddleOcrEngine._shared["vi"]
    assert engine.kwargs["text_recognition_model_name"] == "PP-OCRv6_medium_rec"
    assert engine.kwargs["device"] == "cpu"
    # Pinned PaddlePaddle 3.3.1 cannot execute this model through oneDNN/PIR.
    assert engine.kwargs["enable_mkldnn"] is False
    assert engine.seen_shapes[0] == (10, 20, 3)  # Mảng HxWx3 (BGR) như PaddleX yêu cầu.


def test_no_text_is_success_with_empty_string(fake_paddle):
    result = ocr.PaddleOcrEngine().recognize(Image.new("RGB", (20, 7)))
    assert (result.text, result.normalized, result.line_count) == ("", "", 0)


def test_phone_photo_is_reduced_before_ocr(fake_paddle):
    """Ảnh 12 MP ở cỡ gốc chạy quá lease trên CPU; ảnh gốc của người gọi không bị đổi."""
    photo = Image.new("RGB", (4032, 3024))
    ocr.PaddleOcrEngine().recognize(photo)
    assert ocr.PaddleOcrEngine._shared["vi"].seen_shapes[-1] == (960, 1280, 3)
    assert photo.size == (4032, 3024)


def test_inference_error_is_retryable_ocr_failed(fake_paddle):
    with pytest.raises(ProcessingError) as error:
        ocr.PaddleOcrEngine().recognize(Image.new("RGB", (20, 13)))
    assert error.value.code == OCR_FAILED and error.value.retryable


def test_missing_paddle_is_reported_not_retried(monkeypatch):
    monkeypatch.setitem(sys.modules, "paddleocr", None)
    monkeypatch.setattr(ocr.PaddleOcrEngine, "_shared", {})
    with pytest.raises(ProcessingError) as error:
        ocr.PaddleOcrEngine().recognize(Image.new("RGB", (5, 5)))
    assert error.value.code == OCR_UNAVAILABLE and not error.value.retryable


def test_language_config_is_limited_to_vi_en():
    assert ocr.paddle_language(("en",)) == "en"
    with pytest.raises(ProcessingError):
        ocr.paddle_language(("fr",))


def test_ocr_step_uses_upright_image(fake_paddle, image_factory):
    runner = StepRunner(ocr_engine=ocr.PaddleOcrEngine(), encoder=None, max_pixels=10**7)
    result = runner.run(JobType.OCR, image_factory(size=(64, 32), orientation=6))
    assert result.ocr.text.startswith("Phở")
    assert ocr.PaddleOcrEngine._shared["vi"].seen_shapes[-1] == (64, 32, 3)
    assert result.summary() == {"step": "OCR", "lines": 2, "empty": False}
