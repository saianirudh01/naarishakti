import asyncio

import pytest

from app.data.prompts import PROMPTS, get_prompt
from app.data.sources import APPROVED_DOCUMENTS, APPROVED_SOURCES
from app.guardrails.validation import INSUFFICIENT_MESSAGE
from app.services.chat import ChatService
from app.services.retrieval import BM25Retriever, Passage, load_approved_passages, split_document
from app.schemas.sources import ApprovedDocument, ApprovedSource
from tests.conftest import AnsweringLLM, assert_insufficient


def test_topic_filtered_bm25_returns_at_most_three_relevant_passages() -> None:
    prompt = get_prompt("cycle_tracking")
    passages = tuple(
        Passage(
            passage_id=f"passage_cycle_{index:02d}",
            source_id="test-cycle-source",
            topic="cycle_tracking",
            text=(
                f"Menstrual cycle tracking item {index} records the first day of bleeding and cycle length."
            ),
        )
        for index in range(5)
    ) + (
        Passage(
            passage_id="passage_wrong_topic_01",
            source_id="test-prenatal-source",
            topic="first_prenatal_visit",
            text="Prenatal visit questions and pregnancy care information.",
        ),
    )

    retrieved = BM25Retriever(passages).retrieve(prompt)

    assert 1 <= len(retrieved) <= 3
    assert all(passage.topic == prompt.prompt_id for passage in retrieved)
    assert all("cycle" in passage.text.lower() for passage in retrieved)


def test_no_relevant_evidence_returns_insufficient_without_calling_llm(source, relevant_passage) -> None:
    llm = AnsweringLLM()
    service = ChatService(
        retriever=BM25Retriever((relevant_passage,)),
        llm=llm,
        approved_sources=(source,),
    )

    result = asyncio.run(service.answer("pcos_overview"))

    assert result.status == "insufficient_evidence"
    assert result.paragraphs == [INSUFFICIENT_MESSAGE]
    assert llm.calls == 0


def test_success_uses_server_canonical_question_and_resolves_source(source, relevant_passage) -> None:
    llm = AnsweringLLM()
    service = ChatService(
        retriever=BM25Retriever((relevant_passage,)),
        llm=llm,
        approved_sources=(source,),
    )

    result = asyncio.run(service.answer("cycle_tracking"))

    assert result.status == "answered"
    assert result.paragraphs == [llm.answer]
    assert result.citations[0].title == source.title
    assert result.citations[0].url == str(source.url)
    assert llm.questions == [get_prompt("cycle_tracking").question]
    assert llm.passages == [(relevant_passage,)]


def test_approved_passage_ids_are_stable_and_chunks_are_bounded(source) -> None:
    document = ApprovedDocument(
        source=source,
        text=(
            "Cycle tracking records the first day of bleeding. "
            "Tracking cycle length can show patterns over time.\n\n"
            "A separate paragraph can remain a self-contained passage."
        ),
    )

    first = split_document(document, max_chars=70)
    second = split_document(document, max_chars=70)

    assert first == second
    assert first
    assert all(len(passage.text) <= 70 for passage in first)
    assert all(passage.passage_id.startswith("passage_") for passage in first)
    assert all(passage.source_id == source.source_id for passage in first)


def test_repository_has_no_unapproved_production_sources() -> None:
    assert APPROVED_DOCUMENTS == ()
    assert APPROVED_SOURCES == ()
    assert load_approved_passages() == ()


@pytest.mark.parametrize("prompt", PROMPTS, ids=lambda prompt: prompt.prompt_id)
def test_each_prompt_retrieves_only_its_topic_test_fixture(prompt) -> None:
    passages = tuple(
        Passage(
            passage_id=f"fixture_{candidate.prompt_id}",
            source_id=f"fixture_source_{candidate.prompt_id}",
            topic=candidate.prompt_id,
            text=f"Synthetic test fixture. {candidate.question}",
        )
        for candidate in PROMPTS
    )
    retriever = BM25Retriever(passages)

    retrieved = retriever.retrieve(prompt)

    assert retrieved
    assert {passage.passage_id for passage in retrieved} == {f"fixture_{prompt.prompt_id}"}
    assert all(passage.topic == prompt.prompt_id for passage in retrieved)
