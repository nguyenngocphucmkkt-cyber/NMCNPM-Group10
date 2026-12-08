"""Opt-in test in a temporary snapshot: real auth/DB/library and Supabase Storage."""

import hashlib
import json
import os
from io import BytesIO
from pathlib import Path
from typing import Annotated
from urllib.parse import quote
from uuid import uuid4

import httpx
import pytest
from api.core.dependencies import current_identity
from api.core.uow import PostgresUnitOfWork
from api.library.router import LibraryDeps, create_router
from api.library.service import LibraryConfig, LibraryService
from api.library.storage import SupabaseStorageGateway
from api.main import create_app
from fastapi import Depends
from fastapi.testclient import TestClient
from group10_db_fixtures import migration
from PIL import Image

pytestmark = pytest.mark.integration


def test_upload_download_replay_and_owner_with_real_storage(pool, test_settings):
    import api.library

    assert os.environ.get("LIBRARY_LIVE_STORAGE") == "1"
    bucket = test_settings.storage_bucket
    assert bucket != os.environ.get("STORAGE_BUCKET", "photos")
    url = test_settings.supabase_url
    key = test_settings.supabase_service_role_key.get_secret_value()
    snapshot = Path(api.library.__file__).resolve().parents[4]
    with pool.connection() as conn:
        migration.apply(conn, snapshot / "db/migrations", through="003")
        schema = conn.execute("SELECT current_schema() AS name").fetchone()["name"]

    keys = set()
    evidence = {
        "bucket": bucket,
        "schema": schema,
        "checks": [],
        "objectsRemoved": False,
    }

    def check(name, passed):
        evidence["checks"].append({"id": name, "passed": bool(passed)})
        assert passed, name

    class TrackedStorage(SupabaseStorageGateway):
        def put(self, object_key, data, content_type):
            # Record before the network call so cleanup also covers partial writes.
            keys.add(object_key)
            return super().put(object_key, data, content_type)

    def current_owner(identity: Annotated[object, Depends(current_identity)]):
        return identity.owner_id

    storage_client = httpx.Client(timeout=60)
    storage = TrackedStorage(url, key, bucket, client=storage_client)
    service = LibraryService(PostgresUnitOfWork(pool), storage, LibraryConfig())
    app = create_app(
        test_settings,
        pool=pool,
        routers=(
            create_router(LibraryDeps(service, current_owner, run_cleanup=False)),
        ),
    )
    contents = []
    for color in [(40, 80, 120), (160, 120, 80)]:
        buffer = BytesIO()
        Image.new("RGB", (8, 8), color).save(buffer, "PNG")
        contents.append(buffer.getvalue())
    try:
        with TestClient(app) as client, httpx.Client(timeout=30) as download:
            auth = []
            for account, password in [("a", "TestOnlyA2026!"), ("b", "TestOnlyB2026!")]:
                response = client.post(
                    "/v1/auth/login",
                    json={"email": f"demo.{account}@example.com", "password": password},
                )
                check("login." + account, response.status_code == 200)
                auth.append(
                    {"Authorization": "Bearer " + response.json()["accessToken"]}
                )
            request_id = str(uuid4())
            items = [
                {"itemId": str(uuid4()), "name": "same.png", "sizeBytes": len(content)}
                for content in contents
            ]
            body = {"requestId": request_id, "items": items}
            first = client.post("/v1/uploads", json=body, headers=auth[0])
            check("reserve", first.status_code == 200)
            again = client.post("/v1/uploads", json=body, headers=auth[0])
            check(
                "reserve.replay",
                again.status_code == 200 and again.json() == first.json(),
            )
            changed = {
                "requestId": request_id,
                "items": [{**items[0], "name": "other.png"}],
            }
            check(
                "reserve.conflict",
                client.post("/v1/uploads", json=changed, headers=auth[0]).status_code
                == 409,
            )
            quota = client.get("/v1/me/quota", headers=auth[0]).json()
            check(
                "quota.reserved",
                quota["usedBytes"] == 0
                and quota["reservedBytes"] == sum(map(len, contents)),
            )
            for index, (item, content) in enumerate(zip(items, contents, strict=True)):
                path = f"/v1/uploads/{request_id}/items/{item['itemId']}"
                response = client.put(
                    path,
                    content=content,
                    headers={**auth[0], "Content-Type": "image/png"},
                )
                check(f"upload.{index}", response.status_code == 200)
                replay = client.put(
                    path,
                    content=content,
                    headers={**auth[0], "Content-Type": "image/png"},
                )
                check(
                    f"upload.replay.{index}",
                    replay.status_code == 200 and replay.json() == response.json(),
                )
            photos = client.get("/v1/photos", headers=auth[0]).json()["items"]
            check(
                "names.duplicates",
                {p["name"] for p in photos} == {"same.png", "same (1).png"}
                and len(photos) == 2,
            )
            by_name = {p["name"]: p for p in photos}
            for index, name in enumerate(["same.png", "same (1).png"]):
                photo_id = by_name[name]["photoId"]
                check(
                    f"owner.photo.{index}",
                    client.get(f"/v1/photos/{photo_id}", headers=auth[1]).status_code
                    == 404,
                )
                check(
                    f"owner.url.{index}",
                    client.get(
                        f"/v1/photos/{photo_id}/url", headers=auth[1]
                    ).status_code
                    == 404,
                )
                check(
                    f"anonymous.url.{index}",
                    client.get(f"/v1/photos/{photo_id}/url").status_code == 401,
                )
                for variant in ["original", "thumbnail"]:
                    response = client.get(
                        f"/v1/photos/{photo_id}/url",
                        params={"variant": variant},
                        headers=auth[0],
                    )
                    check(f"signed.{variant}.{index}", response.status_code == 200)
                    signed = response.json()["url"]
                    check(
                        f"signed.origin.{variant}.{index}",
                        signed.startswith(url.rstrip("/") + "/storage/v1/"),
                    )
                    downloaded = download.get(signed)
                    check(f"download.{variant}.{index}", downloaded.status_code == 200)
                    if variant == "original":
                        check(
                            f"bytes.original.{index}",
                            downloaded.content == contents[index],
                        )
                    else:
                        with Image.open(BytesIO(downloaded.content)) as image:
                            check(f"thumbnail.jpeg.{index}", image.format == "JPEG")
            quota = client.get("/v1/me/quota", headers=auth[0]).json()
            check(
                "quota.final",
                quota["usedBytes"] == sum(map(len, contents))
                and quota["reservedBytes"] == 0,
            )
            check(
                "owner.library",
                client.get("/v1/photos", headers=auth[1]).json()["items"] == [],
            )
            check(
                "owner.request",
                client.get(f"/v1/requests/{request_id}", headers=auth[1]).status_code
                == 404,
            )
            state = client.get(f"/v1/requests/{request_id}", headers=auth[0])
            check(
                "request.finished",
                state.status_code == 200 and state.json()["status"] == "SUCCEEDED",
            )
            with pool.connection() as conn:
                check(
                    "db.photos",
                    conn.execute("SELECT count(*) AS n FROM photos").fetchone()["n"]
                    == 2,
                )
                check(
                    "db.jobs",
                    conn.execute(
                        "SELECT count(*) AS n FROM image_jobs WHERE status='PENDING'"
                    ).fetchone()["n"]
                    == 6,
                )
            check("storage.object_count", len(keys) == 4)
            for index, object_key in enumerate(sorted(keys)):
                public = download.get(
                    url.rstrip("/")
                    + "/storage/v1/object/public/"
                    + quote(bucket, safe="")
                    + "/"
                    + quote(object_key, safe="/")
                )
                check(
                    f"storage.private.{index}",
                    public.status_code in {400, 401, 403, 404},
                )
            evidence["originalBytes"] = list(map(len, contents))
            evidence["originalSha256"] = [
                hashlib.sha256(data).hexdigest() for data in contents
            ]
    finally:
        removed = []
        auth_headers = {"apikey": key}
        if not key.startswith("sb_secret_"):
            auth_headers["Authorization"] = "Bearer " + key
        try:
            for object_key in sorted(keys):
                deleted = storage.delete(object_key)
                response = storage_client.get(
                    url.rstrip("/")
                    + "/storage/v1/object/authenticated/"
                    + quote(bucket, safe="")
                    + "/"
                    + quote(object_key, safe="/"),
                    headers=auth_headers,
                )
                removed.append(deleted and response.status_code in {400, 404})
            evidence["objectCount"] = len(keys)
            evidence["objectsRemoved"] = all(removed)
        finally:
            storage_client.close()
            Path(os.environ["LIBRARY_STORAGE_EVIDENCE_PATH"]).write_text(
                json.dumps(evidence, indent=2) + "\n"
            )
        assert evidence["objectsRemoved"], (
            "Storage test objects could not all be removed"
        )
