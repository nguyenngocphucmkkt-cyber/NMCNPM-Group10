"""Safety guards for the local DB helper; Docker is mocked, no database is started."""
import ast
import json
from pathlib import Path
from types import SimpleNamespace

import local_checks
import pytest


def test_docker_permission_error_is_not_reported_as_missing_container(monkeypatch):
    monkeypatch.setattr(local_checks, "docker", lambda *a, **kw: SimpleNamespace(returncode=1, stderr="permission denied while connecting to Docker API", stdout=""))
    with pytest.raises(RuntimeError, match="Cannot inspect"):
        local_checks.inspect_owned()


def test_existing_container_with_wrong_owner_label_is_rejected(monkeypatch):
    data = [{"Config": {"Image": local_checks.IMAGE, "Labels": {"vn.group10.purpose": "someone-else"}}}]
    monkeypatch.setattr(local_checks, "docker", lambda *a, **kw: SimpleNamespace(returncode=0, stdout=json.dumps(data)))
    with pytest.raises(RuntimeError, match="another workload"):
        local_checks.inspect_owned()


def test_public_port_binding_is_rejected_even_when_label_matches(monkeypatch):
    data = [{"Config": {"Image": local_checks.IMAGE, "Labels": {"vn.group10.purpose": "library-test-db"}}, "HostConfig": {"PortBindings": {"5432/tcp": [{"HostIp": "0.0.0.0", "HostPort": str(local_checks.PORT)}]}}}]
    monkeypatch.setattr(local_checks, "docker", lambda *a, **kw: SimpleNamespace(returncode=0, stdout=json.dumps(data)))
    with pytest.raises(RuntimeError, match="port bindings"):
        local_checks.inspect_owned()


@pytest.mark.parametrize("message", [
    "error: no such object: group10-phuc-test-db",
    "Error: No such object: group10-phuc-test-db",
    "Error response from daemon: No such container: group10-phuc-test-db",
    "ERROR: NO SUCH CONTAINER: group10-phuc-test-db",
])
def test_missing_container_is_expected_on_first_run(monkeypatch, message):
    monkeypatch.setattr(local_checks, "docker", lambda *a, **kw: SimpleNamespace(returncode=1, stderr=message, stdout="[]"))
    assert local_checks.inspect_owned() is None



def test_supabase_init_and_client_users_are_consistent():
    env = dict(line.split("=", 1) for line in local_checks.container_environment({"password": "test-only"}).splitlines() if line)
    assert env["POSTGRES_USER"] == env["PGUSER"] == "supabase_admin"
    assert env["POSTGRES_DB"] == env["PGDATABASE"] == "group10_test"
    assert env["POSTGRES_PASSWORD"] == env["PGPASSWORD"] == "test-only"


def test_repair_preserves_old_data_and_renames_only_failed_owned_container(monkeypatch, tmp_path):
    private = tmp_path / "private"
    private.mkdir()
    original_data = private / "data"
    original_data.mkdir()
    (original_data / "keep.txt").write_text("old data remains", encoding="utf-8")
    config = private / "connection.json"
    conf = {"container": local_checks.NAME, "port": local_checks.PORT, "database": "group10_test", "password": "test-only"}
    config.write_text(json.dumps(conf), encoding="utf-8")
    monkeypatch.setattr(local_checks, "PRIVATE", private)
    monkeypatch.setattr(local_checks, "CONFIG", config)
    monkeypatch.setattr(local_checks, "inspect_owned", lambda: {"State": {"Running": False}, "Config": {"Env": ["POSTGRES_USER=postgres"]}})
    calls = []
    monkeypatch.setattr(local_checks, "docker", lambda *args, **kwargs: calls.append(args))
    local_checks.repair_failed_initialization()
    assert len(calls) == 1 and calls[0][:2] == ("rename", local_checks.NAME)
    assert calls[0][2].startswith(local_checks.NAME + "-init-failed-")
    assert (original_data / "keep.txt").read_text(encoding="utf-8") == "old data remains"
    after = json.loads(config.read_text(encoding="utf-8"))
    assert after["dataDirectory"].startswith("data-repair-")
    assert after["password"] == conf["password"]
    assert len(list(private.glob("connection-before-repair-*.json"))) == 1


def test_repair_refuses_running_database(monkeypatch):
    monkeypatch.setattr(local_checks, "inspect_owned", lambda: {"State": {"Running": True}})
    with pytest.raises(RuntimeError, match="running DB"):
        local_checks.repair_failed_initialization()


def test_data_directory_cannot_escape_private_root(monkeypatch, tmp_path):
    monkeypatch.setattr(local_checks, "PRIVATE", tmp_path)
    with pytest.raises(RuntimeError, match="directory"):
        local_checks.data_directory({"dataDirectory": "../other"})


def test_database_exit_is_reported_without_waiting_full_timeout(monkeypatch):
    monkeypatch.setattr(local_checks, "configure", lambda: {"password": "test-only"})
    monkeypatch.setattr(local_checks, "inspect_owned", lambda: {"State": {"Running": True}, "Config": {"Env": ["POSTGRES_USER=supabase_admin"]}})
    def fake_docker(*args, **kwargs):
        if args[0] == "exec":
            return SimpleNamespace(returncode=1, stdout="", stderr="not running")
        return SimpleNamespace(returncode=0, stdout="false", stderr="")
    monkeypatch.setattr(local_checks, "docker", fake_docker)
    monkeypatch.setattr(local_checks.time, "sleep", lambda *args: pytest.fail("Should fail before waiting"))
    with pytest.raises(RuntimeError, match="exited during initialization"):
        local_checks.start_database()


def test_test_runner_uses_fresh_private_temp_for_each_suite_and_run(monkeypatch, tmp_path):
    root = tmp_path / "outer" / "repo"
    deps = tmp_path / "agent-review-env" / "deps"
    (deps / "pytest").mkdir(parents=True)
    (deps / "pytest/__init__.py").touch()
    temp_root = tmp_path / "agent-review-env/t"
    temp_root.mkdir()
    sentinel = temp_root / "keep.txt"
    sentinel.write_text("existing user data", encoding="utf-8")
    monkeypatch.setattr(local_checks, "ROOT", root)
    monkeypatch.setenv("LIBRARY_TEST_USE_CORE_REQUESTS", "1")
    calls = []

    def fake_run(command, **kwargs):
        script = ast.parse(command[-1])
        pytest_main = next(node for node in ast.walk(script) if isinstance(node, ast.Call)
                           and isinstance(node.func, ast.Attribute) and node.func.attr == "main")
        args = ast.literal_eval(pytest_main.args[0])
        directory = Path(args[args.index("--basetemp") + 1])
        assert directory.parent == temp_root
        assert directory.is_dir() and not list(directory.iterdir())
        assert "LIBRARY_TEST_USE_CORE_REQUESTS" not in kwargs["env"]
        calls.append((directory, args[0]))
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(local_checks.subprocess, "run", fake_run)
    assert local_checks.tests({"password": "test-only"}) == 0
    assert local_checks.tests({"password": "test-only"}) == 0
    assert len({path for path, _ in calls}) == 4
    assert [target for _, target in calls] == ["tests", "tests/library"] * 2
    assert sentinel.read_text(encoding="utf-8") == "existing user data"
