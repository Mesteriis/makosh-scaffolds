# 0001. Repository layout

- Status: Accepted
- Date: {{year}}
- Deciders: the project's maintainers
- Supersedes: —
- Superseded by: —

## Context

{{#frontend}}
The project is a backend and the web frontend that calls it. Each should be found in one place with its own tool files,
apart from the files about the repository, and the contract between them should sit between them, not inside one.
{{/frontend}}
{{^frontend}}
The project is a backend. Its code should be found in one place with its own tool files, apart from the files about
the repository, and its contracts should sit beside it, not inside it.
{{/frontend}}

## Decision

{{#frontend}}
- Code lives only in `src/`: the backend in `src/backend/`, the frontend in `src/frontend/`, each with its manifest,
  lock file, `Makefile` and tests next to it.
{{/frontend}}
{{^frontend}}
- Code lives only in `src/`: the backend in `src/backend/`, with its manifest, lock file, `Makefile` and tests next
  to it; a web frontend would get `src/frontend/`.
{{/frontend}}
{{#http}}
- `specs/` keeps the contracts (`specs/openapi/`), the source of truth of the HTTP API (0005).
{{/http}}
{{^http}}
- `specs/` keeps the contracts of the project's interfaces, once it has one.
{{/http}}
- `tests/` at the root holds only tests between the applications, in `contract/` and `e2e/`, once there are some.
- The root holds the files about the repository (README, licence, changelog, agent instructions, editor and Git
  settings, pre-commit, CI) and the root `Makefile`, which runs each application's targets in its folder.
- `docs/adr/` keeps the decisions, `scripts/` the repository's own scripts, `docker/` the images and `compose.yaml`.
{{#frontend}}
- `scripts/check_repo_structure.py` checks this layout, the backend's root (0002) and the frontend's layers (0004) over
  the files Git tracks or would add; `make check` runs it, so CI fails on a file outside them.
{{/frontend}}
{{^frontend}}
- `scripts/check_repo_structure.py` checks this layout and the backend's root (0002) over the files Git tracks or
  would add; `make check` runs it, so CI fails on a file outside them.
{{/frontend}}

## Consequences

- A file outside the layout fails `make check` until it is moved, or until a new record changes the layout and the
  check with it.
- Commands run at the root.

## Alternatives considered

{{#frontend}}
- The backend at the root and the frontend in a subfolder: the backend's files mix with the repository's, and the two
  applications are not equals.
{{/frontend}}
{{^frontend}}
- The backend at the root: its files mix with the repository's, and a second application has no place of its own.
{{/frontend}}
- A layout without a check: it drifts with the first file put where it was quickest.
