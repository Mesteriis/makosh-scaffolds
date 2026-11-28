// Checks the layout of docs/adr/0001-repository-layout.md over the files Git tracks or would add, and hacs.json, which
// HACS reads before it installs the card. Prints each problem with the rule it breaks and exits with 1; exits with 0
// when everything fits. Ignored files (.gitignore) are not looked at. Node.js and Git only: `make layout`, part of
// `make check`. Whether dist/ is the build of src/card/ is checked by the card's own `npm run check`.
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";

const rootFiles = new Set([
  ".editorconfig", ".env.example", ".gitattributes", ".gitignore", "AGENTS.md", "CHANGELOG.md", "CLAUDE.md", "CODE_OF_CONDUCT.md",
  "CONTRIBUTING.md", "LICENSE", "Makefile", "README.md", "README.ru.md", "SECURITY.md", "THIRD_PARTY_NOTICES.md",
  "hacs.json",
  // CI of the forge the project lives on.
  ".gitlab-ci.yml", "azure-pipelines.yml",
]);
const rootFolders = new Set(["dist", "docs", "scripts", "specs", "src", ".github", ".gitea"]);
const cardFiles = new Set(["Makefile", "package.json", "package-lock.json", "tsconfig.json", "vitest.config.ts", "build.mjs"]);
// hacs.json's keys (hacs.xyz, "General"): name is required, the rest are optional.
const hacsKeys = new Set(["name", "content_in_root", "zip_release", "filename", "hide_default_branch", "country",
  "homeassistant", "hacs", "persistent_directory"]);

/** The rule a path breaks, or null when it fits the layout. */
export function misplaced(path, filename) {
  const parts = path.split("/");
  if (parts.length === 1) return rootFiles.has(path) ? null : "the root holds only the project's own files; code goes to src/card/";
  const top = parts[0];
  if (!rootFolders.has(top)) return "no folder " + top + "/ in the layout";
  if (top === "dist") return path === "dist/" + filename ? null : "dist/ holds only the built card, " + filename;
  if (top === "src") {
    if (parts[1] !== "card") return "src/ holds the card only, in src/card/";
    if (parts.length === 3) return cardFiles.has(parts[2]) || /\.ts$/.test(parts[2]) ? null : "src/card/ holds the card's .ts files, its configs and tests/";
    if (parts[2] === "tests") return /\.spec\.ts$/.test(path) || /^src\/card\/tests\/__snapshots__\/[^/]+\.snap$/.test(path) ? null : "src/card/tests/ holds *.spec.ts files and Vitest's __snapshots__/";
    return "src/card/ is flat: its .ts files and tests/";
  }
  if (/\.(?:ts|js|mjs)$/.test(path) && top !== "scripts") return "code lives in src/card/ or scripts/; dist/ holds its build";
  return null;
}

let root;
try { root = execFileSync("git", ["rev-parse", "--show-toplevel"], {encoding: "utf8"}).trim(); }
catch { console.error("check-repo-structure: run it inside the project's Git repository"); process.exit(2); }
const paths = execFileSync("git", ["ls-files", "-z", "--cached", "--others", "--exclude-standard"], {cwd: root, encoding: "utf8"})
  .split("\0").filter(path => path && existsSync(join(root, path)));
const problems = [];
let hacs = null;
if (!paths.includes("hacs.json")) problems.push("hacs.json: missing: HACS reads the card's name and file from it");
else {
  try { hacs = JSON.parse(readFileSync(join(root, "hacs.json"), "utf8")); }
  catch (error) { problems.push("hacs.json: not valid JSON: " + error.message); }
}
if (hacs !== null && (typeof hacs !== "object" || Array.isArray(hacs))) { problems.push("hacs.json: not a JSON object"); hacs = null; }
if (hacs) {
  if (typeof hacs.name !== "string" || !hacs.name.trim()) problems.push("hacs.json: name is required");
  const unknown = Object.keys(hacs).filter(key => !hacsKeys.has(key)).sort();
  if (unknown.length) problems.push("hacs.json: HACS knows no key " + unknown.join(", "));
  if (typeof hacs.filename !== "string" || !/^[a-z0-9-]+\.js$/.test(hacs.filename)) problems.push("hacs.json: filename names the built card, such as my-card.js");
  else if (!paths.includes("dist/" + hacs.filename)) problems.push("dist/" + hacs.filename + ": missing: HACS installs the card from it; run make build and commit it");
  if (hacs.content_in_root) problems.push("hacs.json: content_in_root is off: the card is built into dist/");
}
const filename = typeof hacs?.filename === "string" ? hacs.filename : "<filename>.js";
for (const path of paths) { const rule = misplaced(path, filename); if (rule) problems.push(path + ": " + rule); }
for (const problem of problems) console.error(problem);
process.exit(problems.length ? 1 : 0);
