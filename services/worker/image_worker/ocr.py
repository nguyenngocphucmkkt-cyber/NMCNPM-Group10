"""Nhận dạng chữ trong ảnh.

OcrEngine là cổng để bước OCR không phụ thuộc trực tiếp PaddleOCR. PaddleOcrEngine
import Paddle trễ và khởi tạo một lần cho cả tiến trình, nên test EXIF/encoder không
cần cài Paddle và worker không nạp lại mô hình cho từng ảnh.

Đã đối chiếu mã nguồn paddleocr 3.8.0 cài thật (paddleocr/_pipelines/ocr.py):
- PP-OCRv6_medium_rec nhận dạng chữ Latin dùng chung cho tiếng Việt và tiếng Anh, nên
  OCR_LANGUAGES=vi,en dùng một engine thay vì chạy hai lượt. Đây là mô hình Paddle mặc định
  cho lang="vi"; bản small và latin_PP-OCRv5 rơi nhiều ký tự có dấu hơn (đo 08/12/2026).
- Khâu tìm vùng chữ dùng PP-OCRv6_small_det trên ảnh thu về cạnh dài 1280. Ảnh điện thoại
  12 MP ở cỡ gốc với medium_det mất 17 phút CPU, quá lease nên job bị làm lại; cấu hình này
  mất khoảng 13 giây và đọc ra cùng nội dung sau khi bỏ dấu.
- predict(ndarray) nhận ảnh numpy theo thứ tự kênh BGR; kết quả có "rec_texts", "rec_scores".
PaddlePaddle 3.3.1 CPU gặp lỗi PIR/oneDNN với mô hình này. Tắt riêng MKL-DNN
qua tùy chọn chính thức; vẫn chạy nhận dạng thật trên CPU, không đổi trọng số.
"""

from __future__ import annotations

import threading
import unicodedata
from dataclasses import dataclass
from typing import Protocol

from PIL import Image

from .errors import OCR_FAILED, OCR_UNAVAILABLE, ProcessingError

DETECTION_MODEL = "PP-OCRv6_small_det"
RECOGNITION_MODEL = "PP-OCRv6_medium_rec"
MAX_SIDE = 1280


@dataclass(frozen=True)
class OcrResult:
    text: str  # Các dòng nối bằng "\n"; chuỗi rỗng nếu ảnh không có chữ.
    normalized: str
    line_count: int


class OcrEngine(Protocol):
    name: str

    def recognize(self, image: Image.Image) -> OcrResult: ...


def normalize_text(text: str) -> str:
    """Chuẩn hóa để tìm kiếm có dấu/không dấu: bỏ dấu, đ→d, chữ thường, gộp khoảng trắng.

    Bên tìm kiếm (Huy) cần chuẩn hóa từ khóa bằng đúng quy tắc này trước khi so khớp.
    """
    lowered = text.casefold().replace("đ", "d")
    decomposed = unicodedata.normalize("NFKD", lowered)
    stripped = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return " ".join(stripped.split())


def build_result(lines: list[str]) -> OcrResult:
    # PostgreSQL TEXT không chứa được NUL; bỏ ký tự này để kết quả OCR lạ không làm hỏng giao dịch ghi.
    cleaned = [line.replace("\x00", "") for line in lines if line]
    kept = [line.strip() for line in cleaned if line.strip()]
    text = "\n".join(kept)
    return OcrResult(text=text, normalized=normalize_text(text), line_count=len(kept))


def paddle_language(languages: tuple[str, ...]) -> str:
    """Chọn mã ngôn ngữ Paddle cho cấu hình OCR_LANGUAGES đã duyệt (vi, en)."""
    allowed = {"vi", "en"}
    if not languages or not set(languages) <= allowed:
        raise ProcessingError(OCR_UNAVAILABLE, "OCR_LANGUAGES chỉ hỗ trợ vi,en trong bản này.")
    return "vi" if "vi" in languages else "en"


class PaddleOcrEngine:
    """Adapter PaddleOCR CPU. Không tạo đối tượng PaddleOCR mới cho mỗi ảnh."""

    name = "paddleocr"
    _lock = threading.Lock()
    _shared: dict[str, object] = {}

    def __init__(self, languages: tuple[str, ...] = ("vi", "en")):
        self.lang = paddle_language(languages)

    def _engine(self):
        with self._lock:
            engine = self._shared.get(self.lang)
            if engine is None:
                try:
                    from paddleocr import PaddleOCR  # Import trễ: chỉ khi thật sự chạy OCR.
                except ImportError:
                    raise ProcessingError(
                        OCR_UNAVAILABLE,
                        "Chưa cài paddleocr/paddlepaddle trong .venv của worker.",
                        False,
                    ) from None
                try:
                    engine = PaddleOCR(
                        text_detection_model_name=DETECTION_MODEL,
                        text_recognition_model_name=RECOGNITION_MODEL,
                        device="cpu",
                        enable_mkldnn=False,
                        use_doc_orientation_classify=False,
                        use_doc_unwarping=False,
                        use_textline_orientation=False,
                    )
                except Exception as exc:  # noqa: BLE001 - thiếu model/mạng khi tải lần đầu.
                    raise ProcessingError(
                        OCR_UNAVAILABLE,
                        f"Không khởi tạo được PaddleOCR: {type(exc).__name__}",
                        True,
                    ) from None
                self._shared[self.lang] = engine
            return engine

    def warm_up(self) -> None:
        self._engine()

    def recognize(self, image: Image.Image) -> OcrResult:
        engine = self._engine()
        try:
            import numpy as np

            image = image.convert("RGB")
            image.thumbnail((MAX_SIDE, MAX_SIDE))
            bgr = np.asarray(image)[:, :, ::-1].copy()
            pages = engine.predict(bgr)
            lines: list[str] = []
            for page in pages:
                # OCRResult của PaddleX kế thừa dict.
                lines.extend(str(text) for text in page.get("rec_texts") or [])
        except ProcessingError:
            raise
        except Exception as exc:  # noqa: BLE001
            raise ProcessingError(OCR_FAILED, f"PaddleOCR lỗi: {type(exc).__name__}", True) from None
        return build_result(lines)
