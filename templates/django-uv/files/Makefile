# The site lives in src/web/ with its own Makefile; this one runs it there and checks the layout.
APP := src/web

.PHONY: bootstrap check layout lint test migrations deploy-check fmt run

bootstrap lint test migrations deploy-check fmt run:
	$(MAKE) -C $(APP) $@

check: layout
	$(MAKE) -C $(APP) check

layout:
{{#tool=uv}}
	uv run --project $(APP) python scripts/check_repo_structure.py
{{/tool}}
{{#tool=poetry}}
	poetry -C $(APP) run python $(CURDIR)/scripts/check_repo_structure.py
{{/tool}}
