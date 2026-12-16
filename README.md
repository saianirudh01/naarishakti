# NaariSakhi

NaariSakhi is a women's health education chat with a Next.js frontend and FastAPI backend. The frontend loads its six predefined questions from the backend and submits only the selected `promptId`. Answers come only from approved source material; when no relevant source is available, the backend returns a fixed insufficient-evidence response.

## Stack

- Frontend: Next.js 16.5.1 App Router, React 19, TypeScript 5.9, npm
- Backend: Python 3.14 environment, FastAPI, Pydantic, BM25S, Uvicorn
- Frontend dependency versions are resolved by `frontend/package-lock.json`; backend runtime dependencies are pinned in `backend/requirements.txt`.

## Run locally

Use two PowerShell terminals.

Backend terminal:

```powershell
cd backend
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

Frontend terminal:

```powershell
cd frontend
Copy-Item .env.example .env.local
npm ci
npm run dev
```

The frontend API origin is `NEXT_PUBLIC_NAARISAKHI_API_URL` in `frontend/.env.local`. It is a public URL, not a credential, and Next.js embeds `NEXT_PUBLIC_` values during build, so set the production value before `npm run build`. The backend allows `http://localhost:3000` by default. Restart the Next.js dev server after changing the environment file.

## API and runtime behavior

- `GET /api/prompts` supplies canonical prompt IDs, topics, and question text to the frontend.
- `POST /api/chat` accepts only `{ "promptId": "..." }`; it rejects free-form text and unknown IDs.
- `/docs`, `/redoc`, and `/openapi.json` describe the API. Health and latency endpoints are documented in [backend/README.md](backend/README.md).
- Browser console entries prefixed with `[NaariSakhi API]` report request start/success/failure, HTTP status, duration, backend trace context, and error code. Request and answer bodies are omitted from logs.

This checkout contains no team-approved health source documents. The backend therefore returns insufficient evidence for all six prompts, and `/health/ready` reports not ready. Do not treat the old mock responses or placeholder citations as medical information; they have been removed from the active frontend flow.

## Developer checks

From `frontend/` run `npm run typecheck`, `npm run lint`, and `npm run build`. From `backend/` run `python -m pytest`. See [backend/ARCHITECTURE.md](backend/ARCHITECTURE.md) for architecture boundaries and [backend/EVALUATION.md](backend/EVALUATION.md) for current backend verification and limitations.
