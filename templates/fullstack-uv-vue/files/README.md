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
{{^jobs}}
    - `worker.py` — the background worker: the health use case every `WORKER_INTERVAL` seconds, stopped by SIGTERM;
{{/jobs}}
{{#jobs}}
    - `worker.py` — the background worker: runs the jobs queued in Redis (taskiq), stopped by SIGTERM;
    - `scheduler.py` — sends each job on its schedule, `report_health` every `WORKER_INTERVAL` seconds; one only;
    - `jobs.py` — the jobs themselves: `report_health`, the health as the worker finds it;
{{/jobs}}
{{/worker}}
{{#bot}}
{{^jobs}}
    - `bot/` — the Telegram bot on aiogram, `/start` and `/health`; its token only it needs, in `bot/settings.py`;
{{/jobs}}
{{#jobs}}
    - `bot/` — the Telegram bot on aiogram, `/start`, `/health` and `/report`, which queues the health report; its
      token only it needs, in `bot/settings.py`;
{{/jobs}}
{{/bot}}
{{#cli}}
{{^jobs}}
    - `cli.py` — the command line: `version` and `health`;
{{/jobs}}
{{#jobs}}
    - `cli.py` — the command line: `version`, `health`, `jobs report [--wait]` and `jobs result <task id>`;
{{/jobs}}
{{/cli}}
{{/runtimeEntry}}
{{#db}}
  - `core/db/` — the database ([0006](docs/adr/0006-data-postgresql-sqlalchemy-alembic.md)): its settings, engine and
    unit of work; `apps/notes/` — the example context with data; `migrations/` and `alembic.ini` — the schema's
    Alembic migrations;
{{/db}}
{{#jobs}}
  - `core/jobs/` — the background jobs ([0007](docs/adr/0007-background-jobs-taskiq-redis.md)): their settings, Redis
    and taskiq's broker, one per process;
{{/jobs}}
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
{{#jobs}}

## Background jobs

The worker runs jobs that the scheduler, the API, the bot and the command line queue in Redis with taskiq
([0007](docs/adr/0007-background-jobs-taskiq-redis.md)); the example job, `report_health`, reports the health
{{#db}}
and the notes' count
{{/db}}
every `WORKER_INTERVAL` seconds and on demand.

- Delivery is at least once: jobs go through Redis Streams with a consumer group, and taskiq acknowledges a job after
  it has run and its result is saved. A job whose worker was killed, or stopped before the job ended, stays
  unacknowledged; once it has been idle 10 minutes, another worker runs it again, on the next message that worker
  reads (the scheduler queues one every `WORKER_INTERVAL` seconds). Without the scheduler, a left job waits for the
  next job to be queued. A job may so run twice: keep jobs idempotent.
- A failing job runs at most 3 times in all, and stops after its time limit (30 s for `report_health`).
- A result stays in Redis for `JOBS_RESULT_TTL` seconds (3600). After that, `jobs result <task id>` and
  `GET /api/v1/system/report/<task id>` say there is none: not finished, expired or unknown, which taskiq cannot tell
  apart.
- Without Redis, queueing gives up within 3 s: the API answers 503 and the bot that it could not, the reason in their
  log; the command line says why. The worker and the scheduler wait for Redis 30 s when they start, then stop with the
  reason (code 1); in compose they start again.
- SIGTERM: the worker takes no more jobs and waits for the running ones `JOBS_SHUTDOWN_GRACE` seconds (8); a job still
  running is left unacknowledged, for another worker. The scheduler stops at once.
- One scheduler only: a second one sends every scheduled job twice. Workers scale.
{{#docker}}
- Redis asks for no password unless `REDIS_PASSWORD` is set where compose reads it: in the shell's environment,
{{#db}}
  or in `.env` at the root through `make up`, like `DB_PASSWORD`.
{{/db}}
{{^db}}
  or in a file passed with `docker compose --env-file .env -f docker/compose.yaml up`.
{{/db}}
{{/docker}}
{{/jobs}}
{{#telemetry}}

## Observability

Logs, request ids, traces and metrics ([0008](docs/adr/0008-observability.md)); the settings are in `.env.example`.

{{^jobs}}
- Logs are JSON lines on stderr with the `request_id`; `LOG_FORMAT=console` makes them readable at a terminal.
{{/jobs}}
{{#jobs}}
- Logs are JSON lines on stderr with the `request_id`, and a job's lines with the request id that queued it and the
  job's `task_id`; `LOG_FORMAT=console` makes them readable at a terminal.
{{/jobs}}
  Passwords, tokens and DSNs in them are masked.
- Traces go to an OpenTelemetry collector only when `OTEL_EXPORTER_OTLP_ENDPOINT` is set, for example
  `http://127.0.0.1:4318` for a local one; without it nothing is sent, and the log lines carry no `trace_id`.
{{#http}}
- `GET /metrics` gives the API's Prometheus metrics: requests by route, method and status class, their durations and
  the process's metrics. It is outside `/api` and outside the OpenAPI document.
{{#frontend}}
  nginx does not pass it, so it is not seen on port 8080; a collector in the stack reads `backend:8000/metrics`.
{{/frontend}}
  With uvicorn's `--workers N`, prometheus-client needs `PROMETHEUS_MULTIPROC_DIR`.
{{/http}}
{{#jobs}}
- The worker serves its jobs' metrics on `WORKER_METRICS_PORT`, when it is set.
{{/jobs}}
{{#sentry}}
- Errors go to Sentry when `SENTRY_DSN` is set, without users, cookies, headers, bodies or local variables. The DSN
  is a secret: put it in `.env`, never in a committed file.
- Run by an AI coding agent, sentry-sdk 3 writes a hint to stderr, not JSON (`[sentry] Sentry will get errors…`);
  `SENTRY_AGENT_HINTS=0` hides it, and CI and ordinary shells never get it.
{{#http}}
- After SIGTERM the API exits with the signal's status (143 in a container), as uvicorn raises the signal again once
  it has stopped cleanly; the telemetry is sent before that.
{{/http}}
{{#frontend}}
- The frontend reports to Sentry when `VITE_SENTRY_DSN` is set at build time. That DSN is public, as it is built into
  the bundle: set it in CI or the build's environment, not in the repository.
{{/frontend}}
{{/sentry}}
{{#docker}}
- In compose the services read these settings from `.env` at the root, the shell's environment alone does not reach
  them; each service names itself in traces (`OTEL_SERVICE_NAME`).
{{/docker}}
{{/telemetry}}
{{#contract}}

## API errors and client

Every error of the API's routes answers one JSON body, `ApiError` ([0009](docs/adr/0009-api-errors.md)):
`code` (one of the OpenAPI document's `ErrorCode`), a fixed `message`, `retryable`, and `request_id` when there is one.
The reason (an address, an exception) goes to the log, never to the client. An unknown path and a wrong method keep
Starlette's 404 and 405 with `{"detail": …}`.

- A new error: a definition in the context's `contracts/errors.py`, an `AppError` that carries it, and the route's
  `responses=errors(...)`.
- Each operation's `operationId` is its route function's name; two routes of one name fail `make check`.
{{#frontend}}
- The frontend's client is generated from `specs/openapi/` into `src/frontend/shared/api/generated/` and committed.
  After a change of the API: `make openapi`, then `make api`; `make check` fails when either is missing.
{{/frontend}}
{{/contract}}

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
{{^jobs}}
- `make dev-worker` — the worker; Ctrl+C or SIGTERM stops it.
{{/jobs}}
{{#jobs}}
- `make dev-worker` and `make dev-scheduler` — the worker and the scheduler, on Redis at `127.0.0.1:6379` unless the
  `REDIS_*` settings say otherwise; Ctrl+C or SIGTERM stops each. Run one scheduler only.
{{/jobs}}
{{/worker}}
{{#bot}}
- `make dev-bot` — the bot by long polling; it needs `BOT_TOKEN` (from @BotFather) in the environment and stops at
  once without it. In compose it comes from `.env`; without it the `bot` service stops and the rest run on.
{{/bot}}
{{#cli}}
{{^jobs}}
- `make cli ARGS=health` — the command line (`version`, `health`).
{{/jobs}}
{{#jobs}}
- `make cli ARGS=health` — the command line (`version`, `health`, `jobs report --wait`, `jobs result <task id>`).
{{/jobs}}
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
{{^jobs}}
- `make check-integration` — the migrations, the repositories and the health against PostgreSQL in a container
  (needs Docker); `make check` runs without a database.
{{/jobs}}
{{#jobs}}
- `make check-integration` — the migrations, the repositories, the jobs and the health against PostgreSQL and Redis
  in containers (needs Docker); `make check` runs without either.
{{/jobs}}
{{/db}}
{{^db}}
{{#jobs}}
- `make check-integration` — the jobs through Redis Streams and the health against Redis in a container (needs
  Docker); `make check` runs the jobs in the test's own process instead.
{{/jobs}}
{{/db}}
{{#integration}}
  It runs with `TESTCONTAINERS_RYUK_DISABLED=true`, so a test run killed midway leaves its container behind:
  `docker ps -a --filter label=org.testcontainers.lang=python` lists it, `docker rm -f <id>` removes it.
{{/integration}}
{{^db}}
{{#docker}}
{{#frontend}}
{{^processes}}
- `docker compose -f docker/compose.yaml up --build` — both in containers, the UI on http://127.0.0.1:8080 (after
  `make bootstrap`: the images install from the lock files).
{{/processes}}
{{#processes}}
{{^jobs}}
- `docker compose -f docker/compose.yaml up --build` — the API, the UI and the project's other processes in
  containers, the UI on http://127.0.0.1:8080 (after `make bootstrap`: the images install from the lock files).
{{/jobs}}
{{#jobs}}
- `docker compose -f docker/compose.yaml up --build` — the API, the UI, Redis, the scheduler and the project's other
  processes in containers, the UI on http://127.0.0.1:8080 (after `make bootstrap`: the images install from the lock
  files).
{{/jobs}}
{{/processes}}
{{/frontend}}
{{^frontend}}
{{#services}}
{{^jobs}}
- `docker compose -f docker/compose.yaml up --build` — the project's processes in containers (after `make bootstrap`:
  the image installs from the lock file).
{{/jobs}}
{{#jobs}}
- `docker compose -f docker/compose.yaml up --build` — Redis, the scheduler and the project's processes in containers
  (after `make bootstrap`: the image installs from the lock file).
{{/jobs}}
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
{{^jobs}}
- `make up` — the stack in containers: PostgreSQL, the migrations once, then the project's processes (after
  `make bootstrap`: the images install from the lock files). Put `DB_PASSWORD` in `.env` at the root first: compose
  reads it from there only through `make up`. `make up` fails when the migrations do. `make down` stops the stack and
  keeps the database's volume.
{{/jobs}}
{{#jobs}}
- `make up` — the stack in containers: PostgreSQL, Redis, the migrations once, then the project's processes and the
  scheduler (after `make bootstrap`: the images install from the lock files). Put `DB_PASSWORD` in `.env` at the root
  first: compose reads it from there only through `make up`. `make up` fails when the migrations do. `make down` stops
  the stack and keeps the volumes.
{{/jobs}}
{{#frontend}}
  The UI is on http://127.0.0.1:8080.
{{/frontend}}
{{/docker}}
{{/db}}
{{#docker}}
{{#stack}}
- Compose names the project `{{composeName}}` (`name:` in `docker/compose.yaml`: the project's name as Compose takes
  one), so two projects side by side keep their own containers, volumes and networks. Names that differ only in case
  or punctuation, such as `My.App` and `my-app`, give one Compose project.
{{/stack}}
{{/docker}}
