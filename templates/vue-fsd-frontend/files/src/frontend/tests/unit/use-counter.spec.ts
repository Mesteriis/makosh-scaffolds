import { describe, expect, it } from "vitest";

import { useCounter } from "@/features/counter";
import { clamp } from "@/shared/lib";

describe("useCounter", () => {
  it("counts within its bounds", () => {
    const counter = useCounter(9, {min: 0, max: 10});
    counter.increment();
    counter.increment();
    expect(counter.count.value).toBe(10);
    expect(counter.atMax.value).toBe(true);
    counter.decrement();
    expect(counter.count.value).toBe(9);
  });

  it("starts inside the bounds even when asked to start outside", () => {
    expect(useCounter(-3).count.value).toBe(0);
    expect(clamp(42, 0, 10)).toBe(10);
  });
});
