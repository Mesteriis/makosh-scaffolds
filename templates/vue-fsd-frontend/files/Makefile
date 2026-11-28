# The app lives in src/frontend/ with its own Makefile; this one runs it there and checks the layout.
APP := src/frontend

.PHONY: install dev lint types test build check layout

install dev lint types test build:
	$(MAKE) -C $(APP) $@

check: layout
	$(MAKE) -C $(APP) check

layout:
	node scripts/check-repo-structure.mjs
