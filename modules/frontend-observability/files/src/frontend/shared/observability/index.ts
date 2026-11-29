{{#sentry}}
import type { App } from "vue";

{{/sentry}}
import { startTracing } from "@/shared/observability/tracing";

{{#sentry}}
/** An API answer that is not a success, with the request id the backend gave it (X-Request-ID). */
export class RequestError extends Error {
  constructor(message: string, readonly requestId: string | null) {
    super(message);
    this.name = "RequestError";
  }
}

let report: ((error: Error) => void) | null = null;

/**
 * Starts the browser's telemetry: fetch tracing at once; the error reports only when VITE_SENTRY_DSN
 * was set at build time, their code then loaded apart (a build without it holds none of it). `load` replaces that
 * loading, for tests.
 */
export async function startTelemetry(app: App, load = () => import("@/shared/observability/errors")): Promise<void> {
  startTracing({{name|json}} + "-web", import.meta.env.VITE_OTEL_ENDPOINT);
  const dsn = import.meta.env.VITE_SENTRY_DSN;
  if (!dsn?.trim()) return;
  const errors = await load();
  errors.startErrors(app, dsn.trim());
  report = errors.report;
}

/** Tells of an API answer that is not a success: in the developer's console with its request id, and to Sentry. */
export function failedRequest(path: string, status: number, requestId: string | null): void {
  const message = "The API answered " + status + " to " + path + (requestId ? " (request " + requestId + ")" : "");
  console.warn(message);
  report?.(new RequestError(message, requestId));
}
{{/sentry}}
{{^sentry}}
/** Starts the browser's telemetry: fetch tracing. */
export function startTelemetry(): void {
  startTracing({{name|json}} + "-web", import.meta.env.VITE_OTEL_ENDPOINT);
}

/** Tells of an API answer that is not a success in the developer's console, with its request id. */
export function failedRequest(path: string, status: number, requestId: string | null): void {
  console.warn("The API answered " + status + " to " + path + (requestId ? " (request " + requestId + ")" : ""));
}
{{/sentry}}
