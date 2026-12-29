// Photographs the doll through /lab:  node tools/shoot.mjs jobs.json   (needs `npx next dev -p 3100`)
// jobs: [{ out: "file.webp|png", shot: {...lab shot options} }]. Models are read from disk, so a rebuild is not needed.
import { readFileSync, writeFileSync, existsSync, mkdirSync } from "node:fs";
import { dirname, extname } from "node:path";
import { createRequire } from "node:module";
let chromium; try { ({ chromium } = createRequire(import.meta.url)("playwright")); } catch { ({ chromium } = createRequire(import.meta.url)("@playwright/test")); }
const jobs = JSON.parse(readFileSync(process.argv[2], "utf8")), N = Math.min(+(process.env.TABS ?? 2), jobs.length), port = process.env.PORT ?? 3100;
const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], ...(existsSync("/opt/pw-browsers/chromium") ? { executablePath: "/opt/pw-browsers/chromium" } : {}) });
const type = { ".glb": "model/gltf-binary", ".webp": "image/webp", ".png": "image/png", ".json": "application/json" };
let next = 0, bad = 0;
await Promise.all(Array.from({ length: N }, async () => {
  const p = await b.newPage(); p.on("console", (m) => m.type() === "error" && console.error("  page:", m.text().slice(0, 300)));
  await p.route("**/assets/**", (r) => { const f = "public" + decodeURIComponent(new URL(r.request().url()).pathname); return existsSync(f) ? r.fulfill({ body: readFileSync(f), contentType: type[extname(f)] ?? "application/octet-stream" }) : r.fulfill({ status: 404 }); });
  await p.goto(`http://localhost:${port}/lab`); await p.waitForFunction(() => window.lab, null, { timeout: 90000 });
  while (next < jobs.length) {
    const j = jobs[next++];
    try { const url = await p.evaluate((s) => window.lab.shot(s), j.shot); mkdirSync(dirname(j.out), { recursive: true }); writeFileSync(j.out, Buffer.from(url.split(",")[1], "base64")); } catch (e) { bad++; console.error("FAILED", j.out, String(e).slice(0, 200)); }
  }
}));
await b.close(); console.log(`${jobs.length - bad} of ${jobs.length} photographs`);
