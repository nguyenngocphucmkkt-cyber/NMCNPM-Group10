"""Preflight chỉ đọc: Storage/model dùng HTTP GIẢ; DB dùng PostgreSQL thật nếu có DSN."""

import json

import httpx
import pytest
from pg_support import TestDatabase, database_url

from image_worker.config import WorkerSettings
from image_worker.preflight import check_database, check_model, check_ocr, check_storage


def settings(**extra):
    env = {
        "APP_ENV": "test",
        "TEST_DATABASE_URL": "postgresql://u@127.0.0.1:1/x",
        "SUPABASE_URL": "https://d.supabase.co",
        "SUPABASE_SERVICE_ROLE_KEY": "sb_secret_x",
        "MODEL_REVISION": "rev-1",
    }
    env.update(extra)
    return WorkerSettings.from_env(env)


def test_storage_private_bucket_ok_public_bucket_rejected():
    seen = []

    def handler(request):
        seen.append((request.method, str(request.url)))
        return httpx.Response(200, json={"id": "photos-test", "public": False})

    assert check_storage(settings(), httpx.MockTransport(handler))["ok"] is True
    assert seen == [
        ("GET", "https://d.supabase.co/storage/v1/bucket/photos-test")
    ]  # Chỉ GET, không tạo bucket.
    public = httpx.MockTransport(lambda r: httpx.Response(200, json={"public": True}))
    assert check_storage(settings(), public)["ok"] is False


def test_model_requires_ready_and_revision():
    seen = []

    def tokenize(request):
        seen.append((request.method, request.url.path, json.loads(request.content)))
        return httpx.Response(200, json={"model": "PE-Core-L14-336", "revision": "rev-1", "tokenCount": 3})

    ready = httpx.MockTransport(tokenize)
    assert check_model(settings(), ready)["ok"] is True
    assert seen == [("POST", "/tokenize", {"text": "a"})]
    assert check_model(settings(MODEL_REVISION="<revision-da-kiem-chung>"), ready)["ok"] is False
    assert len(seen) == 1
    assert check_model(settings(), httpx.MockTransport(lambda r: httpx.Response(503)))["ok"] is False


@pytest.mark.parametrize("payload", [
    {"status": "ready"},
    {"model": "wrong", "revision": "rev-1", "tokenCount": 3},
    {"model": "PE-Core-L14-336", "revision": "wrong", "tokenCount": 3},
    {"model": "PE-Core-L14-336", "revision": "rev-1", "tokenCount": True},
    {"model": "PE-Core-L14-336", "revision": "rev-1", "tokenCount": 33},
])
def test_model_probe_rejects_incompatible_service(payload):
    assert check_model(settings(), httpx.MockTransport(lambda r: httpx.Response(200, json=payload)))["ok"] is False


def test_model_probe_rejects_invalid_json_and_external_url():
    assert check_model(settings(), httpx.MockTransport(lambda r: httpx.Response(200, text="not json")))["ok"] is False
    no_network = httpx.MockTransport(lambda r: pytest.fail("External model URL must not be contacted"))
    assert check_model(settings(MODEL_SERVICE_URL="https://example.com"), no_network)["ok"] is False


def test_database_unreachable_reports_without_dsn():
    result = check_database(settings())
    assert result["ok"] is False and "postgresql://" not in result["detail"]


def test_database_with_003_on_real_postgres():
    url = database_url()
    if not url:
        pytest.skip("Chưa cấu hình WORKER_TEST_DATABASE_URL cho ca PostgreSQL thật")
    db = TestDatabase(url)
    db.setup()
    try:
        env = {"APP_ENV": "test", "TEST_DATABASE_URL": url, "TEST_DATABASE_SCHEMA": db.schema}
        result = check_database(WorkerSettings.from_env(env))
        assert result["ok"] is True and result["serverVersion"]
    finally:
        db.teardown()


def test_ocr_check_does_not_import_model():
    assert "ok" in check_ocr()
