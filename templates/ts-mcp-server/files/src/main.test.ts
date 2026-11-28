import assert from "node:assert/strict";
import { spawn, type ChildProcess } from "node:child_process";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";

const main = fileURLToPath(new URL("./main.ts", import.meta.url));
// A server that does not answer, or does not end, fails its test within this time. The tests end the server's
// process with SIGKILL whatever happens — a failed assertion, a timeout, a server that ignores SIGTERM or the end of
// its stdin — so the run never hangs and leaves nothing running.
const timeout = 10_000;
/** Waits for `promise` at most `ms`; past that, fails with `what`. */
const within = <T>(promise: Promise<T>, ms: number, what: string) => Promise.race([promise,
  new Promise<never>((_, reject) => setTimeout(() => reject(new Error(what + " within " + ms + " ms")), ms).unref())]);
const killHard = (pid: number | null | undefined) => { if (pid) try { process.kill(pid, "SIGKILL"); } catch { /* gone */ } };

test("main.ts serves count_words over stdio to an MCP client and logs to stderr", {timeout}, async t => {
  const transport = new StdioClientTransport({command: process.execPath, args: [main], stderr: "pipe"});
  let log = "";
  transport.stderr?.on("data", chunk => { log += String(chunk); });
  const client = new Client({name: "test", version: "0.0.0"});
  const requests = {signal: t.signal, timeout: timeout / 2};
  let pid: number | null = null;
  t.signal.addEventListener("abort", () => killHard(pid ?? transport.pid));
  try {
    await client.connect(transport, requests);
    pid = transport.pid;
    const result = await client.callTool({name: "count_words", arguments: {text: "one two three"}}, undefined, requests);
    assert.deepEqual(result.structuredContent, {words: 3, characters: 13, lines: 1});
    assert.match(log, /is running on stdio/);
  } finally {
    pid ??= transport.pid;
    // close() ends stdin, then sends SIGTERM, then SIGKILL; within the limit, and a server it left is killed.
    await within(client.close(), timeout / 2, "the client did not close").catch(() => {});
    killHard(pid);
  }
});

// The SDK's client skips a line that is not JSON, so it cannot tell a stray write: this reads stdout itself.
test("everything main.ts writes to stdout is an MCP message, and it ends when its stdin does", {timeout}, async t => {
  const child: ChildProcess = spawn(process.execPath, [main], {stdio: ["pipe", "pipe", "ignore"]});
  const exited = new Promise(resolve => child.once("exit", resolve));
  t.signal.addEventListener("abort", () => child.kill("SIGKILL"));
  try {
    let out = "";
    child.stdout!.on("data", chunk => { out += String(chunk); });
    const send = (message: object) => child.stdin!.write(JSON.stringify({jsonrpc: "2.0", ...message}) + "\n");
    send({id: 1, method: "initialize", params: {protocolVersion: "2025-06-18", capabilities: {}, clientInfo: {name: "raw", version: "0"}}});
    send({method: "notifications/initialized"});
    send({id: 2, method: "tools/call", params: {name: "count_words", arguments: {text: "a b"}}});
    const deadline = Date.now() + timeout / 3;
    while (!/"id":2\b/.test(out)) {
      assert.ok(Date.now() < deadline, "no answer to tools/call within " + timeout / 3 + " ms: " + out.slice(0, 200));
      await new Promise(resolve => setTimeout(resolve, 20));
    }
    child.stdin!.end();
    await within(exited, timeout / 3, "the server did not end when its stdin did");
    const lines = out.split("\n").filter(line => line !== "");
    assert.equal(lines.length, 2, out);
    for (const line of lines) assert.equal(JSON.parse(line).jsonrpc, "2.0", line);
  } finally {
    // A test needs no courtesy: SIGKILL cannot be caught or ignored.
    if (child.exitCode === null && child.signalCode === null) { child.kill("SIGKILL"); await exited; }
  }
});
