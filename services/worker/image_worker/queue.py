"""Hàng đợi image_jobs trên PostgreSQL (migration 003).

Quy tắc theo T2 §3.3.24, §4.2.20:
- Thời gian luôn lấy từ DB (clock_timestamp()), không lấy giờ máy worker.
- Mỗi thao tác là một giao dịch ngắn: khóa photos rồi image_jobs (cùng thứ tự với luồng xóa),
  đọc lại điều kiện sau khi đã khóa rồi mới ghi. Không giữ khóa khi chạy OCR/mô hình.
- claim cấp lease_token mới, tăng attempt_count; heartbeat/complete/fail chỉ ghi khi token khớp,
  job RUNNING, lease còn hạn và ảnh ACTIVE. Không thỏa thì trả False và không ghi gì.
- Lỗi tạm thời còn lượt -> PENDING với next_attempt_at = giờ DB + 5/15 giây; còn lại FAILED.
- Bước FAILED chỉ mở lại bằng requeue_failed (vận hành viên), tạo job mới, giữ job cũ.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager, contextmanager
from dataclasses import dataclass
from typing import Protocol
from uuid import UUID, uuid4

from psycopg.rows import dict_row

from .errors import PHOTO_DELETING, WORKER_LEASE_EXPIRED, ProcessingError
from .steps import JobType, StepResult

_STATUS_COLUMN = {
    JobType.METADATA: "metadata_status",
    JobType.OCR: "ocr_status",
    JobType.EMBEDDING: "embedding_status",
}


@dataclass(frozen=True)
class ClaimedJob:
    job_id: UUID
    photo_id: UUID
    owner_id: UUID
    job_type: JobType
    lease_token: UUID
    attempt_count: int
    storage_key: str


@dataclass(frozen=True)
class QueuePolicy:
    lease_seconds: int = 120
    max_attempts: int = 3
    retry_delays: tuple[int, ...] = (5, 15)

    def delay_after(self, attempt_count: int) -> int | None:
        """Thời gian chờ sau lần chạy thứ attempt_count bị lỗi tạm thời; None nếu hết lượt."""
        if attempt_count >= self.max_attempts:
            return None
        return self.retry_delays[attempt_count - 1]


class JobRepository(Protocol):
    def recover_expired_leases(self) -> int: ...
    def claim(self) -> ClaimedJob | None: ...
    def heartbeat(self, job: ClaimedJob) -> bool: ...
    def complete(self, job: ClaimedJob, result: StepResult) -> bool: ...
    def fail(self, job: ClaimedJob, error: ProcessingError) -> bool: ...


Connect = Callable[[], AbstractContextManager]


class PostgresJobRepository:
    """connect() trả context manager của một psycopg.Connection (ví dụ pool.connection)."""

    def __init__(
        self, connect: Connect, policy: QueuePolicy, *, expected_model: tuple[str, str] | None = None
    ):
        self._connect = connect
        self.policy = policy
        self.expected_model = expected_model  # (tên, revision) phải khớp khi ghi embedding.

    @contextmanager
    def _tx(self) -> Iterator:
        with self._connect() as conn:
            conn.row_factory = dict_row
            with conn.transaction():
                conn.execute("SET LOCAL lock_timeout = '5s'")
                yield conn

    # ------------------------------------------------------------------ nhận việc
    def claim(self) -> ClaimedJob | None:
        with self._tx() as conn:
            candidates = conn.execute(
                """SELECT j.job_id, j.photo_id FROM image_jobs j JOIN photos p USING (photo_id)
                   WHERE j.status = 'PENDING' AND j.next_attempt_at <= clock_timestamp()
                     AND j.attempt_count < %(max)s AND p.lifecycle = 'ACTIVE'
                   ORDER BY j.next_attempt_at, j.job_id LIMIT 10""",
                {"max": self.policy.max_attempts},
            ).fetchall()
            for candidate in candidates:
                photo = conn.execute(
                    """SELECT owner_id, storage_key, lifecycle FROM photos WHERE photo_id = %s
                       FOR NO KEY UPDATE SKIP LOCKED""",
                    (candidate["photo_id"],),
                ).fetchone()
                if photo is None or photo["lifecycle"] != "ACTIVE":
                    continue
                job = conn.execute(
                    """UPDATE image_jobs SET status = 'RUNNING', attempt_count = attempt_count + 1,
                              lease_token = %(token)s, heartbeat_at = db.now,
                              lease_until = db.now + make_interval(secs => %(lease)s),
                              next_attempt_at = NULL, updated_at = db.now
                       FROM (SELECT clock_timestamp() AS now) AS db
                       WHERE job_id = %(job)s AND status = 'PENDING'
                         AND next_attempt_at <= db.now AND attempt_count < %(max)s
                       RETURNING job_id, photo_id, job_type, lease_token, attempt_count""",
                    {
                        "token": uuid4(),
                        "lease": self.policy.lease_seconds,
                        "job": candidate["job_id"],
                        "max": self.policy.max_attempts,
                    },
                ).fetchone()
                if job is None:
                    continue  # Đã bị worker khác nhận giữa lúc đọc danh sách và lúc khóa ảnh.
                job_type = JobType(job["job_type"])
                conn.execute(
                    f"UPDATE photos SET {_STATUS_COLUMN[job_type]} = 'RUNNING' WHERE photo_id = %s",
                    (job["photo_id"],),
                )
                return ClaimedJob(
                    job_id=job["job_id"],
                    photo_id=job["photo_id"],
                    owner_id=photo["owner_id"],
                    job_type=job_type,
                    lease_token=job["lease_token"],
                    attempt_count=job["attempt_count"],
                    storage_key=photo["storage_key"],
                )
        return None

    def _lock_current(self, conn, job: ClaimedJob) -> bool:
        """Khóa ảnh rồi job, kiểm tra token/RUNNING/lease còn hạn/ảnh ACTIVE bằng giờ DB."""
        photo = conn.execute(
            "SELECT lifecycle FROM photos WHERE photo_id = %s FOR NO KEY UPDATE", (job.photo_id,)
        ).fetchone()
        if photo is None or photo["lifecycle"] != "ACTIVE":
            return False
        row = conn.execute(
            """SELECT (status = 'RUNNING' AND lease_token = %s AND lease_until > clock_timestamp()) AS ok
               FROM image_jobs WHERE job_id = %s FOR UPDATE""",
            (job.lease_token, job.job_id),
        ).fetchone()
        return bool(row and row["ok"])

    def heartbeat(self, job: ClaimedJob) -> bool:
        with self._tx() as conn:
            if not self._lock_current(conn, job):
                return False
            conn.execute(
                """UPDATE image_jobs SET heartbeat_at = db.now,
                          lease_until = db.now + make_interval(secs => %s), updated_at = db.now
                   FROM (SELECT clock_timestamp() AS now) AS db
                   WHERE job_id = %s""",
                (self.policy.lease_seconds, job.job_id),
            )
            return True

    # ------------------------------------------------------------------ kết quả
    def complete(self, job: ClaimedJob, result: StepResult) -> bool:
        if result.job_type is not job.job_type:
            raise ValueError("Kết quả không cùng bước với job.")
        with self._tx() as conn:
            if not self._lock_current(conn, job):
                return False
            self._write_result(conn, job.photo_id, result)
            conn.execute(
                """UPDATE image_jobs SET status = 'SUCCEEDED', lease_token = NULL, lease_until = NULL,
                          next_attempt_at = NULL, retryable = FALSE, error_code = NULL, last_error = NULL,
                          updated_at = clock_timestamp()
                   WHERE job_id = %s""",
                (job.job_id,),
            )
            return True

    def _write_result(self, conn, photo_id: UUID, result: StepResult) -> None:
        if result.job_type is JobType.METADATA:
            meta = result.metadata
            # Tỉnh/thành do PostGIS đối chiếu GPS với ranh giới đã seed; thiếu GPS hoặc chưa có
            # ranh giới phù hợp thì để NULL, không suy đoán.
            conn.execute(
                """UPDATE photos SET captured_at = %(captured)s, latitude = %(lat)s, longitude = %(lon)s,
                          province_code = CASE WHEN %(lat)s::float8 IS NULL THEN NULL ELSE (
                              SELECT province_code FROM provinces
                              WHERE ST_Covers(boundary, ST_SetSRID(ST_MakePoint(%(lon)s, %(lat)s), 4326))
                              ORDER BY province_code LIMIT 1) END,
                          metadata_status = 'SUCCEEDED'
                   WHERE photo_id = %(photo)s""",
                {
                    "captured": meta.captured_at,
                    "lat": meta.latitude,
                    "lon": meta.longitude,
                    "photo": photo_id,
                },
            )
        elif result.job_type is JobType.OCR:
            conn.execute(
                """UPDATE photos SET ocr_text = %s, ocr_normalized = %s, ocr_status = 'SUCCEEDED'
                   WHERE photo_id = %s""",
                (result.ocr.text, result.ocr.normalized, photo_id),
            )
        else:
            encoding = result.embedding
            if self.expected_model and (encoding.model_name, encoding.model_version) != self.expected_model:
                raise ValueError("Embedding không cùng checkpoint/revision đã cấu hình.")
            vector = "[" + ",".join(repr(value) for value in encoding.vector) + "]"
            conn.execute(
                """UPDATE photos SET embedding = %s::vector, model_name = %s, model_version = %s,
                          embedding_status = 'SUCCEEDED'
                   WHERE photo_id = %s""",
                (vector, encoding.model_name, encoding.model_version, photo_id),
            )

    def fail(self, job: ClaimedJob, error: ProcessingError) -> bool:
        with self._tx() as conn:
            if not self._lock_current(conn, job):
                return False
            row = conn.execute(
                "SELECT attempt_count FROM image_jobs WHERE job_id = %s", (job.job_id,)
            ).fetchone()
            self._record_failure(conn, job.job_id, job.photo_id, job.job_type, row["attempt_count"], error)
            return True

    def _record_failure(
        self, conn, job_id, photo_id, job_type: JobType, attempts: int, error: ProcessingError
    ):
        delay = self.policy.delay_after(attempts) if error.retryable else None
        status = "PENDING" if delay is not None else "FAILED"
        conn.execute(
            """UPDATE image_jobs SET status = %(status)s::varchar, lease_token = NULL, lease_until = NULL,
                      next_attempt_at = CASE WHEN %(status)s::varchar = 'PENDING'
                          THEN clock_timestamp() + make_interval(secs => %(delay)s) END,
                      retryable = %(retryable)s, error_code = %(code)s, last_error = %(reason)s,
                      updated_at = clock_timestamp()
               WHERE job_id = %(job)s""",
            {
                "status": status,
                "delay": delay or 0,
                "retryable": error.retryable,
                "code": error.code,
                "reason": error.reason,
                "job": job_id,
            },
        )
        conn.execute(
            f"UPDATE photos SET {_STATUS_COLUMN[job_type]} = %s WHERE photo_id = %s",
            (status, photo_id),
        )

    # ------------------------------------------------------------------ khôi phục và vận hành
    def recover_expired_leases(self) -> int:
        """Job RUNNING đã hết lease: vô hiệu token cũ, áp dụng cùng lịch thử lại/ngân sách lượt."""
        recovered = 0
        with self._tx() as conn:
            expired = conn.execute(
                """SELECT job_id, photo_id FROM image_jobs
                   WHERE status = 'RUNNING' AND lease_until <= clock_timestamp()
                   ORDER BY lease_until LIMIT 50"""
            ).fetchall()
            for item in expired:
                photo = conn.execute(
                    "SELECT lifecycle FROM photos WHERE photo_id = %s FOR NO KEY UPDATE SKIP LOCKED",
                    (item["photo_id"],),
                ).fetchone()
                if photo is None:
                    continue  # Ảnh đang bị khóa (xóa/ghi khác); lượt sau xử lý.
                job = conn.execute(
                    """SELECT job_type, attempt_count FROM image_jobs
                       WHERE job_id = %s AND status = 'RUNNING' AND lease_until <= clock_timestamp()
                       FOR UPDATE""",
                    (item["job_id"],),
                ).fetchone()
                if job is None:
                    continue  # Đã hoàn tất, được gia hạn hoặc nhận lại trước khi lấy khóa.
                error = (
                    ProcessingError(WORKER_LEASE_EXPIRED, "Lease hết hạn trước khi worker báo kết quả.", True)
                    if photo["lifecycle"] == "ACTIVE"
                    else ProcessingError(PHOTO_DELETING, "Ảnh đang bị xóa.", False)
                )
                self._record_failure(
                    conn,
                    item["job_id"],
                    item["photo_id"],
                    JobType(job["job_type"]),
                    job["attempt_count"],
                    error,
                )
                recovered += 1
        return recovered

    def requeue_failed(self, photo_id: UUID, job_type: JobType) -> UUID | None:
        """ImageJobMaintenance.requeueFailed: tạo job mới cho bước FAILED của ảnh ACTIVE."""
        job_type = JobType(job_type)
        column = _STATUS_COLUMN[job_type]
        with self._tx() as conn:
            photo = conn.execute(
                f"SELECT lifecycle, {column} AS step FROM photos WHERE photo_id = %s FOR NO KEY UPDATE",
                (photo_id,),
            ).fetchone()
            if photo is None or photo["lifecycle"] != "ACTIVE" or photo["step"] != "FAILED":
                return None
            active = conn.execute(
                """SELECT 1 FROM image_jobs WHERE photo_id = %s AND job_type = %s
                   AND status IN ('PENDING', 'RUNNING') FOR UPDATE""",
                (photo_id, job_type.value),
            ).fetchone()
            if active:
                return None
            job_id = uuid4()
            conn.execute(
                """INSERT INTO image_jobs (job_id, photo_id, job_type, status, attempt_count, next_attempt_at)
                   VALUES (%s, %s, %s, 'PENDING', 0, clock_timestamp())""",
                (job_id, photo_id, job_type.value),
            )
            conn.execute(f"UPDATE photos SET {column} = 'PENDING' WHERE photo_id = %s", (photo_id,))
            return job_id
