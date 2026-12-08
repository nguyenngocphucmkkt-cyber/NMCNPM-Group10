"""Cấu hình worker đọc từ biến môi trường, có thể nạp thêm .env ở gốc repo.

Tên biến theo .env.example. Quy tắc chọn DB theo profile giống nền Backend của Cương:
APP_ENV=test dùng TEST_DATABASE_URL (+ TEST_DATABASE_SCHEMA nếu cùng DB với demo);
APP_ENV=live dùng DATABASE_URL với sslmode=verify-full và DATABASE_SSL_ROOT_CERT.
Không in giá trị bí mật; describe() chỉ trả thông tin đã che.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path

from .errors import WORKER_CONFIG, ProcessingError

REPO_ROOT = Path(__file__).resolve().parents[3]
_SCHEMA = re.compile(r"test_[a-z0-9_]{1,58}")


def load_dotenv(path: Path) -> dict[str, str]:
    """Đọc KEY=VALUE đơn giản; bỏ dòng chú thích. Biến môi trường thật được ưu tiên."""
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]
        # .env.example dùng TEST_DATABASE_URL=${DATABASE_URL}; Backend (python-dotenv) cũng thay như vậy.
        values[key.strip()] = re.sub(
            r"\$\{(\w+)\}", lambda m: os.environ.get(m[1], values.get(m[1], "")), value
        )
    return values


def _int(env: dict, name: str, default: int, low: int, high: int) -> int:
    raw = env.get(name) or str(default)
    try:
        value = int(raw)
    except ValueError:
        raise ProcessingError(WORKER_CONFIG, f"{name} phải là số nguyên.") from None
    if not low <= value <= high:
        raise ProcessingError(WORKER_CONFIG, f"{name} phải trong [{low}, {high}].")
    return value


def _float(env: dict, name: str, default: float, low: float, high: float) -> float:
    raw = env.get(name) or str(default)
    try:
        value = float(raw)
    except ValueError:
        raise ProcessingError(WORKER_CONFIG, f"{name} phải là số.") from None
    if not low < value <= high:
        raise ProcessingError(WORKER_CONFIG, f"{name} phải trong ({low}, {high}].")
    return value


@dataclass(frozen=True)
class WorkerSettings:
    app_env: str
    database_url: str | None
    database_schema: str
    database_ssl_root_cert: str | None
    supabase_url: str | None
    supabase_service_key: str | None = field(repr=False)
    storage_bucket: str
    model_service_url: str
    model_checkpoint: str
    model_revision: str
    model_embedding_dim: int
    model_timeout_seconds: float
    lease_seconds: int
    heartbeat_seconds: int
    max_attempts: int
    retry_delays: tuple[int, ...]
    poll_interval_seconds: float
    ocr_languages: tuple[str, ...]
    max_image_pixels: int
    max_file_bytes: int
    status_file: Path

    @property
    def model_name(self) -> str:
        """Logical identifier in contracts/model.yaml; MODEL_CHECKPOINT may be a local file."""
        return "PE-Core-L14-336"

    @classmethod
    def from_env(cls, env: dict[str, str] | None = None) -> WorkerSettings:
        if env is None:
            env = {**load_dotenv(REPO_ROOT / ".env"), **os.environ}
        app_env = env.get("APP_ENV", "test")
        if app_env not in ("test", "live"):
            raise ProcessingError(WORKER_CONFIG, "APP_ENV chỉ nhận test hoặc live.")
        schema = "public"
        if app_env == "test":
            database_url = env.get("TEST_DATABASE_URL") or None
            if env.get("TEST_DATABASE_SCHEMA"):
                schema = env["TEST_DATABASE_SCHEMA"]
                if not _SCHEMA.fullmatch(schema):
                    raise ProcessingError(WORKER_CONFIG, "TEST_DATABASE_SCHEMA phải bắt đầu bằng test_.")
            bucket = env.get("TEST_STORAGE_BUCKET") or "photos-test"
            if bucket == (env.get("STORAGE_BUCKET") or "photos"):
                raise ProcessingError(WORKER_CONFIG, "Bucket test phải khác bucket demo.")
        else:
            database_url = env.get("DATABASE_URL") or None
            bucket = env.get("STORAGE_BUCKET") or "photos"
        lease = _int(env, "WORKER_LEASE_SECONDS", 120, 10, 3600)
        heartbeat = _int(env, "WORKER_HEARTBEAT_SECONDS", 30, 1, 3600)
        if heartbeat * 2 > lease:
            raise ProcessingError(WORKER_CONFIG, "Heartbeat phải nhỏ hơn một nửa thời hạn lease.")
        max_attempts = _int(env, "MAX_JOB_ATTEMPTS", 3, 1, 3)  # CHECK của bảng giới hạn 0..3.
        try:
            delays = tuple(
                int(part) for part in (env.get("WORKER_RETRY_DELAYS_SECONDS") or "5,15").split(",")
            )
        except ValueError:
            raise ProcessingError(WORKER_CONFIG, "WORKER_RETRY_DELAYS_SECONDS dạng 5,15.") from None
        if len(delays) < max_attempts - 1 or any(delay < 0 for delay in delays):
            raise ProcessingError(WORKER_CONFIG, "Cần đủ thời gian chờ cho mỗi lần thử lại.")
        languages = tuple(
            part.strip() for part in (env.get("OCR_LANGUAGES") or "vi,en").split(",") if part.strip()
        )
        return cls(
            app_env=app_env,
            database_url=database_url,
            database_schema=schema,
            database_ssl_root_cert=env.get("DATABASE_SSL_ROOT_CERT") or None,
            supabase_url=env.get("SUPABASE_URL") or None,
            supabase_service_key=env.get("SUPABASE_SERVICE_ROLE_KEY") or None,
            storage_bucket=bucket,
            model_service_url=env.get("MODEL_SERVICE_URL") or "http://127.0.0.1:8002",
            model_checkpoint=env.get("MODEL_CHECKPOINT") or "PE-Core-L14-336",
            model_revision=env.get("MODEL_REVISION") or "",
            model_embedding_dim=_int(env, "MODEL_EMBEDDING_DIM", 1024, 1024, 1024),
            model_timeout_seconds=_float(env, "WORKER_MODEL_TIMEOUT_SECONDS", 60, 0, 300),
            lease_seconds=lease,
            heartbeat_seconds=heartbeat,
            max_attempts=max_attempts,
            retry_delays=delays[: max_attempts - 1],
            poll_interval_seconds=_float(env, "WORKER_POLL_INTERVAL_SECONDS", 2, 0, 60),
            ocr_languages=languages,
            max_image_pixels=_int(env, "WORKER_MAX_IMAGE_PIXELS", 64_000_000, 1, 500_000_000),
            max_file_bytes=_int(env, "UPLOAD_MAX_FILE_BYTES", 20_971_520, 1, 52_428_800),
            status_file=Path(
                env.get("WORKER_STATUS_FILE") or REPO_ROOT / "services/worker/.run/worker-status.json"
            ),
        )

    def connection_kwargs(self) -> dict:
        """Tham số psycopg.connect; ném lỗi cấu hình thay vì in chuỗi kết nối."""
        from psycopg.conninfo import conninfo_to_dict

        if not self.database_url:
            name = "TEST_DATABASE_URL" if self.app_env == "test" else "DATABASE_URL"
            raise ProcessingError(WORKER_CONFIG, f"Chưa cấu hình {name}.")
        options = conninfo_to_dict(self.database_url)
        if self.app_env == "live" and options.get("sslmode") != "verify-full":
            raise ProcessingError(WORKER_CONFIG, "Profile live yêu cầu sslmode=verify-full.")
        if options.get("sslmode") == "verify-full":
            cert = Path(self.database_ssl_root_cert or "")
            cert = cert if cert.is_absolute() else REPO_ROOT / cert
            if not self.database_ssl_root_cert or not cert.is_file():
                raise ProcessingError(WORKER_CONFIG, "TLS verify-full yêu cầu DATABASE_SSL_ROOT_CERT hợp lệ.")
            options["sslrootcert"] = str(cert)
        options["connect_timeout"] = "5"
        options["options"] = f"-c timezone=Asia/Ho_Chi_Minh -c search_path={self.database_schema},extensions"
        options["application_name"] = "group10-image-worker"
        return options

    def describe(self) -> dict:
        """Thông tin chẩn đoán đã che bí mật, dùng cho lệnh check và tệp trạng thái."""
        return {
            "appEnv": self.app_env,
            "databaseConfigured": bool(self.database_url),
            "databaseSchema": self.database_schema,
            "storageConfigured": bool(self.supabase_url and self.supabase_service_key),
            "storageBucket": self.storage_bucket,
            "modelServiceUrl": self.model_service_url,
            "modelCheckpoint": self.model_checkpoint,
            "modelName": self.model_name,
            "modelRevisionConfigured": bool(self.model_revision) and not self.model_revision.startswith("<"),
            "leaseSeconds": self.lease_seconds,
            "heartbeatSeconds": self.heartbeat_seconds,
            "maxAttempts": self.max_attempts,
            "retryDelaysSeconds": list(self.retry_delays),
            "ocrLanguages": list(self.ocr_languages),
        }
