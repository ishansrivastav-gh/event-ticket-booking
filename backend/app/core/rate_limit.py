"""Tiny in-memory sliding-window rate limiter (per client key).

Good enough for a single-process deployment; swap for Redis if you scale out.
"""
import time
from collections import defaultdict, deque
from threading import Lock

from fastapi import Request

from app.core.errors import AppError


class RateLimiter:
    def __init__(self, limit: int, window_seconds: int):
        self.limit = limit
        self.window = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def allow(self, key: str) -> bool:
        now = time.monotonic()
        with self._lock:
            hits = self._hits[key]
            while hits and now - hits[0] > self.window:
                hits.popleft()
            if len(hits) >= self.limit:
                return False
            hits.append(now)
            return True


def login_rate_limit(request: Request) -> None:
    """Dependency: reject if this client has exceeded the login attempt budget."""
    limiter: RateLimiter = request.app.state.login_limiter
    client_ip = request.client.host if request.client else "unknown"
    if not limiter.allow(client_ip):
        raise AppError(429, "RATE_LIMITED", "Too many login attempts. Please try again later.")
