import type { Grade } from "@/engine/post";
import type { FloorSpec, Mood } from "@/engine/stage";
import type { Backdrop } from "../types";

type RoomId = "bedroom" | "closet" | "terrace" | "premiere" | "paris" | "beach" | "dressing";
const floor = (a: string, b: string, pattern: FloorSpec["pattern"], daisColor: string, o: Partial<FloorSpec> = {}): FloorSpec => ({ a, b, line: "#e9b765", pattern, gloss: 0.6, radius: 9, dais: 1.53, daisColor, ...o });

export const FLOORS: Record<RoomId, FloorSpec> = {
  bedroom: floor("#fff2f6", "#ffc4dc", "checker", "#ff9ec6", { gloss: 0.5, light: 1.5 }),
  closet: floor("#fff6fa", "#f7a8cc", "checker", "#ff9ec6", { gloss: 0.85, light: 1.3 }),
  terrace: floor("#ffe2dc", "#ffcfd4", "paving", "#ff9ec6", { line: "#fff8f4", gloss: 0.15, light: 2.2, radius: 14, mark: "rings" }),
  paris: floor("#f4dcd8", "#d8b4bc", "paving", "#ffdce6", { line: "#a87a8c", gloss: 0.12, light: 2.4, radius: 14, mark: "rings" }),
  beach: floor("#ffeccc", "#f4cf9c", "grass", "#ffe8d0", { line: "#fff8ee", gloss: 0, light: 2.9, radius: 6.2, mark: "boards" }),
  dressing: floor("#c8506a", "#a83858", "planks", "#ff8098", { line: "#6a1c38", gloss: 0.3, light: 1.9 }),
  premiere: floor("#5a2a6c", "#74388a", "terrazzo", "#ffa6cc", { gloss: 0.8, line: "#ffb0dc", radius: 14 }),
};

const backdrop = (id: string, name: string, mood: Mood, grade: Partial<Grade> = {}): Backdrop => ({ id, name, mood, grade: { exposure: 1, bloom: 0.22, lift: "#3a1030", warmth: 0.2, vignette: 0.24, ...grade } });
const KEY = [-2.7, 3.2, 2.9] as [number, number, number], FILL = [3, 1.6, 3] as [number, number, number], RIM = [2.2, 2.6, -2.8] as [number, number, number], RIM2 = [-2.6, 1.8, -2.2] as [number, number, number];

const DAY: Mood = {
  sky: ["#5fb4f0", "#a8dcfa", "#ffe4ec"], stars: 0, moon: 0,
  key: { color: "#fff0e2", intensity: 2.8, position: KEY }, fill: { color: "#ffc4de", intensity: 0.65, position: FILL },
  rim: { color: "#fff4dc", intensity: 1.7, position: RIM }, rim2: { color: "#ff9fd0", intensity: 1.3, position: RIM2 }, hemi: { sky: "#fff0f8", ground: "#e07fb0", intensity: 0.65 },
  setTint: "#ffffff", setLevel: 1.0, far: "#ffffff", glow: "#fff0d8", shafts: "#fff4dc", shaftLevel: 0.06, particles: "bubbles", particleColor: "#ffffff", env: 0.27,
};
const DUSK: Mood = {
  ...DAY, sky: ["#7a5fd0", "#ff8aa8", "#ffd08a"],
  key: { color: "#ffe2c0", intensity: 2.8, position: KEY }, fill: { color: "#ffb0b8", intensity: 0.6, position: FILL },
  rim: { color: "#ffbc70", intensity: 2.0, position: RIM }, rim2: { color: "#ff8ab0", intensity: 1.6, position: RIM2 }, hemi: { sky: "#ffd0c8", ground: "#b8607f", intensity: 0.65 },
  setTint: "#ffc8b0", setLevel: 0.9, far: "#ffa890", glow: "#ffe0a8", shafts: "#ffc070", shaftLevel: 0.09, particles: "petals", particleColor: "#ffb0c8",
};
const NIGHT: Mood = {
  ...DAY, sky: ["#160a3c", "#4a2280", "#d8609c"], stars: 0.8, moon: 0,
  key: { color: "#fff2ea", intensity: 2.9, position: KEY }, fill: { color: "#ff9fd0", intensity: 0.55, position: FILL },
  rim: { color: "#ffd0a0", intensity: 1.8, position: RIM }, rim2: { color: "#ff6fb8", intensity: 1.7, position: RIM2 }, hemi: { sky: "#e0a8e8", ground: "#702a68", intensity: 0.55 },
  setTint: "#e8b8dc", setLevel: 0.95, far: "#8a70c0", glow: "#ffe0b0", shafts: "#ffd8ec", shaftLevel: 0.1, particles: "confetti", particleColor: "#ffe0a0", env: 0.28,
};

