"""Loopback fixture API. Run from repo root with python -m services.backend.tests.search.sandbox."""

import argparse
from contextlib import contextmanager
import os
from pathlib import Path
from uuid import UUID, uuid4
from urllib.parse import urlparse
import psycopg
from psycopg import sql
from psycopg.types.json import Jsonb
from fastapi import FastAPI, Header
from services.backend.api.search.routes import create_router, install_handlers
from services.backend.api.search.service import AccountBudget, SearchService
from services.backend.api.search.types import Failure

ROOT = Path(__file__).resolve().parents[4]
A = UUID("10000000-0000-4000-8000-000000000001")
B = UUID("10000000-0000-4000-8000-000000000002")
REV = "fixture-axes-v1"


def photo(n):
    return UUID("00000000-0000-4000-8000-" + f"{n:012d}")


class AxisModel:
    model, revision = "fixture", REV

    def text(self, text):
        if text == "offline":
            raise Failure("MODEL_UNAVAILABLE", "Model offline.", 503, True)
        if text == "too long":
            raise Failure("QUERY_TOO_LONG", "Hãy rút gọn mô tả.", 422)
        return [1.0] + [0.0] * 1023


class FixtureRequests:
    """Test-only stand-in for core. Persist result and search history in one transaction."""

    def __init__(self, connect):
        self.connect = connect

    @staticmethod
    def pending_page(db, owner, search_id):
        row = db.execute("SELECT answer->'result' FROM fixture_requests WHERE owner_id=%s"
                         " AND answer->'result'->>'searchId'=%s AND (answer->'result') ? 'ranked'",
                         (owner, str(search_id))).fetchone()
        return row[0] if row else None

    def run(self, owner, request_id, payload, execute, restore):
        with self.connect() as db:
            db.execute(
                "SELECT pg_advisory_xact_lock(hashtextextended(%s,0))", (str(owner) + str(request_id),)
            )
            row = db.execute(
                "SELECT input,answer FROM fixture_requests WHERE owner_id=%s AND request_id=%s",
                (owner, request_id),
            ).fetchone()
            if row:
                if row[0] != payload:
                    raise Failure("REQUEST_CONFLICT", "Mã yêu cầu đã dùng cho đầu vào khác.", 409)
                outcome = row[1]
                if "ranked" in outcome.get("result", {}):
                    outcome = {"result": restore(db, outcome["result"])}
                    db.execute("UPDATE fixture_requests SET answer=%s WHERE owner_id=%s AND request_id=%s",
                               (Jsonb(outcome), owner, request_id))
            else:
                try:
                    with db.transaction():
                        outcome = {"result": execute(db)}
                except Failure as exc:
                    if exc.status == 429:
                        raise  # This attempt was refused before acquiring a turn.
                    outcome = {"error": [exc.code, str(exc), exc.status, exc.retryable]}
                db.execute(
                    "INSERT INTO fixture_requests VALUES (%s,%s,%s,%s)",
                    (owner, request_id, Jsonb(payload), Jsonb(outcome)),
                )
        if "error" in outcome:
            raise Failure(*outcome["error"])
        return outcome["result"]


@contextmanager
def isolated():
    url = os.environ["TEST_DATABASE_URL"]
    target = urlparse(url)
    if target.hostname not in ("127.0.0.1", "localhost", "::1") or target.path != "/group10_test":
        raise RuntimeError("Sandbox requires local group10_test")
    schema = "huy_" + uuid4().hex
    opts = "-csearch_path=" + schema + ",extensions,public -cTimeZone=UTC"

    def connect():
        return psycopg.connect(url, options=opts)

    with psycopg.connect(url) as db:
        db.execute("CREATE EXTENSION IF NOT EXISTS vector")
        db.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
    try:
        with connect() as db:
            db.execute((ROOT / "db/migrations/005_search_history.sql").read_text("utf-8"))
            db.execute("""CREATE TABLE fixture_requests (owner_id uuid,request_id uuid,input jsonb,answer jsonb,
                 PRIMARY KEY(owner_id,request_id));
                 CREATE TABLE library_search_photos(photo_id uuid PRIMARY KEY,owner_id uuid,lifecycle text,
                 metadata_status text,ocr_status text,embedding_status text,ocr_normalized text,
                 uploaded_at timestamptz,captured_at timestamptz,province_code text,latitude float,longitude float,
                 embedding vector(1024),model_name text,model_version text);""")
            for n in range(1, 8):
                owner = B if n == 4 else A
                state = "DELETING" if n == 5 else "ACTIVE"
                progress = "RUNNING" if n == 6 else "SUCCEEDED"
                norm = {1: "da nang", 2: "hoi an", 3: "giam 50%", 4: "rieng b"}.get(n, "chua san sang")
                axis = [0] * 1024
                axis[0 if n in (1, 4, 5, 6, 7) else 1] = 1
                # No.7 is ready, but on another day and deliberately from an old revision.
                db.execute(
                    "INSERT INTO library_search_photos VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,"
                    "%s::vector,%s,%s)",
                    (
                        photo(n),
                        owner,
                        state,
                        "SUCCEEDED",
                        progress,
                        "SUCCEEDED",
                        norm,
                        f"2026-12-02T17:00:0{n}Z" if n != 7 else "2026-12-09T00:00:00Z",
                        "2026-12-02T08:00:00Z" if n in (1, 4, 5, 6) else None,
                        "48" if n != 7 else None,
                        16 if n != 3 else None,
                        108 if n != 3 else None,
                        str(axis),
                        "fixture",
                        REV if n != 7 else "old",
                    ),
                )
        translations = {"bãi biển": "a beach", "mất kết nối": "offline", "quá dài": "too long"}

        def translate(text):
            return translations[text]

        service = SearchService(connect, FixtureRequests(connect), translate, AxisModel(), AccountBudget())

        def owner(authorization: str | None = Header(default=None)):
            owners = {"Bearer fixture-a": A, "Bearer fixture-b": B}
            if authorization not in owners:
                raise Failure("UNAUTHORIZED", "Đăng nhập để tìm ảnh.", 401)
            return owners[authorization]

        app = FastAPI(title="Group 10 Search")
        install_handlers(app)
        app.include_router(create_router(service, owner), prefix="/v1")
        yield app, service
    finally:
        with psycopg.connect(url) as db:
            db.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema)))


if __name__ == "__main__":
    import uvicorn

    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8016)
    with isolated() as (app, _):
        uvicorn.run(app, host="127.0.0.1", port=parser.parse_args().port)
