"""
Two-tier cache service: in-memory LRU + Firestore-backed.

Cache strategy:
1. Check in-memory LRU first (fastest, ~0ms).
2. On miss, check Firestore query_cache collection (~50ms).
3. On miss, the caller invokes Gemini and writes back to both tiers.

TTL is enforced at both tiers. Firestore documents include a ttl field
so stale entries can be cleaned by a scheduled job or ignored on read.
"""

from __future__ import annotations

import hashlib
import logging
import time
from collections import OrderedDict
from datetime import datetime, timedelta, timezone

logger = logging.getLogger(__name__)
UTC = timezone.utc


class CacheService:
    """Two-tier caching: in-memory LRU + Firestore persistence.

    The in-memory tier uses an OrderedDict-based LRU with configurable
    max size. The Firestore tier provides persistence across restarts.

    Args:
        max_size: Maximum number of entries in the LRU cache.
        ttl_seconds: Time-to-live for cached entries (both tiers).
        firestore_service: Optional Firestore service for the second tier.
    """

    def __init__(
        self,
        max_size: int = 256,
        ttl_seconds: int = 604800,
        firestore_service=None,
    ):
        self._cache: OrderedDict[str, dict] = OrderedDict()
        self._max_size = max_size
        self._ttl_seconds = ttl_seconds
        self._firestore = firestore_service

    @staticmethod
    def make_key(query: str, language: str = "en", eli10: bool = False) -> str:
        """Generate a deterministic cache key from query parameters.

        Uses SHA-256 to create a fixed-length key from the normalized
        query string, language, and mode flag.

        Args:
            query: The user's question (will be lowercased and stripped).
            language: Language code ('en' or 'hi').
            eli10: Whether ELI10 mode is active.

        Returns:
            Hex-encoded SHA-256 hash string.
        """
        normalized = f"{query.strip().lower()}|{language}|{eli10}"
        return hashlib.sha256(normalized.encode("utf-8")).hexdigest()

    def get(self, key: str) -> str | None:
        """Look up a cached response by key.

        Checks in-memory LRU first, then falls back to Firestore.
        Expired entries are evicted and None is returned.

        Args:
            key: Cache key (SHA-256 hash).

        Returns:
            Cached response string, or None on miss.
        """
        # Tier 1: In-memory LRU
        entry = self._cache.get(key)
        if entry is not None:
            if time.time() < entry["expires_at"]:
                # Move to end (most recently used)
                self._cache.move_to_end(key)
                logger.debug("Cache HIT (memory)", extra={"cache_key": key[:12]})
                return entry["response"]
            else:
                # Expired — evict
                del self._cache[key]

        # Tier 2: Firestore
        if self._firestore is not None:
            try:
                fs_entry = self._firestore.get_cached_response(key)
                if fs_entry is not None:
                    # Check TTL
                    ttl = fs_entry.get("ttl")
                    if (
                        ttl
                        and isinstance(ttl, datetime)
                        and ttl.replace(tzinfo=UTC) > datetime.now(UTC)
                    ):
                        # Promote to in-memory cache
                        self._put_memory(key, fs_entry["response"], fs_entry["ttl"])
                        logger.debug("Cache HIT (firestore)", extra={"cache_key": key[:12]})
                        return fs_entry["response"]
            except Exception as e:
                logger.warning("Firestore cache read failed", extra={"error": str(e)})

        logger.debug("Cache MISS", extra={"cache_key": key[:12]})
        return None

    def put(self, key: str, response: str, query: str = "", language: str = "en") -> None:
        """Store a response in both cache tiers.

        Args:
            key: Cache key (SHA-256 hash).
            response: The response string to cache.
            query: Original query (stored in Firestore for debugging).
            language: Language code.
        """
        expires_at = datetime.now(UTC) + timedelta(seconds=self._ttl_seconds)

        # Tier 1: In-memory
        self._put_memory(key, response, expires_at)

        # Tier 2: Firestore
        if self._firestore is not None:
            try:
                self._firestore.cache_response(
                    cache_key=key,
                    query=query,
                    response=response,
                    language=language,
                    ttl=expires_at,
                )
            except Exception as e:
                logger.warning("Firestore cache write failed", extra={"error": str(e)})

    def _put_memory(self, key: str, response: str, expires_at) -> None:
        """Insert into the in-memory LRU, evicting oldest if at capacity."""
        if key in self._cache:
            self._cache.move_to_end(key)
        elif len(self._cache) >= self._max_size:
            # Evict least recently used
            evicted_key, _ = self._cache.popitem(last=False)
            logger.debug("Cache LRU eviction", extra={"evicted_key": evicted_key[:12]})

        ts = expires_at
        if isinstance(ts, datetime):
            ts = ts.timestamp()

        self._cache[key] = {
            "response": response,
            "expires_at": ts,
        }

    def clear(self) -> None:
        """Clear the in-memory cache. Does not clear Firestore."""
        self._cache.clear()
        logger.info("In-memory cache cleared")

    @property
    def memory_size(self) -> int:
        """Current number of entries in the in-memory cache."""
        return len(self._cache)
