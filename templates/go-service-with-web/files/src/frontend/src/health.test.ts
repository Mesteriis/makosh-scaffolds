import { describe, expect, it } from "vitest";
import { readHealth } from "./health.ts";

describe("readHealth", () => {
  it("accepts the API's ok answer", () => {
    expect(readHealth({status: "ok"})).toEqual({status: "ok"});
  });
  it("treats anything else as unreachable", () => {
    for (const body of [null, "ok", {status: "down"}, []]) expect(readHealth(body).status).toBe("unreachable");
  });
});
