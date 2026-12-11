import json
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import httpx
import pytest
from api.auth.email import ResendEmailSender
from api.auth.models import RegistrationVerifyInput
from api.core.errors import ApiError
from api.core.security import verify_password
from api.main import create_app
from fastapi.testclient import TestClient
from pydantic import SecretStr


class Mailbox:
    def __init__(self):
        self.messages = {}
        self.fail_once = False

    def send_registration_code(self, email, code, delivery_id):
        self.messages[delivery_id] = (email, code)
        if self.fail_once:
            self.fail_once = False
            raise ApiError(503, "EMAIL_DELIVERY_FAILED", "Chưa gửi được mã.", True)

    @property
    def code(self):
        return list(self.messages.values())[-1][1]


@pytest.fixture
def signup(pool, test_settings):
    settings = test_settings.model_copy(
        update={"email_code_secret": SecretStr("test-only-secret-" * 3)}
    )
    mailbox = Mailbox()
    app = create_app(
        settings, pool=pool, email_sender=mailbox, required_migrations=frozenset({"001", "002"})
    )
    with TestClient(app) as client:
        yield client, mailbox, app.state.registration


def body(**changes):
    return {
        "requestId": str(uuid4()),
        "displayName": "  Thành viên mới  ",
        "email": " New@example.com ",
        "password": "NewPassword123",
        "passwordConfirmation": "NewPassword123",
        **changes,
    }


def start(signup, **changes):
    client, _, _ = signup
    response = client.post("/v1/auth/register", json=body(**changes))
    assert response.status_code == 200, response.text
    return response.json()


def confirm(signup, challenge, code=None):
    client, mailbox, _ = signup
    return client.post(
        "/v1/auth/register/verify",
        json={
            "challengeId": challenge["challengeId"],
            "code": code or mailbox.code,
        },
    )


def test_no_account_or_session_before_verification_then_real_login(signup, pool):
    client, mailbox, _ = signup
    challenge = start(signup)
    assert challenge["email"] == "new@example.com"
    with pool.connection() as conn:
        assert not conn.execute("SELECT 1 FROM users WHERE email='new@example.com'").fetchone()
        row = conn.execute("SELECT * FROM email_verifications").fetchone()
        assert verify_password(
            row["payload"]["pending_registration"]["password_hash"], "NewPassword123"
        )
        assert "NewPassword123" not in json.dumps(row["payload"])
        assert row["code_hash"] != mailbox.code
        assert row["user_id"] is None
    response = confirm(signup, challenge)
    assert response.status_code == 200 and response.json() == {"registered": True}
    assert response.headers["cache-control"] == "no-store"
    with pool.connection() as conn:
        row = conn.execute("SELECT * FROM email_verifications").fetchone()
        assert row["is_invalidated"] and row["payload"] == {} and row["code_hash"] is None
        assert conn.execute("SELECT count(*) AS n FROM sessions").fetchone()["n"] == 0
        user = conn.execute("SELECT * FROM users WHERE email='new@example.com'").fetchone()
        assert user["display_name"] == "Thành viên mới" and user["used_bytes"] == 0
    login = client.post(
        "/v1/auth/login", json={"email": "new@example.com", "password": "NewPassword123"}
    )
    assert login.status_code == 200
    assert confirm(signup, challenge).status_code == 409


@pytest.mark.parametrize(
    "changes",
    [
        {"displayName": "  "},
        {"displayName": "x" * 101},
        {"email": "invalid"},
        {"password": "short1A", "passwordConfirmation": "short1A"},
        {"password": "lowercase123", "passwordConfirmation": "lowercase123"},
        {"password": "UPPERCASE123", "passwordConfirmation": "UPPERCASE123"},
        {"password": "NoNumbersHere", "passwordConfirmation": "NoNumbersHere"},
        {"passwordConfirmation": "Different123"},
        {"ownerId": str(uuid4())},
    ],
)
def test_invalid_registration_never_sends_mail(signup, changes):
    client, mailbox, _ = signup
    response = client.post("/v1/auth/register", json=body(**changes))
    assert response.status_code == 422
    assert not mailbox.messages
    assert "NewPassword123" not in response.text


