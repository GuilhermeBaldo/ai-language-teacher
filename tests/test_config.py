"""Tests for configuration management."""

import pytest
from pydantic import ValidationError

from app.config import Settings


def test_default_settings():
    """Test that default settings are loaded correctly."""
    # Create settings without loading .env file to test defaults
    settings = Settings(_env_file=None)

    # Test default values
    assert settings.app_name == "AI Language Tutor"
    assert settings.debug is False
    assert settings.environment == "development"
    assert settings.api_host == "0.0.0.0"
    assert settings.api_port == 8000
    assert settings.database_url == "sqlite:///./app.db"
    assert settings.vector_store_type == "pgvector"
    assert settings.openai_model == "gpt-3.5-turbo"
    assert settings.openai_temperature == 0.7
    assert settings.log_level == "INFO"
    assert settings.log_format == "json"


def test_environment_validation():
    """Test that environment field validates correctly."""
    # Valid environments
    valid_envs = ["development", "staging", "production"]
    for env in valid_envs:
        settings = Settings(environment=env)
        assert settings.environment == env

    # Invalid environment should raise ValidationError
    with pytest.raises(ValidationError):
        Settings(environment="invalid")


def test_feature_flags():
    """Test feature flag defaults."""
    settings = Settings()

    assert settings.tts_enabled is False
    assert settings.ru_enabled is True
    assert settings.es_enabled is True
    assert settings.srs_enabled is True


def test_database_url_validation():
    """Test database URL validation."""
    # Valid URLs
    valid_urls = [
        "sqlite:///./app.db",
        "postgresql://user:pass@localhost:5432/db",
        "mysql://user:pass@localhost:3306/db",
    ]

    for url in valid_urls:
        settings = Settings(database_url=url)
        assert settings.database_url == url


def test_vector_store_validation():
    """Test vector store type validation."""
    # Valid types
    valid_types = ["faiss", "pgvector"]
    for store_type in valid_types:
        settings = Settings(vector_store_type=store_type)
        assert settings.vector_store_type == store_type

    # Invalid type should raise ValidationError
    with pytest.raises(ValidationError):
        Settings(vector_store_type="invalid")


def test_log_level_validation():
    """Test log level validation."""
    valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
    for level in valid_levels:
        settings = Settings(log_level=level)
        assert settings.log_level == level


def test_log_format_validation():
    """Test log format validation."""
    valid_formats = ["json", "text"]
    for fmt in valid_formats:
        settings = Settings(log_format=fmt)
        assert settings.log_format == fmt


def test_env_file_loading():
    """Test that .env file is properly loaded when it exists."""
    # This test will use the actual .env file if it exists
    settings = Settings()

    # If .env file exists and has DEBUG=true, it should be True
    # If no .env file, it should use the default False
    assert isinstance(settings.debug, bool)
    assert settings.app_name == "AI Language Tutor"
    assert settings.environment in ["development", "staging", "production"]
