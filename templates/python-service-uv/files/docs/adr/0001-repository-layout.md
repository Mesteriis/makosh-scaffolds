# 0001. Repository layout

- Status: Accepted
- Date: {{year}}
- Deciders: the project's maintainers
- Supersedes: —
- Superseded by: —

## Context

{{#variant=plain}}
The project is one service. Its code, its tests and its tool files should be found in one place, apart from the
files about the repository, so that a second application can join it later without moving the first one.
{{/variant}}
{{#variant=fastapi}}
The project is one HTTP API. Its code, its tests and its tool files should be found in one place, apart from the
files about the repository, and the contract clients rely on should be kept as a file next to it, not only produced by
the running code.
{{/variant}}
{{#variant=aiogram}}
The project is one bot. Its code, its tests and its tool files should be found in one place, apart from the files
about the repository, so that a second application can join it later without moving the first one.
{{/variant}}

## Decision

{{#variant=plain}}
- The application lives in `src/service/`, with its `pyproject.toml`, `uv.lock`, `Makefile` and `tests/` next to it.
  Its root is flat: `main.py` starts it, `core/` holds the settings and what the parts share, `runtime/` the
  long-running work; the import roots are `core` and `runtime`.
{{/variant}}
{{#variant=fastapi}}
- The application lives in `src/api/`, with its `pyproject.toml`, `uv.lock`, `Makefile` and `tests/` next to it. Its
  root is flat: `main.py` serves it, `core/` holds the settings and what the parts share, `api/` the application and
  its routes; the import roots are `core` and `api`.
- `specs/openapi/` keeps the OpenAPI document. A test fails when it and the application differ; `make openapi`
  writes it again.
{{/variant}}
{{#variant=aiogram}}
- The application lives in `src/bot/`, with its `pyproject.toml`, `uv.lock`, `Makefile` and `tests/` next to it. Its
  root is flat: `main.py` runs it, `core/` holds the settings and what the parts share, `runtime/` its handlers; the
  import roots are `core` and `runtime`.
{{/variant}}
- The root holds the files about the repository (README, licence, changelog, agent instructions, editor and Git
  settings, pre-commit, CI) and the root `Makefile`, which runs the application's targets in its folder.
- `docs/adr/` keeps the decisions, `specs/` the contracts, `scripts/` the repository's own scripts, `docker/` the
  image and `compose.yaml`.
- `scripts/check_repo_structure.py` checks this layout over the files Git tracks or would add; `make check` runs it,
  so CI fails on a file outside it.

## Consequences

- A file outside the layout fails `make check` until it is moved, or until a new record changes the layout and the
  check with it.
- Commands run at the root; the root `Makefile` passes them on to the application's folder.
- The image is built from the root with `docker/Dockerfile` and holds the application's folder only.

## Alternatives considered

- The package under `src/<package>/` with `pyproject.toml` at the root: the application and the repository's files
  mix at the root, and a second application has nowhere to go.
- A layout without a check: it drifts with the first file put where it was quickest.
