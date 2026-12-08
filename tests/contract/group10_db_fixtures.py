"""Real PostgreSQL fixtures, isolated in a random schema in TEST_DATABASE_URL."""

import importlib.util
from pathlib import Path
from uuid import uuid4

import psycopg
import pytest
from api.auth.seed import seed_accounts
from api.core.config import Settings
from api.main import create_app
from fastapi.testclient import TestClient
from psycopg import sql
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("group10_migrate", ROOT / "db/migrate.py")
migration = importlib.util.module_from_spec(spec)
spec.loader.exec_module(migration)


@pytest.fixture(scope="session")
def test_settings():
    settings = Settings(
        app_env="test",
        demo_storage_limit_bytes=10485760,
        demo_account_a_password="TestOnlyA2026!",
        demo_account_b_password="TestOnlyB2026!",
        sse_poll_interval_seconds=0.01,
    )
    if settings.test_database_url is None:
        pytest.skip(
            "Cần TEST_DATABASE_URL để chạy integration; không thay bằng SQLite/mock."
        )
    return settings


@pytest.fixture(scope="session")
def isolated_pool(test_settings):
    options = test_settings.connection_kwargs()
    schema_prefix = (test_settings.test_database_schema or "test_group10")[:50]
    schema = schema_prefix + "_" + uuid4().hex[:12]
    with psycopg.connect(**options, autocommit=True) as admin:
        admin.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
    options["options"] = (
        f"-c timezone=Asia/Ho_Chi_Minh -c search_path={schema},extensions"
    )
    pool = ConnectionPool(
        kwargs={**options, "autocommit": True, "row_factory": dict_row},
        min_size=1,
        max_size=6,
        open=False,
        timeout=5,
    )
    try:
        pool.open(wait=True)
        with pool.connection() as conn:
            migration.apply(conn, ROOT / "db/migrations", through="002")
        yield pool
    finally:
        pool.close()
        with psycopg.connect(
            **test_settings.connection_kwargs(), autocommit=True
        ) as admin:
            admin.execute(
                sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema))
            )


@pytest.fixture
def pool(isolated_pool, test_settings):
    with isolated_pool.connection() as conn:
        conn.execute("TRUNCATE storage_plans CASCADE")
        seed_accounts(conn, test_settings)
    return isolated_pool


@pytest.fixture
def client(pool, test_settings):
    # Test nền chỉ dùng 001/002; test ráp toàn bộ module nằm ở tests/contract/test_integration.py.
    app = create_app(test_settings, pool=pool, required_migrations=frozenset({"001", "002"}))
    with TestClient(app) as client:
        yield client


@pytest.fixture
def tokens(client):
    response = client.post(
        "/v1/auth/login",
        json={"email": "demo.a@example.com", "password": "TestOnlyA2026!"},
    )
    assert response.status_code == 200
    return response.json()


@pytest.fixture
def auth_header(tokens):
    return {"Authorization": "Bearer " + tokens["accessToken"]}
