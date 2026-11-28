import assert from "node:assert/strict";
import { test } from "node:test";
import { countWords } from "./words.ts";

test("counts words in any script, characters as code points and lines", () => {
  assert.deepEqual(countWords("Hello, world"), {words: 2, characters: 12, lines: 1});
  assert.deepEqual(countWords("Привет, мир\nи всем"), {words: 4, characters: 18, lines: 2});
  assert.deepEqual(countWords("don't stop — well-known 42"), {words: 4, characters: 26, lines: 1});
  assert.deepEqual(countWords("👋🏽 hi"), {words: 1, characters: 5, lines: 1});
});

test("an empty text has nothing, a blank one has its lines only", () => {
  assert.deepEqual(countWords(""), {words: 0, characters: 0, lines: 0});
  assert.deepEqual(countWords("\n\n"), {words: 0, characters: 2, lines: 3});
});