/** The dream house and the places its doll travels to, each in two lights. */
export const BACKDROPS: Record<RoomId, Backdrop[]> = {
  bedroom: [
    backdrop("sunny-morning", "Sunny morning", { ...DAY, setLevel: 0.62 }),
    backdrop("sleepover-night", "Sleepover night", { ...NIGHT, sky: ["#141048", "#3c2c86", "#a05ab0"], moon: 0.9, setTint: "#c8a0e0", setLevel: 0.62, far: "#6a5cb0", particles: "stars", particleColor: "#ffe6f8" }, { bloom: 0.32, vignette: 0.36, lift: "#260a3a" }),
  ],
  closet: [
    backdrop("boutique-lights", "Boutique lights", { ...DAY, setLevel: 0.85, particles: "stars", particleColor: "#fff0c8", shaftLevel: 0 }),
    backdrop("rose-gold-hour", "Rose gold hour", { ...DUSK, setTint: "#ffb8a8", setLevel: 0.85, particles: "stars", particleColor: "#ffd8a0", shaftLevel: 0 }, { warmth: 0.5, vignette: 0.3 }),
  ],
  terrace: [
    backdrop("pool-party", "Pool party", { ...DAY, sky: ["#3fa4ee", "#8fd6fa", "#ffeef0"], shaftLevel: 0 }),
    backdrop("palm-sunset", "Palm sunset", { ...DUSK, shaftLevel: 0 }, { bloom: 0.25, warmth: 0.6, vignette: 0.3 }),
  ],
  paris: [
    backdrop("rose-morning", "Rosy morning", { ...DAY, sky: ["#6fb0f0", "#c8d8fa", "#ffdce0"], setLevel: 1.0, glow: "#8a7860", shaftLevel: 0, particles: "petals", particleColor: "#ffc0d4" }),
    backdrop("city-of-lights", "City of lights", { ...NIGHT, sky: ["#1c1c68", "#6a4ab0", "#ff9aa8"], setTint: "#d0b0f0", setLevel: 1.05, far: "#a88ad0", glow: "#ffdc9c", shaftLevel: 0, particles: "stars", particleColor: "#ffe8b0" }, { bloom: 0.32, vignette: 0.36, lift: "#200c40" }),
  ],
  beach: [
    backdrop("seaside-noon", "Seaside noon", { ...DAY, sky: ["#2f9cf0", "#8fd8fc", "#e8f8ff"], setLevel: 1.15, shaftLevel: 0, hemi: { sky: "#e8f8ff", ground: "#f0c890", intensity: 0.8 } }),
    backdrop("golden-tide", "Golden tide", { ...DUSK, setLevel: 1.05, shaftLevel: 0, particles: "stars", particleColor: "#ffe8b0" }, { bloom: 0.26, warmth: 0.55, vignette: 0.3 }),
  ],
  dressing: [
    backdrop("five-minute-call", "Five-minute call", { ...DAY, key: { color: "#fff0e0", intensity: 2.9, position: KEY }, hemi: { sky: "#ffe8e0", ground: "#b84a60", intensity: 0.6 }, setLevel: 1.1, glow: "#ffe8b8", shaftLevel: 0, particles: "stars", particleColor: "#ffe8b0" }, { bloom: 0.24, lift: "#34102c" }),
    backdrop("silver-screen", "Silver screen night", { ...NIGHT, setTint: "#d0b0e8", setLevel: 0.9, glow: "#ffe0b0", shaftLevel: 0, particles: "confetti", particleColor: "#ffe0a0" }, { bloom: 0.34, vignette: 0.42, lift: "#200a38" }),
  ],
  premiere: [
    backdrop("opening-night", "Opening night", NIGHT, { bloom: 0.3, vignette: 0.36, lift: "#260a3a" }),
    backdrop("after-party", "After party", { ...NIGHT, sky: ["#0c1244", "#24389a", "#58b0e0"], setTint: "#b8b0ff", setLevel: 0.85, far: "#6a88d8", glow: "#ffc8f0", fill: { color: "#8fd0ff", intensity: 0.6, position: FILL }, rim2: { color: "#6fc8ff", intensity: 1.7, position: RIM2 }, particles: "bubbles", particleColor: "#d8f0ff" }, { bloom: 0.34, warmth: 0, vignette: 0.36, lift: "#101040" }),
  ],
};
