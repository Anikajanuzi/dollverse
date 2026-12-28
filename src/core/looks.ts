import type { Look } from "./types";

export const SKINS = ["#fde3d3", "#f6cfb4", "#eebd9a", "#e0a47c", "#c98a62", "#ad6f49", "#8d5636", "#6f4029", "#54301f", "#3d2217", "#c9b2e8", "#a8dcd0"];
export const EYES: [string, string][] = [
  ["#2f6fbe", "#a9e0ff"], ["#2f8f6b", "#b8f2c4"], ["#5a3216", "#c98a4b"], ["#2b170d", "#7a4a2b"], ["#7a5bc9", "#dcc4ff"], ["#8a8f3c", "#e8e0a0"], ["#5d6f86", "#d6e6f2"], ["#c23a7c", "#ffc0e0"], ["#c98a1e", "#fff0a0"], ["#178a9c", "#a6fff0"],
];
export const HAIRS: [string, string][] = [
  ["#f0cf86", "#fff0c4"], ["#c98f4a", "#e9be78"], ["#7a4526", "#a96a3c"], ["#3d2216", "#5c3522"], ["#17110f", "#2a2020"], ["#a63a1c", "#e2703a"], ["#e9e4ee", "#ffffff"], ["#f38cc0", "#ffd0ea"], ["#8d6be0", "#e0b8ff"], ["#3b7fd6", "#9ce8ff"], ["#2f9d86", "#b6f7d8"], ["#d42a5b", "#ff9a6b"],
];
export const LIPS = ["#d98a86", "#c0506a", "#e0457b", "#b3202f", "#7a2338", "#f58fb4", "#a8583f", "#6b2f5e", "#e8705a", "#2b1420"];
export const SHADOWS = ["#d9b0c8", "#a98be0", "#5fa8e8", "#4fc7b4", "#d8a24a", "#8a4a3a", "#e86aa8", "#4a4a68", "#f2e2b8", "#6ab04c"];
export const BROWS = ["#c79a55", "#8a5a34", "#4a2f22", "#1c1311", "#8a3a1c", "#9a8aa6"];
export const HAIR_NAMES: Record<string, string> = {
  "storybook-waves": "Storybook waves", "sleek-long": "Mile-long sleek", "city-bob": "City bob", "royal-ringlets": "Royal ringlets", "prima-bun": "Prima bun",
  "star-ponytail": "Star ponytail", "woodland-braid": "Woodland braid", "cloud-coils": "Cloud coils", "space-buns": "Space buns", "pop-pigtails": "Pop pigtails",
  "mermaid-waves": "Mermaid waves", "flick-bob": "Flicked lob", "half-up": "Half-up pony", "twin-plaits": "Twin plaits", "plaited-crown": "Plaited crown", "box-braids": "Box braids", "cloud-puffs": "Cloud puffs",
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
  },
};
export type LookPatch = Omit<Partial<Look>, "makeup"> & { makeup?: Partial<Look["makeup"]> };
export const mergeLook = (a: Look, b: LookPatch): Look => ({ ...a, ...b, face: { ...a.face, ...b.face }, makeup: { ...a.makeup, ...b.makeup } });
