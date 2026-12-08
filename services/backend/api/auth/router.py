from fastapi import APIRouter, Request

from api.auth import service
from api.auth.models import LoginInput, LogoutResponse, MeResponse, RefreshInput, TokenResponse
from api.core.dependencies import CurrentIdentity
from api.core.errors import ErrorBody

router = APIRouter(
    tags=["auth"],
    responses={401: {"model": ErrorBody}, 422: {"model": ErrorBody}, 503: {"model": ErrorBody}},
)


@router.post("/auth/login", response_model=TokenResponse, operation_id="loginEmail")
def login(body: LoginInput, request: Request):
    with request.app.state.pool.connection() as conn:
        return service.login(conn, body.email, body.password.get_secret_value())


@router.post("/auth/refresh", response_model=TokenResponse, operation_id="refreshSession")
def refresh(body: RefreshInput, request: Request):
    with request.app.state.pool.connection() as conn:
        return service.refresh(conn, body.refreshToken.get_secret_value())


@router.post("/auth/logout", response_model=LogoutResponse, operation_id="logoutSession")
def logout(request: Request, identity: CurrentIdentity):
    with request.app.state.pool.connection() as conn:
        service.logout(conn, identity)
    return LogoutResponse()


@router.get("/me", response_model=MeResponse, operation_id="getMe")
def me(request: Request, identity: CurrentIdentity):
    with request.app.state.pool.connection() as conn:
        return service.me(conn, identity)
