import { flushPromises, mount } from "@vue/test-utils";
{{^contract}}
import { describe, expect, it } from "vitest";

import { SystemHealthCard } from "@/features/system-health";
{{/contract}}
{{#contract}}
import { beforeAll, describe, expect, it } from "vitest";

import { SystemHealthCard } from "@/features/system-health";
import { client } from "@/shared/api/generated/client.gen";

// The app calls the API on its own origin; a test runs on none, so the client gets the test page's.
beforeAll(() => client.setConfig({baseUrl: location.origin}));
{{/contract}}

{{^contract}}
const answering = (status: number, body: unknown) => (async () => new Response(JSON.stringify(body), {status})) as typeof fetch;
{{/contract}}
{{#contract}}
// As the API answers: JSON, which the generated client reads by its content type.
const answering = (status: number, body: unknown) =>
  (async () => new Response(JSON.stringify(body), {status, headers: {"content-type": "application/json"}})) as typeof fetch;
{{/contract}}

describe("SystemHealthCard", () => {
  it("shows the backend's status and version", async () => {
    const card = mount(SystemHealthCard, {props: {send: answering(200, {status: "ok", version: "1.2.3"})}});
    await flushPromises();
    expect(card.get(".health").text()).toBe("ok · version 1.2.3");
  });

  it("says when the API fails", async () => {
    const card = mount(SystemHealthCard, {props: {send: answering(503, {})}});
    await flushPromises();
{{^contract}}
    expect(card.get("[role=alert]").text()).toBe("The API answered 503.");
{{/contract}}
{{#contract}}
    expect(card.get("[role=alert]").text()).toBe("The API answered 503 to /api/v1/system/health.");
{{/contract}}
  });
});
