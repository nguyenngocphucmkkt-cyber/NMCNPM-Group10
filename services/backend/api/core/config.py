import os
import re
from pathlib import Path
from typing import Literal
from uuid import UUID

from psycopg.conninfo import conninfo_to_dict
from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[4]


def _database_target(options: dict) -> tuple[str, str, str]:
    return (
        options.get("host", "").lower().rstrip("."),
        options.get("port") or "5432",
        options.get("dbname") or "",
    )


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=REPO_ROOT / ".env",
        env_file_encoding="utf-8",
        env_ignore_empty=True,
        extra="ignore",
        hide_input_in_errors=True,
    )

    app_env: Literal["test", "live"] = "test"
    api_host: str = "127.0.0.1"
    api_port: int = Field(default=8000, ge=1, le=65535)
    log_level: str = "INFO"
    database_url: SecretStr | None = None
    test_database_url: SecretStr | None = None
    test_database_schema: str | None = None
    database_ssl_root_cert: Path | None = None
    sse_poll_interval_seconds: float = Field(default=1, gt=0, le=30)
    sse_heartbeat_seconds: float = Field(default=15, gt=0, le=60)
    demo_storage_limit_bytes: int | None = Field(default=None, gt=0)
    demo_account_a_password: SecretStr | None = None
    demo_account_b_password: SecretStr | None = None
    resend_api_key: SecretStr | None = None
    email_from: str | None = None
    email_code_secret: SecretStr | None = None
    google_oauth_client_ids: str = ""
    auth_login_rate_limit: int = Field(default=10, ge=1, le=1000)
    auth_login_rate_window_seconds: int = Field(default=60, ge=1, le=3600)
    registration_plan_id: UUID = UUID("00000000-0000-4000-8000-000000000201")
    supabase_url: str | None = None
    supabase_service_role_key: SecretStr | None = None
    storage_bucket: str = "photos"
    test_storage_bucket: str = "photos-test"
    upload_max_file_bytes: int = Field(default=20 * 1024 * 1024, gt=0)
    signed_url_ttl_seconds: int = Field(default=600, gt=0)
    worker_max_image_pixels: int = Field(default=64_000_000, gt=0)
    model_service_url: str = "http://127.0.0.1:8002"
    model_revision: str = "bafb0f76541d399057e980a25947f67acec76575"
    model_timeout_seconds: float = Field(default=30, gt=0)
    openai_api_key: SecretStr | None = None
    llm_model: str = "gpt-6-luna"
    translation_model: str = "gpt-6-luna"
    llm_reasoning_effort: str = "none"
    translation_reasoning_effort: str = "none"
    llm_timeout_seconds: float = Field(default=30, gt=0)
    llm_input_token_budget: int = Field(default=12000, ge=1000)
    llm_max_output_tokens: int = Field(default=4096, ge=256, le=16384)
    agent_context_max_tokens: int = Field(default=4000, ge=1, le=4000)
    agent_context_max_messages: int = Field(default=10, ge=0, le=10)

    @model_validator(mode="after")
    def select_profile_bucket(self):
        if self.app_env == "test":
            if (
                not self.test_storage_bucket.strip()
                or self.test_storage_bucket == self.storage_bucket
            ):
                raise ValueError("Bucket test phải có tên riêng, khác bucket demo/live.")
            self.storage_bucket = self.test_storage_bucket
        return self

    def connection_kwargs(self) -> dict:
        configured = self.test_database_url if self.app_env == "test" else self.database_url
        if configured is None:
            name = "TEST_DATABASE_URL" if self.app_env == "test" else "DATABASE_URL"
            raise ValueError(f"Chưa cấu hình {name}.")
        options = conninfo_to_dict(configured.get_secret_value())
        if self.app_env == "test" and self.database_url:
            live = conninfo_to_dict(self.database_url.get_secret_value())
            if (
                _database_target(options) == _database_target(live)
                and not self.test_database_schema
            ):
                raise ValueError("DB test phải tách khỏi DB demo/live.")
        schema = "public"
        if self.app_env == "test" and self.test_database_schema:
            if not re.fullmatch(r"test_[a-z0-9_]{1,58}", self.test_database_schema):
                raise ValueError(
                    "TEST_DATABASE_SCHEMA phải bắt đầu bằng test_ và là tên schema hợp lệ."
                )
            schema = self.test_database_schema
        if self.app_env == "live":
            if options.get("sslmode") != "verify-full":
                raise ValueError(
                    "Profile live yêu cầu sslmode=verify-full và DATABASE_SSL_ROOT_CERT."
                )
        if options.get("sslmode") == "verify-full":
            if not self.database_ssl_root_cert:
                raise ValueError("TLS verify-full yêu cầu DATABASE_SSL_ROOT_CERT.")
            cert = self.database_ssl_root_cert
            cert = cert if cert.is_absolute() else REPO_ROOT / cert
            if not cert.is_file():
                raise ValueError("Không tìm thấy DATABASE_SSL_ROOT_CERT.")
            options["sslrootcert"] = str(cert)
        options["connect_timeout"] = "5"
        options["options"] = f"-c timezone=Asia/Ho_Chi_Minh -c search_path={schema},extensions"
        return options


DEFAULT_SEARCH_MIN_COSINE = 0.16


class SearchRuntimeSettings(BaseSettings):
    """Cấu hình cho các module tìm kiếm còn đọc os.getenv; nạp một lần khi dựng app mặc định."""

    model_config = Settings.model_config

    search_max_query_tokens: int = Field(default=32, ge=1, le=32)
    search_rrf_k: int = Field(default=60, gt=0)
    search_min_cosine: float = Field(default=DEFAULT_SEARCH_MIN_COSINE, ge=-1, le=1, allow_inf_nan=False)
    search_max_results: int = Field(default=100, ge=1, le=100)
    search_page_size: int = Field(default=30, ge=1, le=30)
    search_history_limit: int = Field(default=10, ge=1, le=10)
    request_rate_limit_per_minute: int = Field(default=10, gt=0)
    request_max_running: int = Field(default=1, ge=1, le=1)


def load_settings(*, env_file: Path | None = None) -> Settings:
    """Ưu tiên biến môi trường, rồi .env, rồi mặc định; chỉ đồng bộ cấu hình tìm kiếm công khai."""
    env_file = REPO_ROOT / ".env" if env_file is None else env_file
    settings = Settings(_env_file=env_file)
    runtime = SearchRuntimeSettings(_env_file=env_file)
    # Các consumer hiện dùng môi trường của tiến trình. Không xuất mật khẩu, token hoặc DSN.
    os.environ.update({name.upper(): str(value) for name, value in runtime.model_dump().items()})
    return settings
