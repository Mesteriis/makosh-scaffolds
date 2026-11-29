# {{name}}

{{description}}

## Layout

{{#http}}
- `src/backend/` — the API: FastAPI on uv, a flat service root ([0002](docs/adr/0002-backend-service-root.md)):
  - `api/` — the root router and `/api/v1`;
  - `apps/<context>/` — bounded contexts, each with `api/`, `application/`, `contracts/`, `domain/` and
    `infrastructure/`; the first one, `system`, answers `GET /api/v1/system/health`;
{{/http}}
{{^http}}
- `src/backend/` — the application on uv, a flat service root ([0002](docs/adr/0002-backend-service-root.md)):
  - `apps/<context>/` — bounded contexts, each with `application/`, `contracts/`, `domain/` and `infrastructure/`
    (and `api/` once there is an HTTP API); the first one, `system`, holds the health use case;
{{/http}}
{{^runtimeEntry}}
{{#http}}
  - `core/` — settings and the application's bootstrap; `runtime/` — workers, once there are some;
{{/http}}
{{^http}}
  - `core/` — settings; `runtime/` — the entry points, once there are some;
{{/http}}
{{/runtimeEntry}}
{{#runtimeEntry}}
  - `core/` — settings, and with the API its bootstrap; `runtime/` — the entry points besides the HTTP API, each
    calling the contexts' application layer:
{{#worker}}
    - `worker.py` — the background worker: the health use case every `WORKER_INTERVAL` seconds, stopped by SIGTERM;
{{/worker}}
{{#bot}}
    - `bot/` — the Telegram bot on aiogram, `/start` and `/health`; its token only it needs, in `bot/settings.py`;
{{/bot}}
{{#cli}}
    - `cli.py` — the command line: `version` and `health`;
{{/cli}}
{{/runtimeEntry}}
{{#db}}
  - `core/db/` — the database ([0006](docs/adr/0006-data-postgresql-sqlalchemy-alembic.md)): its settings, engine and
    unit of work; `apps/notes/` — the example context with data; `migrations/` and `alembic.ini` — the schema's
    Alembic migrations;
{{/db}}
  - `tests/` — pytest, with the import direction of [0003](docs/adr/0003-backend-dependency-direction.md) checked.
{{#frontend}}
- `src/frontend/` — the web UI: Vue 3, Vite and TypeScript with the Feature-Sliced Design layers right in it
  ([0004](docs/adr/0004-frontend-layers.md)); its `system` entity reads the backend's health. ESLint checks the
  layers' direction, the layout check that a slice is used only through its `index.ts`; what a slice exports is left
  to review.
{{/frontend}}
{{#http}}
{{#frontend}}
- `specs/openapi/` — the API's OpenAPI document, the contract both sides are checked against
  ([0005](docs/adr/0005-http-contract.md)).
{{/frontend}}
{{^frontend}}
- `specs/openapi/` — the API's OpenAPI document, the contract the backend is checked against
  ([0005](docs/adr/0005-http-contract.md)).
{{/frontend}}
{{/http}}
{{^http}}
- `specs/` — the contracts of the project's interfaces, once it has one to keep there.
{{/http}}
- `docs/adr/` — architecture decisions; [the first one](docs/adr/0001-repository-layout.md) is this layout.
- `scripts/check_repo_structure.py` — checks the layout; `make check` runs it.
{{#docker}}
{{#frontend}}
- `docker/` — the backend's image, the frontend's (built by Node.js, served by nginx, `/api/` passed to the backend)
  and `compose.yaml`.
{{/frontend}}
{{^frontend}}
{{#services}}
- `docker/` — the backend's image and `compose.yaml`, which runs it for each of the project's processes.
{{/services}}
{{^services}}
{{#entry}}
{{^db}}
- `docker/` — the backend's image, for the command line through `docker run`.
{{/db}}
{{#db}}
- `docker/` — the backend's image and `compose.yaml` with PostgreSQL and the migrations; with the stack up
  (`make up`), the command line runs on its network: `docker compose -f docker/compose.yaml run --rm migrate python
  -m runtime.cli health`.
{{/db}}
{{/entry}}
{{^entry}}
{{#db}}
- `docker/` — `compose.yaml` with PostgreSQL and the migrations, and the backend's image they run on.
{{/db}}
{{/entry}}
{{/services}}
{{/frontend}}
{{/docker}}

## Development

{{#frontend}}
Needs [uv](https://docs.astral.sh/uv/) and Node.js 22.12 or newer (the template is checked with 24). Run the commands
at the root.

- `make bootstrap` — creates the backend's environment and `src/backend/uv.lock`, and installs the frontend's
  dependencies with `src/frontend/package-lock.json`; commit both lock files.
- `make check` — the layout, the backend's Ruff, mypy and pytest, then the frontend's ESLint, vue-tsc, Vitest and build
  (`WEB=0` leaves the frontend out); CI runs the same target.
- `make dev-backend` and `make dev-frontend` — the API on http://127.0.0.1:8000 and the UI on http://127.0.0.1:5173,
  which passes `/api` to it; settings are listed in `.env.example`.
{{/frontend}}
{{^frontend}}
Needs [uv](https://docs.astral.sh/uv/). Run the commands at the root; settings are listed in `.env.example`.

- `make bootstrap` — creates the backend's environment and `src/backend/uv.lock`; commit the lock file.
- `make check` — the layout, the backend's Ruff, mypy and pytest; CI runs the same target.
{{#http}}
- `make dev-backend` — the API on http://127.0.0.1:8000.
{{/http}}
{{/frontend}}
{{#worker}}
- `make dev-worker` — the worker; Ctrl+C or SIGTERM stops it.
{{/worker}}
{{#bot}}
- `make dev-bot` — the bot by long polling; it needs `BOT_TOKEN` (from @BotFather) in the environment and stops at
  once without it. In compose it comes from `.env`; without it the `bot` service stops and the rest run on.
{{/bot}}
{{#cli}}
- `make cli ARGS=health` — the command line (`version`, `health`).
{{/cli}}
{{^entry}}
- The project has no entry point yet: an HTTP API in `api/` or one in `runtime/` calls the contexts' application
  layer ([0002](docs/adr/0002-backend-service-root.md)).
{{/entry}}
{{#http}}
- `make openapi` — writes the OpenAPI document to `specs/openapi/` after the API changed.
{{/http}}
{{#db}}
- `make migrate` — the database's schema to the latest migration; `make migration MESSAGE="what changed"` drafts one
  from the tables' changes, to be read before committing. Both use the `DB_*` settings of the environment.
- `make check-integration` — the migrations, the repositories and the health against PostgreSQL in a container
  (needs Docker); `make check` runs without a database.
{{/db}}
{{^db}}
{{#docker}}
{{#frontend}}
{{^processes}}
- `docker compose -f docker/compose.yaml up --build` — both in containers, the UI on http://127.0.0.1:8080 (after
  `make bootstrap`: the images install from the lock files).
{{/processes}}
{{#processes}}
- `docker compose -f docker/compose.yaml up --build` — the API, the UI and the project's other processes in
  containers, the UI on http://127.0.0.1:8080 (after `make bootstrap`: the images install from the lock files).
{{/processes}}
{{/frontend}}
{{^frontend}}
{{#services}}
- `docker compose -f docker/compose.yaml up --build` — the project's processes in containers (after `make bootstrap`:
  the image installs from the lock file).
{{/services}}
{{^services}}
{{#entry}}
- `docker build -f docker/backend.Dockerfile -t <image> .` and `docker run --rm <image> python -m runtime.cli health`
  (after `make bootstrap`: the image installs from the lock file).
{{/entry}}
{{^entry}}
- Docker files come with the first entry point: there is nothing to run in a container yet.
{{/entry}}
{{/services}}
{{/frontend}}
{{/docker}}
{{/db}}
{{#db}}
{{#docker}}
- `make up` — the stack in containers: PostgreSQL, the migrations once, then the project's processes (after
  `make bootstrap`: the images install from the lock files). Put `DB_PASSWORD` in `.env` at the root first: compose
  reads it from there only through `make up`. `make down` stops the stack and keeps the database's volume.
{{#frontend}}
  The UI is on http://127.0.0.1:8080.
{{/frontend}}
{{/docker}}
{{/db}}
