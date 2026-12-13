from datetime import timedelta
from uuid import uuid4

from api.auth.models import MeResponse, TokenResponse
from api.core.errors import ApiError, invalid_session
from api.core.security import Identity, new_token, token_hash, verify_password


def _tokens(conn, session_id, refresh_deadline=None) -> TokenResponse:
    now = conn.execute("SELECT clock_timestamp() AS now").fetchone()["now"]
    deadline = refresh_deadline or now + timedelta(days=7)
    return TokenResponse(
        sessionId=session_id,
        accessToken=new_token(),
        refreshToken=new_token(),
        accessExpiresAt=min(now + timedelta(minutes=15), deadline),
        refreshExpiresAt=deadline,
    )


def _insert_refresh(conn, tokens: TokenResponse) -> None:
    conn.execute(
        """INSERT INTO session_refresh_tokens
           (refresh_token_id, session_id, token_hash, expires_at)
           VALUES (%s, %s, %s, %s)""",
        (uuid4(), tokens.sessionId, token_hash(tokens.refreshToken), tokens.refreshExpiresAt),
    )


def create_session(conn, user_id) -> TokenResponse:
    """Caller holds the users lock and owns the transaction; return tokens after commit only."""
    tokens = _tokens(conn, uuid4())
    conn.execute(
        "INSERT INTO sessions(session_id,user_id,access_token_hash,access_expires_at,refresh_expires_at) "
        "VALUES(%s,%s,%s,%s,%s)",
        (
            tokens.sessionId,
            user_id,
            token_hash(tokens.accessToken),
            tokens.accessExpiresAt,
            tokens.refreshExpiresAt,
        ),
    )
    _insert_refresh(conn, tokens)
    return tokens


def login(conn, email: str, password: str) -> TokenResponse:
    with conn.transaction():
        user = conn.execute(
            "SELECT user_id FROM users WHERE email = %s FOR UPDATE", (email,)
        ).fetchone()
        credential = None
        if user:
            credential = conn.execute(
                "SELECT password_hash FROM login_credentials WHERE user_id = %s",
                (user["user_id"],),
            ).fetchone()
        encoded = credential["password_hash"] if credential else None
        if not verify_password(encoded, password):
            raise ApiError(401, "INVALID_CREDENTIALS", "Email hoặc mật khẩu không đúng.")
        tokens = create_session(conn, user["user_id"])
    return tokens


def refresh(conn, refresh_token: str) -> TokenResponse:
    hashed = token_hash(refresh_token)
    found = conn.execute(
        """SELECT t.session_id, s.user_id FROM session_refresh_tokens t
           JOIN sessions s USING (session_id) WHERE t.token_hash = %s""",
        (hashed,),
    ).fetchone()
    if found is None:
        raise invalid_session()
    tokens = None
    failure = None
    with conn.transaction():
        conn.execute("SELECT user_id FROM users WHERE user_id = %s FOR UPDATE", (found["user_id"],))
        session = conn.execute(
            "SELECT * FROM sessions WHERE session_id = %s FOR UPDATE", (found["session_id"],)
        ).fetchone()
        previous = conn.execute(
            "SELECT * FROM session_refresh_tokens WHERE token_hash = %s FOR UPDATE", (hashed,)
        ).fetchone()
        now = conn.execute("SELECT clock_timestamp() AS now").fetchone()["now"]
        if previous["used_at"] is not None:
            conn.execute(
                """UPDATE sessions SET is_revoked = TRUE,
                   revoked_at = coalesce(revoked_at, clock_timestamp()) WHERE session_id = %s""",
                (session["session_id"],),
            )
            failure = ApiError(401, "REFRESH_TOKEN_REUSED", "Phiên đăng nhập đã bị thu hồi.")
        elif (
            session["is_revoked"]
            or min(previous["expires_at"], session["refresh_expires_at"]) <= now
        ):
            failure = invalid_session()
        else:
            tokens = _tokens(conn, session["session_id"], session["refresh_expires_at"])
            conn.execute(
                "UPDATE session_refresh_tokens SET used_at = %s WHERE token_hash = %s",
                (now, hashed),
            )
            _insert_refresh(conn, tokens)
            conn.execute(
                """UPDATE sessions SET access_token_hash = %s, access_expires_at = %s
                   WHERE session_id = %s""",
                (token_hash(tokens.accessToken), tokens.accessExpiresAt, tokens.sessionId),
            )
    # Reuse revocation must commit even though the HTTP response is an error.
    if failure:
        raise failure
    return tokens


def logout(conn, identity: Identity) -> None:
    with conn.transaction():
        conn.execute("SELECT user_id FROM users WHERE user_id = %s FOR UPDATE", (identity.user_id,))
        conn.execute(
            """UPDATE sessions SET is_revoked = TRUE,
               revoked_at = coalesce(revoked_at, clock_timestamp())
               WHERE session_id = %s AND user_id = %s""",
            (identity.session_id, identity.user_id),
        )


def me(conn, identity: Identity) -> MeResponse:
    row = conn.execute(
        """SELECT u.user_id, u.email, u.display_name,
                  c.password_hash IS NOT NULL AS has_password,
                  c.google_sub IS NOT NULL AS google_linked
           FROM users u JOIN login_credentials c USING (user_id) WHERE u.user_id = %s""",
        (identity.user_id,),
    ).fetchone()
    if row is None:
        raise invalid_session()
    return MeResponse(
        userId=row["user_id"],
        email=row["email"],
        displayName=row["display_name"],
        hasPassword=row["has_password"],
        googleLinked=row["google_linked"],
    )
