"""Temporary Supabase-backed server for Android auth tests; stopping it removes its schema."""

import argparse
import importlib.util
import json
import os
import secrets
import signal
import sys
from pathlib import Path
from uuid import uuid4

import psycopg
import uvicorn
from psycopg import sql
from psycopg.rows import dict_row

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "services/backend"))

from api.auth.seed import seed_accounts
from api.core.config import Settings
from api.main import create_app

spec = importlib.util.spec_from_file_location(
    "android_auth_migrate", ROOT / "db/migrate.py"
)
migration = importlib.util.module_from_spec(spec)
spec.loader.exec_module(migration)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--credentials-file", type=Path, required=True)
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    if args.credentials_file.exists() or args.credentials_file.resolve().is_relative_to(
        ROOT
    ):
        parser.error("Use a new private credential file outside the repository.")
    schema = "test_android_auth_" + uuid4().hex[:16]
    passwords = ["AndroidAa1" + secrets.token_urlsafe(24) for _ in range(2)]
    settings = Settings(
        app_env="test",
        test_database_schema=schema,
        demo_storage_limit_bytes=104857600,
        demo_account_a_password=passwords[0],
        demo_account_b_password=passwords[1],
    )
    options = settings.connection_kwargs()
    if options.get("sslmode") != "verify-full":
        parser.error("Real Supabase checks require verify-full TLS.")
    created = written = False
    try:
        with psycopg.connect(**options, autocommit=True, row_factory=dict_row) as conn:
            conn.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
            created = True
            migration.apply(conn, ROOT / "db/migrations", through="007")
            seed_accounts(conn, settings)
        manifest = json.loads(
            (ROOT / "demo/fixtures/accounts/accounts.json").read_text(encoding="utf-8")
        )
        fixture = {
            "quotaBytes": settings.demo_storage_limit_bytes,
            "accounts": [
                {
                    "email": account["email"],
                    "password": password,
                    "displayName": account["displayName"],
                }
                for account, password in zip(
                    manifest["accounts"], passwords, strict=True
                )
            ]
        }
        descriptor = os.open(
            args.credentials_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600
        )
        written = True
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            json.dump(fixture, handle)
        print("Temporary Android auth backend ready; schema:", schema, flush=True)
        print(
            "Credentials are in the private local file; no secret output.", flush=True
        )
        uvicorn.run(
            create_app(settings),
            host="127.0.0.1",
            port=args.port,
            log_config=None,
            access_log=False,
            log_level="error",
        )
    finally:
        if written:
            args.credentials_file.unlink(missing_ok=True)
        if created:
            with psycopg.connect(**options, autocommit=True) as conn:
                conn.execute(
                    sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema))
                )
            print("Temporary Android auth schema removed.", flush=True)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    main()
