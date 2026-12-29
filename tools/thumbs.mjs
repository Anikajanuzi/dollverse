// Makes the wardrobe picture (public/assets/ui/<id>.webp, 240 x 240, clear background) of every story garment that lacks one.
//   npx next dev -p 3100   in one window, then   node tools/thumbs.mjs [--all] [ids...]
import { existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { frame } from "./frames.mjs";
const args = process.argv.slice(2), all = args.includes("--all"), only = args.filter((a) => !a.startsWith("--")), dir = "src/wardrobe/stories", raw = "/tmp/dollverse-thumbs"; mkdirSync(raw, { recursive: true });
const items = readdirSync(dir).filter((f) => f.endsWith(".json")).flatMap((f) => JSON.parse(readFileSync(`${dir}/${f}`, "utf8")).items).filter((g) => (only.length ? only.includes(g.id) : all || !existsSync(`public/assets/ui/${g.id}.webp`)));
const jobs = items.map((g) => { const f = frame(g.slot, g.id); return { out: `${raw}/${g.id}.webp`, id: g.id, shot: { ...f, w: 720, h: 720, dist: f.dist * 1.25, hideDoll: true, bg: null, outfit: { [g.slot]: { id: g.id, colors: g.colors, pattern: g.pattern ?? "plain" } } } }; });
if (!jobs.length) { console.log("every garment has its picture"); process.exit(0); }
writeFileSync(`${raw}/jobs.json`, JSON.stringify(jobs)); execFileSync("node", ["tools/shoot.mjs", `${raw}/jobs.json`], { stdio: "inherit" });
execFileSync("python3", ["tools/crop.py", raw, ...items.map((g) => `${g.id}:${g.slot}`)], { stdio: "inherit" });
