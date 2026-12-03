from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

import pytest

from api.auth.service import refresh
from api.core.errors import ApiError
from api.core.security import token_hash

pytestmark = pytest.mark.integration


def test_login_me_and_owner(client, auth_header, tokens):
    me = client.get("/v1/me", headers=auth_header)
    assert me.status_code == 200
    assert me.json()["email"] == "demo.a@example.com"
    assert me.json()["hasPassword"] is True
    assert me.headers["cache-control"] == "no-store"
    access = datetime.fromisoformat(tokens["accessExpiresAt"])
    hard = datetime.fromisoformat(tokens["refreshExpiresAt"])
    assert timedelta(days=6) < hard - access < timedelta(days=7)
    assert access.utcoffset() == timedelta(hours=7)


@pytest.mark.parametrize(
    "email,password", [("demo.a@example.com", "wrong"), ("missing@example.com", "wrong")]
)
def test_bad_login_is_generic_and_creates_no_session(client, pool, email, password):
    response = client.post("/v1/auth/login", json={"email": email, "password": password})
    assert response.status_code == 401
    assert response.json() == {
        "code": "INVALID_CREDENTIALS",
        "message": "Email hoặc mật khẩu không đúng.",
        "retryable": False,
    }
    with pool.connection() as conn:
        assert conn.execute("SELECT count(*) AS n FROM sessions").fetchone()["n"] == 0


def test_validation_never_echoes_password(client):
    response = client.post(
        "/v1/auth/login", json={"email": "invalid", "password": "secret-that-must-not-appear"}
    )
    assert response.status_code == 422
    assert "secret-that" not in response.text
    assert set(response.json()) == {"code", "message", "retryable"}


@pytest.mark.parametrize("body", [{}, {"email": "", "password": ""}])
def test_required_login_fields_are_rejected(client, body):
    response = client.post("/v1/auth/login", json=body)
    assert response.status_code == 422
    assert response.json()["code"] == "INVALID_INPUT"


def test_refresh_rotates_both_tokens_without_extending_session(client, auth_header, tokens, pool):
    response = client.post("/v1/auth/refresh", json={"refreshToken": tokens["refreshToken"]})
    assert response.status_code == 200
    fresh = response.json()
    assert fresh["sessionId"] == tokens["sessionId"]
    assert fresh["refreshExpiresAt"] == tokens["refreshExpiresAt"]
    assert fresh["accessToken"] != tokens["accessToken"]
    assert fresh["refreshToken"] != tokens["refreshToken"]
    assert client.get("/v1/me", headers=auth_header).status_code == 401
    assert (
        client.get(
            "/v1/me", headers={"Authorization": "Bearer " + fresh["accessToken"]}
        ).status_code
        == 200
    )
    with pool.connection() as conn:
        session = conn.execute("SELECT * FROM sessions").fetchone()
        rows = conn.execute("SELECT * FROM session_refresh_tokens").fetchall()
    assert session["access_token_hash"] == token_hash(fresh["accessToken"])
    assert sum(row["used_at"] is None for row in rows) == 1
    assert all(
        row["token_hash"] not in {tokens["refreshToken"], fresh["refreshToken"]} for row in rows
    )


def test_reused_refresh_commits_revocation_despite_401(client, tokens):
    fresh = client.post("/v1/auth/refresh", json={"refreshToken": tokens["refreshToken"]}).json()
    replay = client.post("/v1/auth/refresh", json={"refreshToken": tokens["refreshToken"]})
    assert replay.status_code == 401
    assert replay.json()["code"] == "REFRESH_TOKEN_REUSED"
    assert (
        client.get(
            "/v1/me", headers={"Authorization": "Bearer " + fresh["accessToken"]}
        ).status_code
        == 401
    )


def test_concurrent_refresh_only_one_succeeds_then_session_revoked(pool, tokens):
    def attempt():
        with pool.connection() as conn:
            try:
                return refresh(conn, tokens["refreshToken"])
            except ApiError as error:
                return error.code

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(lambda _: attempt(), range(2)))
    assert sum(result == "REFRESH_TOKEN_REUSED" for result in results) == 1
    with pool.connection() as conn:
        assert conn.execute("SELECT is_revoked FROM sessions").fetchone()["is_revoked"]


def test_logout_revokes_access_and_refresh(client, auth_header, tokens):
    assert client.post("/v1/auth/logout", headers=auth_header).json() == {"loggedOut": True}
    assert client.get("/v1/me", headers=auth_header).status_code == 401
    assert (
        client.post("/v1/auth/refresh", json={"refreshToken": tokens["refreshToken"]}).status_code
        == 401
    )


def test_expired_access_is_rejected_but_refresh_remains_possible(client, auth_header, tokens, pool):
    with pool.connection() as conn:
        conn.execute(
            "UPDATE sessions SET created_at = created_at - interval '1 hour', access_expires_at = clock_timestamp() - interval '1 second', refresh_expires_at = refresh_expires_at - interval '1 hour'"
        )
    assert client.get("/v1/me", headers=auth_header).status_code == 401
    assert (
        client.post("/v1/auth/refresh", json={"refreshToken": tokens["refreshToken"]}).status_code
        == 200
    )


def test_expired_refresh_is_rejected(client, tokens, pool):
    with pool.connection() as conn, conn.transaction():
        conn.execute(
            "UPDATE sessions SET created_at = created_at - interval '8 days', access_expires_at = access_expires_at - interval '8 days', refresh_expires_at = refresh_expires_at - interval '8 days'"
        )
        conn.execute(
            "UPDATE session_refresh_tokens SET created_at = created_at - interval '8 days', expires_at = expires_at - interval '8 days'"
        )
    assert (
        client.post("/v1/auth/refresh", json={"refreshToken": tokens["refreshToken"]}).status_code
        == 401
    )


def test_refresh_storage_failure_keeps_previous_token_unused(pool, tokens, monkeypatch):
    from api.auth import service

    def fail_write(*args):
        raise RuntimeError("simulated persistence failure")

    monkeypatch.setattr(service, "_insert_refresh", fail_write)
    with pool.connection() as conn:
        with pytest.raises(RuntimeError):
            service.refresh(conn, tokens["refreshToken"])
        previous = conn.execute(
            "SELECT used_at FROM session_refresh_tokens WHERE token_hash = %s",
            (token_hash(tokens["refreshToken"]),),
        ).fetchone()
        assert previous["used_at"] is None
        assert conn.execute("SELECT access_token_hash FROM sessions").fetchone()[
            "access_token_hash"
        ] == token_hash(tokens["accessToken"])
