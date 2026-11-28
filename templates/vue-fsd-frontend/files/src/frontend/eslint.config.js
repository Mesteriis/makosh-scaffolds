import js from "@eslint/js";
import simpleImportSort from "eslint-plugin-simple-import-sort";
import pluginVue from "eslint-plugin-vue";
import globals from "globals";
import tseslint from "typescript-eslint";

// Feature-Sliced Design: a layer imports only the layers below it (app > pages > widgets > features > entities > shared), through
// the "@/" alias; relative imports may not climb out of a slice.
const below = {
  app: [],
  pages: ["app"],
  widgets: ["app", "pages"],
  features: ["app", "pages", "widgets"],
  entities: ["app", "pages", "widgets", "features"],
  shared: ["app", "pages", "widgets", "features", "entities"],
};
const layerRules = Object.entries(below).map(([layer, above]) => ({
  files: [layer + "/**/*.{ts,vue}"],
  rules: {
    "no-restricted-imports": ["error", {
      patterns: [
        {group: ["../*"], message: "Import through \"@/\": a relative import may not leave its slice."},
        ...above.map(name => ({group: ["@/" + name, "@/" + name + "/*"], message: "The " + layer + " layer may not import from " + name + "."})),
      ],
    }],
  },
}));

export default tseslint.config(
  {ignores: ["dist/**", "coverage/**", "node_modules/**"]},
  js.configs.recommended,
  ...tseslint.configs.recommended,
  ...pluginVue.configs["flat/recommended"],
  {
    files: ["**/*.vue"],
    languageOptions: {parserOptions: {parser: tseslint.parser, extraFileExtensions: [".vue"]}},
    rules: {"vue/multi-word-component-names": "off"},
  },
  {
    files: ["**/*.{ts,vue,js}"],
    languageOptions: {globals: {...globals.browser, ...globals.node}},
    plugins: {"simple-import-sort": simpleImportSort},
    rules: {"simple-import-sort/imports": "error", "simple-import-sort/exports": "error"},
  },
  ...layerRules,
);
