.PHONY: install test build check

# The first install writes package-lock.json; commit it, and later installs follow it.
install:
	if [ -f package-lock.json ]; then npm ci; else npm install; fi

test:
	npm test

# Writes ../../dist/; commit it: HACS installs the file from there.
build:
	npm run build

check: install
	npm run check
