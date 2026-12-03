from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from api.core.errors import invalid_session
from api.core.security import Identity, authenticate

bearer = HTTPBearer(auto_error=False, scheme_name="bearerAuth", bearerFormat="opaque")


def access_token(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> str:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise invalid_session()
    return credentials.credentials


def current_identity(request: Request, token: Annotated[str, Depends(access_token)]) -> Identity:
    with request.app.state.pool.connection() as conn:
        return authenticate(conn, token)


CurrentIdentity = Annotated[Identity, Depends(current_identity)]
