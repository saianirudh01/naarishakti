import json

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.data.prompts import PROMPTS
from app.main import create_app


def test_prompt_catalog_lists_all_six_canonical_questions() -> None:
    client = TestClient(create_app(settings=Settings(app_env="test")))

    response = client.get("/api/prompts")

    assert response.status_code == 200
    assert response.json()["prompts"] == [
        {"promptId": prompt.prompt_id, "topic": prompt.topic, "question": prompt.question}
        for prompt in PROMPTS
    ]


def test_liveness_and_readiness_are_distinct() -> None:
    client = TestClient(create_app(settings=Settings(app_env="test")))

    assert client.get("/health/live").json() == {"status": "ok"}
    readiness = client.get("/health/ready")
    assert readiness.status_code == 503
    assert readiness.json() == {
        "status": "not_ready",
        "reason": "approved_sources_unavailable",
    }


def test_openapi_documents_every_rest_endpoint() -> None:
    client = TestClient(create_app(settings=Settings(app_env="test")))

    response = client.get("/openapi.json")

    assert response.status_code == 200
    paths = response.json()["paths"]
    assert set(paths) == {"/health/live", "/health/ready", "/metrics", "/api/prompts", "/api/chat"}
    assert "post" in paths["/api/chat"]
    assert {"400", "413", "503"}.issubset(paths["/api/chat"]["post"]["responses"])


def test_request_trace_context_is_propagated_and_metrics_use_percentiles() -> None:
    client = TestClient(create_app(settings=Settings(app_env="test")))
    incoming = "00-0123456789abcdef0123456789abcdef-0123456789abcdef-01"

    response = client.get("/health/live", headers={"traceparent": incoming})

    propagated = response.headers["traceparent"]
    assert propagated.startswith("00-0123456789abcdef0123456789abcdef-")
    assert response.headers["x-request-id"] in propagated
    metrics = client.get("/metrics")
    assert metrics.status_code == 200
    assert metrics.json()["request_count"] >= 1
    assert {"p50_ms", "p95_ms", "p99_ms", "p999_ms"}.issubset(metrics.json())


def test_oversized_chat_body_is_rejected_before_service_call() -> None:
    from app.schemas.chat import ChatResponse

    class SpyService:
        def __init__(self) -> None:
            self.calls = 0

        async def answer(self, prompt_id: str) -> ChatResponse:
            self.calls += 1
            return ChatResponse(
                status="insufficient_evidence",
                paragraphs=["I don't have enough information in my sources to answer this question."],
                citations=[],
                kind="insufficient",
            )

    service = SpyService()
    settings = Settings(app_env="test", max_request_body_bytes=64)
    client = TestClient(create_app(chat_service=service, settings=settings))

    response = client.post("/api/chat", content=b"{" + b" " * 100 + b"}")

    assert response.status_code == 413
    assert response.json()["error"]["code"] == "request_too_large"
    assert service.calls == 0


def test_readiness_reports_disabled_provider_when_sources_exist() -> None:
    from app.schemas.chat import ChatResponse

    class ServiceWithSources:
        approved_source_count = 1

        async def answer(self, prompt_id: str) -> ChatResponse:
            return ChatResponse(
                status="insufficient_evidence",
                paragraphs=["I don't have enough information in my sources to answer this question."],
                citations=[],
                kind="insufficient",
            )

    client = TestClient(
        create_app(chat_service=ServiceWithSources(), settings=Settings(app_env="test"))
    )

    response = client.get("/health/ready")

    assert response.status_code == 503
    assert response.json()["reason"] == "llm_provider_disabled"


def test_request_log_is_structured_and_excludes_query_data(caplog) -> None:
    client = TestClient(create_app(settings=Settings(app_env="test")))

    with caplog.at_level("INFO", logger="app.request"):
        client.get("/health/live?private=value")

    record = next(record for record in caplog.records if record.name == "app.request")
    payload = json.loads(record.message)
    assert payload["event"] == "http_request_completed"
    assert payload["path"] == "/health/live"
    assert "private" not in record.message
    assert payload["status_code"] == 200
