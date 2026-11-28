.PHONY: install dev lint types test build check

# The first install writes package-lock.json; commit it, and later installs follow it.
install:
	if [ -f package-lock.json ]; then npm ci; else npm install; fi

dev:
	npm run dev

lint:
	npm run lint

types:
	npm run types

test:
	npm test

build:
	npm run build

check: install
	npm run check
