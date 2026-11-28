# Contracts

The contracts of the plugin's interfaces, kept as files: what other plugins, agents or scripts may rely on, written
before or with the code that serves them, and checked against it by a test.

- `rpc/<name>.schema.json` — the input and output of an RPC method others call (JSON Schema 2020-12).
- `commands/<name>.md` — a CLI command or agent tool: its arguments, output and errors.

The plugin has no such interface yet, so there is nothing here but this file.
