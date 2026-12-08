"""Vòng lặp worker: xử lý tuần tự một ảnh, giữ lease bằng heartbeat.

Một lượt process_next():
1. Khôi phục lease hết hạn (WORKER_LEASE_EXPIRED theo cùng lịch thử lại).
2. claim() lấy một job đến hạn; không có thì trả "idle".
3. Thread heartbeat gia hạn mỗi WORKER_HEARTBEAT_SECONDS; heartbeat trả False nghĩa là mất lease.
4. Đọc tệp gốc từ Storage, chạy đúng một bước (METADATA/OCR/EMBEDDING).
5. complete/fail với cùng token. Mất lease thì bỏ kết quả, không ghi gì thêm.
Không log byte ảnh, chữ OCR, tọa độ, vector, URL ký hay chuỗi kết nối.
"""

from __future__ import annotations

import json
import logging
import os
import threading
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from .errors import MODEL_MISMATCH, ProcessingError, unexpected
from .queue import ClaimedJob, JobRepository
from .steps import StepRunner
from .storage import StorageReader

log = logging.getLogger("image_worker")


@dataclass(frozen=True)
class Outcome:
    status: str  # idle | completed | failed | lease_lost
    job_type: str | None = None
    error_code: str | None = None


class _Heartbeat:
    def __init__(self, repository: JobRepository, job: ClaimedJob, interval: float):
        self.repository = repository
        self.job = job
        self.interval = interval
        self.lost = threading.Event()
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, name="heartbeat", daemon=True)

    def __enter__(self):
        self._thread.start()
        return self

    def __exit__(self, *exc):
        self._stop.set()
        self._thread.join(timeout=self.interval + 10)

    def _run(self):
        while not self._stop.wait(self.interval):
            try:
                if not self.repository.heartbeat(self.job):
                    self.lost.set()
                    return
            except Exception:  # noqa: BLE001 - lỗi DB tạm thời: thử lại ở nhịp sau, lease còn hạn.
                log.warning("Heartbeat lỗi tạm thời cho job %s", self.job.job_id)


class Worker:
    def __init__(
        self,
        repository: JobRepository,
        storage: StorageReader,
        steps: StepRunner,
        *,
        heartbeat_seconds: float,
        max_file_bytes: int,
        status_file: Path | None = None,
        diagnostics: dict | None = None,
    ):
        self.repository = repository
        self.storage = storage
        self.steps = steps
        self.heartbeat_seconds = heartbeat_seconds
        self.max_file_bytes = max_file_bytes
        self.status_file = status_file
        self.diagnostics = diagnostics or {}
        self._stop = threading.Event()

    def stop(self) -> None:
        self._stop.set()

    def process_next(self) -> Outcome:
        recovered = self.repository.recover_expired_leases()
        if recovered:
            log.info("Khôi phục %d job hết lease", recovered)
        job = self.repository.claim()
        if job is None:
            return Outcome("idle")
        log.info("Nhận job %s bước %s lần %d", job.job_id, job.job_type.value, job.attempt_count)
        with _Heartbeat(self.repository, job, self.heartbeat_seconds) as heartbeat:
            try:
                data = self.storage.read(job.storage_key, self.max_file_bytes)
                result = self.steps.run(job.job_type, data)
            except ProcessingError as error:
                return self._fail(job, error, heartbeat)
            except Exception as exc:  # noqa: BLE001
                return self._fail(job, unexpected(exc, step=job.job_type.value), heartbeat)
            if heartbeat.lost.is_set():
                log.warning("Mất lease job %s; bỏ kết quả", job.job_id)
                return Outcome("lease_lost", job.job_type.value)
            try:
                written = self.repository.complete(job, result)
            except ValueError:
                # Kết quả không cùng checkpoint/revision: không ghi, đánh dấu lỗi không tự thử lại.
                return self._fail(
                    job, ProcessingError(MODEL_MISMATCH, "Embedding sai checkpoint."), heartbeat
                )
        if not written:
            log.warning("Job %s không còn lease/ảnh không ACTIVE; kết quả bị bỏ", job.job_id)
            return Outcome("lease_lost", job.job_type.value)
        log.info("Hoàn tất job %s: %s", job.job_id, json.dumps(result.summary(), ensure_ascii=False))
        return Outcome("completed", job.job_type.value)

    def _fail(self, job: ClaimedJob, error: ProcessingError, heartbeat: _Heartbeat) -> Outcome:
        if heartbeat.lost.is_set() or not self.repository.fail(job, error):
            log.warning("Job %s lỗi %s nhưng đã mất lease; không ghi", job.job_id, error.code)
            return Outcome("lease_lost", job.job_type.value, error.code)
        log.info("Job %s lỗi %s retryable=%s", job.job_id, error.code, error.retryable)
        return Outcome("failed", job.job_type.value, error.code)

    def write_status(self, state: str, last: Outcome | None = None) -> None:
        """Tệp trạng thái cho start.ps1/runbook: không chứa bí mật hay dữ liệu ảnh."""
        if self.status_file is None:
            return
        payload = {
            "pid": os.getpid(),
            "state": state,
            "updatedAt": datetime.now(UTC).isoformat(),
            "lastOutcome": last.__dict__ if last else None,
            **self.diagnostics,
        }
        self.status_file.parent.mkdir(parents=True, exist_ok=True)
        temp = self.status_file.with_suffix(".tmp")
        temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(temp, self.status_file)

    def run_forever(self, poll_interval: float) -> None:
        self.write_status("starting")
        last: Outcome | None = None
        while not self._stop.is_set():
            try:
                outcome = self.process_next()
            except Exception as exc:  # noqa: BLE001 - mất DB tạm thời: ghi trạng thái, chờ rồi thử lại.
                log.error("Vòng lặp worker lỗi: %s", type(exc).__name__)
                self.write_status("degraded", last)
                self._stop.wait(max(poll_interval, 5))
                continue
            if outcome.status != "idle":
                last = outcome
            self.write_status("running", last)
            if outcome.status == "idle":
                self._stop.wait(poll_interval)
        self.write_status("stopped", last)
