// Bundles the card into ../../dist/{{element}}.js, the one file HACS installs and Home Assistant loads.
// `--check` builds in memory and fails when the committed file is not that build: dist/ is kept in Git.
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { build } from "esbuild";

const out = fileURLToPath(new URL("../../dist/{{element}}.js", import.meta.url));
const result = await build({
  entryPoints: [fileURLToPath(new URL("card.ts", import.meta.url))],
  bundle: true, format: "esm", target: "es2022", minify: true, legalComments: "eof", write: false, logLevel: "warning",
});
const built = result.outputFiles[0].text;
if (process.argv.includes("--check")) {
  let committed = null;
  try { committed = readFileSync(out, "utf8"); } catch { /* missing */ }
  if (committed !== built) {
    console.error("dist/{{element}}.js: " + (committed === null ? "missing" : "not the build of src/card") + "; run make build and commit it");
    process.exit(1);
  }
} else {
  mkdirSync(fileURLToPath(new URL("../../dist/", import.meta.url)), {recursive: true});
  writeFileSync(out, built);
}
