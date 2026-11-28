# 0005. The HTTP contract kept in specs/

- Status: Accepted
- Date: {{year}}
- Deciders: the project's maintainers
- Supersedes: —
- Superseded by: —

## Context

The backend and the frontend change at different times. If the contract between them lives only in the backend's code,
the frontend learns of a change when it breaks.

## Decision

- `specs/openapi/{{name}}.openapi.json` is the OpenAPI document of the backend. `make openapi` writes it from the
  backend; the backend's `tests/test_openapi.py` fails when the two differ.
- The frontend's `tests/unit/health-contract.spec.ts` reads the same document and fails when the fields of an answer
  differ from the types the app reads them with.
- A change of the API is made in the backend, written to `specs/` with `make openapi`, and taken up by the frontend in
  the same change.

## Consequences

- Both sides are checked against one file in review and in CI.

## Alternatives considered

- A client generated from the document: right for a larger API; here the types are written by hand and checked.
