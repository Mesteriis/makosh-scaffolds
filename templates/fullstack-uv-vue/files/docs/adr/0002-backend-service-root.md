# 0002. The backend's flat service root and bounded contexts

- Status: Accepted
- Date: {{year}}
- Deciders: the project's maintainers
- Supersedes: —
- Superseded by: —

## Context

Without a decision of its own, a backend's code turns into a mix of api/, domain/ and infrastructure/ folders with no
top-level model, behind a package wrapper that adds nothing.

## Decision

{{#http}}
`src/backend/` is the service root and the root of its manifests, tests and tools. Its imports start with `api.*`,
`apps.*`, `core.*` and `runtime.*`:
{{/http}}
{{^http}}
`src/backend/` is the service root and the root of its manifests, tests and tools. Its imports start with `apps.*`,
`core.*` and `runtime.*` (and `api.*` once there is an HTTP API):
{{/http}}

```text
src/backend/
{{#http}}
  api/        HTTP versioning and the root router; no context's request or response models
{{/http}}
  apps/       bounded contexts
{{#http}}
  core/       the minimal shared kernel: settings, the application's bootstrap
{{/http}}
{{^http}}
  core/       the minimal shared kernel: settings
{{/http}}
{{#db}}
  core/db/    the database: its settings, engine and sessions, unit of work, base of the tables (0006)
{{/db}}
{{#contract}}
  core/errors/ the API's errors: their definitions, the ApiError answers, the OpenAPI document's codes (0009)
{{/contract}}
{{#jobs}}
  core/jobs/  the background jobs: their settings, Redis and the broker, one per process (0007)
{{/jobs}}
{{#telemetry}}
{{^sentry}}
  core/observability/ logs, request ids, traces and metrics, set up once per entry point (0008)
{{/sentry}}
{{#sentry}}
  core/observability/ logs, request ids, traces, metrics and error reports, set up once per entry point (0008)
{{/sentry}}
{{/telemetry}}
{{^runtimeEntry}}
  runtime/    workers, consumers, schedulers, once there are some
{{/runtimeEntry}}
{{#runtimeEntry}}
  runtime/    the entry points besides the HTTP API: workers, consumers such as a bot, the command line
{{/runtimeEntry}}
{{#db}}
  migrations/ the database's schema, one Alembic migration at a time (0006); alembic.ini beside it
{{/db}}
{{#http}}
  main.py
{{/http}}
  tests/      mirroring the packages
  pyproject.toml
```

Each context in `apps/<context>/` has the same layers: `api/` (transport and wiring), `application/` (use cases),
`contracts/` (its typed boundary models), `domain/` (rules and the ports it needs) and `infrastructure/` (adapters
{{#http}}
that implement the ports). The first context, `system`, answers `GET /api/v1/system/health`.
{{/http}}
{{^http}}
that implement the ports); `api/` comes with an HTTP API. The first context, `system`, holds the health use case the
entry points call.
{{/http}}

## Consequences

- Even a small module goes to its context and layer.
- Bounded contexts are the first layer of the backend, and the import checks of 0003 have a fixed shape to check.

## Alternatives considered

- `src/backend/src/<package>/`: a wrapper namespace with no boundary value.
- Technical layers only, with no bounded contexts: every feature spreads across the whole tree.
