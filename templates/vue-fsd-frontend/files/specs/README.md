# Contracts

The contracts of the interfaces the app relies on, kept as files: written before or with the code that uses them,
and checked against it by a test.

- `openapi/<name>.openapi.json` or `.yaml` — an HTTP API the app calls (OpenAPI 3.1).
- `asyncapi/<name>.asyncapi.yaml` — messages it takes from a socket (AsyncAPI 3).
- `jsonschema/<name>.schema.json` — a file or payload format of its own (JSON Schema 2020-12).

The app calls no API yet, so there is nothing here but this file.
