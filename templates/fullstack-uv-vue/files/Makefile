# The backend lives in src/backend/ and the frontend in src/frontend/, each with its own Makefile; this one runs their
# targets there and checks the layout. WEB=0 leaves the frontend out of check (CI checks it in a job of its own where one
# image cannot hold both Python and Node.js).
BACKEND := src/backend
FRONTEND := src/frontend
WEB ?= 1

.PHONY: bootstrap check layout lint test fmt openapi web-check dev-backend dev-frontend

bootstrap:
	$(MAKE) -C $(BACKEND) bootstrap
	$(MAKE) -C $(FRONTEND) install

check: layout
	$(MAKE) -C $(BACKEND) check
ifneq ($(WEB),0)
check: web-check
endif

lint test fmt openapi:
	$(MAKE) -C $(BACKEND) $@

web-check:
	$(MAKE) -C $(FRONTEND) check

layout:
	uv run --project $(BACKEND) python scripts/check_repo_structure.py

dev-backend:
	uv run --project $(BACKEND) python $(BACKEND)/main.py

dev-frontend:
	$(MAKE) -C $(FRONTEND) dev
