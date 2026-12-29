import type { Grade } from "@/engine/post";
import type { FloorSpec, Mood } from "@/engine/stage";
import type { Backdrop } from "../types";

type RoomId = "gate" | "clam" | "wreck" | "deep" | "stage" | "cove";
const floor = (a: string, b: string, pattern: FloorSpec["pattern"], daisColor: string, o: Partial<FloorSpec> = {}): FloorSpec => ({ a, b, line: "#fff0d8", pattern, gloss: 0.4, radius: 10, dais: 1.53, daisColor, mark: "rings", ...o });

export const FLOORS: Record<RoomId, FloorSpec> = {
  gate: floor("#f4dcb0", "#d8b890", "terrazzo", "#a8f0e4", { gloss: 0.25, light: 1.4, line: "#ff9a88", radius: 12 }),
  clam: floor("#b8a0f0", "#8a7ad8", "medallion", "#ffc8e0", { gloss: 0.7, light: 1.3, line: "#ffe4f4" }),
  wreck: floor("#b87850", "#8a5240", "planks", "#f0c080", { gloss: 0.25, light: 1.5, line: "#5a2c28", mark: "boards" }),
  deep: floor("#4a48b0", "#302c84", "terrazzo", "#8a80ff", { gloss: 0.9, light: 1.5, line: "#7ffcf0", radius: 12 }),
  stage: floor("#ffb48a", "#f07a90", "medallion", "#ffd080", { gloss: 0.8, light: 1.3 }),
  cove: floor("#ffe4b8", "#f0c898", "grass", "#ffe8c8", { gloss: 0, light: 2.6, radius: 5.2, line: "#fff4dc" }),
};

const backdrop = (id: string, name: string, mood: Mood, grade: Partial<Grade> = {}): Backdrop => ({ id, name, mood, grade: { exposure: 1.02, bloom: 0.3, lift: "#06284c", warmth: 0, vignette: 0.28, ...grade } });
const KEY = [-2.7, 3.2, 2.9] as [number, number, number], FILL = [3, 1.6, 3] as [number, number, number], RIM = [2.2, 2.6, -2.8] as [number, number, number], RIM2 = [-2.6, 1.8, -2.2] as [number, number, number];

/** Noon through twenty metres of clear water. */
const LAGOON: Mood = {
  sky: ["#0a5aa8", "#22a8cc", "#a8f8ec"], stars: 0, moon: 0,
  key: { color: "#fffaf0", intensity: 3.0, position: KEY }, fill: { color: "#9fe8ff", intensity: 0.7, position: FILL },
  rim: { color: "#90fff0", intensity: 2.0, position: RIM }, rim2: { color: "#ffb0d0", intensity: 1.6, position: RIM2 }, hemi: { sky: "#c8f8ff", ground: "#e0b890", intensity: 0.65 },
  setTint: "#ffffff", setLevel: 1.05, far: "#a8e8f4", glow: "#fff4d8", shafts: "#d8fffa", shaftLevel: 0.2, particles: "bubbles", particleColor: "#e8ffff", env: 0.32,
};
/** The sun going down behind the reef. */
const CORALLIGHT: Mood = {
  ...LAGOON, sky: ["#5a2a98", "#e8689a", "#ffd090"],
  key: { color: "#fff0dc", intensity: 3.0, position: KEY }, fill: { color: "#ffa8c0", intensity: 0.65, position: FILL },
  rim: { color: "#ffc070", intensity: 2.2, position: RIM }, rim2: { color: "#c898ff", intensity: 1.7, position: RIM2 }, hemi: { sky: "#ffd8dc", ground: "#a06080", intensity: 0.6 },
  setTint: "#ffd8d0", setLevel: 1.0, far: "#ffb8b8", glow: "#ffe0a0", shafts: "#ffd8a8", shaftLevel: 0.18, particleColor: "#ffe8d8",
};
/** Where only the animals carry lamps. */
const ABYSS: Mood = {
  ...LAGOON, sky: ["#0a0840", "#1e2a90", "#4a5ae0"],
  key: { color: "#f4f0ff", intensity: 2.8, position: KEY }, fill: { color: "#80a8ff", intensity: 0.6, position: FILL },
  rim: { color: "#70fff0", intensity: 2.3, position: RIM }, rim2: { color: "#ff80f0", intensity: 2.1, position: RIM2 }, hemi: { sky: "#a8b0ff", ground: "#3a2a90", intensity: 0.55 },
  setLevel: 1.05, far: "#a0a8ff", glow: "#ffffff", shafts: "#90a8ff", shaftLevel: 0.06, particles: "fireflies", particleColor: "#90fff0",
};
/** Moonlight on open water. */
const MOONLIT: Mood = {
  ...LAGOON, sky: ["#1a1a6c", "#6a5cc8", "#ffb8d0"], stars: 1, moon: 0,
  key: { color: "#fff4f0", intensity: 2.9, position: KEY }, fill: { color: "#b0b0ff", intensity: 0.65, position: FILL },
  rim: { color: "#c8e0ff", intensity: 2.2, position: RIM }, rim2: { color: "#ffb0d8", intensity: 1.6, position: RIM2 }, hemi: { sky: "#d0d0ff", ground: "#b08a90", intensity: 0.6 },
  setTint: "#d8d4ff", setLevel: 0.95, far: "#c0b8f8", glow: "#fff0c0", shaftLevel: 0, particles: "fireflies", particleColor: "#fff0b0",
};

