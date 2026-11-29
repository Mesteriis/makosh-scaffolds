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
