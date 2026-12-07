"""Local-only PostgreSQL test helper. Never uses a cloud/demo DATABASE_URL.

From the repository: python services/backend/tests/library/local_checks.py start-and-test
Requires Docker Desktop running. Credentials and data stay in ignored demo/private/local-db.
"""
from __future__ import annotations

import argparse
import json
import os
import secrets
import subprocess
import sys
import tempfile
import time
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[4]
PRIVATE = ROOT / "demo/private/local-db"
CONFIG = PRIVATE / "connection.json"
NAME = "group10-phuc-test-db"
IMAGE = "supabase/postgres:17.6.1.136"
LABEL = "vn.group10.purpose=library-test-db"
PORT = 55432
DB_USER = "supabase_admin"


def docker(*args, timeout=30, check=True):
    try:
        result = subprocess.run(["docker", *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        raise RuntimeError("Docker command unavailable or timed out. Open Docker Desktop first.") from None
    if check and result.returncode:
        # Arguments carry no password. Do not echo environment/connection config.
        raise RuntimeError("Docker did not complete the operation: " + result.stderr.strip()[:400])
    return result


def inspect_owned():
    result = docker("inspect", NAME, check=False)
    if result.returncode:
        error = result.stderr.casefold()
        if "no such object:" in error or "no such container:" in error:
            return None
        raise RuntimeError("Cannot inspect the local DB container: " + result.stderr.strip()[:400])
    info = json.loads(result.stdout)[0]
    labels = info.get("Config", {}).get("Labels", {}) or {}
    if labels.get("vn.group10.purpose") != "library-test-db":
        raise RuntimeError("Container name is used by another workload; refusing to modify it.")
    if info["Config"]["Image"] != IMAGE:
        raise RuntimeError("Existing test container uses a different image; inspect manually.")
    bindings = info.get("HostConfig", {}).get("PortBindings", {}).get("5432/tcp") or []
    if not bindings or any(x.get("HostIp") != "127.0.0.1" or x.get("HostPort") != str(PORT) for x in bindings):
        raise RuntimeError("Existing test container has unexpected port bindings.")
    return info


def configure():
    PRIVATE.mkdir(parents=True, exist_ok=True)
    if CONFIG.exists():
        conf = json.loads(CONFIG.read_text(encoding="utf-8"))
        if conf.get("container") != NAME or conf.get("port") != PORT or conf.get("database") != "group10_test":
            raise RuntimeError("Local connection file does not match this test helper.")
        return conf
    conf = {"container": NAME, "port": PORT, "database": "group10_test", "password": secrets.token_urlsafe(32)}
    CONFIG.write_text(json.dumps(conf, indent=2) + "\n", encoding="utf-8")
    return conf


def data_directory(conf):
    name = conf.get("dataDirectory", "data")
    if not isinstance(name, str) or Path(name).name != name or name in (".", ".."):
        raise RuntimeError("Invalid local data directory name.")
    path = (PRIVATE / name).resolve()
    if not path.is_relative_to(PRIVATE.resolve()):
        raise RuntimeError("Local data directory escaped the private test directory.")
    return path


def container_environment(conf):
    # Supabase's init migration connects as supabase_admin. Match initdb and libpq settings.
    return "\n".join([
        f"POSTGRES_USER={DB_USER}", "POSTGRES_DB=group10_test",
        "POSTGRES_PASSWORD=" + conf["password"], "PGPASSWORD=" + conf["password"],
        f"PGUSER={DB_USER}", "PGDATABASE=group10_test", "POSTGRES_PORT=5432", "PGPORT=5432",
        "JWT_SECRET=" + secrets.token_urlsafe(40), "JWT_EXP=3600", "",
    ])


def repair_failed_initialization():
    """Rename only the stopped, helper-owned container with the confirmed wrong init user.

    Old container and its bind-mounted data stay untouched. A fresh data directory is selected.
    """
    info = inspect_owned()
    if info is None:
        return
    if info.get("State", {}).get("Running"):
        raise RuntimeError("Refusing to repair a running DB. Inspect its status first.")
    env = info.get("Config", {}).get("Env", [])
    if "POSTGRES_USER=postgres" not in env:
        raise RuntimeError("This repair is only for the known initial POSTGRES_USER=postgres failure.")
    conf = configure()
    data_directory(conf)  # Validate the old directory before changing any container state.
    suffix = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ") + "-" + secrets.token_hex(2)
    backup = NAME + "-init-failed-" + suffix
    backup_config = PRIVATE / ("connection-before-repair-" + suffix + ".json")
    backup_config.write_text(json.dumps(conf, indent=2) + "\n", encoding="utf-8")
    conf["dataDirectory"] = "data-repair-" + suffix
    data_directory(conf)
    docker("rename", NAME, backup)
    CONFIG.write_text(json.dumps(conf, indent=2) + "\n", encoding="utf-8")
    print("Preserved failed container as " + backup + "; old data retained.")


def start_database():
    docker("version", "--format", "{{.Server.Version}}", timeout=15)
    conf = configure()
    info = inspect_owned()
    if info is None:
        data = data_directory(conf)
        data.mkdir(exist_ok=True)
        if any(data.iterdir()):
            raise RuntimeError("Data directory is not empty but container is absent; inspect manually before reusing it.")
        env_file = PRIVATE / "container.env"
        env_file.write_text(container_environment(conf), encoding="utf-8")
        print("Starting local test DB; first run may download the pinned PostgreSQL image.", flush=True)
        docker("run", "--detach", "--name", NAME, "--label", LABEL,
               "--publish", f"127.0.0.1:{PORT}:5432", "--env-file", str(env_file),
               "--mount", f"type=bind,source={data.resolve()},target=/var/lib/postgresql/data",
               "--shm-size", "128m", "--memory", "2g", IMAGE,
               "postgres", "-c", "config_file=/etc/postgresql/postgresql.conf", timeout=900)
    elif "POSTGRES_USER=postgres" in info.get("Config", {}).get("Env", []):
        raise RuntimeError("Existing container has the old init-user configuration; run repair-init-and-test once.")
    elif not info.get("State", {}).get("Running"):
        docker("start", NAME)
    deadline = time.monotonic() + 120
    while time.monotonic() < deadline:
        result = docker("exec", NAME, "pg_isready", "-h", "127.0.0.1", "-U", DB_USER, "-d", "group10_test", check=False)
        if result.returncode == 0:
            sql = "CREATE SCHEMA IF NOT EXISTS extensions; CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA extensions; CREATE EXTENSION IF NOT EXISTS postgis WITH SCHEMA extensions; SELECT extname, extversion FROM pg_extension WHERE extname IN ('vector','postgis');"
            result = docker("exec", NAME, "psql", "-h", "127.0.0.1", "-U", DB_USER, "-d", "group10_test", "-v", "ON_ERROR_STOP=1", "-c", sql)
            print(result.stdout.strip())
            print(f"Local DB ready on 127.0.0.1:{PORT}/group10_test (credentials kept private).")
            return conf
        state = docker("inspect", "--format", "{{.State.Running}}", NAME, check=False)
        if state.returncode == 0 and state.stdout.strip().casefold() == "false":
            raise RuntimeError("Local DB container exited during initialization. Read: docker logs --tail 80 " + NAME)
        time.sleep(2)
    raise RuntimeError("Local DB did not become ready within 120 seconds; inspect Docker logs locally.")


def tests(conf):
    deps = ROOT.parents[1] / "agent-review-env/deps"
    if not (deps / "pytest/__init__.py").exists():
        raise RuntimeError("Review test dependencies missing. Use the service virtual environment or install pytest/psycopg into the documented review directory first.")
    dsn = f"postgresql://{DB_USER}:{quote(conf['password'], safe='')}@127.0.0.1:{PORT}/group10_test"
    env = os.environ.copy()
    # Fixed dedicated local DB; no user-supplied live DSN is read or printed.
    env.update(WORKER_TEST_DATABASE_URL=dsn, LIBRARY_TEST_DATABASE_URL=dsn, APP_ENV="test")
    env.pop("LIBRARY_TEST_USE_CORE_REQUESTS", None)
    # Fresh directories avoid inherited Temp permissions and keep Windows paths short.
    # pytest may clear --basetemp, so never point it at a reused or user-owned directory.
    temp_root = ROOT.parents[1] / "agent-review-env/t"
    temp_root.mkdir(parents=True, exist_ok=True)
    exit_code = 0
    for relative, target in [("services/worker", "tests"), ("services/backend", "tests/library")]:
        print(f"Testing {relative} (real local PostgreSQL; fake Storage/model/OCR where specified)...", flush=True)
        basetemp = tempfile.mkdtemp(prefix=relative.rsplit("/", 1)[-1][0] + "-", dir=temp_root)
        args = [target, "-q", "-p", "no:cacheprovider", "--basetemp", basetemp]
        code = "import sys; sys.path.insert(0," + repr(str(deps)) + "); import pytest; raise SystemExit(pytest.main(" + repr(args) + "))"
        result = subprocess.run([sys.executable, "-X", "utf8", "-c", code], cwd=ROOT / relative, env=env)
        exit_code = max(exit_code, result.returncode)
    return exit_code


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["start-and-test", "repair-init-and-test", "start", "test", "status", "stop"])
    args = parser.parse_args()
    try:
        if args.command == "status":
            info = inspect_owned()
            print("running" if info and info.get("State", {}).get("Running") else "not running")
            return 0
        if args.command == "stop":
            if inspect_owned() is not None:
                docker("stop", NAME)
            print("Stopped only the named test DB; data retained.")
            return 0
        if args.command == "test":
            if not CONFIG.exists() or inspect_owned() is None:
                raise RuntimeError("Start the dedicated local test database first.")
            return tests(configure())
        if args.command == "repair-init-and-test":
            repair_failed_initialization()
        conf = start_database()
        return tests(conf) if args.command in ("start-and-test", "repair-init-and-test") else 0
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
