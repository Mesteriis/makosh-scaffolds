import { mount } from "@vue/test-utils";
import { describe, expect, it } from "vitest";

import { CounterCard } from "@/features/counter";

describe("CounterCard", () => {
  it("shows the count and changes it with its buttons, disabled at the bounds", async () => {
    const card = mount(CounterCard, {props: {start: 0}});
    const [minus, plus] = card.findAll("button");
    expect(card.get(".counter__value").text()).toBe("0");
    expect(minus!.attributes("disabled")).toBeDefined();
    await plus!.trigger("click");
    expect(card.get(".counter__value").text()).toBe("1");
    expect(minus!.attributes("disabled")).toBeUndefined();
  });
});
