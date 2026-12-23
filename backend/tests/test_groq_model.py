"""Checks the Groq adapter against a fake HTTP transport (no network)."""

import json

import groq
import httpx
import pytest

from app.llm.base import DRAFT_SCHEMA, ModelError, ModelRequest, ModelTimeout
from app.llm.factory import build_model, model_from_env
from app.llm.groq_model import GroqModel

REQUEST = ModelRequest("system text", "What is PCOS?", [{"passage_id": "p1", "text": "Synthetic."}])


def reply(finish_reason="stop"):
    return {
        "id": "1", "object": "chat.completion", "created": 1, "model": "test-model-1",
        "choices": [{"index": 0, "finish_reason": finish_reason, "logprobs": None,
                     "message": {"role": "assistant", "content": '{"status": "x"}',
                                 "reasoning": "synthetic-reasoning"}}],
        "usage": {"prompt_tokens": 12, "completion_tokens": 3, "total_tokens": 15},
    }


def model_with(handler):
    client = groq.DefaultHttpxClient(transport=httpx.MockTransport(handler))
    return GroqModel("test-model", "synthetic-key", 5, http_client=client)


def test_request_shape_and_result():
    sent = []

    def handler(request):
        sent.append(json.loads(request.content))
        return httpx.Response(200, json=reply())

    result = model_with(handler).generate(REQUEST)
    system, user = sent[0]["messages"]
    assert system == {"role": "system", "content": "system text"}
    assert json.loads(user["content"]) == {
        "question": "What is PCOS?",
        "passages": [{"passage_id": "p1", "text": "Synthetic."}],
    }
    schema = sent[0]["response_format"]["json_schema"]
    assert schema["strict"] is True and schema["schema"] == DRAFT_SCHEMA
    # The model's reasoning is never passed on.
    assert (result.raw_text, result.model_version) == ('{"status": "x"}', "test-model-1")
    assert (result.input_tokens, result.output_tokens) == (12, 3)


def test_timeouts_and_provider_errors_are_not_retried_and_hide_details():
    calls = []

    def timeout(request):
        calls.append(1)
        raise httpx.ReadTimeout("slow", request=request)

    def rate_limited(request):
        calls.append(1)
        return httpx.Response(429, json={"error": {"message": "synthetic-detail"}})

    with pytest.raises(ModelTimeout):
        model_with(timeout).generate(REQUEST)
    with pytest.raises(ModelError) as error:
        model_with(rate_limited).generate(REQUEST)
    assert "synthetic-detail" not in str(error.value)
    assert len(calls) == 2


def test_incomplete_generations_are_errors():
    with pytest.raises(ModelError, match="length"):
        model_with(lambda r: httpx.Response(200, json=reply("length"))).generate(REQUEST)


def test_groq_can_be_chosen_from_the_environment():
    env = {"LLM_PROVIDER": "groq", "LLM_MODEL": "m", "GROQ_API_KEY": "synthetic-key"}
    assert isinstance(model_from_env(env), GroqModel)


def test_a_key_is_never_sent_to_a_different_provider():
    env = {"LLM_PROVIDER": "groq", "LLM_MODEL": "m", "LLM_API_KEY": "synthetic-groq-key"}
    assert isinstance(build_model("groq", "m", env), GroqModel)
    with pytest.raises(ValueError, match="ANTHROPIC_API_KEY"):
        build_model("anthropic", "m", env)
