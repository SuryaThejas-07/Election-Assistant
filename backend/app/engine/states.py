"""
FSM State definitions for the Election Education Assistant.

Each state represents a distinct phase in the user's journey through
the election education flow. States are immutable enum members to
prevent accidental mutation.

State Transition Diagram:
    WELCOME
        │
        ▼
    ELIGIBILITY_CHECK
        │
        ├──► UNDERAGE_GUIDANCE   (age < 18)
        ├──► REGISTRATION_GUIDE  (age >= 18, not registered)
        ├──► VOTING_DAY_READY    (age >= 18, registered)
        └──► ELI10_MODE          (confused flag set)
                │
                ▼
           CHAT_MODE  (free-form Q&A, reachable from any state)
"""

from enum import Enum


class ElectionState(str, Enum):
    """Enumeration of all FSM states.

    Each state maps to a specific user guidance context.
    The string values are used for serialization to Firestore and API responses.
    """

    # ── Entry States ──────────────────────────────────────────────────
    WELCOME = "WELCOME"
    """Initial state. Greets user, collects basic context."""

    ELIGIBILITY_CHECK = "ELIGIBILITY_CHECK"
    """Collects age, location, voter status to determine path."""

    # ── Terminal Guidance States ──────────────────────────────────────
    UNDERAGE_GUIDANCE = "UNDERAGE_GUIDANCE"
    """User is below 18. Shows countdown, civic education."""

    REGISTRATION_GUIDE = "REGISTRATION_GUIDE"
    """User is 18+ but not registered. Step-by-step Form 6 guide."""

    VOTING_DAY_READY = "VOTING_DAY_READY"
    """User is registered. Voting-day checklist, polling booth info."""

    # ── Special Modes ─────────────────────────────────────────────────
    ELI10_MODE = "ELI10_MODE"
    """Simplified language mode for confused or young users."""

    CHAT_MODE = "CHAT_MODE"
    """Free-form AI Q&A. Reachable from any guidance state."""


# Valid transitions: source_state → set of allowed target states
VALID_TRANSITIONS: dict[ElectionState, set[ElectionState]] = {
    ElectionState.WELCOME: {
        ElectionState.ELIGIBILITY_CHECK,
    },
    ElectionState.ELIGIBILITY_CHECK: {
        ElectionState.UNDERAGE_GUIDANCE,
        ElectionState.REGISTRATION_GUIDE,
        ElectionState.VOTING_DAY_READY,
        ElectionState.ELI10_MODE,
        ElectionState.CHAT_MODE,
    },
    ElectionState.UNDERAGE_GUIDANCE: {
        ElectionState.CHAT_MODE,
        ElectionState.ELI10_MODE,
        ElectionState.ELIGIBILITY_CHECK,  # Allow re-assessment
    },
    ElectionState.REGISTRATION_GUIDE: {
        ElectionState.CHAT_MODE,
        ElectionState.ELI10_MODE,
        ElectionState.VOTING_DAY_READY,  # After registration completes
        ElectionState.ELIGIBILITY_CHECK,
    },
    ElectionState.VOTING_DAY_READY: {
        ElectionState.CHAT_MODE,
        ElectionState.ELI10_MODE,
        ElectionState.ELIGIBILITY_CHECK,
    },
    ElectionState.ELI10_MODE: {
        ElectionState.CHAT_MODE,
        ElectionState.ELIGIBILITY_CHECK,
        ElectionState.UNDERAGE_GUIDANCE,
        ElectionState.REGISTRATION_GUIDE,
        ElectionState.VOTING_DAY_READY,
    },
    ElectionState.CHAT_MODE: {
        # Chat can return to any guidance state
        ElectionState.ELIGIBILITY_CHECK,
        ElectionState.UNDERAGE_GUIDANCE,
        ElectionState.REGISTRATION_GUIDE,
        ElectionState.VOTING_DAY_READY,
        ElectionState.ELI10_MODE,
    },
}
