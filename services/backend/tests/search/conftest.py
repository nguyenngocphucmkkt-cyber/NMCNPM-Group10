import sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from .sandbox import isolated


@pytest.fixture
def api():
    with isolated() as (app, service), TestClient(app) as http:
        yield http, service
