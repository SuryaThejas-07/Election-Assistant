"""
Firestore service for session persistence, caching, and analytics.

All Firestore operations are encapsulated here to maintain clean
separation of concerns. The service layer never touches Firestore
directly — it always goes through this module.

Collections:
- sessions: User session state and FSM history.
- query_cache: Cached Gemini responses with TTL.
- analytics: Event tracking for observability.
"""

from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone

logger = logging.getLogger(__name__)
UTC = timezone.utc

# Firestore client is initialized lazily to support testing without GCP
_firestore_client = None


def _get_client():
    """Lazily initialize the Firestore client.

    This pattern allows the module to be imported without requiring
    GCP credentials, which is essential for testing.
    """
    global _firestore_client
    if _firestore_client is None:
        try:
            from google.cloud import firestore

            _firestore_client = firestore.Client()
            logger.info("Firestore client initialized")
        except Exception as e:
            logger.warning(f"Firestore initialization failed: {e}. Using mock mode.")
            return None
    return _firestore_client


class FirestoreService:
    """CRUD operations for Firestore collections.

    Provides methods for session management, query caching,
    and analytics event tracking.
    """

    def __init__(self):
        self._client = _get_client()

    @property
    def is_available(self) -> bool:
        """Check if Firestore is available (not in mock mode)."""
        return self._client is not None

    # ── Sessions ──────────────────────────────────────────────────────

    def create_session(self, language: str = "en") -> dict:
        """Create a new session document in Firestore.

        Args:
            language: Preferred language code.

        Returns:
            Dict containing the new session data.
        """
        session_id = str(uuid.uuid4())
        now = datetime.now(UTC)

        session_data = {
            "session_id": session_id,
            "created_at": now,
            "updated_at": now,
            "user_context": {},
            "current_state": "WELCOME",
            "state_history": ["WELCOME"],
            "interaction_count": 0,
            "language": language,
        }

        if self._client:
            try:
                self._client.collection("sessions").document(session_id).set(session_data)
                logger.info("Session created in Firestore", extra={"session_id": session_id})
            except Exception as e:
                logger.error(f"Failed to create session: {e}", extra={"session_id": session_id})
        else:
            logger.info("Session created (local mode)", extra={"session_id": session_id})

        return session_data

    def get_session(self, session_id: str) -> dict | None:
        """Retrieve a session by ID.

        Args:
            session_id: UUID of the session.

        Returns:
            Session dict or None if not found.
        """
        if not self._client:
            return None

        try:
            doc = self._client.collection("sessions").document(session_id).get()
            if doc.exists:
                return doc.to_dict()
        except Exception as e:
            logger.error(f"Failed to get session: {e}", extra={"session_id": session_id})

        return None

    def update_session(self, session_id: str, data: dict) -> None:
        """Update fields on an existing session document.

        Args:
            session_id: UUID of the session.
            data: Dict of fields to update.
        """
        if not self._client:
            return

        try:
            data["updated_at"] = datetime.now(UTC)
            self._client.collection("sessions").document(session_id).update(data)
        except Exception as e:
            logger.error(f"Failed to update session: {e}", extra={"session_id": session_id})

    # ── Query Cache ───────────────────────────────────────────────────

    def cache_response(
        self,
        cache_key: str,
        query: str,
        response: str,
        language: str,
        ttl: datetime,
    ) -> None:
        """Store a cached Gemini response.

        Args:
            cache_key: SHA-256 hash of the query.
            query: Original query text (for debugging).
            response: Gemini's response text.
            language: Language code.
            ttl: Expiration timestamp.
        """
        if not self._client:
            return

        try:
            self._client.collection("query_cache").document(cache_key).set(
                {
                    "cache_key": cache_key,
                    "query": query,
                    "response": response,
                    "language": language,
                    "created_at": datetime.now(UTC),
                    "ttl": ttl,
                }
            )
        except Exception as e:
            logger.warning(f"Cache write failed: {e}")

    def get_cached_response(self, cache_key: str) -> dict | None:
        """Retrieve a cached response by key.

        Args:
            cache_key: SHA-256 hash.

        Returns:
            Cache entry dict or None.
        """
        if not self._client:
            return None

        try:
            doc = self._client.collection("query_cache").document(cache_key).get()
            if doc.exists:
                return doc.to_dict()
        except Exception as e:
            logger.warning(f"Cache read failed: {e}")

        return None

    # ── Analytics ─────────────────────────────────────────────────────

    def log_event(self, event_type: str, session_id: str, data: dict = None) -> None:
        """Log an analytics event to Firestore.

        Args:
            event_type: Type of event (e.g., 'state_transition', 'query').
            session_id: Associated session ID.
            data: Additional event data.
        """
        if not self._client:
            return

        try:
            self._client.collection("analytics").add(
                {
                    "event_type": event_type,
                    "session_id": session_id,
                    "data": data or {},
                    "timestamp": datetime.now(UTC),
                }
            )
        except Exception as e:
            logger.warning(f"Analytics write failed: {e}")

    def check_health(self) -> bool:
        """Check Firestore connectivity.

        Returns:
            True if Firestore is reachable.
        """
        if not self._client:
            return False

        try:
            # Simple connectivity check — list one document
            list(self._client.collection("sessions").limit(1).stream())
            return True
        except Exception:
            return False
