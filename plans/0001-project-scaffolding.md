# Plan 0001: Project scaffolding

Scope: repo conventions, an empty-but-runnable frontend and API, local dev containers, and CI (lint, test, secret scan). Nothing else.
Out of scope: booking features, database tables, Cognito, AWS infrastructure, FullCalendar.
Sources: `intent/0001-aircraft-booking-mvp.md`, `specs/0001-aircraft-booking-mvp.md` (§7.3, §7.4, §9, §17.3, §18), `docs/design.md`, `docs/proposed-stack.md`.
Where the spec and `proposed-stack.md` differ, the spec wins (it replaces Next.js with Vite).

## Decisions made now (hard to reverse later)

- **Sync SQLAlchemy 2.x** with psycopg 3. No async sessions or async drivers.
- **Constraint naming convention** set on `Base.metadata` before any table exists, so constraint names are stable from the first migration.
- **Tailwind v4**, pinned. Design tokens from `docs/design.md` are CSS variables, which the later token-contrast test can read directly.
- **uv** for Python dependencies, with a committed `uv.lock`.

## Files that change

All paths are new unless noted.

**Repo root**
- `AGENTS.md`: repo conventions. Python 3.13, ruff and mypy clean, TypeScript strict, no secrets or club data in the repo (NFR-M-1), fictional seed data only, config from environment variables only (NFR-P-4), tests use real Postgres 17 (no SQLite), how to run lint and test, the `docs/design.md` rule to propose additions rather than invent styles, and the `intent/`, `specs/`, `plans/` numbering convention.
- `CLAUDE.md`: two lines, `@AGENTS.md` and `@docs/design.md`.
- `plans/0001-project-scaffolding.md`: this plan.
- `.env.example`: placeholders only (`DATABASE_URL`, `POSTGRES_USER/PASSWORD/DB`, `API_PORT`, `VITE_API_BASE`). No real-looking values.
- `docker-compose.yml`: `api` (built from `api/Dockerfile`, port 8000, `/api/healthz` healthcheck, source bind-mount with reload) and `db` (`postgres:17`, named volume, `pg_isready` healthcheck). `api` waits on `db` being healthy. Reads `.env`.
- `.gitignore` (edit): add `node_modules/`, `frontend/dist/`, `.env.*` with `!.env.example`.
- `.gitleaks.toml`: only if an allowlist is needed (e.g. `.env.example` placeholders). Default ruleset otherwise.
- `README.md` (edit): short "run it locally" section.

