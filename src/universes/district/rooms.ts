import type { Thing } from "@/engine/things";
import type { Backdrop, Room } from "../types";
import { FLOOR, MOODS, SET } from "./stage";
import { fireworks, jukebox, photobooth, sewing } from "./room-things";
import { THINGS } from "./things";

/** A light for a new room: the loft's, with what is different. */
const light = (id: string, name: string, mood: Partial<Backdrop["mood"]>, grade: Partial<Backdrop["grade"]> = {}): Backdrop => ({ id, name, mood: { ...MOODS.neon.mood, ...mood }, grade: { ...MOODS.neon.grade, ...grade } });
const visit = (id: string, change: Partial<Thing> = {}): Thing => ({ ...THINGS.find((q) => q.id === id)!, from: SET, ...change });

const mall: Room = {
  id: "mall", name: "Mega mall",
  set: { file: "mall", floor: { a: "#fff0f6", b: "#ff8cc4", line: "#ffd9a0", pattern: "terrazzo", gloss: 0.42, radius: 9, dais: 1.53, daisColor: "#ffe4f0", light: 2.6, daisLight: 1.6 } },
  things: [visit("puppy"), visit("gumball"), photobooth],
  backdrops: [
    light("saturday", "Saturday noon", {
      sky: ["#58b0f8", "#a8dcff", "#fff0f8"], stars: 0,
      key: { color: "#fff6ea", intensity: 3.0, position: [-2.7, 3.4, 2.9] }, fill: { color: "#ffc8e6", intensity: 0.7, position: [3, 1.6, 3] },
      rim: { color: "#c8f0ff", intensity: 1.9, position: [2.2, 2.6, -2.8] }, rim2: { color: "#ffb0d8", intensity: 1.4, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#f0e4ff", ground: "#d8a0c0", intensity: 0.85 },
      setLevel: 1.1, glow: "#fff0dc", particleColor: "#ffb0dc", env: 0.32,
    }, { bloom: 0.16, lift: "#3a1a4a", warmth: 0.18, vignette: 0.22 }),
    light("latenight", "Late-night shopping", {
      sky: ["#120c48", "#3a2a98", "#b060d0"], stars: 0.8, moon: 0,
      key: { color: "#ffe8dc", intensity: 2.8, position: [-2.7, 3.4, 2.9] }, fill: { color: "#c0a0ff", intensity: 0.55, position: [3, 1.6, 3] },
      rim: { color: "#80e0ff", intensity: 2.3, position: [2.2, 2.6, -2.8] }, rim2: { color: "#ff80c8", intensity: 1.8, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#b0a0ff", ground: "#7a4a90", intensity: 0.55 },
      setTint: "#a890f0", setLevel: 0.75, glow: "#ffe0d8", particleColor: "#a0f0ff", env: 0.26,
    }, { bloom: 0.32, lift: "#180c44", warmth: 0, vignette: 0.38 }),
  ],
};
const rooftop: Room = {
  id: "rooftop", name: "Rooftop party",
  set: { file: "rooftop", floor: { a: "#f0a880", b: "#b86a6a", line: "#6a3048", pattern: "planks", gloss: 0.14, radius: 9, dais: 1.53, daisColor: "#ffdce8", light: 2.0, daisLight: 1.6 } },
  things: [visit("puppy"), visit("boombox"), fireworks],
  backdrops: [
    light("sundown", "Sundown", {
      sky: ["#4a3aa8", "#ff6fa0", "#ffc070"], stars: 0.35, moon: 0,
      key: { color: "#ffe2c0", intensity: 2.9, position: [-2.7, 3.2, 2.9] }, fill: { color: "#ff9fc8", intensity: 0.6, position: [3, 1.6, 3] },
      rim: { color: "#ffb060", intensity: 2.2, position: [2.2, 2.6, -2.8] }, rim2: { color: "#ff7ab0", intensity: 1.6, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#ffc0c8", ground: "#8a4a78", intensity: 0.65 },
      setTint: "#ffeee4", setLevel: 1.6, far: "#ffc8d8", glow: "#ffd8b0", particles: "stars", particleColor: "#ffe0a0",
    }, { bloom: 0.26, lift: "#30103a", warmth: 0.4, vignette: 0.32 }),
    light("citynight", "City lights", {
      sky: ["#0c0c40", "#2c2a88", "#a050b8"], stars: 0.9, moon: 1,
      key: { color: "#ffe0c8", intensity: 2.7, position: [-2.7, 3.2, 2.9] }, fill: { color: "#a8a0ff", intensity: 0.5, position: [3, 1.6, 3] },
      rim: { color: "#70d8ff", intensity: 2.3, position: [2.2, 2.6, -2.8] }, rim2: { color: "#ff78c0", intensity: 1.8, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#9890f0", ground: "#5a3a78", intensity: 0.5 },
      setTint: "#9a90f0", setLevel: 1.1, far: "#8078e0", glow: "#ffe0b0", particles: "stars", particleColor: "#ffe0a0",
    }, { bloom: 0.34, lift: "#100a3c", warmth: 0.05, vignette: 0.4 }),
  ],
};
const studio: Room = {
  id: "studio", name: "Design studio",
  set: { file: "studio", floor: { a: "#f8d0a0", b: "#d89a6a", line: "#9a5a40", pattern: "planks", gloss: 0.2, radius: 9, dais: 1.53, daisColor: "#fff0e0", light: 1.9, daisLight: 1.6 } },
  things: [visit("puppy"), sewing],
  backdrops: [
    light("inspired", "Bright ideas", {
      sky: ["#4aa8f8", "#a0dcff", "#fff4e0"], stars: 0,
      key: { color: "#fff4e4", intensity: 3.0, position: [-2.7, 3.4, 2.9] }, fill: { color: "#ffd8d0", intensity: 0.65, position: [3, 1.6, 3] },
      rim: { color: "#fff0d0", intensity: 2.2, position: [2.2, 2.6, -2.8] }, rim2: { color: "#a8f0e8", intensity: 1.3, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#fff0f0", ground: "#d8a888", intensity: 0.85 },
      setLevel: 1.35, far: "#ffffff", glow: "#fff0d8", particles: "stars", particleColor: "#fff4c8", env: 0.3,
    }, { bloom: 0.15, lift: "#38203a", warmth: 0.3, vignette: 0.24 }),
    light("deadline", "Night before the show", {
      sky: ["#101248", "#3c3090", "#d070a8"], stars: 0.7, moon: 1,
      key: { color: "#ffdcb8", intensity: 2.8, position: [-2.7, 3.4, 2.9] }, fill: { color: "#b8a0ff", intensity: 0.5, position: [3, 1.6, 3] },
      rim: { color: "#90a8ff", intensity: 2.2, position: [2.2, 2.6, -2.8] }, rim2: { color: "#ffb080", intensity: 1.6, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#b0a0f0", ground: "#7a5070", intensity: 0.55 },
      setTint: "#b098e8", setLevel: 0.95, far: "#7a78d8", glow: "#ffd090", particles: "stars", particleColor: "#fff0c0", env: 0.24,
    }, { bloom: 0.28, lift: "#1a0e40", warmth: 0.2, vignette: 0.4 }),
  ],
};
const arcade: Room = {
  id: "arcade", name: "Roller arcade",
  set: { file: "arcade", floor: { a: "#ff8fd0", b: "#4a3ab0", line: "#7ef0ff", pattern: "checker", gloss: 0.7, radius: 9, dais: 1.53, daisColor: "#e8d8ff", light: 1.3, daisLight: 1.6 } },
  things: [visit("puppy"), visit("disco", { at: [1.15, 1.85, -1.2] }), jukebox],
  backdrops: [
    light("blacklight", "Neon night", { setLevel: 1.75, rim: { color: "#6fe8ff", intensity: 2.0, position: [2.2, 2.6, -2.8] } }, { bloom: 0.28 }),
    light("matinee", "Birthday skate", {
      key: { color: "#fff0e0", intensity: 3.0, position: [-2.7, 3.4, 2.9] }, fill: { color: "#ffd0b8", intensity: 0.6, position: [3, 1.6, 3] },
      rim: { color: "#ffe0a0", intensity: 2.0, position: [2.2, 2.6, -2.8] }, rim2: { color: "#ff9ac8", intensity: 1.5, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#ffe0e8", ground: "#b07090", intensity: 0.75 },
      setTint: "#ffe8d0", setLevel: 2.6, glow: "#fff0d0", particleColor: "#ffe45c", env: 0.3,
    }, { bloom: 0.2, lift: "#3a1a3c", warmth: 0.3, vignette: 0.26 }),
  ],
};

const teen: Room = {
  id: "teen", name: "2004 bedroom",
  set: { file: "teen", floor: { a: "#ffd8f0", b: "#c8a0f0", line: "#ffffff", pattern: "checker", gloss: 0.35, radius: 9, dais: 1.53, daisColor: "#ff9cd4", light: 1.9, daisLight: 1.5, mark: "star" } },
  things: [visit("puppy"), visit("boombox"), visit("lava")],
  backdrops: [
    light("afterschool", "After school", {
      sky: ["#4a9cf4", "#a0dcff", "#ffe4f0"], stars: 0, moon: 0,
      key: { color: "#fff4ea", intensity: 2.9, position: [-2.7, 3.2, 2.9] }, fill: { color: "#ffc4e8", intensity: 0.65, position: [3, 1.6, 3] },
      rim: { color: "#c8f0ff", intensity: 1.9, position: [2.2, 2.6, -2.8] }, rim2: { color: "#ff9cd8", intensity: 1.5, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#f0e0ff", ground: "#c880c0", intensity: 0.75 },
      setLevel: 1.15, glow: "#fff0d8", particles: "stars", particleColor: "#ffe0f8", env: 0.3,
    }, { bloom: 0.18, lift: "#341648", warmth: 0.16, vignette: 0.24 }),
    light("sleepover", "Sleepover glow", {
      sky: ["#181050", "#40309c", "#a058c8"], stars: 1, moon: 0,
      key: { color: "#ffe4e4", intensity: 2.7, position: [-2.7, 3.2, 2.9] }, fill: { color: "#a0a8ff", intensity: 0.6, position: [3, 1.6, 3] },
      rim: { color: "#70e4ff", intensity: 2.3, position: [2.2, 2.6, -2.8] }, rim2: { color: "#ff70c8", intensity: 1.9, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#b0a0ff", ground: "#7a4aa0", intensity: 0.55 },
      setTint: "#a890ff", setLevel: 0.95, glow: "#ffd8f0", particles: "stars", particleColor: "#e8ffc0", env: 0.26,
    }, { bloom: 0.36, lift: "#160a48", warmth: 0, vignette: 0.42 }),
  ],
};

export const ROOMS: Room[] = [
  { id: "loft", name: "Style loft", set: { file: SET, floor: FLOOR }, things: THINGS, backdrops: Object.entries(MOODS).map(([id, m]) => ({ id, ...m })) },
  mall, rooftop, studio, arcade, teen,
];
