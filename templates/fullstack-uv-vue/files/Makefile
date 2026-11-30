{{#frontend}}
# The backend lives in src/backend/ and the frontend in src/frontend/, each with its own Makefile; this one runs their
# targets there and checks the layout. WEB=0 leaves the frontend out of check (CI checks it in a job of its own where one
# image cannot hold both Python and Node.js).
{{/frontend}}
{{^frontend}}
# The backend lives in src/backend/ with its own Makefile; this one runs its targets there and checks the layout.
{{/frontend}}
BACKEND := src/backend
{{#frontend}}
FRONTEND := src/frontend
WEB ?= 1
{{/frontend}}

{{#frontend}}
.PHONY: bootstrap check layout lint test fmt openapi web-check dev-backend dev-frontend
{{/frontend}}
{{^frontend}}
{{#http}}
.PHONY: bootstrap check layout lint test fmt openapi dev-backend
{{/http}}
{{^http}}
.PHONY: bootstrap check layout lint test fmt
{{/http}}
{{/frontend}}
{{#worker}}
.PHONY: dev-worker
{{/worker}}
{{#jobs}}
.PHONY: dev-scheduler check-integration
{{/jobs}}
{{#bot}}
.PHONY: dev-bot
{{/bot}}
{{#cli}}
.PHONY: cli
{{/cli}}
{{#contract}}
{{#frontend}}
.PHONY: api
{{/frontend}}
{{/contract}}
{{#db}}
{{^jobs}}
.PHONY: migrate migration check-integration
{{/jobs}}
{{#jobs}}
.PHONY: migrate migration
{{/jobs}}
{{/db}}
{{#docker}}
{{#db}}
.PHONY: up down
{{/db}}
{{/docker}}

bootstrap:
	$(MAKE) -C $(BACKEND) bootstrap
{{#frontend}}
	$(MAKE) -C $(FRONTEND) install
{{/frontend}}

check: layout
	$(MAKE) -C $(BACKEND) check
{{#frontend}}
ifneq ($(WEB),0)
check: web-check
endif
{{/frontend}}

{{#http}}
lint test fmt openapi:
{{/http}}
{{^http}}
lint test fmt:
{{/http}}
	$(MAKE) -C $(BACKEND) $@

{{#frontend}}
web-check:
	$(MAKE) -C $(FRONTEND) check

{{#contract}}
# The frontend's API client, generated from specs/openapi into src/frontend/shared/api/generated/ (docs/adr/0009); after
# a change of the API, make openapi first.
api:
	cd $(FRONTEND) && npm run api

{{/contract}}
{{/frontend}}
layout:
	uv run --project $(BACKEND) python scripts/check_repo_structure.py
{{#http}}

dev-backend:
	uv run --project $(BACKEND) python $(BACKEND)/main.py
{{/http}}
{{#frontend}}

dev-frontend:
	$(MAKE) -C $(FRONTEND) dev
{{/frontend}}
{{#worker}}

# The worker's module runs from the backend's root, where its imports start.
dev-worker:
	cd $(BACKEND) && uv run python -m runtime.worker
{{/worker}}
{{#jobs}}

# One scheduler only: a second one sends every scheduled job twice (docs/adr/0007).
dev-scheduler:
	cd $(BACKEND) && uv run python -m runtime.scheduler
{{/jobs}}
{{#bot}}

dev-bot:
	cd $(BACKEND) && uv run python -m runtime.bot
{{/bot}}
{{#cli}}

# make cli ARGS=health
cli:
	cd $(BACKEND) && uv run python -m runtime.cli $(ARGS)
{{/cli}}
{{#db}}

# The schema to the latest migration, and a new migration from the tables' changes (MESSAGE="what changed"; read it
# before committing). Both use the DB_* settings of the environment.
migrate:
	cd $(BACKEND) && uv run alembic upgrade head

migration:
	cd $(BACKEND) && uv run alembic revision --autogenerate -m "$(MESSAGE)"
{{/db}}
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
	$(MAKE) -C $(BACKEND) check-integration
{{/integration}}
{{#docker}}
{{#db}}

# compose substitutes ${…} from the root's .env only when it is passed: these pass it, when it is there.
COMPOSE = docker compose $(if $(wildcard .env),--env-file .env) -f docker/compose.yaml

# A failed migration fails make up, even when nothing waits for it: compose wait gives its exit code.
up:
	$(COMPOSE) up --build -d
	$(COMPOSE) wait migrate

# Stopping needs no password, but compose substitutes the whole file: a placeholder lets it read it.
down:
	DB_PASSWORD="$${DB_PASSWORD:-not-needed-to-stop}" $(COMPOSE) down
{{/db}}
{{/docker}}
