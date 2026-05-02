"""
Unit tests for the cache service.
"""

from app.services.cache_service import CacheService


class TestCacheService:
    """Tests for the two-tier cache."""

    def setup_method(self):
        self.cache = CacheService(max_size=3, ttl_seconds=10, firestore_service=None)

    def test_put_and_get(self):
        key = CacheService.make_key("How to register?")
        self.cache.put(key, "Visit voters.eci.gov.in")
        assert self.cache.get(key) == "Visit voters.eci.gov.in"

    def test_cache_miss(self):
        assert self.cache.get("nonexistent-key") is None

    def test_lru_eviction(self):
        """Oldest entry should be evicted when cache is full."""
        for i in range(4):  # max_size is 3
            key = CacheService.make_key(f"query-{i}")
            self.cache.put(key, f"response-{i}")

        # First entry should have been evicted
        first_key = CacheService.make_key("query-0")
        assert self.cache.get(first_key) is None

        # Last entry should exist
        last_key = CacheService.make_key("query-3")
        assert self.cache.get(last_key) == "response-3"

    def test_memory_size(self):
        assert self.cache.memory_size == 0
        key = CacheService.make_key("test")
        self.cache.put(key, "value")
        assert self.cache.memory_size == 1

    def test_make_key_deterministic(self):
        key1 = CacheService.make_key("hello", "en", False)
        key2 = CacheService.make_key("hello", "en", False)
        assert key1 == key2

    def test_make_key_varies_by_language(self):
        key_en = CacheService.make_key("hello", "en")
        key_hi = CacheService.make_key("hello", "hi")
        assert key_en != key_hi

    def test_make_key_varies_by_eli10(self):
        key_normal = CacheService.make_key("hello", "en", False)
        key_eli10 = CacheService.make_key("hello", "en", True)
        assert key_normal != key_eli10

    def test_clear(self):
        key = CacheService.make_key("test")
        self.cache.put(key, "value")
        self.cache.clear()
        assert self.cache.memory_size == 0
        assert self.cache.get(key) is None
