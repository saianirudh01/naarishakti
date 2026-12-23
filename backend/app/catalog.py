"""Server-side catalogs: the six prompts, the sources, and their passages.

Only sources with approval_status "approved" are ever used to answer. A source
cannot be approved without the date the team reviewed it.
"""

import json
from datetime import date
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, HttpUrl, TypeAdapter, model_validator

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


class _Entry(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Prompt(_Entry):
    prompt_id: str
    topic: str
    question: str


class Source(_Entry):
    source_id: str
    title: str
    publisher: str
    url: HttpUrl
    topic: str
    # The date printed on the page by its publisher, as "YYYY-MM-DD" or "YYYY-MM".
    publisher_date: str | None = None
    approval_status: Literal["pending", "approved"]
    # The date our team reviewed and approved the source.
    review_date: date | None

    @model_validator(mode="after")
    def _approved_needs_review_date(self) -> "Source":
        if self.approval_status == "approved" and self.review_date is None:
            raise ValueError(f"{self.source_id} is approved but has no review_date")
        return self


class Passage(_Entry):
    passage_id: str
    source_id: str
    topic: str
    text: str


class Catalog:
    def __init__(self, prompts: list[Prompt], sources: list[Source], passages: list[Passage]):
        self.prompts = _index(prompts, "prompt_id")
        self.sources = _index(sources, "source_id")
        self.passages = _index(passages, "passage_id")
        for passage in passages:
            source = self.sources.get(passage.source_id)
            if source is None:
                raise ValueError(f"{passage.passage_id} has unknown source {passage.source_id}")
            if source.topic != passage.topic:
                raise ValueError(f"{passage.passage_id} and its source have different topics")

    @classmethod
    def load(cls, data_dir: Path = DATA_DIR) -> "Catalog":
        def read(name: str, model: type[_Entry]) -> list:
            raw = (data_dir / name).read_bytes()
            return TypeAdapter(list[model]).validate_json(raw)

        return cls(
            read("prompts.json", Prompt),
            read("sources.json", Source),
            read("passages.json", Passage),
        )

    def approved_passages(self) -> list[Passage]:
        return [
            p for p in self.passages.values()
            if self.sources[p.source_id].approval_status == "approved"
        ]

    def resolve_citations(self, passage_ids: list[str]) -> list[dict[str, str]]:
        """Turn passage IDs into source titles and URLs, one entry per source."""
        source_ids = dict.fromkeys(self.passages[pid].source_id for pid in passage_ids)
        return [
            {"title": self.sources[sid].title, "url": str(self.sources[sid].url)}
            for sid in source_ids
        ]


def _index(entries: list, key: str) -> dict:
    indexed = {getattr(entry, key): entry for entry in entries}
    if len(indexed) != len(entries):
        raise ValueError(f"duplicate {key} in catalog")
    return indexed


def load_retrieval_config(data_dir: Path = DATA_DIR) -> dict:
    return json.loads((data_dir / "retrieval_config.json").read_text("utf-8"))
