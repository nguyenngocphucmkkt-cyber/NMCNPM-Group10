"""Hàng đợi image_jobs trên PostgreSQL thật (pgvector + PostGIS).

Chạy khi có WORKER_TEST_DATABASE_URL; thiếu thì skip. Lease ngắn (1–2 giây) và sleep thật
được dùng để kiểm tra hết hạn theo đồng hồ DB, không sửa tay cột thời gian.
"""

from __future__ import annotations

import threading
import time
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
from pg_support import TestDatabase, database_url

from image_worker.encoder import EncodingResult
from image_worker.errors import MODEL_OUT_OF_MEMORY, OCR_FAILED, ProcessingError
from image_worker.imaging import MetadataResult
from image_worker.ocr import build_result
from image_worker.queue import PostgresJobRepository, QueuePolicy
from image_worker.steps import JobType, StepResult

pytestmark = pytest.mark.integration

MODEL = ("PE-Core-L14-336", "rev-test-1")


@pytest.fixture(scope="module")
def db():
    url = database_url()
    if not url:
        pytest.skip("Chưa cấu hình WORKER_TEST_DATABASE_URL (PostgreSQL test riêng).")
    database = TestDatabase(url)
    database.setup()
    yield database
    database.teardown()


def repo(db, **policy) -> PostgresJobRepository:
    return PostgresJobRepository(db.connect, QueuePolicy(**policy), expected_model=MODEL)


def metadata_result(lat=None, lon=None, captured=None) -> StepResult:
    meta = MetadataResult("JPEG", 64, 32, 1, captured, "EXIF_OFFSET" if captured else None, lat, lon)
    return StepResult(JobType.METADATA, metadata=meta)


def embedding_result(revision="rev-test-1") -> StepResult:
    return StepResult(JobType.EMBEDDING, embedding=EncodingResult((0.5,) * 1024, "PE-Core-L14-336", revision))


def claim_type(repository, job_type: str):
    """Nhận việc tới khi được đúng bước cần test (các bước khác của ảnh được giữ RUNNING)."""
    for _ in range(10):
        job = repository.claim()
        if job is None or job.job_type.value == job_type:
            return job
    raise AssertionError("Không nhận được bước mong muốn")


def test_prerequisite_source_is_reported(db):
    assert db.prerequisite_source  # Ghi vào log pytest -rA để biết đang chạy 001/002 thật hay subset.
    print("prerequisite:", db.prerequisite_source)


def test_claim_sets_new_token_and_db_lease(db):
    owner = db.seed_owner()
    photo = db.seed_photo(owner, jobs=("METADATA",))
    job = repo(db).claim()
    assert job.photo_id == photo and job.attempt_count == 1 and job.owner_id == owner
    row = db.job_rows(photo)[0]
    assert row["status"] == "RUNNING" and row["lease_token"] == job.lease_token
    assert row["next_attempt_at"] is None
    assert row["lease_until"] - row["heartbeat_at"] == timedelta(seconds=120)
    assert db.photo_row(photo)["metadata_status"] == "RUNNING"


def test_heartbeat_extends_same_token_and_rejects_other(db):
    owner = db.seed_owner()
    photo = db.seed_photo(owner, jobs=("OCR",))
    repository = repo(db)
    job = repository.claim()
    before = db.job_rows(photo)[0]["lease_until"]
    time.sleep(0.05)
    assert repository.heartbeat(job) is True
    after = db.job_rows(photo)[0]
    assert after["lease_until"] > before and after["lease_token"] == job.lease_token
    forged = job.__class__(**{**job.__dict__, "lease_token": uuid4()})
    assert repository.heartbeat(forged) is False


def test_metadata_complete_with_and_without_gps(db):
    owner = db.seed_owner()
    with db.connect() as conn:
        # Hình vuông TỔNG HỢP chỉ dùng trong test, không phải ranh giới tỉnh thật.
        conn.execute(
            """INSERT INTO provinces (province_code, name, boundary) VALUES ('TEST-SQ', 'Vùng thử nghiệm',
               ST_Multi(ST_GeomFromText('POLYGON((105 20,106 20,106 22,105 22,105 20))', 4326)))
               ON CONFLICT DO NOTHING"""
        )
    with_gps = db.seed_photo(owner, jobs=("METADATA",))
    repository = repo(db)
    captured = datetime(2025, 8, 15, 10, 30, tzinfo=timezone(timedelta(hours=9)))
    assert repository.complete(repository.claim(), metadata_result(21.025, 105.85, captured))
    row = db.photo_row(with_gps)
    assert row["province_code"] == "TEST-SQ" and row["metadata_status"] == "SUCCEEDED"
    assert row["captured_at"] == captured and row["latitude"] == pytest.approx(21.025)

    without = db.seed_photo(owner, jobs=("METADATA",))
    assert repository.complete(repository.claim(), metadata_result())
    row = db.photo_row(without)
    assert (row["captured_at"], row["latitude"], row["province_code"]) == (None, None, None)
    assert row["metadata_status"] == "SUCCEEDED"  # Thiếu EXIF vẫn là thành công.
    assert row["uploaded_at"] is not None  # Không đem ngày tải lên điền vào captured_at.


