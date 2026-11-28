.PHONY: install start check layout typecheck test

# The first install writes package-lock.json; commit it, and later installs follow it.
install:
	if [ -f package-lock.json ]; then npm ci; else npm install; fi

# Runs the server on stdio, as an MCP client starts it; a client's command is `node src/main.ts` itself, since make and
# npm print to stdout.
start:
	@node src/main.ts

check: install
	npm run check

layout:
	npm run layout

typecheck:
	npm run typecheck

test:
	npm test
