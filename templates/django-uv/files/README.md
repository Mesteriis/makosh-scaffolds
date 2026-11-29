# {{name}}

{{description}}

## Layout

- `src/web/` — the site: `manage.py`, `config/` (settings, URLs, WSGI and ASGI), the first app `core/`, further apps
  in `apps/`, and `tests/`; its `pyproject.toml`, lock file and `Makefile` sit next to it.
- `docs/adr/` — architecture decisions; [the first one](docs/adr/0001-repository-layout.md) is this layout.
- `specs/` — the contracts of the site's interfaces, once it has an API.
- `scripts/check_repo_structure.py` — checks the layout; `make check` runs it.
{{#docker}}
- `docker/` — the image and `compose.yaml`.
{{/docker}}

## Development

{{#tool=uv}}
Needs [uv](https://docs.astral.sh/uv/). Run the commands at the root.

- `make bootstrap` — creates the environment and `src/web/uv.lock`; commit it.
{{/tool}}
{{#tool=poetry}}
Needs [Poetry](https://python-poetry.org/) 2.5.2 or newer. Run the commands at the root.

- `make bootstrap` — creates the environment and `src/web/poetry.lock`; commit it.
{{/tool}}
- `make check` — the layout, Ruff, mypy with django-stubs, pytest-django and the migration check; CI runs the same
  target.
- `make run` — the development server with `DJANGO_DEBUG=1`; `/health/` answers `{"status": "ok"}`.
- `make deploy-check` — `manage.py check --deploy` with the production environment set.

Settings come from the environment, listed in `.env.example`.
{{#celery}}
Celery reads its `CELERY_` settings from Django's; `src/web/core/tasks.py` has a first task.
{{/celery}}
{{#docker}}
- `docker compose -f docker/compose.yaml up --build` — the site under gunicorn in a container (after
  `make bootstrap`: the image installs from the lock file).
- Compose names the project `{{composeName}}` (`name:` in `docker/compose.yaml`: the project's name as Compose takes
  one), so two projects side by side keep their own containers, volumes and networks. Names that differ only in case
  or punctuation, such as `My.App` and `my-app`, give one Compose project.
{{/docker}}
{{#celery}}
{{#docker}}
  With Celery, compose also runs a worker and Redis.
{{/docker}}
{{/celery}}
