"""Exercise session changes and SSE over real sockets in a disposable Supabase schema."""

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
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from uuid import UUID, uuid4
from zoneinfo import ZoneInfo

import httpx
import psycopg
import uvicorn
from psycopg import sql
from psycopg.rows import dict_row

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "services/backend"))

from api.auth.seed import seed_accounts
from api.composition import Gateways
from api.core.config import Settings
from api.core.requests import begin_request, update_request
from api.main import create_app

spec = importlib.util.spec_from_file_location("sse_migrate", ROOT / "db/migrate.py")
migration = importlib.util.module_from_spec(spec)
spec.loader.exec_module(migration)


@contextmanager
def serve(settings):
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server = thread = None
    try:
        listener.bind(("127.0.0.1", 0))
        listener.listen(128)
        server = uvicorn.Server(
            uvicorn.Config(
                create_app(settings, gateways=Gateways(run_cleanup=False)),
                log_config=None,
                access_log=False,
                log_level="error",
                timeout_graceful_shutdown=5,
            )
        )
        thread = threading.Thread(
            target=server.run, kwargs={"sockets": [listener]}, daemon=True
        )
        thread.start()
        deadline = time.monotonic() + 20
        while not server.started and thread.is_alive() and time.monotonic() < deadline:
            time.sleep(0.05)
        if not server.started:
            raise AssertionError("http.server_start")
        with httpx.Client(
            base_url=f"http://127.0.0.1:{listener.getsockname()[1]}", timeout=15
        ) as client:
            yield client
    finally:
        if server:
            server.should_exit = True
        if thread:
            thread.join(timeout=20)
        listener.close()
        if thread and thread.is_alive():
            raise AssertionError("http.server_stop")


def next_event(lines):
    """Read one framed event; comments/heartbeats do not advance the durable cursor."""
    fields = {}
    deadline = time.monotonic() + 15
    for line in lines:
        if time.monotonic() >= deadline:
            raise AssertionError("sse.event_timeout")
        if not line and fields:
            return {
                "id": int(fields["id"]),
                "event": fields["event"],
                "data": json.loads(fields["data"]),
            }
        if line and not line.startswith(":"):
            key, _, value = line.partition(":")
            fields[key] = value.lstrip()
    raise AssertionError("sse.unexpected_eof")


