import os

import pytest
from fastapi.testclient import TestClient

from .sandbox import isolated


@pytest.fixture
def api():
    if not os.environ.get("TEST_DATABASE_URL"):
        pytest.skip(
            "Cần TEST_DATABASE_URL trỏ tới PostgreSQL local group10_test cho sandbox tìm kiếm."
        )
    with isolated() as (app, service), TestClient(app) as http:
        yield http, service
