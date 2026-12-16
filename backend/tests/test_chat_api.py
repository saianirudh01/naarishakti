from fastapi.testclient import TestClient
import pytest

from app.core.config import Settings
from app.data.prompts import PROMPTS
from app.main import create_app
from app.schemas.chat import ChatResponse
from app.services.errors import InvalidModelOutput, ProviderFailure, ProviderTimeout


class SpyChatService:
    def __init__(self, error: Exception | None = None) -> None:
        self.calls: list[str] = []
        self.error = error

    async def answer(self, prompt_id: str) -> ChatResponse:
        self.calls.append(prompt_id)
        if self.error:
            raise self.error
        return ChatResponse(
            status="insufficient_evidence",
            paragraphs=["I don't have enough information in my sources to answer this question."],
            citations=[],
            kind="insufficient",
        )


def client_for(service: SpyChatService) -> TestClient:
    return TestClient(create_app(chat_service=service, settings=Settings(app_env="test")))


@pytest.mark.parametrize("prompt", PROMPTS, ids=lambda prompt: prompt.prompt_id)
def test_all_six_prompt_ids_are_accepted(prompt) -> None:
    service = SpyChatService()
    response = client_for(service).post("/api/chat", json={"promptId": prompt.prompt_id})

    assert response.status_code == 200
    assert response.json()["status"] == "insufficient_evidence"
    assert service.calls == [prompt.prompt_id]


@pytest.mark.parametrize(
    "payload",
    [
        {"promptId": "unknown_topic"},
        {"promptId": "What is PCOS?"},
        {"promptId": "cycle_tracking", "message": "Please diagnose this."},
        {"message": "arbitrary user-generated text"},
        {},
        None,
    ],
)
def test_invalid_requests_return_fixed_400_before_chat_service(payload) -> None:
    service = SpyChatService()
    response = client_for(service).post("/api/chat", json=payload)

    assert response.status_code == 400
    assert response.json() == {
        "error": {
            "code": "invalid_request",
            "message": "Please choose one of the available questions.",
        }
    }
    assert service.calls == []


def test_missing_body_is_rejected_before_chat_service() -> None:
    service = SpyChatService()
    response = client_for(service).post("/api/chat")

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_request"
    assert service.calls == []


def test_response_schema_matches_frontend_content_shape() -> None:
    service = SpyChatService()
    response = client_for(service).post("/api/chat", json={"promptId": "cycle_tracking"})
    payload = response.json()

    assert set(("status", "paragraphs", "citations")).issubset(payload)
    assert isinstance(payload["paragraphs"], list)
    assert isinstance(payload["citations"], list)


@pytest.mark.parametrize(
    "error",
    [ProviderTimeout("secret timeout details"), ProviderFailure("sensitive provider response"), InvalidModelOutput("raw model output")],
)
def test_provider_or_validation_failure_returns_fixed_retryable_error(error: Exception) -> None:
    response = client_for(SpyChatService(error=error)).post(
        "/api/chat", json={"promptId": "cycle_tracking"}
    )

    assert response.status_code == 503
    assert response.json() == {
        "error": {
            "code": "chat_unavailable",
            "message": "I couldn't load an answer. Please try again.",
        }
    }
    assert "sensitive" not in response.text
    assert "raw model output" not in response.text


def test_default_application_abstains_without_approved_sources() -> None:
    response = TestClient(create_app(settings=Settings(app_env="test"))).post(
        "/api/chat", json={"promptId": "cycle_tracking"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "insufficient_evidence"
    assert response.json()["citations"] == []
