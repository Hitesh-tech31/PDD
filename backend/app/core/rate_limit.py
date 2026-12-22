from __future__ import annotations

import asyncio
import time
from collections import defaultdict, deque
from typing import Deque, Dict

from fastapi import HTTPException, Request, status

from app.core.config import settings


class SlidingWindowRateLimiter:
    """Async-safe sliding-window rate limiter keyed by scope + client IP (or user id).

    Note: In multi-worker deployments, swap this store for Redis INCR/EXPIRE.
    """

    def __init__(self) -> None:
        self._buckets: Dict[str, Deque[float]] = defaultdict(deque)
        self._lock = asyncio.Lock()

    async def check(self, key: str, limit: int, window_seconds: int = 60) -> None:
        if not settings.RATE_LIMIT_ENABLED:
            return
        now = time.monotonic()
        cutoff = now - window_seconds
        async with self._lock:
            dq = self._buckets[key]
            while dq and dq[0] <= cutoff:
                dq.popleft()
            if len(dq) >= limit:
                retry_after = max(1, int(dq[0] + window_seconds - now) + 1)
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"Rate limit exceeded. Please retry in {retry_after} seconds.",
                    headers={"Retry-After": str(retry_after)},
                )
            dq.append(now)

    def reset(self) -> None:
        self._buckets.clear()


rate_limiter = SlidingWindowRateLimiter()


def get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def auth_rate_limit(scope: str = "auth"):
    async def _dependency(request: Request) -> None:
        ip = get_client_ip(request)
        await rate_limiter.check(f"{scope}:{ip}", settings.AUTH_RATE_LIMIT_PER_MINUTE, 60)

    return _dependency


def request_rate_limit(scope: str = "borrow_request"):
    async def _dependency(request: Request) -> None:
        ip = get_client_ip(request)
        await rate_limiter.check(f"{scope}:{ip}", settings.REQUEST_RATE_LIMIT_PER_MINUTE, 60)

    return _dependency
