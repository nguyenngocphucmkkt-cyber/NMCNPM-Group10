import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from api.core import config
from api.core.config import SearchRuntimeSettings, Settings, load_settings
from api.main import create_app
from api.search import store
from api.search.service import AccountBudget
from api.search.types import Criteria, Failure


@pytest.fixture(autouse=True)
def isolated_configuration(monkeypatch):
    for name in {*Settings.model_fields, *SearchRuntimeSettings.model_fields}:
        monkeypatch.delenv(name.upper(), raising=False)


class RecordingDatabase:
    def execute(self, query, args):
        self.args = args
        return []


def test_default_app_uses_dotenv_for_search_and_keeps_secrets_out_of_environment(
    tmp_path, monkeypatch
):
    (tmp_path / ".env").write_text(
        "APP_ENV=test\n"
        "SEARCH_MIN_COSINE=0.99\n"
        "SEARCH_PAGE_SIZE=2\n"
        "REQUEST_RATE_LIMIT_PER_MINUTE=1\n"
        "DEMO_ACCOUNT_A_PASSWORD=private-test-value\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(config, "REPO_ROOT", tmp_path)
    with TestClient(create_app(pool=object())) as client:
        assert client.get("/health/live").status_code == 200
        assert (
            client.app.state.settings.demo_account_a_password.get_secret_value()
            == "private-test-value"
        )
        db = RecordingDatabase()
        store.rank(db, uuid4(), Criteria(contentText="audit"), [1.0], "model", "revision")
        assert db.args[-1] == 0.99
        rows = [(uuid4(), index, True) for index in range(1, 4)]
        page = store.partition(uuid4(), "COMPLETE", [], rows, 0)
        assert len(page["items"]) == page["nextOffset"] == 2
        budget, owner = AccountBudget(), uuid4()
        with budget.turn(owner):
            pass
        with pytest.raises(Failure) as error, budget.turn(owner):
            pass
        assert error.value.code == "RATE_LIMITED"
    assert "DEMO_ACCOUNT_A_PASSWORD" not in os.environ


def test_environment_overrides_dotenv_for_both_consumers(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text("API_PORT=8001\nSEARCH_MIN_COSINE=0.99\n", encoding="utf-8")
    monkeypatch.setenv("API_PORT", "8012")
    monkeypatch.setenv("SEARCH_MIN_COSINE", "0.75")
    assert load_settings(env_file=env_file).api_port == 8012
    db = RecordingDatabase()
    store.rank(db, uuid4(), Criteria(contentText="audit"), [1.0], "model", "revision")
    assert db.args[-1] == 0.75


def test_empty_environment_value_uses_dotenv_and_missing_file_uses_defaults(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text("SEARCH_PAGE_SIZE=2\n", encoding="utf-8")
    monkeypatch.setenv("SEARCH_PAGE_SIZE", "")
    load_settings(env_file=env_file)
    assert os.environ["SEARCH_PAGE_SIZE"] == "2"
    monkeypatch.delenv("SEARCH_PAGE_SIZE")
    load_settings(env_file=tmp_path / "missing.env")
    assert os.environ["SEARCH_PAGE_SIZE"] == "30"


@pytest.mark.parametrize(
    "name,value",
    [
        ("SEARCH_MIN_COSINE", "nan"),
        ("SEARCH_MIN_COSINE", "1.01"),
        ("SEARCH_MIN_COSINE", "-1.01"),
        ("SEARCH_RRF_K", "0"),
        ("SEARCH_MAX_RESULTS", "101"),
        ("SEARCH_PAGE_SIZE", "0"),
        ("SEARCH_PAGE_SIZE", "31"),
        ("SEARCH_HISTORY_LIMIT", "11"),
        ("SEARCH_MAX_QUERY_TOKENS", "33"),
        ("REQUEST_RATE_LIMIT_PER_MINUTE", "0"),
        ("REQUEST_MAX_RUNNING", "2"),
    ],
)
def test_invalid_runtime_configuration_fails_before_export(tmp_path, name, value):
    env_file = tmp_path / ".env"
    env_file.write_text(f"SEARCH_MIN_COSINE=0.99\n{name}={value}\n", encoding="utf-8")
    with pytest.raises(ValueError, match=name.lower()):
        load_settings(env_file=env_file)
    assert "SEARCH_MIN_COSINE" not in os.environ


def test_validation_does_not_print_private_or_invalid_input(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "DATABASE_URL=postgresql://user:PRIVATE_PASSWORD@localhost/demo\n"
        "SEARCH_PAGE_SIZE=PRIVATE_INVALID_VALUE\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError) as error:
        load_settings(env_file=env_file)
    assert "PRIVATE_PASSWORD" not in str(error.value)
    assert "PRIVATE_INVALID_VALUE" not in str(error.value)


@pytest.mark.parametrize(
    "live_url,test_url",
    [
        ("postgresql://localhost/demo", "postgresql://other@LOCALHOST/demo"),
        ("postgresql://localhost/demo", "postgresql://localhost.:5432/demo"),
        ("postgresql://demo@localhost", "postgresql://test@localhost"),
    ],
)
def test_same_db_alias_still_requires_test_schema(live_url, test_url):
    with pytest.raises(ValueError, match="tách"):
        Settings(
            _env_file=None,
            database_url=live_url,
            test_database_url=test_url,
        ).connection_kwargs()


@pytest.mark.parametrize(
    "schema", [None, "public", "test_x,public", "test_x -c search_path=public"]
)
def test_shared_demo_db_rejects_missing_or_unsafe_test_schema(schema):
    with pytest.raises(ValueError):
        Settings(
            _env_file=None,
            database_url="postgresql://localhost/demo",
            test_database_url="postgresql://localhost/demo",
            test_database_schema=schema,
        ).connection_kwargs()


def test_separate_test_database_can_use_public_schema():
    options = Settings(
        _env_file=None,
        database_url="postgresql://localhost/demo",
        test_database_url="postgresql://localhost/test",
    ).connection_kwargs()
    assert options["dbname"] == "test"
    assert options["options"].endswith("search_path=public,extensions")


def test_clean_start_uses_calibrated_search_threshold(tmp_path, monkeypatch):
    monkeypatch.delenv("SEARCH_MIN_COSINE", raising=False)
    load_settings(env_file=tmp_path / "no-env-file")
    assert float(os.environ["SEARCH_MIN_COSINE"]) == 0.16
