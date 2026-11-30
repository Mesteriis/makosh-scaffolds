# Decisions in force

| Record | Decision | Governs |
|---|---|---|
| [0001](0001-repository-layout.md) | Repository layout | where the applications, contracts, decisions, scripts and container files live; `make check` checks it |
| [0002](0002-backend-service-root.md) | The backend's flat service root and bounded contexts | `src/backend/`: api, apps/<context>, core, runtime |
| [0003](0003-backend-dependency-direction.md) | The backend's dependency direction | which package and layer may import which; a test checks it |
{{#frontend}}
| [0004](0004-frontend-layers.md) | The frontend's Feature-Sliced Design layers | `src/frontend/`: app, pages, widgets, features, entities, shared; ESLint checks the direction |
{{/frontend}}
{{#http}}
{{#frontend}}
| [0005](0005-http-contract.md) | The HTTP contract kept in specs/ | the OpenAPI document both sides are checked against |
{{/frontend}}
{{^frontend}}
| [0005](0005-http-contract.md) | The HTTP contract kept in specs/ | the OpenAPI document the backend is checked against |
{{/frontend}}
{{/http}}
{{#db}}
| [0006](0006-data-postgresql-sqlalchemy-alembic.md) | Data: PostgreSQL, SQLAlchemy and Alembic | `core/db/`, the unit of work, migrations in `src/backend/migrations/`; only infrastructure imports SQLAlchemy |
{{/db}}
{{#jobs}}
| [0007](0007-background-jobs-taskiq-redis.md) | Background jobs: taskiq on Redis Streams | `core/jobs/`, `runtime/worker.py`, `runtime/scheduler.py`, `runtime/jobs.py`; delivery at least once, one scheduler |
{{/jobs}}
{{#telemetry}}
| [0008](0008-observability.md) | Observability: structured logs, request ids, traces and metrics | `core/observability/`, set up by each entry point; traces only with a collector; secrets masked |
{{/telemetry}}
{{#contract}}
{{#frontend}}
| [0009](0009-api-errors.md) | The API's errors and its generated client | `core/errors/`, `ApiError` for every error of the API's routes, the codes in the OpenAPI document; the frontend's client generated from it |
{{/frontend}}
{{^frontend}}
| [0009](0009-api-errors.md) | The API's errors | `core/errors/`, `ApiError` for every error of the API's routes, the codes in the OpenAPI document |
{{/frontend}}
{{/contract}}
