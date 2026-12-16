# NaariSakhi

NaariSakhi is a responsive women's health education chat interface. The current release is Phase 1: six predefined questions, local mock answers, loading and error handling, and labelled placeholder citations. It is a frontend prototype; it does not provide verified medical advice.

## Stack

- Next.js 16.5.1 App Router, React 19.3.1, and TypeScript 5.9.3
- Tailwind CSS 3.4.19 with custom global CSS tokens
- Lucide React 0.468.0
- Node.js 20.9 or later and npm

The repository was last checked with Node.js 24.11.0 and npm 11.6.1. Exact frontend package versions are resolved in `frontend/package-lock.json`.

## Run locally

```powershell
cd frontend
npm ci
npm run dev
```

Use the URL printed by Next.js. No Python runtime is needed to run the frontend.

## Configuration

The Phase 1 frontend has no required runtime environment variables. `.env.example` records this intentionally; do not add public-prefixed variables unless a value is safe to expose in the browser. Keep local `.env` files out of version control.

## Commands

Run from `frontend/`:

```powershell
npm run lint
npm run typecheck
npm run build
```

There is no automated test script configured yet.

## Project map

- `frontend/src/app/` - App Router page, root layout, and global styles.
- `frontend/src/components/chat/` - Welcome, prompt, message, and citation UI.
- `frontend/src/components/layout/` - Shared header and footer.
- `frontend/src/data/` - The six allowed prompts and local response fixtures.
- `frontend/src/hooks/useChat.ts` - Conversation state, validation, loading, error, and retry behavior.
- `frontend/src/lib/chat-service.ts` - Delayed mock response service with success, insufficient-evidence, and failure scenarios.
- `frontend/src/constants/` - Shared chat messages and mock timing.
- `frontend/src/types/` - Prompt, citation, response, and message types.
- `backend/` - Reserved for a later FastAPI phase; it currently has no implementation or Python requirements.

## Chat behavior and boundaries

Clicking a prompt adds its exact question, announces a loading state, and appends the matching local response. Conversation history stays visible when another prompt is selected. Retry reuses the existing assistant message. Only the six prompt cards can submit questions.

All response text and the `example.com` source link are clearly marked as unverified Phase 1 placeholders. No AI provider, API, RAG, database, or authentication is connected. The mock service accepts explicit scenarios so failure and insufficient-evidence states can be exercised without exposing a free-text input.

## Audit notes

The visual layout currently uses semantic global CSS tokens rather than Tailwind utility classes, so the production build emits Tailwind's informational no-utility-classes warning. The active flat ESLint config applies TypeScript and JSX accessibility rules; the installed Next-specific preset failed to initialize with an invalid Unicode regular expression during this audit, so Next-specific lint rules remain a follow-up.
