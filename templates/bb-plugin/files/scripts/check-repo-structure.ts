// Checks the repository layout of docs/adr/0001-repository-layout.md over the files Git tracks or would add.
// Prints each misplaced path with the rule it breaks and exits with 1; exits with 0 when every path fits. Ignored
// files (.gitignore) are not looked at. Node.js and Git only: `npm run check` runs it first.
import { execFileSync } from "node:child_process";

const rootFiles = new Set([
  ".editorconfig", ".gitattributes", ".gitignore", "AGENTS.md", "CHANGELOG.md", "CLAUDE.md", "CODE_OF_CONDUCT.md",
  "CONTRIBUTING.md", "LICENSE", "Makefile", "PLUGIN_OVERVIEW.md", "README.md", "README.ru.md", "SECURITY.md",
  "THIRD_PARTY_NOTICES.md", "package.json", "package-lock.json", "tsconfig.json", "eslint.config.js",
  // The plugin's entries, where BB's package.json fields point.
  "app.tsx", "server.ts", "host.ts",
  // CI of the forge the project lives on.
  ".gitlab-ci.yml", "azure-pipelines.yml",
]);
const rootFolders = new Set(["src", "tests", "docs", "scripts", "specs", ".github", ".gitea"]);
const layers = new Set(["core", "adapters", "ui"]);

/** The rule a path breaks, or null when it fits the layout. */
export function misplaced(path: string): string | null {
  const parts = path.split("/");
  if (parts.length === 1) return rootFiles.has(path) ? null : "the root holds the plugin's entries and the project's own files; code goes to src/";
  const top = parts[0] ?? "";
  const second = parts[1] ?? "";
  if (!rootFolders.has(top)) return "no folder " + top + "/ in the layout";
  if (top === "src" && (parts.length === 2 || !layers.has(second))) return "src/ holds the layers core/, adapters/ and ui/";
  if (top === "tests" && !/\.test\.tsx?$/.test(path)) return "tests/ holds *.test.ts files";
  if (/\.(?:ts|tsx|js|mjs)$/.test(path) && !["src", "tests", "scripts"].includes(top)) return "code lives in src/, tests/ or scripts/";
  return null;
}

let root: string;
try { root = execFileSync("git", ["rev-parse", "--show-toplevel"], {encoding: "utf8"}).trim(); }
catch { console.error("check-repo-structure: run it inside the project's Git repository"); process.exit(2); }
const paths = execFileSync("git", ["ls-files", "-z", "--cached", "--others", "--exclude-standard"], {cwd: root, encoding: "utf8"})
  .split("\0").filter(Boolean);
const problems = paths.flatMap(path => { const rule = misplaced(path); return rule ? [path + ": " + rule] : []; });
for (const line of problems) console.error(line);
process.exitCode = problems.length ? 1 : 0;
