# 0001. Repository layout for HACS

- Status: Accepted
- Date: {{year}}
- Deciders: the project's maintainers
- Supersedes: —
- Superseded by: —

## Context

The project is one dashboard card for Home Assistant, installed through HACS. HACS installs one JavaScript file,
taken from the repository's `dist/` folder or its root and named in `hacs.json`; it does not build anything. The file
users get is therefore the one in Git, and it must be the build of the sources next to it.

## Decision

- `src/card/` holds the card: its `.ts` files flat (`card.ts` the element, `types.ts` what it reads of Home
  Assistant), `tests/` with Vitest specs, `package.json`, `build.mjs` and the tools' configs.
- `dist/{{element}}.js` is the card bundled by esbuild and is kept in Git; `hacs.json` names it in `filename`, and
  nothing else is in `dist/`.
- The root holds the files about the repository (README, licence, changelog, agent instructions, editor and Git
  settings, CI), `hacs.json` and the root `Makefile`, which runs the card's targets in its folder; `docs/adr/` keeps
  the decisions, `specs/` the requirements, `scripts/` the repository's own scripts.
- `make check` runs:
  - `scripts/check-repo-structure.mjs` over the files Git tracks or would add: the layout above, and that
    `hacs.json` has a `name`, no key HACS does not know, no `content_in_root`, and a `filename` that is in `dist/`;
  - in `src/card/`, TypeScript, Vitest and `build.mjs --check`, which builds the card in memory and fails when
    `dist/{{element}}.js` is not that build.

## Consequences

- A change to the sources without `make build` fails CI rather than reaching users as an old file.
- `hacs.json` names no oldest Home Assistant release: the card uses only the custom card interface
  (`setConfig`, `getCardSize`, `getGridOptions`, `getStubConfig`, `window.customCards`), and a release that does not
  know `getGridOptions` ignores it and gives the card its default size.
- The build depends on the versions in `package-lock.json`, and esbuild is pinned to one version in `package.json` so
  that an install without the lock file builds the same file: a dependency update is a rebuild and a new `dist/` file
  in the same commit.

## Alternatives considered

- Building in a release workflow and attaching the file to the release (`zip_release` or a release asset). Git would
  not keep the build, but every release would need CI on GitHub with write access; the template keeps the simpler way.
- Decorators for lit's properties. They need a compiler setting of their own; `static properties` work without one.
