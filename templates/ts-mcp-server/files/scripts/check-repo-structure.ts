// Checks the layout of docs/adr/0001-repository-layout.md over the files Git tracks or would add: where files live,
// that src/core/ imports neither the MCP SDK nor Node.js, and that the server writes nothing to stdout, which carries
// the MCP messages. Prints each problem with the rule it breaks and exits with 1; exits with 0 when everything fits.
// Ignored files (.gitignore) are not looked at. Node.js and Git only: `make layout`, part of `make check`.
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { dirname, join, posix } from "node:path";

const rootFiles = new Set([
  ".editorconfig", ".gitattributes", ".gitignore", "AGENTS.md", "CHANGELOG.md", "CLAUDE.md", "CODE_OF_CONDUCT.md",
  "CONTRIBUTING.md", "LICENSE", "Makefile", "README.md", "README.ru.md", "SECURITY.md", "THIRD_PARTY_NOTICES.md",
  "package.json", "package-lock.json", "tsconfig.json", "tsconfig.core.json", ".nvmrc", ".env.example",
  // Written by `claude mcp add --scope project`.
  ".mcp.json",
  // CI of the forge the project lives on.
  ".gitlab-ci.yml", "azure-pipelines.yml",
]);
const rootFolders = new Set(["docker", "docs", "scripts", "specs", "src", ".github", ".gitea"]);

/** The layout rule a path breaks, or null when it fits. */
export function misplaced(path: string): string | null {
  const parts = path.split("/");
  if (parts.length === 1) return rootFiles.has(path) ? null : "the root holds only the project's own files; code goes to src/";
  const top = parts[0]!;
  if (!rootFolders.has(top)) return "no folder " + top + "/ in the layout";
  if (/\.(?:ts|mts|cts|js|mjs|cjs)$/.test(path) && top !== "src" && top !== "scripts") return "code lives in src/ or scripts/";
  // tsc and node --test read src/**/*.ts: another extension would skip the type check, these rules and the tests.
  if (top === "src" && /\.(?:mts|cts|js|mjs|cjs)$/.test(path)) return "src/ holds .ts files: tsc and the tests read only those";
  return null;
}

/** The modules a file imports or re-exports, static and dynamic. */
const specifiers = (text: string) => [...text.matchAll(/(?:\bfrom\s*|\bimport\s*\(\s*|\bimport\s+)["']([^"']+)["']/g)].map(match => match[1]!);
/**
 * A direct write to stdout outside a comment: the console methods Node.js prints to stdout, called or indexed, and
 * process.stdout, the stdout of node:process or file descriptor 1. An alias (`const c = console; c.log(…)`) is left to
 * review and to the stdio test, which reads what the server writes.
 */
const methods = "log|info|debug|dir|dirxml|table|count|countReset|group|groupCollapsed|groupEnd|time|timeEnd|timeLog";
const stdout = new RegExp(String.raw`^(?!\s*(?:\/\/|\*)).*(?:\bconsole\s*(?:\.\s*(?:${methods})\b|\[\s*["'\`](?:${methods})["'\`]\s*\])`
  + String.raw`|\bprocess\s*(?:\.\s*stdout\b|\[\s*["'\`]stdout["'\`]\s*\])|\{[^}]*\bstdout\b[^}]*\}\s*(?:=\s*process\b|from\s*["']node:process["'])|\bwriteSync\s*\(\s*1\s*,)`, "m");

let root: string;
try { root = execFileSync("git", ["rev-parse", "--show-toplevel"], {encoding: "utf8"}).trim(); }
catch { console.error("check-repo-structure: run it inside the project's Git repository"); process.exit(2); }
const paths = execFileSync("git", ["ls-files", "-z", "--cached", "--others", "--exclude-standard"], {cwd: root, encoding: "utf8"})
  .split("\0").filter(path => path && existsSync(join(root, path)));
const problems = paths.flatMap(path => { const rule = misplaced(path); return rule ? [path + ": " + rule] : []; });
for (const path of paths.filter(path => /^src\/.+\.ts$/.test(path))) {
  const text = readFileSync(join(root, path), "utf8");
  // A test of src/core/ runs on node:test: the rule is for the logic itself.
  if (path.startsWith("src/core/") && !path.endsWith(".test.ts")) {
    for (const specifier of specifiers(text)) {
      const relative = specifier.startsWith("./") || specifier.startsWith("../");
      if (!relative || !posix.join(dirname(path), specifier).startsWith("src/core/"))
        problems.push(path + ": src/core/ imports only src/core/ (" + specifier + "); the SDK and Node.js belong to src/server.ts and src/main.ts");
    }
  }
  if (!path.endsWith(".test.ts") && stdout.test(text))
    problems.push(path + ": stdout carries the MCP messages; log with console.error");
}
for (const problem of problems) console.error(problem);
process.exit(problems.length ? 1 : 0);
