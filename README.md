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
| `vue-fsd-frontend` | A Vue 3 + Vite frontend in `src/frontend/` with the Feature-Sliced Design layers, their import direction checked by ESLint |
| `fullstack-uv-vue` | A FastAPI backend in `src/backend/` (flat service root, bounded contexts, import direction checked) and a Vue frontend in `src/frontend/`, the OpenAPI contract in `specs/` checked by both |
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
```

`template.json` (format 1) names the template in English and Russian and lists:

- `params` — the values the form asks for: `text` (with a `pattern`), `line`, `choice` (with `choices`) or `flag`;
  each with a `label` in English and Russian. `name`, `description`, `author`, `license`, `year`, `contributing` and
  `codeOfConduct` are asked for every template and are not listed.
- `when` — glob → condition: a file is written only when the condition holds (`docker`, `!docker`,
  `variant=fastapi`, `variant!=fastapi`).
- `rename` — glob → path in the project, for two files that become one (the two licence texts).
- `verbatim` — globs of files copied byte for byte, for files that write `{{ }}` themselves (Vue templates).
- `ignore`, `editorconfig` — lines added to the common `.gitignore`, sections added to `.editorconfig`.
- `ci` — the values Makosh Git's CI templates take for the project.

In a file, `{{name}}` is a value and `{{name|json}}` a JSON string of it. A line holding only `{{#flag}}`,
`{{^flag}}`, `{{#choice=value}}` or `{{^choice=value}}` opens a section that `{{/name}}` closes. `${{` is left as it
is, for Actions expressions. Any other `{{` refuses the template: list the file under `verbatim` instead. Paths may
hold values too (`cmd/{{binary}}/main.go`).

Binary files (icons) are copied as they are; a binary file may not be executable or sit in `scripts/`.

## Checking a change

Makosh Git's `scripts/scaffold.ts` reads this repository as the plugin does:

```sh
node scripts/scaffold.ts list <this repository>
node scripts/scaffold.ts variants <this repository> <id>
node scripts/scaffold.ts render <this repository> <id> --out <new folder> [--set name=value]… [--forge github]
```

A template that does not load is listed as refused with the reason. CI renders every variant of every template and
runs `make check` in each.

## Licence

[MIT](LICENSE). A project made from a template is its author's; the licence it gets is the one chosen in the form.