def test_empty_ocr_and_embedding_complete(db):
    owner = db.seed_owner()
    photo = db.seed_photo(owner, jobs=("OCR", "EMBEDDING"))
    repository = repo(db)
    ocr_job = claim_type(repository, "OCR")
    emb_job = claim_type(repository, "EMBEDDING") or ocr_job
    assert repository.complete(ocr_job, StepResult(JobType.OCR, ocr=build_result([])))
    assert repository.complete(emb_job, embedding_result())
    row = db.photo_row(photo)
    assert (row["ocr_text"], row["ocr_status"]) == ("", "SUCCEEDED")
    assert row["embedding_status"] == "SUCCEEDED" and row["model_version"] == "rev-test-1"
    with db.connect() as conn:
        dims = conn.execute(
            "SELECT vector_dims(embedding) AS d FROM photos WHERE photo_id = %s", (photo,)
        ).fetchone()
    assert dims["d"] == 1024


def test_wrong_revision_is_never_written(db):
    owner = db.seed_owner()
    photo = db.seed_photo(owner, jobs=("EMBEDDING",))
    repository = repo(db)
    job = repository.claim()
    with pytest.raises(ValueError):
        repository.complete(job, embedding_result("rev-khac"))
    assert db.photo_row(photo)["embedding"] is None
    assert db.job_rows(photo)[0]["status"] == "RUNNING"  # Giao dịch rollback, lease vẫn của job.


def test_retry_schedule_5_15_then_failed(db):
    owner = db.seed_owner()
    photo = db.seed_photo(owner, jobs=("OCR",))
    repository = repo(db)
    transient = ProcessingError(OCR_FAILED, "tam thoi", True)
    expected_delays = [5, 15]
    for attempt in (1, 2):
        job = repository.claim()
        assert job.attempt_count == attempt
        with db.connect() as conn:
            before = conn.execute("SELECT clock_timestamp() AS t").fetchone()["t"]
        assert repository.fail(job, transient)
        row = db.job_rows(photo)[0]
        wait = (row["next_attempt_at"] - before).total_seconds()
        assert row["status"] == "PENDING" and row["error_code"] == OCR_FAILED and row["retryable"]
        assert expected_delays[attempt - 1] <= wait < expected_delays[attempt - 1] + 2
        assert repository.claim() is None  # Chưa tới hạn theo giờ DB.
        with db.connect() as conn:  # Mô phỏng đã chờ đủ: dời mốc về hiện tại thay vì sleep 5/15 giây.
            conn.execute(
                "UPDATE image_jobs SET next_attempt_at = clock_timestamp() WHERE photo_id = %s", (photo,)
            )
    job = repository.claim()
    assert job.attempt_count == 3
    assert repository.fail(job, transient)
    row = db.job_rows(photo)[0]
    assert row["status"] == "FAILED" and row["next_attempt_at"] is None
    assert db.photo_row(photo)["ocr_status"] == "FAILED"
    assert repository.claim() is None


def test_out_of_memory_fails_immediately(db):
    owner = db.seed_owner()
    photo = db.seed_photo(owner, jobs=("EMBEDDING",))
    repository = repo(db)
    assert repository.fail(repository.claim(), ProcessingError(MODEL_OUT_OF_MEMORY, "OOM", True))
    row = db.job_rows(photo)[0]
    assert (row["status"], row["retryable"], row["attempt_count"]) == ("FAILED", False, 1)
    assert db.photo_row(photo)["embedding_status"] == "FAILED"


def test_stale_lease_cannot_write_after_recovery_and_reclaim(db):
    owner = db.seed_owner()
    photo = db.seed_photo(owner, jobs=("OCR",))
    short = repo(db, lease_seconds=1, retry_delays=(0, 0))
    worker_a = short.claim()
    time.sleep(1.3)  # Lease 1 giây hết hạn theo đồng hồ DB.
    assert short.heartbeat(worker_a) is False  # Hết hạn nhưng chưa ai nhận: vẫn không được gia hạn.
    assert short.complete(worker_a, StepResult(JobType.OCR, ocr=build_result(["muon"]))) is False
    assert short.recover_expired_leases() == 1
    recovered = db.job_rows(photo)[0]
    assert recovered["status"] == "PENDING" and recovered["error_code"] == "WORKER_LEASE_EXPIRED"
    worker_b = repo(db).claim()
    assert worker_b.lease_token != worker_a.lease_token and worker_b.attempt_count == 2
    assert short.complete(worker_a, StepResult(JobType.OCR, ocr=build_result(["cua A"]))) is False
    assert short.fail(worker_a, ProcessingError(OCR_FAILED, "A", True)) is False
    assert short.heartbeat(worker_a) is False
    assert db.photo_row(photo)["ocr_text"] is None
    assert repo(db).complete(worker_b, StepResult(JobType.OCR, ocr=build_result(["cua B"])))
    assert short.fail(worker_a, ProcessingError(OCR_FAILED, "A muon", True)) is False  # B xong rồi A báo lỗi.
    final = db.job_rows(photo)[0]
    assert final["status"] == "SUCCEEDED" and db.photo_row(photo)["ocr_text"] == "cua B"


