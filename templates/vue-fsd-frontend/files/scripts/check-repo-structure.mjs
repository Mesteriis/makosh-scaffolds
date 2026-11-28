// Checks the repository layout of docs/adr/0001-repository-layout.md over the files Git tracks or would add.
// Prints each misplaced path with the rule it breaks and exits with 1; exits with 0 when every path fits. Ignored
// files (.gitignore) are not looked at. Node.js and Git only: `make layout`, part of `make check`.
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { join } from "node:path";

const rootFiles = new Set([
  ".editorconfig", ".env.example", ".gitattributes", ".gitignore", "AGENTS.md", "CHANGELOG.md", "CLAUDE.md",
  "CODE_OF_CONDUCT.md", "CONTRIBUTING.md", "LICENSE", "Makefile", "README.md", "README.ru.md", "SECURITY.md",
  "THIRD_PARTY_NOTICES.md",
  // CI of the forge the project lives on.
  ".gitlab-ci.yml", "azure-pipelines.yml",
]);
const rootFolders = new Set(["docs", "docker", "scripts", "specs", "src", ".github", ".gitea"]);
// The app's own files next to its layers.
const appFiles = new Set(["Makefile", "package.json", "package-lock.json", "index.html", "env.d.ts", "tsconfig.json",
  "vite.config.ts", "eslint.config.js"]);
const layers = new Set(["app", "pages", "widgets", "features", "entities", "shared"]);

/** The rule a path breaks, or null when it fits the layout. */
export function misplaced(path) {
  const parts = path.split("/");
  if (parts.length === 1) return rootFiles.has(path) ? null : "the root holds only the project's own files; code goes to src/frontend/";
  const top = parts[0];
  if (!rootFolders.has(top)) return "no folder " + top + "/ in the layout";
  if (top === "src") {
    if (parts[1] !== "frontend") return "src/ holds the app only, in src/frontend/";
    const entry = parts[2] ?? "";
    if (parts.length === 3) return appFiles.has(entry) ? null : "src/frontend/ holds its configs, tests/, public/ and the layers app, pages, widgets, features, entities, shared";
    if (entry === "tests") return /\.spec\.ts$/.test(path) ? null : "src/frontend/tests/ holds *.spec.ts files";
    if (entry === "public") return null;
    if (!layers.has(entry)) return "no layer " + entry + "/ in Feature-Sliced Design (app, pages, widgets, features, entities, shared)";
    // pages, widgets, features and entities are cut into slices: a file belongs to a slice, not to the layer itself.
    if (["pages", "widgets", "features", "entities"].includes(entry) && parts.length === 4) return entry + "/ holds slices, each a folder with its index.ts";
    return null;
  }
  if (/\.(?:ts|vue|js|tsx)$/.test(path) && top !== "scripts") return "code lives in src/frontend/ or scripts/";
  return null;
}

let root;
try { root = execFileSync("git", ["rev-parse", "--show-toplevel"], {encoding: "utf8"}).trim(); }
catch { console.error("check-repo-structure: run it inside the project's Git repository"); process.exit(2); }
const paths = execFileSync("git", ["ls-files", "-z", "--cached", "--others", "--exclude-standard"], {cwd: root, encoding: "utf8"})
  .split("\0").filter(Boolean);
const problems = paths.flatMap(path => { const rule = misplaced(path); return rule ? [path + ": " + rule] : []; });
// Every slice of pages, widgets, features and entities has its public API.
const slices = new Set(paths.flatMap(path => /^src\/frontend\/(pages|widgets|features|entities)\/([^/]+)\/.+/.exec(path)?.slice(1, 3).join("/") ?? []));
for (const slice of slices) if (!paths.includes("src/frontend/" + slice + "/index.ts")) problems.push("src/frontend/" + slice + ": a slice is used through its index.ts, which is missing");
// A slice is used from outside only through its index.ts ("@/<layer>/<slice>"), and the slices of one layer do not import
// each other; inside its own slice a file imports what it likes. (Which layer may import which is ESLint's rule.)
const sliced = new Set(["pages", "widgets", "features", "entities"]);
const specifiers = text => [...text.matchAll(/(?:\bfrom\s*|\bimport\s*\(\s*|\bimport\s+)["']([^"']+)["']/g)].map(match => match[1]);
export function sliceRule(file, specifier) {
  const own = /^src\/frontend\/([^/]+)\/([^/]+)\//.exec(file);
  const target = /^@\/([^/]+)\/([^/]+)(\/.+)?$/.exec(specifier);
  if (!target || !sliced.has(target[1])) return null;
  const inside = own && own[1] === target[1] && own[2] === target[2];
  if (inside) return null;
  if (own && own[1] === target[1]) return "slices of " + target[1] + "/ do not import each other (" + own[2] + " imports " + target[2] + ")";
  if (target[3]) return "import " + target[1] + "/" + target[2] + " through its index.ts: @/" + target[1] + "/" + target[2];
  return null;
}
for (const file of paths.filter(path => /^src\/frontend\/.+\.(?:ts|vue)$/.test(path) && !path.startsWith("src/frontend/tests/"))) {
  let text = "";
  try { text = readFileSync(join(root, file), "utf8"); } catch { continue; }
  for (const specifier of specifiers(text)) { const rule = sliceRule(file, specifier); if (rule) problems.push(file + ": " + rule); }
}
for (const line of problems) console.error(line);
process.exitCode = problems.length ? 1 : 0;
