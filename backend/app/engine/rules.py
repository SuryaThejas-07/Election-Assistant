"""
Decision rules for the Election FSM.

Each rule is a pure function that evaluates user context and returns
the appropriate target state. Rules are evaluated in priority order —
the first matching rule wins.

Design rationale:
- Rules are stateless and side-effect-free for testability.
- Each rule has a clear docstring explaining its condition.
- The rule engine is separate from the FSM to maintain SRP.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from .states import ElectionState


@dataclass(frozen=True)
class UserContext:
    """Immutable snapshot of user-provided context for rule evaluation.

    Attributes:
        age: User's age in years.
        state: Indian state of residence.
        city: City of residence (optional).
        voter_status: One of 'registered', 'not_registered', 'unknown'.
        is_confused: Whether the user indicated confusion.
    """

    age: int
    state: str
    city: str = ""
    voter_status: str = "unknown"
    is_confused: bool = False


@dataclass(frozen=True)
class RuleResult:
    """Result of a rule evaluation.

    Attributes:
        target_state: The FSM state to transition to.
        guidance_key: Key for looking up guidance content.
        metadata: Extra data specific to the rule (e.g., countdown days).
    """

    target_state: ElectionState
    guidance_key: str
    metadata: dict = None

    def __post_init__(self):
        # frozen dataclass workaround for mutable default
        if self.metadata is None:
            object.__setattr__(self, "metadata", {})


# ---------------------------------------------------------------------------
# Individual Rules (evaluated in priority order)
# ---------------------------------------------------------------------------


def rule_confused(ctx: UserContext) -> RuleResult | None:
    """PRIORITY 1: If the user is confused, switch to simplified mode.

    This takes highest priority because confused users need immediate
    help regardless of their eligibility status.
    """
    if ctx.is_confused:
        return RuleResult(
            target_state=ElectionState.ELI10_MODE,
            guidance_key="eli10_intro",
            metadata={"reason": "User indicated confusion"},
        )
    return None


def rule_underage(ctx: UserContext) -> RuleResult | None:
    """PRIORITY 2: If age < 18, guide toward future eligibility.

    Calculates exact days until the user turns 18 on the next
    qualifying date (January 1 of the relevant year).
    """
    if ctx.age < 18:
        # Calculate days until turning 18
        today = date.today()
        years_until_18 = 18 - ctx.age
        # Qualifying date is January 1 of the year they turn 18
        qualifying_year = today.year + years_until_18
        qualifying_date = date(qualifying_year, 1, 1)
        days_remaining = max(0, (qualifying_date - today).days)

        return RuleResult(
            target_state=ElectionState.UNDERAGE_GUIDANCE,
            guidance_key="underage",
            metadata={
                "days_until_eligible": days_remaining,
                "qualifying_date": qualifying_date.isoformat(),
                "qualifying_year": qualifying_year,
            },
        )
    return None


def rule_not_registered(ctx: UserContext) -> RuleResult | None:
    """PRIORITY 3: If 18+ and not registered, provide registration guide.

    Includes state-specific registration information.
    """
    if ctx.age >= 18 and ctx.voter_status in ("not_registered", "unknown"):
        return RuleResult(
            target_state=ElectionState.REGISTRATION_GUIDE,
            guidance_key="registration",
            metadata={
                "state": ctx.state,
                "city": ctx.city,
            },
        )
    return None


def rule_registered(ctx: UserContext) -> RuleResult | None:
    """PRIORITY 4: If 18+ and registered, provide voting-day readiness.

    This is the 'happy path' — the user is ready to vote.
    """
    if ctx.age >= 18 and ctx.voter_status == "registered":
        return RuleResult(
            target_state=ElectionState.VOTING_DAY_READY,
            guidance_key="voting_day",
            metadata={
                "state": ctx.state,
                "city": ctx.city,
            },
        )
    return None


# ---------------------------------------------------------------------------
# Rule Engine
# ---------------------------------------------------------------------------

# Rules are evaluated in this exact order. First match wins.
RULES = [
    rule_confused,
    rule_underage,
    rule_not_registered,
    rule_registered,
]


def evaluate_rules(ctx: UserContext) -> RuleResult:
    """Evaluate all rules against the given user context.

    Returns the result of the first matching rule. If no rule matches
    (which should not happen given the exhaustive set), defaults to
    the registration guide as the safest fallback.

    Args:
        ctx: Immutable user context snapshot.

    Returns:
        RuleResult with the target state and guidance key.
    """
    for rule in RULES:
        result = rule(ctx)
        if result is not None:
            return result

    # Defensive fallback — should never be reached with valid input
    return RuleResult(
        target_state=ElectionState.REGISTRATION_GUIDE,
        guidance_key="registration",
        metadata={"fallback": True},
    )
