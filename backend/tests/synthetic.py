"""Synthetic data for tests and the demo server. Never copy this into backend/data."""

import json

from app.catalog import Catalog, Passage, Prompt, Source, load_retrieval_config
from app.llm.base import ModelRequest, ModelResult
from app.retrieval import Retriever

# These six prompts are the real, fixed catalog. Everything else here is made up.
PROMPTS: list[Prompt] = list(Catalog.load().prompts.values())

_TEXTS = {
    "cycle_tracking": "Synthetic passage. To track a menstrual cycle, mark the first day of each period on a calendar.",
    "reproductive_health_visit": "Synthetic passage. Questions to ask at a reproductive health visit include which screenings are due.",
    "first_prenatal_visit": "Synthetic passage. At a first prenatal visit, people often ask which tests to expect and when to return.",
    "perimenopause_changes": "Synthetic passage. Common changes during perimenopause include irregular periods and hot flashes.",
    "pcos_overview": "Synthetic passage. PCOS is a common hormone condition that can cause irregular periods.",
    "cycle_wellness": "Synthetic passage. Track changes in sleep and energy across the cycle by writing a short daily note.",
}


def make_catalog(
    *, omit: tuple[str, ...] = (), texts: dict[str, str] | None = None, status: str = "approved"
) -> Catalog:
    texts = {**_TEXTS, **(texts or {})}
    used = [p for p in PROMPTS if p.prompt_id not in omit]
    return Catalog(
        PROMPTS,
        [
            Source(
                source_id=f"src_{p.prompt_id}",
                title=f"Synthetic source: {p.topic}",
                publisher="Synthetic publisher",
                url=f"https://example.org/{p.prompt_id}",
                topic=p.topic,
                approval_status=status,
                review_date="2026-01-01" if status == "approved" else None,
            )
            for p in used
        ],
        [
            Passage(
                passage_id=f"syn-{p.prompt_id}",
                source_id=f"src_{p.prompt_id}",
                topic=p.topic,
                text=texts[p.prompt_id],
            )
            for p in used
        ],
    )


def make_retriever(catalog: Catalog) -> Retriever:
    return Retriever(catalog.approved_passages(), load_retrieval_config())


def draft(status: str = "answered", answer: str = "Mark day one on a calendar.", citations=()) -> str:
    return json.dumps({"status": status, "answer": answer, "citations": list(citations)})


class FakeModel:
    """Returns fixed text, or raises, and remembers every request it received."""

    def __init__(self, reply: str | Exception | None = None):
        self.reply = reply
        self.requests: list[ModelRequest] = []

    def generate(self, request: ModelRequest) -> ModelResult:
        self.requests.append(request)
        if isinstance(self.reply, Exception):
            raise self.reply
        text = self.reply or draft(citations=[request.passages[0]["passage_id"]])
        return ModelResult(text, "fake-model", 100, 20)
