"""The interface every model provider implements."""

from dataclasses import dataclass
from typing import Protocol

# Sent to the provider so the response is constrained to this shape. The backend
# still validates the result itself (see app/draft.py).
DRAFT_SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"type": "string", "enum": ["answered", "insufficient_evidence"]},
        "answer": {"type": "string"},
        "citations": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["status", "answer", "citations"],
    "additionalProperties": False,
}


@dataclass(frozen=True)
class ModelRequest:
    system_prompt: str
    question: str
    # Labeled passages: [{"passage_id": ..., "text": ...}]
    passages: list[dict[str, str]]


@dataclass(frozen=True)
class ModelResult:
    raw_text: str
    model_version: str
    input_tokens: int
    output_tokens: int


class ModelError(Exception):
    """The provider failed. The message must never contain provider output."""


class ModelTimeout(ModelError):
    pass


class Model(Protocol):
    def generate(self, request: ModelRequest) -> ModelResult: ...
