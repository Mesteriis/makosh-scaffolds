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
- A layer imports only the layers below it, through the `@/` alias, and a slice is used through its `index.ts`.
- What is checked, and by what:
  - ESLint (`eslint.config.js`): a layer imports only the layers below it; imports go through `@/`, a relative one
    never goes up a folder.
  - The layout check (`scripts/check_repo_structure.py`): the layers and their folders; each slice of pages, widgets, features and
    entities has its `index.ts`; from outside a slice an import reaches it only through that index
    (`@/entities/system`, not `@/entities/system/api/…`); no slice imports another of its own layer. Specs in
    `src/frontend/tests/` are outside this check: a test may reach into a slice to test its parts.
  - vue-tsc checks the types of every layer, imported or not.
  - What is left to review: what goes into a slice's public API, and whether code sits in the right layer and slice.

## Consequences

- The HTTP client is in `shared/api`; the calls to the backend are in the entities that own the data.

## Alternatives considered

- Folders by kind of file (components/, stores/, views/): every change touches several folders, and nothing stops a
  low-level part from importing a page.
