"""POST /api/chat and the request flow behind it."""

import logging
import time
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, StrictStr

from .catalog import Catalog
from .draft import InvalidDraft, validate_draft
from .llm.base import Model, ModelError, ModelRequest
from .retrieval import Retriever

log = logging.getLogger("naarisakhi")

SYSTEM_PROMPT_PATH = Path(__file__).resolve().parent.parent / "prompts" / "system_v2.txt"

INSUFFICIENT_EVIDENCE_MESSAGE = (
    "I don’t have enough information in my sources to answer this question."
)


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    promptId: StrictStr


class Citation(BaseModel):
    title: str
    url: str


class Answered(BaseModel):
    status: Literal["answered"] = "answered"
    answer: str
    citations: list[Citation]


class InsufficientEvidence(BaseModel):
    status: Literal["insufficient_evidence"] = "insufficient_evidence"
    message: str = INSUFFICIENT_EVIDENCE_MESSAGE


def _invalid_request() -> JSONResponse:
    return JSONResponse({"error": {"code": "invalid_request", "retryable": False}}, 400)


def _unavailable() -> JSONResponse:
    return JSONResponse({"error": {"code": "answer_unavailable", "retryable": True}}, 503)


def create_app(catalog: Catalog, retriever: Retriever, model: Model) -> FastAPI:
    app = FastAPI(title="NaariSakhi")
    system_prompt = SYSTEM_PROMPT_PATH.read_text("utf-8").strip()

    @app.exception_handler(RequestValidationError)
    def on_validation_error(request: Request, error: RequestValidationError) -> JSONResponse:
        # Nothing from the body is logged or echoed: it could be personal.
        log.info("outcome=invalid_request")
        return _invalid_request()

    @app.post("/api/chat", response_model=Answered | InsufficientEvidence)
    def chat(body: ChatRequest):
        prompt = catalog.prompts.get(body.promptId)
        if prompt is None:
            log.info("outcome=invalid_request")
            return _invalid_request()

        hits = retriever.search(prompt.question, prompt.topic)
        if not hits:
            log.info("prompt=%s outcome=no_relevant_passages", prompt.prompt_id)
            return InsufficientEvidence()

        passages = [{"passage_id": h.passage.passage_id, "text": h.passage.text} for h in hits]
        started = time.perf_counter()
        try:
            result = model.generate(ModelRequest(system_prompt, prompt.question, passages))
            draft = validate_draft(result.raw_text, {p["passage_id"] for p in passages})
        except InvalidDraft as error:
            log.warning("prompt=%s outcome=invalid_draft reason=%s", prompt.prompt_id, error)
            return _unavailable()
        except ModelError as error:
            log.warning("prompt=%s outcome=model_error reason=%s", prompt.prompt_id, error)
            return _unavailable()
        except Exception as error:
            # Log the type only: the message could contain provider output.
            log.error("prompt=%s outcome=error type=%s", prompt.prompt_id, type(error).__name__)
            return _unavailable()

        log.info(
            "prompt=%s outcome=%s model=%s seconds=%.2f input_tokens=%d output_tokens=%d",
            prompt.prompt_id, draft.status, result.model_version,
            time.perf_counter() - started, result.input_tokens, result.output_tokens,
        )
        if draft.status == "insufficient_evidence":
            return InsufficientEvidence()
        return Answered(answer=draft.answer, citations=catalog.resolve_citations(draft.citations))

    return app
