from collections import deque
from math import ceil
import threading


class LatencyMetrics:
    """Bounded process-local duration sample window using monotonic elapsed times."""

    def __init__(self, max_samples: int = 4096) -> None:
        if max_samples < 1:
            raise ValueError("max_samples must be positive")
        self._samples_ms: deque[float] = deque(maxlen=max_samples)
        self._total_requests = 0
        self._lock = threading.Lock()

    def observe(self, duration_ms: float) -> None:
        with self._lock:
            self._samples_ms.append(max(0.0, duration_ms))
            self._total_requests += 1

    @staticmethod
    def _percentile(sorted_samples: list[float], percentile: float) -> float:
        if not sorted_samples:
            return 0.0
        rank = max(1, ceil(percentile * len(sorted_samples)))
        return round(sorted_samples[rank - 1], 3)

    def snapshot(self) -> dict[str, int | float]:
        with self._lock:
            samples = sorted(self._samples_ms)
            total_requests = self._total_requests
        return {
            "request_count": total_requests,
            "sample_count": len(samples),
            "p50_ms": self._percentile(samples, 0.50),
            "p95_ms": self._percentile(samples, 0.95),
            "p99_ms": self._percentile(samples, 0.99),
            "p999_ms": self._percentile(samples, 0.999),
        }
