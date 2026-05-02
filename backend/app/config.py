"""
Application configuration loaded from environment variables.

Uses pydantic-settings for type-safe, validated configuration.
All secrets are loaded from environment — never hardcoded.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Centralized application settings.

    Attributes:
        app_env: Deployment environment (development | staging | production).
        app_version: Semantic version string for health checks and logging.
        google_cloud_project: GCP project ID for Firestore and Logging.
        gemini_api_key: API key for Google Gemini generative AI.
        firestore_database: Firestore database name (usually '(default)').
        log_level: Logging verbosity (DEBUG | INFO | WARNING | ERROR).
        rate_limit_per_minute: Max API requests per session per minute.
        cache_ttl_seconds: Time-to-live for cached Gemini responses.
        cache_max_size: Maximum entries in the in-memory LRU cache.
        allowed_origins: Comma-separated list of allowed CORS origins.
    """

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # ─────────────────────────────────────────────────────────────────────────
    # Application
    # ─────────────────────────────────────────────────────────────────────────
    app_env: str = "development"
    app_version: str = "1.0.0"

    # ─────────────────────────────────────────────────────────────────────────
    # Google Cloud
    # ─────────────────────────────────────────────────────────────────────────
    google_cloud_project: str = ""
    gemini_api_key: str = ""
    firestore_database: str = "(default)"

    # ─────────────────────────────────────────────────────────────────────────
    # Logging
    # ─────────────────────────────────────────────────────────────────────────
    log_level: str = "INFO"

    # ─────────────────────────────────────────────────────────────────────────
    # Rate Limiting
    # ─────────────────────────────────────────────────────────────────────────
    rate_limit_per_minute: int = 30

    # ─────────────────────────────────────────────────────────────────────────
    # Caching
    # ─────────────────────────────────────────────────────────────────────────
    cache_ttl_seconds: int = 604800  # 7 days
    cache_max_size: int = 256

    # ─────────────────────────────────────────────────────────────────────────
    # CORS
    # ─────────────────────────────────────────────────────────────────────────
    allowed_origins: str = ""


@lru_cache
def get_settings() -> Settings:
    """Return a cached singleton of application settings.

    Using lru_cache ensures the .env file is read only once
    and the same Settings instance is reused across the app.
    """
    return Settings()
