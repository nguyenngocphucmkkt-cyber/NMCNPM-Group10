"""Exercise two DB and photo restores from a consistent snapshot of the local demo stack.

Set LOCAL_STACK_DATABASE_URL and pass --container, --storage, --output. Both restore
databases are new, disposable databases inside the specified local PostgreSQL container.
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from time import monotonic
from urllib.parse import urlparse
from uuid import uuid4

import psycopg
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def safe_path(root, key):
    path = (root / key).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError("Storage key outside snapshot")
    return path


def inventory(conn):
    tables = [
        row[0]
        for row in conn.execute(
            "SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY tablename"
        )
    ]
    fingerprints = {}
    for table in tables:
        checksum = hashlib.sha256()
        count = 0
        query = sql.SQL("SELECT md5(to_jsonb(r)::text) FROM {} AS r ORDER BY 1").format(
            sql.Identifier(table)
        )
        for (row_digest,) in conn.execute(query):
            checksum.update(row_digest.encode())
            count += 1
        fingerprints[table] = (count, checksum.hexdigest())
    return fingerprints


def run(source, container, storage):
    if urlparse(source).hostname not in {"localhost", "127.0.0.1", "::1"}:
        raise ValueError("Expected a loopback test database")
    config = conninfo_to_dict(source)

    def postgres(*args, **io):
        subprocess.run(["docker", "exec", "-i", container, *args], check=True, **io)

    timings = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        archive = root / "database.dump"
        objects = root / "objects"
        with psycopg.connect(source) as src:
            src.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            snapshot = src.execute("SELECT pg_export_snapshot()").fetchone()[0]
            expected = inventory(src)
            photo_rows = src.execute(
                "SELECT p.storage_key,p.thumbnail_key,i.content_sha256 FROM photos p "
                "JOIN upload_items i ON i.photo_id=p.photo_id WHERE p.lifecycle='ACTIVE'"
            ).fetchall()
            count = src.execute(
                "SELECT count(*) FROM photos WHERE lifecycle='ACTIVE'"
            ).fetchone()[0]
            if not count or count != len(photo_rows):
                raise ValueError("Expected one stored original for each active photo")
            hashes = {}
            for original, thumbnail, recorded in photo_rows:
                for key in (original, thumbnail):
                    if not key:
                        continue
                    target = safe_path(objects, key)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(safe_path(storage, key), target)
                    hashes[key] = digest(target)
                if hashes[original] != recorded:
                    raise ValueError("Original photo differs from the upload receipt")
            with archive.open("wb") as stream:
                postgres(
                    "pg_dump",
                    "-U",
                    config["user"],
                    "-Fc",
                    "--no-owner",
                    "--snapshot",
                    snapshot,
                    config["dbname"],
                    stdout=stream,
                )
        for _ in range(2):
            name = "ref_restore_" + uuid4().hex
            started = monotonic()
            postgres("createdb", "-U", config["user"], name)
            try:
                restored = root / name
                shutil.copytree(objects, restored)
                with archive.open("rb") as stream:
                    postgres(
                        "pg_restore",
                        "-U",
                        config["user"],
                        "--exit-on-error",
                        "--no-owner",
                        "-d",
                        name,
                        stdin=stream,
                    )
                with psycopg.connect(**(config | {"dbname": name})) as target:
                    if inventory(target) != expected:
                        raise ValueError("Restored SQL state differs")
                if any(
                    digest(safe_path(restored, key)) != value
                    for key, value in hashes.items()
                ):
                    raise ValueError("Restored photo bytes differ")
                timings.append(round(monotonic() - started, 2))
            finally:
                postgres("dropdb", "-U", config["user"], name)
    return {
        "databaseTables": len(expected),
        "activePhotos": count,
        "storageObjects": len(hashes),
        "restoreAndVerifySeconds": timings,
        "verified": True,
        "environment": "Local PostgreSQL and local demo Storage; two empty target databases",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--container", required=True)
    parser.add_argument("--storage", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = run(os.environ["LOCAL_STACK_DATABASE_URL"], args.container, args.storage)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
