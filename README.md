# flying-club-booking
Site to book airplanes initially created as a hobby project

## Run it locally

Prerequisites: Docker, [uv](https://docs.astral.sh/uv/), and Node (the
version in `.nvmrc`). Python is pinned in `.python-version`; uv installs it.

```sh
cp .env.example .env            # placeholder values; edit if you like
docker compose up --build       # API on :8000 and Postgres 17
curl localhost:8000/api/healthz # liveness
curl localhost:8000/api/readyz  # readiness (checks the database)

cd frontend && npm ci && npm run dev   # http://localhost:5173, proxies /api
```

Checks (the same ones CI runs):

```sh
# API: needs a Postgres, e.g. `docker compose up -d db`, and the .env values
set -a; . ./.env; set +a
cd api && uv sync --frozen && uv run ruff check . && uv run ruff format --check . \
  && uv run mypy && uv run pytest

# Frontend
cd frontend && npm ci && npm run lint && npm run typecheck && npm test && npm run build

# Secrets, across full git history
gitleaks git --redact
```

See `AGENTS.md` for repo conventions, `specs/` for requirements and `plans/`
for how the work is being built.



