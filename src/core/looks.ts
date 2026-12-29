import type { Look } from "./types";

export const SKINS = ["#fde3d3", "#f6cfb4", "#eebd9a", "#e0a47c", "#c98a62", "#ad6f49", "#8d5636", "#6f4029", "#54301f", "#3d2217", "#c9b2e8", "#a8dcd0", "#a8c8f0", "#8fcf98", "#f4b0cc", "#dfe4f0", "#8f7ad0"];
export const EYES: [string, string][] = [
  ["#2f6fbe", "#a9e0ff"], ["#2f8f6b", "#b8f2c4"], ["#5a3216", "#c98a4b"], ["#2b170d", "#7a4a2b"], ["#7a5bc9", "#dcc4ff"], ["#8a8f3c", "#e8e0a0"], ["#5d6f86", "#d6e6f2"], ["#c23a7c", "#ffc0e0"], ["#c98a1e", "#fff0a0"], ["#178a9c", "#a6fff0"],
  ["#1f3f8f", "#6fb4ff"], ["#8a2b3a", "#ffb09a"], ["#3f3f52", "#b8b8d8"], ["#6b8f2f", "#f0e08a"], ["#8a3fa8", "#ff9fe8"], ["#c0c8d8", "#ffffff"],
];
export const HAIRS: [string, string][] = [
  ["#f0cf86", "#fff0c4"], ["#c98f4a", "#e9be78"], ["#7a4526", "#a96a3c"], ["#3d2216", "#5c3522"], ["#17110f", "#2a2020"], ["#a63a1c", "#e2703a"], ["#e9e4ee", "#ffffff"], ["#f38cc0", "#ffd0ea"], ["#8d6be0", "#e0b8ff"], ["#3b7fd6", "#9ce8ff"], ["#2f9d86", "#b6f7d8"], ["#d42a5b", "#ff9a6b"],
  ["#e8b48a", "#ffe6cc"], ["#5a1f2a", "#c0405a"], ["#1a1118", "#8d6be0"], ["#12141c", "#3b7fd6"], ["#6a3a24", "#f38cc0"], ["#c8b8e8", "#a8e8ff"], ["#ff8a6b", "#ffd86b"], ["#4a4a58", "#c8c8d8"],
];
export const LIPS = ["#d98a86", "#c0506a", "#e0457b", "#b3202f", "#7a2338", "#f58fb4", "#a8583f", "#6b2f5e", "#e8705a", "#2b1420", "#ff5fa0", "#d8a090", "#8a1a2a", "#b060c0", "#ff8f70", "#5a2a20"];
export const SHADOWS = ["#d9b0c8", "#a98be0", "#5fa8e8", "#4fc7b4", "#d8a24a", "#8a4a3a", "#e86aa8", "#4a4a68", "#f2e2b8", "#6ab04c", "#ff8f70", "#c0304a", "#3a5fc0", "#c8b0a0", "#ffd84a", "#1a1420"];
export const BROWS = ["#c79a55", "#8a5a34", "#4a2f22", "#1c1311", "#8a3a1c", "#9a8aa6"];
export const HAIR_NAMES: Record<string, string> = {
  "storybook-waves": "Storybook waves", "sleek-long": "Mile-long sleek", "city-bob": "City bob", "royal-ringlets": "Royal ringlets", "prima-bun": "Prima bun",
  "star-ponytail": "Star ponytail", "woodland-braid": "Woodland braid", "cloud-coils": "Cloud coils", "space-buns": "Space buns", "pop-pigtails": "Pop pigtails",
  "mermaid-waves": "Mermaid waves", "flick-bob": "Flicked lob", "half-up": "Half-up pony", "twin-plaits": "Twin plaits", "plaited-crown": "Plaited crown", "box-braids": "Box braids", "cloud-puffs": "Cloud puffs",
  "big-blowout": "Big blowout", "ribbon-ponytail": "Ribbon ponytail", "starlet-waves": "Starlet waves",
  "snake-locks": "Snake locks", "midnight-beehive": "Midnight beehive", "batwing-buns": "Batwing buns", "moonlit-straight": "Moonlit straight", "wild-shag": "Wild shag",
  "siren-curls": "Siren curls", "seafoam-bob": "Seafoam bob", "tide-braid": "Pearl tide braid", "coral-updo": "Coral updo", "jellyfish-cut": "Jellyfish cut",
  "saturn-buns": "Saturn buns", "comet-ponytail": "Comet ponytail", "zero-g-waves": "Zero gravity waves", "nova-bob": "Nova bob", "orbit-loops": "Orbit loops",
};
export const SHAPES: { id: Look["shape"]; name: string }[] = [{ id: "classic", name: "Classic" }, { id: "curvy", name: "Curvy" }, { id: "slim", name: "Slender" }, { id: "straight", name: "Athletic" }];
export const FACE_SLIDERS: { key: string; name: string; min: number }[] = [
  { key: "eyeSize", name: "Eye size", min: -0.8 }, { key: "eyeTilt", name: "Eye tilt", min: -1 }, { key: "noseWidth", name: "Nose width", min: -0.8 }, { key: "noseLength", name: "Nose length", min: -0.8 },
  { key: "noseBridge", name: "Nose bridge", min: -0.6 }, { key: "lips", name: "Lip fullness", min: -0.7 }, { key: "mouthWidth", name: "Mouth width", min: -0.8 }, { key: "jaw", name: "Jaw", min: -0.8 },
  { key: "round", name: "Roundness", min: -0.7 }, { key: "cheek", name: "Cheekbones", min: -0.8 },
];