def test_email_already_registered(signup):
    client, mailbox, _ = signup
    response = client.post("/v1/auth/register", json=body(email="DEMO.A@example.com"))
    assert response.status_code == 409 and response.json()["code"] == "EMAIL_IN_USE"
    assert not mailbox.messages


def test_same_request_replays_challenge_changed_input_conflicts(signup):
    client, mailbox, _ = signup
    payload = body()
    first = client.post("/v1/auth/register", json=payload)
    second = client.post("/v1/auth/register", json=payload)
    assert first.json() == second.json()
    assert len(mailbox.messages) == 1
    conflict = client.post("/v1/auth/register", json={**payload, "displayName": "Khác"})
    assert conflict.status_code == 409
    assert conflict.json()["code"] == "IDEMPOTENCY_CONFLICT"


def test_lost_email_response_can_retry_same_delivery_after_restart(signup):
    client, mailbox, service = signup
    payload = body()
    mailbox.fail_once = True
    assert client.post("/v1/auth/register", json=payload).status_code == 503
    first_code = mailbox.code
    # Service reconstruction keeps no in-memory code or password state.
    client.app.state.registration = type(service)(service.pool, service.settings, mailbox)
    response = client.post("/v1/auth/register", json=payload)
    assert response.status_code == 200
    assert mailbox.code == first_code and len(mailbox.messages) == 1
    assert confirm(signup, response.json()).status_code == 200


def test_resend_rate_limit_replacement_and_idempotency(signup, pool):
    client, mailbox, _ = signup
    challenge = start(signup)
    old_code = mailbox.code
    payload = {"challengeId": challenge["challengeId"], "requestId": str(uuid4())}
    assert client.post("/v1/auth/register/resend", json=payload).status_code == 429
    assert client.post("/v1/auth/register", json=body()).status_code == 429
    with pool.connection() as conn:
        conn.execute(
            "UPDATE email_verifications SET last_sent_at=last_sent_at-interval '61 seconds'"
        )
    response = client.post("/v1/auth/register/resend", json=payload)
    assert response.status_code == 200
    assert client.post("/v1/auth/register/resend", json=payload).json() == response.json()
    assert len(mailbox.messages) == 2
    assert old_code != mailbox.code
    assert confirm(signup, challenge, old_code).status_code == 422
    assert confirm(signup, challenge).status_code == 200


def test_five_failures_commit_lockout_and_clear_pending_data(signup, pool):
    _, mailbox, _ = signup
    challenge = start(signup)
    wrong = f"{(int(mailbox.code) + 1) % 1000000:06d}"
    for _ in range(4):
        assert confirm(signup, challenge, wrong).status_code == 422
    last = confirm(signup, challenge, wrong)
    assert last.status_code == 409 and last.json()["code"] == "REGISTRATION_ATTEMPTS_EXCEEDED"
    assert confirm(signup, challenge).status_code == 409
    with pool.connection() as conn:
        row = conn.execute("SELECT * FROM email_verifications").fetchone()
        assert row["failed_attempts"] == 5 and row["is_invalidated"]
        assert row["payload"] == {} and row["code_hash"] is None


def test_old_resend_request_cannot_replace_newer_code_even_after_restart(signup, pool):
    client, mailbox, service = signup
    challenge = start(signup)
    first = {"challengeId": challenge["challengeId"], "requestId": str(uuid4())}
    second = {**first, "requestId": str(uuid4())}

    def wait_cooldown():
        with pool.connection() as conn:
            conn.execute(
                "UPDATE email_verifications SET last_sent_at=last_sent_at-interval '61 seconds'"
            )

    wait_cooldown()
    assert client.post("/v1/auth/register/resend", json=first).status_code == 200
    wait_cooldown()
    latest = client.post("/v1/auth/register/resend", json=second)
    assert latest.status_code == 200
    current_code = mailbox.code
    assert len(mailbox.messages) == 3
    client.app.state.registration = type(service)(service.pool, service.settings, mailbox)
    # Replay immediately and after cooldown; neither replay may rotate the code/expiry or send mail.
    assert client.post("/v1/auth/register/resend", json=first).json() == latest.json()
    wait_cooldown()
    with pool.connection() as conn:
        before = conn.execute(
            "SELECT code_hash,expires_at,last_sent_at,payload FROM email_verifications"
        ).fetchone()
    replay = client.post("/v1/auth/register/resend", json=first)
    assert replay.status_code == 200
    with pool.connection() as conn:
        assert (
            conn.execute(
                "SELECT code_hash,expires_at,last_sent_at,payload FROM email_verifications"
            ).fetchone()
            == before
        )
    assert mailbox.code == current_code and len(mailbox.messages) == 3
    assert confirm(signup, challenge, current_code).status_code == 200


