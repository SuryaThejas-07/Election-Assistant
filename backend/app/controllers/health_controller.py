"""Health check endpoint with service dependency checks."""

from __future__ import annotations

import logging
from datetime import datetime, timezone

from fastapi import APIRouter

from ..config import get_settings
from ..models.schemas import HealthResponse
from ..services.firestore_service import FirestoreService
from ..services.gemini_service import GeminiService

logger = logging.getLogger(__name__)
router = APIRouter(tags=["health"])
UTC = timezone.utc

_firestore = FirestoreService()
_gemini = GeminiService()


@router.get("/api/health", response_model=HealthResponse, summary="Health check")
@router.get("/health", response_model=HealthResponse, include_in_schema=False)
async def health_check():
    """Check the health of all service dependencies.

    Returns the status of Firestore, Gemini, and overall system health.
    Used by Cloud Run for liveness/readiness probes.
    """
    settings = get_settings()

    services = {
        "firestore": "ok" if _firestore.is_available else "unavailable",
        "gemini": "ok" if _gemini.is_available else "unavailable",
    }

    overall = "healthy" if all(v == "ok" for v in services.values()) else "degraded"

    return HealthResponse(
        status=overall,
        version=settings.app_version,
        timestamp=datetime.now(UTC).isoformat(),
        services=services,
    )
