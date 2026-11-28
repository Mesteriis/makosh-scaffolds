# The service lives in src/service/ with its own Makefile; this one runs it there and checks the layout.
SERVICE := src/service

.PHONY: check layout fmt vet lint test vuln build
{{#web}}
.PHONY: web-install web-check web-build

# WEB=0 leaves src/frontend/ out (CI checks it in a job of its own where one image cannot hold both Go and Node.js).
WEB ?= 1
{{/web}}

check: layout
	$(MAKE) -C $(SERVICE) check
{{#web}}
ifneq ($(WEB),0)
check: web-check
endif
{{/web}}

fmt vet lint test vuln build:
	$(MAKE) -C $(SERVICE) $@

layout:
	sh scripts/check-repo-structure.sh
{{#web}}

# src/frontend/ needs Node.js 24; the first install writes src/frontend/package-lock.json, which is committed.
web-install:
	cd src/frontend && if [ -f package-lock.json ]; then npm ci; else npm install; fi

web-check: web-install
	cd src/frontend && npm run check

web-build: web-install
	cd src/frontend && npm run build
{{/web}}