def test_old_resend_replay_does_not_deliver_newer_pending_email(signup, pool):
    client, mailbox, _ = signup
    challenge = start(signup)
    first = {"challengeId": challenge["challengeId"], "requestId": str(uuid4())}
    second = {**first, "requestId": str(uuid4())}

    def wait_cooldown():
        with pool.connection() as conn:
            conn.execute(
                "UPDATE email_verifications SET last_sent_at=last_sent_at-interval '61 seconds'"
            )

    wait_cooldown()
    assert client.post("/v1/auth/register/resend", json=first).status_code == 200
    wait_cooldown()
    mailbox.fail_once = True
    assert client.post("/v1/auth/register/resend", json=second).status_code == 503
    # Any attempt to deliver the pending mail would trigger this failure and consume fail_once.
    mailbox.fail_once = True
    old = client.post("/v1/auth/register/resend", json=first)
    assert old.status_code == 409 and old.json()["code"] == "REGISTRATION_EMAIL_PENDING"
    assert mailbox.fail_once
    mailbox.fail_once = False
    assert client.post("/v1/auth/register/resend", json=second).status_code == 200
    assert len(mailbox.messages) == 3
    assert confirm(signup, challenge).status_code == 200


def test_resending_does_not_reset_the_challenge_attempt_budget(signup, pool):
    client, mailbox, _ = signup
    challenge = start(signup)
    wrong = f"{(int(mailbox.code) + 1) % 1000000:06d}"
    for _ in range(4):
        assert confirm(signup, challenge, wrong).status_code == 422
    with pool.connection() as conn:
        conn.execute(
            "UPDATE email_verifications SET last_sent_at=last_sent_at-interval '61 seconds'"
        )
    assert (
        client.post(
            "/v1/auth/register/resend",
            json={"challengeId": challenge["challengeId"], "requestId": str(uuid4())},
        ).status_code
        == 200
    )
    wrong = f"{(int(mailbox.code) + 1) % 1000000:06d}"
    assert confirm(signup, challenge, wrong).json()["code"] == "REGISTRATION_ATTEMPTS_EXCEEDED"


def test_expiry_invalidates_pending_data_without_creating_user(signup, pool):
    challenge = start(signup)
    with pool.connection() as conn:
        conn.execute(
            "UPDATE email_verifications SET created_at=created_at-interval '6 minutes',expires_at=expires_at-interval '6 minutes'"
        )
    response = confirm(signup, challenge)
    assert response.status_code == 409 and response.json()["code"] == "REGISTRATION_CODE_EXPIRED"
    with pool.connection() as conn:
        row = conn.execute("SELECT * FROM email_verifications").fetchone()
        assert row["is_invalidated"] and row["payload"] == {} and row["code_hash"] is None


def test_background_expiry_scrubs_an_abandoned_registration(signup, pool):
    _, _, service = signup
    start(signup)
    with pool.connection() as conn:
        conn.execute(
            "UPDATE email_verifications SET created_at=created_at-interval '6 minutes',expires_at=expires_at-interval '6 minutes'"
        )
    service.expire_pending()
    with pool.connection() as conn:
        row = conn.execute("SELECT * FROM email_verifications").fetchone()
        assert row["is_invalidated"] and row["payload"] == {} and row["code_hash"] is None


