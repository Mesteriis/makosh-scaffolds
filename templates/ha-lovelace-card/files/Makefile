# The card lives in src/card/ with its own Makefile; this one runs it there and checks the layout.
CARD := src/card

.PHONY: bootstrap install test build check layout

# Installs the dependencies and builds dist/; commit src/card/package-lock.json and dist/.
bootstrap: install build

install test build:
	$(MAKE) -C $(CARD) $@

check: layout
	$(MAKE) -C $(CARD) check

layout:
	node scripts/check-repo-structure.mjs
