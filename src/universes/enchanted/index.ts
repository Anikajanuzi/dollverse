import type { WornItem } from "@/core/types";
import type { Universe } from "../types";
import { quilt } from "../patterns";
import { ROOMS } from "./rooms";
import { collections, garments } from "./wardrobe";

const w = (id: string, colors: string[], pattern: WornItem["pattern"] = "plain"): WornItem => ({ id, colors, pattern });

const SATIN = { line: "#f0a8d2", rose: "#f79ac8", heart: "#ffe08a", crown: "#e2b04a" };
export const enchanted: Universe = {
  id: "enchanted",
  name: "Enchanted Kingdom",
  tagline: "Where every staircase leads to a ball",
  intro: "The candles are lit and the castle is waiting.",
  artStyle: {},
  theme: {
    "--ink": "#4a1f56", "--ink-soft": "#7d5189", "--paper": "#fff5fb", "--paper-2": "#fbdff0", "--frame": "#d9a441", "--frame-lo": "#8f5a17", "--frame-hi": "#fff0b8",
    "--gloss-a": "#ff9fd0", "--gloss-b": "#d23f92", "--gloss-ink": "#ffffff", "--accent": "#7a56c8", "--night": "#24114a", "--night-2": "#5a2f86",
    "--display": "'Cinzel Decorative', serif", "--radius": "22px",
    "--pattern": quilt(52, 60, SATIN, 0.5), "--pattern-soft": quilt(26, 30, SATIN, 0.42, 0.55), "--pattern-hot": quilt(26, 30, { line: "#ffffff", rose: "#ffffff", heart: "#ffe08a", crown: "#fff0b8" }, 0.34, 0.55),
  },
  rooms: ROOMS,
  collections,
  garments,
  hairStyles: ["storybook-waves", "royal-ringlets", "prima-bun", "plaited-crown", "mermaid-waves", "woodland-braid", "twin-plaits", "cloud-coils", "cloud-puffs", "box-braids", "half-up", "flick-bob", "sleek-long", "city-bob", "star-ponytail", "space-buns", "pop-pigtails"],
  starters: [
    { name: "Rosalind", pose: "dollbox", expression: "sweet",
      look: { skin: "#eebd9a", eyeColor: "#2f6fbe", eyeColor2: "#a9e0ff", hairStyle: "storybook-waves", hairColor: "#c98f4a", hairTips: "#e9be78", makeup: { lips: "#c9606c", shadow: "#d9b0c8", shadowAmount: 0.4, brow: "#8a5a34" } },
      outfit: { dress: w("rosewood-gown", ["#d9688f", "#fbe3d6", "#e8b64c"]), shoes: w("crystal-heels", ["#d8ecff", "#8fb8ff", "#e6e6f0"]) } },
    { name: "Imani", pose: "dollbox", expression: "sweet",
      look: { skin: "#ad6f49", eyeColor: "#5a3216", eyeColor2: "#c98a4b", hairStyle: "royal-ringlets", hairColor: "#3d2216", hairTips: "#5c3522", makeup: { lips: "#b3304f", shadow: "#a98be0", shadowAmount: 0.6, brow: "#1c1311" } },
      outfit: { dress: w("moonrise-ballgown", ["#7f9be6", "#efe2ff", "#f0cf78"]), head: w("swan-tiara", ["#f0cf78", "#b06ad8"]), shoes: w("crystal-heels", ["#d8ecff", "#8fb8ff", "#e6e6f0"]) } },
    { name: "Linnea", pose: "second", expression: "sweet",
      look: { skin: "#f6cfb4", eyeColor: "#2f8f6b", eyeColor2: "#b8f2c4", hairStyle: "prima-bun", hairColor: "#a63a1c", hairTips: "#e2703a", makeup: { lips: "#d98a86", brow: "#8a3a1c", freckles: 0.7 } },
      outfit: { dress: w("swan-tutu", ["#f3f1ff", "#dfe6ff", "#c8d4f0"]), legs: w("silk-tights", ["#fbdce6"]), shoes: w("pointe-slippers", ["#f3b8cf", "#e58ab0", "#d8b08a"]) } },
  ],
  poses: ["dollbox", "curtsy", "second", "arabesque", "offering", "princesswave", "wish", "blowkiss", "shyfold", "leap", "overshoulder", "hairflip", "wave", "hip"],
  reveal: "#fff2b0",
  slip: "#d977b4",
  music: "waltz",
};
