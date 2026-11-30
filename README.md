# makosh-scaffolds

Project templates for Makosh Git, the Git plugin of BB. Makosh Git reads this repository and offers its templates in
the New project form; each project made from one is checked by `make check` from its first commit.

## Templates

| Template | What it makes |
|---|---|
| `python-service-uv` | One Python application on uv in `src/service`, `src/api` (FastAPI, OpenAPI document in `specs/`) or `src/bot` (aiogram) |
| `django-uv` | A Django site in `src/web/` on uv or Poetry, with Celery, Docker, pylint and bandit optional |
| `go-service-with-web` | A Go service in `src/service/` with an optional React UI in `src/frontend/` |
| `bb-plugin` | A BB plugin in TypeScript with core, adapters and ui layers |
| `vue-fsd-frontend` | A Vue 3 + Vite frontend in `src/frontend/` with the Feature-Sliced Design layers, their import direction checked by ESLint; OpenTelemetry request tracing and Sentry optional |
| `fullstack-uv-vue` | A Python backend on uv in `src/backend/` (flat service root, bounded contexts, import direction checked) with the entry points ticked: a FastAPI API with its OpenAPI contract in `specs/` and a Vue frontend in `src/frontend/` (both on by default), a background worker, a Telegram bot on aiogram, a command line in `runtime/`; PostgreSQL with SQLAlchemy and Alembic migrations (`db`) background jobs on taskiq and Redis (`jobs`), telemetry (`telemetry`: structured logs, OpenTelemetry traces, Prometheus metrics), Sentry (`sentry`) and an API contract (`contract`: one error format, a generated TypeScript client) as options |
| `ha-integration-hacs` | A Home Assistant custom integration in `custom_components/<domain>/` as HACS expects it, tested with pytest-homeassistant; the manifest, `hacs.json` and translations checked |
| `ha-lovelace-card` | A Home Assistant dashboard card on lit in `src/card/`, built by esbuild into `dist/` for HACS, with a check that `dist/` is the build of the sources |
| `android-compose-app` | An Android app on Gradle with the wrapper: Jetpack Compose in `app/`, the logic in plain Kotlin in `domain/`, versions in a catalog; lint, unit tests and a debug build without an emulator |
| `macos-swift-app` | A macOS app on Swift Package Manager: Core (no UI framework), UI (SwiftUI) and App targets in `src/`, Swift Testing; needs a macOS runner for CI |
| `ts-mcp-server` | A Model Context Protocol server on stdio in TypeScript, run by Node.js 24 without a build: the logic in `src/core/`, the tools in `src/server.ts`, tests in memory and over stdio; Docker optional |

Every project gets the files of `common/` (licence, agent instructions, changelog, security policy, editor and Git
settings) and its template's own: `docs/adr/` with a first record on the repository layout, `specs/` for the
contracts, and a script that checks the layout as part of `make check`.

## Layout

```
common/template.json      which common files are written under which values, and their names in the project
common/files/…            the common files
templates/<id>/template.json
templates/<id>/files/…    the project's files as they are, values in {{ }}
modules/<id>/module.json  a part several templates share (format 2)
modules/<id>/files/…      its files, laid out as in the project
```

`template.json` (format 1) names the template in English and Russian and lists:

- `params` — the values the form asks for: `text` (with a `pattern`), `line`, `choice` (with `choices`) or `flag`;
  each with a `label` in English and Russian. `name`, `description`, `author`, `license`, `year`, `contributing` and
  `codeOfConduct` are asked for every template and are not listed. Two more are derived, not asked for: `holder` (the
  author, else the project's contributors) and `composeName` (the name as a Compose project name, `My.App` →
  `my-app`; Makosh Git 0.18.0 or newer). The templates with a `docker/compose.yaml` write it as its first line,
  `name: {{composeName|json}}`, quoted so that a name like `2024` stays a string: without it every such project
  would be the Compose project `docker`.
- `when` — glob → condition: a file is written only when the condition holds (`docker`, `!docker`,
  `variant=fastapi`, `variant!=fastapi`); a file several globs match needs all their conditions (`docker/**` and
  `docker/compose.yaml`).
- `rename` — glob → path in the project, for two files that become one (the two licence texts).
- `verbatim` — globs of files copied byte for byte, for files that write `{{ }}` themselves (Vue templates).
- `ignore`, `editorconfig` — lines added to the common `.gitignore`, sections added to `.editorconfig`.
- `ci` — the values Makosh Git's CI templates take for the project.

In a file, `{{name}}` is a value and `{{name|json}}` a JSON string of it. A line holding only `{{#flag}}`,
`{{^flag}}`, `{{#choice=value}}` or `{{^choice=value}}` opens a section that `{{/name}}` closes. `${{` is left as it
is, for Actions expressions. Any other `{{` refuses the template: list the file under `verbatim` instead. Paths may
hold values too (`cmd/{{binary}}/main.go`).

