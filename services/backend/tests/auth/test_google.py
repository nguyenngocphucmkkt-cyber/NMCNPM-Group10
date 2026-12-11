from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest
from api.auth.google_identity import GoogleIdentity
from api.auth.models import GoogleLinkInput, LinkRequiredResponse
from api.auth.registration import RegistrationService
from api.core.errors import ApiError
from api.main import create_app
from fastapi.testclient import TestClient
from psycopg.types.json import Jsonb

pytestmark = pytest.mark.integration


class VerifiedGoogle:
    """Offline Google proof; real signature verification has its own cryptographic tests."""

    def __init__(self):
        self.identity = GoogleIdentity(
            "google-new-sub",
            "new@example.com",
            "Google Member",
            datetime.now(UTC) + timedelta(minutes=30),
        )

    def verify(self, token):
        if token != "fixture-id-token":
            raise ApiError(401, "INVALID_GOOGLE_TOKEN", "Google không hợp lệ.")
        return self.identity


@pytest.fixture
def google(pool, test_settings):
    proof = VerifiedGoogle()
    app = create_app(
        test_settings,
        pool=pool,
        google_verifier=proof,
        required_migrations=frozenset({"001", "002"}),
    )
    with TestClient(app) as client:
        yield client, proof, app.state.google_auth


def login(google, email=None):
    client, proof, _ = google
    if email:
        proof.identity = GoogleIdentity(
            proof.identity.subject, email, proof.identity.name, proof.identity.expires_at
        )
    return client.post("/v1/auth/google", json={"idToken": "fixture-id-token"})


def linking(google):
    response = login(google, "demo.a@example.com")
    assert response.status_code == 409 and response.json()["code"] == "LINK_REQUIRED"
    return {"linkChallengeId": response.json()["linkChallengeId"], "password": "TestOnlyA2026!"}


def me(client, response):
    return client.get(
        "/v1/me", headers={"Authorization": "Bearer " + response.json()["accessToken"]}
    )


def test_google_signup_creates_only_google_credential_and_real_session(google, pool):
    client, _, _ = google
    response = login(google)
    assert response.status_code == 200, response.text
    assert response.headers["cache-control"] == "no-store"
    profile = me(client, response).json()
    assert (
        profile["email"] == "new@example.com"
        and not profile["hasPassword"]
        and profile["googleLinked"]
    )
    with pool.connection() as conn:
        row = conn.execute(
            "SELECT * FROM login_credentials WHERE google_sub='google-new-sub'"
        ).fetchone()
        assert row["password_hash"] is None
        assert conn.execute("SELECT count(*) n FROM users").fetchone()["n"] == 3
    # Google sub is the identity even when Google changes its email claim.
    second = login(google, "changed@example.com")
    assert me(client, second).json()["userId"] == profile["userId"]
    assert me(client, second).json()["email"] == "new@example.com"
    fresh = client.post("/v1/auth/refresh", json={"refreshToken": second.json()["refreshToken"]})
    assert fresh.status_code == 200
    assert (
        client.post(
            "/v1/auth/logout", headers={"Authorization": "Bearer " + fresh.json()["accessToken"]}
        ).status_code
        == 200
    )
    assert me(client, fresh).status_code == 401


def test_collision_never_links_or_grants_session_until_password_proven(google, pool):
    client, _, _ = google
    body = linking(google)
    with pool.connection() as conn:
        assert conn.execute("SELECT count(*) n FROM sessions").fetchone()["n"] == 0
        assert not conn.execute(
            "SELECT 1 FROM login_credentials WHERE google_sub IS NOT NULL"
        ).fetchone()
        challenge = conn.execute("SELECT * FROM email_verifications").fetchone()
        assert challenge["code_hash"] is None
        assert set(challenge["payload"]) == {
            "google_sub",
            "google_email",
            "google_verified_at",
            "proof_expires_at",
        }
        assert challenge["expires_at"] - challenge["created_at"] <= timedelta(minutes=5)
    result = client.post("/v1/auth/google/link", json=body)
    assert result.status_code == 200, result.text
    profile = me(client, result).json()
    assert profile["userId"] == "00000000-0000-4000-8000-000000000101"
    assert profile["hasPassword"] and profile["googleLinked"]
    assert (
        client.post(
            "/v1/auth/login", json={"email": "demo.a@example.com", "password": body["password"]}
        ).status_code
        == 200
    )
    assert client.post("/v1/auth/google/link", json=body).status_code == 409
    with pool.connection() as conn:
        row = conn.execute("SELECT * FROM email_verifications").fetchone()
        assert row["is_invalidated"] and row["payload"] == {}


