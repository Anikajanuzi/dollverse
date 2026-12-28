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
};
