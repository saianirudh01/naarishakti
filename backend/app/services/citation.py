from collections.abc import Sequence

from app.schemas.chat import CitationResponse
from app.schemas.llm import ModelAnswer
from app.schemas.sources import ApprovedSource
from app.services.errors import InvalidCitation
from app.services.retrieval import Passage


def resolve_citations(
    answer: ModelAnswer,
    retrieved_passages: Sequence[Passage],
    approved_sources: Sequence[ApprovedSource],
) -> list[CitationResponse]:
    if answer.status == "insufficient_evidence":
        return []

    retrieved_by_id = {passage.passage_id: passage for passage in retrieved_passages}
    sources_by_id = {source.source_id: source for source in approved_sources}
    if not answer.cited_passage_ids:
        raise InvalidCitation("Substantive answers require at least one citation")

    resolved: list[CitationResponse] = []
    seen_sources: set[str] = set()
    for passage_id in answer.cited_passage_ids:
        passage = retrieved_by_id.get(passage_id)
        if passage is None:
            raise InvalidCitation("Model cited a passage outside the retrieved set")
        source = sources_by_id.get(passage.source_id)
        if source is None:
            raise InvalidCitation("Retrieved passage has no approved source metadata")
        if source.source_id not in seen_sources:
            resolved.append(CitationResponse(title=source.title, url=str(source.url)))
            seen_sources.add(source.source_id)
    return resolved
