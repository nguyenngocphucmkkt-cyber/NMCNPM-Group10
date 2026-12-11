"""Email registration, with durable challenges and atomic one-time account activation."""

import hmac
import logging
import threading
from datetime import timedelta
from uuid import UUID, uuid4

from psycopg.types.json import Jsonb

from api.auth.challenges import invalidate_challenge as _invalidate
from api.auth.challenges import lock_email as _lock_email
from api.auth.models import RegistrationChallenge, RegistrationComplete
from api.core.errors import ApiError
from api.core.security import PASSWORDS, verify_password

TTL = timedelta(minutes=5)
COOLDOWN = timedelta(seconds=60)
log = logging.getLogger(__name__)


def _invalid():
    return ApiError(
        409, "REGISTRATION_CODE_INVALID", "Mã xác thực không còn hiệu lực. Vui lòng đăng ký lại."
    )


def _email_used():
    return ApiError(409, "EMAIL_IN_USE", "Email đã được sử dụng.")


class RegistrationService:
    def __init__(self, pool, settings, sender):
        self.pool, self.settings, self.sender = pool, settings, sender

    def _secret(self):
        value = self.settings.email_code_secret
        secret = value.get_secret_value() if value else ""
        if len(secret.encode()) < 32 or "change-me" in secret:
            raise ApiError(
                503, "EMAIL_NOT_CONFIGURED", "Dịch vụ gửi email chưa được cấu hình.", True
            )
        return secret.encode()

    def expire_pending(self):
        with self.pool.connection() as conn, conn.transaction():
            conn.execute(
                "UPDATE email_verifications SET is_invalidated=TRUE,payload='{}',code_hash=NULL "
                "WHERE purpose IN ('REGISTER','LINK_GOOGLE') AND NOT is_invalidated AND expires_at<=clock_timestamp()"
            )

    def _code(self, nonce):
        # A fresh random nonce gives a new HMAC-derived code. Retries can reproduce the same email
        # after a restart without storing the plaintext code or password anywhere in PostgreSQL.
        digest = hmac.digest(self._secret(), b"registration-code:" + str(nonce).encode(), "sha256")
        return f"{int.from_bytes(digest, 'big') % 1_000_000:06d}"

    def _proof(self, challenge_id, code):
        return hmac.digest(
            self._secret(), f"registration-proof:{challenge_id}:{code}".encode(), "sha256"
        ).hex()

    @staticmethod
    def _view(row):
        return RegistrationChallenge(
            challengeId=row["verification_id"],
            email=row["email"],
            expiresAt=row["expires_at"],
            resendAvailableAt=row["last_sent_at"] + COOLDOWN,
        )

    @staticmethod
    def _state_error(conn, row, now):
        if row["purpose"] != "REGISTER" or row["is_invalidated"]:
            return _invalid()
        if row["expires_at"] <= now:
            _invalidate(conn, row["verification_id"])
            return ApiError(
                409, "REGISTRATION_CODE_EXPIRED", "Mã xác thực đã hết hạn. Vui lòng đăng ký lại."
            )
        return None

    def start(self, body):
        self._secret()
        password = body.password.get_secret_value()
        encoded = PASSWORDS.hash(password)
        failure = None
        row = None
        with self.pool.connection() as conn, conn.transaction():
            _lock_email(conn, body.email)
            if conn.execute("SELECT 1 FROM users WHERE email=%s", (body.email,)).fetchone():
                raise _email_used()
            if not conn.execute(
                "SELECT 1 FROM storage_plans WHERE plan_id=%s",
                (self.settings.registration_plan_id,),
            ).fetchone():
                raise ApiError(
                    503,
                    "REGISTRATION_NOT_CONFIGURED",
                    "Chưa có gói dung lượng cho tài khoản mới.",
                    True,
                )
            now = conn.execute("SELECT clock_timestamp() AS now").fetchone()["now"]
            existing = conn.execute(
                "SELECT * FROM email_verifications WHERE email=%s AND purpose='REGISTER' "
                "AND request_id=%s FOR UPDATE",
                (body.email, body.requestId),
            ).fetchone()
            if existing:
                failure = self._state_error(conn, existing, now)
                if not failure:
                    pending = existing["payload"]["pending_registration"]
                    if pending["display_name"] != body.displayName or not verify_password(
                        pending["password_hash"], password
                    ):
                        failure = ApiError(
                            409, "IDEMPOTENCY_CONFLICT", "Yêu cầu không khớp lần đăng ký trước."
                        )
                    else:
                        row = existing
            else:
                latest = conn.execute(
                    "SELECT * FROM email_verifications WHERE email=%s AND purpose='REGISTER' "
                    "ORDER BY last_sent_at DESC LIMIT 1 FOR UPDATE",
                    (body.email,),
                ).fetchone()
                if latest and latest["last_sent_at"] + COOLDOWN > now:
                    failure = ApiError(
                        429,
                        "REGISTRATION_RESEND_TOO_SOON",
                        "Vui lòng đợi 60 giây giữa hai lần gửi mã.",
                        True,
                    )
                else:
                    conn.execute(
                        "UPDATE email_verifications SET is_invalidated=TRUE, payload='{}', code_hash=NULL "
                        "WHERE email=%s AND purpose='REGISTER' AND NOT is_invalidated",
                        (body.email,),
                    )
                    challenge_id, nonce = uuid4(), uuid4()
                    payload = {
                        "pending_registration": {
                            "display_name": body.displayName,
                            "password_hash": encoded,
                        },
                        "delivery_nonce": str(nonce),
                        "delivery_request_id": str(body.requestId),
                        "delivery_request_ids": [str(body.requestId)],
                        "delivery_state": "PENDING",
                    }
                    row = conn.execute(
                        "INSERT INTO email_verifications(verification_id,email,purpose,request_id,payload,"
                        "code_hash,last_sent_at,expires_at) VALUES(%s,%s,'REGISTER',%s,%s,%s,%s,%s) RETURNING *",
                        (
                            challenge_id,
                            body.email,
                            body.requestId,
                            Jsonb(payload),
                            self._proof(challenge_id, self._code(nonce)),
                            now,
                            now + TTL,
                        ),
                    ).fetchone()
        if failure:
            raise failure
        return self._deliver(row)

    def _deliver(self, row):
        if row["payload"]["delivery_state"] != "SENT":
            nonce = UUID(row["payload"]["delivery_nonce"])
            # No DB connection/transaction is held during the external HTTP call.
            self.sender.send_registration_code(row["email"], self._code(nonce), nonce)
            failure = None
            with self.pool.connection() as conn, conn.transaction():
                _lock_email(conn, row["email"])
                current = conn.execute(
                    "SELECT * FROM email_verifications WHERE verification_id=%s FOR UPDATE",
                    (row["verification_id"],),
                ).fetchone()
                now = conn.execute("SELECT clock_timestamp() AS now").fetchone()["now"]
                failure = self._state_error(conn, current, now)
                if not failure and current["payload"]["delivery_nonce"] != str(nonce):
                    failure = _invalid()
                if not failure:
                    row = conn.execute(
                        "UPDATE email_verifications SET payload=jsonb_set(payload,'{delivery_state}','\"SENT\"') "
                        "WHERE verification_id=%s RETURNING *",
                        (row["verification_id"],),
                    ).fetchone()
            if failure:
                raise failure
        return self._view(row)

    def resend(self, body):
        self._secret()
        failure = None
        replayed_older = False
        with self.pool.connection() as conn, conn.transaction():
            head = conn.execute(
                "SELECT email FROM email_verifications WHERE verification_id=%s",
                (body.challengeId,),
            ).fetchone()
            if not head:
                raise _invalid()
            _lock_email(conn, head["email"])
            row = conn.execute(
                "SELECT * FROM email_verifications WHERE verification_id=%s FOR UPDATE",
                (body.challengeId,),
            ).fetchone()
            now = conn.execute("SELECT clock_timestamp() AS now").fetchone()["now"]
            failure = self._state_error(conn, row, now)
            if not failure and row["payload"]["delivery_request_id"] != str(body.requestId):
                processed = row["payload"].get(
                    "delivery_request_ids",
                    [
                        str(row["request_id"]),
                        row["payload"]["delivery_request_id"],
                    ],
                )
                if str(body.requestId) in processed:
                    # A delayed retry must not replace a newer code or resend its email.
                    replayed_older = True
                    if row["payload"]["delivery_state"] != "SENT":
                        failure = ApiError(
                            409,
                            "REGISTRATION_EMAIL_PENDING",
                            "Email mới chưa gửi xong. Vui lòng thử lại lượt gửi mới nhất.",
                            True,
                        )
                elif row["last_sent_at"] + COOLDOWN > now:
                    failure = ApiError(
                        429,
                        "REGISTRATION_RESEND_TOO_SOON",
                        "Vui lòng đợi 60 giây giữa hai lần gửi mã.",
                        True,
                    )
                else:
                    nonce = uuid4()
                    while self._code(nonce) == self._code(UUID(row["payload"]["delivery_nonce"])):
                        nonce = uuid4()
                    payload = {
                        **row["payload"],
                        "delivery_nonce": str(nonce),
                        "delivery_request_id": str(body.requestId),
                        "delivery_request_ids": [*processed, str(body.requestId)],
                        "delivery_state": "PENDING",
                    }
                    row = conn.execute(
                        "UPDATE email_verifications SET payload=%s,code_hash=%s,"
                        "last_sent_at=%s,expires_at=%s WHERE verification_id=%s RETURNING *",
                        (
                            Jsonb(payload),
                            self._proof(body.challengeId, self._code(nonce)),
                            now,
                            now + TTL,
                            body.challengeId,
                        ),
                    ).fetchone()
        if failure:
            raise failure
        return self._view(row) if replayed_older else self._deliver(row)

    def verify(self, body):
        self._secret()
        failure = None
        with self.pool.connection() as conn, conn.transaction():
            head = conn.execute(
                "SELECT email FROM email_verifications WHERE verification_id=%s",
                (body.challengeId,),
            ).fetchone()
            if not head:
                raise _invalid()
            _lock_email(conn, head["email"])
            row = conn.execute(
                "SELECT * FROM email_verifications WHERE verification_id=%s FOR UPDATE",
                (body.challengeId,),
            ).fetchone()
            now = conn.execute("SELECT clock_timestamp() AS now").fetchone()["now"]
            failure = self._state_error(conn, row, now)
            if not failure and row["payload"]["delivery_state"] != "SENT":
                failure = ApiError(
                    409,
                    "REGISTRATION_EMAIL_PENDING",
                    "Email chưa gửi xong. Vui lòng thử gửi mã lại.",
                    True,
                )
            if not failure and not hmac.compare_digest(
                row["code_hash"], self._proof(body.challengeId, body.code.get_secret_value())
            ):
                attempts = row["failed_attempts"] + 1
                if attempts >= 5:
                    conn.execute(
                        "UPDATE email_verifications SET failed_attempts=5,is_invalidated=TRUE,"
                        "payload='{}',code_hash=NULL WHERE verification_id=%s",
                        (body.challengeId,),
                    )
                    failure = ApiError(
                        409,
                        "REGISTRATION_ATTEMPTS_EXCEEDED",
                        "Bạn đã nhập sai mã 5 lần. Vui lòng đăng ký lại.",
                    )
                else:
                    conn.execute(
                        "UPDATE email_verifications SET failed_attempts=%s WHERE verification_id=%s",
                        (attempts, body.challengeId),
                    )
                    failure = ApiError(
                        422, "REGISTRATION_CODE_INCORRECT", "Mã xác thực không đúng."
                    )
            if not failure:
                pending = row["payload"]["pending_registration"]
                user_id = uuid4()
                inserted = conn.execute(
                    "INSERT INTO users(user_id,email,display_name,plan_id) VALUES(%s,%s,%s,%s) "
                    "ON CONFLICT(email) DO NOTHING RETURNING user_id",
                    (
                        user_id,
                        row["email"],
                        pending["display_name"],
                        self.settings.registration_plan_id,
                    ),
                ).fetchone()
                if not inserted:
                    failure = _email_used()
                else:
                    conn.execute(
                        "INSERT INTO login_credentials(user_id,password_hash) VALUES(%s,%s)",
                        (user_id, pending["password_hash"]),
                    )
                _invalidate(conn, body.challengeId)
        # Expiry, failed-attempt counters and invalidation must commit even on an HTTP error.
        if failure:
            raise failure
        return RegistrationComplete()


class RegistrationCleanup:
    """Scrub expired registration/link secrets without requiring the applicant to return."""

    def __init__(self, service):
        self.service = service
        self.stop = threading.Event()
        self.thread = threading.Thread(target=self._run, name="registration-expiry", daemon=True)

    def start(self):
        self.thread.start()

    def close(self):
        self.stop.set()
        self.thread.join(timeout=10)

    def _run(self):
        while not self.stop.wait(60):
            try:
                self.service.expire_pending()
            except Exception as exc:  # noqa: BLE001 - retry next cycle without logging DB secrets.
                log.warning("Registration cleanup unavailable: %s", type(exc).__name__)
