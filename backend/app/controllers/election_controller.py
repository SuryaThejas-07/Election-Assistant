"""
Election API endpoints.

Thin controller layer — validates input (via Pydantic schemas),
delegates to the service layer, and returns structured responses.
No business logic lives here.
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException

from ..models.schemas import (
    AssessRequest,
    AssessResponse,
    ChatRequest,
    ChatResponse,
    SessionCreateRequest,
    SessionResponse,
    TimelineResponse,
)
from ..services.election_service import ElectionService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["election"])

# ═════════════════════════════════════════════════════════════════════════════
# Service singleton — initialized once, reused across requests
# ═════════════════════════════════════════════════════════════════════════════
_service = ElectionService()


@router.post("/session", response_model=SessionResponse, summary="Create new session")
async def create_session(request: SessionCreateRequest = None):
    """Create a new assistant session.

    Returns a session ID and initial welcome message with quick actions.
    """
    lang = request.language.value if request else "en"
    try:
        return _service.create_session(language=lang)
    except Exception as e:
        logger.error(f"Session creation failed: {e}")
        raise HTTPException(status_code=500, detail="Failed to create session") from e


@router.post("/assess", response_model=AssessResponse, summary="Assess user context")
async def assess_user(request: AssessRequest):
    """Submit user context for FSM evaluation.

    The FSM evaluates age, location, and voter status to determine
    the appropriate guidance path.
    """
    try:
        return _service.assess_user(
            session_id=request.session_id,
            age=request.age,
            state=request.state,
            city=request.city,
            voter_status=request.voter_status.value,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        logger.error(f"Assessment failed: {e}")
        raise HTTPException(status_code=500, detail="Assessment failed") from e


@router.post("/chat", response_model=ChatResponse, summary="Chat with assistant")
async def chat(request: ChatRequest):
    """Send a message to the AI assistant.

    Checks cache before calling Gemini API. Supports English and Hindi,
    and an optional ELI10 (Explain Like I'm 10) mode.
    """
    try:
        return await _service.chat(
            session_id=request.session_id,
            message=request.message,
            language=request.language.value,
            eli10_mode=request.eli10_mode,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        logger.error(f"Chat failed: {e}")
        raise HTTPException(status_code=500, detail="Chat service unavailable") from e


@router.get("/timeline", response_model=TimelineResponse, summary="Get election timeline")
async def get_timeline(state: str = "default"):
    """Get election timeline events for a specific Indian state."""
    try:
        return _service.get_timeline(state)
    except Exception as e:
        logger.error(f"Timeline fetch failed: {e}")
        raise HTTPException(status_code=500, detail="Timeline unavailable") from e
