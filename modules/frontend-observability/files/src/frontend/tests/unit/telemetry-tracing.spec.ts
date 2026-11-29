import { InMemorySpanExporter, SimpleSpanProcessor } from "@opentelemetry/sdk-trace";
import { describe, expect, it, vi } from "vitest";

import { startTracing } from "@/shared/observability/tracing";

// The network is a stub: it keeps each request's address and headers and answers 200. It is in place before tracing
// starts, as the instrumentation wraps the fetch it finds then. One provider for the file: the API keeps the first.
const requests: {url: string; headers: Headers}[] = [];
vi.stubGlobal("fetch", async (input: string | URL | Request, init?: RequestInit) => {
  requests.push({url: input instanceof Request ? input.url : String(input), headers: new Headers(init?.headers)});
  return new Response("{}", {status: 200, headers: {"content-type": "application/json"}});
});
const spans = new InMemorySpanExporter();
const provider = startTracing("app-web", "", [new SimpleSpanProcessor({exporter: spans})]);

describe("the browser's tracing", () => {
  it("sends the W3C trace context with a request to the API, in the trace of the request's span", async () => {
    await fetch("/api/v1/system/health");
    await vi.waitFor(() => expect(spans.getFinishedSpans()).toHaveLength(1));
    const traceparent = requests[0]!.headers.get("traceparent") ?? "";
    expect(traceparent).toMatch(/^00-[0-9a-f]{32}-[0-9a-f]{16}-01$/);
    expect(traceparent.split("-")[1]).toBe(spans.getFinishedSpans()[0]!.spanContext().traceId);
  });

  it("sends no trace context to another origin", async () => {
    await fetch("https://elsewhere.example.invalid/data");
    expect(requests.at(-1)!.headers.get("traceparent")).toBeNull();
  });

  it("exports nothing without VITE_OTEL_ENDPOINT", async () => {
    await provider.forceFlush();
    expect(requests.map(request => request.url)).toEqual(["http://localhost:3000/api/v1/system/health", "https://elsewhere.example.invalid/data"]);
  });
});
