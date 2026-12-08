import pytest

from api.core.config import Settings
from api.core.requests import canonical_input


def test_profile_test_does_not_fall_back_to_live(monkeypatch):
    monkeypatch.delenv("TEST_DATABASE_URL", raising=False)
    with pytest.raises(ValueError, match="TEST_DATABASE_URL"):
        Settings(_env_file=None, database_url="postgresql://localhost/demo").connection_kwargs()


def test_test_profile_cannot_alias_live_db():
    with pytest.raises(ValueError, match="tách"):
        Settings(
            _env_file=None,
            database_url="postgresql://one@localhost/demo?sslmode=require",
            test_database_url="postgresql://two@localhost/demo",
        ).connection_kwargs()


def test_live_requires_verified_tls():
    with pytest.raises(ValueError, match="verify-full"):
        Settings(
            _env_file=None, app_env="live", database_url="postgresql://localhost/demo"
        ).connection_kwargs()


def test_shared_db_requires_explicit_test_schema_and_no_public_fallback():
    options = Settings(
        _env_file=None,
        database_url="postgresql://localhost/demo",
        test_database_url="postgresql://localhost/demo",
        test_database_schema="test_group10",
    ).connection_kwargs()
    assert "search_path=test_group10,extensions" in options["options"]
    assert "public" not in options["options"]


def test_schema_name_cannot_inject_connection_options():
    with pytest.raises(ValueError, match="TEST_DATABASE_SCHEMA"):
        Settings(
            _env_file=None,
            test_database_url="postgresql://localhost/test",
            test_database_schema="test_x -c search_path=public",
        ).connection_kwargs()


def test_bucket_is_selected_by_profile():
    common = {"_env_file": None, "storage_bucket": "photos", "test_storage_bucket": "photos-test"}
    assert Settings(app_env="live", **common).storage_bucket == "photos"
    assert Settings(app_env="test", **common).storage_bucket == "photos-test"


def test_test_profile_rejects_live_bucket():
    with pytest.raises(ValueError, match="Bucket test"):
        Settings(
            _env_file=None, app_env="test", storage_bucket="photos", test_storage_bucket="photos"
        )


def test_configuration_error_does_not_include_input_values():
    with pytest.raises(ValueError, match="Bucket test") as error:
        Settings(
            _env_file=None,
            database_url="postgresql://user:DO_NOT_LOG@localhost/demo",
            storage_bucket="photos",
            test_storage_bucket="photos",
        )
    assert "input_value=" not in str(error.value)
    assert "DO_NOT_LOG" not in str(error.value)


def test_canonical_input_ignores_key_order_but_not_operation_or_value():
    first = canonical_input("create", {"a": 1, "b": 2})
    assert first == canonical_input("create", {"b": 2, "a": 1})
    assert first[1] != canonical_input("delete", {"a": 1, "b": 2})[1]
    assert first[1] != canonical_input("create", {"a": 1, "b": 3})[1]


def test_raw_auth_secrets_cannot_be_saved_as_business_input():
    with pytest.raises(ValueError, match="bí mật"):
        canonical_input("login", {"nested": {"refreshToken": "test-secret"}})
