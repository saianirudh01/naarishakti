import json

import anthropic

from .base import DRAFT_SCHEMA, ModelError, ModelRequest, ModelResult, ModelTimeout

# Covers the model's thinking as well as its short answer.
MAX_TOKENS = 16000


class AnthropicModel:
    def __init__(
        self,
        model: str,
        api_key: str,
        timeout_seconds: float,
        http_client: anthropic.DefaultHttpxClient | None = None,
    ):
        self._model = model
        # No automatic retries: they would multiply the timeout. The user has a
        # Retry button instead.
        self._client = anthropic.Anthropic(
            api_key=api_key, timeout=timeout_seconds, max_retries=0, http_client=http_client
        )

    def generate(self, request: ModelRequest) -> ModelResult:
        content = json.dumps(
            {"question": request.question, "passages": request.passages}, ensure_ascii=False
        )
        try:
            response = self._client.messages.create(
                model=self._model,
                max_tokens=MAX_TOKENS,
                system=request.system_prompt,
                messages=[{"role": "user", "content": content}],
                output_config={"format": {"type": "json_schema", "schema": DRAFT_SCHEMA}},
            )
        except anthropic.APITimeoutError:
            raise ModelTimeout("request timed out") from None
        except anthropic.APIStatusError as error:
            raise ModelError(f"provider returned HTTP {error.status_code}") from None
        except anthropic.APIConnectionError:
            raise ModelError("could not reach provider") from None

        # Anything else (refusal, max_tokens, schema_enforcement_failed) is unusable.
        if response.stop_reason != "end_turn":
            raise ModelError(f"generation stopped: {response.stop_reason}")
        texts = [block.text for block in response.content if block.type == "text"]
        return ModelResult(
            raw_text=texts[-1] if texts else "",
            model_version=response.model,
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
        )
