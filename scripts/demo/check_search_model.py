"""Check U016-01/04 with live PE-Core, real API/DB/worker, disk Storage and fixed translations.

Run with the Backend Python from the repository root. --check-local makes no network calls.
Creates a fresh, uniquely named database in the existing local test container; never migrates
the old database. The model service must already be running; this command never starts one.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
import traceback
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
REVISION = "bafb0f76541d399057e980a25947f67acec76575"
MODEL_URL = "http://127.0.0.1:8002"
SCHEMA = "test_pe_core"
TRANSLATIONS = {
    "biển": "a beach",
    "mô tả đúng giới hạn": " ".join(["cat"] * 30),
    "mô tả vượt giới hạn": " ".join(["cat"] * 31),
}
for relative in ("services/backend", "tests/e2e", "db"):
    sys.path.insert(0, str(ROOT / relative))


class CheckError(Exception):
    """A diagnostic message that contains no credentials, tokens or vectors."""


def require(condition, message):
    if not condition:
        raise CheckError(message)


def storage_path(root, key):
    """Keep object keys unchanged in SQL, but use short filenames for Windows disk fixtures."""
    root = Path(root).resolve()
    require((root / key).resolve().is_relative_to(root), "Storage key escapes its fixture directory.")
    return root / hashlib.sha256(key.encode("utf-8")).hexdigest()


def disk_storage(root):
    from fixture_services import DiskStorage

    class ShortDiskStorage(DiskStorage):
        def path(self, key):
            return storage_path(self.root, key)

    return ShortDiskStorage(root, "http://testserver/v1")


def run_worker(root):
    sys.path.insert(0, str(ROOT / "services/worker"))
    import local_worker
    from image_worker.errors import IMAGE_TOO_LARGE, STORAGE_NOT_FOUND, ProcessingError

    class ShortDiskReader(local_worker.DiskReader):
        def read(self, storage_key, max_bytes):
            target = storage_path(self.root, storage_key)
            if not target.is_file():
                raise ProcessingError(STORAGE_NOT_FOUND, "Test image was not found.")
            if target.stat().st_size > max_bytes:
                raise ProcessingError(IMAGE_TOO_LARGE, "Test image exceeds the byte limit.")
            return target.read_bytes()

    # The imported runner is reused only in this child process; no shared source is changed.
    local_worker.DiskReader = ShortDiskReader
    local_worker.main(str(root))


def failure_detail(error):
    if isinstance(error, CheckError):
        return str(error)
    frames = []
    for frame in traceback.extract_tb(error.__traceback__):
        path = Path(frame.filename).resolve()
        frames.append(
            {
                "file": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else path.name,
                "line": frame.lineno,
                "function": frame.name,
            }
        )
    # Exception text, source lines and locals may contain credentials and are deliberately omitted.
    return {"exceptionType": type(error).__name__, "frames": frames}


def read_config(path):
    value = json.loads(path.read_text(encoding="utf-8"))
    require(
        (value.get("container"), value.get("database"), value.get("port"))
        == ("group10-phuc-test-db", "group10_test", 55432),
        "Connection file does not describe the dedicated local test database.",
    )
    require(
        isinstance(value.get("password"), str) and bool(value["password"]),
        "Missing local DB password.",
    )
    return value


def local_path(key, default):
    settings_file = ROOT / "demo/private/pe-core-check.local.json"
    settings = json.loads(settings_file.read_text(encoding="utf-8")) if settings_file.is_file() else {}
    value = Path(settings.get(key, default))
    return value if value.is_absolute() else ROOT / value


def config_path():
    path = local_path("databaseConfig", "demo/private/local-db/connection.json")
    return path if path.is_file() else None


def worker_python():
    relative = "Scripts/python.exe" if os.name == "nt" else "bin/python"
    path = local_path("workerPython", "services/worker/.venv/" + relative)
    return path if path.is_file() else None


def local_check(config, worker):
    require(config is not None, "Local DB connection file was not found.")
    read_config(config)
    require(worker is not None and worker.is_file(), "Worker Python was not found.")
    probe = subprocess.run(
        [
            str(worker),
            "-c",
            (
                "import importlib.util; import sys; "
                "sys.exit(0 if (3,12)<=sys.version_info[:2]<(3,14) and "
                "all(importlib.util.find_spec(n) for n in ('paddleocr','paddle','psycopg_pool')) else 1)"
            ),
        ],
        capture_output=True,
        check=False,
        timeout=30,
    )
    require(probe.returncode == 0, "Worker needs Python 3.12/3.13 and its OCR dependencies.")
    for name in ("psycopg", "httpx", "fastapi", "openai"):
        require(
            importlib.util.find_spec(name) is not None,
            "Missing Backend dependency: " + name,
        )
    for name in ("bien_nha_trang.jpg", "thac_datanla.jpg"):
        require(
            (ROOT / "demo/fixtures/images/natural" / name).is_file(),
            "Missing test image: " + name,
        )


def model_count(client, text):
    response = client.post("/tokenize", json={"text": text})
    require(
        response.status_code == 200,
        "Model tokenizer returned HTTP " + str(response.status_code),
    )
    body = response.json()
    require(
        (body.get("model"), body.get("revision")) == ("PE-Core-L14-336", REVISION),
        "Model identity/revision mismatch; substitute vectors are not accepted.",
    )
    count = body.get("tokenCount")
    require(type(count) is int, "Invalid token count from model.")
    return count


class FixedTranslation:
    """Known inputs for testing retrieval/token boundaries; this does not test OpenAI translation."""

    def translateDescription(self, text):
        require(text in TRANSLATIONS, "Description has no fixed test translation.")
        return TRANSLATIONS[text]


@contextmanager
def ocr_cache():
    persistent = local_path("ocrModels", "demo/private/paddle-cache/official_models")
    # Paddle's native Windows loader needs ASCII paths. Only a freshly created temp tree is removed.
    with tempfile.TemporaryDirectory(prefix="group10-pe-ocr-") as directory:
        stage = Path(directory)
        require(str(stage).isascii(), "OCR needs an ASCII temporary directory.")
        models = stage / "pdx/official_models"
        names = ("PP-OCRv6_small_det", "PP-OCRv6_medium_rec")
        for name in names:
            if (persistent / name).is_dir():
                shutil.copytree(persistent / name, models / name)
        profile = stage / "profile"
        profile.mkdir()
        try:
            yield {
                "USERPROFILE": str(profile),
                "PADDLE_PDX_CACHE_HOME": str(stage / "pdx"),
                "PADDLE_EXTENSION_DIR": str(stage / "extensions"),
                "PADDLE_PDX_MODEL_SOURCE": "bos",
                "PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK": "True",
                "OMP_NUM_THREADS": "1",
            }
        finally:
            for name in names:
                if (models / name).is_dir() and not (persistent / name).exists():
                    persistent.mkdir(parents=True, exist_ok=True)
                    shutil.copytree(models / name, persistent / name)


def search(api, headers, description):
    return api.post(
        "/v1/searches",
        headers=headers,
        json={
            "requestId": str(uuid4()),
            "criteria": {"contentText": description},
        },
    )


def check_tokens(api, headers, model):
    counts = [
        model_count(model, TRANSLATIONS[text]) for text in ("mô tả đúng giới hạn", "mô tả vượt giới hạn")
    ]
    require(counts == [32, 33], "Tokenizer did not produce the required 32/33 boundary.")
    accepted = search(api, headers, "mô tả đúng giới hạn")
    rejected = search(api, headers, "mô tả vượt giới hạn")
    require(
        accepted.status_code == 200,
        "32-token search returned HTTP " + str(accepted.status_code),
    )
    require(
        rejected.status_code == 422 and rejected.json().get("code") == "QUERY_TOO_LONG",
        "33-token search was not rejected with QUERY_TOO_LONG.",
    )
    return {
        "tokens": counts,
        "http": [accepted.status_code, rejected.status_code],
        "code": rejected.json()["code"],
    }


def check_content(api, headers, worker, timeout):
    names = ("bien_nha_trang.jpg", "thac_datanla.jpg")
    data = [(ROOT / "demo/fixtures/images/natural" / n).read_bytes() for n in names]
    request_id = str(uuid4())
    items = [
        {"itemId": str(uuid4()), "name": n, "sizeBytes": len(b)} for n, b in zip(names, data, strict=True)
    ]
    reserved = api.post("/v1/uploads", headers=headers, json={"requestId": request_id, "items": items})
    require(
        reserved.status_code < 300,
        "Upload reservation failed: HTTP " + str(reserved.status_code),
    )
    ids = []
    for item, content in zip(items, data, strict=True):
        reply = api.put(
            f"/v1/uploads/{request_id}/items/{item['itemId']}",
            headers={**headers, "Content-Type": "image/jpeg"},
            content=content,
        )
        require(
            reply.status_code == 200,
            "Image upload failed: HTTP " + str(reply.status_code),
        )
        ids.append(reply.json()["photo"]["photoId"])
    deadline = time.monotonic() + timeout
    for photo_id in ids:
        while True:
            require(worker.poll() is None, "Worker stopped; inspect the private worker log.")
            reply = api.get("/v1/photos/" + photo_id, headers=headers)
            require(reply.status_code == 200, "Cannot read uploaded image.")
            row = reply.json()
            states = {row[k] for k in ("metadataStatus", "ocrStatus", "embeddingStatus")}
            require(
                "FAILED" not in states,
                "A worker step failed; inspect the private worker log.",
            )
            if states == {"SUCCEEDED"}:
                break
            require(
                time.monotonic() < deadline,
                "Worker did not finish before the configured timeout.",
            )
            time.sleep(2)
    result = search(api, headers, "biển")
    require(
        result.status_code == 200,
        "Content search failed: HTTP " + str(result.status_code),
    )
    page = result.json()
    found = [item["photoId"] for item in page["items"]]
    require(
        page["nextOffset"] is None,
        "Unexpected pagination for a fresh two-image account.",
    )
    sea, fall = ids
    require(sea in found, "The sea image is absent from the search results.")
    require(
        fall not in found or found.index(sea) < found.index(fall),
        "The waterfall ranks before the sea.",
    )
    return {
        "seaRank": found.index(sea) + 1,
        "waterfallRank": found.index(fall) + 1 if fall in found else None,
        "total": page["total"],
        "workerSteps": "METADATA/OCR/EMBEDDING SUCCEEDED",
    }


def stop_worker(worker):
    if worker is not None and worker.poll() is None:
        worker.terminate()
        try:
            worker.wait(timeout=10)
        except subprocess.TimeoutExpired:
            worker.kill()
            worker.wait(timeout=10)


def execute(config, worker_python_path, timeout):
    import httpx
    import migrate
    import psycopg
    from api.auth.seed import seed_accounts
    from api.composition import Gateways
    from api.core.config import Settings
    from api.main import create_app
    from fastapi.testclient import TestClient
    from psycopg import sql
    from psycopg.conninfo import make_conninfo
    from psycopg.rows import dict_row

    conf = read_config(config)
    admin_options = {
        "host": "127.0.0.1",
        "port": 55432,
        "dbname": "group10_test",
        "user": "supabase_admin",
        "password": conf["password"],
        "connect_timeout": 5,
    }
    run_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ") + "_" + uuid4().hex[:8]
    database = "group10_pe_" + run_id.lower()
    report = {
        "recordedAtUtc": datetime.now(UTC).isoformat(),
        "gitCommit": subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=False
        ).stdout.strip(),
        "python": sys.version.split()[0],
        "modelRevision": REVISION,
        "configuredRealAdapters": [
            "API via TestClient",
            "PostgreSQL migrations 001-007",
            "worker",
            "PaddleOCR",
            "PE-Core GPU",
        ],
        "substituted": {"Storage": "local disk", "translation": TRANSLATIONS},
        "crossReviewByHuy": "PENDING",
        "verified": [],
        "cases": [],
        "databaseRemoved": False,
    }
    created, worker = False, None
    run_dir = ROOT / "demo/private/pe-core-check" / run_id
    try:
        with httpx.Client(base_url=MODEL_URL, timeout=90, trust_env=False) as model:
            model_count(model, "a beach")
            report["verified"].append("Live model identity and tokenizer")
            with psycopg.connect(**admin_options, autocommit=True) as admin:
                admin.execute(
                    sql.SQL("CREATE DATABASE {} TEMPLATE template0").format(sql.Identifier(database))
                )
                created = True
            dsn = make_conninfo(**(admin_options | {"dbname": database}))
            password = "PeCheck9_" + secrets.token_urlsafe(18)
            settings = Settings(
                _env_file=None,
                app_env="test",
                database_url=None,
                test_database_url=dsn,
                test_database_schema=SCHEMA,
                demo_storage_limit_bytes=104857600,
                demo_account_a_password=password,
                demo_account_b_password=password,
                model_service_url=MODEL_URL,
                model_revision=REVISION,
                model_timeout_seconds=90,
                openai_api_key=None,
                supabase_url=None,
                supabase_service_role_key=None,
            )
            with psycopg.connect(**settings.connection_kwargs(), autocommit=True, row_factory=dict_row) as db:
                db.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(SCHEMA)))
                migrate.apply(db, ROOT / "db/migrations")
                seed_accounts(db, settings)
                report["databaseVersion"] = db.execute("SHOW server_version").fetchone()["server_version"]
                report["verified"].append("Fresh PostgreSQL database, migrations 001-007 and accounts")
            run_dir.mkdir(parents=True)
            storage = disk_storage(run_dir / "storage")
            app = create_app(
                settings,
                routers=(storage.router(),),
                gateways=Gateways(storage=storage, llm=FixedTranslation()),
            )
            # This process is a dedicated boundary test, independent of the caller's shell settings.
            os.environ["SEARCH_MAX_QUERY_TOKENS"] = "32"
            with TestClient(app, raise_server_exceptions=True) as api:
                login = api.post(
                    "/v1/auth/login",
                    json={"email": "demo.a@example.com", "password": password},
                )
                require(login.status_code == 200, "Test-account login failed.")
                headers = {"Authorization": "Bearer " + login.json()["accessToken"]}
                try:
                    actual = check_tokens(api, headers, model)
                    report["cases"].append({"id": "TC-U016-04", "result": "Passed", "actual": actual})
                except Exception as error:  # noqa: BLE001 - record a failed case and continue cleanup.
                    report["cases"].append(
                        {"id": "TC-U016-04", "result": "Failed", "actual": failure_detail(error)}
                    )
                with (
                    ocr_cache() as cache,
                    (run_dir / "worker.log").open("w", encoding="utf-8") as log,
                ):
                    env = {
                        **os.environ,
                        **cache,
                        "APP_ENV": "test",
                        "DATABASE_URL": "",
                        "TEST_DATABASE_URL": dsn,
                        "TEST_DATABASE_SCHEMA": SCHEMA,
                        "MODEL_SERVICE_URL": MODEL_URL,
                        "MODEL_REVISION": REVISION,
                        "MODEL_CHECKPOINT": "PE-Core-L14-336",
                        "MODEL_EMBEDDING_DIM": "1024",
                        "WORKER_MODEL_TIMEOUT_SECONDS": "90",
                        "PYTHONUTF8": "1",
                        "PYTHONPATH": str(ROOT / "services/worker"),
                    }
                    try:
                        worker = subprocess.Popen(
                            [
                                str(worker_python_path),
                                "-X",
                                "utf8",
                                str(Path(__file__).resolve()),
                                "--worker-storage",
                                str(storage.root),
                            ],
                            cwd=ROOT,
                            env=env,
                            stdout=log,
                            stderr=subprocess.STDOUT,
                        )
                        actual = check_content(api, headers, worker, timeout)
                        report["verified"].append("Upload, METADATA/OCR/EMBEDDING jobs and search")
                        report["cases"].append({"id": "TC-U016-01", "result": "Passed", "actual": actual})
                    except Exception as error:  # noqa: BLE001 - record a failed case and stop its worker.
                        report["cases"].append(
                            {
                                "id": "TC-U016-01",
                                "result": "Failed",
                                "actual": failure_detail(error),
                            }
                        )
                    finally:
                        stop_worker(worker)
    except Exception as error:  # noqa: BLE001 - sanitize setup errors before writing diagnostics.
        # Raw DB/network exceptions can include DSNs. Never write or print their messages.
        report["blockedBy"] = str(error) if isinstance(error, CheckError) else type(error).__name__
    finally:
        stop_worker(worker)
        if created:
            try:
                with psycopg.connect(**admin_options, autocommit=True) as admin:
                    admin.execute(sql.SQL("DROP DATABASE {}").format(sql.Identifier(database)))
                report["databaseRemoved"] = True
            except Exception:  # noqa: BLE001 - retain the test DB name for manual cleanup.
                report["cleanup"] = "Temporary test database retained: " + database
    for code in ("TC-U016-01", "TC-U016-04"):
        if not any(case["id"] == code for case in report["cases"]):
            report["cases"].append({"id": code, "result": "Blocked", "actual": "Check did not complete."})
    report["overall"] = (
        "Passed"
        if all(c["result"] == "Passed" for c in report["cases"])
        and "blockedBy" not in report
        and "cleanup" not in report
        else "Incomplete"
    )
    if run_dir.is_dir():
        report["privateWorkerLog"] = str((run_dir / "worker.log").relative_to(ROOT))
    # A connection failure before any case ran is a local diagnostic, not submission evidence.
    output = (
        run_dir / "results.json"
        if all(case["result"] == "Blocked" for case in report["cases"])
        else ROOT / "reports/Template3/evidence/pe-core" / (run_id + ".json")
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for case in report["cases"]:
        print(case["id"] + ": " + case["result"], flush=True)
    if "blockedBy" in report:
        print("Blocked: " + report["blockedBy"])
    print("Evidence: " + str(output.relative_to(ROOT)))
    return 0 if report["overall"] == "Passed" else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check-local",
        action="store_true",
        help="Check files/dependencies without connecting to services.",
    )
    parser.add_argument("--config", type=Path, default=config_path())
    parser.add_argument("--worker-python", type=Path, default=worker_python())
    parser.add_argument("--worker-timeout", type=int, default=900)
    parser.add_argument("--worker-storage", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    try:
        if args.worker_storage is not None:
            run_worker(args.worker_storage)
            return 0
        require(
            1 <= args.worker_timeout <= 1800,
            "Worker timeout must be between 1 and 1800 seconds.",
        )
        local_check(args.config, args.worker_python)
        if args.check_local:
            print("LOCAL_FILES_OK (DB and live model have not been checked)")
            return 0
        return execute(args.config, args.worker_python, args.worker_timeout)
    except Exception as error:  # noqa: BLE001 - CLI must not print credential-bearing exceptions.
        print(
            "Preparation blocked: " + (str(error) if isinstance(error, CheckError) else type(error).__name__)
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
