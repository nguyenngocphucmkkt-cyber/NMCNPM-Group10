import hashlib
import secrets
from dataclasses import dataclass
from uuid import UUID

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

from api.core.errors import invalid_session

PASSWORDS = PasswordHasher(memory_cost=19456, time_cost=2, parallelism=1)
_DUMMY_HASH = PASSWORDS.hash(secrets.token_urlsafe(32))


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def new_token() -> str:
    return secrets.token_urlsafe(32)


def verify_password(encoded: str | None, password: str) -> bool:
    try:
        valid = PASSWORDS.verify(encoded or _DUMMY_HASH, password)
        return valid and encoded is not None
    except (VerificationError, InvalidHashError):
        return False


@dataclass(frozen=True)
class Identity:
    user_id: UUID
    session_id: UUID

    @property
    def owner_id(self) -> UUID:
        return self.user_id


def authenticate(conn, token: str) -> Identity:
    if not token or len(token) > 512:
        raise invalid_session()
    row = conn.execute(
        """SELECT user_id, session_id FROM sessions
           WHERE access_token_hash = %s AND NOT is_revoked
             AND access_expires_at > clock_timestamp()
             AND refresh_expires_at > clock_timestamp()""",
        (token_hash(token),),
    ).fetchone()
    if row is None:
        raise invalid_session()
    return Identity(row["user_id"], row["session_id"])