def test_recovery_uses_same_attempt_budget(db):
    owner = db.seed_owner()
    photo = db.seed_photo(owner, jobs=("METADATA",))
    short = repo(db, lease_seconds=1, retry_delays=(0, 0))
    for _ in range(3):
        assert short.claim() is not None
        time.sleep(1.2)
        assert short.recover_expired_leases() == 1
    row = db.job_rows(photo)[0]
    assert row["status"] == "FAILED" and row["attempt_count"] == 3


def test_photo_deleting_blocks_late_result_and_new_claims(db):
    owner = db.seed_owner()
    photo = db.seed_photo(owner, jobs=("OCR", "METADATA"))
    repository = repo(db)
    job = repository.claim()
    request_id = uuid4()
    with db.connect() as conn:  # Giao dịch đánh dấu xóa như PhotoService.delete (T2 §3.3.21).
        conn.execute(
            """INSERT INTO processing_requests (owner_id, request_id, request_type, input, input_hash, status)
               VALUES (%s, %s, 'DELETE_PHOTO', '{}', repeat('a', 64), 'RUNNING')""",
            (owner, request_id),
        )
        conn.execute("SELECT 1 FROM photos WHERE photo_id = %s FOR UPDATE", (photo,))
        conn.execute(
            """UPDATE photos SET lifecycle = 'DELETING', deletion_request_id = %s,
                      delete_progress = '{"original_deleted": false, "thumbnail_deleted": false}'
               WHERE photo_id = %s""",
            (request_id, photo),
        )
    assert repository.heartbeat(job) is False
    assert (
        repository.complete(
            job,
            StepResult(job.job_type, ocr=build_result(["x"]))
            if job.job_type is JobType.OCR
            else metadata_result(),
        )
        is False
    )
    assert repository.claim() is None
    assert db.photo_row(photo)["ocr_text"] is None


def test_concurrent_claims_get_distinct_jobs(db):
    owner = db.seed_owner()
    photos = [db.seed_photo(owner, jobs=("OCR",)) for _ in range(2)]
    repository = repo(db)
    barrier = threading.Barrier(3)
    results = []

    def worker():
        barrier.wait()
        results.append(repository.claim())

    threads = [threading.Thread(target=worker) for _ in range(3)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    claimed = [job for job in results if job is not None]
    assert len(claimed) == 2  # Hai job, ba worker: một worker không nhận được gì.
    assert {job.photo_id for job in claimed} == set(photos)
    assert len({job.lease_token for job in claimed}) == 2


def test_successful_step_is_kept_when_another_step_retries(db):
    owner = db.seed_owner()
    photo = db.seed_photo(owner, jobs=("METADATA", "OCR"))
    repository = repo(db)
    first = repository.claim()
    second = repository.claim()
    jobs = {first.job_type: first, second.job_type: second}
    captured = datetime(2024, 1, 2, 3, 4, 5, tzinfo=timezone(timedelta(hours=7)))
    assert repository.complete(jobs[JobType.METADATA], metadata_result(captured=captured))
    assert repository.fail(jobs[JobType.OCR], ProcessingError(OCR_FAILED, "tam thoi", True))
    rows = {row["job_type"]: row for row in db.job_rows(photo)}
    assert rows["METADATA"]["status"] == "SUCCEEDED" and rows["OCR"]["status"] == "PENDING"
    assert db.photo_row(photo)["captured_at"] == captured


def test_requeue_failed_creates_new_job_and_keeps_history(db):
    owner = db.seed_owner()
    photo = db.seed_photo(owner, jobs=("EMBEDDING",))
    repository = repo(db)
    assert repository.requeue_failed(photo, JobType.EMBEDDING) is None  # Chưa FAILED thì không mở lại.
    assert repository.fail(repository.claim(), ProcessingError(MODEL_OUT_OF_MEMORY, "OOM"))
    new_job = repository.requeue_failed(photo, JobType.EMBEDDING)
    assert new_job is not None
    assert repository.requeue_failed(photo, JobType.EMBEDDING) is None  # Đã có job đang chờ.
    rows = db.job_rows(photo)
    assert [row["status"] for row in rows] == ["FAILED", "PENDING"]
    assert rows[1]["job_id"] == new_job and rows[1]["attempt_count"] == 0
    assert db.photo_row(photo)["embedding_status"] == "PENDING"


def test_one_active_job_per_photo_and_step(db):
    import psycopg

    owner = db.seed_owner()
    photo = db.seed_photo(owner, jobs=("OCR",))
    with pytest.raises(psycopg.errors.UniqueViolation), db.connect() as conn:
        conn.execute(
            "INSERT INTO image_jobs (job_id, photo_id, job_type, next_attempt_at) VALUES (%s, %s, 'OCR', now())",
            (uuid4(), photo),
        )
