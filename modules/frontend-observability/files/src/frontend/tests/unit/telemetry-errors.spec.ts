import { createTransport } from "@sentry/vue";
import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp } from "vue";

import { failedRequest, RequestError, startTelemetry } from "@/shared/observability";
import { flush, report, scrubbed, startErrors } from "@/shared/observability/errors";

// Made up, and built from parts so that nothing here reads as a real DSN: the host does not exist, and the transport
// below keeps the envelopes instead of sending them.
const DSN = "https://" + "publickey" + "@sentry.example.invalid/42";
const COOKIE = "cookie-value-7";
const TOKEN = "token-value-9";
type Errors = typeof import("@/shared/observability/errors");
const app = () => createApp({});

afterEach(() => {
  vi.unstubAllEnvs();
  vi.restoreAllMocks();
});

describe("the browser's error reports", () => {
  it("are not loaded without VITE_SENTRY_DSN, and a failed request is only told in the console", async () => {
    vi.stubEnv("VITE_SENTRY_DSN", "");
    vi.stubEnv("VITE_OTEL_ENDPOINT", "");
    const load = vi.fn<() => Promise<Errors>>();
    const warn = vi.spyOn(console, "warn").mockImplementation(() => {});
    await startTelemetry(app(), load);
    failedRequest("/api/v1/system/health", 503, "req-123");
    expect(load).not.toHaveBeenCalled();
    expect(warn).toHaveBeenCalledWith("The API answered 503 to /api/v1/system/health (request req-123)");
  });

  it("are loaded with VITE_SENTRY_DSN, and get the failed request with its request id", async () => {
    vi.stubEnv("VITE_SENTRY_DSN", DSN);
    vi.stubEnv("VITE_OTEL_ENDPOINT", "");
    vi.spyOn(console, "warn").mockImplementation(() => {});
    const errors = {startErrors: vi.fn(), report: vi.fn()};
    await startTelemetry(app(), async () => errors as unknown as Errors);
    failedRequest("/api/v1/system/health", 503, "req-123");
    expect(errors.startErrors).toHaveBeenCalledWith(expect.anything(), DSN);
    expect(errors.report).toHaveBeenCalledWith(new RequestError("The API answered 503 to /api/v1/system/health (request req-123)", "req-123"));
  });

  it("drop a request's cookies and its Authorization and Cookie headers", () => {
    const event = {request: {
      url: "https://app.example.invalid/",
      cookies: {session: COOKIE},
      headers: {"Authorization": "Bearer " + TOKEN, "Cookie": "session=" + COOKIE, "User-Agent": "test"},
    }};
    expect(scrubbed(event)).toEqual({request: {url: "https://app.example.invalid/", headers: {"User-Agent": "test"}}});
  });

  it("send an event tagged with the request id, without the page's cookie or any user", async () => {
    document.cookie = "session=" + COOKIE;
    const sent: string[] = [];
    startErrors(app(), DSN, options => createTransport(options, async request => {
      sent.push(typeof request.body === "string" ? request.body : new TextDecoder().decode(request.body));
      return {statusCode: 200};
    }));
    report(new RequestError("The API answered 503 to /api/v1/system/health (request req-123)", "req-123"));
    await flush(1000);
    const events = sent.filter(envelope => envelope.includes("\"type\":\"event\""));
    expect(events).toHaveLength(1);
    expect(events[0]).toContain("\"request_id\":\"req-123\"");
    expect(events[0]).not.toContain(COOKIE);
    expect(events[0]).not.toContain(TOKEN);
    expect(events[0]).not.toContain("\"user\":");
  });
});
