import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_openai_provider_requires_key_and_model():
    with pytest.raises(ValidationError, match="LLM_API_KEY"):
        Settings(llm_provider="openai", llm_model="model-x")
    with pytest.raises(ValidationError, match="LLM_MODEL"):
        Settings(llm_provider="openai", llm_api_key="secret")


def test_production_rejects_local_and_wildcard_cors():
    with pytest.raises(ValidationError, match="Production CORS"):
        Settings(app_env="production", cors_origins="http://localhost:3000")
    with pytest.raises(ValidationError, match="wildcards"):
        Settings(cors_origins="*")


def test_production_accepts_explicit_deployed_origin():
    settings = Settings(app_env="production", cors_origins="https://chat.example.org")
    assert settings.allowed_origins == ["https://chat.example.org"]
