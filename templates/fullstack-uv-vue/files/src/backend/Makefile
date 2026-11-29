{{#http}}
.PHONY: bootstrap check lint test fmt openapi
{{/http}}
{{^http}}
.PHONY: bootstrap check lint test fmt
{{/http}}
{{#db}}
.PHONY: check-integration migrate migration
{{/db}}
{{^db}}
{{#jobs}}
.PHONY: check-integration
{{/jobs}}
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
	uv run pytest

fmt:
	uv run ruff check --fix .
	uv run ruff format .
{{#http}}

# Writes the service's OpenAPI document to specs/; the parity tests fail until it matches.
openapi:
	uv run python -m api.openapi
{{/http}}
{{#integration}}

{{#db}}
{{^jobs}}
# Against PostgreSQL in a container (testcontainers): needs Docker; make check runs without it.
{{/jobs}}
{{#jobs}}
# Against PostgreSQL and Redis in containers (testcontainers): needs Docker; make check runs without it.
{{/jobs}}
{{/db}}
{{^db}}
# Against Redis in a container (testcontainers): needs Docker; make check runs without it.
{{/db}}
check-integration:
	TESTCONTAINERS_RYUK_DISABLED=true uv run pytest -m integration
{{/integration}}
{{#db}}

# The database's schema to the latest migration, with the DB_* settings of the environment.
migrate:
	uv run alembic upgrade head

# A new migration from the tables' changes: make migration MESSAGE="what changed"; read it before committing.
migration:
	uv run alembic revision --autogenerate -m "$(MESSAGE)"
{{/db}}
