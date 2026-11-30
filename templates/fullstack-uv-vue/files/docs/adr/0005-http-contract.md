# 0005. The HTTP contract kept in specs/

- Status: Accepted
- Date: {{year}}
- Deciders: the project's maintainers
- Supersedes: —
- Superseded by: —

## Context

{{#frontend}}
The backend and the frontend change at different times. If the contract between them lives only in the backend's code,
the frontend learns of a change when it breaks.
{{/frontend}}
{{^frontend}}
The API's clients change at other times than the backend. If the contract lives only in the backend's code, a client
learns of a change when it breaks.
{{/frontend}}

## Decision

- `specs/openapi/{{name}}.openapi.json` is the OpenAPI document of the backend. `make openapi` writes it from the
  backend; the backend's `tests/test_openapi.py` fails when the two differ.
{{#frontend}}
{{^contract}}
- The frontend's `tests/unit/health-contract.spec.ts` reads the same document and fails when the fields of an answer
  differ from the types the app reads them with.
{{/contract}}
{{#contract}}
- The frontend's client is generated from the same document into `src/frontend/shared/api/generated/` (`make api`,
  committed); `npm run api:check`, part of `make check`, fails when it is not that document's client (0009).
{{/contract}}
{{^contract}}
- A change of the API is made in the backend, written to `specs/` with `make openapi`, and taken up by the frontend in
  the same change.
{{/contract}}
{{#contract}}
- A change of the API is made in the backend, written to `specs/` with `make openapi`, given to the frontend with
  `make api`, and taken up by it in the same change.
{{/contract}}
{{/frontend}}
{{^frontend}}
- A change of the API is made in the backend and written to `specs/` with `make openapi` in the same change, so a
  client reads it from the document, not from the code.
{{/frontend}}

## Consequences

{{#frontend}}
- Both sides are checked against one file in review and in CI.
{{/frontend}}
{{^frontend}}
- The backend is checked against the kept document in review and in CI; a web frontend added later reads the same file.
{{/frontend}}

## Alternatives considered

- A client generated from the document: right for a larger API; here the types are written by hand and checked.
