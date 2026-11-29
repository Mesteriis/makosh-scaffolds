# {{name}}

{{description}}

## Layout

- `src/service/` — the Go service: `cmd/{{binary}}/` starts it, `internal/` holds its packages; `go.mod`, the
  `Makefile` and `.golangci.yml` sit next to it.
{{#web}}
- `src/frontend/` — the web UI (React, Vite, TypeScript) the service serves at `/` once built.
{{/web}}
- `docs/adr/` — architecture decisions; [the first one](docs/adr/0001-repository-layout.md) is this layout.
- `specs/` — the contracts of the service's interfaces, once it has some.
- `scripts/check-repo-structure.sh` — checks the layout; `make check` runs it.
{{#docker}}
- `docker/` — the image and `compose.yaml`.
{{/docker}}

## Development

Needs Go 1.27 (the toolchain line in go.mod fetches it). Run the commands at the root.

- `make check` — the layout, gofmt, go vet, golangci-lint, tests with the race detector and govulncheck; CI runs the same target.
- `cd src/service && go run ./cmd/{{binary}}` — serves `GET /api/health` on `ADDR` (default 127.0.0.1:8080).
{{#web}}
- `make check` also checks `src/frontend/` (`make web-check`; `WEB=0` leaves it out).
- `cd src/frontend && npm run dev` — the web UI with hot reload (Node.js 24); commit `src/frontend/package-lock.json`
  after the first install.
{{/web}}
{{#docker}}
- `docker compose -f docker/compose.yaml up --build` — runs it in a container.
- Compose names the project `{{composeName}}` (`name:` in `docker/compose.yaml`: the project's name as Compose takes
  one), so two projects side by side keep their own containers, volumes and networks. Names that differ only in case
  or punctuation, such as `My.App` and `my-app`, give one Compose project.
{{/docker}}
