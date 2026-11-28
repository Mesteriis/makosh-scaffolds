import { fileURLToPath, URL } from "node:url";

import vue from "@vitejs/plugin-vue";
import { defineConfig } from "vitest/config";

// The app's source is the FSD layers at this folder's root; "@/" points here. Environment files are read from the
// repository root, where .env.example lists the keys.
export default defineConfig({
  envDir: fileURLToPath(new URL("../..", import.meta.url)),
  plugins: [vue()],
  resolve: {
    alias: {"@": fileURLToPath(new URL("./", import.meta.url))},
  },
  server: {host: "127.0.0.1", port: 5173},
  test: {
    environment: "jsdom",
    include: ["tests/**/*.spec.ts"],
  },
});
