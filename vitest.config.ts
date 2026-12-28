import { fileURLToPath } from "node:url";
import { defineConfig } from "vitest/config";
export default defineConfig({ resolve: { alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) } }, test: { include: [process.env.BACKEND ? "tests/backend/**/*.test.ts" : "tests/unit/**/*.test.ts"] } });
