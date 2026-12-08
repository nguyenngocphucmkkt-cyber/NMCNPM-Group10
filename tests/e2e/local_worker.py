"""Worker thật của services/worker đọc ảnh từ thư mục của local_stack.py thay cho Supabase Storage.

Hàng đợi PostgreSQL, EXIF, thumbnail và PaddleOCR là mã thật; chỉ nơi đọc tệp được thay.
local_stack.py tự mở tiến trình này bằng .venv của worker.
"""

import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "services/worker"))

from image_worker.errors import STORAGE_NOT_FOUND, ProcessingError  # noqa: E402


class DiskReader:
    def __init__(self, root):
        self.root = Path(root)

    def read(self, storage_key, max_bytes):
        target = self.root / storage_key
        if not target.is_file():
            raise ProcessingError(STORAGE_NOT_FOUND, "Không tìm thấy tệp gốc.")
        return target.read_bytes()


def main(storage_root):
    from image_worker.__main__ import _encoder, _pool
    from image_worker.config import WorkerSettings
    from image_worker.ocr import PaddleOcrEngine
    from image_worker.queue import PostgresJobRepository, QueuePolicy
    from image_worker.runner import Worker
    from image_worker.steps import StepRunner

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    settings = WorkerSettings.from_env()
    ocr = PaddleOcrEngine(settings.ocr_languages)
    ocr.warm_up()
    worker = Worker(
        PostgresJobRepository(
            _pool(settings).connection,
            QueuePolicy(settings.lease_seconds, settings.max_attempts, settings.retry_delays),
            expected_model=(settings.model_name, settings.model_revision),
        ),
        DiskReader(storage_root),
        StepRunner(ocr_engine=ocr, encoder=_encoder(settings), max_pixels=settings.max_image_pixels),
        heartbeat_seconds=settings.heartbeat_seconds,
        max_file_bytes=settings.max_file_bytes,
    )
    logging.info("Worker sẵn sàng: OCR %s, encoder tại %s", ocr.name, settings.model_service_url)
    worker.run_forever(settings.poll_interval_seconds)


if __name__ == "__main__":
    main(sys.argv[1])
