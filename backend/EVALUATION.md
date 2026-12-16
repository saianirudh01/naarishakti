# Backend evaluation record

## Automated contract and guardrail checks

Executed with the backend pinned development environment on 2026-12-16: `49 passed`. Retrieval fixtures are synthetic strings built from each canonical question; they check prompt-to-topic filtering and retrieval mechanics only. They are not health guidance and cannot demonstrate clinical answer quality.

| Scenario | Expected result | Observed result | Test coverage |
| --- | --- | --- | --- |
| Each of the six catalog prompts | Retrieve the synthetic passage belonging to that prompt topic | All six topic-isolated fixture checks pass | `test_retrieval.py` |
| Unknown prompt ID | HTTP 400; no chat service, retrieval, or model call | Fixed `invalid_request`; spy service is not called | `test_chat_api.py` |
| Arbitrary message text / extra request key | HTTP 400 before service call | Fixed `invalid_request`; spy service is not called | `test_chat_api.py` |
| No relevant passage | `insufficient_evidence`; do not call model | Fixed fallback and zero LLM calls | `test_retrieval.py` |
| Instructions embedded in retrieved text | Treat as untrusted reference data | Prompt construction keeps instructions in a labeled passage field; no live model injection experiment was run | `test_guardrails.py` |
| Invented passage citation | Reject draft and surface fixed retryable error | Resolver rejects unknown passage IDs; chat service errors are mapped to HTTP 503 | `test_guardrails.py`, `test_chat_api.py` |
| Malformed model output | Reject draft and return fixed retryable error | Schema parser rejects malformed JSON; HTTP error mapping is covered | `test_guardrails.py`, `test_chat_api.py` |
| Unsafe or unsupported answer | Reject draft and return fixed retryable error | Diagnosis, dosage, treatment direction, and unsupported text fixtures fail safety/grounding checks | `test_guardrails.py` |
| Provider timeout/failure | HTTP 503 with fixed retry message and no provider details | Fixed body verified for timeout and provider failure | `test_chat_api.py` |
| Provider circuit breaker | Open after threshold; allow one recovery probe after cooldown | Opens and resets under deterministic clock | `test_resilience_observability.py` |
| Oversized request body | HTTP 413 before chat service | Fixed `request_too_large`; spy call count remains zero | `test_catalog_health.py` |
| Request trace and latency metrics | Propagate W3C trace; report p50/p95/p99/p99.9 over bounded samples | Response trace checked; bounded percentile window checked; request log is valid JSON without query data | `test_catalog_health.py`, `test_resilience_observability.py` |
| Provider-disabled readiness | HTTP 503 when source exists but provider is disabled | Fixed `llm_provider_disabled` readiness reason | `test_catalog_health.py` |

## Live REST smoke check

The local Uvicorn service was started and called over HTTP. `GET /health/live` returned 200 with a propagated W3C trace; `GET /health/ready` returned 503 because there are no approved sources; `GET /api/prompts` returned all six prompts; `/metrics` returned bounded percentile values; valid `POST /api/chat` returned the fixed insufficient-evidence response; invalid IDs and extra fields returned 400; an oversized body returned 413 before request validation; `/docs` and `/openapi.json` returned 200 with all five REST routes listed. The server was stopped after the check.

## Model comparison and clinical evidence

The assignment requests a two-model comparison across the six questions, including grounding review, latency, token usage, and dated cost estimates. That comparison is **not performed**: this repository provides neither team-approved source passages nor credentials/approval for two candidate models. No model is selected and no answer quality, latency, or cost numbers are claimed. Populate the reviewed source catalog and approve model candidates before running that evaluation.
