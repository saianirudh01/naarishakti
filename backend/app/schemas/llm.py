from typing import Literal

from pydantic import BaseModel, ConfigDict, model_validator


class ModelAnswer(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    status: Literal["answered", "insufficient_evidence"]
    answer: str
    cited_passage_ids: list[str]

    @model_validator(mode="after")
    def validate_status_fields(self) -> "ModelAnswer":
        if self.status == "answered":
            if not self.answer.strip():
                raise ValueError("answered output must include answer text")
            if not self.cited_passage_ids:
                raise ValueError("answered output must cite at least one passage")
        elif self.answer.strip() or self.cited_passage_ids:
            raise ValueError("insufficient_evidence output must not include an answer or citations")
        if len(set(self.cited_passage_ids)) != len(self.cited_passage_ids):
            raise ValueError("cited_passage_ids must be unique")
        return self
