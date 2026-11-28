import assert from "node:assert/strict";
import { readdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join, relative, resolve } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

// src/core and src/ui hold no host code: BB's SDK, Node.js, Electron and Tauri stay in src/adapters and the entries.
const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const forbidden = /^(?:node:|@get-bb\/|electron|@tauri-apps\/)/;
const files = (dir: string): string[] => readdirSync(dir).flatMap(name => {
  const path = join(dir, name);
  return statSync(path).isDirectory() ? files(path) : /\.tsx?$/.test(name) ? [path] : [];
});
const specifiers = (source: string) => [...source.matchAll(/(?:\bfrom\s*|\bimport\s*\(\s*|\bimport\s+)["']([^"']+)["']/g)].map(match => match[1] ?? "");

for (const layer of ["core", "ui"]) {
  test("src/" + layer + " imports no host code", () => {
    let base: string;
    try { base = join(root, "src", layer); statSync(base); } catch { return; }
    const found = files(base).flatMap(file => specifiers(readFileSync(file, "utf8"))
      .filter(spec => forbidden.test(spec)).map(spec => relative(root, file) + " → " + spec));
    assert.deepEqual(found, []);
  });
}
