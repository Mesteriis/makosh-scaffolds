GOLANGCI_LINT_VERSION := v2.15.0
GOVULNCHECK_VERSION := v1.10.0
LINT := bin/golangci-lint-$(GOLANGCI_LINT_VERSION)

.PHONY: check fmt fmt-check vet lint test vuln build

check: fmt-check vet lint test vuln

fmt:
	gofmt -w .

fmt-check:
	@test -z "$$(gofmt -l .)" || (gofmt -l .; echo "run make fmt"; exit 1)

vet:
	go vet ./...

# golangci-lint is installed as a pinned binary, as its documentation advises, not through go install; the install
# script is taken from the same release tag, and it checks the binary's checksum.
$(LINT):
	curl -sSfL https://raw.githubusercontent.com/golangci/golangci-lint/$(GOLANGCI_LINT_VERSION)/install.sh | sh -s -- -b bin $(GOLANGCI_LINT_VERSION)
	mv bin/golangci-lint $(LINT)

lint: $(LINT)
	$(LINT) run ./...

test:
	go test -race ./...

vuln:
	go run golang.org/x/vuln/cmd/govulncheck@$(GOVULNCHECK_VERSION) ./...

build:
	go build -o bin/{{binary}} ./cmd/{{binary}}
