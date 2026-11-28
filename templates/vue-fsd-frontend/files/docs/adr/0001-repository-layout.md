# 0001. Repository layout

- Status: Accepted
- Date: {{year}}
- Deciders: the project's maintainers
- Supersedes: —
- Superseded by: —

## Context

The project is one web frontend. Its code, its tests and its tool files should be found in one place, apart from the
files about the repository, so that a backend can join it later without moving it; and its code should keep one
direction of dependencies, so that a change in a page never reaches into what the pages share.

## Decision

- The app lives in `src/frontend/`, with its `package.json`, lock file, `Makefile`, configs and `tests/` next to it.
- Its code follows Feature-Sliced Design, with the layers right at `src/frontend/`: `app/` (the entry, the router,
  what wires the app), `pages/`, `widgets/` for large blocks several pages share, `features/`, `entities/` when the
  app has business entities, and `shared/` (UI kit, libraries, config). A layer imports only the layers below it, through the `@/` alias, and a slice is used through
  its `index.ts`.
- What is checked, and by what:
  - ESLint (`eslint.config.js`): a layer imports only the layers below it; imports go through `@/`, a relative one
    never goes up a folder.
  - The layout check (`scripts/check-repo-structure.mjs`): the layers and their folders; each slice of pages, widgets, features and
    entities has its `index.ts`; from outside a slice an import reaches it only through that index
    (`@/features/counter`, not `@/features/counter/model/…`); no slice imports another of its own layer. Specs in
    `src/frontend/tests/` are outside this check: a test may reach into a slice to test its parts.
  - vue-tsc checks the types of every layer, imported or not.
  - What is left to review: what goes into a slice's public API, and whether code sits in the right layer and slice.
- The root holds the files about the repository (README, licence, changelog, agent instructions, editor and Git
  settings, CI) and the root `Makefile`, which runs the app's targets in its folder.
- `docs/adr/` keeps the decisions, `specs/` the contracts the app consumes, `scripts/` the repository's own scripts,
  `docker/` the image.
- `scripts/check-repo-structure.mjs` (Node.js, which the app needs anyway) checks this layout over the files Git
  tracks or would add; `make check` runs it, so CI fails on a file outside it.

## Consequences

- A file outside the layout fails `make check` until it is moved, or until a new record changes the layout and the
  check with it.
- Commands run at the root; the root `Makefile` passes them on to `src/frontend/`.

## Alternatives considered

- `src/` of the bundler's own layout inside the app folder (`src/frontend/src/…`): one more level that says nothing.
- Layers by kind of file (components/, stores/, views/): every change touches several folders, and nothing stops a
  low-level part from importing a page.
- A layout without a check: it drifts with the first file put where it was quickest.
