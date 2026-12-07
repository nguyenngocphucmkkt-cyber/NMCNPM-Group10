"""Ghép thử router thư viện vào create_app() của Cương với xác thực phiên thật (bảng sessions).

Chỉ chạy khi api.core/api.main của Cương có trong working tree (sau khi nhánh nền được ghép);
trên dev hiện tại test này skip. Storage vẫn là FAKE.
"""

import hashlib
import secrets
from typing import Annotated
from uuid import uuid4

import pytest

pytestmark = pytest.mark.integration

core_dependencies = pytest.importorskip("api.core.dependencies", reason="Chưa có nền Backend của Cương")


def test_router_mounts_on_core_app_with_session_identity(db, service):
    from fastapi import Depends
    from fastapi.testclient import TestClient
    from psycopg.rows import dict_row
    from psycopg_pool import ConnectionPool

    from api.core.config import Settings
    from api.library.router import LibraryDeps, create_router
    from api.main import create_app

    def current_owner(identity: Annotated[object, Depends(core_dependencies.current_identity)]):
        return identity.owner_id

    pool = ConnectionPool(
        db.url,
        kwargs={
            "autocommit": True,
            "row_factory": dict_row,
            "options": f"-c search_path={db.schema},extensions -c timezone=Asia/Ho_Chi_Minh",
        },
        min_size=0,
        max_size=2,
        open=True,
    )
    owner = db.seed_owner()
    token = secrets.token_urlsafe(32)
    with db.connect() as conn:
        conn.execute(
            """INSERT INTO sessions (session_id, user_id, access_token_hash, access_expires_at, refresh_expires_at)
               VALUES (%s, %s, %s, clock_timestamp() + interval '10 minutes', clock_timestamp() + interval '1 day')""",
            (uuid4(), owner, hashlib.sha256(token.encode()).hexdigest()),
        )
    app = create_app(Settings(app_env="test", test_database_url="postgresql://unused"), pool=pool)
    app.include_router(create_router(LibraryDeps(service=service, current_owner=current_owner)), prefix="/v1")
    try:
        with TestClient(app) as client:
            ok = client.get("/v1/me/quota", headers={"Authorization": f"Bearer {token}"})
            assert ok.status_code == 200 and ok.json()["usedBytes"] == 0
            denied = client.get("/v1/me/quota")
            assert denied.status_code == 401 and denied.json()["code"] == "INVALID_SESSION"
            missing = client.get(f"/v1/photos/{uuid4()}", headers={"Authorization": f"Bearer {token}"})
            assert missing.json() == {
                "code": "PHOTO_NOT_FOUND",
                "message": "Không tìm thấy ảnh có thể truy cập.",
                "retryable": False,
            }
    finally:
        pool.close()
