import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// The API runs on 127.0.0.1:8080 in development; the UI calls it through this proxy.
export default defineConfig({
  plugins: [react()],
  server: {proxy: {"/api": "http://127.0.0.1:8080"}},
});
