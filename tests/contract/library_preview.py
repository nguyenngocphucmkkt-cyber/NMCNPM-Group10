"""Executed only in the temporary library snapshot by check_library_integration.py."""

from io import BytesIO
from pathlib import Path
from typing import Annotated
from uuid import UUID, uuid4

import pytest
from api.core.dependencies import current_identity
from api.core.uow import PostgresUnitOfWork
from api.library.router import LibraryDeps, create_router
from api.library.service import LibraryConfig, LibraryService
from api.library.storage import InMemoryStorageGateway
from api.main import create_app
from fastapi import Depends
from fastapi.testclient import TestClient
from group10_db_fixtures import migration
from PIL import Image

pytestmark = pytest.mark.integration
OWNER_A = UUID("00000000-0000-4000-8000-000000000101")
OWNER_B = UUID("00000000-0000-4000-8000-000000000102")


def test_library_wiring_with_real_sessions_and_db(pool, test_settings):
    import api.library

    snapshot_root = Path(api.library.__file__).resolve().parents[4]
    with pool.connection() as conn:
        migration.apply(conn, snapshot_root / "db/migrations", through="003")

    def current_owner(identity: Annotated[object, Depends(current_identity)]):
        return identity.owner_id

    storage = InMemoryStorageGateway()
    service = LibraryService(PostgresUnitOfWork(pool), storage, LibraryConfig())
    router = create_router(LibraryDeps(service, current_owner, run_cleanup=False))
    app = create_app(test_settings, pool=pool, routers=(router,))
    image = BytesIO()
    Image.new("RGB", (8, 8), (40, 80, 120)).save(image, format="PNG")
    content = image.getvalue()

    with TestClient(app) as client:
        headers = []
        for account, password in [("a", "TestOnlyA2026!"), ("b", "TestOnlyB2026!")]:
            response = client.post(
                "/v1/auth/login",
                json={"email": f"demo.{account}@example.com", "password": password},
            )
            assert response.status_code == 200
            headers.append(
                {"Authorization": "Bearer " + response.json()["accessToken"]}
            )
        assert client.get("/v1/me/quota").status_code == 401
        quota = client.get("/v1/me/quota", headers=headers[0])
        assert quota.status_code == 200 and quota.json()["usedBytes"] == 0

        request_id = str(uuid4())
        items = [
            {"itemId": str(uuid4()), "name": "same.png", "sizeBytes": len(content)}
            for _ in range(2)
        ]
        body = {"requestId": request_id, "items": items}
        first = client.post("/v1/uploads", json=body, headers=headers[0])
        second = client.post("/v1/uploads", json=body, headers=headers[0])
        assert first.status_code == second.status_code == 200
        assert first.json() == second.json()
        changed = {
            "requestId": request_id,
            "items": [{**items[0], "name": "changed.png"}],
        }
        assert (
            client.post("/v1/uploads", json=changed, headers=headers[0]).status_code
            == 409
        )

        for item in items:
            result = client.put(
                f"/v1/uploads/{request_id}/items/{item['itemId']}",
                content=content,
                headers={**headers[0], "Content-Type": "image/png"},
            )
            assert result.status_code == 200
        photos = client.get("/v1/photos", headers=headers[0]).json()["items"]
        assert {photo["name"] for photo in photos} == {"same.png", "same (1).png"}
        assert len(photos) == 2
        assert client.get("/v1/photos", headers=headers[1]).json()["items"] == []
        for photo in photos:
            assert (
                client.get(
                    f"/v1/photos/{photo['photoId']}", headers=headers[1]
                ).status_code
                == 404
            )
        quota = client.get("/v1/me/quota", headers=headers[0]).json()
        assert quota["usedBytes"] == 2 * len(content)
        state = client.get(f"/v1/requests/{request_id}", headers=headers[0])
        assert state.status_code == 200 and state.json()["status"] == "SUCCEEDED"
        assert (
            client.get(f"/v1/requests/{request_id}", headers=headers[1]).status_code
            == 404
        )
        with pool.connection() as conn:
            assert (
                conn.execute(
                    "SELECT count(*) AS n FROM photos WHERE owner_id=%s", (OWNER_A,)
                ).fetchone()["n"]
                == 2
            )
            assert (
                conn.execute(
                    "SELECT used_bytes FROM users WHERE user_id=%s", (OWNER_B,)
                ).fetchone()["used_bytes"]
                == 0
            )
