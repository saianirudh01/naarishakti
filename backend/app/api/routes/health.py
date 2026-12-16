from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from app.schemas.catalog import HealthResponse, LatencyMetricsResponse, ReadinessResponse

router = APIRouter(tags=["operations"])


@router.get(
    "/health/live",
    response_model=HealthResponse,
    operation_id="liveness_check",
    summary="Check whether the API process is alive",
)
async def liveness() -> HealthResponse:
    return HealthResponse(status="ok")


@router.get(
    "/health/ready",
    response_model=ReadinessResponse,
    responses={503: {"model": ReadinessResponse, "description": "Approved source catalog is unavailable."}},
    operation_id="readiness_check",
    summary="Check whether approved-source chat is ready",
    description="Returns 503 until at least one reviewed source document is configured.",
)
async def readiness(request: Request) -> ReadinessResponse | JSONResponse:
    if request.app.state.approved_source_count == 0:
        reason = "approved_sources_unavailable"
    elif not request.app.state.llm_provider_enabled:
        reason = "llm_provider_disabled"
    else:
        return ReadinessResponse(status="ready")
    return JSONResponse(
        status_code=503,
        content={"status": "not_ready", "reason": reason},
    )


@router.get(
    "/metrics",
    response_model=LatencyMetricsResponse,
    operation_id="request_latency_metrics",
    summary="Read bounded request latency percentiles",
    description="Returns process-local p50, p95, p99, and p99.9 latency over a bounded sample window; durations use a monotonic clock.",
)
async def metrics(request: Request) -> LatencyMetricsResponse:
    return LatencyMetricsResponse(**request.app.state.latency_metrics.snapshot())
