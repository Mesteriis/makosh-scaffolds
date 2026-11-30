{{^contract}}
{{#telemetry}}
import { failedRequest } from "@/shared/observability";

{{/telemetry}}
/** An answer of the API: its JSON, or why there is none. */
export type ApiResult<T> = {ok: true; data: T} | {ok: false; error: string};

/** GET of a path of the API (same origin: Vite's proxy in development, nginx's in the image). */
export async function getJson<T>(path: string, send: typeof fetch = fetch): Promise<ApiResult<T>> {
  try {
    const response = await send(path, {headers: {accept: "application/json"}});
{{^telemetry}}
    if (!response.ok) return {ok: false, error: "The API answered " + response.status + "."};
{{/telemetry}}
{{#telemetry}}
    if (!response.ok) {
      failedRequest(path, response.status, response.headers.get("x-request-id"));
      return {ok: false, error: "The API answered " + response.status + "."};
    }
{{/telemetry}}
    return {ok: true, data: await response.json() as T};
  } catch {
    return {ok: false, error: "The API could not be reached."};
  }
}
{{/contract}}
{{#contract}}
import type { ApiError, ErrorCode } from "@/shared/api/generated";
{{#telemetry}}
import { failedRequest } from "@/shared/observability";
{{/telemetry}}

/** An answer of the API: its data, or why there is none — the ApiError's text and code, and the request's id. */
export type ApiResult<T> = {ok: true; data: T} | {ok: false; error: string; code: ErrorCode | null; requestId: string | null};

type Call<T> = Promise<{data?: T; error?: unknown; response?: Response}>;

function apiError(body: unknown): ApiError | null {
  if (typeof body !== "object" || body === null) return null;
  const {code, message} = body as Record<string, unknown>;
  return typeof code === "string" && typeof message === "string" ? body as ApiError : null;
}

/**
 * The result of a call of the generated client (shared/api/generated, docs/adr/0009). An error of the API is an
 * ApiError; a body that is none (an unknown path, a proxy's page) gives the status, no answer at all says so.
 */
export async function settled<T>(call: Call<T>, path: string): Promise<ApiResult<T>> {
  try {
    const {data, error: body, response} = await call;
    // The client gives no response, and no exception, when the network fails.
    if (response === undefined) return {ok: false, error: "The API could not be reached.", code: null, requestId: null};
    if (response.ok && data !== undefined) return {ok: true, data};
    const status = response.status;
    const known = apiError(body);
    const requestId = known?.request_id ?? response.headers.get("x-request-id") ?? null;
{{#telemetry}}
    failedRequest(path, status, requestId);
{{/telemetry}}
    const error = known?.message ?? "The API answered " + status + " to " + path + ".";
    return {ok: false, error, code: known?.code ?? null, requestId};
  } catch {
    return {ok: false, error: "The API could not be reached.", code: null, requestId: null};
  }
}
{{/contract}}
