# {{title}}

{{description}}

A dashboard card for [Home Assistant](https://www.home-assistant.io/), installed through [HACS](https://hacs.xyz/).

```yaml
type: custom:{{element}}
entity: sensor.outside_temperature
name: Outside   # optional; the entity's friendly name otherwise
```

## Layout

- `src/card/` — the card on [lit](https://lit.dev/) and TypeScript ([0001](docs/adr/0001-repository-layout.md)), with
  its Vitest specs in `tests/`.
- `dist/{{element}}.js` — the card bundled by esbuild; HACS installs this file, so it is committed.
- `hacs.json` — what HACS shows and which file it installs.
- `docs/adr/` — architecture decisions; `specs/` — requirements.
- `scripts/check-repo-structure.mjs` — checks the layout and `hacs.json`; `make check` runs it.

## Development

Until the first `make bootstrap` and a commit of `dist/` with `src/card/package-lock.json`, CI is red
(`dist/{{element}}.js: missing`): that is expected, as the project is made without a build.

Needs Node.js 24.15 or newer. Run the commands at the root.

- `make bootstrap` — installs the dependencies with `src/card/package-lock.json` and builds `dist/`; commit both.
- `make build` — builds `dist/{{element}}.js` again after the sources changed; commit it with them.
- `make check` — the layout check, then TypeScript, Vitest and a check that `dist/` is the build of the sources; CI
  runs the same target.
- To try it in Home Assistant, copy `dist/{{element}}.js` into `www/` of its configuration and add
  `/local/{{element}}.js` as a JavaScript module under Settings → Dashboards → Resources (the menu shows Resources
  once Advanced mode is on in your user profile).

## Publishing through HACS

Put the repository on GitHub, give it a description and topics, and make a release. Users add it to HACS as a custom
repository of the type Dashboard. Before submitting it to the HACS default list, add HACS's own validation action to
CI; it checks what `make check` does not.
