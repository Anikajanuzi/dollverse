import { defineConfig } from "@playwright/test";
const args = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"];
/** Runs against the production build. 3D is software-rendered here, so timeouts are generous. */
export default defineConfig({
  testDir: "tests/e2e", timeout: 240_000, expect: { timeout: 60_000 }, workers: 2, fullyParallel: true, retries: 0,
  use: { baseURL: process.env.E2E_URL ?? "http://localhost:3200", actionTimeout: 60_000, launchOptions: { args, ...(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {}) } },
  projects: [{ name: "desktop", use: { viewport: { width: 1100, height: 700 } } }, { name: "phone", use: { viewport: { width: 390, height: 780 }, hasTouch: true, isMobile: true } }],
  webServer: process.env.E2E_URL ? undefined : { command: "npx next start -p 3200", url: "http://localhost:3200", reuseExistingServer: true },
});
