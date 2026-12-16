from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.chat import PromptId


class PromptCatalogItem(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    prompt_id: PromptId = Field(alias="promptId")
    topic: str
    question: str


class PromptCatalogResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    prompts: list[PromptCatalogItem]


class HealthResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["ok"]


class ReadinessResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["ready", "not_ready"]
    reason: Literal["approved_sources_unavailable", "llm_provider_disabled"] | None = None


class LatencyMetricsResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    request_count: int
    sample_count: int
    p50_ms: float
    p95_ms: float
    p99_ms: float
    p999_ms: float
