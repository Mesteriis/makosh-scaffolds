import assert from "node:assert/strict";
import { test } from "node:test";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { InMemoryTransport } from "@modelcontextprotocol/sdk/inMemory.js";
import { createServer, MAX_TEXT } from "./server.ts";

async function connected() {
  const [clientSide, serverSide] = InMemoryTransport.createLinkedPair();
  const client = new Client({name: "test", version: "0.0.0"});
  await Promise.all([createServer().connect(serverSide), client.connect(clientSide)]);
  return client;
}

test("the server lists count_words, read-only, with its input and output schemas", async () => {
  const client = await connected();
  try {
    const {tools} = await client.listTools();
    assert.deepEqual(tools.map(tool => tool.name), ["count_words"]);
    assert.equal(tools[0]!.annotations?.readOnlyHint, true);
    assert.deepEqual(tools[0]!.inputSchema.required, ["text"]);
    assert.deepEqual(Object.keys(tools[0]!.outputSchema?.properties ?? {}).sort(), ["characters", "lines", "words"]);
  } finally {
    await client.close();
  }
});

test("count_words answers with structured content and the same as text", async () => {
  const client = await connected();
  try {
    const result = await client.callTool({name: "count_words", arguments: {text: "Hello, world\nagain"}});
    assert.deepEqual(result.structuredContent, {words: 3, characters: 18, lines: 2});
    assert.deepEqual(result.content, [{type: "text", text: "{\"words\":3,\"characters\":18,\"lines\":2}"}]);
    assert.equal(result.isError, undefined);
  } finally {
    await client.close();
  }
});

test("a text that is not a string, or longer than the limit, is refused as an error result", async () => {
  const client = await connected();
  try {
    for (const text of [42, "x".repeat(MAX_TEXT + 1)]) {
      const result = await client.callTool({name: "count_words", arguments: {text}});
      assert.equal(result.isError, true, String(text).slice(0, 10));
      assert.match(JSON.stringify(result.content), /Input validation error/);
    }
  } finally {
    await client.close();
  }
});
