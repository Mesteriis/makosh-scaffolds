{{#http}}
.PHONY: bootstrap check lint test fmt openapi
{{/http}}
{{^http}}
.PHONY: bootstrap check lint test fmt
{{/http}}
{{#db}}
.PHONY: check-integration migrate migration
{{/db}}

# Creates the environment and uv.lock; commit uv.lock afterwards.
bootstrap:
	uv sync

check: lint test

lint:
	uv run ruff check .
	uv run ruff format --check .
	uv run mypy

test:
{{#db}}
	uv run pytest -m "not integration"
{{/db}}
{{^db}}
	uv run pytest
{{/db}}

fmt:
	uv run ruff check --fix .
	uv run ruff format .
{{#http}}

# Writes the service's OpenAPI document to specs/; the parity tests fail until it matches.
openapi:
	uv run python -m api.openapi
{{/http}}
{{#db}}

# Against PostgreSQL in a container (testcontainers): needs Docker; make check runs without it.
check-integration:
	TESTCONTAINERS_RYUK_DISABLED=true uv run pytest -m integration

# The database's schema to the latest migration, with the DB_* settings of the environment.
migrate:
	uv run alembic upgrade head

# A new migration from the tables' changes: make migration MESSAGE="what changed"; read it before committing.
migration:
	uv run alembic revision --autogenerate -m "$(MESSAGE)"
{{/db}}
