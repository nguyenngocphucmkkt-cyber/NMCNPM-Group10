"""PostgreSQL thật cho test hàng đợi, cô lập trong schema ngẫu nhiên test_worker_<hex>.

Biến WORKER_TEST_DATABASE_URL trỏ tới DB test riêng (không phải DB demo). Thiếu biến thì
test integration bị skip, không thay bằng SQLite/fake. Thứ tự prerequisite:
1. db/migrations/001_*.sql, 002_*.sql trong working tree nếu đã có (bản thật của Cương);
2. thư mục WORKER_PREREQ_MIGRATIONS_DIR nếu được chỉ định;
3. tests/fixtures/prereq_001_002_subset.sql (bản rút gọn, ghi rõ chỉ dùng cho test).
Sau đó áp dụng db/migrations/003_library.sql thật.
"""

from __future__ import annotations

import os
import secrets
from contextlib import contextmanager
from pathlib import Path
from uuid import UUID, uuid4

import psycopg
from psycopg.rows import dict_row

REPO_ROOT = Path(__file__).resolve().parents[3]
FIXTURES = Path(__file__).resolve().parent / "fixtures"
MIGRATION_003 = REPO_ROOT / "db/migrations/003_library.sql"


def database_url() -> str | None:
    return os.environ.get("WORKER_TEST_DATABASE_URL") or None


def prerequisite_files() -> tuple[list[Path], str]:
    migrations = REPO_ROOT / "db/migrations"
    real = sorted(migrations.glob("001_*.sql")) + sorted(migrations.glob("002_*.sql"))
    if len(real) == 2:
        return real, "working-tree 001/002"
    configured = os.environ.get("WORKER_PREREQ_MIGRATIONS_DIR")
    if configured:
        files = sorted(Path(configured).glob("001_*.sql")) + sorted(Path(configured).glob("002_*.sql"))
        if len(files) == 2:
            return files, f"WORKER_PREREQ_MIGRATIONS_DIR ({', '.join(f.name for f in files)})"
    return [FIXTURES / "prereq_001_002_subset.sql"], "fixture subset (chỉ cho test)"


class TestDatabase:
    __test__ = False  # Không phải lớp test của pytest.

    def __init__(self, url: str):
        self.url = url
        self.schema = "test_worker_" + secrets.token_hex(6)
        self.prerequisite_source = ""

    def setup(self) -> None:
        files, self.prerequisite_source = prerequisite_files()
        with psycopg.connect(self.url, autocommit=True) as conn:
            conn.execute(f"CREATE SCHEMA {self.schema}")
            conn.execute(f"SET search_path = {self.schema}, extensions")
            for path in [*files, MIGRATION_003]:
                conn.execute(path.read_text(encoding="utf-8"))

    def teardown(self) -> None:
        with psycopg.connect(self.url, autocommit=True) as conn:
            conn.execute(f"DROP SCHEMA IF EXISTS {self.schema} CASCADE")

    @contextmanager
    def connect(self):
        with psycopg.connect(
            self.url,
            row_factory=dict_row,
            options=f"-c search_path={self.schema},extensions -c timezone=Asia/Ho_Chi_Minh",
        ) as conn:
            yield conn

    # ---------------------------------------------------------------- dữ liệu tổng hợp
    def seed_owner(self, limit_bytes: int = 10 * 1024 * 1024) -> UUID:
        owner = uuid4()
        plan = uuid4()
        with self.connect() as conn:
            conn.execute(
                "INSERT INTO storage_plans (plan_id, name, limit_bytes) VALUES (%s, %s, %s)",
                (plan, f"plan-{plan}", limit_bytes),
            )
            conn.execute(
                "INSERT INTO users (user_id, email, display_name, plan_id) VALUES (%s, %s, %s, %s)",
                (owner, f"{owner.hex[:12]}@example.test", "Tai khoan test", plan),
            )
        return owner

    def seed_photo(self, owner: UUID, *, jobs: tuple[str, ...] = ("METADATA", "OCR", "EMBEDDING")) -> UUID:
        photo = uuid4()
        with self.connect() as conn:
            conn.execute(
                """INSERT INTO photos (photo_id, owner_id, name, storage_key, format, size_bytes, width, height)
                   VALUES (%s, %s, %s, %s, 'jpg', 1024, 64, 32)""",
                (photo, owner, f"anh-{photo.hex[:8]}.jpg", f"{owner}/{photo}.jpg"),
            )
            for job_type in jobs:
                conn.execute(
                    """INSERT INTO image_jobs (job_id, photo_id, job_type, next_attempt_at)
                       VALUES (%s, %s, %s, clock_timestamp())""",
                    (uuid4(), photo, job_type),
                )
        return photo

    def job_rows(self, photo: UUID) -> list[dict]:
        with self.connect() as conn:
            return conn.execute(
                "SELECT * FROM image_jobs WHERE photo_id = %s ORDER BY created_at, job_type", (photo,)
            ).fetchall()

    def photo_row(self, photo: UUID) -> dict:
        with self.connect() as conn:
            return conn.execute("SELECT * FROM photos WHERE photo_id = %s", (photo,)).fetchone()
