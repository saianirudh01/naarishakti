import logging

import pytest
from fastapi.testclient import TestClient

from app.api import create_app

from .synthetic import PROMPTS, FakeModel, draft, make_catalog, make_retriever


def client_for(model, **catalog_options):
    catalog = make_catalog(**catalog_options)
    return TestClient(create_app(catalog, make_retriever(catalog), model))


@pytest.mark.parametrize("prompt", PROMPTS, ids=lambda p: p.prompt_id)
def test_every_prompt_returns_an_answer_with_a_server_resolved_link(prompt):
    model = FakeModel()
    response = client_for(model).post("/api/chat", json={"promptId": prompt.prompt_id})
    assert response.status_code == 200
    assert response.json() == {
        "status": "answered",
        "answer": "Mark day one on a calendar.",
        "citations": [
            {
                "title": f"Synthetic source: {prompt.topic}",
                "url": f"https://example.org/{prompt.prompt_id}",
            }
        ],
    }
    assert model.requests[0].question == prompt.question


@pytest.mark.parametrize(
    "request_args",
    [
        {"json": {}},
        {"json": {"promptId": ""}},
        {"json": {"promptId": None}},
        {"json": {"promptId": 1}},
        {"json": {"promptId": ["cycle_tracking"]}},
        {"json": {"promptId": "How can I track my menstrual cycle?"}},
        {"json": {"promptId": "cycle_tracking "}},
        {"json": {"message": "synthetic free text"}},
        {"json": {"promptId": "cycle_tracking", "history": []}},
        {"json": ["cycle_tracking"]},
        {"content": b"not json", "headers": {"content-type": "application/json"}},
        {"content": b""},
    ],
    ids=str,
)
def test_invalid_input_never_reaches_the_model(request_args):
    model = FakeModel()
    response = client_for(model).post("/api/chat", **request_args)
    assert response.status_code == 400
    assert response.json() == {"error": {"code": "invalid_request", "retryable": False}}
    assert model.requests == []


def test_pending_sources_are_never_used():
    model = FakeModel()
    response = client_for(model, status="pending").post(
        "/api/chat", json={"promptId": "pcos_overview"}
    )
    assert response.json()["status"] == "insufficient_evidence"
    assert model.requests == []


def test_model_can_abstain():
    model = FakeModel(draft("insufficient_evidence", ""))
    response = client_for(model).post("/api/chat", json={"promptId": "pcos_overview"})
    assert response.status_code == 200
    assert response.json()["status"] == "insufficient_evidence"
    assert len(model.requests) == 1


def test_unexpected_errors_are_hidden_from_the_user_and_the_logs(caplog):
    caplog.set_level(logging.DEBUG)
    model = FakeModel(RuntimeError("provider said: synthetic-secret"))
    response = client_for(model).post("/api/chat", json={"promptId": "pcos_overview"})
    assert response.status_code == 503
    assert "synthetic-secret" not in response.text + caplog.text


def test_submitted_text_is_not_logged(caplog):
    caplog.set_level(logging.DEBUG)
    client_for(FakeModel()).post(
        "/api/chat", json={"promptId": "pcos_overview", "message": "synthetic private text"}
    )
    assert "synthetic private text" not in caplog.text
