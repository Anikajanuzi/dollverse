import type { Grade } from "@/engine/post";
import type { FloorSpec, Mood } from "@/engine/stage";
import type { Backdrop } from "../types";

type RoomId = "hall" | "lab" | "crypt" | "yard" | "cafe" | "ball";
const floor = (a: string, b: string, pattern: FloorSpec["pattern"], daisColor: string, o: Partial<FloorSpec> = {}): FloorSpec => ({ a, b, line: "#cfc0ff", pattern, gloss: 0.6, radius: 9, dais: 1.53, daisColor, ...o });

export const FLOORS: Record<RoomId, FloorSpec> = {
  hall: floor("#a48ae0", "#3c2468", "checker", "#b89cf0", { gloss: 0.75, light: 1.5 }),
  lab: floor("#5a8f96", "#2f4a68", "checker", "#8fe8c0", { gloss: 0.5, light: 1.6, line: "#8fffc8" }),
  crypt: floor("#5a3a86", "#462c70", "planks", "#ff9ad0", { gloss: 0.3, light: 1.8, line: "#241040" }),
  yard: floor("#4a7a6c", "#386058", "grass", "#a89cd0", { gloss: 0, light: 2.0, radius: 14, line: "#6fae94", mark: "moss" }),
  cafe: floor("#ffb0da", "#3a2260", "checker", "#8ff0c4", { gloss: 0.8, light: 1.4 }),
  ball: floor("#4a3a8c", "#5a48a4", "medallion", "#c8b8ff", { gloss: 0.95, light: 1.5, line: "#e0d4ff", mark: "star" }),
};

const backdrop = (id: string, name: string, mood: Mood, grade: Partial<Grade> = {}): Backdrop => ({ id, name, mood, grade: { exposure: 1.02, bloom: 0.3, lift: "#1c0a3c", warmth: -0.05, vignette: 0.32, ...grade } });
const KEY = [-2.7, 3.2, 2.9] as [number, number, number], FILL = [3, 1.6, 3] as [number, number, number], RIM = [2.2, 2.6, -2.8] as [number, number, number], RIM2 = [-2.6, 1.8, -2.2] as [number, number, number];

/** Violet school light with a slime green edge. */
const VIOLET: Mood = {
  sky: ["#150a40", "#46289a", "#c070e0"], stars: 0.9, moon: 0,
  key: { color: "#fff0f4", intensity: 2.9, position: KEY }, fill: { color: "#c8a0ff", intensity: 0.65, position: FILL },
  rim: { color: "#90ffc8", intensity: 1.9, position: RIM }, rim2: { color: "#ff80d0", intensity: 1.8, position: RIM2 }, hemi: { sky: "#d8c4ff", ground: "#5a3a8c", intensity: 0.6 },
  setTint: "#ffffff", setLevel: 1.0, far: "#c8b0ff", glow: "#fff0d8", shafts: "#d8c8ff", shaftLevel: 0.08, particles: "stars", particleColor: "#e8d8ff", env: 0.28,
};
/** Everything after midnight glows green. */
const SLIME: Mood = {
  ...VIOLET, sky: ["#041c30", "#0f5a5c", "#6fe0a0"],
  key: { color: "#f4fff4", intensity: 2.8, position: KEY }, fill: { color: "#90f0c0", intensity: 0.55, position: FILL },
  rim: { color: "#a8ff90", intensity: 2.2, position: RIM }, rim2: { color: "#b080ff", intensity: 1.9, position: RIM2 }, hemi: { sky: "#b8f0dc", ground: "#2c4a6c", intensity: 0.55 },
  setTint: "#a8f0d0", setLevel: 0.85, far: "#80c8b0", glow: "#d0ffd0", shafts: "#90ffc0", particles: "fireflies", particleColor: "#a8ffb0",
};
/** Pumpkin candles and a pink dusk. */
const EMBER: Mood = {
  ...VIOLET, sky: ["#2a1060", "#b04090", "#ffa060"], stars: 0.35,
  key: { color: "#ffead4", intensity: 2.9, position: KEY }, fill: { color: "#ff9ac0", intensity: 0.6, position: FILL },
  rim: { color: "#ffb060", intensity: 2.2, position: RIM }, rim2: { color: "#c080ff", intensity: 1.7, position: RIM2 }, hemi: { sky: "#ffc8d8", ground: "#6a3070", intensity: 0.6 },
  setTint: "#ffc4b8", setLevel: 0.95, far: "#ff9ab0", glow: "#ffd090", shafts: "#ffb880", particles: "fireflies", particleColor: "#ffc070",
};

/** The school after dark: six places, each in two lights. */
export const BACKDROPS: Record<RoomId, Backdrop[]> = {
  hall: [backdrop("first-bell", "First bell at midnight", VIOLET), backdrop("detention-glow", "Detention glow", SLIME, { vignette: 0.4 })],
  lab: [backdrop("bubbling-over", "Bubbling over", { ...SLIME, sky: ["#0c1048", "#2a4a9a", "#70d8c8"], setTint: "#ffffff", setLevel: 1.0, particles: "bubbles", particleColor: "#a8ffc8" }), backdrop("lightning-hour", "Lightning hour", { ...VIOLET, setTint: "#c8c0ff", setLevel: 0.95 })],
  crypt: [backdrop("sweet-screams", "Sweet screams", { ...VIOLET, rim: { color: "#ffc0f0", intensity: 1.9, position: RIM } }), backdrop("pumpkin-light", "Pumpkin light", EMBER, { warmth: 0.3 })],
  yard: [backdrop("full-moon", "Full moon", { ...VIOLET, key: { color: "#eef0ff", intensity: 2.8, position: KEY }, setLevel: 1.1, shaftLevel: 0, particles: "fireflies", particleColor: "#b8ffc0" }), backdrop("pumpkin-dusk", "Pumpkin dusk", { ...EMBER, setLevel: 1.1, shaftLevel: 0 }, { warmth: 0.35 })],
  cafe: [backdrop("lunch-at-midnight", "Lunch at midnight", { ...VIOLET, shaftLevel: 0 }), backdrop("slime-special", "Slime special", { ...SLIME, shaftLevel: 0, setTint: "#c0ffe0" })],
  ball: [backdrop("moonlight-waltz", "Moonlight waltz", { ...VIOLET, setTint: "#e8e4ff", shaftLevel: 0.14 }), backdrop("candlelit-encore", "Candlelit encore", { ...EMBER, particles: "petals", particleColor: "#ff70a8" }, { warmth: 0.35 })],
};
