import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { createServer } from "./server.ts";

// stdout carries the MCP messages: anything else goes to stderr, which clients show as the server's log.
// Ctrl-C, or docker stop with node as PID 1: the server ends at once rather than at the kill.
for (const signal of ["SIGINT", "SIGTERM"] as const) process.on(signal, () => process.exit(0));
try {
  await createServer().connect(new StdioServerTransport());
  console.error({{name|json}} + " is running on stdio");
} catch (error) {
  console.error(error);
  process.exit(1);
}
