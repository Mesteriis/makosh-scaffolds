.PHONY: bootstrap check lint test migrations deploy-check fmt run

{{#tool=uv}}
RUN := uv run
{{/tool}}
{{#tool=poetry}}
RUN := poetry run
{{/tool}}
TEST_SETTINGS := --settings=config.test_settings

# Creates the environment and the lock file; commit it afterwards.
bootstrap:
{{#tool=uv}}
	uv sync
{{/tool}}
{{#tool=poetry}}
	poetry install
{{/tool}}

check: lint test migrations

lint:
	$(RUN) ruff check .
	$(RUN) ruff format --check .
	$(RUN) mypy
{{#strictLint}}
	$(RUN) pylint config core tests
	$(RUN) bandit -q -c pyproject.toml -r .
{{/strictLint}}

test:
	$(RUN) pytest

# Fails when a model changed without its migration; the system checks with the test settings.
migrations:
	$(RUN) python manage.py makemigrations --check $(TEST_SETTINGS)
	$(RUN) python manage.py check $(TEST_SETTINGS)

# The deployment checks, with the production environment set (DJANGO_SECRET_KEY, DJANGO_ALLOWED_HOSTS, ...).
deploy-check:
	$(RUN) python manage.py check --deploy

fmt:
	$(RUN) ruff check --fix .
	$(RUN) ruff format .

run:
	DJANGO_DEBUG=1 $(RUN) python manage.py runserver
