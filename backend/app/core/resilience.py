import asyncio
import time
from collections.abc import Awaitable, Callable
from typing import TypeVar

T = TypeVar("T")


class CircuitOpenError(Exception):
    """Raised while an external dependency circuit is open or probing."""


class CircuitBreaker:
    """Per-process circuit breaker for a single remote dependency."""

    def __init__(
        self,
        failure_threshold: int = 5,
        reset_timeout_seconds: float = 30.0,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if failure_threshold < 1 or reset_timeout_seconds <= 0:
            raise ValueError("Circuit breaker limits must be positive")
        self._failure_threshold = failure_threshold
        self._reset_timeout_seconds = reset_timeout_seconds
        self._clock = clock
        self._lock = asyncio.Lock()
        self._failures = 0
        self._opened_at: float | None = None
        self._probe_in_flight = False

    async def call(self, operation: Callable[[], Awaitable[T]]) -> T:
        async with self._lock:
            now = self._clock()
            if self._opened_at is not None:
                if now - self._opened_at < self._reset_timeout_seconds:
                    raise CircuitOpenError("Dependency circuit is open")
                if self._probe_in_flight:
                    raise CircuitOpenError("Dependency recovery probe is in flight")
                self._probe_in_flight = True

        try:
            result = await operation()
        except asyncio.CancelledError:
            async with self._lock:
                self._probe_in_flight = False
            raise
        except Exception:
            async with self._lock:
                self._failures += 1
                if self._opened_at is not None or self._failures >= self._failure_threshold:
                    self._opened_at = self._clock()
                self._probe_in_flight = False
            raise

        async with self._lock:
            self._failures = 0
            self._opened_at = None
            self._probe_in_flight = False
        return result
