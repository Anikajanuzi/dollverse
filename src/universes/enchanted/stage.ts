import type { Grade } from "@/engine/post";
import type { FloorSpec, Mood, Stage } from "@/engine/stage";

export const SET = "enchanted";
export const FLOOR: FloorSpec = { a: "#f3dfee", b: "#b99ad0", line: "#d9a441", pattern: "medallion", gloss: 0.62, radius: 5.6, dais: 1.53, daisColor: "#f7e3f0" };

/** Moonlight pours in through the seven windows and pools around the dais. */
export function dress(s: Stage) {
  for (const deg of [-60, -30, 30, 60]) { const a = (deg * Math.PI) / 180; s.addShaft([Math.sin(a) * 5.2, 2.9, -Math.cos(a) * 5.2], [Math.sin(a) * 2.1, -0.1, -Math.cos(a) * 1.7], 1.15); }
}

export const MOODS: Record<string, { name: string; mood: Mood; grade: Grade }> = {
  starlit: {
    name: "Starlit ballroom",
    mood: {
      sky: ["#1d1a5c", "#5a4bb0", "#f2a6cf"], stars: 1, moon: 1,
      key: { color: "#ffe4c8", intensity: 3.0, position: [-2.7, 3.2, 2.9] }, fill: { color: "#e6a6d8", intensity: 0.4, position: [3, 1.6, 3] },
      rim: { color: "#a9b4ff", intensity: 2.4, position: [2.2, 2.6, -2.8] }, rim2: { color: "#ff9fd6", intensity: 1.3, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#b7a2ec", ground: "#7a4a78", intensity: 0.55 },
      setTint: "#ffffff", setLevel: 1.75, far: "#a99ae0", glow: "#ffc97a", shafts: "#8f9cff", shaftLevel: 0.07, particles: "fireflies", particleColor: "#ffd98a", env: 0.22,
    },
    grade: { exposure: 1.0, bloom: 0.22, lift: "#2a1244", warmth: 0.35, vignette: 0.42 },
  },
  rosedawn: {
    name: "Rose dawn",
    mood: {
      sky: ["#6f78d8", "#f3a6c8", "#ffe0b0"], stars: 0.1, moon: 0,
      key: { color: "#ffe9d0", intensity: 3.1, position: [-2.7, 3.2, 2.9] }, fill: { color: "#ffc2d8", intensity: 0.55, position: [3, 1.6, 3] },
      rim: { color: "#ffd2a0", intensity: 2.6, position: [2.2, 2.6, -2.8] }, rim2: { color: "#ffb0c8", intensity: 1.4, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#ffd6e6", ground: "#b8788a", intensity: 0.7 },
      setTint: "#fff0e4", setLevel: 1.95, far: "#ffc9cf", glow: "#ffd9a0", shafts: "#ffc890", shaftLevel: 0.11, particles: "petals", particleColor: "#ffb6d2", env: 0.26,
    },
    grade: { exposure: 1.0, bloom: 0.24, lift: "#3a1838", warmth: 0.55, vignette: 0.32 },
  },
  frost: {
    name: "First snow",
    mood: {
      sky: ["#1c2f6e", "#6f9ad8", "#dff0ff"], stars: 0.6, moon: 1,
      key: { color: "#fff0e2", intensity: 2.8, position: [-2.7, 3.2, 2.9] }, fill: { color: "#a8c8ff", intensity: 0.5, position: [3, 1.6, 3] },
      rim: { color: "#c8e4ff", intensity: 2.8, position: [2.2, 2.6, -2.8] }, rim2: { color: "#a8b8ff", intensity: 1.5, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#c4d8ff", ground: "#5a6a9a", intensity: 0.6 },
      setTint: "#d4e2ff", setLevel: 1.75, far: "#b8d0f8", glow: "#ffcf90", shafts: "#a8d0ff", shaftLevel: 0.09, particles: "snow", particleColor: "#ffffff", env: 0.24,
    },
    grade: { exposure: 1.0, bloom: 0.22, lift: "#10204a", warmth: 0.1, vignette: 0.38 },
  },
};
