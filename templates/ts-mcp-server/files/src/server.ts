import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { z } from "zod";
import { countWords } from "./core/words.ts";

/** The longest text count_words counts, in UTF-16 code units as zod counts them; a longer one is refused. */
export const MAX_TEXT = 100_000;

/** The MCP server: its tools over the logic in src/core/. The transport is the caller's (main.ts, or a test's). */
export function createServer(): McpServer {
  const server = new McpServer({name: {{name|json}}, version: "0.1.0"}, {
    instructions: "count_words counts the words, characters and lines of a text.",
  });
  server.registerTool("count_words", {
    title: "Count words",
    description: "Counts the words, characters and lines of a text.",
    inputSchema: {text: z.string().max(MAX_TEXT).describe("The text to count")},
    outputSchema: {words: z.number().int(), characters: z.number().int(), lines: z.number().int()},
    annotations: {readOnlyHint: true, openWorldHint: false},
  }, async ({text}) => {
    const counted = countWords(text);
    return {content: [{type: "text", text: JSON.stringify(counted)}], structuredContent: counted};
  });
  return server;
}