export const DEFAULT_LOOK: Look = {
  skin: "#eebd9a", undertone: 0.5, eyeColor: "#2f6fbe", eyeColor2: "#a9e0ff", pupil: "round", hairStyle: "storybook-waves", hairColor: "#c98f4a", hairTips: "#e9be78",
  face: {}, shape: "classic", shapeAmount: 0.8, height: 1, elfEars: 0,
  makeup: {
    lips: "#c0506a", lipsAmount: 0.7, gloss: 0.6, shadow: "#d9b0c8", shadowAmount: 0.5, dramatic: false, shimmer: 0.3, blush: "#e8788a", blushAmount: 0.6, liner: 0.6,
    brow: "#8a5a34", browBold: 0.3, freckles: 0, paint: "none", paintColor: "#ffe9a8",
    shadow2: "#a98be0", shadow2Amount: 0, glow: 0, ombre: 0, lash: "",
  },
};
export type LookPatch = Omit<Partial<Look>, "makeup"> & { makeup?: Partial<Look["makeup"]> };
export const mergeLook = (a: Look, b: LookPatch): Look => ({ ...a, ...b, face: { ...a.face, ...b.face }, makeup: { ...a.makeup, ...b.makeup } });

/** Whole faces to try in one tap. Each sets only make-up, so nothing about the doll herself changes. */
export const MAKEUP_LOOKS: { id: string; name: string; makeup: Partial<Look["makeup"]> }[] = [
  { id: "fresh", name: "Fresh petal", makeup: { lips: "#e07a90", lipsAmount: 0.55, gloss: 0.8, ombre: 0, shadow: "#f3c4d4", shadowAmount: 0.4, shadow2Amount: 0, dramatic: false, shimmer: 0.3, blush: "#f58fb4", blushAmount: 0.8, liner: 0.4, glow: 0.6, lash: "", paint: "none" } },
  { id: "ballerina", name: "Prima rose", makeup: { lips: "#c9405e", lipsAmount: 0.85, gloss: 0.4, ombre: 0.2, shadow: "#f2c8b8", shadowAmount: 0.6, shadow2: "#a8586a", shadow2Amount: 0.9, dramatic: true, shimmer: 0.3, blush: "#e8788a", blushAmount: 0.8, liner: 0.9, glow: 0.5, lash: "", paint: "none" } },
  { id: "butterfly", name: "Butterfly queen", makeup: { lips: "#d868a8", lipsAmount: 0.7, gloss: 0.8, ombre: 0.3, shadow: "#7fb8ff", shadowAmount: 0.7, shadow2: "#b060e0", shadow2Amount: 1, dramatic: true, shimmer: 0.8, blush: "#f58fb4", blushAmount: 0.6, liner: 0.7, glow: 0.6, lash: "#4a2a8a", paint: "butterfly", paintColor: "#7a5bd8" } },
  { id: "moonmaiden", name: "Moon maiden", makeup: { lips: "#a87a9a", lipsAmount: 0.7, gloss: 0.6, ombre: 0.2, shadow: "#c8d0f0", shadowAmount: 0.7, shadow2: "#5a62a8", shadow2Amount: 1, dramatic: true, shimmer: 1, blush: "#b06ad8", blushAmount: 0.35, liner: 0.7, glow: 0.9, lash: "", paint: "moon", paintColor: "#f4f0ff" } },
  { id: "snowqueen", name: "Snow queen", makeup: { lips: "#c890b0", lipsAmount: 0.75, gloss: 0.9, ombre: 0.3, shadow: "#e8f4ff", shadowAmount: 0.8, shadow2: "#5fa8e8", shadow2Amount: 0.9, dramatic: true, shimmer: 1, blush: "#e89ab8", blushAmount: 0.6, liner: 0.5, glow: 1, lash: "#dcecff", paint: "frost", paintColor: "#ffffff" } },
  { id: "woodland", name: "Woodland fae", makeup: { lips: "#a8583f", lipsAmount: 0.6, gloss: 0.4, ombre: 0, shadow: "#c8d88a", shadowAmount: 0.7, shadow2: "#2f7a4a", shadow2Amount: 1, dramatic: true, shimmer: 0.6, blush: "#e8705a", blushAmount: 0.6, liner: 0.5, glow: 0.5, lash: "", paint: "vine", paintColor: "#d8f0a0" } },
  { id: "popstar", name: "Pop star", makeup: { lips: "#e0457b", lipsAmount: 0.8, gloss: 1, ombre: 0.3, shadow: "#9ce0ff", shadowAmount: 0.9, shadow2: "#f060b0", shadow2Amount: 1, dramatic: true, shimmer: 1, blush: "#f58fb4", blushAmount: 0.5, liner: 0.9, glow: 0.6, lash: "", paint: "gems", paintColor: "#ffffff" } },
  { id: "bronze", name: "Bronze nights", makeup: { lips: "#a8583f", lipsAmount: 0.75, gloss: 1, ombre: 0.7, shadow: "#e8b868", shadowAmount: 0.9, shadow2: "#6a3420", shadow2Amount: 1, dramatic: true, shimmer: 0.7, blush: "#a8583f", blushAmount: 0.6, liner: 1, glow: 0.9, lash: "", paint: "none" } },
  { id: "sunset", name: "Sunset strip", makeup: { lips: "#e8705a", lipsAmount: 0.8, gloss: 0.9, ombre: 0.2, shadow: "#ffc85a", shadowAmount: 0.95, shadow2: "#e0405a", shadow2Amount: 1, dramatic: true, shimmer: 0.5, blush: "#e8705a", blushAmount: 0.7, liner: 0.8, glow: 0.6, lash: "", paint: "none" } },
  { id: "smoky", name: "City smoke", makeup: { lips: "#b87a78", lipsAmount: 0.75, gloss: 0.7, ombre: 0.5, shadow: "#8a7a8a", shadowAmount: 0.9, shadow2: "#1a1420", shadow2Amount: 1, dramatic: true, shimmer: 0.3, blush: "#c0506a", blushAmount: 0.35, liner: 1, glow: 0.7, lash: "", paint: "none" } },
  { id: "cherry", name: "Cherry cola", makeup: { lips: "#8a1a2a", lipsAmount: 0.95, gloss: 1, ombre: 0.6, shadow: "#d8a090", shadowAmount: 0.6, shadow2: "#7a2030", shadow2Amount: 0.8, dramatic: false, shimmer: 0.2, blush: "#c0506a", blushAmount: 0.6, liner: 1, glow: 0.5, lash: "", paint: "none" } },
  { id: "sweetheart", name: "Sweetheart", makeup: { lips: "#ff5fa0", lipsAmount: 0.75, gloss: 1, ombre: 0, shadow: "#ffc0dc", shadowAmount: 0.8, shadow2: "#e86aa8", shadow2Amount: 0.8, dramatic: false, shimmer: 0.6, blush: "#f58fb4", blushAmount: 1, liner: 0.7, glow: 0.7, lash: "", paint: "heart", paintColor: "#ff5fa0" } },
];
