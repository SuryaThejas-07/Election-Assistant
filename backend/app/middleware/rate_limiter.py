"""
Session-based rate limiter middleware.

Implements a token-bucket algorithm per session ID.
Tracks request counts in-memory with automatic expiry.
"""

from __future__ import annotations

import logging
import time
from collections import defaultdict
from typing import TYPE_CHECKING

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from ..config import get_settings

if TYPE_CHECKING:
    from collections.abc import Callable

    from fastapi import Request, Response

logger = logging.getLogger(__name__)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Token-bucket rate limiter keyed by session ID or client IP.

    If a session_id is present in the request body or query params,
    it is used as the bucket key. Otherwise, falls back to client IP.
    """

    def __init__(self, app, max_requests: int = None, window_seconds: int = 60):
        super().__init__(app)
        settings = get_settings()
        self._max_requests = max_requests or settings.rate_limit_per_minute
        self._window = window_seconds
        self._buckets: dict[str, list[float]] = defaultdict(list)

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Skip rate limiting for health checks
        if request.url.path in ("/api/health", "/health"):
            return await call_next(request)

        # Determine bucket key
        key = self._get_key(request)

        # Clean old entries
        now = time.time()
        self._buckets[key] = [t for t in self._buckets[key] if now - t < self._window]

        # Check rate
        if len(self._buckets[key]) >= self._max_requests:
            logger.warning(
                "Rate limit exceeded", extra={"key": key, "count": len(self._buckets[key])}
            )
            return JSONResponse(
                status_code=429,
                content={
                    "error": "Too many requests. Please wait before trying again.",
                    "retry_after_seconds": self._window,
                },
            )

        # Record request
        self._buckets[key].append(now)
        return await call_next(request)

    def _get_key(self, request: Request) -> str:
        """Extract rate-limit key from request."""
        # Try session_id from query params
        session_id = request.query_params.get("session_id")
        if session_id:
            return f"session:{session_id}"

        # Fall back to client IP
        client_ip = request.client.host if request.client else "unknown"
        return f"ip:{client_ip}"
