"""Run migrations atomically, with a session lock and immutable checksums."""

import argparse
import hashlib
import re
import sys
from pathlib import Path

import psycopg
from psycopg import sql

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "services/backend"))

from api.core.config import Settings

MIGRATION_LOCK = 10003001


def apply(conn, directory: Path, *, through: str | None = None) -> list[str]:
    if not conn.autocommit:
        raise ValueError(
            "Migration runner yêu cầu autocommit để quản lý từng giao dịch."
        )
    scripts = sorted(directory.glob("[0-9][0-9][0-9]_*.sql"))
    numbers = [p.name[:3] for p in scripts]
    if len(numbers) != len(set(numbers)):
        raise ValueError("Hai migration trùng số.")
    if through is not None and through not in numbers:
        raise ValueError("Không tìm thấy migration cuối đã yêu cầu.")
    conn.execute("SELECT pg_advisory_lock(%s)", (MIGRATION_LOCK,))
    applied = []
    try:
        with conn.transaction():
            conn.execute("""CREATE TABLE IF NOT EXISTS schema_migrations (
                migration_id VARCHAR(3) PRIMARY KEY, filename TEXT NOT NULL,
                checksum VARCHAR(64) NOT NULL, applied_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp())""")
            conn.execute("ALTER TABLE schema_migrations ENABLE ROW LEVEL SECURITY")
        for script in scripts:
            number = script.name[:3]
            if through is not None and number > through:
                continue
            content = script.read_text(encoding="utf-8").encode("utf-8")
            digest = hashlib.sha256(content).hexdigest()
            with conn.transaction():
                old = conn.execute(
                    "SELECT checksum FROM schema_migrations WHERE migration_id = %s",
                    (number,),
                ).fetchone()
                if old:
                    if old["checksum"] != digest:
                        raise ValueError(
                            f"Migration {number} đã áp dụng nhưng nội dung bị thay đổi."
                        )
                    continue
                conn.execute(content.decode("utf-8"), prepare=False)
                conn.execute(
                    "INSERT INTO schema_migrations(migration_id, filename, checksum) VALUES (%s, %s, %s)",
                    (number, script.name, digest),
                )
                applied.append(number)
    finally:
        conn.execute("SELECT pg_advisory_unlock(%s)", (MIGRATION_LOCK,))
    return applied


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True, choices=["test", "live"])
    parser.add_argument(
        "--through",
        type=lambda s: (
            s if re.fullmatch(r"\d{3}", s) else parser.error("Dùng số ba chữ số.")
        ),
    )
    args = parser.parse_args()
    try:
        settings = Settings(app_env=args.profile)
        connection_options = settings.connection_kwargs()
        schema = settings.test_database_schema if args.profile == "test" else "public"
        print(
            f"target: profile={args.profile}; host={connection_options.get('host', 'local')}; "
            f"port={connection_options.get('port', '5432')}; database={connection_options.get('dbname', 'default')}; "
            f"schema={schema or 'public'}"
        )
        from psycopg.rows import dict_row

        with psycopg.connect(
            **connection_options, autocommit=True, row_factory=dict_row
        ) as conn:
            if settings.app_env == "test" and settings.test_database_schema:
                conn.execute(
                    sql.SQL("CREATE SCHEMA IF NOT EXISTS {}").format(
                        sql.Identifier(settings.test_database_schema)
                    )
                )
            applied = apply(conn, ROOT / "db/migrations", through=args.through)
            version = conn.execute(
                "SELECT max(migration_id) AS version FROM schema_migrations"
            ).fetchone()["version"]
        print(
            f"profile={args.profile}; schema={version}; applied={','.join(applied) or 'none'}"
        )
    except (ValueError, psycopg.Error):
        print(
            "Migration thất bại. Kiểm tra DB/CA, thứ tự migration và checksum; không có secret được in.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
