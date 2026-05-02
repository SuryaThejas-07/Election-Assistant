"""Shared test fixtures."""

import os

import pytest

# Ensure test environment
os.environ.setdefault("APP_ENV", "testing")
os.environ.setdefault("GEMINI_API_KEY", "")
os.environ.setdefault("GOOGLE_CLOUD_PROJECT", "test-project")


@pytest.fixture
def sample_session():
    """A minimal session dict for FSM testing."""
    return {
        "session_id": "test-session-001",
        "current_state": "WELCOME",
        "state_history": ["WELCOME"],
        "language": "en",
        "user_context": {},
    }


@pytest.fixture
def registered_session():
    """A session that has already been assessed as registered."""
    return {
        "session_id": "test-session-002",
        "current_state": "VOTING_DAY_READY",
        "state_history": ["WELCOME", "ELIGIBILITY_CHECK", "VOTING_DAY_READY"],
        "language": "en",
        "user_context": {
            "age": 25,
            "state": "Maharashtra",
            "city": "Mumbai",
            "voter_status": "registered",
        },
    }
