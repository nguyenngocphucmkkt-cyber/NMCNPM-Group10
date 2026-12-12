"""Fixture thư viện: PostgreSQL trong schema ngẫu nhiên và Storage giả trong bộ nhớ.

DB đọc LIBRARY_TEST_DATABASE_URL hoặc WORKER_TEST_DATABASE_URL; thiếu thì skip.
Helper dùng chung nằm trong helpers.py, không import trực tiếp conftest từ test.
"""

import os

import pytest
from fastapi.testclient import TestClient
from services.backend.tests.library.helpers import TestDb, TestUnitOfWork, build_app, jpeg, png

from api.library.requests_port import LocalUploadRequests, default_upload_requests
from api.library.service import LibraryConfig, LibraryService
from api.library.storage import InMemoryStorageGateway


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
        assert type(requests).__name__ == "CoreUploadRequests", (
            "Không import được api.core.requests"
        )
    return LibraryService(TestUnitOfWork(db), storage, config, requests=requests)


@pytest.fixture
def client(service):
    with TestClient(build_app(service)) as test_client:
        yield test_client


@pytest.fixture
def images():
    return {"jpeg": jpeg, "png": png}
