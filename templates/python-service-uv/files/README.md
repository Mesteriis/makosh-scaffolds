# {{name}}

{{description}}

## Layout

{{#variant=plain}}
- `src/service/` — the service: `main.py` starts it, `core/` holds the settings, `runtime/` the long-running work,
  `tests/` its tests; its `pyproject.toml`, `uv.lock` and `Makefile` sit next to it.
{{/variant}}
{{#variant=fastapi}}
- `src/api/` — the HTTP API: `main.py` serves it, `core/` holds the settings, `api/` the application and its routes,
  `tests/` its tests; its `pyproject.toml`, `uv.lock` and `Makefile` sit next to it.
- `specs/openapi/` — the API's OpenAPI document, the contract clients read; a test keeps it equal to the application.
{{/variant}}
{{#variant=aiogram}}
- `src/bot/` — the bot: `main.py` runs it, `core/` holds the settings, `runtime/` its handlers, `tests/` its tests;
  its `pyproject.toml`, `uv.lock` and `Makefile` sit next to it.
{{/variant}}
- `docs/adr/` — architecture decisions; [the first one](docs/adr/0001-repository-layout.md) is this layout.
{{^variant=fastapi}}
- `specs/` — the contracts of the service's interfaces, once it has some.
{{/variant}}
- `scripts/check_repo_structure.py` — checks the layout; `make check` runs it.
{{#docker}}
- `docker/` — the image and `compose.yaml`.
{{/docker}}

## Development

Needs [uv](https://docs.astral.sh/uv/). Run the commands at the root.

- `make bootstrap` — creates the environment and `uv.lock`; commit `uv.lock`.
- `make check` — the layout, Ruff, mypy and pytest; CI runs the same target.
- `make fmt` — fixes formatting and imports.
{{#variant=plain}}
- `uv run --project src/service python src/service/main.py` — runs the service; settings are listed in `.env.example`.
{{/variant}}
{{#variant=fastapi}}
- `uv run --project src/api python src/api/main.py` — serves the API; `GET /health` answers `{"status": "ok"}`.
- `make openapi` — writes the OpenAPI document to `specs/openapi/` after the API changed.
{{/variant}}
{{#variant=aiogram}}
- `uv run --project src/bot python src/bot/main.py` — runs the bot by long polling; `BOT_TOKEN` comes from the
  environment (see `.env.example`).
- Tests talk to aiogram's in-memory fake Telegram (`aiogram[test]`, experimental in aiogram 3); nothing goes to the
  network.
{{/variant}}
{{#docker}}
- `docker compose -f docker/compose.yaml up --build` — runs it in a container (after `make bootstrap`: the image
  installs from `uv.lock`).
- Compose names the project `{{composeName}}` (`name:` in `docker/compose.yaml`: the project's name as Compose takes
  one), so two projects side by side keep their own containers, volumes and networks. Names that differ only in case
  or punctuation, such as `My.App` and `my-app`, give one Compose project.
{{/docker}}
