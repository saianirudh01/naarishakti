"""Checks the real provider adapter against a fake HTTP transport (no network)."""

import json

import anthropic
import httpx2
import pytest

from app.llm.anthropic_model import AnthropicModel
from app.llm.base import DRAFT_SCHEMA, ModelError, ModelRequest, ModelTimeout
from app.llm.factory import UnconfiguredModel, model_from_env

REQUEST = ModelRequest("system text", "What is PCOS?", [{"passage_id": "p1", "text": "Synthetic."}])


def reply(**changes):
    return {
        "id": "msg_1", "type": "message", "role": "assistant", "model": "test-model-1",
        "content": [{"type": "text", "text": '{"status": "x"}'}],
        "stop_reason": "end_turn", "stop_sequence": None,
        "usage": {"input_tokens": 12, "output_tokens": 3},
        **changes,
    }


def model_with(handler):
    client = anthropic.DefaultHttpxClient(transport=httpx2.MockTransport(handler))
    return AnthropicModel("test-model", "synthetic-key", 5, http_client=client)


def test_request_shape_and_result():
    sent = []

    def handler(request):
        sent.append(json.loads(request.content))
        return httpx2.Response(200, json=reply())

    result = model_with(handler).generate(REQUEST)
    body = sent[0]
    assert body["model"] == "test-model"
    assert body["system"] == "system text"
    assert json.loads(body["messages"][0]["content"]) == {
        "question": "What is PCOS?",
        "passages": [{"passage_id": "p1", "text": "Synthetic."}],
    }
    assert body["output_config"]["format"]["schema"] == DRAFT_SCHEMA
    assert (result.raw_text, result.model_version) == ('{"status": "x"}', "test-model-1")
    assert (result.input_tokens, result.output_tokens) == (12, 3)


def test_timeouts_and_provider_errors_are_not_retried_and_hide_details():
    calls = []

    def timeout(request):
        calls.append(1)
        raise httpx2.ReadTimeout("slow", request=request)

    def overloaded(request):
        calls.append(1)
        return httpx2.Response(529, json={"error": {"message": "synthetic-detail"}})

    with pytest.raises(ModelTimeout):
        model_with(timeout).generate(REQUEST)
    with pytest.raises(ModelError) as error:
        model_with(overloaded).generate(REQUEST)
    assert "synthetic-detail" not in str(error.value)
    assert len(calls) == 2


@pytest.mark.parametrize("stop_reason", ["refusal", "max_tokens", "schema_enforcement_failed"])
def test_incomplete_generations_are_errors(stop_reason):
    with pytest.raises(ModelError, match=stop_reason):
        model_with(lambda r: httpx2.Response(200, json=reply(stop_reason=stop_reason))).generate(
            REQUEST
        )


def test_model_settings_come_from_the_environment():
    assert isinstance(model_from_env({}), UnconfiguredModel)
    env = {"LLM_PROVIDER": "anthropic", "LLM_MODEL": "m", "LLM_API_KEY": "synthetic-key"}
    assert isinstance(model_from_env(env), AnthropicModel)
    for broken in ({"LLM_MODEL": "m"}, {**env, "LLM_PROVIDER": "other"}, {**env, "LLM_API_KEY": ""}):
        with pytest.raises(ValueError):
            model_from_env(broken)
