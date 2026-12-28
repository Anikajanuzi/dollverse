import type { Grade } from "@/engine/post";
import type { FloorSpec, Mood } from "@/engine/stage";

export const SET = "district";
export const FLOOR: FloorSpec = { a: "#ffe3f2", b: "#8a5cd0", line: "#ff7ac0", pattern: "checker", gloss: 0.7, radius: 9, dais: 1.53, daisColor: "#ffd9ee" };

export const MOODS: Record<string, { name: string; mood: Mood; grade: Grade }> = {
  neon: {
    name: "Neon loft",
    mood: {
      sky: ["#1a0f48", "#7a2fa8", "#ff7ab0"], stars: 0.3, moon: 0,
      key: { color: "#fff0e6", intensity: 3.0, position: [-2.7, 3.2, 2.9] }, fill: { color: "#ff9fd8", intensity: 0.6, position: [3, 1.6, 3] },
      rim: { color: "#6fd8ff", intensity: 2.6, position: [2.2, 2.6, -2.8] }, rim2: { color: "#ff5fb8", intensity: 2.2, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#d8a8ff", ground: "#6a2f78", intensity: 0.6 },
      setTint: "#ffffff", setLevel: 1.5, far: "#c8a0ff", glow: "#ffb0e0", shafts: "#ff9fe0", shaftLevel: 0.05, particles: "confetti", particleColor: "#ff9fd8", env: 0.28,
    },
    grade: { exposure: 1.0, bloom: 0.26, lift: "#220a40", warmth: 0.12, vignette: 0.36 },
  },
  golden: {
    name: "Golden hour",
    mood: {
      sky: ["#4a5fc8", "#ff9a8a", "#ffe09a"], stars: 0, moon: 0,
      key: { color: "#ffe6c4", intensity: 3.2, position: [-2.7, 3.2, 2.9] }, fill: { color: "#ffc0a8", intensity: 0.6, position: [3, 1.6, 3] },
      rim: { color: "#ffc070", intensity: 2.8, position: [2.2, 2.6, -2.8] }, rim2: { color: "#ff9a90", intensity: 1.6, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#ffd8c8", ground: "#a86a80", intensity: 0.7 },
      setTint: "#ffe8d4", setLevel: 1.65, far: "#ffc8a8", glow: "#ffd8a0", shafts: "#ffc070", shaftLevel: 0.08, particles: "stars", particleColor: "#ffe4a0", env: 0.28,
    },
    grade: { exposure: 1.0, bloom: 0.24, lift: "#34142e", warmth: 0.6, vignette: 0.32 },
  },
};
