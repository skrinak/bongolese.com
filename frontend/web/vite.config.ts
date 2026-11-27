import { fileURLToPath } from "node:url";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";
import { g2pDevRoute } from "./devServer/g2pDevRoute.ts";

const repoRoot = fileURLToPath(new URL("../..", import.meta.url));

export default defineConfig({
  plugins: [react(), g2pDevRoute(repoRoot)],
  resolve: {
    alias: {
      "@specs": fileURLToPath(new URL("../../specs", import.meta.url)),
    },
  },
  server: {
    fs: { allow: [repoRoot] },
  },
  test: {
    environment: "node",
    include: ["src/**/*.test.ts"],
  },
});
