import hashlib
import re
from dataclasses import dataclass
from typing import Sequence

import bm25s

from app.data.prompts import PromptDefinition
from app.data.sources import APPROVED_DOCUMENTS
from app.schemas.sources import ApprovedDocument


@dataclass(frozen=True, slots=True)
class Passage:
    passage_id: str
    source_id: str
    topic: str
    text: str


def _stable_passage_id(source_id: str, text: str) -> str:
    normalized = " ".join(text.split())
    digest = hashlib.sha256(f"{source_id}\0{normalized}".encode("utf-8")).hexdigest()[:24]
    return f"passage_{digest}"


def split_document(document: ApprovedDocument, max_chars: int = 900) -> tuple[Passage, ...]:
    """Split document text on paragraph/sentence boundaries and create stable IDs."""
    if max_chars < 40:
        raise ValueError("max_chars must be at least 40")

    sentence_groups: list[str] = []
    for paragraph in re.split(r"\n\s*\n", document.text.strip()):
        sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", paragraph) if part.strip()]
        current = ""
        for sentence in sentences:
            if len(sentence) > max_chars:
                if current:
                    sentence_groups.append(current)
                    current = ""
                sentence_groups.extend(_split_long_text(sentence, max_chars))
            elif not current:
                current = sentence
            elif len(current) + 1 + len(sentence) <= max_chars:
                current = f"{current} {sentence}"
            else:
                sentence_groups.append(current)
                current = sentence
        if current:
            sentence_groups.append(current)

    return tuple(
        Passage(
            passage_id=_stable_passage_id(document.source.source_id, text),
            source_id=document.source.source_id,
            topic=document.source.topic,
            text=text,
        )
        for text in sentence_groups
    )


def _split_long_text(text: str, max_chars: int) -> list[str]:
    words = text.split()
    chunks: list[str] = []
    current = ""
    for word in words:
        if len(word) > max_chars:
            raise ValueError("A source contains a token longer than max_chars")
        if not current:
            current = word
        elif len(current) + len(word) + 1 <= max_chars:
            current = f"{current} {word}"
        else:
            chunks.append(current)
            current = word
    if current:
        chunks.append(current)
    return chunks


def load_approved_passages(
    documents: Sequence[ApprovedDocument] = APPROVED_DOCUMENTS,
) -> tuple[Passage, ...]:
    return tuple(passage for document in documents for passage in split_document(document))


class BM25Retriever:
    """Topic-filtered lexical BM25 retrieval over approved passages.

    Indexes are built once when the service starts and reused across requests.
    """

    def __init__(self, passages: Sequence[Passage], max_results: int = 3) -> None:
        if max_results < 1:
            raise ValueError("max_results must be positive")
        all_passages = tuple(passages)
        self._max_results = min(max_results, 3)
        self._topic_indexes: dict[str, tuple[tuple[Passage, ...], bm25s.BM25]] = {}
        for topic in {passage.topic for passage in all_passages}:
            topic_passages = tuple(passage for passage in all_passages if passage.topic == topic)
            index = bm25s.BM25(corpus=[passage.text for passage in topic_passages])
            index.index(bm25s.tokenize([passage.text for passage in topic_passages]))
            self._topic_indexes[topic] = (topic_passages, index)

    def retrieve(self, prompt: PromptDefinition) -> tuple[Passage, ...]:
        topic_index = self._topic_indexes.get(prompt.prompt_id)
        if topic_index is None:
            return ()
        topic_passages, index = topic_index
        query_tokens = bm25s.tokenize([prompt.question])
        results, scores = index.retrieve(
            query_tokens,
            k=min(self._max_results, len(topic_passages)),
            show_progress=False,
            n_threads=1,
            corpus=[passage.passage_id for passage in topic_passages],
        )

        passage_by_id = {passage.passage_id: passage for passage in topic_passages}
        matches: list[Passage] = []
        for passage_id, score in zip(results[0], scores[0], strict=True):
            if float(score) > 0:
                matches.append(passage_by_id[str(passage_id)])
        return tuple(matches)

