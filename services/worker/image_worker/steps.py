"""Ba bước phân tích độc lập: METADATA, OCR, EMBEDDING.

Mỗi image_jobs giữ đúng một bước, nên khi một bước lỗi và thử lại thì kết quả bước
khác đã SUCCEEDED không bị chạy lại hay ghi đè (T2 §4.2.20).
Hàm ở đây không chạm DB: nhận byte ảnh, trả StepResult để hàng đợi ghi trong một giao dịch.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from . import imaging
from .encoder import EncodingResult, ModelServiceClient
from .errors import INTERNAL_ERROR, ProcessingError, unexpected
from .imaging import MetadataResult
from .ocr import OcrEngine, OcrResult


class JobType(StrEnum):
    METADATA = "METADATA"
    OCR = "OCR"
    EMBEDDING = "EMBEDDING"


@dataclass(frozen=True)
class StepResult:
    job_type: JobType
    metadata: MetadataResult | None = None
    ocr: OcrResult | None = None
    embedding: EncodingResult | None = None

    def summary(self) -> dict:
        """Tóm tắt an toàn để log: không có chữ OCR, tọa độ hay vector."""
        if self.metadata is not None:
            return {
                "step": self.job_type.value,
                "hasCapturedAt": self.metadata.captured_at is not None,
                "timezoneSource": self.metadata.timezone_source,
                "hasGps": self.metadata.latitude is not None,
                "orientation": self.metadata.orientation,
            }
        if self.ocr is not None:
            return {"step": self.job_type.value, "lines": self.ocr.line_count, "empty": not self.ocr.text}
        if self.embedding is not None:
            return {
                "step": self.job_type.value,
                "dimension": len(self.embedding.vector),
                "model": self.embedding.model_name,
                "revision": self.embedding.model_version,
            }
        return {"step": self.job_type.value}


class StepRunner:
    """Chạy một bước trên byte ảnh. ocr_engine/encoder có thể là fake trong test."""

    def __init__(self, *, ocr_engine: OcrEngine | None, encoder: ModelServiceClient | None, max_pixels: int):
        self.ocr_engine = ocr_engine
        self.encoder = encoder
        self.max_pixels = max_pixels

    def run(self, job_type: JobType | str, data: bytes) -> StepResult:
        job_type = JobType(job_type)
        try:
            decoded = imaging.decode(data, max_pixels=self.max_pixels)
            if job_type is JobType.METADATA:
                return StepResult(job_type, metadata=decoded.metadata)
            if job_type is JobType.OCR:
                if self.ocr_engine is None:
                    raise ProcessingError(INTERNAL_ERROR, "Worker chưa có OCR engine.", False)
                return StepResult(job_type, ocr=self.ocr_engine.recognize(decoded.rgb))
            if self.encoder is None:
                raise ProcessingError(INTERNAL_ERROR, "Worker chưa có encoder.", False)
            payload, content_type = imaging.bytes_for_encoder(data, decoded)
            return StepResult(job_type, embedding=self.encoder.encode_image(payload, content_type))
        except ProcessingError:
            raise
        except MemoryError:
            # Thiếu RAM của worker (không phải VRAM của dịch vụ mô hình): thử lại có giới hạn.
            raise ProcessingError(
                INTERNAL_ERROR, f"Worker thiếu RAM ở bước {job_type.value}.", True
            ) from None
        except Exception as exc:  # noqa: BLE001 - mọi lỗi lạ đều thành ProcessingError.
            raise unexpected(exc, step=job_type.value) from None