def test_pending_delivery_does_not_accept_code_until_send_is_confirmed(signup, pool):
    client, mailbox, _ = signup
    mailbox.fail_once = True
    assert client.post("/v1/auth/register", json=body()).status_code == 503
    with pool.connection() as conn:
        challenge_id = str(
            conn.execute("SELECT verification_id FROM email_verifications").fetchone()[
                "verification_id"
            ]
        )
    response = confirm(signup, {"challengeId": challenge_id})
    assert response.status_code == 409 and response.json()["code"] == "REGISTRATION_EMAIL_PENDING"


def test_other_challenge_purpose_cannot_create_account(signup, pool):
    challenge = start(signup)
    with pool.connection() as conn:
        conn.execute(
            "UPDATE email_verifications SET purpose='RESET_PASSWORD',user_id='00000000-0000-4000-8000-000000000101'"
        )
    assert confirm(signup, challenge).status_code == 409
    with pool.connection() as conn:
        assert not conn.execute("SELECT 1 FROM users WHERE email='new@example.com'").fetchone()


def test_credential_write_failure_rolls_back_account_and_code_consumption(signup, pool):
    challenge = start(signup)
    with pool.connection() as conn:
        conn.execute(
            "ALTER TABLE login_credentials ADD CONSTRAINT registration_test_block CHECK (user_id IN ('00000000-0000-4000-8000-000000000101','00000000-0000-4000-8000-000000000102'))"
        )
    try:
        assert confirm(signup, challenge).status_code == 503
        with pool.connection() as conn:
            assert not conn.execute("SELECT 1 FROM users WHERE email='new@example.com'").fetchone()
            row = conn.execute("SELECT * FROM email_verifications").fetchone()
            assert not row["is_invalidated"] and row["code_hash"]
    finally:
        with pool.connection() as conn:
            conn.execute("ALTER TABLE login_credentials DROP CONSTRAINT registration_test_block")
    assert confirm(signup, challenge).status_code == 200


def test_concurrent_verification_creates_one_account(signup, pool):
    _, mailbox, service = signup
    challenge = start(signup)
    payload = RegistrationVerifyInput(challengeId=challenge["challengeId"], code=mailbox.code)

    def attempt(_):
        try:
            return service.verify(payload).registered
        except ApiError as error:
            return error.code

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(attempt, range(2)))
    assert results.count(True) == 1
    with pool.connection() as conn:
        assert (
            conn.execute(
                "SELECT count(*) AS n FROM users WHERE email='new@example.com'"
            ).fetchone()["n"]
            == 1
        )


def test_unconfigured_secret_does_not_create_challenge(signup, pool):
    client, _, service = signup
    service.settings.email_code_secret = None
    assert client.post("/v1/auth/register", json=body()).status_code == 503
    with pool.connection() as conn:
        assert conn.execute("SELECT count(*) AS n FROM email_verifications").fetchone()["n"] == 0


def test_resend_adapter_uses_private_headers_and_same_delivery_id(test_settings):
    requests = []

    def handler(request):
        requests.append(request)
        return httpx.Response(200, json={"id": "provider-id"})

    settings = test_settings.model_copy(
        update={
            "resend_api_key": SecretStr("re_test_private_value"),
            "email_from": "Photos <test@group10.test>",
        }
    )
    sender = ResendEmailSender(settings, transport=httpx.MockTransport(handler))
    delivery = uuid4()
    sender.send_registration_code("user@example.com", "012345", delivery)
    assert requests[0].url == "https://api.resend.com/emails"
    assert requests[0].headers["idempotency-key"] == f"registration/{delivery}"
    assert json.loads(requests[0].content)["to"] == ["user@example.com"]


def test_resend_adapter_does_not_expose_provider_error(test_settings):
    sender = ResendEmailSender(
        test_settings.model_copy(
            update={
                "resend_api_key": SecretStr("re_test_private_value"),
                "email_from": "test@group10.test",
            }
        ),
        transport=httpx.MockTransport(
            lambda _: httpx.Response(403, text="PRIVATE_PROVIDER_DETAIL")
        ),
    )
    with pytest.raises(ApiError) as error:
        sender.send_registration_code("user@example.com", "012345", uuid4())
    assert error.value.status == 503
    assert "PRIVATE" not in str(error.value.body())
