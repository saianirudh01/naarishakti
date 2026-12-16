import asyncio
import json
import logging
import re
import secrets
import time
from collections.abc import Awaitable, Callable
from typing import Any

from app.core.observability import LatencyMetrics

logger = logging.getLogger("app.request")
_TRACEPARENT_PATTERN = re.compile(r"^00-([0-9a-f]{32})-([0-9a-f]{16})-([0-9a-f]{2})$")
_TOO_LARGE_BODY = b'{"error":{"code":"request_too_large","message":"The request body is too large."}}'


class RequestObservabilityMiddleware:
    """W3C trace propagation, structured request logs, and bounded latency metrics."""

    def __init__(self, app: Callable[..., Awaitable[None]], metrics: LatencyMetrics) -> None:
        self.app = app
        self.metrics = metrics

    async def __call__(self, scope: dict[str, Any], receive: Callable[..., Awaitable[Any]], send: Callable[..., Awaitable[None]]) -> None:
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return

        headers = dict(scope.get("headers", []))
        incoming = headers.get(b"traceparent", b"").decode("ascii", "ignore")
        match = _TRACEPARENT_PATTERN.fullmatch(incoming)
        if match and match.group(1) != "0" * 32 and match.group(2) != "0" * 16:
            trace_id, _, flags = match.groups()
        else:
            trace_id, flags = secrets.token_hex(16), "01"
        span_id = secrets.token_hex(8)
        traceparent = f"00-{trace_id}-{span_id}-{flags}"
        start = time.monotonic()
        status_code = 500

        async def send_with_context(message: dict[str, Any]) -> None:
            nonlocal status_code
            if message.get("type") == "http.response.start":
                status_code = int(message["status"])
                message["headers"] = list(message.get("headers", [])) + [
                    (b"traceparent", traceparent.encode("ascii")),
                    (b"x-request-id", span_id.encode("ascii")),
                ]
            await send(message)

        async def receive_with_status() -> dict[str, Any]:
            nonlocal status_code
            message = await receive()
            if message.get("type") == "http.disconnect" and status_code == 500:
                status_code = 499
            return message

        try:
            await self.app(scope, receive_with_status, send_with_context)
        except asyncio.CancelledError:
            status_code = 499
            raise
        finally:
            duration_ms = (time.monotonic() - start) * 1000
            self.metrics.observe(duration_ms)
            logger.info(json.dumps({
                "event": "http_request_completed",
                "trace_id": trace_id,
                "span_id": span_id,
                "method": scope.get("method", ""),
                "path": scope.get("path", ""),
                "status_code": status_code,
                "duration_ms": round(duration_ms, 3),
            }, separators=(",", ":")))


class RequestBodyLimitMiddleware:
    """Bound JSON body memory use for the fixed-prompt chat endpoint."""

    def __init__(self, app: Callable[..., Awaitable[None]], max_body_bytes: int) -> None:
        self.app = app
        self.max_body_bytes = max_body_bytes

    async def __call__(self, scope: dict[str, Any], receive: Callable[..., Awaitable[Any]], send: Callable[..., Awaitable[None]]) -> None:
        if (scope.get("type") != "http" or scope.get("method") != "POST"
                or scope.get("path") != "/api/chat"):
            await self.app(scope, receive, send)
            return

        headers = dict(scope.get("headers", []))
        content_length = headers.get(b"content-length")
        if content_length:
            try:
                if int(content_length) > self.max_body_bytes:
                    await self._reject(send)
                    return
            except ValueError:
                await self._reject(send)
                return

        chunks: list[bytes] = []
        size = 0
        while True:
            message = await receive()
            if message.get("type") == "http.disconnect":
                return
            chunk = message.get("body", b"")
            size += len(chunk)
            if size > self.max_body_bytes:
                await self._reject(send)
                return
            chunks.append(chunk)
            if not message.get("more_body", False):
                break

        body = b"".join(chunks)
        replayed = False

        async def replay_receive() -> dict[str, Any]:
            nonlocal replayed
            if not replayed:
                replayed = True
                return {"type": "http.request", "body": body, "more_body": False}
            return await receive()

        await self.app(scope, replay_receive, send)

    async def _reject(self, send: Callable[..., Awaitable[None]]) -> None:
        await send({
            "type": "http.response.start",
            "status": 413,
            "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(_TOO_LARGE_BODY)).encode("ascii"))],
        })
        await send({"type": "http.response.body", "body": _TOO_LARGE_BODY, "more_body": False})
