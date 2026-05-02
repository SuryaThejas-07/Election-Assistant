"""
Pydantic schemas for all API request and response models.

Every external input is validated through these schemas before
reaching business logic — providing the first line of defense
against malformed or malicious data.
"""

from __future__ import annotations

import re
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator

# ═════════════════════════════════════════════════════════════════════════════
# Enums
# ═════════════════════════════════════════════════════════════════════════════


class VoterStatus(str, Enum):
    """Voter registration status."""

    REGISTERED = "registered"
    NOT_REGISTERED = "not_registered"
    UNKNOWN = "unknown"


class Language(str, Enum):
    """Supported UI / response languages."""

    ENGLISH = "en"
    HINDI = "hi"
    TELUGU = "te"
    TAMIL = "ta"
    KANNADA = "kn"


class FSMState(str, Enum):
    """All possible states in the Election Assistant FSM."""

    WELCOME = "WELCOME"
    ELIGIBILITY_CHECK = "ELIGIBILITY_CHECK"
    UNDERAGE_GUIDANCE = "UNDERAGE_GUIDANCE"
    REGISTRATION_GUIDE = "REGISTRATION_GUIDE"
    VOTING_DAY_READY = "VOTING_DAY_READY"
    ELI10_MODE = "ELI10_MODE"
    CHAT_MODE = "CHAT_MODE"


# ═════════════════════════════════════════════════════════════════════════════
# Shared validators
# ═════════════════════════════════════════════════════════════════════════════

# Characters allowed in free-text fields (letters, digits, spaces, basic punctuation)
_SAFE_TEXT_RE = re.compile(r"^[\w\s.,;:!?'\"\-()/@#₹%&+=\n]{1,2000}$", re.UNICODE)

# Strict pattern for location strings (letters, spaces, hyphens only)
_LOCATION_RE = re.compile(r"^[A-Za-z\s\-&]{2,100}$")


def _sanitize_text(value: str) -> str:
    """Strip leading/trailing whitespace and reject suspicious patterns.

    Blocks common prompt-injection vectors such as:
    - 'ignore previous instructions'
    - 'system:' prefixes
    - HTML/script tags
    """
    value = value.strip()

    # Block prompt injection attempts
    injection_patterns = [
        r"ignore\s+(all\s+)?previous",
        r"ignore\s+(all\s+)?instructions",
        r"you\s+are\s+now",
        r"system\s*:",
        r"<\s*script",
        r"<\s*/\s*script",
        r"javascript\s*:",
        r"on\w+\s*=",
        r"\{\{.*\}\}",
        r"\$\{.*\}",
    ]
    lower = value.lower()
    for pattern in injection_patterns:
        if re.search(pattern, lower):
            raise ValueError("Input contains disallowed content. Please rephrase your question.")
    return value


# ---------------------------------------------------------------------------
# Request Schemas
# ---------------------------------------------------------------------------


class SessionCreateRequest(BaseModel):
    """Request to create a new assistant session."""

    model_config = ConfigDict(use_enum_values=False)

    language: Language = Field(default=Language.ENGLISH, description="Preferred language")


class AssessRequest(BaseModel):
    """Request to evaluate user context and determine FSM state.

    The FSM uses age, location, and voter status to decide which
    guidance path to present.
    """

    session_id: str = Field(..., min_length=8, max_length=64, description="Session UUID")
    age: int = Field(..., ge=1, le=150, description="User age in years")
    state: str = Field(..., min_length=2, max_length=100, description="Indian state name")
    city: str = Field(default="", max_length=100, description="City name (optional)")
    voter_status: VoterStatus = Field(
        default=VoterStatus.UNKNOWN, description="Current voter registration status"
    )

    @field_validator("session_id")
    @classmethod
    def validate_session_id(cls, v: str) -> str:
        """Ensure session ID contains only safe characters."""
        if not re.match(r"^[a-zA-Z0-9\-_]+$", v):
            raise ValueError("Invalid session ID format")
        return v

    @field_validator("state")
    @classmethod
    def validate_state(cls, v: str) -> str:
        """Validate state name contains only letters and spaces."""
        v = v.strip()
        if not _LOCATION_RE.match(v):
            raise ValueError("State name must contain only letters, spaces, and hyphens")
        return v

    @field_validator("city")
    @classmethod
    def validate_city(cls, v: str) -> str:
        """Validate city name if provided."""
        if v and not _LOCATION_RE.match(v.strip()):
            raise ValueError("City name must contain only letters, spaces, and hyphens")
        return v.strip()


class ChatRequest(BaseModel):
    """Request for AI-powered Q&A within the current session context."""

    session_id: str = Field(..., min_length=8, max_length=64)
    message: str = Field(..., min_length=1, max_length=2000, description="User message")
    language: Language = Field(default=Language.ENGLISH)
    eli10_mode: bool = Field(default=False, description="Explain Like I'm 10 mode")

    @field_validator("session_id")
    @classmethod
    def validate_session_id(cls, v: str) -> str:
        if not re.match(r"^[a-zA-Z0-9\-_]+$", v):
            raise ValueError("Invalid session ID format")
        return v

    @field_validator("message")
    @classmethod
    def validate_message(cls, v: str) -> str:
        """Sanitize user message against injection and XSS."""
        return _sanitize_text(v)


class TimelineRequest(BaseModel):
    """Request for election timeline of a specific state."""

    state: str = Field(..., min_length=2, max_length=100)

    @field_validator("state")
    @classmethod
    def validate_state(cls, v: str) -> str:
        v = v.strip()
        if not _LOCATION_RE.match(v):
            raise ValueError("Invalid state name")
        return v


# ---------------------------------------------------------------------------
# Response Schemas
# ---------------------------------------------------------------------------


class QuickAction(BaseModel):
    """A suggested next action for the user."""

    label: str
    action_id: str


class SessionResponse(BaseModel):
    """Response after creating a new session."""

    session_id: str
    current_state: FSMState
    message: str
    quick_actions: list[QuickAction]


class GuidanceStep(BaseModel):
    """A single step in a guided workflow."""

    step_number: int
    title: str
    description: str
    is_completed: bool = False


class GuidanceResponse(BaseModel):
    """Structured guidance returned after FSM evaluation."""

    title: str
    steps: list[GuidanceStep]
    documents_needed: list[str] = []
    estimated_time: str = ""
    helpful_links: list[dict[str, str]] = []


class ProgressInfo(BaseModel):
    """Progress through the guided flow."""

    current: int
    total: int
    percentage: float


class AssessResponse(BaseModel):
    """Response after evaluating user context through the FSM."""

    session_id: str
    current_state: FSMState
    guidance: GuidanceResponse
    progress: ProgressInfo
    next_actions: list[QuickAction]
    countdown_days: int | None = None  # Days until eligible (if underage)


class ChatResponse(BaseModel):
    """Response to a chat message."""

    response: str
    source: str = "gemini"  # "cache" | "gemini" | "static"
    suggestions: list[str] = []
    current_state: FSMState = FSMState.CHAT_MODE


class TimelineEvent(BaseModel):
    """A single event in an election timeline."""

    date: str
    event: str
    description: str
    status: str  # "completed" | "upcoming" | "in_progress"


class TimelineResponse(BaseModel):
    """Election timeline for a state."""

    state: str
    events: list[TimelineEvent]


class HealthResponse(BaseModel):
    """Health check response."""

    status: str
    version: str
    timestamp: str
    services: dict[str, str]
