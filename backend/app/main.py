from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes.chat import router as chat_router
from app.api.routes.health import router as health_router
from app.api.routes.prompts import router as prompts_router
from app.core.config import Settings, get_settings
from app.core.logging import configure_logging
from app.core.middleware import RequestBodyLimitMiddleware, RequestObservabilityMiddleware
from app.core.observability import LatencyMetrics
from app.data.sources import APPROVED_DOCUMENTS, APPROVED_SOURCES
from app.services.chat import ChatService
from app.services.llm import LLMService, create_llm_service
from app.services.retrieval import BM25Retriever, load_approved_passages


def create_app(
    chat_service: ChatService | None = None,
    settings: Settings | None = None,
) -> FastAPI:
    resolved_settings = settings or get_settings()
    configure_logging(resolved_settings)
    llm_service: LLMService | None = None

    if chat_service is None:
        llm_service = create_llm_service(resolved_settings)
        chat_service = ChatService(
            retriever=BM25Retriever(load_approved_passages(APPROVED_DOCUMENTS)),
            llm=llm_service,
            approved_sources=APPROVED_SOURCES,
        )

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        yield
        close = getattr(llm_service, "close", None)
        if close is not None:
            await close()

    app = FastAPI(
        title="NaariSakhi API",
        description=(
            "Evidence-grounded REST API for six predefined NaariSakhi educational prompts. "
            "See /docs for the complete endpoint contract."
        ),
        version="1.0.0",
        lifespan=lifespan,
        openapi_url="/openapi.json",
        docs_url="/docs",
        redoc_url="/redoc",
    )
    app.state.chat_service = chat_service
    app.state.latency_metrics = LatencyMetrics()
    app.state.llm_provider_enabled = resolved_settings.llm_provider != "disabled"
    app.state.approved_source_count = getattr(
        chat_service, "approved_source_count", len(APPROVED_SOURCES)
    )
    app.add_middleware(
        RequestBodyLimitMiddleware,
        max_body_bytes=resolved_settings.max_request_body_bytes,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=resolved_settings.allowed_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type", "traceparent"],
        expose_headers=["traceparent", "x-request-id"],
    )

    app.add_middleware(
        RequestObservabilityMiddleware,
        metrics=app.state.latency_metrics,
    )

    @app.exception_handler(RequestValidationError)
    async def invalid_request_handler(_: Request, __: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content={
                "error": {
                    "code": "invalid_request",
                    "message": "Please choose one of the available questions.",
                }
            },
        )

    app.include_router(health_router)
    app.include_router(prompts_router)
    app.include_router(chat_router)
    return app


app = create_app()
