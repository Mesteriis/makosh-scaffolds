import assert from "node:assert/strict";
import { test } from "node:test";
import { greeting } from "../src/core/greeting.ts";

test("a name is greeted by name, a blank one without", () => {
  assert.equal(greeting(" Ada "), "Hello, Ada!");
  assert.equal(greeting("  "), "Hello!");
});
