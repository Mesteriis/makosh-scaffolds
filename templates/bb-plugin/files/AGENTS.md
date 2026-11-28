# Instructions for coding agents

{{description}}

## Commands

- `npm run check` — the layout, types, ESLint and tests. Run it after every change; CI runs it through `make check`.
- `npm run build` — `bb plugin build`. Run it before calling a change done.

## Rules

- Keep the repository layout of [docs/adr/0001-repository-layout.md](docs/adr/0001-repository-layout.md): `npm run
  check` fails on a file outside it. Change the layout with a new decision record, then the check, in the same change.
- `src/core` and `src/ui` stay free of host code: no BB SDK, Node.js, Electron or Tauri imports there, and
  `tests/architecture.test.ts` is not weakened to let one pass. Add a port in the core and an adapter in
  `src/adapters/bb` instead.
- Use the installed SDK declarations as the API contract (`node_modules/@get-bb/plugin-sdk`).
- `bb.description` in package.json and PLUGIN_OVERVIEW.md describe current behaviour and change together.
- Record third-party code or assets in `THIRD_PARTY_NOTICES.md` in the same change.
