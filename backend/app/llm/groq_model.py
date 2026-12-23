import json

import groq

from .base import DRAFT_SCHEMA, ModelError, ModelRequest, ModelResult, ModelTimeout

# Covers any reasoning the model does as well as its short answer. Kept modest
# because Groq's rate limits are counted in tokens per minute.
MAX_TOKENS = 4096


class GroqModel:
    def __init__(
        self,
        model: str,
        api_key: str,
        timeout_seconds: float,
        http_client: groq.DefaultHttpxClient | None = None,
    ):
        self._model = model
        # No automatic retries: they would multiply the timeout. The user has a
        # Retry button instead.
        self._client = groq.Groq(
            api_key=api_key, timeout=timeout_seconds, max_retries=0, http_client=http_client
        )

    def generate(self, request: ModelRequest) -> ModelResult:
        content = json.dumps(
            {"question": request.question, "passages": request.passages}, ensure_ascii=False
        )
        try:
            response = self._client.chat.completions.create(
                model=self._model,
                max_completion_tokens=MAX_TOKENS,
                messages=[
                    {"role": "system", "content": request.system_prompt},
                    {"role": "user", "content": content},
                ],
                response_format={
                    "type": "json_schema",
                    "json_schema": {"name": "draft", "strict": True, "schema": DRAFT_SCHEMA},
                },
            )
        except groq.APITimeoutError:
            raise ModelTimeout("request timed out") from None
        except groq.APIStatusError as error:
            raise ModelError(f"provider returned HTTP {error.status_code}") from None
        except groq.APIConnectionError:
            raise ModelError("could not reach provider") from None

        choice = response.choices[0]
        # Anything else (for example "length") means the output is incomplete.
        if choice.finish_reason != "stop":
            raise ModelError(f"generation stopped: {choice.finish_reason}")
        usage = response.usage
        return ModelResult(
            raw_text=choice.message.content or "",
            model_version=response.model,
            input_tokens=usage.prompt_tokens if usage else 0,
            output_tokens=usage.completion_tokens if usage else 0,
        )
