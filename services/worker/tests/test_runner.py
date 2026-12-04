"""Vòng lặp worker với hàng đợi PostgreSQL thật; Storage/OCR/encoder là FAKE có nhãn.

Kết quả ở đây chứng minh logic điều phối và lease, không chứng minh Supabase Storage,
PaddleOCR hay PE-Core thật đã chạy.
"""

from __future__ import annotations

import json
import threading
import time

import httpx
import pytest
from pg_support import TestDatabase, database_url

from image_worker.__main__ import main
from image_worker.encoder import ExpectedModel, ModelServiceClient
from image_worker.errors import STORAGE_NOT_FOUND, ProcessingError
from image_worker.ocr import build_result
from image_worker.queue import PostgresJobRepository, QueuePolicy
from image_worker.runner import Worker
from image_worker.steps import StepRunner

MODEL = ExpectedModel("PE-Core-L14-336", "rev-test-1")


class FakeStorage:
    """FAKE Storage: dict storage_key -> bytes."""

    def __init__(self, files):
        self.files = files

    def read(self, key, max_bytes):
        if key not in self.files:
            raise ProcessingError(STORAGE_NOT_FOUND, "fake: không có tệp")
        return self.files[key]


class FakeOcr:
    """FAKE OCR: trả chữ cố định, có thể chờ để giả lập OCR chậm."""

    name = "fake-ocr"

    def __init__(self, text="Biển Nha Trang", delay=0.0):
        self.text = text
        self.delay = delay

    def recognize(self, image):
        time.sleep(self.delay)
        return build_result([self.text] if self.text else [])


def fake_encoder():
    body = {"vector": [0.25] * 1024, "model": MODEL.name, "revision": MODEL.revision}
    return ModelServiceClient(
        "http://127.0.0.1:8002",
        MODEL,
        transport=httpx.MockTransport(lambda request: httpx.Response(200, json=body)),
    )


@pytest.fixture(scope="module")
def db():
    url = database_url()
    if not url:
        pytest.skip("Chưa cấu hình WORKER_TEST_DATABASE_URL.")
    database = TestDatabase(url)
    database.setup()
    yield database
    database.teardown()


def make_worker(db, files, *, ocr=None, lease=120, heartbeat=30, status_file=None):
    repository = PostgresJobRepository(
        db.connect,
        QueuePolicy(lease_seconds=lease, retry_delays=(0, 0)),
        expected_model=(MODEL.name, MODEL.revision),
    )
    steps = StepRunner(ocr_engine=ocr or FakeOcr(), encoder=fake_encoder(), max_pixels=10**7)
    return Worker(
        repository,
        FakeStorage(files),
        steps,
        heartbeat_seconds=heartbeat,
        max_file_bytes=10**6,
        status_file=status_file,
        diagnostics={"ocrEngine": "fake-ocr", "encoder": "fake"},
    )


@pytest.mark.integration
def test_three_steps_make_photo_searchable(db, image_factory, tmp_path):
    owner = db.seed_owner()
    photo = db.seed_photo(owner)
    key = db.photo_row(photo)["storage_key"]
    data = image_factory(taken="2025:08:15 10:30:00", gps=((12.0, 15.0, 0.0), "N", (109.0, 12.0, 0.0), "E"))
    status_file = tmp_path / "status.json"
    worker = make_worker(db, {key: data}, status_file=status_file)
    outcomes = [worker.process_next() for _ in range(4)]
    assert [o.status for o in outcomes] == ["completed", "completed", "completed", "idle"]
    row = db.photo_row(photo)
    assert (row["metadata_status"], row["ocr_status"], row["embedding_status"]) == ("SUCCEEDED",) * 3
    assert row["ocr_normalized"] == "bien nha trang" and row["latitude"] == pytest.approx(12.25)
    worker.write_status("running", outcomes[-2])
    status = json.loads(status_file.read_text(encoding="utf-8"))
    assert status["ocrEngine"] == "fake-ocr" and "Nha Trang" not in status_file.read_text(encoding="utf-8")


@pytest.mark.integration
def test_missing_file_fails_without_retry_and_photo_stays(db):
    owner = db.seed_owner()
    photo = db.seed_photo(owner, jobs=("METADATA",))
    outcome = make_worker(db, {}).process_next()
    assert (outcome.status, outcome.error_code) == ("failed", STORAGE_NOT_FOUND)
    job = db.job_rows(photo)[0]
    assert job["status"] == "FAILED" and job["retryable"] is False
    assert db.photo_row(photo)["lifecycle"] == "ACTIVE"  # Ảnh gốc vẫn xem được.


@pytest.mark.integration
def test_corrupt_image_fails_once(db):
    owner = db.seed_owner()
    photo = db.seed_photo(owner, jobs=("OCR",))
    key = db.photo_row(photo)["storage_key"]
    outcome = make_worker(db, {key: b"\xff\xd8 hong"}).process_next()
    assert outcome.error_code == "IMAGE_CORRUPT"
    assert db.job_rows(photo)[0]["attempt_count"] == 1 and db.job_rows(photo)[0]["status"] == "FAILED"


@pytest.mark.integration
def test_slow_worker_loses_lease_and_result_is_discarded(db, image_factory):
    owner = db.seed_owner()
    photo = db.seed_photo(owner, jobs=("OCR",))
    key = db.photo_row(photo)["storage_key"]
    slow = make_worker(db, {key: image_factory()}, ocr=FakeOcr("cua A cham", delay=2.5), lease=1, heartbeat=5)
    holder = {}
    thread = threading.Thread(target=lambda: holder.setdefault("a", slow.process_next()))
    thread.start()
    time.sleep(1.4)  # Lease 1 giây của A hết hạn; heartbeat 5 giây chưa kịp chạy.
    fast = make_worker(db, {key: image_factory()}, ocr=FakeOcr("cua B"))
    assert fast.process_next().status == "completed"  # B khôi phục lease, nhận lại với token mới.
    thread.join()
    assert holder["a"].status == "lease_lost"
    assert db.photo_row(photo)["ocr_text"] == "cua B"
    assert db.job_rows(photo)[0]["attempt_count"] == 2


def test_cli_check_masks_secrets(monkeypatch, capsys):
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("TEST_DATABASE_URL", "postgresql://user:matkhau-bi-mat@localhost/db")
    monkeypatch.setenv("SUPABASE_SERVICE_ROLE_KEY", "sb_secret_khong_duoc_in")
    assert main(["check"]) == 0
    output = capsys.readouterr().out
    assert "matkhau-bi-mat" not in output and "khong_duoc_in" not in output


def test_cli_analyze_reports_each_step(monkeypatch, capsys, tmp_path, image_factory):
    import sys
    import types

    class Paddle:
        def __init__(self, **kwargs):
            pass

        def predict(self, image):
            return [{"rec_texts": ["XIN CHAO"]}]

    module = types.ModuleType("paddleocr")
    module.PaddleOCR = Paddle
    monkeypatch.setitem(sys.modules, "paddleocr", module)
    from image_worker import ocr

    monkeypatch.setattr(ocr.PaddleOcrEngine, "_shared", {})
    image = tmp_path / "mau.jpg"
    image.write_bytes(image_factory(taken="2024:05:01 08:00:00"))
    assert main(["analyze", str(image)]) == 0
    lines = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert lines[0]["step"] == "METADATA" and lines[0]["hasCapturedAt"] is True
    assert lines[1] == {"ok": True, "step": "OCR", "lines": 1, "empty": False}
    (tmp_path / "hong.jpg").write_bytes(b"hong")
    assert main(["analyze", str(tmp_path / "hong.jpg")]) == 1
