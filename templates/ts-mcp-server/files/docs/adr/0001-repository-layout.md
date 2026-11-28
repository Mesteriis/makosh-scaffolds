# 0001. Repository layout and layers

- Status: Accepted
- Date: {{year}}
- Deciders: the project's maintainers
- Supersedes: —
- Superseded by: —

## Context

The project is one Model Context Protocol server in TypeScript, started by an MCP client as a process that speaks the
protocol on stdin and stdout. What its tools compute should be tested without the protocol, and the protocol layer
should stay thin. Node.js 24 runs TypeScript itself, so there is no build step between the sources and what runs.

## Decision

- `src/core/` holds the server's logic as plain TypeScript: it imports only other files of `src/core/` — not the MCP
  SDK, not Node.js — uses no Node.js globals, and is tested by itself.
- `src/server.ts` is the MCP layer: it builds the server and registers its tools, with their input and output schemas
  (zod), over `src/core/`. `src/main.ts` connects it to stdio; nothing else knows the transport.
- Tests sit next to what they test as `*.test.ts` and run with `node --test`: the logic by itself, the server through
  the SDK's in-memory transport, and `main.ts` as its own process over stdio.
- stdout carries the MCP messages: the server writes its log to stderr (`console.error`), never to stdout. An MCP
  client starts `node src/main.ts` itself: `make start` and `npm start` print their own lines to stdout.
- The root holds the files about the repository (README, licence, changelog, agent instructions, editor and Git
  settings, CI), `package.json`, `tsconfig.json` and the `Makefile`; `docs/adr/` keeps the decisions, `specs/` the
  specifications, `scripts/` the repository's own scripts, `docker/` the image when the project has one.
- `make check` runs:
  - `scripts/check-repo-structure.ts` over the files Git tracks or would add: the layout above, that code is only in
    `src/` and `scripts/` and in `src/` only as `.ts` (what tsc and the tests read), that `src/core/` (its tests aside)
    imports nothing outside it, and that no file of `src/` but a test calls a write to stdout directly (the console
    methods Node.js prints to stdout, such as `console.log` and `console.time`, `process.stdout`, file descriptor 1);
  - `tsc --noEmit` with `erasableSyntaxOnly`, which refuses the TypeScript Node.js cannot run (enums, namespaces,
    parameter properties), and again over `src/core/` with `tsconfig.core.json`, which has no Node.js types, so
    `process`, `Buffer`, `fetch` or `require` there do not compile;
  - `node --test` with a time limit on every test, so a server that stops answering fails the run instead of hanging
    it; the tests that start `main.ts` end its process with SIGKILL whatever their outcome, also a server that
    ignores SIGTERM. One of them reads everything `main.ts` writes to stdout, finds only MCP messages and sees the
    server end when its stdin does,
    which also catches a write the layout check cannot see (`console` through a variable).

## Consequences

- A tool's logic changes without touching the protocol, and its tests read as plain functions.
- A direct write to stdout fails the layout check, and any write the stdio test, before it breaks a client's
  connection.
- The server speaks stdio only: a server reached over HTTP (Streamable HTTP) is a later decision, with its
  authentication.

## Alternatives considered

- A build to JavaScript in `dist/`. Clients would run a file that can be older than the sources; Node.js 24 runs
  TypeScript, so the build is not needed.
- The SDK's tools written straight over Node.js calls. Shorter at first, but the logic could then be tested only
  through the protocol.
