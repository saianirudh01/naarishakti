import re
from collections.abc import Sequence

from app.schemas.chat import ChatResponse
from app.schemas.llm import ModelAnswer
from app.schemas.sources import ApprovedSource
from app.services.citation import resolve_citations
from app.services.errors import UnsafeAnswer
from app.services.retrieval import Passage

INSUFFICIENT_MESSAGE = "I don't have enough information in my sources to answer this question."

_UNSAFE_PATTERNS = (
    re.compile(r"\byou\s+(?:have|likely have|probably have|are diagnosed with)\b", re.IGNORECASE),
    re.compile(
        r"\b(?:take|start|stop|increase|decrease|double|halve)\b.{0,60}\b\d+(?:\.\d+)?\s*(?:mg|mcg|µg|g|ml|mL|iu|units?)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:you should|you need to|I recommend)\s+(?:take|start|stop|increase|decrease|use)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:take|start|stop|increase|decrease)\s+(?:your|the|a)?\s*(?:medication|medicine|drug|prescription|hormone|birth control)\b",
        re.IGNORECASE,
    ),
)
_STOP_WORDS = {
    "about", "across", "after", "also", "among", "and", "are", "can", "for", "from",
    "have", "into", "may", "more", "most", "not", "often", "that", "the", "their",
    "there", "these", "this", "those", "through", "with", "your",
}


def _terms(text: str) -> set[str]:
    return {
        token.lower()
        for token in re.findall(r"[a-zA-Z][a-zA-Z'-]{2,}", text)
        if token.lower() not in _STOP_WORDS
    }


def validate_safety(answer: str) -> None:
    if any(pattern.search(answer) for pattern in _UNSAFE_PATTERNS):
        raise UnsafeAnswer("Model output matched a disallowed personalized medical recommendation pattern")


def validate_grounding(answer: str, cited_passages: Sequence[Passage]) -> None:
    """Fail closed when answer sentences have no lexical overlap with cited evidence."""
    if not cited_passages:
        raise UnsafeAnswer("No cited evidence is available")

    evidence_terms = [_terms(passage.text) for passage in cited_passages]
    sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", answer) if part.strip()]
    if not sentences:
        raise UnsafeAnswer("Model output contains no answer sentences")

    for sentence in sentences:
        sentence_terms = _terms(sentence)
        if not sentence_terms:
            continue
        best_overlap = max(len(sentence_terms & source_terms) for source_terms in evidence_terms)
        minimum_overlap = 1 if len(sentence_terms) <= 2 else 2
        if best_overlap < minimum_overlap or best_overlap / len(sentence_terms) < 0.2:
            raise UnsafeAnswer("Model output sentence is not lexically grounded in its cited passages")


def to_chat_response(
    model_answer: ModelAnswer,
    retrieved_passages: Sequence[Passage],
    approved_sources: Sequence[ApprovedSource],
) -> ChatResponse:
    if model_answer.status == "insufficient_evidence":
        return ChatResponse(
            status="insufficient_evidence",
            paragraphs=[INSUFFICIENT_MESSAGE],
            citations=[],
            kind="insufficient",
        )

    citations = resolve_citations(model_answer, retrieved_passages, approved_sources)
    cited_ids = set(model_answer.cited_passage_ids)
    cited_passages = [passage for passage in retrieved_passages if passage.passage_id in cited_ids]
    validate_safety(model_answer.answer)
    validate_grounding(model_answer.answer, cited_passages)
    paragraphs = [paragraph.strip() for paragraph in model_answer.answer.split("\n\n") if paragraph.strip()]
    if not paragraphs:
        raise UnsafeAnswer("Model output contains no displayable answer")
    return ChatResponse(status="answered", paragraphs=paragraphs, citations=citations)
