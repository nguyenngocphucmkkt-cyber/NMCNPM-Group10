"""Check existing demo accounts over real HTTP; never migrate or reseed the live DB."""

import argparse
import hashlib
import json
import socket
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path
from uuid import UUID
from zoneinfo import ZoneInfo

import httpx
import psycopg
import uvicorn
from psycopg.rows import dict_row

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "services/backend"))

from api.core.config import Settings
from api.main import REQUIRED_MIGRATIONS, create_app


def run(output: Path, *, settings: Settings | None = None) -> dict:
    settings = settings or Settings(app_env="live")
    schema = settings.test_database_schema if settings.app_env == "test" else "public"
    options = settings.connection_kwargs()
    accounts = json.loads(
        (ROOT / "demo/fixtures/accounts/accounts.json").read_text(encoding="utf-8")
    )["accounts"]
    credentials = []
    for account in accounts:
        password = getattr(settings, account["passwordEnv"].lower())
        if password is None:
            raise ValueError("Configure both demo passwords in local .env first.")
        credentials.append(password.get_secret_value())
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
        "scope": "integrated app; real Uvicorn/HTTP/PostgreSQL auth; no Android/Storage/Google/model/LLM calls",
        "profile": settings.app_env,
        "schema": schema,
        "checks": [],
        "testSessionsRevoked": False,
    }
    sensitive = list(credentials)
    session_ids = []
    listener = None
    server = None
    thread = None

    def check(name, passed, actual):
        report["checks"].append({"id": name, "passed": bool(passed), "actual": actual})
        if not passed:
            raise AssertionError(name)

    def headers(tokens):
        return {"Authorization": "Bearer " + tokens["accessToken"]}

    def remember(response):
        tokens = response.json()
        sensitive.extend(tokens[key] for key in ("accessToken", "refreshToken"))
        session_id = UUID(tokens["sessionId"])
        if session_id not in session_ids:
            session_ids.append(session_id)
        return tokens

    try:
        with psycopg.connect(**options, row_factory=dict_row) as conn:
            conn.execute("SET TRANSACTION READ ONLY")
            report["database"] = conn.execute(
                "SELECT current_schema() AS schema, current_setting('TimeZone') AS timezone, "
                "current_setting('server_version') AS version"
            ).fetchone()
            report["tls"] = conn.execute(
                "SELECT ssl, version FROM pg_stat_ssl WHERE pid=pg_backend_pid()"
            ).fetchone()
            versions = conn.execute(
                "SELECT migration_id FROM schema_migrations ORDER BY migration_id"
            ).fetchall()
            report["migrations"] = [row["migration_id"] for row in versions]
            check(
                "demo.schema_ready",
                report["database"]["schema"] == schema
                and REQUIRED_MIGRATIONS.issubset(report["migrations"]),
                report["migrations"],
            )
            check(
                "database.tls_verified",
                options.get("sslmode") == "verify-full" and report["tls"]["ssl"],
                {"sslmode": options.get("sslmode"), "tls": report["tls"]["version"]},
            )
            check(
                "database.timezone",
                report["database"]["timezone"] == "Asia/Ho_Chi_Minh",
                report["database"]["timezone"],
            )
            stored = conn.execute(
                "SELECT filename, checksum FROM schema_migrations WHERE migration_id=ANY(%s)",
                (sorted(REQUIRED_MIGRATIONS),),
            ).fetchall()
            hashes = {
                row["filename"]: hashlib.sha256(
                    (ROOT / "db/migrations" / row["filename"])
                    .read_text(encoding="utf-8")
                    .encode("utf-8")
                ).hexdigest()
                for row in stored
            }
            report["migrationSha256"] = hashes
            check(
                "database.migration_checksums",
                all(hashes[row["filename"]] == row["checksum"] for row in stored),
                "all installed application migrations match this checkout",
            )
            for account in accounts:
                row = conn.execute(
                    "SELECT u.email, p.limit_bytes FROM users u "
                    "JOIN storage_plans p USING(plan_id) WHERE u.user_id=%s",
                    (UUID(account["userId"]),),
                ).fetchone()
                check(
                    "demo.account." + account["displayName"],
                    row is not None
                    and row["email"] == account["email"]
                    and row["limit_bytes"] == settings.demo_storage_limit_bytes,
                    {"email": account["email"], "quotaBytes": row["limit_bytes"]}
                    if row
                    else "missing account",
                )

        listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        listener.bind(("127.0.0.1", 0))
        listener.listen(128)
        port = listener.getsockname()[1]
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
        check("http.server", server.started, "started" if server.started else "failed")
        with httpx.Client(base_url=f"http://127.0.0.1:{port}", timeout=15) as client:
            ready = client.get("/health/ready")
            check("http.ready", ready.status_code == 200, ready.status_code)
            unauthorized = client.get("/v1/me")
            check(
                "me.no_session",
                unauthorized.status_code == 401,
                unauthorized.status_code,
            )
            wrong_password = (
                "InvalidAa1-" + hashlib.sha256(credentials[0].encode()).hexdigest()
            )
            wrong = client.post(
                "/v1/auth/login",
                json={"email": accounts[0]["email"], "password": wrong_password},
            )
            unknown = client.post(
                "/v1/auth/login",
                json={
                    "email": "not-registered@example.com",
                    "password": wrong_password,
                },
            )
            check("login.wrong_password", wrong.status_code == 401, wrong.status_code)
            check(
                "login.unknown_account", unknown.status_code == 401, unknown.status_code
            )
            check(
                "login.generic_error", wrong.json() == unknown.json(), "same error body"
            )
            missing = client.post(
                "/v1/auth/login", json={"email": accounts[0]["email"]}
            )
            check(
                "login.required_password",
                missing.status_code == 422,
                missing.status_code,
            )
            for account, password in zip(accounts, credentials, strict=True):
                label = account["displayName"]
                response = client.post(
                    "/v1/auth/login",
                    json={"email": account["email"], "password": password},
                )
                check(
                    label + ".login", response.status_code == 200, response.status_code
                )
                old = remember(response)
                me = client.get("/v1/me", headers=headers(old))
                check(
                    label + ".me",
                    me.status_code == 200
                    and me.json()["userId"] == account["userId"]
                    and me.json()["email"] == account["email"],
                    me.status_code,
                )
                response = client.post(
                    "/v1/auth/refresh", json={"refreshToken": old["refreshToken"]}
                )
                check(
                    label + ".refresh",
                    response.status_code == 200,
                    response.status_code,
                )
                new = remember(response)
                check(
                    label + ".rotation",
                    old["sessionId"] == new["sessionId"]
                    and old["accessToken"] != new["accessToken"]
                    and old["refreshToken"] != new["refreshToken"]
                    and old["refreshExpiresAt"] == new["refreshExpiresAt"],
                    "tokens rotated within the same session and refresh deadline",
                )
                rejected = client.get("/v1/me", headers=headers(old))
                check(
                    label + ".old_access",
                    rejected.status_code == 401,
                    rejected.status_code,
                )
                me = client.get("/v1/me", headers=headers(new))
                check(
                    label + ".me_after_refresh",
                    me.status_code == 200 and me.json()["userId"] == account["userId"],
                    me.status_code,
                )
                response = client.post("/v1/auth/logout", headers=headers(new))
                check(
                    label + ".logout", response.status_code == 200, response.status_code
                )
                rejected = client.get("/v1/me", headers=headers(new))
                check(
                    label + ".revoked_access",
                    rejected.status_code == 401,
                    rejected.status_code,
                )
                rejected = client.post(
                    "/v1/auth/refresh", json={"refreshToken": new["refreshToken"]}
                )
                check(
                    label + ".revoked_refresh",
                    rejected.status_code == 401,
                    rejected.status_code,
                )
            response = client.post(
                "/v1/auth/login",
                json={"email": accounts[0]["email"], "password": credentials[0]},
            )
            check("reuse.login", response.status_code == 200, response.status_code)
            original = remember(response)
            response = client.post(
                "/v1/auth/refresh", json={"refreshToken": original["refreshToken"]}
            )
            check("reuse.rotate", response.status_code == 200, response.status_code)
            rotated = remember(response)
            response = client.post(
                "/v1/auth/refresh", json={"refreshToken": original["refreshToken"]}
            )
            check(
                "reuse.rejected",
                response.status_code == 401
                and response.json().get("code") == "REFRESH_TOKEN_REUSED",
                response.status_code,
            )
            rejected = client.get("/v1/me", headers=headers(rotated))
            check(
                "reuse.revoked_access",
                rejected.status_code == 401,
                rejected.status_code,
            )
            rejected = client.post(
                "/v1/auth/refresh", json={"refreshToken": rotated["refreshToken"]}
            )
            check(
                "reuse.revoked_refresh",
                rejected.status_code == 401,
                rejected.status_code,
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
        try:
            with psycopg.connect(
                **options, autocommit=True, row_factory=dict_row
            ) as conn:
                # Only revoke session IDs obtained by this runner; keep other sessions intact.
                conn.execute(
                    "UPDATE sessions SET is_revoked=TRUE, "
                    "revoked_at=coalesce(revoked_at,clock_timestamp()) "
                    "WHERE session_id=ANY(%s)",
                    (session_ids,),
                )
                active = conn.execute(
                    "SELECT count(*) AS n FROM sessions "
                    "WHERE session_id=ANY(%s) AND NOT is_revoked",
                    (session_ids,),
                ).fetchone()["n"]
                report["testSessionsRevoked"] = active == 0
        except psycopg.Error:
            report["result"] = "FAILED"
            report["failureType"] = "session_cleanup_failed"
        if thread and thread.is_alive():
            report["result"] = "FAILED"
            report["failureType"] = "server_shutdown_failed"
    serialized = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if any(secret in serialized for secret in sensitive):
        raise ValueError("Refusing to write evidence containing a credential.")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(serialized)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT
        / "reports/Template3/evidence/auth-backend/integrated-auth-live.json",
    )
    args = parser.parse_args()
    report = run(args.output)
    passed = sum(item["passed"] for item in report["checks"])
    print(
        f"Demo smoke: {report['result']}; {passed}/{len(report['checks'])} checks passed."
    )
    print("Sessions created by this runner revoked:", report["testSessionsRevoked"])
    print("Evidence:", args.output)
    return 0 if report["result"] == "PASSED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
