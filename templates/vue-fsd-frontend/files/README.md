# {{name}}

{{description}}

## Layout

- `src/frontend/` — the app: Vue 3, Vite and TypeScript, with its `package.json`, lock file, `Makefile` and configs.
  Its code follows Feature-Sliced Design, the layers right in this folder:
  - `app/` — the entry, the router and what wires the app;
  - `pages/` — one slice per page, composed of features;
  - `widgets/` — large blocks several pages share, once there are some;
  - `features/` — the flows a user goes through (here a counter, to be replaced);
  - `entities/` — business entities, once the app has some;
  - `shared/` — the UI kit, libraries and config any layer may use;
  - `tests/` — unit and component tests (Vitest, Vue Test Utils).

  A layer imports only the layers below it, through `@/` (ESLint checks it); a slice is used from outside only through
  its `index.ts`, and slices of one layer do not import each other (the layout check checks it). What a slice exports
  and where code belongs is left to review ([0001](docs/adr/0001-repository-layout.md)).
- `docs/adr/` — architecture decisions; [the first one](docs/adr/0001-repository-layout.md) is this layout.
- `specs/` — the contracts of the APIs the app calls, once it calls some.
- `scripts/check-repo-structure.mjs` — checks the layout; `make check` runs it.
{{#docker}}
- `docker/` — the image (built by Node.js, served by nginx as a non-root user) and `compose.yaml`.
{{/docker}}

## Development

Needs Node.js 22.12 or newer (the template is checked with 24). Run the commands at the root.

- `make install` — installs the dependencies and writes `src/frontend/package-lock.json`; commit it.
- `make check` — the layout, ESLint, vue-tsc, Vitest and the production build; CI runs the same target.
- `make dev` — the development server on http://127.0.0.1:5173; settings are listed in `.env.example`.
{{#docker}}
- `docker compose -f docker/compose.yaml up --build` — the built app on http://127.0.0.1:8080.
- Compose names the project `{{composeName}}` (`name:` in `docker/compose.yaml`: the project's name as Compose takes
  one), so two projects side by side keep their own containers, volumes and networks. Names that differ only in case
  or punctuation, such as `My.App` and `my-app`, give one Compose project.
{{/docker}}
