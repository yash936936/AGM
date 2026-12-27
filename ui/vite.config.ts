import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  build: { sourcemap: false },
  server: {
    host: "127.0.0.1",
    port: 5173,
    strictPort: true,
    proxy: {
      "/healthz": "http://127.0.0.1:8765",
      "/v1": "http://127.0.0.1:8765"
    }
  },
  preview: {
    host: "127.0.0.1"
  }
});
