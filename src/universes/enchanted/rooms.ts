import type { Thing } from "@/engine/things";
import type { Backdrop, Room } from "../types";
import { dress, FLOOR, MOODS, SET } from "./stage";
import { bluebird, horse, swan, toadstools } from "./room-things";
import { THINGS } from "./things";

/** A light for a new room: the ballroom's, with what is different. */
const light = (id: string, name: string, mood: Partial<Backdrop["mood"]>, grade: Partial<Backdrop["grade"]> = {}): Backdrop => ({ id, name, mood: { ...MOODS.starlit.mood, ...mood }, grade: { ...MOODS.starlit.grade, ...grade } });
const visit = (id: string, change: Partial<Thing>): Thing => ({ ...THINGS.find((q) => q.id === id)!, from: SET, ...change });
const butterflies = (n: number) => THINGS.filter((q) => q.id.startsWith("butterfly")).slice(0, n).map((q) => ({ ...q, from: SET }));

const garden: Room = {
  id: "garden", name: "Rose garden",
  set: { file: "garden", floor: { a: "#ffe9d8", b: "#f3cdb8", line: "#c98f78", pattern: "paving", gloss: 0.06, radius: 6.9, dais: 1.53, daisColor: "#fff0e4", light: 3.2, mark: "rings" } },
  things: [visit("kitten", {}), bluebird, ...butterflies(6)],
  backdrops: [
    light("roses", "Sunny morning", {
      sky: ["#2f86e8", "#86c8ff", "#ffeede"], stars: 0, moon: 0,
      key: { color: "#fff0d6", intensity: 3.3, position: [-2.7, 3.4, 2.9] }, fill: { color: "#ffd8e8", intensity: 0.7, position: [3, 1.6, 3] },
      rim: { color: "#fff0c8", intensity: 2.4, position: [2.2, 2.6, -2.8] }, rim2: { color: "#ffc4dc", intensity: 1.3, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#cfe6ff", ground: "#a8b888", intensity: 0.9 },
      setTint: "#ffffff", setLevel: 1.25, far: "#ffffff", glow: "#ffe0b0", particles: "petals", particleColor: "#ffb6d2", env: 0.3,
    }, { bloom: 0.16, lift: "#3a2448", warmth: 0.3, vignette: 0.22 }),
    light("lanterns", "Moonlit roses", {
      sky: ["#1c1c68", "#5a4aa8", "#e09ac8"], stars: 0.9, moon: 1,
      key: { color: "#ffe6d0", intensity: 2.8, position: [-2.7, 3.4, 2.9] }, fill: { color: "#b0b8ff", intensity: 0.5, position: [3, 1.6, 3] },
      rim: { color: "#a8b8ff", intensity: 2.4, position: [2.2, 2.6, -2.8] }, rim2: { color: "#ffa8d0", intensity: 1.4, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#a8a8f0", ground: "#6a5a88", intensity: 0.6 },
      setTint: "#a8a4f0", setLevel: 0.85, far: "#9a8ee0", glow: "#ffd8a0", particles: "fireflies", particleColor: "#ffe9a0", env: 0.24,
    }, { bloom: 0.32, lift: "#161048", warmth: 0.05, vignette: 0.4 }),
  ],
};
const forest: Room = {
  id: "forest", name: "Fairy forest",
  set: { file: "forest", floor: { a: "#6fc08a", b: "#2f6a6a", line: "#e8d8ff", pattern: "grass", gloss: 0, radius: 13, dais: 1.53, daisColor: "#8fce7a", light: 2.6, mark: "moss" } },
  things: [visit("kitten", {}), toadstools, ...butterflies(6)],
  backdrops: [
    light("fireflies", "Firefly night", {
      sky: ["#1c2a78", "#3f6ab8", "#8fd0e0"], stars: 0.8, moon: 1,
      key: { color: "#ffe8cc", intensity: 2.8, position: [-2.7, 3.2, 2.9] }, fill: { color: "#a8c8ff", intensity: 0.5, position: [3, 1.6, 3] },
      rim: { color: "#8fe8e0", intensity: 2.2, position: [2.2, 2.6, -2.8] }, rim2: { color: "#d8a0ff", intensity: 1.5, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#a0c8f0", ground: "#3a6a5a", intensity: 0.65 },
      setTint: "#f0f4ff", setLevel: 1.7, far: "#a8c0f0", glow: "#ffd8a0", particles: "fireflies", particleColor: "#fff09a", env: 0.24,
    }, { bloom: 0.3, lift: "#0c2048", warmth: 0.12, vignette: 0.4 }),
    light("glade", "Misty morning", {
      sky: ["#5ab8e8", "#b0ecd8", "#fff6d0"], stars: 0, moon: 0,
      key: { color: "#fff4d8", intensity: 3.1, position: [-2.7, 3.4, 2.9] }, fill: { color: "#d0f0d8", intensity: 0.6, position: [3, 1.6, 3] },
      rim: { color: "#fff0b0", intensity: 2.5, position: [2.2, 2.6, -2.8] }, rim2: { color: "#a8f0d0", intensity: 1.3, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#e0fff0", ground: "#7aa878", intensity: 0.8 },
      setTint: "#fff8dc", setLevel: 2.5, far: "#e8fff0", glow: "#fff0c0", particles: "petals", particleColor: "#fff4c0", env: 0.28,
    }, { bloom: 0.24, lift: "#1c3a40", warmth: 0.3, vignette: 0.26 }),
  ],
};
const theatre: Room = {
  id: "theatre", name: "Swan theatre",
  set: { file: "theatre", floor: { a: "#e8b48a", b: "#b97a56", line: "#6a3a30", pattern: "planks", gloss: 0.22, radius: 9, dais: 1.53, daisColor: "#f0c49c", light: 2.0, mark: "boards" } },
  things: [visit("kitten", {}), swan],
  backdrops: [
    light("premiere", "Opening night", {
      stars: 0, moon: 0, key: { color: "#fff0dc", intensity: 3.3, position: [-2.4, 3.6, 2.9] }, fill: { color: "#ffb8d8", intensity: 0.45, position: [3, 1.6, 3] },
      rim: { color: "#b8b0ff", intensity: 2.4, position: [2.2, 2.6, -2.8] }, rim2: { color: "#ffc48a", intensity: 1.5, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#e0b8f0", ground: "#a86a5a", intensity: 0.55 },
      setTint: "#ffffff", setLevel: 1.6, glow: "#ffe0a8", particles: "petals", particleColor: "#ffc0d8", env: 0.26,
    }, { bloom: 0.22, lift: "#2a1038", warmth: 0.3, vignette: 0.44 }),
    light("lakeside", "Moonlight ballet", {
      stars: 0, moon: 0, key: { color: "#f0ecff", intensity: 3.1, position: [-2.4, 3.6, 2.9] }, fill: { color: "#90a8ff", intensity: 0.5, position: [3, 1.6, 3] },
      rim: { color: "#90d8ff", intensity: 2.8, position: [2.2, 2.6, -2.8] }, rim2: { color: "#b898ff", intensity: 1.7, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#a0b8ff", ground: "#5a4a88", intensity: 0.55 },
      setTint: "#a0b0ff", setLevel: 1.35, glow: "#d8e4ff", particles: "snow", particleColor: "#e8f0ff", env: 0.24,
    }, { bloom: 0.3, lift: "#101848", warmth: -0.1, vignette: 0.5 }),
  ],
};
const tower: Room = {
  id: "tower", name: "Princess tower",
  set: { file: "tower", floor: { a: "#f0c4b8", b: "#c98a96", line: "#8a4a68", pattern: "planks", gloss: 0.2, radius: 4.6, dais: 1.53, daisColor: "#ffc4de", light: 2.0, mark: "rings" } },
  things: [visit("kitten", {}), visit("musicbox", {}), horse],
  backdrops: [
    light("daydream", "Daydream", {
      sky: ["#7a8cf0", "#f0b0e0", "#ffe0c8"], stars: 0, moon: 0,
      key: { color: "#fff0e0", intensity: 3.0, position: [-2.7, 3.2, 2.9] }, fill: { color: "#ffc8e8", intensity: 0.6, position: [3, 1.6, 3] },
      rim: { color: "#d8c0ff", intensity: 2.2, position: [2.2, 2.6, -2.8] }, rim2: { color: "#ffb8d8", intensity: 1.4, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#e8d0ff", ground: "#c08a9a", intensity: 0.75 },
      setTint: "#ffffff", setLevel: 1.45, far: "#ffffff", glow: "#ffe0b0", particles: "stars", particleColor: "#fff0c0", env: 0.28,
    }, { bloom: 0.2, lift: "#32184a", warmth: 0.28, vignette: 0.28 }),
    light("bedtime", "Bedtime stars", {
      sky: ["#141850", "#3a3a98", "#a878c8"], stars: 1, moon: 1,
      key: { color: "#ffdfc0", intensity: 2.7, position: [-2.7, 3.2, 2.9] }, fill: { color: "#b8a8ff", intensity: 0.5, position: [3, 1.6, 3] },
      rim: { color: "#a0b0ff", intensity: 2.2, position: [2.2, 2.6, -2.8] }, rim2: { color: "#ffb0a0", intensity: 1.5, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#b0a0f0", ground: "#6a4a78", intensity: 0.55 },
      setTint: "#b8a0f0", setLevel: 0.95, far: "#8a8ae0", glow: "#ffcf88", particles: "stars", particleColor: "#fff0c0", env: 0.22,
    }, { bloom: 0.3, lift: "#180e44", warmth: 0.15, vignette: 0.42 }),
  ],
};

export const ROOMS: Room[] = [
  { id: "ballroom", name: "Royal ballroom", set: { file: SET, floor: FLOOR, dress }, things: THINGS, backdrops: Object.entries(MOODS).map(([id, m]) => ({ id, ...m })) },
  garden, forest, theatre, tower,
];
