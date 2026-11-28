.PHONY: bootstrap check lint test fmt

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
