"""
Core election service — orchestrates FSM, Gemini, Cache, and Firestore.

This is the main business logic layer. Controllers call methods here;
this service coordinates between the FSM engine, AI service, cache,
and persistence layer.
"""

from __future__ import annotations

import json
import logging
import os

from ..engine.rules import UserContext
from ..engine.state_machine import ElectionFSM
from ..engine.states import ElectionState
from ..models.schemas import (
    AssessResponse,
    ChatResponse,
    FSMState,
    GuidanceResponse,
    GuidanceStep,
    ProgressInfo,
    QuickAction,
    SessionResponse,
    TimelineEvent,
    TimelineResponse,
)
from .cache_service import CacheService
from .firestore_service import FirestoreService
from .gemini_service import GeminiService

logger = logging.getLogger(__name__)

# ═════════════════════════════════════════════════════════════════════════════
# Data Loading
# ═════════════════════════════════════════════════════════════════════════════
_DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


def _load_json(filename: str) -> dict:
    path = os.path.join(_DATA_DIR, filename)
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


class ElectionService:
    """Main service orchestrating all election assistant logic."""

    def __init__(self):
        self.firestore = FirestoreService()
        self.gemini = GeminiService()
        self.cache = CacheService(
            max_size=256, ttl_seconds=604800, firestore_service=self.firestore
        )
        self.fsm = ElectionFSM()
        self._states_data = _load_json("states_data.json")
        self._i18n = {}

    def _get_i18n(self, lang: str) -> dict:
        if lang not in self._i18n:
            i18n_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "i18n")
            path = os.path.join(i18n_dir, f"{lang}.json")
            try:
                with open(path, encoding="utf-8") as f:
                    self._i18n[lang] = json.load(f)
            except Exception:
                self._i18n[lang] = {}
        return self._i18n[lang]

    def create_session(self, language: str = "en") -> SessionResponse:
        """Create a new assistant session."""
        session = self.firestore.create_session(language)
        strings = self._get_i18n(language)

        return SessionResponse(
            session_id=session["session_id"],
            current_state=FSMState.WELCOME,
            message=strings.get("welcome", "Welcome! Let's help you with the election process."),
            quick_actions=[
                QuickAction(
                    label=strings.get("check_eligibility", "Check Eligibility"),
                    action_id="check_eligibility",
                ),
                QuickAction(
                    label=strings.get("register_to_vote", "Register to Vote"),
                    action_id="register_to_vote",
                ),
                QuickAction(
                    label=strings.get("voting_day_info", "Voting Day Info"),
                    action_id="voting_day_info",
                ),
            ],
        )

    def assess_user(
        self, session_id: str, age: int, state: str, city: str = "", voter_status: str = "unknown"
    ) -> AssessResponse:
        """Evaluate user context through FSM and return guidance."""
        # Get or create session
        session = self.firestore.get_session(session_id)
        if not session:
            session = {
                "session_id": session_id,
                "current_state": "WELCOME",
                "state_history": ["WELCOME"],
                "language": "en",
            }

        user_ctx = UserContext(age=age, state=state, city=city, voter_status=voter_status)

        result = self.fsm.process_assessment(session, user_ctx)

        # Save context
        session["user_context"] = {
            "age": age,
            "state": state,
            "city": city,
            "voter_status": voter_status,
        }
        self.firestore.update_session(session_id, session)
        self.firestore.log_event(
            "state_transition",
            session_id,
            {
                "to_state": result.target_state.value,
                "age": age,
            },
        )

        guidance = self._build_guidance(
            result.target_state, state, city, session.get("language", "en")
        )
        progress = self._calc_progress(result.target_state)

        countdown = result.metadata.get("days_until_eligible") if result.metadata else None

        return AssessResponse(
            session_id=session_id,
            current_state=FSMState(result.target_state.value),
            guidance=guidance,
            progress=progress,
            next_actions=self._get_next_actions(result.target_state, session.get("language", "en")),
            countdown_days=countdown,
        )

    async def chat(
        self, session_id: str, message: str, language: str = "en", eli10_mode: bool = False
    ) -> ChatResponse:
        """Handle a free-form chat message."""
        session = self.firestore.get_session(session_id)
        user_context = session.get("user_context", {}) if session else {}
        user_context["current_state"] = (
            session.get("current_state", "WELCOME") if session else "WELCOME"
        )

        # Check cache first
        cache_key = self.cache.make_key(message, language, eli10_mode)
        cached = self.cache.get(cache_key)
        if cached:
            return ChatResponse(
                response=cached,
                source="cache",
                suggestions=self._get_suggestions(language),
                current_state=FSMState(user_context.get("current_state", "CHAT_MODE")),
            )

        # Call Gemini
        response = await self.gemini.generate_response(
            question=message,
            user_context=user_context,
            eli10_mode=eli10_mode,
            language=language,
        )

        # Cache the response
        self.cache.put(cache_key, response, query=message, language=language)

        self.firestore.log_event(
            "chat_query",
            session_id,
            {
                "language": language,
                "eli10": eli10_mode,
            },
        )

        return ChatResponse(
            response=response,
            source="gemini" if self.gemini.is_available else "static",
            suggestions=self._get_suggestions(language),
            current_state=FSMState(user_context.get("current_state", "CHAT_MODE")),
        )

    def get_timeline(self, state: str) -> TimelineResponse:
        """Get election timeline for a state."""
        timeline_data = _load_json("election_timeline.json")
        events = timeline_data.get(state, timeline_data.get("default", []))
        return TimelineResponse(
            state=state,
            events=[TimelineEvent(**e) for e in events],
        )

    def _build_guidance(
        self, state: ElectionState, user_state: str, city: str, language: str
    ) -> GuidanceResponse:
        strings = self._get_i18n(language)
        guides = {
            ElectionState.UNDERAGE_GUIDANCE: GuidanceResponse(
                title=strings.get("underage_title", "You're Not Eligible Yet — But You Will Be!"),
                steps=[
                    GuidanceStep(
                        step_number=1,
                        title="Learn About Democracy",
                        description="Understand how elections work and why your vote matters.",
                    ),
                    GuidanceStep(
                        step_number=2,
                        title="Know Your Rights",
                        description="Learn about fundamental rights and duties as an Indian citizen.",
                    ),
                    GuidanceStep(
                        step_number=3,
                        title="Prepare Documents",
                        description="Keep your Aadhaar, birth certificate, and school ID ready.",
                    ),
                    GuidanceStep(
                        step_number=4,
                        title="Register When Eligible",
                        description="Visit voters.eci.gov.in as soon as you turn 18.",
                    ),
                ],
                documents_needed=["Birth Certificate", "Aadhaar Card", "School ID"],
            ),
            ElectionState.REGISTRATION_GUIDE: GuidanceResponse(
                title=strings.get("registration_title", "Voter Registration Guide"),
                steps=[
                    GuidanceStep(
                        step_number=1,
                        title="Visit Official Portal",
                        description="Go to voters.eci.gov.in or download the Voter Helpline App.",
                    ),
                    GuidanceStep(
                        step_number=2,
                        title="Fill Form 6",
                        description="Complete the new voter registration form with your details.",
                    ),
                    GuidanceStep(
                        step_number=3,
                        title="Upload Documents",
                        description="Upload proof of age and proof of address.",
                    ),
                    GuidanceStep(
                        step_number=4,
                        title="Submit Application",
                        description="Submit and note your reference number.",
                    ),
                    GuidanceStep(
                        step_number=5,
                        title="BLO Verification",
                        description="A Booth Level Officer may visit your address for verification.",
                    ),
                    GuidanceStep(
                        step_number=6,
                        title="Receive EPIC",
                        description="Collect your Elector's Photo Identity Card.",
                    ),
                ],
                documents_needed=[
                    "Aadhaar Card",
                    "Birth Certificate or Class X Marksheet",
                    "Passport-size Photo",
                    "Address Proof",
                ],
                estimated_time="15-30 days",
                helpful_links=[
                    {"label": "ECI Voter Portal", "url": "https://voters.eci.gov.in/"},
                    {"label": "Helpline: 1950", "url": "tel:1950"},
                ],
            ),
            ElectionState.VOTING_DAY_READY: GuidanceResponse(
                title=strings.get("voting_title", "You're Ready to Vote!"),
                steps=[
                    GuidanceStep(
                        step_number=1,
                        title="Find Your Polling Station",
                        description="Check on the ECI app or voters.eci.gov.in.",
                    ),
                    GuidanceStep(
                        step_number=2,
                        title="Prepare Your ID",
                        description="Carry your EPIC or any valid government photo ID.",
                    ),
                    GuidanceStep(
                        step_number=3,
                        title="Reach the Booth",
                        description="Arrive during voting hours at your assigned polling station.",
                    ),
                    GuidanceStep(
                        step_number=4,
                        title="Identity Verification",
                        description="Present your ID to the polling officer.",
                    ),
                    GuidanceStep(
                        step_number=5,
                        title="Cast Your Vote",
                        description="Use the EVM to cast your vote in the booth.",
                    ),
                    GuidanceStep(
                        step_number=6,
                        title="Ink Mark",
                        description="Get the indelible ink mark on your left index finger.",
                    ),
                ],
                documents_needed=["Voter ID (EPIC)", "Any Government Photo ID"],
                helpful_links=[
                    {"label": "Find Your Polling Station", "url": "https://voters.eci.gov.in/"},
                ],
            ),
            ElectionState.ELI10_MODE: GuidanceResponse(
                title=strings.get("eli10_title", "Elections Made Simple! 🎉"),
                steps=[
                    GuidanceStep(
                        step_number=1,
                        title="What is Voting? 🗳️",
                        description="Voting is like picking your class monitor — but for the whole country!",
                    ),
                    GuidanceStep(
                        step_number=2,
                        title="Who Can Vote? 🤔",
                        description="Anyone who is 18 years old and an Indian citizen can vote.",
                    ),
                    GuidanceStep(
                        step_number=3,
                        title="How to Sign Up 📝",
                        description="Just like signing up for a library card — fill a form, show your ID.",
                    ),
                    GuidanceStep(
                        step_number=4,
                        title="Voting Day 🎯",
                        description="Go to your special voting place, press a button on the machine, done!",
                    ),
                ],
            ),
        }
        return guides.get(state, GuidanceResponse(title="Election Guide", steps=[]))

    def _calc_progress(self, state: ElectionState) -> ProgressInfo:
        progress_map = {
            ElectionState.WELCOME: (1, 5),
            ElectionState.ELIGIBILITY_CHECK: (2, 5),
            ElectionState.UNDERAGE_GUIDANCE: (3, 5),
            ElectionState.REGISTRATION_GUIDE: (3, 5),
            ElectionState.VOTING_DAY_READY: (4, 5),
            ElectionState.ELI10_MODE: (3, 5),
            ElectionState.CHAT_MODE: (3, 5),
        }
        current, total = progress_map.get(state, (1, 5))
        return ProgressInfo(
            current=current, total=total, percentage=round(current / total * 100, 1)
        )

    def _get_next_actions(self, state: ElectionState, language: str) -> list[QuickAction]:
        actions = {
            ElectionState.UNDERAGE_GUIDANCE: [
                QuickAction(label="Learn About Democracy", action_id="learn_democracy"),
                QuickAction(label="Ask a Question", action_id="chat"),
            ],
            ElectionState.REGISTRATION_GUIDE: [
                QuickAction(label="Start Registration", action_id="start_registration"),
                QuickAction(label="What Documents Do I Need?", action_id="documents"),
                QuickAction(label="Ask a Question", action_id="chat"),
            ],
            ElectionState.VOTING_DAY_READY: [
                QuickAction(label="Find My Polling Station", action_id="find_booth"),
                QuickAction(label="Voting Day Checklist", action_id="checklist"),
                QuickAction(label="Ask a Question", action_id="chat"),
            ],
            ElectionState.ELI10_MODE: [
                QuickAction(label="Tell Me More!", action_id="learn_more"),
                QuickAction(label="I Understand Now", action_id="back_to_normal"),
            ],
        }
        return actions.get(state, [QuickAction(label="Ask a Question", action_id="chat")])

    def _get_suggestions(self, language: str) -> list[str]:
        if language == "hi":
            return [
                "मतदाता पंजीकरण कैसे करें?",
                "कौन से दस्तावेज चाहिए?",
                "मतदान प्रक्रिया क्या है?",
            ]
        if language == "te":
            return [
                "ఓటరు నమోదు ఎలా చేయాలి?",
                "ఏ పత్రాలు అవసరం?",
                "ఓటింగ్ ప్రక్రియ ఎలా ఉంటుంది?",
            ]
        if language == "ta":
            return [
                "வாக்காளர் பதிவு எப்படி செய்வது?",
                "என்ன ஆவணங்கள் தேவை?",
                "வாக்களிப்பு செயல்முறை எப்படி?",
            ]
        if language == "kn":
            return [
                "ಮತದಾರರ ನೋಂದಣಿ ಹೇಗೆ ಮಾಡಬೇಕು?",
                "ಯಾವ ದಾಖಲೆಗಳು ಬೇಕು?",
                "ಮತದಾನ ಪ್ರಕ್ರಿಯೆ ಹೇಗೆ ನಡೆಯುತ್ತದೆ?",
            ]
        return [
            "How do I register to vote?",
            "What documents do I need?",
            "How does voting day work?",
        ]
