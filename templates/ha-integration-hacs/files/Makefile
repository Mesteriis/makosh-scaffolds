.PHONY: bootstrap check layout lint test fmt

# Creates the environment and uv.lock; commit uv.lock afterwards.
bootstrap:
	uv sync

check: layout lint test

layout:
	uv run python scripts/check_repo_structure.py

lint:
	uv run ruff check .
	uv run ruff format --check .
	uv run mypy

test:
	uv run pytest

fmt:
	uv run ruff check --fix .
	uv run ruff format .
