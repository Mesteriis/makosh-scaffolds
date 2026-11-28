# {{displayName}}

{{description}}

## Layout

- `server.ts`, `app.tsx`, `host.ts` — the plugin's entries, at the root where BB's fields in `package.json` point.
- `src/core/` — the plugin's rules, free of host code; `src/ui/` — its views; `src/adapters/bb/` — what talks to BB.
- `tests/` — the tests, with `architecture.test.ts` keeping host code out of `src/core` and `src/ui`.
- `docs/adr/` — architecture decisions; [the first one](docs/adr/0001-repository-layout.md) is this layout.
- `specs/` — the contracts of the plugin's RPC and commands, once others rely on them.
- `scripts/check-repo-structure.ts` — checks the layout; `npm run check` runs it.

## Development

- `bb plugin types` — aligns the SDK pin with your BB, if it differs; then `npm install`, which writes
  `package-lock.json` (commit it).
- `npm run check` — the layout, TypeScript, ESLint and tests; `make check` runs it, as CI does.
- `npm run build` — builds the plugin with `bb plugin build`; install it in BB from this folder.
