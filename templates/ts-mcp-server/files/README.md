# {{name}}

{{description}}

A [Model Context Protocol](https://modelcontextprotocol.io/) server in TypeScript, on stdio. Its one tool,
`count_words`, counts the words, characters and lines of a text: the place for the server's own tools.

## Layout

- `src/core/` — the server's logic (`countWords`), plain TypeScript without the SDK or Node.js
  ([0001](docs/adr/0001-repository-layout.md)).
- `src/server.ts` — the MCP server and its tools with their input and output schemas; `src/main.ts` — runs it on stdio.
- `*.test.ts` beside the code — `node --test`: the logic, the server in memory, and `main.ts` as a process.
- `docs/adr/` — architecture decisions; `specs/` — specifications.
- `scripts/check-repo-structure.ts` — checks the layout, that `src/core/` imports nothing outside it and that nothing
  writes to stdout; `make check` runs it.
{{#docker}}
- `docker/Dockerfile` — the server's image, started with `docker run -i --rm <image>`.
{{/docker}}

## Development

Needs Node.js 24 or newer, which runs the TypeScript sources itself: there is no build.

- `make check` — installs the dependencies (the first time it writes `package-lock.json`; commit it), then the layout
  check, `tsc --noEmit` and the tests; run the same target in CI.
- `make start` — runs the server on stdio. stdout is the protocol's: log with `console.error`.
- `npx @modelcontextprotocol/inspector node src/main.ts` — tries the tools in the MCP Inspector.

## Connecting a client

The server is a command the client starts: `node` with the absolute path of `src/main.ts` (not `make start` or
`npm start`, which print their own lines to stdout). A desktop client starts it with a short PATH: give the absolute
path of a Node.js 24 or newer (`which node`), as an older one cannot run `.ts` files.

- Claude Code: `claude mcp add --scope user {{name}} -- node /path/to/{{name}}/src/main.ts` (without `--scope user`
  the server is added for the current folder only).
- Other clients take the same command in their MCP settings, for example:

  ```json
  {"mcpServers": {"{{name}}": {"command": "node", "args": ["/path/to/{{name}}/src/main.ts"]}}}
  ```
{{#docker}}
- From the image: `docker build -f docker/Dockerfile -t {{name}} .`, then the command `docker` with the arguments
  `run -i --rm {{name}}`; the server ends on Ctrl-C or `docker stop` at once.
{{/docker}}
