from functools import lru_cache
from typing import Literal
from urllib.parse import urlsplit

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_env: Literal["development", "production", "test"] = "development"
    llm_provider: Literal["disabled", "openai"] = "disabled"
    llm_api_key: SecretStr | None = None
    llm_model: str | None = None
    llm_timeout_seconds: float = 20.0
    max_request_body_bytes: int = Field(default=8192, ge=1, le=65536)
    cors_origins: str = "http://localhost:3000"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    @field_validator("llm_model")
    @classmethod
    def normalize_model(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None

    @field_validator("cors_origins")
    @classmethod
    def validate_cors_origins(cls, value: str) -> str:
        origins = [origin.strip() for origin in value.split(",") if origin.strip()]
        if not origins:
            raise ValueError("CORS_ORIGINS must contain at least one explicit origin")
        for origin in origins:
            parsed = urlsplit(origin)
            if origin == "*" or parsed.scheme not in {"http", "https"} or not parsed.netloc:
                raise ValueError("CORS_ORIGINS must contain explicit http or https origins, not wildcards")
            if parsed.path not in {"", "/"} or parsed.query or parsed.fragment:
                raise ValueError("CORS_ORIGINS entries must be origins without paths or query strings")
        return ",".join(origins)

    @field_validator("llm_timeout_seconds")
    @classmethod
    def positive_timeout(cls, value: float) -> float:
        if value <= 0:
            raise ValueError("LLM_TIMEOUT_SECONDS must be greater than zero")
        return value

    @model_validator(mode="after")
    def validate_provider_configuration(self) -> "Settings":
        if self.llm_provider == "openai":
            if not self.llm_api_key or not self.llm_api_key.get_secret_value().strip():
                raise ValueError("LLM_API_KEY is required when LLM_PROVIDER=openai")
            if not self.llm_model:
                raise ValueError("LLM_MODEL is required when LLM_PROVIDER=openai")
        if self.app_env == "production":
            origins = self.allowed_origins
            if any("localhost" in origin or "127.0.0.1" in origin for origin in origins):
                raise ValueError("Production CORS_ORIGINS must use deployed frontend origins")
        return self

    @property
    def allowed_origins(self) -> list[str]:
        return [origin.strip().rstrip("/") for origin in self.cors_origins.split(",")]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
