import path from "node:path";
import { fileURLToPath } from "node:url";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

const here = path.dirname(fileURLToPath(import.meta.url));
const frontendDir = process.env.FRONTEND_DIR
  ? path.resolve(process.env.FRONTEND_DIR)
  : here;

export default defineConfig({
  server: { fs: { allow: [path.join(here, "..")] } },
  plugins: [react()],
  resolve: {
    alias: [
      { find: "@app", replacement: path.join(frontendDir, "src") },
      {
        find: /^react(\/.*)?$/,
        replacement: path.join(here, "node_modules", "react$1"),
      },
      {
        find: /^react-dom(\/.*)?$/,
        replacement: path.join(here, "node_modules", "react-dom$1"),
      },
      {
        find: "@testing-library/react",
        replacement: path.join(
          here,
          "node_modules",
          "@testing-library",
          "react"
        ),
      },
    ],
  },
  test: {
    environment: "jsdom",
    include: ["verifier/price_ui.test.jsx"],
  },
});
