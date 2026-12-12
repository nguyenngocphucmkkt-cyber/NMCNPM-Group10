from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from api.auth import service
from api.auth.models import (
    GoogleLinkInput,
    GoogleLoginInput,
    LinkRequiredResponse,
    LoginInput,
    LogoutResponse,
    MeResponse,
    RefreshInput,
    RegisterInput,
    RegistrationChallenge,
    RegistrationComplete,
    RegistrationResendInput,
    RegistrationVerifyInput,
    TokenResponse,
)
from api.core.dependencies import CurrentIdentity
from api.core.errors import ErrorBody

router = APIRouter(
    tags=["auth"],
    responses={401: {"model": ErrorBody}, 422: {"model": ErrorBody}, 503: {"model": ErrorBody}},
)


@router.post(
    "/auth/login",
    response_model=TokenResponse,
    operation_id="loginEmail",
    responses={429: {"model": ErrorBody}},
)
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


@router.post("/auth/register", response_model=RegistrationChallenge, operation_id="registerEmail")
def register(body: RegisterInput, request: Request):
    return request.app.state.registration.start(body)


@router.post(
    "/auth/register/resend",
    response_model=RegistrationChallenge,
    operation_id="resendRegistrationCode",
)
def resend_registration(body: RegistrationResendInput, request: Request):
    return request.app.state.registration.resend(body)


@router.post(
    "/auth/register/verify",
    response_model=RegistrationComplete,
    operation_id="verifyRegistrationCode",
)
def verify_registration(body: RegistrationVerifyInput, request: Request):
    return request.app.state.registration.verify(body)


@router.post(
    "/auth/google",
    response_model=TokenResponse,
    operation_id="loginGoogle",
    responses={409: {"model": LinkRequiredResponse | ErrorBody}, 429: {"model": ErrorBody}},
)
def google_login(body: GoogleLoginInput, request: Request):
    result = request.app.state.google_auth.login(body.idToken.get_secret_value())
    if isinstance(result, LinkRequiredResponse):
        return JSONResponse(result.model_dump(mode="json"), status_code=409)
    return result


@router.post(
    "/auth/google/link",
    response_model=TokenResponse,
    operation_id="linkGoogleIdentity",
    responses={409: {"model": ErrorBody}, 429: {"model": ErrorBody}},
)
def google_link(body: GoogleLinkInput, request: Request):
    return request.app.state.google_auth.link(body)
