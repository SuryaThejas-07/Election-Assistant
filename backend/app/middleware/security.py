"""
Input sanitization middleware.

Strips HTML tags and potentially dangerous content from request bodies.
Works alongside Pydantic validation for defense-in-depth.
"""

from __future__ import annotations

import logging
import re
from typing import TYPE_CHECKING

import bleach
from starlette.middleware.base import BaseHTTPMiddleware

if TYPE_CHECKING:
    from collections.abc import Callable

    from fastapi import Request, Response

logger = logging.getLogger(__name__)

# ═════════════════════════════════════════════════════════════════════════════
# Security Configuration
# ═════════════════════════════════════════════════════════════════════════════
# Tags that are never allowed in any input
DANGEROUS_PATTERNS = [
    re.compile(r"<\s*script", re.IGNORECASE),
    re.compile(r"javascript\s*:", re.IGNORECASE),
    re.compile(r"on\w+\s*=", re.IGNORECASE),
    re.compile(r"<\s*iframe", re.IGNORECASE),
    re.compile(r"<\s*object", re.IGNORECASE),
    re.compile(r"<\s*embed", re.IGNORECASE),
]


def sanitize_string(value: str) -> str:
    """Sanitize a string by stripping all HTML tags.

    Args:
        value: Raw input string.

    Returns:
        Cleaned string with HTML tags removed.
    """
    return bleach.clean(value, tags=[], strip=True).strip()


def contains_dangerous_content(value: str) -> bool:
    """Check if a string contains dangerous HTML/JS patterns.

    Args:
        value: Input to check.

    Returns:
        True if dangerous content is detected.
    """
    return any(pattern.search(value) for pattern in DANGEROUS_PATTERNS)


class SecurityMiddleware(BaseHTTPMiddleware):
    """Middleware that checks request bodies for dangerous content.

    This is a belt-and-suspenders approach — Pydantic validators
    also check for injection, but this catches anything that slips
    through at the HTTP layer.
    """

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        if request.method in ("POST", "PUT", "PATCH"):
            try:
                body = await request.body()
                body_str = body.decode("utf-8", errors="ignore")
                if contains_dangerous_content(body_str):
                    logger.warning(
                        "Dangerous content blocked",
                        extra={"path": request.url.path, "method": request.method},
                    )
                    from starlette.responses import JSONResponse

                    return JSONResponse(
                        status_code=400,
                        content={"error": "Request contains disallowed content."},
                    )
            except Exception:
                pass  # If we can't read the body, let it through for the handler

        return await call_next(request)
