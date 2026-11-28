# The application lives in its folder under src/ with its own Makefile; this one runs it there and checks the layout.
{{#variant=plain}}
APP := src/service
{{/variant}}
{{#variant=fastapi}}
APP := src/api
{{/variant}}
{{#variant=aiogram}}
APP := src/bot
{{/variant}}

.PHONY: bootstrap check layout lint test fmt
{{#variant=fastapi}}
.PHONY: openapi
{{/variant}}

bootstrap lint test fmt:
	$(MAKE) -C $(APP) $@
{{#variant=fastapi}}

openapi:
	$(MAKE) -C $(APP) $@
{{/variant}}

check: layout
	$(MAKE) -C $(APP) check

layout:
	uv run --project $(APP) python scripts/check_repo_structure.py
