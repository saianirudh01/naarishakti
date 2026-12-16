import asyncio

import pytest

from app.core.observability import LatencyMetrics
from app.core.resilience import CircuitBreaker, CircuitOpenError


def test_latency_metrics_report_percentiles_and_keep_a_bounded_window() -> None:
    metrics = LatencyMetrics(max_samples=4)
    for duration in [1.0, 2.0, 3.0, 4.0, 5.0]:
        metrics.observe(duration)

    assert metrics.snapshot() == {
        "request_count": 5,
        "sample_count": 4,
        "p50_ms": 3.0,
        "p95_ms": 5.0,
        "p99_ms": 5.0,
        "p999_ms": 5.0,
    }


def test_circuit_breaker_opens_and_allows_a_single_recovery_probe() -> None:
    now = [0.0]
    breaker = CircuitBreaker(
        failure_threshold=2,
        reset_timeout_seconds=10.0,
        clock=lambda: now[0],
    )

    async def fail():
        raise TimeoutError("provider timeout")

    async def recover():
        return "ok"

    async def scenario() -> None:
        for _ in range(2):
            with pytest.raises(TimeoutError):
                await breaker.call(fail)
        with pytest.raises(CircuitOpenError):
            await breaker.call(recover)
        now[0] = 11.0
        assert await breaker.call(recover) == "ok"
        assert await breaker.call(recover) == "ok"

    asyncio.run(scenario())
