from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


PromptId = Literal[
    "cycle_tracking",
    "reproductive_health_visit",
    "first_prenatal_visit",
    "perimenopause_changes",
    "pcos_overview",
    "cycle_wellness",
]


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    promptId: PromptId


class CitationResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1)
    url: str = Field(min_length=1)


class ChatResponse(BaseModel):
    """Response fields mirror the frontend MockResponse content plus a status."""

    model_config = ConfigDict(extra="forbid")

    status: Literal["answered", "insufficient_evidence"]
    paragraphs: list[str]
    citations: list[CitationResponse]
    bullets: list[str] | None = None
    kind: Literal["insufficient"] | None = None

    @model_validator(mode="after")
    def validate_status_shape(self) -> "ChatResponse":
        if self.status == "answered":
            if not self.paragraphs or not self.citations:
                raise ValueError("answered responses require answer paragraphs and citations")
            if self.kind is not None:
                raise ValueError("answered responses cannot use the insufficient kind")
        else:
            if self.paragraphs != ["I don't have enough information in my sources to answer this question."]:
                raise ValueError("insufficient evidence must use the fixed fallback message")
            if self.citations or self.kind != "insufficient":
                raise ValueError("insufficient evidence must not contain citations")
        return self


class ErrorBody(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: Literal["invalid_request", "chat_unavailable", "request_too_large"]
    message: str


class ErrorResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    error: ErrorBody
