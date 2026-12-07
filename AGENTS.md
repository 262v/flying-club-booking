# Repo conventions

Flying club aircraft booking site. Read `intent/` for why, `specs/` for what,
`plans/` for how, and `docs/design.md` for the visual language.

## Layout

- `intent/NNNN-*.md`: why a piece of work exists. Numbered.
- `specs/NNNN-*.md`: requirements and design. The number matches the intent.
- `plans/NNNN-*.md`: implementation plans. The number matches the spec.
- `api/`: FastAPI backend (Python package `app`).
- `frontend/`: Vite + React + TypeScript single-page app.
- `docs/`: design tokens and stack notes. Where `docs/proposed-stack.md` and
  the spec differ, the spec wins.

## Rules for all code

- No secrets, club data, member data, real email addresses or real tail
  numbers in the repo (NFR-M-1). Seed and test data are fictional.
  `.env` is never committed; `.env.example` holds placeholders only.
- Configuration comes from environment variables only (NFR-P-4). Do not
  read SSM or any other provider service from application code.
- Club-specific values live in the database or deployment config, never in
  code (NFR-M-2).
- Build only what the current plan lists. Booking features, tables, Cognito,
  AWS infrastructure and FullCalendar are out of scope until a plan says so.

## API (`api/`)

- Python 3.13. Dependencies are managed with uv and `uv.lock` is committed.
  Install with `uv sync --frozen`.
- Type hints everywhere. `ruff check`, `ruff format --check` and `mypy app`
  must be clean.
- SQLAlchemy 2.x with the **sync** API and psycopg 3. Do not introduce async
  sessions or async drivers.
- `Base.metadata` carries a constraint naming convention (`app/db.py`). Do
  not remove it. Every constraint in migrations gets a stable, explicit name.
- Schema changes go through Alembic migrations only.
- Tests run against real Postgres 17. Do not use SQLite.
- Liveness is `GET /api/healthz` (no database access). Readiness is
  `GET /api/readyz` (checks the database). These sit outside `/api/v1`.
  `readyz` is currently unauthenticated and checks only the database, so it
  must not be deployed until origin verification exists (spec §11).

## Frontend (`frontend/`)

- TypeScript 7, strict mode. `npm run lint` (oxlint), `npm run typecheck`
  (`tsc -b`; the root tsconfig is solution-style, so `tsc --noEmit` checks
  nothing) and `npm test` (vitest) must pass.
- Tailwind v4, configured CSS-first. Design tokens from `docs/design.md` are
  CSS variables. Use the tokens; do not add one-off colors, sizes or styles.
  To add or change a token, propose it in `docs/design.md` first.
- shadcn/ui components must be re-themed with the tokens. Never ship the
  library's default look. The shadcn semantic color variables (`primary`,
  `accent`, ...) are not used: components use the design tokens directly,
  because shadcn's `accent` means something different from ours. After
  `shadcn add`, rewrite the component's classes to the tokens.
- Routing is TanStack Router (file-based). Server state is TanStack Query.

## Commands

Run from the repo root unless noted.

- API checks (needs `TEST_DATABASE_URL`, e.g. the compose db via `docker compose up -d db`): `cd api && uv sync --frozen && uv run ruff check . && uv run ruff format --check . && uv run mypy app && uv run pytest`
- Frontend checks: `cd frontend && npm ci && npm run lint && npm run typecheck && npm test && npm run build`
- Local stack: `cp .env.example .env && docker compose up --build`
- Secret scan: `gitleaks detect --source . --redact`

## Git

- Work on a branch, not `main`. Small commits, one concern each.
- CI must pass before merge. The only maintainer is the repo owner, so
  branch protection requires status checks rather than a second reviewer.
