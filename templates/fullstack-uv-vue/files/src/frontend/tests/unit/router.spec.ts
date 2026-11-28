import { describe, expect, it } from "vitest";
import { createMemoryHistory } from "vue-router";

import { createAppRouter } from "@/app/router";

describe("the router", () => {
  it("knows the home page and sends unknown paths to not-found", async () => {
    const router = createAppRouter(createMemoryHistory());
    await router.push("/");
    expect(router.currentRoute.value.name).toBe("home");
    await router.push("/no/such/page");
    expect(router.currentRoute.value.name).toBe("not-found");
  });
});
