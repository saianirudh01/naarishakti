"""Choose a model from environment settings. Add new providers here."""

from collections.abc import Mapping

from .anthropic_model import AnthropicModel
from .base import Model, ModelError, ModelRequest, ModelResult
from .groq_model import GroqModel

PROVIDERS = {"anthropic": AnthropicModel, "groq": GroqModel}
DEFAULT_TIMEOUT_SECONDS = 30.0


class UnconfiguredModel:
    """Used until LLM_* settings exist, so the app can still start."""

    def generate(self, request: ModelRequest) -> ModelResult:
        raise ModelError("no model is configured")


def model_from_env(env: Mapping[str, str]) -> Model:
    provider, model = env.get("LLM_PROVIDER"), env.get("LLM_MODEL")
    if not provider and not model:
        return UnconfiguredModel()
    if not provider or not model:
        raise ValueError("Set both LLM_PROVIDER and LLM_MODEL")
    return build_model(provider, model, env)


def build_model(provider: str, model: str, env: Mapping[str, str]) -> Model:
    if provider not in PROVIDERS:
        raise ValueError(f"Unknown LLM provider {provider!r}. Available: {sorted(PROVIDERS)}")
    # LLM_API_KEY belongs to LLM_PROVIDER, so it is never sent to another provider.
    api_key = env.get(f"{provider.upper()}_API_KEY")
    if not api_key and provider == env.get("LLM_PROVIDER"):
        api_key = env.get("LLM_API_KEY")
    if not api_key:
        raise ValueError(f"No API key for {provider}. Set {provider.upper()}_API_KEY")
    timeout = float(env.get("LLM_TIMEOUT_SECONDS") or DEFAULT_TIMEOUT_SECONDS)
    return PROVIDERS[provider](model, api_key, timeout)
