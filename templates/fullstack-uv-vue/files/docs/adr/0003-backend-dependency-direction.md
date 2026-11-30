# 0003. The backend's dependency direction

- Status: Accepted
- Date: {{year}}
- Deciders: the project's maintainers
- Supersedes: —
- Superseded by: —

## Context

A good layout blurs when nothing enforces the direction of imports: api starts holding rules, the domain imports the
framework, one context reaches into another's internals.

## Decision

{{#http}}
- Top level: `api` may import `apps` and `core`; `runtime` may import `apps` and `core`; `apps` may import
  `core`; `core` imports none of them, except the bootstrap (`core.app`), which mounts the root router.
{{/http}}
{{^http}}
- Top level: `api` may import `apps` and `core`; `runtime` may import `apps` and `core`; `apps` may import
  `core`; `core` imports none of them (with an HTTP API its bootstrap, `core.app`, would mount the root router).
{{/http}}
- Inside a context: `api` → `application`, `contracts`, `infrastructure` (to wire the adapters); `application` →
  `domain`, `contracts`; `infrastructure` → `domain`, `contracts`; `domain` → `contracts`; `contracts` imports
  nothing of the context.
- A context imports another only through its `contracts`.
{{#db}}
- SQLAlchemy and Alembic are imported only by `core.db`, a context's `infrastructure` and `migrations/` (0006).
{{/db}}
{{#jobs}}
- taskiq, taskiq-redis and redis are imported only by `core.jobs`, a context's `infrastructure` and `runtime`, which
  runs the jobs (0007). A job that joins contexts lives in `runtime`; the contexts queue it by its name.
{{/jobs}}
{{#telemetry}}
- structlog, OpenTelemetry, prometheus-client and the other telemetry libraries are imported only by
  `core.observability` (0008); the rest of the code logs through the standard `logging` and asks
  `core.observability` for the rest.
{{/telemetry}}
{{#contract}}
- An error the API answers is an `AppError` of `core.errors`; a context declares its codes in its
  `contracts/errors.py` and raises them from any layer, never an HTTP exception (0009).
{{/contract}}
- `tests/architecture/test_import_boundaries.py` reads the imports of every module and fails on one that breaks this;
  it is part of `make check`.

## Consequences

- A forbidden import fails the tests at once, with the module, the import and the rule.
- Wiring stays in the context's api layer; a wider dependency container would be a new decision.

## Alternatives considered

- import-linter or a similar tool: one more dependency for rules a short test states as plainly.
- Review only: the direction drifts with the first import made in a hurry.
