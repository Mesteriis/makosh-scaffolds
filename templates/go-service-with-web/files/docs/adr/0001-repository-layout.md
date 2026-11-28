# 0001. Repository layout

- Status: Accepted
- Date: {{year}}
- Deciders: the project's maintainers
- Supersedes: —
- Superseded by: —

## Context

{{#web}}
The project is a Go service and the web UI it serves. Each should be found in one place with its own tool files,
apart from the files about the repository, and checked by one command.
{{/web}}
{{^web}}
The project is one Go service. Its code and its tool files should be found in one place, apart from the files about
the repository, so that a web UI or a second service can join it later without moving the first one.
{{/web}}

## Decision

- The service lives in `src/service/`: its module (`go.mod`), `cmd/<command>/` for the entry point, `internal/` for
  its packages, its `Makefile` and `.golangci.yml`.
{{#web}}
- The web UI lives in `src/frontend/` with its `package.json` and configs; the service serves its built `dist/`.
{{/web}}
- The root holds the files about the repository (README, licence, changelog, agent instructions, editor and Git
  settings, CI) and the root `Makefile`, which runs the targets in each application's folder.
- `docs/adr/` keeps the decisions, `specs/` the contracts, `scripts/` the repository's own scripts, `docker/` the
  image and `compose.yaml`.
- `scripts/check-repo-structure.sh` (POSIX sh and Git, as the project has no Python) checks this layout over the
  files Git tracks or would add; `make check` runs it, so CI fails on a file outside it.

## Consequences

- A file outside the layout fails `make check` until it is moved, or until a new record changes the layout and the
  check with it.
- Commands run at the root; Go commands run in `src/service/`, where the module is.
- The image is built from the root with `docker/Dockerfile`.

## Alternatives considered

- `go.mod`, `cmd/` and `internal/` at the repository root, as Go projects often have them: the service and the
  repository's files mix at the root, and a web UI or a second service sits beside it as a special case.
- A layout without a check: it drifts with the first file put where it was quickest.
