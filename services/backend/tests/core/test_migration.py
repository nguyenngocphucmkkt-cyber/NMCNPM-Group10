import shutil

import psycopg
import pytest
from group10_db_fixtures import ROOT, migration

pytestmark = pytest.mark.integration


def test_migrations_are_repeatable(pool):
    with pool.connection() as conn:
        assert migration.apply(conn, ROOT / "db/migrations", through="002") == []
        versions = conn.execute(
            "SELECT migration_id FROM schema_migrations ORDER BY migration_id"
        ).fetchall()
        assert [row["migration_id"] for row in versions] == ["001", "002"]


def test_bad_migration_rolls_back_ddl_and_ledger(pool, tmp_path):
    for path in (ROOT / "db/migrations").glob("00[12]_*.sql"):
        shutil.copy(path, tmp_path)
    (tmp_path / "003_failure.sql").write_text(
        "CREATE TABLE should_rollback(id INTEGER); SELECT 1/0;"
    )
    with pool.connection() as conn:
        with pytest.raises(psycopg.errors.DivisionByZero):
            migration.apply(conn, tmp_path)
        assert (
            conn.execute("SELECT to_regclass('should_rollback') AS table").fetchone()["table"]
            is None
        )
        assert conn.execute("SELECT count(*) AS n FROM schema_migrations").fetchone()["n"] == 2


def test_modified_migration_is_rejected_but_crlf_is_portable(pool, tmp_path):
    for path in (ROOT / "db/migrations").glob("00[12]_*.sql"):
        (tmp_path / path.name).write_bytes(path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    with pool.connection() as conn:
        assert migration.apply(conn, tmp_path) == []
        path = tmp_path / "001_auth.sql"
        path.write_bytes(path.read_bytes() + b"\r\n-- changed after apply\r\n")
        with pytest.raises(ValueError, match="thay đổi"):
            migration.apply(conn, tmp_path)


def test_proposal_pair_is_enforced_by_postgresql(pool):
    from uuid import UUID, uuid4

    from api.core.requests import begin_request

    with pool.connection() as conn, conn.transaction():
        owner = UUID("00000000-0000-4000-8000-000000000101")
        request_id = uuid4()
        begin_request(conn, owner, request_id, "test", {})
        with pytest.raises(psycopg.errors.CheckViolation), conn.transaction():
            conn.execute(
                "UPDATE processing_requests SET proposal_id = %s WHERE request_id = %s",
                (uuid4(), request_id),
            )
