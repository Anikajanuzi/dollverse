// Wardrobe pictures of the pets and their collars: node tools/petthumbs.mjs   (needs `npx next dev -p 3100`)
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
const pets = JSON.parse(readFileSync("src/pets/pets.json", "utf8")), raw = "/tmp/dollverse-petthumbs", big = ["pony", "unicorn", "pegasus"], fly = { butterfly: 0.98, "moonpetal-sprite": 0.86 }; mkdirSync(raw, { recursive: true });
const charms = [...readFileSync("src/pets/index.ts", "utf8").matchAll(/\{ id: "([^"]+)", name: "[^"]+", color: "([^"]+)" \}/g)].map((m) => [m[1], m[2]]);
const cam = (p) => ({ w: 640, h: 640, hideDoll: true, bg: null, petAt: [0, 0, 0], petYaw: 0.4, settle: 1, at: [0, fly[p] ? fly[p] + 0.15 : big.includes(p) ? 0.36 : 0.22, 0], dist: big.includes(p) || p === "phoenix" ? 2.3 : fly[p] ? 1.8 : 1.45 });
const jobs = [...pets.map((p) => ({ out: `${raw}/pet-${p.id}.webp`, shot: { ...cam(p.id), noShadow: true, pet: { id: p.id, colors: p.colors, charm: null, charmColor: "#ffffff" } } })),
  ...charms.map(([c, color]) => ({ out: `${raw}/charm-${c}.webp`, shot: { ...cam("x"), noShadow: true, petYaw: 0.25, onlyCharm: true, dist: 0.62, at: [0, c === "tiny-crown" || c === "head-bow" ? 0.41 : 0.22, 0.03], pet: { id: "golden-puppy", colors: ["#ffffff", "#ffffff", "#ffffff"], charm: c, charmColor: color } } }))];
writeFileSync(`${raw}/jobs.json`, JSON.stringify(jobs)); execFileSync("node", ["tools/shoot.mjs", `${raw}/jobs.json`], { stdio: "inherit" });
execFileSync("python3", ["tools/crop.py", raw, ...jobs.map((j) => `${j.out.split("/").pop().slice(0, -5)}:pet`)], { stdio: "inherit" });