/** Down from the reef to the deep and up to the moon: six places, each in two lights. */
export const BACKDROPS: Record<RoomId, Backdrop[]> = {
  gate: [backdrop("high-tide", "High tide", LAGOON), backdrop("coral-sunset", "Coral sunset", CORALLIGHT, { warmth: 0.2, lift: "#3a1448" })],
  clam: [backdrop("pearl-morning", "Pearl morning", { ...LAGOON, setTint: "#fff4ff", shafts: "#ffe8ff", key: { color: "#fff4f4", intensity: 2.9, position: KEY } }), backdrop("jellyfish-nightlight", "Jellyfish nightlight", { ...ABYSS, setTint: "#c0b0ff", setLevel: 0.9, particles: "bubbles", particleColor: "#ffd8ff" })],
  wreck: [backdrop("captains-hour", "Captain's hour", { ...LAGOON, key: { color: "#fff0d8", intensity: 3.0, position: KEY }, rim: { color: "#ffd090", intensity: 2.0, position: RIM }, shaftLevel: 0.16 }, { warmth: 0.2 }), backdrop("ghost-lanterns", "Ghost lanterns", { ...ABYSS, setTint: "#90d8d0", setLevel: 0.85, far: "#80c0d8", glow: "#c0ffe0", particles: "fireflies", particleColor: "#b0ffd8" })],
  deep: [backdrop("living-lights", "Living lights", ABYSS, { bloom: 0.42, lift: "#100a50", vignette: 0.34 }), backdrop("ember-vents", "Ember vents", { ...ABYSS, sky: ["#200840", "#8a2a90", "#ff8a70"], setTint: "#ffb8d0", rim: { color: "#ffb070", intensity: 2.3, position: RIM }, far: "#ff9ac0", particleColor: "#ffc080" }, { bloom: 0.4, warmth: 0.2, lift: "#30083c" })],
  stage: [backdrop("opening-night", "Opening night", { ...CORALLIGHT, setTint: "#ffffff", particles: "confetti", particleColor: "#fff0b0", shaftLevel: 0.24 }, { warmth: 0.15, lift: "#3a1048" }), backdrop("blue-encore", "Blue encore", { ...ABYSS, setTint: "#a8b8ff", setLevel: 0.9, particles: "stars", particleColor: "#d8f0ff", shafts: "#b0d0ff", shaftLevel: 0.2 })],
  cove: [backdrop("moonrise", "Moonrise", MOONLIT, { lift: "#1a1050" }), backdrop("first-light", "First light", { ...MOONLIT, sky: ["#48a8e8", "#a8e0f0", "#ffe0c0"], stars: 0, setTint: "#ffffff", setLevel: 1.12, far: "#ffffff", key: { color: "#fff4dc", intensity: 3.1, position: KEY }, particles: "petals", particleColor: "#ffc0d8", hemi: { sky: "#e0f4ff", ground: "#f0c898", intensity: 0.7 } }, { warmth: 0.2, lift: "#143050", vignette: 0.2 })],
};
