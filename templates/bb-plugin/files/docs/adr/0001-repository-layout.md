# 0001. Repository layout

- Status: Accepted
- Date: {{year}}
- Deciders: the project's maintainers
- Supersedes: —
- Superseded by: —

## Context

The project is one BB plugin. BB reads its entries from the fields of `package.json`, and plugins keep them at the
root. Its rules should stay apart from host code so that they can be tested without BB, and every file should have
one place to go.

## Decision

- The entries `server.ts`, `app.tsx` and `host.ts` stay at the root, as in BB's other plugins, next to
  `package.json`, `tsconfig.json` and `eslint.config.js`.
- The code is in `src/`, in three layers: `core/` (the rules, no host imports), `ui/` (the views, no host imports) and
  `adapters/` (what talks to BB, Node.js or the machine). `tests/architecture.test.ts` keeps host code out of `core`
  and `ui`.
- `tests/` holds the tests, `docs/adr/` the decisions, `specs/` the contracts, `scripts/` the repository's own
  scripts.
- `scripts/check-repo-structure.ts` checks this layout over the files Git tracks or would add; `npm run check` runs
  it first, so CI fails on a file outside it.

## Consequences

- A file outside the layout fails `npm run check` until it is moved, or until a new record changes the layout and
  the check with it.
- A new layer or a root folder (assets, fixtures) comes with a new record and its line in the check.

## Alternatives considered

- The entries in `src/` with `package.json` pointing there: it works, but differs from BB's other plugins for no
  gain.
- A layout without a check: it drifts with the first file put where it was quickest.
