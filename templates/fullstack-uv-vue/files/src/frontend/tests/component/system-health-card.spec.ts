import { flushPromises, mount } from "@vue/test-utils";
import { describe, expect, it } from "vitest";

import { SystemHealthCard } from "@/features/system-health";

const answering = (status: number, body: unknown) => (async () => new Response(JSON.stringify(body), {status})) as typeof fetch;

describe("SystemHealthCard", () => {
  it("shows the backend's status and version", async () => {
    const card = mount(SystemHealthCard, {props: {send: answering(200, {status: "ok", version: "1.2.3"})}});
    await flushPromises();
    expect(card.get(".health").text()).toBe("ok · version 1.2.3");
  });

  it("says when the API fails", async () => {
    const card = mount(SystemHealthCard, {props: {send: answering(503, {})}});
    await flushPromises();
    expect(card.get("[role=alert]").text()).toBe("The API answered 503.");
  });
});
