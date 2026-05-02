"""
Unit tests for the FSM state machine and decision rules.

Tests cover:
- All state transitions
- Decision rules for each user context
- Invalid transition rejection
- Edge cases (boundary ages, missing data)
"""

from app.engine.rules import (
    UserContext,
    evaluate_rules,
    rule_confused,
    rule_not_registered,
    rule_registered,
    rule_underage,
)
from app.engine.state_machine import ElectionFSM
from app.engine.states import ElectionState


class TestDecisionRules:
    """Tests for individual decision rules."""

    def test_rule_confused_returns_eli10(self):
        ctx = UserContext(age=25, state="Maharashtra", is_confused=True)
        result = rule_confused(ctx)
        assert result is not None
        assert result.target_state == ElectionState.ELI10_MODE

    def test_rule_confused_skips_when_not_confused(self):
        ctx = UserContext(age=25, state="Maharashtra", is_confused=False)
        result = rule_confused(ctx)
        assert result is None

    def test_rule_underage_for_minor(self):
        ctx = UserContext(age=16, state="Delhi")
        result = rule_underage(ctx)
        assert result is not None
        assert result.target_state == ElectionState.UNDERAGE_GUIDANCE
        assert result.metadata["days_until_eligible"] >= 0

    def test_rule_underage_skips_adult(self):
        ctx = UserContext(age=18, state="Delhi")
        result = rule_underage(ctx)
        assert result is None

    def test_rule_underage_boundary_17(self):
        ctx = UserContext(age=17, state="Kerala")
        result = rule_underage(ctx)
        assert result is not None
        assert result.target_state == ElectionState.UNDERAGE_GUIDANCE

    def test_rule_not_registered(self):
        ctx = UserContext(age=22, state="Maharashtra", voter_status="not_registered")
        result = rule_not_registered(ctx)
        assert result is not None
        assert result.target_state == ElectionState.REGISTRATION_GUIDE

    def test_rule_not_registered_unknown_status(self):
        ctx = UserContext(age=30, state="Gujarat", voter_status="unknown")
        result = rule_not_registered(ctx)
        assert result is not None
        assert result.target_state == ElectionState.REGISTRATION_GUIDE

    def test_rule_registered(self):
        ctx = UserContext(age=45, state="Tamil Nadu", voter_status="registered")
        result = rule_registered(ctx)
        assert result is not None
        assert result.target_state == ElectionState.VOTING_DAY_READY

    def test_rule_registered_skips_unregistered(self):
        ctx = UserContext(age=25, state="Punjab", voter_status="not_registered")
        result = rule_registered(ctx)
        assert result is None


class TestRuleEvaluation:
    """Tests for the rule evaluation engine (priority ordering)."""

    def test_confused_takes_priority_over_underage(self):
        """Confused flag should win even if the user is underage."""
        ctx = UserContext(age=15, state="Bihar", is_confused=True)
        result = evaluate_rules(ctx)
        assert result.target_state == ElectionState.ELI10_MODE

    def test_underage_takes_priority_over_registration(self):
        ctx = UserContext(age=16, state="Delhi", voter_status="not_registered")
        result = evaluate_rules(ctx)
        assert result.target_state == ElectionState.UNDERAGE_GUIDANCE

    def test_adult_unregistered_gets_registration(self):
        ctx = UserContext(age=20, state="Rajasthan", voter_status="not_registered")
        result = evaluate_rules(ctx)
        assert result.target_state == ElectionState.REGISTRATION_GUIDE

    def test_adult_registered_gets_voting_day(self):
        ctx = UserContext(age=35, state="UP", voter_status="registered")
        result = evaluate_rules(ctx)
        assert result.target_state == ElectionState.VOTING_DAY_READY

    def test_minimum_age_boundary(self):
        ctx = UserContext(age=1, state="Goa")
        result = evaluate_rules(ctx)
        assert result.target_state == ElectionState.UNDERAGE_GUIDANCE

    def test_exact_18_not_registered(self):
        ctx = UserContext(age=18, state="Assam", voter_status="not_registered")
        result = evaluate_rules(ctx)
        assert result.target_state == ElectionState.REGISTRATION_GUIDE

    def test_exact_18_registered(self):
        ctx = UserContext(age=18, state="Kerala", voter_status="registered")
        result = evaluate_rules(ctx)
        assert result.target_state == ElectionState.VOTING_DAY_READY


class TestFSMTransitions:
    """Tests for the FSM state machine."""

    def setup_method(self):
        self.fsm = ElectionFSM()

    def test_welcome_to_registration(self, sample_session):
        """WELCOME → ELIGIBILITY_CHECK → REGISTRATION_GUIDE."""
        ctx = UserContext(age=22, state="Maharashtra", voter_status="not_registered")
        result = self.fsm.process_assessment(sample_session, ctx)
        assert result.target_state == ElectionState.REGISTRATION_GUIDE
        assert sample_session["current_state"] == "REGISTRATION_GUIDE"
        assert "ELIGIBILITY_CHECK" in sample_session["state_history"]

    def test_welcome_to_underage(self, sample_session):
        ctx = UserContext(age=15, state="Delhi")
        result = self.fsm.process_assessment(sample_session, ctx)
        assert result.target_state == ElectionState.UNDERAGE_GUIDANCE

    def test_welcome_to_voting_ready(self, sample_session):
        ctx = UserContext(age=30, state="Gujarat", voter_status="registered")
        result = self.fsm.process_assessment(sample_session, ctx)
        assert result.target_state == ElectionState.VOTING_DAY_READY

    def test_transition_to_chat(self, registered_session):
        self.fsm.transition_to_chat(registered_session)
        assert registered_session["current_state"] == "CHAT_MODE"
        assert registered_session["previous_guidance_state"] == "VOTING_DAY_READY"

    def test_return_from_chat(self, registered_session):
        self.fsm.transition_to_chat(registered_session)
        returned_state = self.fsm.return_from_chat(registered_session)
        assert returned_state == ElectionState.VOTING_DAY_READY

    def test_state_history_accumulates(self, sample_session):
        ctx = UserContext(age=22, state="Maharashtra", voter_status="not_registered")
        self.fsm.process_assessment(sample_session, ctx)
        assert len(sample_session["state_history"]) >= 3  # WELCOME + ELIGIBILITY + REGISTRATION

    def test_get_current_state(self, sample_session):
        state = self.fsm.get_current_state(sample_session)
        assert state == ElectionState.WELCOME
