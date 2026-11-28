# 0004. The frontend's Feature-Sliced Design layers

- Status: Accepted
- Date: {{year}}
- Deciders: the project's maintainers
- Supersedes: —
- Superseded by: —

## Context

Without layers, a frontend's components, stores and API calls end up importing each other in every direction, and a
change in a page reaches into what the pages share.

## Decision

- The frontend's code follows Feature-Sliced Design with the layers right at `src/frontend/`: `app/` (the entry, the
  router, what wires the app), `pages/`, `widgets/` for large blocks several pages share, `features/` (the flows a
  user goes through), `entities/` (what the app is about; here `system`, the backend's health) and `shared/` (UI
  kit, the HTTP client, config).
- A layer imports only the layers below it, through the `@/` alias; ESLint fails on any other import
  (`eslint.config.js`). A slice of pages, widgets, features or entities is used through its `index.ts`; the layout
  check fails on a slice without one.

## Consequences

- The HTTP client is in `shared/api`; the calls to the backend are in the entities that own the data.

## Alternatives considered

- Folders by kind of file (components/, stores/, views/): every change touches several folders, and nothing stops a
  low-level part from importing a page.