def test_bad_password_attempts_are_committed_and_lock_after_five(google, pool):
    client, _, _ = google
    body = {**linking(google), "password": "wrong"}
    for _ in range(4):
        assert client.post("/v1/auth/google/link", json=body).status_code == 401
    last = client.post("/v1/auth/google/link", json=body)
    assert last.status_code == 409 and last.json()["code"] == "LINK_ATTEMPTS_EXCEEDED"
    with pool.connection() as conn:
        row = conn.execute("SELECT * FROM email_verifications").fetchone()
        assert row["failed_attempts"] == 5 and row["payload"] == {} and row["is_invalidated"]
        assert conn.execute("SELECT count(*) n FROM sessions").fetchone()["n"] == 0


def test_expired_link_is_cleared(google, pool):
    client, _, _ = google
    body = linking(google)
    with pool.connection() as conn:
        conn.execute(
            "UPDATE email_verifications SET created_at=created_at-interval '10 minutes',expires_at=clock_timestamp()-interval '1 second'"
        )
    response = client.post("/v1/auth/google/link", json=body)
    assert response.status_code == 409 and response.json()["code"] == "LINK_CHALLENGE_EXPIRED"
    with pool.connection() as conn:
        assert conn.execute("SELECT payload FROM email_verifications").fetchone()["payload"] == {}


def test_concurrent_links_consume_challenge_once(google, pool):
    _, _, service = google
    body = GoogleLinkInput(**linking(google))

    def attempt(_):
        try:
            return service.link(body)
        except ApiError as error:
            return error.code

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(attempt, range(2)))
    assert sum(result == "LINK_CHALLENGE_INVALID" for result in results) == 1
    with pool.connection() as conn:
        assert conn.execute("SELECT count(*) n FROM sessions").fetchone()["n"] == 1


def test_link_and_session_write_roll_back_together(google, pool, monkeypatch):
    import api.auth.google as module

    _, _, service = google
    body = GoogleLinkInput(**linking(google))

    def fail(*args):
        raise RuntimeError("fixture session write failure")

    monkeypatch.setattr(module, "create_session", fail)
    with pytest.raises(RuntimeError):
        service.link(body)
    with pool.connection() as conn:
        assert not conn.execute(
            "SELECT 1 FROM login_credentials WHERE google_sub IS NOT NULL"
        ).fetchone()
        assert not conn.execute("SELECT is_invalidated FROM email_verifications").fetchone()[
            "is_invalidated"
        ]
        assert conn.execute("SELECT count(*) n FROM sessions").fetchone()["n"] == 0


def test_simultaneous_google_signup_uses_one_user(google, pool):
    _, _, service = google
    with ThreadPoolExecutor(max_workers=2) as executor:
        tokens = list(executor.map(lambda _: service.login("fixture-id-token"), range(2)))
    assert all(not isinstance(item, LinkRequiredResponse) for item in tokens)
    with pool.connection() as conn:
        assert (
            conn.execute("SELECT count(*) n FROM users WHERE email='new@example.com'").fetchone()[
                "n"
            ]
            == 1
        )


def test_preexisting_different_google_identity_is_not_overwritten(google, pool):
    with pool.connection() as conn:
        conn.execute(
            "UPDATE login_credentials SET google_sub='already-linked' WHERE user_id=%s",
            (UUID("00000000-0000-4000-8000-000000000101"),),
        )
    response = login(google, "demo.a@example.com")
    assert response.status_code == 409 and response.json()["code"] == "GOOGLE_IDENTITY_IN_USE"


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"idToken": ""},
        {"idToken": "fixture-id-token", "email": "forged@example.com"},
        {"idToken": "fixture-id-token", "ownerId": "forged"},
    ],
)
def test_google_input_does_not_accept_client_identity(google, payload):
    client, _, _ = google
    assert client.post("/v1/auth/google", json=payload).status_code == 422


def test_google_rejection_creates_no_user_or_session(google, pool):
    client, _, _ = google
    assert client.post("/v1/auth/google", json={"idToken": "invalid"}).status_code == 401
    with pool.connection() as conn:
        assert conn.execute("SELECT count(*) n FROM users").fetchone()["n"] == 2
        assert conn.execute("SELECT count(*) n FROM sessions").fetchone()["n"] == 0


