# NaariSakhi: women's health chat

A chat screen with six fixed questions. Each one returns a short educational answer written only from
approved sources, with links. There is no free typing, and all test data is synthetic.

## Current status

| Part | Status |
| --- | --- |
| Mockups, frontend, backend, tests, failure tests | Done |
| Sources | 9 approved, recorded on 2026-12-23 |
| Real answers | All six chips give sourced answers in the app, using `qwen/qwen3.8-27b` on Groq |
| Model comparison | Run on both models. **A person still has to review the claims** |
| Model choice | **Not decided**, waiting for that review |

If no approved source covers a topic, the app answers "I don't have enough information in my sources
to answer this question."

## Setup

You need Python 3.11 or later and a current Node.js. In PowerShell, from the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
cd frontend
npm install
```

## Run

Backend, in one terminal:

```powershell
cd backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

Frontend, in a second terminal, then open http://localhost:5173:

```powershell
cd frontend
npm run dev
```

Two other ways to run it, neither of which needs sources or keys:

- **Demo backend:** run `..\.venv\Scripts\python.exe -m tests.demo_server` in place of the backend
  command above. It uses synthetic sources and a scripted model, so every chat state can be shown.
- **Frontend only:** `npm run dev:placeholder` uses local placeholder replies and no backend.

## Environment variables

Copy `.env.example` to `.env` and fill it in. `.env` is ignored by git.

| Name | Meaning |
| --- | --- |
| `LLM_PROVIDER` | Which adapter to use: `groq` or `anthropic` |
| `LLM_MODEL` | Exact model version, for example `qwen/qwen3.8-27b` |
| `LLM_API_KEY` | Key for that provider |
| `LLM_TIMEOUT_SECONDS` | Defaults to 30 |

`LLM_API_KEY` is only ever sent to `LLM_PROVIDER`. If the two compared models use different providers,
add the second key as `<PROVIDER>_API_KEY`, for example `ANTHROPIC_API_KEY`.

## Approving sources

Sources are in `backend/data/sources.json`, and their exact wording is in
`backend/data/passages.json`. A new source starts as `"pending"` and is never used. Once the team
approves it, set `approval_status` to
`"approved"` and `review_date` to the date of the team's review (`"YYYY-MM-DD"`). The backend will not
start if an approved source has no review date. Restart the backend after editing.

## Chip interaction

Clicking a chip **sends the question immediately**. All six chips work this way and there is no text
box. While an answer loads, the chips stay focusable but ignore presses. Each question is
independent: only its `promptId` is sent. Reloading the page starts a new chat.

## How a request works

`POST /api/chat` accepts exactly one field, `{"promptId": "..."}`.

1. **Validate.** Unknown IDs, extra fields and free text get HTTP 400 before anything else runs.
2. **Retrieve.** Up to three approved passages for the topic. If there are none, the reply is
   `insufficient_evidence` and the model is not called.
3. **Generate.** The model gets the system prompt, with the question and labeled passages in separate
   fields. Its output is constrained to `status`, `answer` and `citations`.
4. **Check.** The schema, the citation IDs, and a safety check for personalized diagnosis, dosing and
   treatment advice. A draft that fails is discarded.
5. **Resolve links.** Titles and URLs come from the server's catalog, never from the model.

Timeouts, provider failures and rejected drafts all return the same retryable error (HTTP 503,
`answer_unavailable`). Logs hold only prompt IDs, outcomes, timing and token counts.

| What | Where |
| --- | --- |
| Prompt catalog | `backend/data/prompts.json` |
| Source catalog and passages | `backend/data/sources.json`, `backend/data/passages.json` |
| Retrieval settings | `backend/data/retrieval_config.json` |
| System prompt | `backend/prompts/system_v2.txt` ([why it changed](docs/evaluation/prompt_changes.md)) |

## Retrieval method

BM25 keyword search. The collection is small and the questions are fixed, so embeddings would add a
service, a cost and another model version without a clear benefit. A short synonym list covers its
main weakness. Details and results: [docs/evaluation/retrieval.md](docs/evaluation/retrieval.md).

## Tests

```powershell
cd backend
..\.venv\Scripts\python.exe -m pytest
cd ..\frontend
npm test
```

To regenerate the reports, from `backend`: `python -m scripts.evaluate_retrieval` and
`python -m scripts.record_failures`, using the Python in `.venv`.

## Accessibility checks

Checked on 2026-12-23 in Chrome with an automated script, running the real frontend against the demo
backend at phone size.

| Check | Result |
| --- | --- |
| Tab reaches all six chips in order, each with a visible focus ring | Pass |
| Enter and Space both activate a chip | Pass |
| Retry and source links can be reached by keyboard, and focus is not lost after Retry | Pass |
| Loading, answers, missing evidence and errors reach the screen reader live region | Pass |
| Every button and link has an accessible name | Pass |
| Text contrast is at least 4.5:1 (lowest measured 5.8:1) | Pass |
| Chip border and focus ring contrast is at least 3:1 (lowest measured 4.1:1) | Pass |
| No sideways scrolling at 320, 390, 768 and 1440 px | Pass |
| Buttons are at least 44 px high | Pass |
| Listened to with a real screen reader (NVDA, VoiceOver or TalkBack) | **Not done** |
| Tried on a physical phone | **Not done** |

The six chips were also run once with real sources and a real model, by keyboard at phone size. All
six answered, with no sideways scrolling, and all nine source links opened.

## Model selection

**Not decided yet.** `qwen/qwen3.8-27b` and `openai/gpt-oss-120b`, both on Groq, were compared on
2026-12-23. Both passed every automatic check and both held back when evidence was missing.

| | `qwen/qwen3.8-27b` | `openai/gpt-oss-120b` |
| --- | --- | --- |
| Average response time | 0.85 s | 0.90 s |
| Estimated cost per 100 answers | $0.0863 | $0.0482 |
| Groq status | Preview | Production |

The choice depends on the claim-by-claim review in
[docs/evaluation/model_comparison.md](docs/evaluation/model_comparison.md), which a person must
complete. The app uses Qwen until then. To run the comparison again, from `backend`:

```powershell
..\.venv\Scripts\python.exe -m scripts.compare_models --model groq:qwen/qwen3.8-27b --model groq:openai/gpt-oss-120b
```

This gives both models identical inputs and **replaces** `docs/evaluation/model_comparison.md`,
including any review notes in it. It takes about a minute, because it pauses between questions
to stay within Groq's rate limit.

## Limitations

- Groq lists `qwen/qwen3.8-27b` as a preview model, not for production use (checked 2026-12-23).
- The Groq key in use allows 100 requests a day, and Groq's docs list 10 a minute for this model. Past
  that, users see the retryable error.
- The safety check matches known phrasings. It cannot catch every unsafe sentence, and it may
  sometimes reject a harmless one. People still need to review answers.
- A valid citation shows which passage was supplied, not that the passage supports the claim.
- If a model refuses a question, the user sees the retryable error. No other model is used in its
  place, because only team-approved models may answer.
- Passages are copies made on 2026-12-23. If a publisher changes a page, they must be updated by hand.
