# 0001. Repository layout

- Status: Accepted
- Date: {{year}}
- Deciders: the project's maintainers
- Supersedes: —
- Superseded by: —

## Context

The project is one Django site. Its code, its tests and its tool files should be found in one place, apart from the
files about the repository, so that a second application (a frontend, a worker of its own) can join it later without
moving the first one.

## Decision

- The site lives in `src/web/`, with its `pyproject.toml`, lock file, `Makefile`, `manage.py` and `tests/` next to it.
  `config/` is the Django project package (settings, URLs, WSGI and ASGI); its name is fixed, so settings modules
  read the same in every project made from this template. `core/` is the first app and holds what the site shares;
  further apps go to `apps/<name>/`.
- The root holds the files about the repository (README, licence, changelog, agent instructions, editor and Git
  settings, pre-commit, CI) and the root `Makefile`, which runs the site's targets in its folder.
- `docs/adr/` keeps the decisions, `specs/` the contracts, `scripts/` the repository's own scripts, `docker/` the
  image and `compose.yaml`. Migrations stay in each app's `migrations/`, where Django looks for them.
- `scripts/check_repo_structure.py` checks this layout over the files Git tracks or would add; `make check` runs it,
  so CI fails on a file outside it.

## Consequences

- A file outside the layout fails `make check` until it is moved, or until a new record changes the layout and the
  check with it.
- Commands run at the root; the root `Makefile` passes them on to `src/web/`.
- The image is built from the root with `docker/Dockerfile` and holds `src/web/` only.

## Alternatives considered

- `manage.py`, the project package and the apps at the repository root, as `django-admin startproject` makes them:
  the site and the repository's files mix at the root, and a second application has nowhere to go.
- A project package named after the project: every settings path then differs between projects for no gain.
- A layout without a check: it drifts with the first file put where it was quickest.
