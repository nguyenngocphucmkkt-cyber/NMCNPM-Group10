"""Migrate a disposable Supabase test schema and check the integrated app over real HTTP."""

import argparse
import hashlib
import importlib.util
import json
import secrets
import sys
from pathlib import Path
from uuid import uuid4

import psycopg
from psycopg import sql
from psycopg.rows import dict_row

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "services/backend"))

from api.auth.seed import seed_accounts
from api.core.config import Settings
from run_demo_smoke import run

spec = importlib.util.spec_from_file_location(
    "integrated_migrate", ROOT / "db/migrate.py"
)
migration = importlib.util.module_from_spec(spec)
spec.loader.exec_module(migration)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT
        / "reports/Template3/evidence/auth-backend/integrated-auth-test.json",
    )
    args = parser.parse_args()
    schema = "test_integrated_auth_" + uuid4().hex[:20]
    settings = Settings(
        app_env="test",
        test_database_schema=schema,
        demo_storage_limit_bytes=104857600,
        demo_account_a_password="DemoAa1" + secrets.token_urlsafe(24),
        demo_account_b_password="DemoBb2" + secrets.token_urlsafe(24),
    )
    options = settings.connection_kwargs()
    created = False
    report = {"result": "FAILED", "checks": [], "schemaRemoved": False}
    bootstrap = {}
    try:
        with psycopg.connect(**options, autocommit=True, row_factory=dict_row) as conn:
            conn.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
            created = True
            bootstrap["applied"] = migration.apply(
                conn, ROOT / "db/migrations", through="008"
            )
            bootstrap["appliedOnRepeat"] = migration.apply(
                conn, ROOT / "db/migrations", through="008"
            )
            seed_accounts(conn, settings)
            before = conn.execute(
                "SELECT user_id, password_hash FROM login_credentials ORDER BY user_id"
            ).fetchall()
            seed_accounts(conn, settings)
            after = conn.execute(
                "SELECT user_id, password_hash FROM login_credentials ORDER BY user_id"
            ).fetchall()
            bootstrap["seedRepeatPreservesPasswords"] = before == after
            assert bootstrap["appliedOnRepeat"] == []
            assert bootstrap["seedRepeatPreservesPasswords"]
        report = run(args.output, settings=settings)
    except (AssertionError, ValueError, OSError, psycopg.Error) as exc:
        report["result"] = "FAILED"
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
    report["bootstrap"] = bootstrap
    report["bootstrapRunnerSha256"] = hashlib.sha256(
        Path(__file__).read_bytes()
    ).hexdigest()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    passed = sum(item["passed"] for item in report["checks"])
    print(
        f"Integrated auth: {report['result']}; {passed}/{len(report['checks'])} checks passed."
    )
    print("Temporary schema removed:", report["schemaRemoved"])
    print("Evidence:", args.output)
    return 0 if report["result"] == "PASSED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
