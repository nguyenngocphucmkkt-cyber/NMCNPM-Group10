"""Opt-in real HTTP/DB/Storage checks for the integrated app, using disposable test data."""

import argparse
import hashlib
import importlib.util
import json
import secrets
import socket
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from io import BytesIO
from pathlib import Path
from urllib.parse import quote
from uuid import uuid4
from zoneinfo import ZoneInfo

import httpx
import psycopg
import uvicorn
from PIL import Image
from psycopg import sql
from psycopg.rows import dict_row

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "services/backend"))

from api.auth.seed import seed_accounts
from api.core.config import Settings
from api.library.storage import SupabaseStorageGateway
from api.main import REQUIRED_MIGRATIONS, create_app

spec = importlib.util.spec_from_file_location("storage_migrate", ROOT / "db/migrate.py")
migration = importlib.util.module_from_spec(spec)
spec.loader.exec_module(migration)


def run(output: Path) -> dict:
    schema = "test_integrated_storage_" + uuid4().hex[:16]
    passwords = ["StorageAa1" + secrets.token_urlsafe(24) for _ in range(2)]
    settings = Settings(
        app_env="test",
        test_database_schema=schema,
        demo_storage_limit_bytes=104857600,
        demo_account_a_password=passwords[0],
        demo_account_b_password=passwords[1],
    )
    if not settings.supabase_url or not settings.supabase_service_role_key:
        raise ValueError("Configure Storage URL/server key in local .env first.")
    options = settings.connection_kwargs()
    if options.get("sslmode") != "verify-full":
        raise ValueError("Real Supabase acceptance requires TLS verify-full.")
    bucket = settings.storage_bucket
    if bucket == Settings(app_env="live").storage_bucket:
        raise ValueError("Test bucket must differ from the demo bucket.")
    url = settings.supabase_url.rstrip("/")
    key = settings.supabase_service_role_key.get_secret_value()
    server_headers = {"apikey": key}
    if not key.startswith("sb_secret_"):
        server_headers["Authorization"] = "Bearer " + key
    report = {
        "recordedAt": datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).isoformat(),
        "baseCommit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "workingTreeDirty": bool(
            subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT)
        ),
        "runnerSha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "scope": "default integrated routers; real Uvicorn/HTTP/PostgreSQL/Supabase Storage; no Android/worker/model/LLM acceptance",
        "bucket": bucket,
        "schema": schema,
        "quotaBytes": settings.demo_storage_limit_bytes,
        "checks": [],
        "objectsRemoved": False,
        "schemaRemoved": False,
        "sourceSha256": {
            name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
            for name in (
                "services/backend/api/main.py",
                "services/backend/api/composition.py",
                "services/backend/api/library/service.py",
                "services/backend/api/library/storage.py",
            )
        },
    }
    sensitive = [*passwords, key]
    created = False
    server = thread = listener = None

    def check(name, passed, actual=None):
        report["checks"].append({"id": name, "passed": bool(passed), "actual": actual})
        if not passed:
            raise AssertionError(name)

    def quota(client, auth):
        response = client.get("/v1/me/quota", headers=auth)
        check("quota.read", response.status_code == 200, response.status_code)
        return response.json()

    def upload_path(request_id, item):
        return f"/v1/uploads/{request_id}/items/{item['itemId']}"

    try:
        response = httpx.get(
            url + "/storage/v1/bucket/" + quote(bucket, safe=""),
            headers=server_headers,
            timeout=15,
        )
        check(
            "storage.bucket_access", response.status_code == 200, response.status_code
        )
        info = response.json()
        check("storage.private_bucket", info.get("public") is False)
        check(
            "storage.file_limit",
            info.get("file_size_limit") == settings.upload_max_file_bytes,
            info.get("file_size_limit"),
        )
        check(
            "storage.mime_types",
            {"image/jpeg", "image/png"}.issubset(info.get("allowed_mime_types") or []),
        )

        with psycopg.connect(**options, autocommit=True, row_factory=dict_row) as conn:
            conn.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
            created = True
            report["appliedMigrations"] = migration.apply(
                conn, ROOT / "db/migrations", through="007"
            )
            check(
                "database.migrations",
                set(report["appliedMigrations"]) == REQUIRED_MIGRATIONS,
            )
            seed_accounts(conn, settings)
            tls = conn.execute(
                "SELECT ssl, version FROM pg_stat_ssl WHERE pid=pg_backend_pid()"
            ).fetchone()
            check("database.tls", tls["ssl"], tls["version"])

        listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        listener.bind(("127.0.0.1", 0))
        listener.listen(128)
        base_url = f"http://127.0.0.1:{listener.getsockname()[1]}"
        server = uvicorn.Server(
            uvicorn.Config(
                create_app(settings),
                log_config=None,
                access_log=False,
                log_level="error",
            )
        )
        thread = threading.Thread(
            target=server.run, kwargs={"sockets": [listener]}, daemon=True
        )
        thread.start()
        deadline = time.monotonic() + 20
        while not server.started and thread.is_alive() and time.monotonic() < deadline:
            time.sleep(0.05)
        check("http.started", server.started)

        samples = []
        for name, format_, color in [
            ("same.jpg", "JPEG", (30, 70, 110)),
            ("same.jpg", "JPEG", (170, 130, 90)),
            ("other.jpeg", "JPEG", (90, 50, 20)),
            ("other.png", "PNG", (60, 120, 180)),
        ]:
            buffer = BytesIO()
            Image.new("RGB", (8, 8), color).save(buffer, format_)
            samples.append(
                (
                    name,
                    buffer.getvalue(),
                    "image/png" if format_ == "PNG" else "image/jpeg",
                )
            )
        total = sum(len(data) for _, data, _ in samples)
        report["images"] = [
            {
                "name": name,
                "sizeBytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
            }
            for name, data, _ in samples
        ]

        with (
            httpx.Client(base_url=base_url, timeout=90) as client,
            httpx.Client(timeout=30) as download,
        ):
            response = client.get("/health/ready")
            check("http.ready", response.status_code == 200, response.status_code)
            auth = []
            for index, password in enumerate(passwords):
                response = client.post(
                    "/v1/auth/login",
                    json={
                        "email": f"demo.{'ab'[index]}@example.com",
                        "password": password,
                    },
                )
                check(
                    f"login.{index}", response.status_code == 200, response.status_code
                )
                tokens = response.json()
                sensitive.extend(tokens[n] for n in ("accessToken", "refreshToken"))
                auth.append({"Authorization": "Bearer " + tokens["accessToken"]})
            check("anonymous.quota", client.get("/v1/me/quota").status_code == 401)
            request_id = str(uuid4())
            items = [
                {"itemId": str(uuid4()), "name": name, "sizeBytes": len(data)}
                for name, data, _ in samples
            ]
            body = {"requestId": request_id, "items": items}
            check(
                "anonymous.reserve",
                client.post("/v1/uploads", json=body).status_code == 401,
            )
            first = client.post("/v1/uploads", json=body, headers=auth[0])
            check("reserve.created", first.status_code == 200, first.status_code)
            repeated = client.post("/v1/uploads", json=body, headers=auth[0])
            check(
                "reserve.replay",
                repeated.status_code == 200 and repeated.json() == first.json(),
            )
            changed = {
                "requestId": request_id,
                "items": [{**items[0], "name": "changed.jpg"}],
            }
            check(
                "reserve.conflict",
                client.post("/v1/uploads", json=changed, headers=auth[0]).status_code
                == 409,
            )
            usage = quota(client, auth[0])
            check(
                "quota.reserved",
                usage["usedBytes"] == 0 and usage["reservedBytes"] == total,
                usage,
            )
            check(
                "owner.upload",
                client.put(
                    upload_path(request_id, items[0]),
                    content=samples[0][1],
                    headers={**auth[1], "Content-Type": "image/jpeg"},
                ).status_code
                == 404,
            )
            for index, (item, (_, data, mime)) in enumerate(
                zip(items, samples, strict=True)
            ):
                response = client.put(
                    upload_path(request_id, item),
                    content=data,
                    headers={**auth[0], "Content-Type": mime},
                )
                check(
                    f"upload.{index}", response.status_code == 200, response.status_code
                )
                repeated = client.put(
                    upload_path(request_id, item),
                    content=data,
                    headers={**auth[0], "Content-Type": mime},
                )
                check(
                    f"upload.replay.{index}",
                    repeated.status_code == 200 and repeated.json() == response.json(),
                )
            check(
                "upload.changed_bytes",
                client.put(
                    upload_path(request_id, items[0]),
                    content=samples[1][1],
                    headers={**auth[0], "Content-Type": "image/jpeg"},
                ).status_code
                == 409,
            )
            usage = quota(client, auth[0])
            check(
                "quota.stored",
                usage["usedBytes"] == total and usage["reservedBytes"] == 0,
                usage,
            )
            photos = client.get("/v1/photos", headers=auth[0]).json()["items"]
            names = ["same.jpg", "same (1).jpg", "other.jpeg", "other.png"]
            check(
                "photos.names",
                len(photos) == 4 and {p["name"] for p in photos} == set(names),
            )
            by_name = {p["name"]: p for p in photos}
            for index, (name, (_, data, _)) in enumerate(
                zip(names, samples, strict=True)
            ):
                photo_id = by_name[name]["photoId"]
                response = client.get(f"/v1/photos/{photo_id}", headers=auth[0])
                check(
                    f"photo.detail.{index}",
                    response.status_code == 200
                    and response.json()["sizeBytes"] == len(data),
                )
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
                for variant in ("original", "thumbnail"):
                    response = client.get(
                        f"/v1/photos/{photo_id}/url",
                        params={"variant": variant},
                        headers=auth[0],
                    )
                    check(f"url.{variant}.{index}", response.status_code == 200)
                    check(
                        f"url.no_cache.{variant}.{index}",
                        response.headers.get("cache-control") == "no-store",
                    )
                    signed = response.json()["url"]
                    check(
                        f"url.origin.{variant}.{index}",
                        signed.startswith(url + "/storage/v1/"),
                    )
                    downloaded = download.get(signed)
                    check(
                        f"download.{variant}.{index}",
                        downloaded.status_code == 200,
                        downloaded.status_code,
                    )
                    if variant == "original":
                        check(f"download.bytes.{index}", downloaded.content == data)
                    else:
                        with Image.open(BytesIO(downloaded.content)) as thumbnail:
                            check(
                                f"thumbnail.jpeg.{index}",
                                thumbnail.format == "JPEG"
                                and max(thumbnail.size) <= 512,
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
            usage_b = quota(client, auth[1])
            check(
                "quota.owner_b", usage_b["usedBytes"] == usage_b["reservedBytes"] == 0
            )

            corrupt = b"not-a-valid-jpeg"
            bad_request = str(uuid4())
            bad_item = {
                "itemId": str(uuid4()),
                "name": "corrupt.jpg",
                "sizeBytes": len(corrupt),
            }
            response = client.post(
                "/v1/uploads",
                json={"requestId": bad_request, "items": [bad_item]},
                headers=auth[0],
            )
            check("invalid.reserve", response.status_code == 200)
            response = client.put(
                upload_path(bad_request, bad_item),
                content=corrupt,
                headers={**auth[0], "Content-Type": "image/jpeg"},
            )
            check("invalid.rejected", response.status_code == 422, response.status_code)
            usage = quota(client, auth[0])
            check(
                "invalid.quota_released",
                usage["usedBytes"] == total and usage["reservedBytes"] == 0,
                usage,
            )

            def reserve_capacity(_):
                batch = {
                    "requestId": str(uuid4()),
                    "items": [
                        {
                            "itemId": str(uuid4()),
                            "name": f"capacity-{i}.jpg",
                            "sizeBytes": 20 * 1024 * 1024,
                        }
                        for i in range(3)
                    ],
                }
                with httpx.Client(base_url=base_url, timeout=30) as concurrent:
                    return concurrent.post(
                        "/v1/uploads", json=batch, headers=auth[0]
                    ).status_code

            with ThreadPoolExecutor(max_workers=2) as executor:
                statuses = list(executor.map(reserve_capacity, range(2)))
            check("quota.concurrent", sorted(statuses) == [200, 507], statuses)
            usage = quota(client, auth[0])
            check(
                "quota.concurrent_bound",
                usage["reservedBytes"] == 60 * 1024 * 1024
                and usage["usedBytes"] + usage["reservedBytes"] <= usage["limitBytes"],
                usage,
            )
            report["quotaAfterUploads"] = {"usedBytes": total, "reservedBytes": 0}
            report["quotaAfterConcurrencyCheck"] = usage

        with psycopg.connect(**options, row_factory=dict_row) as conn:
            conn.execute("SET TRANSACTION READ ONLY")
            check(
                "database.photos",
                conn.execute("SELECT count(*) AS n FROM photos").fetchone()["n"] == 4,
            )
            check(
                "database.pending_jobs",
                conn.execute(
                    "SELECT count(*) AS n FROM image_jobs WHERE status='PENDING'"
                ).fetchone()["n"]
                == 12,
            )
            rows = conn.execute(
                "SELECT storage_key, thumbnail_key FROM photos"
            ).fetchall()
            object_keys = [
                row[column]
                for row in rows
                for column in ("storage_key", "thumbnail_key")
            ]
        check("storage.object_count", len(object_keys) == 8)
        with httpx.Client(timeout=30) as client:
            for index, object_key in enumerate(object_keys):
                response = client.get(
                    url
                    + "/storage/v1/object/public/"
                    + quote(bucket, safe="")
                    + "/"
                    + quote(object_key, safe="/")
                )
                check(
                    f"storage.private.{index}",
                    response.status_code in (400, 401, 403, 404),
                    response.status_code,
                )
        report["result"] = "PASSED"
    except (
        AssertionError,
        ValueError,
        KeyError,
        OSError,
        httpx.HTTPError,
        psycopg.Error,
    ) as exc:
        report["result"] = "FAILED"
        report["failureType"] = type(exc).__name__
    finally:
        if server:
            server.should_exit = True
        if thread:
            thread.join(timeout=20)
        if listener:
            listener.close()
        if thread and thread.is_alive():
            report["result"] = "FAILED"
            report["failureType"] = "server_shutdown_failed"
        elif created:
            try:
                with psycopg.connect(
                    **options, autocommit=True, row_factory=dict_row
                ) as conn:
                    rows = conn.execute(
                        "SELECT object_keys FROM upload_cleanup_tasks"
                    ).fetchall()
                    keys = sorted(
                        {
                            object_key
                            for row in rows
                            for object_key in row["object_keys"]
                        }
                    )
                    report["cleanupObjectCount"] = len(keys)
                    with httpx.Client(timeout=30) as cleanup_client:
                        gateway = SupabaseStorageGateway(
                            url, key, bucket, client=cleanup_client
                        )
                        deleted = [gateway.delete(object_key) for object_key in keys]
                    remaining = conn.execute(
                        "SELECT count(*) AS n FROM storage.objects WHERE bucket_id=%s AND name=ANY(%s)",
                        (bucket, keys),
                    ).fetchone()["n"]
                    report["objectsRemoved"] = all(deleted) and remaining == 0
                    if report["objectsRemoved"]:
                        conn.execute(
                            sql.SQL("DROP SCHEMA {} CASCADE").format(
                                sql.Identifier(schema)
                            )
                        )
                        report["schemaRemoved"] = True
                    else:
                        report["result"] = "FAILED"
                        report["failureType"] = "storage_cleanup_failed"
            except (httpx.HTTPError, psycopg.Error) as exc:
                report["result"] = "FAILED"
                report["failureType"] = type(exc).__name__
    serialized = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if any(value in serialized for value in sensitive):
        raise ValueError("Refusing to write a secret into evidence.")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(serialized, encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live-storage", action="store_true", required=True)
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT
        / "reports/Template3/evidence/auth-backend/integrated-storage-live.json",
    )
    args = parser.parse_args()
    report = run(args.output)
    passed = sum(item["passed"] for item in report["checks"])
    print(
        f"Integrated Storage: {report['result']}; {passed}/{len(report['checks'])} checks passed."
    )
    print(
        "Objects removed:",
        report["objectsRemoved"],
        "; schema removed:",
        report["schemaRemoved"],
    )
    print("Evidence:", args.output)
    return 0 if report["result"] == "PASSED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