def run(output):
    schema = "test_session_sse_" + uuid4().hex[:20]
    passwords = ["SseAa1" + secrets.token_urlsafe(24) for _ in range(2)]
    settings = Settings(
        app_env="test",
        test_database_schema=schema,
        demo_storage_limit_bytes=104857600,
        demo_account_a_password=passwords[0],
        demo_account_b_password=passwords[1],
        sse_poll_interval_seconds=0.25,
        sse_heartbeat_seconds=1,
        # No Storage/model/LLM operation is part of this acceptance run.
        supabase_service_role_key=None,
        openai_api_key=None,
    )
    options = settings.connection_kwargs()
    manifest = json.loads((ROOT / "demo/fixtures/accounts/accounts.json").read_text())[
        "accounts"
    ]
    owner = UUID(manifest[0]["userId"])
    request_id = uuid4()
    path = f"/v1/requests/{request_id}"
    report = {
        "recordedAt": datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).isoformat(),
        "baseCommit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "workingTreeDirty": bool(
            subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT)
        ),
        "scope": "real Uvicorn/HTTP/SSE and Supabase PostgreSQL; synthetic request progress written through core primitives; no Android/Storage/worker/model/LLM/ngrok",
        "schema": schema,
        "ssePollSeconds": settings.sse_poll_interval_seconds,
        "sseHeartbeatSeconds": settings.sse_heartbeat_seconds,
        "expirySimulation": "set only the temporary session's access expiry to created_at + 1 microsecond; no production clock changes",
        "checks": [],
        "result": "FAILED",
        "schemaRemoved": False,
        "sourceSha256": {
            name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
            for name in (
                "tests/contract/run_session_sse_acceptance.py",
                "services/backend/api/core/router.py",
                "services/backend/api/core/security.py",
                "services/backend/api/auth/service.py",
            )
        },
    }
    created = False

    def check(name, passed, actual):
        report["checks"].append({"id": name, "passed": bool(passed), "actual": actual})
        if not passed:
            raise AssertionError(name)

    def auth(tokens, cursor=None):
        headers = {"Authorization": "Bearer " + tokens["accessToken"]}
        if cursor is not None:
            headers["Last-Event-ID"] = str(cursor)
        return headers

    def login(client, index=0):
        response = client.post(
            "/v1/auth/login",
            json={"email": manifest[index]["email"], "password": passwords[index]},
        )
        response.raise_for_status()
        return response.json()

    def progress(status="RUNNING"):
        with (
            psycopg.connect(**options, row_factory=dict_row) as conn,
            conn.transaction(),
        ):
            row = update_request(conn, owner, request_id, status=status)
            return row["event_version"]

    def closed(lines, label):
        started = time.monotonic()
        tail = []
        for line in lines:
            if time.monotonic() - started >= 15:
                raise AssertionError(label + ".timeout")
            tail.append(line)
        elapsed = round(time.monotonic() - started, 3)
        check(
            label,
            not any(line.startswith("data:") for line in tail) and elapsed < 15,
            {"closedWithinSeconds": elapsed},
        )

    try:
        check(
            "database.verify_full",
            options.get("sslmode") == "verify-full",
            options.get("sslmode"),
        )
        with psycopg.connect(**options, autocommit=True, row_factory=dict_row) as conn:
            conn.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
            created = True
            report["migrations"] = migration.apply(
                conn, ROOT / "db/migrations", through="008"
            )
            seed_accounts(conn, settings)
            tls = conn.execute(
                "SELECT ssl, version FROM pg_stat_ssl WHERE pid=pg_backend_pid()"
            ).fetchone()
            check("database.tls", tls["ssl"], tls["version"])
            with conn.transaction():
                row, _ = begin_request(
                    conn,
                    owner,
                    request_id,
                    "acceptanceProbe",
                    {"parameters": {"value": "original"}},
                )
                cursor = row["event_version"]

        with serve(settings) as client:
            check(
                "http.ready",
                client.get("/health/ready").status_code == 200,
                "integrated migrations 001–008",
            )
            a, b = login(client), login(client, 1)
            for suffix in ("", "/events"):
                response = client.get(path + suffix, headers=auth(b))
                check(
                    "owner_b.denied" + suffix.replace("/", "."),
                    response.status_code == 404,
                    response.status_code,
                )
            with client.stream("GET", path + "/events", headers=auth(a)) as response:
                check(
                    "sse.headers",
                    response.status_code == 200
                    and response.headers.get("content-type", "").startswith(
                        "text/event-stream"
                    )
                    and response.headers.get("cache-control") == "no-store"
                    and response.headers.get("x-accel-buffering") == "no",
                    response.status_code,
                )
                lines = response.iter_lines()
                event = next_event(lines)
                check(
                    "sse.initial_progress",
                    event["id"] == cursor
                    and event["event"] == "progress"
                    and event["data"]["status"] == "RUNNING",
                    {"id": event["id"], "event": event["event"]},
                )
                check(
                    "sse.heartbeat",
                    next(line for line in lines if line) == ": keep-alive",
                    "comment without event ID",
                )
            newer = progress()
            with client.stream(
                "GET", path + "/events", headers=auth(a, cursor)
            ) as response:
                event = next_event(response.iter_lines())
                check(
                    "sse.reconnect_latest",
                    event["id"] == newer and newer > cursor,
                    {"previous": cursor, "current": event["id"]},
                )
            cursor = newer

            with client.stream("GET", path + "/events", headers=auth(a)) as response:
                lines = response.iter_lines()
                next_event(lines)
                rotated = client.post(
                    "/v1/auth/refresh", json={"refreshToken": a["refreshToken"]}
                )
                check(
                    "refresh.success", rotated.status_code == 200, rotated.status_code
                )
                new_a = rotated.json()
                check(
                    "refresh.same_session_deadline",
                    new_a["sessionId"] == a["sessionId"]
                    and new_a["refreshExpiresAt"] == a["refreshExpiresAt"],
                    "same session and absolute refresh deadline",
                )
                closed(lines, "refresh.old_stream_closed")
            check(
                "refresh.old_access_rejected",
                client.get(path, headers=auth(a)).status_code == 401,
                401,
            )
            a = new_a
            newer = progress()
            with client.stream(
                "GET", path + "/events", headers=auth(a, cursor)
            ) as response:
                event = next_event(response.iter_lines())
                check(
                    "refresh.resume_cursor", event["id"] == newer, {"id": event["id"]}
                )

            with client.stream("GET", path + "/events", headers=auth(a)) as response:
                lines = response.iter_lines()
                next_event(lines)
                logout = client.post("/v1/auth/logout", headers=auth(a))
                check("logout.success", logout.status_code == 200, logout.status_code)
                closed(lines, "logout.stream_closed")
            for suffix in ("", "/events"):
                response = client.get(path + suffix, headers=auth(a))
                check(
                    "logout.reconnect_denied" + suffix.replace("/", "."),
                    response.status_code == 401,
                    response.status_code,
                )

            a = login(client)
            with client.stream("GET", path + "/events", headers=auth(a)) as response:
                lines = response.iter_lines()
                next_event(lines)
                with psycopg.connect(**options) as conn:
                    conn.execute(
                        "UPDATE sessions SET access_expires_at=created_at+interval '1 microsecond' "
                        "WHERE session_id=%s",
                        (UUID(a["sessionId"]),),
                    )
                closed(lines, "expiry.stream_closed")
            response = client.get(path + "/events", headers=auth(a))
            check(
                "expiry.reconnect_denied",
                response.status_code == 401,
                response.status_code,
            )
            rotated = client.post(
                "/v1/auth/refresh", json={"refreshToken": a["refreshToken"]}
            )
            check(
                "expiry.refresh_recovers",
                rotated.status_code == 200,
                rotated.status_code,
            )
            recovered = rotated.json()
            check(
                "expiry.request_preserved",
                client.get(path, headers=auth(recovered)).json()["status"] == "RUNNING",
                "RUNNING",
            )
            # Reuse must revoke the session even though the response itself is an error.
            with client.stream(
                "GET", path + "/events", headers=auth(recovered)
            ) as response:
                lines = response.iter_lines()
                next_event(lines)
                reused = client.post(
                    "/v1/auth/refresh", json={"refreshToken": a["refreshToken"]}
                )
                check(
                    "reuse.rejected",
                    reused.status_code == 401
                    and reused.json()["code"] == "REFRESH_TOKEN_REUSED",
                    reused.status_code,
                )
                closed(lines, "reuse.stream_closed")
            check(
                "reuse.rotated_access_revoked",
                client.get(path, headers=auth(recovered)).status_code == 401,
                401,
            )
            a = login(client)
            before = client.get(path, headers=auth(a)).json()

        # A fresh app and pool reuse durable request state; no task replay is implied.
        with serve(settings) as client:
            after = client.get(path, headers=auth(a))
            check(
                "restart.request_preserved",
                after.status_code == 200 and after.json() == before,
                after.status_code,
            )
            cursor = newer
            completed = progress("SUCCEEDED")
            with client.stream(
                "GET", path + "/events", headers=auth(a, cursor)
            ) as response:
                lines = response.iter_lines()
                event = next_event(lines)
                check(
                    "restart.completed",
                    event["id"] == completed
                    and event["event"] == "completed"
                    and event["data"]["status"] == "SUCCEEDED",
                    {"id": event["id"], "event": event["event"]},
                )
                closed(lines, "terminal.stream_closed")
            replay = client.get(path + "/events", headers=auth(a, completed))
            check(
                "terminal.no_duplicate",
                replay.status_code == 200 and replay.text == "",
                replay.status_code,
            )
            response = client.get(path + "/events", headers=auth(a, -1))
            check(
                "cursor.negative_rejected",
                response.status_code == 422,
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
        # Raw HTTP/DB exceptions may contain private configuration: publish only the type.
        report["failureType"] = type(exc).__name__
    finally:
        if created:
            try:
                with psycopg.connect(**options, autocommit=True) as conn:
                    conn.execute(
                        sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema))
                    )
                report["schemaRemoved"] = True
            except psycopg.Error:
                report["result"] = "FAILED"
                report["failureType"] = "schema_cleanup_failed"
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "reports/Template3/evidence/auth-handoff/session-sse.json",
    )
    args = parser.parse_args()
    report = run(args.output)
    passed = sum(item["passed"] for item in report["checks"])
    print(
        f"Session/SSE: {report['result']}; {passed}/{len(report['checks'])} checks passed."
    )
    print("Temporary schema removed:", report["schemaRemoved"])
    print("Evidence:", args.output)
    return 0 if report["result"] == "PASSED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
