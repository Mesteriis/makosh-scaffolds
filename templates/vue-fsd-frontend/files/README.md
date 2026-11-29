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
{{#telemetry}}

## Telemetry

`shared/observability/` traces the app's requests with OpenTelemetry: a request to the app's own origin carries a W3C
`traceparent` header, so the API's span is a child of the browser's. The spans are sent to `VITE_OTEL_ENDPOINT`, an
OTLP/HTTP collector, when it is set at build time; without it they are only propagated. A failed API answer, passed to
`failedRequest`, is told in the developer's console with its request id.
{{#sentry}}

Errors go to Sentry when `VITE_SENTRY_DSN` is set at build time; without it Sentry's code is not even loaded. No user,
cookies, request headers, bodies or local variables are sent. The DSN is public, as it is built into the bundle: set it
in CI or the build's environment, never in a committed file.
{{/sentry}}
{{/telemetry}}
