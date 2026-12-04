"""Lệnh của worker.

python -m image_worker check            Kiểm cấu hình (đã che bí mật), không kết nối dịch vụ.
python -m image_worker analyze ẢNH      Chạy METADATA/OCR (và EMBEDDING nếu --encode) trên một
                                        tệp local, không cần DB/Storage; in tóm tắt an toàn.
python -m image_worker run              Vòng lặp xử lý hàng đợi (APP_ENV chọn DB test/live).
python -m image_worker requeue --photo-id ID --step OCR
                                        Vận hành viên mở lại một bước FAILED (tạo job mới).
"""

from __future__ import annotations

import argparse
import json
import logging
import signal
import sys
from pathlib import Path
from uuid import UUID

from .config import WorkerSettings
from .encoder import ExpectedModel, ModelServiceClient
from .errors import ProcessingError
from .ocr import PaddleOcrEngine
from .steps import JobType, StepRunner


def _encoder(settings: WorkerSettings) -> ModelServiceClient:
    return ModelServiceClient(
        settings.model_service_url,
        ExpectedModel(settings.model_name, settings.model_revision, settings.model_embedding_dim),
        timeout_seconds=settings.model_timeout_seconds,
    )


def _pool(settings: WorkerSettings):
    from psycopg_pool import ConnectionPool

    pool = ConnectionPool(kwargs=settings.connection_kwargs(), min_size=1, max_size=2, open=False, timeout=10)
    pool.open(wait=True, timeout=15)
    return pool


def cmd_check(settings: WorkerSettings, _args) -> int:
    print(json.dumps(settings.describe(), ensure_ascii=False, indent=2))
    return 0


def cmd_analyze(settings: WorkerSettings, args) -> int:
    data = Path(args.image).read_bytes()
    runner = StepRunner(
        ocr_engine=PaddleOcrEngine(settings.ocr_languages),
        encoder=_encoder(settings) if args.encode else None,
        max_pixels=settings.max_image_pixels,
    )
    steps = [JobType.METADATA, JobType.OCR] + ([JobType.EMBEDDING] if args.encode else [])
    exit_code = 0
    for step in steps:
        try:
            result = runner.run(step, data)
            summary = result.summary()
            if args.show_text and result.ocr is not None:
                summary["text"] = result.ocr.text  # Chỉ in khi người chạy yêu cầu rõ.
            print(json.dumps({"ok": True, **summary}, ensure_ascii=False))
        except ProcessingError as error:
            exit_code = 1
            print(
                json.dumps(
                    {
                        "ok": False,
                        "step": step.value,
                        "code": error.code,
                        "retryable": error.retryable,
                        "reason": error.reason,
                    },
                    ensure_ascii=False,
                )
            )
    return exit_code


def cmd_run(settings: WorkerSettings, _args) -> int:
    from .queue import PostgresJobRepository, QueuePolicy
    from .runner import Worker
    from .storage import SupabaseStorageReader

    if not (settings.supabase_url and settings.supabase_service_key):
        raise ProcessingError("WORKER_CONFIG", "Thiếu SUPABASE_URL hoặc SUPABASE_SERVICE_ROLE_KEY.")
    encoder = _encoder(settings)
    ocr = PaddleOcrEngine(settings.ocr_languages)
    ocr.warm_up()  # Nạp PaddleOCR một lần trước khi nhận việc.
    pool = _pool(settings)
    repository = PostgresJobRepository(
        pool.connection,
        QueuePolicy(settings.lease_seconds, settings.max_attempts, settings.retry_delays),
        expected_model=(settings.model_name, settings.model_revision),
    )
    storage = SupabaseStorageReader(
        settings.supabase_url, settings.supabase_service_key, settings.storage_bucket
    )
    worker = Worker(
        repository,
        storage,
        StepRunner(ocr_engine=ocr, encoder=encoder, max_pixels=settings.max_image_pixels),
        heartbeat_seconds=settings.heartbeat_seconds,
        max_file_bytes=settings.max_file_bytes,
        status_file=settings.status_file,
        diagnostics={
            "appEnv": settings.app_env,
            "ocrEngine": ocr.name,
            "encoder": "http-model-service",
            "modelCheckpoint": settings.model_checkpoint,
            "modelName": settings.model_name,
            "modelRevision": settings.model_revision,
        },
    )
    for name in ("SIGINT", "SIGTERM", "SIGBREAK"):
        if hasattr(signal, name):
            signal.signal(getattr(signal, name), lambda *_: worker.stop())
    try:
        worker.run_forever(settings.poll_interval_seconds)
    finally:
        pool.close()
        storage.close()
        encoder.close()
    return 0


def cmd_preflight(settings: WorkerSettings, _args) -> int:
    from .preflight import run_preflight

    report = run_preflight(settings)
    print(json.dumps(report, ensure_ascii=False, indent=2, default=str))
    return 0 if report["readyForWorker"] else 1


def cmd_requeue(settings: WorkerSettings, args) -> int:
    from .queue import PostgresJobRepository, QueuePolicy

    pool = _pool(settings)
    try:
        repository = PostgresJobRepository(pool.connection, QueuePolicy(settings.lease_seconds))
        job_id = repository.requeue_failed(UUID(args.photo_id), JobType(args.step))
    finally:
        pool.close()
    if job_id is None:
        print("Không mở lại: ảnh không ACTIVE, bước chưa FAILED hoặc đã có job đang chờ.")
        return 1
    print(f"Đã tạo job mới {job_id}.")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="image_worker", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check")
    analyze = sub.add_parser("analyze")
    analyze.add_argument("image")
    analyze.add_argument("--encode", action="store_true", help="Gọi dịch vụ mô hình tại MODEL_SERVICE_URL")
    analyze.add_argument("--show-text", action="store_true", help="In chữ OCR (chỉ dùng với ảnh mẫu)")
    sub.add_parser("run")
    sub.add_parser("preflight")
    requeue = sub.add_parser("requeue")
    requeue.add_argument("--photo-id", required=True)
    requeue.add_argument("--step", required=True, choices=[step.value for step in JobType])
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    handlers = {
        "check": cmd_check,
        "analyze": cmd_analyze,
        "run": cmd_run,
        "preflight": cmd_preflight,
        "requeue": cmd_requeue,
    }
    try:
        return handlers[args.command](WorkerSettings.from_env(), args)
    except ProcessingError as error:
        print(f"Không chạy được: {error.code}: {error.reason}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