### Format 2: modules and values the form does not ask for

A `template.json` of format 2 (Makosh Git 0.17.0 or newer; an older one leaves such a template out with "needs a
newer Makosh Git") takes everything of format 1 and also:

- `modules` — `[{"id": …, "when"?: condition or [conditions], "except"?: [glob]}]`: the files of
  `modules/<id>/files/` join the template's, each under the module's conditions first and then its own `when` (at most
  10 together). A path that the template and a module, or two modules, both write refuses the template whatever their
  conditions; `except` leaves a module's files out by glob, matched against the path after the module's `rename` and
  before values (`{{name}}.md`, not `my-app.md`). A template has at most 300 files with its modules.
- `constants` — name → one word (`{"apiPort": "8000"}`): used in files like a parameter, never asked for.
- `computed` — name → `{"any": [flags]}` or `{"all": [flags]}` of flags before it: a flag for `when` and sections.
- `requires` — flag → condition (`{"apiClient": "frontend"}`): the template's own flag is off, and hidden in the form,
  while the condition does not hold; the condition names a parameter above the flag.
- `checks` — up to 16 sets of values the template is also checked with, over the defaults.

`modules/<id>/module.json` has `"format": 2` and the layout rules of a template — `when`, `rename`, `verbatim`,
`ignore`, `editorconfig` — but no parameters of its own: its files use the values of the template that takes it. Its
`ignore` lines and `.editorconfig` sections are written only while its condition holds. `common/` stays format 1.

`modules/frontend-vue-fsd` holds the Vue frontend files that `vue-fsd-frontend` and `fullstack-uv-vue` share byte for
byte; the files where they differ (the home page, `base.css`, `vite.config.ts`) and each one's own slices stay in
the templates. `modules/frontend-observability` adds the frontend's telemetry to both, with their `telemetry` flag:
OpenTelemetry tracing of its requests, and Sentry with `sentry`.

`fullstack-uv-vue` is a format 2 template with flags for its entry points: `http` and `frontend` (which `requires`
`http`) on, `worker`, `bot` and `cli` off — its defaults render the project it rendered before them, byte for byte.
`computed` flags (`services`, `entry`, `stack`, `image`) decide which Docker files a project gets, and `checks` render
the combinations the variants one change at a time miss. `db` (off) adds PostgreSQL: `core/db/` with a unit of work,
the example context `notes`, Alembic migrations in `src/backend/`, `make check-integration` against PostgreSQL in a
container, and `postgres` and a one-off `migrate` service in compose. `jobs` (off, `requires` `worker`) adds taskiq
on Redis Streams: `core/jobs/`, the worker running the jobs, a scheduler, the example job `report_health` that the
API, the bot and the command line queue, `make check-integration` against Redis in a container, and `redis` and
`scheduler` services in compose. `telemetry` (off) adds `core/observability/`: JSON logs with request and task ids
and secrets masked, OpenTelemetry traces sent only to a configured collector, Prometheus metrics, and the frontend's
request tracing; `sentry` (off, `requires` `telemetry`) adds error reports to Sentry, backend and frontend.
`contract` (off, `requires` `http`) adds `core/errors/`: one `ApiError` body for every error of the API, its codes in
the OpenAPI document, operationIds by route name; with `frontend`, `modules/frontend-api-client`, the client generated
from that document by `@hey-api/openapi-ts`, committed and checked by `make check`. Its sections need flags the
other template using `frontend-vue-fsd` has not, so `fullstack-uv-vue` keeps its own copy of the frontend's
`package.json` (`except` in its `template.json`); `scripts/check-templates.sh` fails when that copy, its `contract`
sections taken out, is not the module's file.

Binary files (icons) are copied as they are; a binary file may not be executable or sit in `scripts/`.

## Checking a change

Makosh Git's `scripts/scaffold.ts` reads this repository as the plugin does:

```sh
node scripts/scaffold.ts list <this repository>
node scripts/scaffold.ts variants <this repository> <id>
node scripts/scaffold.ts render <this repository> <id> --out <new folder> [--set name=value]… [--forge github]
```

A template that does not load is listed as refused with the reason. `scripts/check-templates.sh` renders every variant
of every template and runs `make check` in each; a refused template fails it, and a failed variant's log ends up in
the output (its last 60 lines). `TEMPLATES` and `SKIP` choose templates, `VARIANTS=1-12` or `VARIANTS=13-` a range of
each one's variants, and `INTEGRATION=1` runs `make check-integration` too where a project has it (Docker). CI runs it
once per template, in parallel, for the templates the CLI lists (the macOS one on a macOS runner), with
`INTEGRATION=1`.

## Licence

[MIT](LICENSE). A project made from a template is its author's; the licence it gets is the one chosen in the form.
