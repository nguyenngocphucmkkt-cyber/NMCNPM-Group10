"""Run real HTTP auth checks on loopback and a fresh, disposable PostgreSQL test schema."""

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
from api.core.config import Settings
from api.core.errors import ApiError
from api.core.requests import begin_request, update_request
from api.main import create_app

spec = importlib.util.spec_from_file_location(
    "acceptance_migrate", ROOT / "db/migrate.py"
)
migration = importlib.util.module_from_spec(spec)
spec.loader.exec_module(migration)


def run(output: Path) -> dict:
    schema = "test_acceptance_" + uuid4().hex[:20]
    passwords = ["AcceptanceAa1" + secrets.token_urlsafe(20) for _ in range(2)]
    settings = Settings(
        app_env="test",
        test_database_schema=schema,
        demo_storage_limit_bytes=104857600,
        demo_account_a_password=passwords[0],
        demo_account_b_password=passwords[1],
        sse_poll_interval_seconds=0.02,
    )
    options = settings.connection_kwargs()
    manifest = json.loads((ROOT / "demo/fixtures/accounts/accounts.json").read_text(encoding="utf-8"))
    accounts = manifest["accounts"]
    identities = [UUID(account["userId"]) for account in accounts]
    report = {
        "recordedAt": datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).isoformat(),
        "baseCommit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "workingTreeDirty": bool(
            subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT)
        ),
        "runnerSha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "mainSha256": hashlib.sha256(
            (ROOT / "services/backend/api/main.py").read_bytes()
        ).hexdigest(),
        "profile": "test; disposable schema; real Uvicorn HTTP over loopback",
        "scope": "Backend auth and request primitives; no Android, Google, Storage or album workflow",
        "quotaBytes": settings.demo_storage_limit_bytes,
        "checks": [],
        "schemaRemoved": False,
    }
    sensitive = list(passwords)
    server = None
    thread = None
    listener = None
    created = False

    def check(name, passed, expected, actual):
        report["checks"].append(
            {"id": name, "passed": bool(passed), "expected": expected, "actual": actual}
        )
        if not passed:
            raise AssertionError(name)

    def headers(tokens):
        return {"Authorization": "Bearer " + tokens["accessToken"]}

    def remember(response):
        body = response.json()
        sensitive.extend(body[key] for key in ["accessToken", "refreshToken"])
        return body

    try:
        with psycopg.connect(**options, autocommit=True, row_factory=dict_row) as conn:
            conn.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
            created = True
            migration.apply(conn, ROOT / "db/migrations", through="002")
            seed_accounts(conn, settings)
            report["databaseVersion"] = conn.execute("SHOW server_version").fetchone()[
                "server_version"
            ]
            report["timezone"] = conn.execute("SHOW timezone").fetchone()["TimeZone"]
            report["tls"] = conn.execute(
                "SELECT ssl, version FROM pg_stat_ssl WHERE pid=pg_backend_pid()"
            ).fetchone()
            check(
                "bootstrap",
                conn.execute("SELECT count(*) AS n FROM users").fetchone()["n"] == 2,
                "fresh schema, migrations 001/002, two synthetic accounts",
                "two accounts seeded",
            )

            listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            listener.bind(("127.0.0.1", 0))
            listener.listen(128)
            port = listener.getsockname()[1]
            server = uvicorn.Server(
                uvicorn.Config(
                    create_app(settings, required_migrations=frozenset({"001", "002"})),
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
            while (
                not server.started and thread.is_alive() and time.monotonic() < deadline
            ):
                time.sleep(0.05)
            check(
                "http.server",
                server.started,
                "Uvicorn listening on loopback",
                "started" if server.started else "not started",
            )

            with httpx.Client(
                base_url=f"http://127.0.0.1:{port}", timeout=15, follow_redirects=False
            ) as client:
                ready = client.get("/health/ready")
                check(
                    "http.ready",
                    ready.status_code == 200,
                    "HTTP 200",
                    ready.status_code,
                )
                sessions = []
                for index in range(2):
                    response = client.post(
                        "/v1/auth/login",
                        json={
                            "email": accounts[index]["email"],
                            "password": passwords[index],
                        },
                    )
                    check(
                        "login." + "AB"[index],
                        response.status_code == 200,
                        "HTTP 200",
                        response.status_code,
                    )
                    tokens = remember(response)
                    sessions.append(tokens)
                    me = client.get("/v1/me", headers=headers(tokens))
                    check(
                        "me." + "AB"[index],
                        me.status_code == 200
                        and me.json()["userId"] == str(identities[index]),
                        "HTTP 200; identity matches the signed-in synthetic account",
                        "identity matches"
                        if me.status_code == 200
                        and me.json()["userId"] == str(identities[index])
                        else me.status_code,
                    )

                count_before = conn.execute(
                    "SELECT count(*) AS n FROM sessions"
                ).fetchone()["n"]
                wrong = client.post(
                    "/v1/auth/login",
                    json={
                        "email": accounts[0]["email"],
                        "password": "WrongPasswordAa1",
                    },
                )
                unknown = client.post(
                    "/v1/auth/login",
                    json={
                        "email": "not-registered@example.com",
                        "password": "WrongPasswordAa1",
                    },
                )
                check(
                    "login.invalid",
                    wrong.status_code == unknown.status_code == 401
                    and wrong.json() == unknown.json(),
                    "HTTP 401 and the same error for wrong password/unknown account",
                    [wrong.status_code, unknown.status_code],
                )
                check(
                    "login.no_session_on_failure",
                    conn.execute("SELECT count(*) AS n FROM sessions").fetchone()["n"]
                    == count_before,
                    "failed login does not create a session",
                    "session count unchanged",
                )
                missing = client.post(
                    "/v1/auth/login", json={"email": accounts[0]["email"]}
                )
                check(
                    "login.required_fields",
                    missing.status_code == 422,
                    "HTTP 422",
                    missing.status_code,
                )

                request_id = uuid4()
                snapshot = {"description": "acceptance request fixture", "targets": []}
                with conn.transaction():
                    original, first_created = begin_request(
                        conn, identities[0], request_id, "ACCEPTANCE_CHECK", snapshot
                    )
                    update_request(conn, identities[0], request_id, status="SUCCEEDED")
                with conn.transaction():
                    replay, replay_created = begin_request(
                        conn, identities[0], request_id, "ACCEPTANCE_CHECK", snapshot
                    )
                check(
                    "request.same_input",
                    first_created
                    and not replay_created
                    and replay["request_id"] == original["request_id"],
                    "core transaction replays the same request without creating another record",
                    "canonical request reused",
                )
                conflict = None
                try:
                    with conn.transaction():
                        begin_request(
                            conn,
                            identities[0],
                            request_id,
                            "ACCEPTANCE_CHECK",
                            {"description": "changed", "targets": []},
                        )
                except ApiError as error:
                    conflict = (error.status, error.code)
                check(
                    "request.changed_input",
                    conflict == (409, "IDEMPOTENCY_CONFLICT"),
                    "core transaction rejects changed input with 409 IDEMPOTENCY_CONFLICT",
                    conflict,
                )
                status = client.get(
                    f"/v1/requests/{request_id}", headers=headers(sessions[0])
                )
                denied = client.get(
                    f"/v1/requests/{request_id}", headers=headers(sessions[1])
                )
                check(
                    "request.owner",
                    status.status_code == 200
                    and status.json()["status"] == "SUCCEEDED"
                    and denied.status_code == 404,
                    "owner reads status; other account gets HTTP 404",
                    [status.status_code, denied.status_code],
                )
                events = client.get(
                    f"/v1/requests/{request_id}/events", headers=headers(sessions[0])
                )
                check(
                    "request.sse",
                    events.status_code == 200
                    and "event: completed" in events.text
                    and "input_hash" not in events.text,
                    "HTTP 200; completed event without internal input/hash",
                    events.status_code,
                )

                refreshed = client.post(
                    "/v1/auth/refresh",
                    json={"refreshToken": sessions[0]["refreshToken"]},
                )
                check(
                    "refresh",
                    refreshed.status_code == 200,
                    "HTTP 200",
                    refreshed.status_code,
                )
                new_tokens = remember(refreshed)
                old_me = client.get("/v1/me", headers=headers(sessions[0]))
                new_me = client.get("/v1/me", headers=headers(new_tokens))
                check(
                    "refresh.rotated_access",
                    old_me.status_code == 401 and new_me.status_code == 200,
                    "old access rejected; rotated access accepted",
                    [old_me.status_code, new_me.status_code],
                )
                reused = client.post(
                    "/v1/auth/refresh",
                    json={"refreshToken": sessions[0]["refreshToken"]},
                )
                revoked = client.get("/v1/me", headers=headers(new_tokens))
                check(
                    "refresh.reuse_revokes",
                    reused.status_code == revoked.status_code == 401
                    and reused.json()["code"] == "REFRESH_TOKEN_REUSED",
                    "reused refresh revokes the session",
                    [reused.status_code, revoked.status_code],
                )
                logout = client.post("/v1/auth/logout", headers=headers(sessions[1]))
                access_after = client.get("/v1/me", headers=headers(sessions[1]))
                refresh_after = client.post(
                    "/v1/auth/refresh",
                    json={"refreshToken": sessions[1]["refreshToken"]},
                )
                check(
                    "logout",
                    logout.status_code == 200
                    and access_after.status_code == refresh_after.status_code == 401,
                    "logout succeeds; access/refresh subsequently rejected",
                    [
                        logout.status_code,
                        access_after.status_code,
                        refresh_after.status_code,
                    ],
                )
            report["result"] = "BACKEND_PASSED"
    except (
        AssertionError,
        RuntimeError,
        ValueError,
        KeyError,
        TypeError,
        httpx.HTTPError,
        psycopg.Error,
        OSError,
    ) as error:
        report["result"] = "FAILED"
        report["failureType"] = type(error).__name__
    finally:
        if server:
            server.should_exit = True
        if thread:
            thread.join(timeout=20)
        if listener:
            listener.close()
        if created and (thread is None or not thread.is_alive()):
            try:
                with psycopg.connect(**options, autocommit=True) as conn:
                    conn.execute(
                        sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema))
                    )
                report["schemaRemoved"] = True
            except psycopg.Error:
                report["cleanupFailure"] = "database cleanup failed"
        if not report["schemaRemoved"]:
            report["result"] = "FAILED"
            report["schemaForCleanup"] = schema if created else None
        report["pending"] = [
            "TC-U002-05 on Android/device",
            "public/demo bootstrap",
            "peer rerun from an approved clean commit",
        ]
        encoded = json.dumps(report, ensure_ascii=False, indent=2)
        if any(secret in encoded for secret in sensitive):
            raise RuntimeError("Refusing to write a report containing a credential.")
        output.mkdir(parents=True, exist_ok=True)
        (output / "acceptance.json").write_text(encoded + "\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path, default=ROOT / "reports/Template3/evidence/auth-backend"
    )
    args = parser.parse_args()
    report = run(args.output)
    for item in report["checks"]:
        print(("PASS " if item["passed"] else "FAIL ") + item["id"])
    print("Result:", report["result"], "; schema cleaned:", report["schemaRemoved"])
    print("Evidence:", args.output / "acceptance.json")
    return 0 if report["result"] == "BACKEND_PASSED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
