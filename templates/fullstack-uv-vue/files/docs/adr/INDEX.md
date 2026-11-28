# Decisions in force

| Record | Decision | Governs |
|---|---|---|
| [0001](0001-repository-layout.md) | Repository layout | where the applications, contracts, decisions, scripts and container files live; `make check` checks it |
| [0002](0002-backend-service-root.md) | The backend's flat service root and bounded contexts | `src/backend/`: api, apps/<context>, core, runtime |
| [0003](0003-backend-dependency-direction.md) | The backend's dependency direction | which package and layer may import which; a test checks it |
| [0004](0004-frontend-layers.md) | The frontend's Feature-Sliced Design layers | `src/frontend/`: app, pages, widgets, features, entities, shared; ESLint checks the direction |
| [0005](0005-http-contract.md) | The HTTP contract kept in specs/ | the OpenAPI document both sides are checked against |
