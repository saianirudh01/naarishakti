from datetime import date

import pytest

from app.schemas.chat import ChatResponse
from app.schemas.sources import ApprovedSource
from app.services.chat import ChatService
from app.services.retrieval import BM25Retriever, Passage


@pytest.fixture
def source() -> ApprovedSource:
    return ApprovedSource(
        source_id="test-cycle-source",
        title="Synthetic test source",
        publisher="Test fixture only",
        url="https://fixture.invalid/cycle-guide",
        topic="cycle_tracking",
        review_date=date(2026, 1, 1),
    )


@pytest.fixture
def relevant_passage() -> Passage:
    return Passage(
        passage_id="passage_test_cycle_01",
        source_id="test-cycle-source",
        topic="cycle_tracking",
        text=(
            "Menstrual cycle tracking can record the first day of bleeding and cycle length. "
            "Symptoms can also be noted over time."
        ),
    )


class AnsweringLLM:
    def __init__(self, answer: str | None = None, cited_ids: list[str] | None = None) -> None:
        self.calls = 0
        self.questions: list[str] = []
        self.passages: list[tuple[Passage, ...]] = []
        self.answer = answer or (
            "Cycle tracking can note the first day of bleeding, cycle length, and symptoms over time."
        )
        self.cited_ids = cited_ids

    async def generate(self, canonical_question: str, passages: tuple[Passage, ...]):
        from app.schemas.llm import ModelAnswer

        self.calls += 1
        self.questions.append(canonical_question)
        self.passages.append(tuple(passages))
        cited_ids = self.cited_ids or [passages[0].passage_id]
        return ModelAnswer(status="answered", answer=self.answer, cited_passage_ids=cited_ids)


class FailingLLM:
    def __init__(self, error: Exception) -> None:
        self.error = error
        self.calls = 0

    async def generate(self, canonical_question: str, passages: tuple[Passage, ...]):
        self.calls += 1
        raise self.error


@pytest.fixture
def service_factory(source: ApprovedSource, relevant_passage: Passage):
    def create(llm, passages: tuple[Passage, ...] | None = None) -> ChatService:
        return ChatService(
            retriever=BM25Retriever(passages if passages is not None else (relevant_passage,)),
            llm=llm,
            approved_sources=(source,),
        )

    return create


def assert_insufficient(response: ChatResponse) -> None:
    assert response.status == "insufficient_evidence"
    assert response.paragraphs == ["I don't have enough information in my sources to answer this question."]
    assert response.citations == []
    assert response.kind == "insufficient"
