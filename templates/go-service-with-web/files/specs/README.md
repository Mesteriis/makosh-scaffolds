# Contracts

The contracts of the service's interfaces, kept as files: what other programs may rely on, written before or with
the code that serves them, and checked against it by a test.

- `openapi/<name>.openapi.json` or `.yaml` — an HTTP API (OpenAPI 3.1).
- `asyncapi/<name>.asyncapi.yaml` — messages it sends or takes from a queue or a socket (AsyncAPI 3).
- `jsonschema/<name>.schema.json` — a file or payload format of its own (JSON Schema 2020-12).

The service has no such interface yet, so there is nothing here but this file.
