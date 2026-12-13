from contextlib import asynccontextmanager

import psycopg
from fastapi import APIRouter, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from psycopg_pool import PoolTimeout
from starlette.exceptions import HTTPException
from starlette.responses import JSONResponse

from api.adapters import PoolHandle
from api.auth.email import EmailSender, ResendEmailSender
from api.auth.google import GoogleAuthService
from api.auth.google_identity import GoogleIdTokenVerifier, GoogleTokenVerifier
from api.auth.rate_limit import LoginRateLimiter, LoginRateLimitMiddleware
from api.auth.registration import RegistrationCleanup, RegistrationService
from api.auth.router import router as auth_router
from api.composition import Gateways, build_modules
from api.core.config import Settings, load_settings
from api.core.database import make_pool
from api.core.errors import ApiError
from api.core.router import router as request_router
from api.search.types import Failure

REQUIRED_MIGRATIONS = frozenset({"001", "002", "003", "004", "005", "006", "007", "008"})


def create_app(
    settings: Settings | None = None,
    pool=None,
    *,
    routers: tuple[APIRouter, ...] = (),
    gateways: Gateways | None = None,
    email_sender: EmailSender | None = None,
    google_verifier: GoogleTokenVerifier | None = None,
    required_migrations: frozenset[str] = REQUIRED_MIGRATIONS,
) -> FastAPI:
    """routers bổ sung được đăng ký trước router mặc định nên thay được route cùng đường dẫn."""
    settings = settings or load_settings()
    handle = PoolHandle()
    modules = build_modules(settings, handle, gateways)

    @asynccontextmanager
    async def lifespan(app):
        owned = pool is None
        app.state.settings = settings
        app.state.pool = pool if pool is not None else make_pool(settings)
        handle.pool = app.state.pool
        app.state.registration = RegistrationService(
            app.state.pool, settings, email_sender or ResendEmailSender(settings)
        )
        verifier = google_verifier or GoogleIdTokenVerifier(settings)
        app.state.google_auth = GoogleAuthService(app.state.pool, settings, verifier)
        if owned:
            app.state.pool.open(wait=False)
        registration_cleanup = RegistrationCleanup(app.state.registration)
        registration_cleanup.start()
        try:
            yield
        finally:
            registration_cleanup.close()
            if google_verifier is None:
                verifier.close()
            modules.close()
            if owned:
                app.state.pool.close()

    app = FastAPI(title="Group10 Photos API", version="1.0.0", lifespan=lifespan)
    app.add_middleware(
        LoginRateLimitMiddleware,
        limiter=LoginRateLimiter(
            settings.auth_login_rate_limit, settings.auth_login_rate_window_seconds
        ),
    )

    @app.exception_handler(ApiError)
    async def api_error_handler(request, exc):
        headers = {"WWW-Authenticate": "Bearer"} if exc.status == 401 else {}
        return JSONResponse(exc.body(), status_code=exc.status, headers=headers)

    @app.exception_handler(Failure)
    async def search_failure_handler(request, exc):
        # AccountBudget dùng chung cho tìm trực tiếp và hội thoại nên 429 của cả hai đi qua đây.
        headers = {"Retry-After": str(exc.retry_after)} if exc.retry_after else {}
        return JSONResponse(
            ApiError(exc.status, exc.code, str(exc), exc.retryable).body(),
            status_code=exc.status,
            headers=headers,
        )

    @app.exception_handler(RequestValidationError)
    async def validation_handler(request, exc):
        return JSONResponse(
            ApiError(422, "INVALID_INPUT", "Thông tin gửi lên không hợp lệ.").body(),
            status_code=422,
        )

    @app.exception_handler(Exception)
    async def unexpected_error_handler(request, exc):
        return JSONResponse(
            ApiError(500, "INTERNAL_ERROR", "Chưa thể xử lý yêu cầu.", True).body(), status_code=500
        )

    @app.exception_handler(HTTPException)
    async def http_error_handler(request, exc):
        detail = exc.detail
        if (
            isinstance(detail, dict)
            and isinstance(detail.get("code"), str)
            and isinstance(detail.get("message"), str)
            and isinstance(detail.get("retryable"), bool)
        ):
            body = {key: detail[key] for key in ("code", "message", "retryable")}
        else:
            code = {
                401: "INVALID_SESSION",
                404: "NOT_FOUND",
                429: "RATE_LIMITED",
                503: "SERVICE_UNAVAILABLE",
            }.get(exc.status_code, "HTTP_ERROR")
            body = ApiError(
                exc.status_code, code, "Không thể thực hiện yêu cầu.", exc.status_code in {429, 503}
            ).body()
        return JSONResponse(
            body,
            status_code=exc.status_code,
            headers=exc.headers,
        )

    @app.exception_handler(psycopg.Error)
    @app.exception_handler(PoolTimeout)
    async def database_error_handler(request, exc):
        return JSONResponse(
            ApiError(503, "DATABASE_UNAVAILABLE", "Chưa kết nối được dữ liệu.", True).body(),
            status_code=503,
        )

    @app.middleware("http")
    async def no_auth_cache(request: Request, call_next):
        response = await call_next(request)
        if request.url.path.startswith("/v1/auth/") or request.url.path == "/v1/me":
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.get("/health/live", operation_id="healthLive", tags=["health"])
    def live():
        return {"status": "ok"}

    @app.get("/health/ready", operation_id="healthReady", tags=["health"])
    def ready(request: Request):
        with request.app.state.pool.connection() as conn:
            installed = conn.execute("SELECT migration_id FROM schema_migrations").fetchall()
            if not required_migrations.issubset({row["migration_id"] for row in installed}):
                raise ApiError(503, "SCHEMA_NOT_READY", "Chưa áp dụng đủ migration.", True)
        return {"status": "ready", "database": "connected"}

    app.include_router(auth_router, prefix="/v1")
    app.include_router(request_router, prefix="/v1")
    for router in (*routers, *modules.routers):
        app.include_router(router, prefix="/v1")
    return app


app = create_app()
