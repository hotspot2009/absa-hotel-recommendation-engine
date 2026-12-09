import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";

// /api goes to Spring Boot by default. `vite --mode mock` (or API_TARGET=...) points it at the mock API.
export default defineConfig(({ mode }) => ({
  plugins: [vue()],
  server: {
    proxy: { "/api": process.env.API_TARGET ?? (mode === "mock" ? "http://localhost:8090" : "http://localhost:8080") },
  },
}));
