"""Fixture cho test module thư viện.

- PostgreSQL thật trong schema ngẫu nhiên test_library_<hex> của LIBRARY_TEST_DATABASE_URL
  (hoặc WORKER_TEST_DATABASE_URL). Thiếu biến thì test DB bị skip, không thay bằng SQLite.
- Prerequisite 001/002: file thật trong db/migrations nếu có, hoặc LIBRARY_PREREQ_MIGRATIONS_DIR,
  hoặc bản rút gọn chỉ dùng cho test tại services/worker/tests/fixtures. Sau đó áp dụng 003 thật.
- Storage là InMemoryStorageGateway (FAKE). Danh tính lấy từ header X-Test-Owner bằng
  dependency CHỈ có trong app test này; app thật dùng current_identity của Cương.
"""

from __future__ import annotations

import io
import os
import secrets
import sys
from contextlib import contextmanager
from pathlib import Path
from uuid import UUID, uuid4

import psycopg
import pytest
from fastapi import FastAPI, Header
from fastapi.exceptions import RequestValidationError
from fastapi.testclient import TestClient
from PIL import Image
from psycopg.rows import dict_row
from starlette.exceptions import HTTPException
from starlette.responses import JSONResponse

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "services/backend"))

from api.library.requests_port import LocalUploadRequests, default_upload_requests  # noqa: E402
from api.library.router import LibraryDeps, create_router  # noqa: E402
from api.library.service import LibraryConfig, LibraryService  # noqa: E402
from api.library.storage import InMemoryStorageGateway  # noqa: E402

SUBSET = ROOT / "services/worker/tests/fixtures/prereq_001_002_subset.sql"


def prerequisite_files() -> tuple[list[Path], str]:
    real = sorted((ROOT / "db/migrations").glob("001_*.sql")) + sorted((ROOT / "db/migrations").glob("002_*.sql"))
    if len(real) == 2:
        return real, "working-tree 001/002"
    configured = os.environ.get("LIBRARY_PREREQ_MIGRATIONS_DIR")
    if configured:
        files = sorted(Path(configured).glob("001_*.sql")) + sorted(Path(configured).glob("002_*.sql"))
        if len(files) == 2:
            return files, "LIBRARY_PREREQ_MIGRATIONS_DIR"
    return [SUBSET], "fixture subset (chỉ cho test)"


class TestDb:
    __test__ = False

    def __init__(self, url: str):
        self.url = url
        self.schema = "test_library_" + secrets.token_hex(6)
        self.source = ""

    def setup(self):
        files, self.source = prerequisite_files()
        with psycopg.connect(self.url, autocommit=True) as conn:
            conn.execute(f"CREATE SCHEMA {self.schema}")
            conn.execute(f"SET search_path = {self.schema}, extensions")
            for path in [*files, ROOT / "db/migrations/003_library.sql"]:
                conn.execute(path.read_text(encoding="utf-8"))

    def teardown(self):
        with psycopg.connect(self.url, autocommit=True) as conn:
            conn.execute(f"DROP SCHEMA IF EXISTS {self.schema} CASCADE")

    @contextmanager
    def connect(self):
        with psycopg.connect(
            self.url,
            row_factory=dict_row,
            options=f"-c search_path={self.schema},extensions -c timezone=Asia/Ho_Chi_Minh",
        ) as conn:
            yield conn

    def seed_owner(self, limit_bytes: int = 10 * 1024 * 1024) -> UUID:
        owner, plan = uuid4(), uuid4()
        with self.connect() as conn:
            conn.execute("INSERT INTO storage_plans VALUES (%s, %s, %s)", (plan, f"plan-{plan}", limit_bytes))
            conn.execute(
                "INSERT INTO users (user_id, email, display_name, plan_id) VALUES (%s, %s, 'Test', %s)",
                (owner, f"{owner.hex[:12]}@example.test", plan),
            )
        return owner

    def one(self, sql, params=()):
        with self.connect() as conn:
            return conn.execute(sql, params).fetchone()

    def all(self, sql, params=()):
        with self.connect() as conn:
            return conn.execute(sql, params).fetchall()


class TestUnitOfWork:
    """Cùng giao diện PostgresUnitOfWork của Cương, nhưng mở connection riêng cho mỗi giao dịch."""

    __test__ = False

    def __init__(self, db: TestDb):
        self.db = db

    @contextmanager
    def transaction(self, *, read_only=False):
        with self.db.connect() as conn, conn.transaction():
            if read_only:
                conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            yield conn


@pytest.fixture(scope="session")
def db():
    url = os.environ.get("LIBRARY_TEST_DATABASE_URL") or os.environ.get("WORKER_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Chưa cấu hình LIBRARY_TEST_DATABASE_URL (PostgreSQL test riêng).")
    database = TestDb(url)
    database.setup()
    print("prerequisite:", database.source)
    yield database
    database.teardown()


@pytest.fixture
def storage():
    return InMemoryStorageGateway()


@pytest.fixture
def service(db, storage):
    config = LibraryConfig(upload_max_file_bytes=4 * 1024 * 1024, signed_url_ttl_seconds=600)
    # LIBRARY_TEST_USE_CORE_REQUESTS=1: dùng api.core.requests của Cương (khi đã ghép nền) thay bản local.
    use_core = os.environ.get("LIBRARY_TEST_USE_CORE_REQUESTS") == "1"
    requests = default_upload_requests() if use_core else LocalUploadRequests()
    if use_core:
        assert type(requests).__name__ == "CoreUploadRequests", "Không import được api.core.requests"
    return LibraryService(TestUnitOfWork(db), storage, config, requests=requests)


def fake_owner(x_test_owner: str = Header()) -> UUID:
    """CHỈ DÙNG TRONG TEST: danh tính giả lấy từ header, không có trong app thật."""
    return UUID(x_test_owner)


def build_app(service: LibraryService, *, run_cleanup: bool = False) -> FastAPI:
    app = FastAPI()

    @app.exception_handler(HTTPException)
    async def http_error(request, exc):  # Cùng hành vi handler trong api/main.py của Cương.
        if isinstance(exc.detail, dict) and {"code", "message", "retryable"} <= set(exc.detail):
            return JSONResponse(exc.detail, status_code=exc.status_code)
        return JSONResponse({"code": "HTTP_ERROR", "message": "x", "retryable": False}, status_code=exc.status_code)

    @app.exception_handler(RequestValidationError)
    async def validation(request, exc):
        return JSONResponse({"code": "INVALID_INPUT", "message": "x", "retryable": False}, status_code=422)

    app.include_router(
        create_router(LibraryDeps(service=service, current_owner=fake_owner, run_cleanup=run_cleanup)), prefix="/v1"
    )
    return app


@pytest.fixture
def client(service):
    with TestClient(build_app(service)) as test_client:
        yield test_client


def jpeg(size=(40, 30), color="red", quality=90) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", size, color).save(buffer, "JPEG", quality=quality)
    return buffer.getvalue()


def png(size=(20, 20)) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", size, "blue").save(buffer, "PNG")
    return buffer.getvalue()


@pytest.fixture
def images():
    return {"jpeg": jpeg, "png": png}
