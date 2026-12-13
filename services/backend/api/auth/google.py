"""Google sign-in and explicit password-proven linking; Google proof never grants an early session."""

from datetime import datetime, timedelta
from uuid import uuid4
from zoneinfo import ZoneInfo

from psycopg.errors import UniqueViolation
from psycopg.types.json import Jsonb

from api.auth.challenges import invalidate_challenge, lock_email, lock_google_subject
from api.auth.google_identity import invalid_google_token
from api.auth.models import LinkRequiredResponse
from api.auth.service import create_session
from api.core.errors import ApiError
from api.core.security import verify_password


def _invalid_challenge():
    return ApiError(
        409,
        "LINK_CHALLENGE_INVALID",
        "Yêu cầu liên kết không còn hiệu lực. Vui lòng đăng nhập Google lại.",
    )


def _identity_in_use():
    return ApiError(
        409, "GOOGLE_IDENTITY_IN_USE", "Danh tính Google đã được liên kết với tài khoản khác."
    )


class GoogleAuthService:
    def __init__(self, pool, settings, verifier):
        self.pool, self.settings, self.verifier = pool, settings, verifier

    def login(self, token):
        # HTTPS/certificate validation happens before opening a DB transaction.
        identity = self.verifier.verify(token)
        with self.pool.connection() as conn, conn.transaction():
            lock_google_subject(conn, identity.subject)
            now = conn.execute("SELECT clock_timestamp() AS now").fetchone()["now"]
            if identity.expires_at <= now:
                raise invalid_google_token()
            credential = conn.execute(
                "SELECT user_id FROM login_credentials WHERE google_sub=%s",
                (identity.subject,),
            ).fetchone()
            if credential:
                conn.execute(
                    "SELECT user_id FROM users WHERE user_id=%s FOR UPDATE",
                    (credential["user_id"],),
                )
                _proof_still_valid(conn, identity)
                return create_session(conn, credential["user_id"])
            lock_email(conn, identity.email)
            user = conn.execute(
                "SELECT * FROM users WHERE email=%s FOR UPDATE", (identity.email,)
            ).fetchone()
            now = _proof_still_valid(conn, identity)
            if user:
                current = conn.execute(
                    "SELECT google_sub,password_hash FROM login_credentials WHERE user_id=%s",
                    (user["user_id"],),
                ).fetchone()
                if (
                    not current
                    or current["google_sub"] is not None
                    or current["password_hash"] is None
                ):
                    raise _identity_in_use()
                conn.execute(
                    "UPDATE email_verifications SET is_invalidated=TRUE,payload='{}',code_hash=NULL "
                    "WHERE email=%s AND purpose='LINK_GOOGLE' AND NOT is_invalidated",
                    (identity.email,),
                )
                challenge = uuid4()
                expires = min(now + timedelta(minutes=5), identity.expires_at)
                payload = {
                    "google_sub": identity.subject,
                    "google_email": identity.email,
                    "google_verified_at": now.isoformat(),
                    "proof_expires_at": identity.expires_at.astimezone(
                        ZoneInfo("Asia/Ho_Chi_Minh")
                    ).isoformat(),
                }
                conn.execute(
                    "INSERT INTO email_verifications(verification_id,user_id,email,purpose,request_id,payload,expires_at) "
                    "VALUES(%s,%s,%s,'LINK_GOOGLE',%s,%s,%s)",
                    (challenge, user["user_id"], identity.email, uuid4(), Jsonb(payload), expires),
                )
                local, domain = identity.email.split("@", 1)
                return LinkRequiredResponse(
                    linkChallengeId=challenge,
                    maskedEmail=local[:1] + "***@" + domain,
                    expiresAt=expires,
                )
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
            user_id = uuid4()
            conn.execute(
                "INSERT INTO users(user_id,email,display_name,plan_id) VALUES(%s,%s,%s,%s)",
                (user_id, identity.email, identity.name, self.settings.registration_plan_id),
            )
            conn.execute(
                "INSERT INTO login_credentials(user_id,google_sub) VALUES(%s,%s)",
                (user_id, identity.subject),
            )
            # A pending email registration is not proof of password ownership; never adopt its hash.
            conn.execute(
                "UPDATE email_verifications SET is_invalidated=TRUE,payload='{}',code_hash=NULL "
                "WHERE email=%s AND purpose='REGISTER' AND NOT is_invalidated",
                (identity.email,),
            )
            return create_session(conn, user_id)

    def link(self, body):
        failure = None
        tokens = None
        with self.pool.connection() as conn, conn.transaction():
            head = conn.execute(
                "SELECT * FROM email_verifications WHERE verification_id=%s",
                (body.linkChallengeId,),
            ).fetchone()
            if not head or head["purpose"] != "LINK_GOOGLE" or head["is_invalidated"]:
                raise _invalid_challenge()
            subject = head["payload"].get("google_sub")
            if not isinstance(subject, str) or not subject:
                raise _invalid_challenge()
            lock_google_subject(conn, subject)
            lock_email(conn, head["email"])
            user = conn.execute(
                "SELECT * FROM users WHERE user_id=%s FOR UPDATE", (head["user_id"],)
            ).fetchone()
            row = conn.execute(
                "SELECT * FROM email_verifications WHERE verification_id=%s FOR UPDATE",
                (body.linkChallengeId,),
            ).fetchone()
            now = conn.execute("SELECT clock_timestamp() AS now").fetchone()["now"]
            if (
                not row
                or row["is_invalidated"]
                or row["purpose"] != "LINK_GOOGLE"
                or not user
                or user["email"] != row["email"]
            ):
                failure = _invalid_challenge()
            elif not _proof_matches(row, subject):
                invalidate_challenge(conn, body.linkChallengeId)
                failure = _invalid_challenge()
            elif (
                row["expires_at"] <= now
                or datetime.fromisoformat(row["payload"]["proof_expires_at"]) <= now
            ):
                invalidate_challenge(conn, body.linkChallengeId)
                failure = ApiError(
                    409,
                    "LINK_CHALLENGE_EXPIRED",
                    "Yêu cầu liên kết đã hết hạn. Vui lòng đăng nhập Google lại.",
                )
            else:
                credential = conn.execute(
                    "SELECT * FROM login_credentials WHERE user_id=%s", (user["user_id"],)
                ).fetchone()
                if not credential or not verify_password(
                    credential["password_hash"], body.password.get_secret_value()
                ):
                    attempts = row["failed_attempts"] + 1
                    if attempts >= 5:
                        conn.execute(
                            "UPDATE email_verifications SET failed_attempts=5,is_invalidated=TRUE,payload='{}',code_hash=NULL WHERE verification_id=%s",
                            (body.linkChallengeId,),
                        )
                        failure = ApiError(
                            409,
                            "LINK_ATTEMPTS_EXCEEDED",
                            "Bạn đã nhập sai mật khẩu 5 lần. Vui lòng đăng nhập Google lại.",
                        )
                    else:
                        conn.execute(
                            "UPDATE email_verifications SET failed_attempts=%s WHERE verification_id=%s",
                            (attempts, body.linkChallengeId),
                        )
                        failure = ApiError(401, "INVALID_CREDENTIALS", "Mật khẩu không đúng.")
                elif credential["google_sub"] is not None and credential["google_sub"] != subject:
                    invalidate_challenge(conn, body.linkChallengeId)
                    failure = _identity_in_use()
                else:
                    try:
                        with conn.transaction():
                            conn.execute(
                                "UPDATE login_credentials SET google_sub=%s WHERE user_id=%s",
                                (subject, user["user_id"]),
                            )
                    except UniqueViolation:
                        invalidate_challenge(conn, body.linkChallengeId)
                        failure = _identity_in_use()
                    if not failure:
                        invalidate_challenge(conn, body.linkChallengeId)
                        tokens = create_session(conn, user["user_id"])
        if failure:
            raise failure
        return tokens


def _proof_matches(row, subject):
    payload = row["payload"]
    try:
        expiry = datetime.fromisoformat(payload["proof_expires_at"])
        return (
            payload["google_sub"] == subject
            and payload["google_email"] == row["email"]
            and expiry.tzinfo is not None
        )
    except (KeyError, TypeError, ValueError):
        return False


def _proof_still_valid(conn, identity):
    now = conn.execute("SELECT clock_timestamp() AS now").fetchone()["now"]
    if identity.expires_at <= now:
        raise invalid_google_token()
    return now
