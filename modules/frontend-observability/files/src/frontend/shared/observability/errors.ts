import * as Sentry from "@sentry/vue";
import type { App } from "vue";

type Request = {cookies?: unknown; headers?: Record<string, string>};

/** What Sentry collects (sentry 11; sendDefaultPii is gone): no user, cookies, request headers, bodies, URL query
 * parameters or local variables. */
export const QUIET: Sentry.BrowserOptions["dataCollection"] = {
  userInfo: false,
  cookies: false,
  httpHeaders: {request: false},
  httpBodies: [],
  urlQueryParams: false,
  stackFrameVariables: false,
};

/** An event without what Sentry may not keep of a request: its cookies and its Authorization and Cookie headers. */
export function scrubbed<E extends {request?: Request}>(event: E): E {
  const request = event.request;
  if (!request) return event;
  const headers = Object.fromEntries(Object.entries(request.headers ?? {})
    .filter(([name]) => !["authorization", "cookie"].includes(name.toLowerCase())));
  const kept: Request = {...request, headers};
  delete kept.cookies;
  return {...event, request: kept};
}

/**
 * Sends the app's errors to Sentry at `dsn`: no user data (QUIET), no Session Replay, no Sentry tracing
 * (OpenTelemetry traces the requests); an error that carries the request id of a failed API answer is tagged
 * request_id, which leads to the backend's logs and trace. `transport` replaces the network, for tests.
 */
export function startErrors(app: App, dsn: string, transport?: Sentry.BrowserOptions["transport"]): void {
  Sentry.init({
    app,
    dsn,
    dataCollection: QUIET,
    tracesSampleRate: 0,
    ...(transport ? {transport} : {}),
    beforeSend(event, hint) {
      const requestId = (hint.originalException as {requestId?: unknown} | undefined)?.requestId;
      const tagged = typeof requestId === "string" ? {...event, tags: {...event.tags, request_id: requestId}} : event;
      return scrubbed(tagged);
    },
  });
}

/** Reports an error; Sentry keeps it until it is sent. */
export function report(error: Error): void {
  Sentry.captureException(error);
}

/** Sends what is queued, waiting at most `within` milliseconds. */
export function flush(within: number): Promise<boolean> {
  return Sentry.flush(within);
}