def test_new_google_account_does_not_adopt_pending_registration_password(google, pool):
    with pool.connection() as conn:
        conn.execute(
            "INSERT INTO email_verifications(verification_id,email,purpose,request_id,payload,code_hash,last_sent_at,expires_at) "
            "VALUES(gen_random_uuid(),'new@example.com','REGISTER',gen_random_uuid(),%s,'fixture-hash',clock_timestamp(),clock_timestamp()+interval '5 minutes')",
            (
                Jsonb(
                    {
                        "pending_registration": {
                            "display_name": "Unverified",
                            "password_hash": "attacker-hash",
                        }
                    }
                ),
            ),
        )
    response = login(google)
    assert response.status_code == 200
    with pool.connection() as conn:
        row = conn.execute("SELECT * FROM email_verifications").fetchone()
        assert row["is_invalidated"] and row["payload"] == {} and row["code_hash"] is None
        assert (
            conn.execute(
                "SELECT password_hash FROM login_credentials WHERE google_sub='google-new-sub'"
            ).fetchone()["password_hash"]
            is None
        )


def test_new_google_challenge_replaces_old_one_and_honors_google_expiry(google, pool):
    client, proof, _ = google
    old = linking(google)
    proof.identity = GoogleIdentity(
        proof.identity.subject,
        proof.identity.email,
        proof.identity.name,
        datetime.now(UTC) + timedelta(seconds=45),
    )
    new = linking(google)
    assert old["linkChallengeId"] != new["linkChallengeId"]
    assert client.post("/v1/auth/google/link", json=old).status_code == 409
    with pool.connection() as conn:
        row = conn.execute("SELECT * FROM email_verifications WHERE NOT is_invalidated").fetchone()
        assert row["expires_at"] <= proof.identity.expires_at
        assert row["payload"]["proof_expires_at"].endswith("+07:00")


def test_cleanup_removes_expired_link_proof(google, pool, test_settings):
    linking(google)
    with pool.connection() as conn:
        conn.execute(
            "UPDATE email_verifications SET created_at=created_at-interval '10 minutes',expires_at=clock_timestamp()-interval '1 second'"
        )
    RegistrationService(pool, test_settings, None).expire_pending()
    with pool.connection() as conn:
        row = conn.execute("SELECT * FROM email_verifications").fetchone()
        assert row["is_invalidated"] and row["payload"] == {}


def test_link_with_wrong_purpose_cannot_consume_registration(google, pool):
    client, _, _ = google
    body = linking(google)
    with pool.connection() as conn:
        conn.execute(
            "UPDATE email_verifications SET purpose='RESET_PASSWORD',code_hash='fixture-hash',last_sent_at=clock_timestamp()"
        )
    response = client.post("/v1/auth/google/link", json=body)
    assert response.status_code == 409 and response.json()["code"] == "LINK_CHALLENGE_INVALID"


def test_verified_but_expired_google_proof_cannot_open_a_session(google, pool):
    _, proof, _ = google
    proof.identity = GoogleIdentity(
        proof.identity.subject,
        proof.identity.email,
        proof.identity.name,
        datetime.now(UTC) - timedelta(seconds=1),
    )
    assert login(google).status_code == 401
    with pool.connection() as conn:
        assert conn.execute("SELECT count(*) n FROM sessions").fetchone()["n"] == 0


def test_ip_limit_runs_before_validation_or_verification_and_is_shared(pool, test_settings):
    proof = VerifiedGoogle()
    settings = test_settings.model_copy(update={"auth_login_rate_limit": 2})
    app = create_app(
        settings, pool=pool, google_verifier=proof, required_migrations=frozenset({"001", "002"})
    )
    with TestClient(app, client=("198.51.100.1", 1234)) as client:
        assert client.post("/v1/auth/login", json={}).status_code == 422
        assert client.post("/v1/auth/google", json={"idToken": "invalid"}).status_code == 401
        response = client.post("/v1/auth/google", json={"idToken": "fixture-id-token"})
        assert response.status_code == 429 and response.json()["code"] == "AUTH_LOGIN_RATE_LIMITED"
        assert int(response.headers["retry-after"]) > 0
        assert response.headers["cache-control"] == "no-store"
        assert client.post("/v1/auth/google/link", json={}).status_code == 429
        assert client.post("/v1/auth/refresh", json={}).status_code == 422
        assert client.get("/v1/me").status_code == 401
        with pool.connection() as conn:
            assert conn.execute("SELECT count(*) n FROM users").fetchone()["n"] == 2
            assert conn.execute("SELECT count(*) n FROM sessions").fetchone()["n"] == 0
        # The running app serves another connection with a separate IP budget.
        other = TestClient(app, client=("198.51.100.2", 5678))
        try:
            assert (
                other.post("/v1/auth/google", json={"idToken": "fixture-id-token"}).status_code
                == 200
            )
        finally:
            other.close()
