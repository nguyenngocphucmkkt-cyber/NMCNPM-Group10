from fastapi import HTTPException
from fastapi.testclient import TestClient

from api.core.config import Settings
from api.main import create_app


def test_shared_error_body_and_retry_after_survive_framework_exception():
    app = create_app(Settings(_env_file=None), pool=object())
    body = {"code": "RATE_LIMITED", "message": "Vui lòng chờ.", "retryable": True}

    @app.get("/_test/limited")
    def limited():
        raise HTTPException(429, detail=body, headers={"Retry-After": "10"})

    with TestClient(app) as client:
        response = client.get("/_test/limited")
    assert response.status_code == 429
    assert response.json() == body
    assert response.headers["retry-after"] == "10"
