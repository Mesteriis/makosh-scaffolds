{{#http}}
.PHONY: bootstrap check lint test fmt openapi
{{/http}}
{{^http}}
.PHONY: bootstrap check lint test fmt
{{/http}}

# Creates the environment and uv.lock; commit uv.lock afterwards.
bootstrap:
	uv sync

check: lint test

lint:
	uv run ruff check .
	uv run ruff format --check .
	uv run mypy

test:
	uv run pytest

fmt:
	uv run ruff check --fix .
	uv run ruff format .
{{#http}}

# Writes the service's OpenAPI document to specs/; the parity tests fail until it matches.
openapi:
	uv run python -m api.openapi
{{/http}}
