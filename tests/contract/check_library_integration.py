"""Run the library wiring preview without checking out or modifying the other owner's code."""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import httpx

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "services/backend"))

from api.core.config import Settings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", default="origin/feature/phuc-library-contract")
    parser.add_argument("--live-storage", action="store_true")
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
    )
    args = parser.parse_args()
    sha = subprocess.check_output(
        ["git", "rev-parse", args.ref + "^{commit}"], cwd=ROOT, text=True
    ).strip()
    settings = Settings(app_env="test")
    options = settings.connection_kwargs()
    mode = "library-storage-live" if args.live_storage else "library-preview"
    output = (
        args.output or ROOT / f"reports/Template3/evidence/auth-backend/{mode}.json"
    )
    environment = dict(os.environ)
    environment.update(
        {
            "APP_ENV": "test",
            "TEST_DATABASE_URL": settings.test_database_url.get_secret_value(),
            "DATABASE_URL": settings.database_url.get_secret_value()
            if settings.database_url
            else "",
            "TEST_DATABASE_SCHEMA": "test_library_preview",
            "DATABASE_SSL_ROOT_CERT": options.get("sslrootcert", ""),
        }
    )
    if args.live_storage:
        if not settings.supabase_url or not settings.supabase_service_role_key:
            parser.error("Configure Storage URL/server key in local .env first.")
        key = settings.supabase_service_role_key.get_secret_value()
        headers = {"apikey": key}
        if not key.startswith("sb_secret_"):
            headers["Authorization"] = "Bearer " + key
        response = httpx.get(
            settings.supabase_url.rstrip("/")
            + "/storage/v1/bucket/"
            + settings.storage_bucket,
            headers=headers,
            timeout=15,
        )
        if response.status_code != 200 or response.json().get("public") is not False:
            parser.error("Storage test bucket must exist and be private.")
        environment.update(
            {
                "SUPABASE_URL": settings.supabase_url,
                "SUPABASE_SERVICE_ROLE_KEY": key,
                "TEST_STORAGE_BUCKET": settings.storage_bucket,
                "STORAGE_BUCKET": Settings(app_env="live").storage_bucket,
                "LIBRARY_LIVE_STORAGE": "1",
            }
        )
    details = None
    with tempfile.TemporaryDirectory(prefix="group10-library-") as directory:
        snapshot = Path(directory)
        backend = snapshot / "services/backend"
        shutil.copytree(
            ROOT / "services/backend/api",
            backend / "api",
            ignore=shutil.ignore_patterns("__pycache__"),
        )
        shutil.copytree(ROOT / "db/migrations", snapshot / "db/migrations")
        shutil.copytree(
            ROOT / "demo/fixtures/accounts", snapshot / "demo/fixtures/accounts"
        )
        names = subprocess.check_output(
            [
                "git",
                "ls-tree",
                "-r",
                "--name-only",
                sha,
                "services/backend/api/library/",
                "db/migrations/003_library.sql",
            ],
            cwd=ROOT,
            text=True,
        ).splitlines()
        for name in names:
            path = snapshot / name
            assert path.resolve().is_relative_to(snapshot)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(
                subprocess.check_output(["git", "show", sha + ":" + name], cwd=ROOT)
            )
        test_name = (
            "library_storage_live.py" if args.live_storage else "library_preview.py"
        )
        test_path = snapshot / "tests" / test_name
        test_path.parent.mkdir()
        shutil.copyfile(ROOT / "tests/contract" / test_name, test_path)
        environment["LIBRARY_STORAGE_EVIDENCE_PATH"] = str(
            snapshot / "storage-checks.json"
        )
        (test_path.parent / "conftest.py").write_text(
            'pytest_plugins = ["group10_db_fixtures"]\n'
        )
        environment["PYTHONPATH"] = os.pathsep.join(
            [str(backend), str(ROOT / "tests/contract")]
        )
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                "-q",
                str(test_path),
                "--tb=short",
                "-o",
                "markers=integration: PostgreSQL integration check",
            ],
            cwd=snapshot,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
            timeout=300,
        )
        details_path = snapshot / "storage-checks.json"
        if args.live_storage and details_path.is_file():
            details = json.loads(details_path.read_text(encoding="utf-8"))
    log = result.stdout + result.stderr
    for credential in [
        environment["TEST_DATABASE_URL"],
        environment["DATABASE_URL"],
        environment.get("SUPABASE_SERVICE_ROLE_KEY", ""),
    ]:
        if credential:
            log = log.replace(credential, "[REDACTED_DSN]")
    log = re.sub(r"https://[^\s\"'<>]*[?][^\s\"'<>]*", "[REDACTED_SIGNED_URL]", log)
    report = {
        "recordedAt": datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).isoformat(),
        "baseCommit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "libraryCommit": sha,
        "workingTreeDirty": bool(
            subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT)
        ),
        "mainSha256": hashlib.sha256(
            (ROOT / "services/backend/api/main.py").read_bytes()
        ).hexdigest(),
        "scope": (
            "real Backend auth/PostgreSQL/library API via in-process TestClient; real Supabase Storage HTTPS; no worker/model/Android"
            if args.live_storage
            else "real Backend auth/PostgreSQL/library router; FAKE Storage; no worker/model/Android"
        ),
        "exitCode": result.returncode,
        "log": log,
    }
    if args.live_storage:
        report["storageChecks"] = details
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(log)
    print("Evidence:", output)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
