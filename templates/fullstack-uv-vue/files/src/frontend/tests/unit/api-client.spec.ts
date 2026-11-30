import { beforeAll, describe, expect, it } from "vitest";

import { getHealth } from "@/entities/system";
import { client } from "@/shared/api/generated/client.gen";

// The app calls the API on its own origin; a test runs on none, so the client gets the test page's.
beforeAll(() => client.setConfig({baseUrl: location.origin}));

// The generated client (shared/api/generated) over a stand-in for the network: what each kind of answer becomes.
const answering = (status: number, body: string, headers: Record<string, string> = {}) =>
  (async () => new Response(body, {status, headers: {"content-type": "application/json", ...headers}})) as typeof fetch;

describe("the API's client", () => {
  it("gives the data of a success", async () => {
    expect(await getHealth(answering(200, JSON.stringify({status: "ok", version: "1.2.3"})))).toEqual(
      {ok: true, data: {status: "ok", version: "1.2.3"}});
  });

  it("gives an ApiError's text, code and request id", async () => {
    const body = {code: "internal_error", message: "Something went wrong on our side.", retryable: false, request_id: "req-9"};
    expect(await getHealth(answering(500, JSON.stringify(body)))).toEqual(
      {ok: false, error: "Something went wrong on our side.", code: "internal_error", requestId: "req-9"});
  });

  it("gives the status of an answer that is no ApiError, with the request id of its header", async () => {
    expect(await getHealth(answering(404, JSON.stringify({detail: "Not Found"}), {"x-request-id": "req-4"}))).toEqual(
      {ok: false, error: "The API answered 404 to /api/v1/system/health.", code: null, requestId: "req-4"});
  });

  it("says when there is no answer", async () => {
    const offline = (async () => { throw new TypeError("Failed to fetch"); }) as typeof fetch;
    expect(await getHealth(offline)).toEqual(
      {ok: false, error: "The API could not be reached.", code: null, requestId: null});
  });
});
