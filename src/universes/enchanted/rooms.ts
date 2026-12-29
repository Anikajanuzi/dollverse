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

const palace: Room = {
  id: "palace", name: "Underwater palace",
  set: { file: "palace", floor: { a: "#fff0f6", b: "#9fdfe6", line: "#ffd9a8", pattern: "medallion", gloss: 0.34, radius: 7.5, dais: 1.53, daisColor: "#ffe4f0", light: 2.4, mark: "rings" } },
  things: [],
  backdrops: [
    light("lagoon", "Sunlit lagoon", {
      sky: ["#58d8f0", "#38a8dc", "#3a78c8"], stars: 0, moon: 0,
      key: { color: "#fff6ea", intensity: 3.0, position: [-2.4, 3.6, 2.9] }, fill: { color: "#a8e8ff", intensity: 0.65, position: [3, 1.6, 3] },
      rim: { color: "#8ff0ff", intensity: 2.6, position: [2.2, 2.6, -2.8] }, rim2: { color: "#ffb8e0", intensity: 1.5, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#b8f0ff", ground: "#8a9ad8", intensity: 0.8 },
      setTint: "#e8f8ff", setLevel: 1.45, far: "#c8f0ff", glow: "#ffe8d8", particles: "bubbles", particleColor: "#e8fbff", env: 0.3,
    }, { bloom: 0.24, lift: "#0c3060", warmth: 0.05, vignette: 0.32 }),
    light("deepsea", "Deep-sea glow", {
      sky: ["#1c5ab0", "#1c3a90", "#241c68"], stars: 0.2, moon: 0,
      key: { color: "#ffe8e8", intensity: 2.7, position: [-2.4, 3.6, 2.9] }, fill: { color: "#90a8ff", intensity: 0.55, position: [3, 1.6, 3] },
      rim: { color: "#60e8f0", intensity: 2.8, position: [2.2, 2.6, -2.8] }, rim2: { color: "#d088ff", intensity: 1.8, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#80a8ff", ground: "#5a4aa0", intensity: 0.55 },
      setTint: "#8aa4f8", setLevel: 1.0, far: "#6a80e0", glow: "#ffd0f0", particles: "bubbles", particleColor: "#a8f0ff", env: 0.24,
    }, { bloom: 0.36, lift: "#0c1450", warmth: -0.1, vignette: 0.44 }),
  ],
};
const village: Room = {
  id: "village", name: "Winter village",
  set: { file: "village", floor: { a: "#ffffff", b: "#d4e2fa", line: "#ffffff", pattern: "grass", gloss: 0, radius: 13, dais: 1.53, daisColor: "#f0f6ff", light: 3.0, mark: "rings" } },
  things: [visit("kitten", {})],
  backdrops: [
    light("snowyeve", "Snowy evening", {
      sky: ["#2a2f88", "#7a6cc8", "#ffb8c8"], stars: 0.6, moon: 1,
      key: { color: "#ffe8d4", intensity: 2.8, position: [-2.7, 3.4, 2.9] }, fill: { color: "#b0c0ff", intensity: 0.55, position: [3, 1.6, 3] },
      rim: { color: "#a8c8ff", intensity: 2.5, position: [2.2, 2.6, -2.8] }, rim2: { color: "#ffb888", intensity: 1.6, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#c0c8ff", ground: "#9a9ad0", intensity: 0.65 },
      setTint: "#c8c8ff", setLevel: 1.1, far: "#b8b0f0", glow: "#ffd090", particles: "snow", particleColor: "#ffffff", env: 0.25,
    }, { bloom: 0.3, lift: "#181850", warmth: 0.1, vignette: 0.38 }),
    light("frostymorning", "Frosty morning", {
      sky: ["#4a9cf0", "#a8d8ff", "#fff0f0"], stars: 0, moon: 0,
      key: { color: "#fff6e6", intensity: 3.1, position: [-2.7, 3.4, 2.9] }, fill: { color: "#d0e4ff", intensity: 0.65, position: [3, 1.6, 3] },
      rim: { color: "#e8f4ff", intensity: 2.3, position: [2.2, 2.6, -2.8] }, rim2: { color: "#ffd0dc", intensity: 1.3, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#e0f0ff", ground: "#c0c8e8", intensity: 0.85 },
      setTint: "#ffffff", setLevel: 1.3, far: "#f0f6ff", glow: "#8a7050", particles: "snow", particleColor: "#ffffff", env: 0.3,
    }, { bloom: 0.18, lift: "#28305c", warmth: 0.12, vignette: 0.24 }),
  ],
};
const library: Room = {
  id: "library", name: "Magical library",
  set: { file: "library", floor: { a: "#d8946a", b: "#a05c48", line: "#5a2c3a", pattern: "planks", gloss: 0.26, radius: 4.8, dais: 1.53, daisColor: "#d8b8f8", light: 2.0, mark: "star" } },
  things: [visit("kitten", {}), visit("musicbox", {})],
  backdrops: [
    light("candlelight", "Candlelight", {
      sky: ["#1c1c68", "#4a3aa0", "#a878d0"], stars: 1, moon: 1,
      key: { color: "#ffe4c4", intensity: 2.9, position: [-2.7, 3.2, 2.9] }, fill: { color: "#ffc0a8", intensity: 0.5, position: [3, 1.6, 3] },
      rim: { color: "#b0a0ff", intensity: 2.3, position: [2.2, 2.6, -2.8] }, rim2: { color: "#ffb070", intensity: 1.7, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#e8c0e0", ground: "#8a5a5a", intensity: 0.6 },
      setTint: "#ffe8dc", setLevel: 1.45, far: "#9a8ae0", glow: "#ffd498", particles: "stars", particleColor: "#ffe8a8", env: 0.25,
    }, { bloom: 0.28, lift: "#24103c", warmth: 0.32, vignette: 0.4 }),
    light("spellbound", "Spellbound night", {
      sky: ["#101450", "#2c3a9c", "#7a68d0"], stars: 1, moon: 1,
      key: { color: "#f4e8ff", intensity: 2.8, position: [-2.7, 3.2, 2.9] }, fill: { color: "#a0a8ff", intensity: 0.55, position: [3, 1.6, 3] },
      rim: { color: "#80e0ff", intensity: 2.6, position: [2.2, 2.6, -2.8] }, rim2: { color: "#d890ff", intensity: 1.8, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#a8a8ff", ground: "#5a4088", intensity: 0.55 },
      setTint: "#b0a0ff", setLevel: 1.2, far: "#7a80e0", glow: "#e8d0ff", particles: "fireflies", particleColor: "#c0f0ff", env: 0.24,
    }, { bloom: 0.36, lift: "#140c48", warmth: -0.05, vignette: 0.46 }),
  ],
};
const ballet: Room = {
  id: "ballet", name: "Ballet studio",
  set: { file: "ballet", floor: { a: "#f4c8a4", b: "#dba47e", line: "#a86a58", pattern: "planks", gloss: 0.3, radius: 9, dais: 1.53, daisColor: "#ffdce2", light: 2.2, mark: "rings" } },
  things: [visit("musicbox", {})],
  backdrops: [
    light("rehearsal", "Morning rehearsal", {
      stars: 0, moon: 0, key: { color: "#fff4e4", intensity: 3.1, position: [-2.7, 3.4, 2.9] }, fill: { color: "#ffd8e4", intensity: 0.65, position: [3, 1.6, 3] },
      rim: { color: "#e4ecff", intensity: 2.2, position: [2.2, 2.6, -2.8] }, rim2: { color: "#ffc8d4", intensity: 1.4, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#fff0f4", ground: "#d8a894", intensity: 0.85 },
      setTint: "#fff4f4", setLevel: 0.98, glow: "#a8a4b8", particles: "petals", particleColor: "#ffc8d8", env: 0.32,
    }, { bloom: 0.16, lift: "#3c1c40", warmth: 0.22, vignette: 0.24 }),
    light("encore", "Golden encore", {
      stars: 0, moon: 0, key: { color: "#ffe0b8", intensity: 3.0, position: [-2.7, 3.2, 2.9] }, fill: { color: "#ffb0c8", intensity: 0.5, position: [3, 1.6, 3] },
      rim: { color: "#ffc888", intensity: 2.6, position: [2.2, 2.6, -2.8] }, rim2: { color: "#d8a0ff", intensity: 1.6, position: [-2.6, 1.8, -2.2] }, hemi: { sky: "#ffc8c8", ground: "#a86a78", intensity: 0.6 },
      setTint: "#ffc4b0", setLevel: 1.1, glow: "#ffc888", particles: "stars", particleColor: "#ffe8b0", env: 0.27,
    }, { bloom: 0.28, lift: "#30103c", warmth: 0.42, vignette: 0.38 }),
  ],
};

export const ROOMS: Room[] = [
  { id: "ballroom", name: "Royal ballroom", set: { file: SET, floor: FLOOR, dress }, things: THINGS, backdrops: Object.entries(MOODS).map(([id, m]) => ({ id, ...m })) },
  garden, forest, theatre, tower, palace, village, library, ballet,
];
