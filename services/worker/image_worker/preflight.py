"""Kiểm tra chỉ đọc trước khi chạy worker/demo: DB, migration, bucket, dịch vụ mô hình, PaddleOCR.

Không tạo/sửa dữ liệu, không in chuỗi kết nối hay khóa. Kết quả là dict JSON, mỗi mục có ok và
detail ngắn. Dùng bởi `python -m image_worker preflight` và scripts/demo/start.ps1.
"""

from __future__ import annotations

import importlib.util
from urllib.parse import quote

import httpx

from .config import WorkerSettings
from .encoder import validate_service_url
from .errors import ProcessingError


def check_database(settings: WorkerSettings) -> dict:
    try:
        import psycopg

        with psycopg.connect(**settings.connection_kwargs()) as conn:
            version = conn.execute("SHOW server_version").fetchone()[0]
            tables = conn.execute(
                "SELECT to_regclass('photos') IS NOT NULL, to_regclass('image_jobs') IS NOT NULL,"
                " to_regclass('schema_migrations') IS NOT NULL"
            ).fetchone()
            migrations = []
            if tables[2]:
                migrations = [
                    row[0] for row in conn.execute("SELECT migration_id FROM schema_migrations ORDER BY 1")
                ]
        ready = bool(tables[0] and tables[1])
        return {
            "ok": ready,
            "serverVersion": version,
            "migrations": migrations,
            "detail": "Có bảng 003" if ready else "Chưa có bảng photos/image_jobs (migration 003)",
        }
    except ProcessingError as error:
        return {"ok": False, "detail": error.reason}
    except Exception as exc:  # noqa: BLE001 - chỉ báo loại lỗi, không in DSN.
        return {"ok": False, "detail": f"Không kết nối được DB: {type(exc).__name__}"}


def check_storage(settings: WorkerSettings, transport: httpx.BaseTransport | None = None) -> dict:
    if not (settings.supabase_url and settings.supabase_service_key):
        return {"ok": False, "detail": "Thiếu SUPABASE_URL hoặc SUPABASE_SERVICE_ROLE_KEY"}
    key = settings.supabase_service_key
    headers = {"apikey": key}
    if not key.startswith("sb_secret_"):
        headers["Authorization"] = f"Bearer {key}"
    url = f"{settings.supabase_url.rstrip('/')}/storage/v1/bucket/{quote(settings.storage_bucket, safe='')}"
    try:
        with httpx.Client(timeout=10, transport=transport, follow_redirects=False) as client:
            response = client.get(url, headers=headers)
    except httpx.HTTPError as exc:
        return {"ok": False, "detail": f"Không gọi được Storage: {type(exc).__name__}"}
    if response.status_code != 200:
        return {
            "ok": False,
            "detail": f"Storage trả HTTP {response.status_code} cho bucket {settings.storage_bucket}",
        }
    public = response.json().get("public")
    return {
        "ok": public is False,
        "bucket": settings.storage_bucket,
        "detail": "Bucket riêng tư" if public is False else "Bucket đang public hoặc không rõ: dừng lại",
    }


def check_model(settings: WorkerSettings, transport: httpx.BaseTransport | None = None) -> dict:
    revision_ok = bool(settings.model_revision) and not settings.model_revision.startswith("<")
    if not revision_ok:
        return {"ok": False, "revisionConfigured": False, "detail": "Chưa cấu hình MODEL_REVISION đã kiểm chứng"}
    try:
        url = validate_service_url(settings.model_service_url) + "/tokenize"
    except ProcessingError as error:
        return {"ok": False, "revisionConfigured": True, "detail": error.reason}
    try:
        with httpx.Client(timeout=5, transport=transport, trust_env=False) as client:
            response = client.post(url, json={"text": "a"})
    except httpx.HTTPError as exc:
        return {"ok": False, "detail": f"Dịch vụ mô hình chưa sẵn sàng: {type(exc).__name__}"}
    valid = False
    if response.status_code == 200:
        try:
            payload = response.json()
            count = payload.get("tokenCount") if isinstance(payload, dict) else None
            valid = (
                isinstance(payload, dict)
                and payload.get("model") == settings.model_name
                and payload.get("revision") == settings.model_revision
                and type(count) is int
                and 2 <= count <= 32
            )
        except ValueError:
            pass
    return {
        "ok": valid,
        "httpStatus": response.status_code,
        "revisionConfigured": revision_ok,
        "detail": "Sẵn sàng, model/revision khớp" if valid else f"/tokenize chưa sẵn sàng hoặc sai model/revision (HTTP {response.status_code})",
    }


def check_ocr() -> dict:
    installed = (
        importlib.util.find_spec("paddleocr") is not None and importlib.util.find_spec("paddle") is not None
    )
    return {
        "ok": installed,
        "detail": "Đã cài paddleocr/paddlepaddle (chưa nạp mô hình)"
        if installed
        else "Chưa cài extra [ocr] trong .venv worker",
    }


def run_preflight(settings: WorkerSettings) -> dict:
    report = {
        "config": settings.describe(),
        "database": check_database(settings),
        "storage": check_storage(settings),
        "model": check_model(settings),
        "ocr": check_ocr(),
    }
    report["readyForWorker"] = all(report[name]["ok"] for name in ("database", "storage", "model", "ocr"))
    return report
