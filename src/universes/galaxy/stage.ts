import type { Grade } from "@/engine/post";
import type { FloorSpec, Mood } from "@/engine/stage";
import type { Backdrop } from "../types";

type RoomId = "deck" | "moon" | "disco" | "pod" | "diner" | "observatory";
const floor = (a: string, b: string, pattern: FloorSpec["pattern"], daisColor: string, o: Partial<FloorSpec> = {}): FloorSpec => ({ a, b, line: "#ffffff", pattern, gloss: 0.7, radius: 9, dais: 1.53, daisColor, mark: "rings", ...o });

export const FLOORS: Record<RoomId, FloorSpec> = {
  deck: floor("#cfc6f8", "#b0a4ee", "medallion", "#e4dcff", { gloss: 0.95, light: 1.3 }),
  moon: floor("#b4a6e2", "#9c8ed4", "paving", "#dcd0f8", { gloss: 0.1, light: 1.7, radius: 15, line: "#8878c4" }),
  disco: floor("#5648c8", "#8a5ae0", "checker", "#ffc4ec", { gloss: 0.98, light: 1.5, line: "#ff9ae0" }),
  pod: floor("#ffd4cc", "#ffc0c4", "terrazzo", "#ffe4dc", { gloss: 0.6, light: 1.3, line: "#ffb0b8", mark: "star" }),
  diner: floor("#f4f0ff", "#58c4cc", "checker", "#c8fff4", { gloss: 0.9, light: 1.3 }),
  observatory: floor("#3c50c4", "#5468dc", "medallion", "#c8d8ff", { gloss: 0.95, light: 1.6, line: "#ffe0a0", mark: "star" }),
};

const backdrop = (id: string, name: string, mood: Mood, grade: Partial<Grade> = {}): Backdrop => ({ id, name, mood, grade: { exposure: 1.02, bloom: 0.24, lift: "#100c40", warmth: 0, vignette: 0.28, ...grade } });
const KEY = [-2.7, 3.2, 2.9] as [number, number, number], FILL = [3, 1.6, 3] as [number, number, number], RIM = [2.2, 2.6, -2.8] as [number, number, number], RIM2 = [-2.6, 1.8, -2.2] as [number, number, number];

/** Clean starship light with an aqua and a coral edge. */
const STARSHIP: Mood = {
  sky: ["#0c0a38", "#3a2c98", "#a070e8"], stars: 1, moon: 0,
  key: { color: "#fff4f2", intensity: 2.4, position: KEY }, fill: { color: "#c0c8ff", intensity: 0.65, position: FILL },
  rim: { color: "#90f0ff", intensity: 2.1, position: RIM }, rim2: { color: "#ff9ac0", intensity: 1.8, position: RIM2 }, hemi: { sky: "#dcd8ff", ground: "#6a58b0", intensity: 0.62 },
  setTint: "#ffffff", setLevel: 1.0, far: "#ffffff", glow: "#ffffff", shafts: "#d0d8ff", shaftLevel: 0.06, particles: "stars", particleColor: "#ffffff", env: 0.34,
};
/** A nebula drifts past and turns everything rose. */
const NEBULA: Mood = {
  ...STARSHIP, sky: ["#2a0c50", "#a03aa8", "#ff9a90"], stars: 0.8,
  key: { color: "#ffeae0", intensity: 2.4, position: KEY }, fill: { color: "#ffa0d0", intensity: 0.6, position: FILL },
  rim: { color: "#ffc070", intensity: 2.2, position: RIM }, rim2: { color: "#a080ff", intensity: 2.0, position: RIM2 }, hemi: { sky: "#ffd0e4", ground: "#6a3a80", intensity: 0.6 },
  setTint: "#ffc0d4", setLevel: 0.94, far: "#ffc0cc", shafts: "#ffb0d0", particleColor: "#ffe0b0",
};
/** Green and turquoise curtains of light. */
const AURORA: Mood = {
  ...STARSHIP, sky: ["#04143c", "#0f5a88", "#70f0c0"], stars: 0.9,
  key: { color: "#f2fffa", intensity: 2.4, position: KEY }, fill: { color: "#90e8e0", intensity: 0.6, position: FILL },
  rim: { color: "#90ffc8", intensity: 2.3, position: RIM }, rim2: { color: "#a090ff", intensity: 2.0, position: RIM2 }, hemi: { sky: "#c0f4f0", ground: "#2c4a88", intensity: 0.58 },
  setTint: "#a8ecf0", setLevel: 0.88, far: "#a0f0e0", shafts: "#a0ffe0", particles: "fireflies", particleColor: "#b0ffe0",
};

/** Six places among the stars, each in two lights. */
export const BACKDROPS: Record<RoomId, Backdrop[]> = {
  deck: [backdrop("ringed-planet", "Passing the ringed planet", STARSHIP), backdrop("nebula-cruise", "Nebula cruise", NEBULA, { warmth: 0.25 })],
  moon: [backdrop("planet-rise", "Planet rise", { ...STARSHIP, setLevel: 1.05, shaftLevel: 0 }), backdrop("aurora-garden", "Aurora garden", { ...AURORA, setLevel: 1.0, shaftLevel: 0 })],
  disco: [backdrop("zero-gravity", "Zero gravity", { ...STARSHIP, setTint: "#e0ccff", setLevel: 0.86, shaftLevel: 0.03, shafts: "#ffa0f0", particles: "confetti", particleColor: "#ffd0f8" }, { bloom: 0.22 }), backdrop("comet-hour", "Comet hour", { ...AURORA, setLevel: 0.82, shaftLevel: 0.03, particles: "stars" }, { bloom: 0.22 })],
  pod: [backdrop("stardust-lullaby", "Stardust lullaby", { ...STARSHIP, shaftLevel: 0.1 }), backdrop("first-sunrise", "First of sixteen sunrises", { ...NEBULA, setTint: "#ffd8b8", setLevel: 1.02 }, { warmth: 0.35 })],
  diner: [backdrop("open-all-orbit", "Open all orbit", { ...STARSHIP, shaftLevel: 0, particles: "bubbles", particleColor: "#ffe0f4" }), backdrop("midnight-milkshake", "Midnight milkshake", { ...NEBULA, shaftLevel: 0, setTint: "#e0b0f0", setLevel: 0.9 })],
  observatory: [backdrop("constellation-gala", "Constellation gala", { ...STARSHIP, setLevel: 1.1, shaftLevel: 0.12 }), backdrop("supernova-ball", "Supernova ball", { ...NEBULA, setLevel: 1.05, shaftLevel: 0.12 }, { warmth: 0.3 })],
};
