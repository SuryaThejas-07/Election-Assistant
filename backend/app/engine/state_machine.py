"""
Finite State Machine for the Election Education Assistant.

The FSM manages the user's journey through election education,
enforcing valid state transitions and maintaining session history.

Key design decisions:
  - Transitions are validated against an explicit allow-list (VALID_TRANSITIONS).
  - The FSM is stateless itself — state is stored in the session dict
    and persisted to Firestore by the service layer.
  - All transitions are logged for observability.
"""

from __future__ import annotations

import logging

from .rules import RuleResult, UserContext, evaluate_rules
from .states import VALID_TRANSITIONS, ElectionState

logger = logging.getLogger(__name__)


class ElectionFSM:
    """Finite State Machine managing user journey through election education.

    The FSM does not hold state directly — it operates on session dicts
    passed in by the service layer, making it safe for concurrent use.

    Example usage:

        fsm = ElectionFSM()
        session = {"current_state": "WELCOME", "state_history": []}
        context = UserContext(
            age=22,
            state="Maharashtra",
            voter_status="not_registered"
        )
        result = fsm.process_assessment(session, context)
    """

    def process_assessment(self, session: dict, user_context: UserContext) -> RuleResult:
        """Evaluate user context and transition to the appropriate state.

        This is the main entry point for the FSM. It:
        1. Evaluates decision rules against the user context.
        2. Validates the transition is allowed.
        3. Updates the session's current state and history.

        Args:
            session: Mutable session dict (will be modified in place).
            user_context: Immutable snapshot of user-provided data.

        Returns:
            RuleResult containing the target state and guidance info.

        Raises:
            InvalidTransitionError: If the computed transition is not in
                the allow-list (indicates a bug in the rules).
        """
        current_state = ElectionState(session.get("current_state", "WELCOME"))

        # Step 1: Evaluate decision rules
        result = evaluate_rules(user_context)

        # Step 2: If we're in WELCOME, auto-transition through ELIGIBILITY_CHECK
        if current_state == ElectionState.WELCOME:
            self._apply_transition(session, current_state, ElectionState.ELIGIBILITY_CHECK)
            current_state = ElectionState.ELIGIBILITY_CHECK

        # Step 3: Apply the rule-determined transition
        self._apply_transition(session, current_state, result.target_state)

        logger.info(
            "FSM transition completed",
            extra={
                "from_state": current_state.value,
                "to_state": result.target_state.value,
                "guidance_key": result.guidance_key,
                "session_id": session.get("session_id", "unknown"),
            },
        )

        return result

    def transition_to_chat(self, session: dict) -> None:
        """Transition the session to CHAT_MODE for free-form Q&A.

        Preserves the previous guidance state so the user can return.

        Args:
            session: Mutable session dict.
        """
        current_state = ElectionState(session.get("current_state", "WELCOME"))
        if current_state != ElectionState.CHAT_MODE:
            session["previous_guidance_state"] = current_state.value
            self._apply_transition(session, current_state, ElectionState.CHAT_MODE)

    def return_from_chat(self, session: dict) -> ElectionState:
        """Return from CHAT_MODE to the previous guidance state.

        Args:
            session: Mutable session dict.

        Returns:
            The state returned to.
        """
        previous = session.get("previous_guidance_state", ElectionState.ELIGIBILITY_CHECK.value)
        target = ElectionState(previous)
        self._apply_transition(session, ElectionState.CHAT_MODE, target)
        return target

    def _apply_transition(
        self,
        session: dict,
        from_state: ElectionState,
        to_state: ElectionState,
    ) -> None:
        """Apply a state transition with validation.

        Args:
            session: Mutable session dict.
            from_state: Current state.
            to_state: Target state.

        Raises:
            InvalidTransitionError: If the transition is not allowed.
        """
        allowed = VALID_TRANSITIONS.get(from_state, set())
        if to_state not in allowed and from_state != to_state:
            logger.warning(
                "Invalid FSM transition attempted",
                extra={
                    "from_state": from_state.value,
                    "to_state": to_state.value,
                    "allowed": [s.value for s in allowed],
                },
            )
            raise InvalidTransitionError(
                f"Transition from {from_state.value} to {to_state.value} is not allowed. "
                f"Allowed: {[s.value for s in allowed]}"
            )

        session["current_state"] = to_state.value
        history = session.get("state_history", [])
        history.append(to_state.value)
        session["state_history"] = history

    def get_current_state(self, session: dict) -> ElectionState:
        """Get the current FSM state from a session dict.

        Args:
            session: Session dict.

        Returns:
            Current ElectionState.
        """
        return ElectionState(session.get("current_state", ElectionState.WELCOME.value))


class InvalidTransitionError(Exception):
    """Raised when an FSM transition violates the transition table."""

    pass
