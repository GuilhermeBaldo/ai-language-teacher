"""Configuration management for the AI Language Tutor."""

from typing import Literal

from pydantic import ConfigDict
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    app_name: str = "AI Language Tutor"
    debug: bool = False
    environment: Literal["development", "staging", "production"] = "development"

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    # Database
    database_url: str = "sqlite:///./app.db"
    database_echo: bool = False

    # Supabase
    supabase_url: str | None = None
    supabase_key: str | None = None
    supabase_service_role_key: str | None = None

    # Vector Store
    vector_store_type: Literal["faiss", "pgvector"] = "pgvector"
    vector_store_path: str = "./data/vector_store"

    # OpenAI
    openai_api_key: str | None = None
    openai_model: str = "gpt-3.5-turbo"
    openai_temperature: float = 0.7

    # Telegram
    telegram_bot_token: str | None = None
    telegram_webhook_url: str | None = None
    telegram_webhook_port: int = 8443

    # Feature Flags
    tts_enabled: bool = False
    ru_enabled: bool = True
    es_enabled: bool = True
    srs_enabled: bool = True  # Spaced Repetition System

    # Logging
    log_level: str = "INFO"
    log_format: str = "json"

    model_config = ConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=False
    )


# Global settings instance
settings = Settings()
