import js from "@eslint/js";
import simpleImportSort from "eslint-plugin-simple-import-sort";
import pluginVue from "eslint-plugin-vue";
import globals from "globals";
import tseslint from "typescript-eslint";

// Feature-Sliced Design: a layer imports only the layers below it (app > pages > widgets > features > entities > shared), through
// the "@/" alias. Imports go through "@/" everywhere, also inside a slice: a relative import may go down (./), never up
// (../). Which slice a file may import into is checked by scripts/ (the layout check), not here.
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
        {group: ["../*"], message: "Import through \"@/\": no relative import goes up a folder."},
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