**`api/`**
- `pyproject.toml`: FastAPI, uvicorn, SQLAlchemy 2.x, Alembic, psycopg 3, pydantic-settings; dev group pytest, httpx, ruff, mypy. Ruff and mypy config here.
- `app/__init__.py`, `app/main.py` (FastAPI app with the spec's endpoints, mounted under `/api` outside `/v1` per spec §9.3: `GET /api/healthz` is liveness, returns `{"status":"ok"}` and does not touch the DB; `GET /api/readyz` runs `SELECT 1` against the DB and returns 200, or 503 if the DB is unreachable), `app/config.py` (env-only settings), `app/db.py` (engine, session factory, `Base`; no models).
- `alembic.ini`, `alembic/env.py` (reads `DATABASE_URL` from app config, targets `Base.metadata`), `alembic/script.py.mako`, `alembic/versions/` (empty, `.gitkeep`).
- `tests/test_health.py` (healthz returns 200 with no DB; readyz returns 200 with the DB and 503 without), `tests/conftest.py`.
- `Dockerfile`: python 3.13-slim, non-root user, installs from the lockfile, runs uvicorn on `$PORT`. Plain uvicorn only, no Lambda Web Adapter yet (NFR-P-6d keeps this portable).
- `uv.lock` (committed). `app/db.py` sets the `MetaData` naming convention. The Dockerfile and CI install with `uv sync --frozen`.

**`frontend/`**
- Vite + React + TypeScript (strict): `package.json`, lockfile, `tsconfig*.json`, `vite.config.ts` (dev proxy `/api` to the API, Vitest config), `index.html`, `.oxlintrc.json`. Lint is oxlint and the typecheck is `tsc -b` (TypeScript 7), not eslint and `tsc --noEmit`: the Vite template ships TypeScript 7, which typescript-eslint does not support yet. Decided with the owner during implementation.
- Tailwind v4 (pinned), configured CSS-first: the `docs/design.md` color, radius and type tokens are CSS variables exposed through `@theme`, plus self-hosted Inter (UX-G-4). This is needed now because the shadcn default look is not allowed (UX-G-10).
- shadcn/ui initialized (`components.json`, `src/lib/utils.ts`) with one component (Button), re-themed to the tokens.
- `src/main.tsx`, `src/routes/__root.tsx`, `src/routes/index.tsx` (the one placeholder route), generated `routeTree.gen.ts`, TanStack Router (file-based) and a `QueryClientProvider` in the root.
- `src/routes/index.test.tsx` plus Vitest and Testing Library setup.

**Existing docs (edited in the same PR, doc-only)**
- `docs/proposed-stack.md`: the Frontend row becomes "Vite + React + TypeScript, TanStack Router and TanStack Query, Tailwind, shadcn/ui, FullCalendar, built as a static SPA and served from S3 + CloudFront". Line 4 changes `intent/intent.md` to `intent/0001-aircraft-booking-mvp.md`.
- `specs/0001-aircraft-booking-mvp.md`: replace `intent/intent.md` with `intent/0001-aircraft-booking-mvp.md` at lines 7 and 8, and `intent.md` at line 259 (D-13). No requirement text changes, and no version bump.

**`.github/workflows/`**
- `ci.yml`: jobs `api` (Postgres 17 service container; `ruff check`, `ruff format --check`, `mypy`, `pytest`) and `frontend` (`npm ci`, `npm run lint`, `npm run typecheck`, `npm test`, `npm run build`). Triggers on pull_request and push to `main`. Least-privilege `permissions: contents: read`; third-party actions pinned to commit SHAs.
- `secret-scan.yml`: checkout with `fetch-depth: 0`; download the gitleaks 8.30.1 release binary (not the gitleaks-action), verify its checksum, run `gitleaks git --redact --verbose` (8.30.1 replaced `detect` with `git` and `dir`; `git` scans full history). The pinned version is a workflow `env` value.

## Order of work

Work on branch `build/project-scaffold`. One commit per step so each is reviewable.

1. Save this plan to `plans/0001-project-scaffolding.md`.
2. `AGENTS.md` and `CLAUDE.md`. Everything after follows these conventions.
3. Doc fixes: `proposed-stack.md` to Vite and the intent filename in both docs (a separate small commit, so the scaffold diff stays clean).
4. `api/`: pyproject, app, `/api/healthz` and `/api/readyz`, tests. Get `pytest`, `ruff` and `mypy` green locally.
5. Alembic: configure against `Base.metadata` with no revisions. Check `alembic current` and `alembic upgrade head` work against a local Postgres and do nothing.
6. `api/Dockerfile`, `docker-compose.yml`, `.env.example`, `.gitignore` edits. Check `docker compose up` and `curl localhost:8000/api/healthz`.
7. `frontend/`: scaffold Vite, then Tailwind and tokens, then shadcn, then Router and Query with the one route, then the Vitest test. Check lint, typecheck, test and build.
8. `ci.yml`, then `secret-scan.yml` with gitleaks 8.30.1. Run gitleaks locally first so the first CI run is not a surprise.
9. README run instructions. Open the PR and confirm every check goes green.

## Risks

- **Gitleaks pin.** Version is 8.30.1 (confirmed by you). At step 7 I will fetch that release's published checksum file and pin the checksum alongside the version. If the release or checksum can't be retrieved, I stop and ask rather than substitute another version.
- **`readyz` is partial.** The spec (§11) says `readyz` checks DB and SMTP and is reachable only with the origin-verify header. Neither SMTP nor origin verification exists yet, so this scaffold checks the DB only and is open. That is fine locally, but the endpoint must not be deployed until the origin check lands. I'll note that in `AGENTS.md` and a code comment.
- **Spec is internally inconsistent on the path.** §9.3 says `/api/healthz`, while the §11 table lists `/healthz` (relative to the API base). I follow §9.3 and the §17.3 smoke test, so the paths are `/api/healthz` and `/api/readyz`, outside `/v1`.
- **Doc edits are limited to what you asked.** Only the Vite change and the intent filename. `proposed-stack.md` still has other differences from the spec (for example its "Roles" note says any officer can be an admin, which D-7 reversed). I'll leave those and mention them in the PR.
- **Full-history scan.** `fetch-depth: 0` plus `--redact` scans every past commit. The existing history is docs only, so a finding is unlikely. If one appears, it points to a real problem to handle, not a config to loosen.
- **`.env.example` false positives.** Placeholder values can trip gitleaks. Use obviously fake, low-entropy values first. Add a narrow allowlist only if needed.
- **Compose is thinner than the spec.** §17.1 lists MinIO, Mailpit and the frontend in compose. Only API and Postgres are in scope here, so those come with the features that need them. The frontend runs through `npm run dev`.
- **Dependency drift.** Vite, Tailwind, shadcn and TanStack Router change quickly. Pin versions in lockfiles and record the choices in `AGENTS.md`. Confirm the shadcn init supports Tailwind v4 before committing to it. shadcn init may add files I did not plan for; I will review the diff before committing.
- **Tokens vs. scope.** Adding design tokens and Inter goes slightly past "Tailwind, shadcn/ui", but the spec forbids shipping shadcn defaults. Kept minimal: tokens and one Button only.
- **Docker bind-mount and non-root user** can cause file-permission problems on Linux. Test on this machine.

## Proof

Each item is a command I run and report the output of.

1. `cd api && uv sync --frozen && uv run pytest` passes (`/api/healthz` returns 200 and `{"status":"ok"}` without a DB; `/api/readyz` returns 200 with the DB and 503 without). `ruff check`, `ruff format --check` and `mypy app` are clean.
2. `cd api && alembic upgrade head` against compose Postgres exits 0 with no revisions. `psql \dt` shows only `alembic_version` or nothing, i.e. no application tables.
3. `docker compose up --build -d`, then `curl -fsS localhost:8000/api/healthz` and `curl -fsS localhost:8000/api/readyz` succeed and both services show healthy in `docker compose ps`. `docker compose down -v` leaves nothing behind.
4. `cd frontend && npm ci && npm run lint && npm run typecheck && npm test && npm run build` all pass. `npm run dev` serves the placeholder route, with the dark theme and Inter visible.
5. `gitleaks git --redact` locally exits 0 on full history. As a negative check, a throwaway branch with a fake key committed makes the CI job fail, and the log shows the secret redacted. Then that branch is deleted.
6. The PR shows `api`, `frontend` and secret-scan checks all green on GitHub Actions.
7. `git status` shows no `.env`, `node_modules` or `dist` tracked, and `claude` loads `CLAUDE.md` with both imports resolving (`@AGENTS.md`, `@docs/design.md`).
8. `grep -rn` over the diff confirms no files outside the listed scope: no tables, Cognito, Terraform or FullCalendar.
