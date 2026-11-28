import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";

const main = fileURLToPath(new URL("./main.ts", import.meta.url));
// A server that does not answer fails its test within this time; the process is ended whatever the outcome, so a
// failed assertion never leaves a server running and the run never hangs.
const timeout = 10_000;

test("main.ts serves count_words over stdio to an MCP client and logs to stderr", {timeout}, async () => {
  const transport = new StdioClientTransport({command: process.execPath, args: [main], stderr: "pipe"});
  let log = "";
  transport.stderr?.on("data", chunk => { log += String(chunk); });
  const client = new Client({name: "test", version: "0.0.0"});
  try {
    await client.connect(transport);
    const result = await client.callTool({name: "count_words", arguments: {text: "one two three"}});
    assert.deepEqual(result.structuredContent, {words: 3, characters: 13, lines: 1});
    assert.match(log, /is running on stdio/);
  } finally {
    // Closing the client closes its transport, which ends the server's process.
    await client.close();
  }
});

// The SDK's client skips a line that is not JSON, so it cannot tell a stray write: this reads stdout itself.
test("everything main.ts writes to stdout is an MCP message", {timeout}, async () => {
  const child = spawn(process.execPath, [main], {stdio: ["pipe", "pipe", "ignore"]});
  const exited = new Promise(resolve => child.once("exit", resolve));
  try {
    let out = "";
    child.stdout.on("data", chunk => { out += String(chunk); });
    const send = (message: object) => child.stdin.write(JSON.stringify({jsonrpc: "2.0", ...message}) + "\n");
    send({id: 1, method: "initialize", params: {protocolVersion: "2025-06-18", capabilities: {}, clientInfo: {name: "raw", version: "0"}}});
    send({method: "notifications/initialized"});
    send({id: 2, method: "tools/call", params: {name: "count_words", arguments: {text: "a b"}}});
    const deadline = Date.now() + timeout / 2;
    while (!/"id":2\b/.test(out)) {
      assert.ok(Date.now() < deadline, "no answer to tools/call within " + timeout / 2 + " ms: " + out.slice(0, 200));
      await new Promise(resolve => setTimeout(resolve, 20));
    }
    child.stdin.end();
    await exited;
    const lines = out.split("\n").filter(line => line !== "");
    assert.equal(lines.length, 2, out);
    for (const line of lines) assert.equal(JSON.parse(line).jsonrpc, "2.0", line);
  } finally {
    if (child.exitCode === null && child.signalCode === null) { child.kill(); await exited; }
  }
});
