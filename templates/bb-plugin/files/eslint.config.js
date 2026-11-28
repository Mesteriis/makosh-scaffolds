import js from "@eslint/js";
import globals from "globals";
import tseslint from "typescript-eslint";

export default tseslint.config(
  {ignores: ["dist", "eslint.config.js"]},
  js.configs.recommended,
  ...tseslint.configs.strictTypeChecked,
  {languageOptions: {globals: {...globals.node, ...globals.browser}, parserOptions: {projectService: true, tsconfigRootDir: import.meta.dirname}}},
  // node:test's test() returns a promise the runner awaits itself.
  {files: ["tests/**/*.ts"], rules: {"@typescript-eslint/no-floating-promises": "off"}},
);
