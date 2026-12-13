from concurrent.futures import ThreadPoolExecutor

import pytest
from api.auth.rate_limit import LoginRateLimiter, LoginRateLimitMiddleware
from api.core.config import Settings
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route
from starlette.testclient import TestClient
from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware


def test_window_is_sliding_and_denials_do_not_extend_lockout():
    now = [0.0]
    limiter = LoginRateLimiter(2, 60, clock=lambda: now[0])
    assert limiter.check("198.51.100.1") == 0
    now[0] = 30
    assert limiter.check("198.51.100.1") == 0
    now[0] = 59
    assert limiter.check("198.51.100.1") == 1
    now[0] = 60
    assert limiter.check("198.51.100.1") == 0
    assert limiter.check("198.51.100.1") == 30


@pytest.mark.parametrize(
    "values",
    [
        {"auth_login_rate_limit": 0},
        {"auth_login_rate_limit": -1},
        {"auth_login_rate_limit": 1001},
        {"auth_login_rate_window_seconds": 0},
        {"auth_login_rate_window_seconds": 3601},
    ],
)
def test_invalid_rate_configuration_is_rejected(values):
    with pytest.raises(ValueError):
        Settings(_env_file=None, **values)


def test_ipv4_mapped_ipv6_uses_the_same_budget():
    limiter = LoginRateLimiter(1, 60)
    assert limiter.check("198.51.100.1") == 0
    assert limiter.check("::ffff:198.51.100.1") > 0
    assert limiter.check("198.51.100.2") == 0


def test_parallel_requests_cannot_exceed_limit():
    limiter = LoginRateLimiter(10, 60)
    with ThreadPoolExecutor(max_workers=20) as executor:
        results = list(executor.map(lambda _: limiter.check("198.51.100.1"), range(100)))
    assert results.count(0) == 10


def test_memory_is_bounded_without_evicting_active_budgets():
    now = [0.0]
    limiter = LoginRateLimiter(1, 60, clock=lambda: now[0], max_ips=2)
    assert limiter.check("198.51.100.1") == limiter.check("198.51.100.2") == 0
    assert limiter.check("198.51.100.3") == 60
    assert limiter.check("198.51.100.1") == 60
    now[0] = 60
    assert limiter.check("198.51.100.3") == 0
    assert len(limiter._attempts) == 1


def app_with_budget(limit=2):
    async def endpoint(request):
        return JSONResponse({"called": True})

    paths = (
        "/v1/auth/login",
        "/v1/auth/google",
        "/v1/auth/google/link",
        "/v1/auth/refresh",
        "/health/live",
    )
    app = Starlette(routes=[Route(path, endpoint, methods=["POST", "GET"]) for path in paths])
    app.add_middleware(LoginRateLimitMiddleware, limiter=LoginRateLimiter(limit, 60))
    return app


def test_three_login_endpoints_share_budget_even_for_success_or_invalid_body():
    with TestClient(app_with_budget(), client=("198.51.100.1", 1234)) as client:
        assert client.post("/v1/auth/login", content="not JSON").status_code == 200
        assert client.post("/v1/auth/google", json={}).status_code == 200
        response = client.post("/v1/auth/google/link", json={})
        assert response.status_code == 429
        assert response.json()["code"] == "AUTH_LOGIN_RATE_LIMITED"
        assert response.json()["retryable"]
        assert 1 <= int(response.headers["retry-after"]) <= 60
        assert response.headers["cache-control"] == "no-store"
        assert client.post("/v1/auth/refresh", json={}).status_code == 200
        assert client.get("/health/live").status_code == 200


@pytest.mark.parametrize("trusted_proxy", [False, True])
def test_headers_cannot_spoof_ip_unless_transport_is_a_trusted_proxy(trusted_proxy):
    app = ProxyHeadersMiddleware(app_with_budget(limit=1), trusted_hosts=["127.0.0.1"])
    peer = "127.0.0.1" if trusted_proxy else "198.51.100.50"
    with TestClient(app, client=(peer, 1234)) as client:
        assert (
            client.post("/v1/auth/login", headers={"X-Forwarded-For": "203.0.113.1"}).status_code
            == 200
        )
        response = client.post("/v1/auth/google", headers={"X-Forwarded-For": "203.0.113.2"})
        assert response.status_code == (200 if trusted_proxy else 429)


def test_forged_prefix_cannot_override_real_ip_appended_by_trusted_proxy():
    app = ProxyHeadersMiddleware(app_with_budget(limit=1), trusted_hosts=["127.0.0.1"])
    with TestClient(app, client=("127.0.0.1", 1234)) as client:
        assert (
            client.post(
                "/v1/auth/login", headers={"X-Forwarded-For": "203.0.113.1, 198.51.100.50"}
            ).status_code
            == 200
        )
        assert (
            client.post(
                "/v1/auth/google", headers={"X-Forwarded-For": "203.0.113.2, 198.51.100.50"}
            ).status_code
            == 429
        )
