// Makes the pictures a world needs: wardrobe pictures, hairstyles, room previews and the portraits on its card.
//   npx next dev -p 3100   in one window, then   node tools/worldart.mjs <world> [clothes] [hair] [moods] [stars] [--all] [--list]
import { existsSync, mkdirSync, writeFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { createServer } from "vite";
import { frame } from "./frames.mjs";
const [id, ...rest] = process.argv.slice(2), all = rest.includes("--all"), kinds = rest.filter((a) => !a.startsWith("--")), want = (k) => !kinds.length || kinds.includes(k), raw = "/tmp/dollverse-world"; mkdirSync(raw, { recursive: true });
const vite = await createServer({ configFile: false, server: { middlewareMode: true, ws: false }, appType: "custom", logLevel: "error", resolve: { alias: { "@": new URL("../src", import.meta.url).pathname } } });
const { universe } = await vite.ssrLoadModule("/src/universes/registry.ts"), u = universe(id); await vite.close();
const ui = (n) => `public/assets/ui/${n}.webp`, need = (n) => all || !existsSync(ui(n)), jobs = [], crops = [], soft = [], faces = [], doll = (s, o = {}) => ({ look: s.look, outfit: s.outfit, pose: s.pose, expression: s.expression, style: u.artStyle, ...o });
if (want("clothes")) for (const g of u.garments) if (need(g.id)) { const f = frame(g.slot, g.id);
  if (g.slot === "marks" || g.slot === "fangs") { const s = u.starters[0], bolts = g.id === "neck-bolts"; faces.push(g.id); jobs.push({ out: `${raw}/${g.id}.webp`, shot: { look: { ...s.look, hairStyle: "prima-bun", skin: "#e8d4f4", eyeColor: "#2f9d8a", eyeColor2: "#c0ffe0" }, outfit: { [g.slot]: { id: g.id, colors: g.colors, pattern: "plain" } }, style: u.artStyle, expression: g.slot === "fangs" ? "happy" : "sweet", w: 480, h: 480, bg: "#8a62c8", yaw: g.id === "cheek-stitches" ? -0.35 : 0.1, at: g.slot === "fangs" ? [0.03, 1.585, 0.1] : bolts ? [0, 1.5, 0] : [0, 1.64, 0.1], dist: g.slot === "fangs" ? 0.42 : bolts ? 0.75 : 0.62 } }); continue; }  // tiny pieces mean nothing without the face they are on
  crops.push(`${g.id}:${g.slot}`); jobs.push({ out: `${raw}/${g.id}.webp`, shot: { ...f, w: 720, h: 720, dist: f.dist * 1.25, hideDoll: true, bg: null, outfit: { [g.slot]: { id: g.id, colors: g.colors, pattern: g.pattern ?? "plain" } } } }); }
if (want("hair")) u.hairStyles.forEach((h, i) => { if (!need(`hair-${h}`)) return; const s = u.starters.find((x) => x.look.hairStyle === h) ?? u.starters[i % u.starters.length], { dress, top, bottom, neck } = s.outfit; soft.push(`hair-${h}`); jobs.push({ out: `${raw}/hair-${h}.webp`, shot: doll({ ...s, look: { ...s.look, hairStyle: h }, pose: "dollbox", outfit: Object.fromEntries(Object.entries({ dress, top, bottom, neck }).filter(([, v]) => v)) }, { w: 618, h: 720, bg: null, yaw: 0.42, at: [0, 1.5, 0], dist: 1.95 }) }); });
if (want("moods")) for (const r of u.rooms) for (const b of r.backdrops) if (need(`mood-${id}-${b.id}`)) jobs.push({ out: ui(`mood-${id}-${b.id}`), shot: { set: id, mood: b.id, w: 960, h: 600, hideDoll: true, at: [0, 1.15, 0], dist: 5.2, fov: 34 } });
if (want("stars")) u.starters.forEach((s, i) => { if (!need(`star-${id}-${i}`)) return; const r = u.rooms[i % u.rooms.length]; jobs.push({ out: ui(`star-${id}-${i}`), shot: doll(s, { set: id, mood: r.backdrops[0].id, w: 600, h: 800, at: [0, 1.12, 0], dist: 3.55, fov: 27, look2: [0, 0] }) }); });
if (rest.includes("--list") || !jobs.length) { console.log(jobs.length ? jobs.map((j) => j.out).join("\n") : "every picture is there"); process.exit(0); }
// photographs left over from a run that was cut short are used again
const left = all ? jobs : jobs.filter((j) => !j.out.startsWith(raw) || !existsSync(j.out)); if (left.length) {
writeFileSync(`${raw}/${kinds.join("-") || "all"}.json`, JSON.stringify(left)); execFileSync("node", ["tools/shoot.mjs", `${raw}/${kinds.join("-") || "all"}.json`], { stdio: "inherit" }); }
if (crops.length) execFileSync("python3", ["tools/crop.py", raw, ...crops], { stdio: "inherit" });
if (soft.length) execFileSync("python3", ["-c", `import sys\nfrom PIL import Image\nfor n in sys.argv[2:]: Image.open(f"{sys.argv[1]}/{n}.webp").convert("RGBA").resize((206, 240), Image.LANCZOS).save(f"public/assets/ui/{n}.webp", quality=88, method=4)`, raw, ...soft], { stdio: "inherit" });
if (faces.length) execFileSync("python3", ["-c", `import sys\nfrom PIL import Image, ImageDraw\nm = Image.new("L", (960, 960)); ImageDraw.Draw(m).ellipse((20, 20, 940, 940), fill=255); m = m.resize((240, 240), Image.LANCZOS)\nfor n in sys.argv[2:]:\n    im = Image.open(f"{sys.argv[1]}/{n}.webp").convert("RGBA").resize((240, 240), Image.LANCZOS); im.putalpha(m); im.save(f"public/assets/ui/{n}.webp", quality=88, method=4)`, raw, ...faces], { stdio: "inherit" });
process.exit(0);
