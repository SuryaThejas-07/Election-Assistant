"""
FastAPI application entry point.

Configures CORS, middleware stack, structured logging, and route mounting.
Middleware order matters — logging wraps security wraps rate limiting.
"""

from __future__ import annotations

import json
import logging
import sys

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from .config import get_settings
from .controllers.election_controller import router as election_router
from .controllers.health_controller import router as health_router
from .middleware.logging_middleware import LoggingMiddleware
from .middleware.rate_limiter import RateLimitMiddleware
from .middleware.security import SecurityMiddleware

# ═════════════════════════════════════════════════════════════════════════════
# Structured JSON Logging (Cloud Logging compatible)
# ═════════════════════════════════════════════════════════════════════════════


class JSONFormatter(logging.Formatter):
    """Format log records as JSON for Cloud Logging ingestion."""

    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "severity": record.levelname,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        # Include extra fields if present
        if hasattr(record, "request_id"):
            log_entry["request_id"] = record.request_id
        if hasattr(record, "session_id"):
            log_entry["session_id"] = record.session_id

        # Merge any extra dict attributes
        for key in (
            "request_id",
            "method",
            "path",
            "status_code",
            "duration_ms",
            "client_ip",
            "error",
            "cache_key",
            "from_state",
            "to_state",
            "guidance_key",
            "model",
            "input_length",
            "output_length",
            "key",
            "count",
        ):
            val = getattr(record, key, None)
            if val is not None:
                log_entry[key] = val

        if record.exc_info and record.exc_info[1]:
            log_entry["exception"] = str(record.exc_info[1])

        return json.dumps(log_entry, default=str)


def setup_logging() -> None:
    """Configure structured JSON logging."""
    settings = get_settings()
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JSONFormatter())

    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.addHandler(handler)
    root_logger.setLevel(getattr(logging, settings.log_level.upper(), logging.INFO))


# ═════════════════════════════════════════════════════════════════════════════
# Security Headers Middleware
# ═════════════════════════════════════════════════════════════════════════════


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add security headers to all responses."""

    async def dispatch(self, request, call_next) -> Response:
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
            "style-src 'self' 'unsafe-inline'; img-src 'self' data: https:; "
            "font-src 'self' data: https:; connect-src 'self' https://"
        )
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        return response


# ═════════════════════════════════════════════════════════════════════════════
# App Factory
# ═════════════════════════════════════════════════════════════════════════════


def create_app() -> FastAPI:
    """Create and configure the FastAPI application.

    Returns:
        Configured FastAPI app with all middleware and routes.
    """
    setup_logging()
    settings = get_settings()

    app = FastAPI(
        title="Election Education Assistant API",
        description="AI-powered election process education for Indian citizens with comprehensive guidance on voter registration, eligibility checks, and election-day information.",
        version=settings.app_version,
        docs_url="/api/docs" if settings.app_env != "production" else None,
        redoc_url="/api/redoc" if settings.app_env != "production" else None,
        openapi_tags=[
            {"name": "election", "description": "Election assistance endpoints"},
            {"name": "health", "description": "Service health checks"},
        ],
    )

    # ── CORS ──────────────────────────────────────────────────────────
    origins = [
        "http://localhost:3000",
        "http://localhost:8080",
        "https://election-frontend-87465260206.asia-south1.run.app",
    ]
    if settings.allowed_origins:
        origins.extend(settings.allowed_origins.split(","))

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type", "Authorization", "X-Request-ID"],
    )

    # ── Middleware Stack (outermost first) ─────────────────────────────
    app.add_middleware(SecurityHeadersMiddleware)  # Must be first (outermost)
    app.add_middleware(LoggingMiddleware)
    app.add_middleware(SecurityMiddleware)
    app.add_middleware(RateLimitMiddleware)

    # ── Routes ────────────────────────────────────────────────────────
    app.include_router(election_router)
    app.include_router(health_router)

    return app


# Create the app instance for uvicorn
app = create_app()
