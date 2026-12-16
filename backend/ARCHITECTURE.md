# Backend architecture decisions

This service implements the NaariSakhi assignment API. The reference manual's distributed-data rules apply only where this service has the corresponding state or dependency. They do not justify adding a database, message broker, replica protocol, or cross-service serialization layer to a fixed-prompt, read-only request workflow.

## Applied controls

- **Typed wire contract:** FastAPI/Pydantic request and response schemas reject unknown fields. OpenAPI is the compatibility record. Existing response fields remain explicit; new response fields should be optional or defaulted.
- **Resource bounds:** `POST /api/chat` accepts at most `MAX_REQUEST_BODY_BYTES` (8 KiB default, 64 KiB maximum). BM25 retrieval runs off the event loop, the Python worker pool is bounded by the runtime, and each BM25 query is limited to one internal thread.
- **Dependency failures:** OpenAI calls have a configured timeout. SDK retries are disabled. A per-process circuit breaker opens after five consecutive failed calls, rejects requests during a 30-second cooldown, and admits one recovery probe. Errors are returned as the fixed retryable 503 body.
- **Duplicate request tradeoff:** No durable idempotency store is implemented. This API has no authenticated client identity, client idempotency key, database transaction, or persistent conversation state. Adding a process-local cache would falsely promise correctness across workers and restarts; adding a database and changing the client contract would exceed the assignment's stated stateless API. Generation is therefore not exactly-once: a caller retry after an ambiguous network failure may result in another provider call. Durable idempotency should be added with an authenticated client scope, a shared transactional store, and provider-side idempotency support before enabling retries that could duplicate billable work.
- **Observability:** Request completion is logged as one JSON record with method, route path, status, W3C trace ID/span ID, and monotonic duration. Bodies, query strings, credentials, and source excerpts are not logged. `/metrics` exposes p50/p95/p99/p99.9 from a bounded 4,096-sample per-process window. Production dashboards must aggregate histograms across workers; percentiles from individual workers must not be averaged.
- **Readiness:** Liveness checks process availability. Readiness returns 503 until approved sources exist and a provider is enabled, so a deployment cannot be marked ready while generation is unavailable.

## Data and scaling choices

The prompt catalog and any configured source catalog are read-only and immutable at runtime. There are no chat writes or user records, so transaction isolation, WAL/LSM/B-tree selection, CDC, replication consistency, sharding, conflict resolution, and OLAP separation are not applicable. BM25 indexes are built once per process and reused. Replicas must run the same approved source catalog.

If source editing or ingestion becomes a product feature, use a normalized relational store for source metadata and review state, object storage for document bodies, and a durable ingestion queue that rebuilds versioned retrieval indexes. Keep the serving API read-only against approved index snapshots; publish a new snapshot atomically only after validation. Do not add a graph database or analytical store without a query/workload that justifies it.

Internal services and durable event streams do not exist, so Protocol Buffers/Avro and event-time/watermark rules are not applicable. REST uses JSON with strict versioned schemas and generated OpenAPI documentation.

## Deployment responsibilities

Staging/canary parity, automated rollback thresholds, distributed trace export, cluster-wide latency histograms, deployment concurrency limits, and provider credential rotation belong in deployment/platform configuration. This repository contains no deployment pipeline or infrastructure definitions, so it does not claim those controls are implemented.
