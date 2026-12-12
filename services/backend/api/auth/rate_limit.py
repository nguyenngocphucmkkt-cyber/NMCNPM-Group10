"""Bounded sliding-window login budget for the demo's single API worker."""

import math
import time
from collections import OrderedDict, deque
from ipaddress import IPv6Address, ip_address
from threading import Lock

from starlette.responses import JSONResponse

from api.core.errors import ApiError

LOGIN_PATHS = frozenset({"/v1/auth/login", "/v1/auth/google", "/v1/auth/google/link"})


class LoginRateLimiter:
    def __init__(self, limit, window_seconds, *, clock=time.monotonic, max_ips=4096):
        if min(limit, window_seconds, max_ips) <= 0:
            raise ValueError("Login rate limits must be positive")
        self.limit, self.window = limit, window_seconds
        self.clock, self.max_ips = clock, max_ips
        self._attempts = OrderedDict()
        self._lock = Lock()

    def check(self, host):
        """Reserve one attempt, or return the number of seconds until capacity is available."""
        try:
            address = ip_address(host)
            if isinstance(address, IPv6Address) and address.ipv4_mapped:
                address = address.ipv4_mapped
            key = str(address)
        except ValueError:
            key = "unknown"
        with self._lock:
            now = self.clock()
            cutoff = now - self.window
            # Ordered by last admitted attempt; inactive IPs expire without a background task.
            while self._attempts and next(iter(self._attempts.values()))[-1] <= cutoff:
                self._attempts.popitem(last=False)
            attempts = self._attempts.get(key)
            if attempts is None:
                if len(self._attempts) >= self.max_ips:
                    # Never evict an active budget: rotating addresses cannot reset another IP's limit.
                    first = next(iter(self._attempts.values()))
                    return max(1, math.ceil(first[-1] + self.window - now))
                attempts = self._attempts[key] = deque()
            while attempts and attempts[0] <= cutoff:
                attempts.popleft()
            if len(attempts) >= self.limit:
                return max(1, math.ceil(attempts[0] + self.window - now))
            attempts.append(now)
            self._attempts.move_to_end(key)
            return 0


class LoginRateLimitMiddleware:
    def __init__(self, app, *, limiter):
        self.app, self.limiter = app, limiter

    async def __call__(self, scope, receive, send):
        if (
            scope["type"] == "http"
            and scope["method"] == "POST"
            and scope["path"].rstrip("/") in LOGIN_PATHS
        ):
            # Uvicorn applies its trusted-proxy policy before setting scope.client. Do not parse
            # X-Forwarded-For here: direct callers must not choose a new bucket using a header.
            client = scope.get("client")
            retry_after = self.limiter.check(client[0] if client else "unknown")
            if retry_after:
                response = JSONResponse(
                    ApiError(
                        429,
                        "AUTH_LOGIN_RATE_LIMITED",
                        "Bạn thử đăng nhập quá nhiều lần. Vui lòng đợi rồi thử lại.",
                        True,
                    ).body(),
                    status_code=429,
                    headers={"Retry-After": str(retry_after), "Cache-Control": "no-store"},
                )
                await response(scope, receive, send)
                return
        await self.app(scope, receive, send)
