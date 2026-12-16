# NaariSakhi repository memory

## Stack and runtime
- Frontend: Next.js 16.5.1 App Router, React 19.3.1, TypeScript 5.9.3, Tailwind CSS 3.4.19, Lucide React 0.468.0 (lockfile-resolved at audit).
- Validated local runtime: Node.js 24.11.0, npm 11.6.1. Next.js requires Node.js 20.9+.
- Python 3.14.0 is installed in the audit environment; no Python source or project requirements exist. No database.

## Directory map
- `frontend/src/app/`: App Router home page, root layout, global CSS.
- `frontend/src/components/chat/`: prompt grid, welcome, conversation, message, citation UI.
- `frontend/src/components/layout/`: header and footer.
- `frontend/src/constants/`: shared chat copy and mock response delay.
- `frontend/src/data/`: exact prompt catalog and response fixtures.
- `frontend/src/hooks/`: client conversation state and submission logic.
- `frontend/src/lib/`: local mock response service.
- `frontend/src/types/`: prompt, citation, response, and message shapes.
- `backend/`: reserved; no backend code yet.

## Architecture and data flow
- `/` renders `ChatContainer` in the App Router root layout.
- Prompt IDs map to the six prompt fixtures; `useChat` appends user and assistant messages in React state.
- `chat-service.ts` simulates success, insufficient evidence, and request failure locally; no network calls are made.
- Sources point to an explicitly unverified example URL; all response text is educational placeholder copy.
- No authentication, API, AI, RAG, persistence, or database exists.

## Conventions and guardrails
- Keep prompt IDs and exact question text in `src/data/prompts.ts`; do not add free-text submission or extra prompts without an explicit scope change.
- Use typed prompt icons, response objects, and message roles/statuses; keep mock I/O in the service, not UI components.
- Styling is global CSS with semantic custom properties in `src/app/globals.css`; use tokens for colors and shared spacing.
- There are no runtime environment variables today. `.env.example` documents this; server-only secrets must never use `NEXT_PUBLIC_` if added later.
- Run `npm run lint`, `npm run typecheck`, and `npm run build` from `frontend/`.

## Current state and known debt
- Six-card responsive chat, history, keyboard-native buttons, citations, loading, validation, retry, and local error/insufficient scenarios are implemented.
- Backend directory is empty; Phase 1 fixtures are not medically verified, and placeholder links are not real references.
- No automated test script or test suite is configured.
- Current tooling debt: CSS uses semantic global tokens with no Tailwind utility classes (build warns); the Next-specific ESLint preset failed to initialize due to an invalid Unicode regex, so lint currently covers TypeScript and JSX accessibility rules.
