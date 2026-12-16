# NaariSakhi backend

FastAPI REST service for the six server-defined NaariSakhi educational prompts. The chat workflow validates the prompt ID, retrieves up to three topic-matched approved passages, drafts a structured answer when evidence exists, validates safety and citations, resolves source links from the server catalog, and otherwise abstains.

## Runtime and setup

- Python 3.11 or newer
- Pinned dependencies are in `requirements.txt`; test tools are in `requirements-dev.txt`.

```powershell
cd backend
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

The provider defaults to `disabled`. Set `LLM_PROVIDER=openai`, `LLM_API_KEY`, and `LLM_MODEL` in the ignored `.env` to enable OpenAI structured output. Set `CORS_ORIGINS` to explicit comma-separated deployed frontend origins in production.

## REST API reference

Interactive documentation: `/docs` (Swagger UI), `/redoc` (ReDoc), and `/openapi.json` (OpenAPI 3 schema). `GET /metrics` reports process-local `p50_ms`, `p95_ms`, `p99_ms`, and `p999_ms` using monotonic elapsed durations over the most recent 4,096 requests.

| Method and path | Purpose | Success | Other responses |
| --- | --- | --- | --- |
| `GET /health/live` | Process liveness probe | `200 {"status":"ok"}` | No other status |
| `GET /health/ready` | Readiness for evidence-backed service | `200 {"status":"ready"}` | `503` with `approved_sources_unavailable` or `llm_provider_disabled` until the source catalog and provider are ready |
| `GET /api/prompts` | Return canonical IDs, topics, and questions | `200 {"prompts":[{"promptId":"cycle_tracking","topic":"Menstrual cycle tracking","question":"How can I track my menstrual cycle?"}]}` | No other status |
| `GET /metrics` | Bounded per-process latency telemetry | `200` with request count and p50/p95/p99/p99.9 in milliseconds | No other status |
| `POST /api/chat` | Generate one answer for a supported prompt ID | `200` with `status`, `paragraphs`, and server-resolved `citations`; insufficient evidence returns fixed fallback | `400 invalid_request`, `413 request_too_large`, retryable `503 chat_unavailable` |

### `POST /api/chat`

Request body (the only accepted field):

```json
{"promptId":"cycle_tracking"}
```

Only IDs from `GET /api/prompts` are accepted. Missing fields, unknown IDs, extra properties, and free-form message text return HTTP 400 before retrieval or model calls.

Answered response:

```json
{
  "status": "answered",
  "paragraphs": ["Brief answer supported by approved material."],
  "citations": [{"title": "Approved source title", "url": "https://publisher.example/path"}],
  "bullets": null,
  "kind": null
}
```

Insufficient-evidence response:

```json
{
  "status": "insufficient_evidence",
  "paragraphs": ["I don't have enough information in my sources to answer this question."],
  "citations": [],
  "bullets": null,
  "kind": "insufficient"
}
```

A retryable provider, timeout, malformed draft, invalid citation, or safety failure returns HTTP 503 with `{"error":{"code":"chat_unavailable","message":"I couldn't load an answer. Please try again."}}`. Invalid input returns HTTP 400 with `{"error":{"code":"invalid_request","message":"Please choose one of the available questions."}}`. These bodies omit provider details and source text.

## Architecture and data flow

- `app/data/prompts.py` is the server-owned catalog. Client input is an allowlisted `promptId`; the canonical question and topic come from the server.
- `app/data/sources.py` is the editorial approval boundary. Each approved document includes source title, publisher, canonical URL, topic ID, review date, and text.
- Passage IDs are deterministic hashes of source ID and normalized passage text. Topic-specific BM25 indexes are built once per process at startup and reused; retrieval runs off the ASGI event loop and returns no more than three passages. BM25 keyword retrieval is the documented indexing choice.
- The versioned system prompt is `1.0.0` in `app/services/llm.py`. Canonical question and labeled untrusted passages are separate fields. The structured output schema requires an answer and passage IDs or an empty abstention.
- Citation IDs must belong to the retrieved set for that request. Titles and URLs are resolved from the approved source catalog, never accepted from the model.

The API is stateless and can run behind multiple ASGI workers or replicas. Request bodies are capped at 8 KiB by default (`MAX_REQUEST_BODY_BYTES`, configurable up to 64 KiB). Retrieval is dispatched to a bounded Python worker pool; BM25 retrieval uses one internal thread per query. The provider has a per-process circuit breaker (opens after five consecutive failures and permits one probe after 30 seconds). SDK-level automatic retries are disabled. Each process holds an in-memory BM25 index, so replicas must deploy the same reviewed source catalog. The visible chat thread remains client state; this service does not persist identifiable conversation history. Request logs are JSON records with path, status, monotonic duration, trace ID, and span ID; they exclude request bodies and query strings. W3C `traceparent` is accepted and propagated. `GET /metrics` exposes bounded process-local latency percentiles; production dashboards must aggregate request-duration histograms across workers rather than average these process-local percentiles.

## Source approval and limitations

The repository currently has no team-approved medical material or provider credentials. Production therefore abstains for every topic and `/health/ready` returns 503 (source catalog unavailable). A configured source catalog with `LLM_PROVIDER=disabled` also remains unready. Do not replace this with invented medical copy or unreviewed links. Add reviewed sources to `app/data/sources.py` only after editorial approval.

No provider comparison or model selection is claimed: the assignment's two-model evaluation requires approved passages, team-approved model candidates, provider access, measured latency/token usage, and rate-date cost estimates, none of which are supplied in this repository. Lexical overlap is a conservative grounding heuristic, not proof of clinical claim entailment. A human review against cited passages remains required.

## Evaluation

Run the automated checks with:

```powershell
python -m pytest
```

The tests exercise all six prompt IDs, topic-isolated synthetic retrieval fixtures, invalid IDs and extra fields, no-evidence abstention, canonical-question handling, source resolution, prompt injection separation, malformed output, invented citation IDs, unsafe or ungrounded drafts, and retryable provider failures. Synthetic retrieval fixtures are not medical sources and do not establish answer quality.

See [ARCHITECTURE.md](ARCHITECTURE.md) for applied standards, deliberate scope exceptions, and deployment responsibilities.

See [ARCHITECTURE.md](ARCHITECTURE.md) for the reference manual applicability review, idempotency tradeoff, and deployment responsibilities. See [EVALUATION.md](EVALUATION.md) for expected and observed acceptance results.
