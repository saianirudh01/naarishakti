from datetime import date

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field

from app.schemas.chat import PromptId


class ApprovedSource(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_id: str = Field(pattern=r"^[a-z0-9][a-z0-9_-]{2,63}$")
    title: str = Field(min_length=1, max_length=240)
    publisher: str = Field(min_length=1, max_length=160)
    url: AnyHttpUrl
    topic: PromptId
    review_date: date


class ApprovedDocument(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source: ApprovedSource
    text: str = Field(min_length=1)
