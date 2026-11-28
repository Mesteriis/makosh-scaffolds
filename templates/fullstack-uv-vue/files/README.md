# {{name}}

{{description}}

## Layout

- `src/backend/` — the API: FastAPI on uv, a flat service root ([0002](docs/adr/0002-backend-service-root.md)):
  - `api/` — the root router and `/api/v1`;
  - `apps/<context>/` — bounded contexts, each with `api/`, `application/`, `contracts/`, `domain/` and
    `infrastructure/`; the first one, `system`, answers `GET /api/v1/system/health`;
  - `core/` — settings and the application's bootstrap; `runtime/` — workers, once there are some;
  - `tests/` — pytest, with the import direction of [0003](docs/adr/0003-backend-dependency-direction.md) checked.
- `src/frontend/` — the web UI: Vue 3, Vite and TypeScript with the Feature-Sliced Design layers right in it
  ([0004](docs/adr/0004-frontend-layers.md)); its `system` entity reads the backend's health. ESLint checks the
  layers' direction, the layout check that a slice is used only through its `index.ts`; what a slice exports is left
  to review.
- `specs/openapi/` — the API's OpenAPI document, the contract both sides are checked against
  ([0005](docs/adr/0005-http-contract.md)).
- `docs/adr/` — architecture decisions; [the first one](docs/adr/0001-repository-layout.md) is this layout.
- `scripts/check_repo_structure.py` — checks the layout; `make check` runs it.
{{#docker}}
- `docker/` — the backend's image, the frontend's (built by Node.js, served by nginx, `/api/` passed to the backend)
  and `compose.yaml`.
{{/docker}}

## Development

Needs [uv](https://docs.astral.sh/uv/) and Node.js 22.12 or newer (the template is checked with 24). Run the commands
at the root.

- `make bootstrap` — creates the backend's environment and `src/backend/uv.lock`, and installs the frontend's
  dependencies with `src/frontend/package-lock.json`; commit both lock files.
- `make check` — the layout, the backend's Ruff, mypy and pytest, then the frontend's ESLint, vue-tsc, Vitest and build
  (`WEB=0` leaves the frontend out); CI runs the same target.
- `make dev-backend` and `make dev-frontend` — the API on http://127.0.0.1:8000 and the UI on http://127.0.0.1:5173,
  which passes `/api` to it; settings are listed in `.env.example`.
- `make openapi` — writes the OpenAPI document to `specs/openapi/` after the API changed.
{{#docker}}
- `docker compose -f docker/compose.yaml up --build` — both in containers, the UI on http://127.0.0.1:8080 (after
  `make bootstrap`: the images install from the lock files).
{{/docker}}
