import type { WornItem } from "@/core/types";
import type { Universe } from "../types";
import { tartan } from "../patterns";
import { ROOMS } from "./rooms";
import { collections, garments } from "./wardrobe";

const w = (id: string, colors: string[], pattern: WornItem["pattern"] = "plain"): WornItem => ({ id, colors, pattern });

const PLAID = { band: "#a99af5", thread: "#4cc3f0", line: "#ff8fcf" };
export const district: Universe = {
  id: "district",
  name: "Fashion District",
  tagline: "Big hair, tall shoes, louder plans",
  intro: "The loft is open and the whole city is watching.",
  artStyle: { district: 1 },
  theme: {
    "--ink": "#3a1260", "--ink-soft": "#74479c", "--paper": "#fdf0ff", "--paper-2": "#dff3ff", "--frame": "#b9a8e8", "--frame-lo": "#5a3fa8", "--frame-hi": "#ffffff",
    "--gloss-a": "#7fe0ff", "--gloss-b": "#6a4be0", "--gloss-ink": "#ffffff", "--accent": "#e8359a", "--night": "#1a0f48", "--night-2": "#8a2fa0",
    "--display": "'Bungee', sans-serif", "--radius": "12px",
    "--pattern": tartan(48, { ...PLAID, star: "#ff8fcf" }, 0.22), "--pattern-soft": tartan(24, PLAID, 0.2), "--pattern-hot": tartan(24, { band: "#ffffff", thread: "#a8f4ff", line: "#ffd0f0" }, 0.2),
  },
  rooms: ROOMS,
  collections,
  garments,
  hairStyles: ["sleek-long", "half-up", "box-braids", "space-buns", "cloud-puffs", "flick-bob", "pop-pigtails", "star-ponytail", "city-bob", "cloud-coils", "royal-ringlets", "storybook-waves", "prima-bun", "woodland-braid", "twin-plaits", "plaited-crown", "mermaid-waves"],
  starters: [
    { name: "Zadie", pose: "hip", expression: "confident",
      look: { skin: "#c98a62", eyeColor: "#5a3216", eyeColor2: "#c98a4b", hairStyle: "sleek-long", hairColor: "#3d2216", hairTips: "#7a4526", makeup: { lips: "#b8607a", shadow: "#a98be0", shadowAmount: 0.8, dramatic: true, liner: 1, brow: "#1c1311" } },
      outfit: { top: w("baby-tee", ["#ff9ccf", "#ffffff", "#ffe6f4"]), bottom: w("flare-jeans", ["#5a86c8", "#ffffff", "#f0cf78"]), shoes: w("bubble-sneakers", ["#ffffff", "#ff9ccf", "#8d6be0"]), ears: w("mega-hoops", ["#f0cf78"]) } },
    { name: "Mika", pose: "sassy", expression: "smirk",
      look: { skin: "#f6cfb4", eyeColor: "#2f8f6b", eyeColor2: "#b8f2c4", hairStyle: "pop-pigtails", hairColor: "#a63a1c", hairTips: "#e2703a", makeup: { lips: "#c0506a", shadow: "#4fc7b4", shadowAmount: 0.7, dramatic: true, liner: 0.9, brow: "#8a3a1c", freckles: 0.5 } },
      outfit: { top: w("ribbed-turtleneck", ["#fff6f0"]), dress: w("pinafore-dress", ["#d8486a", "#ffffff", "#f0cf78"], "plaid"), legs: w("thigh-socks", ["#ffffff", "#d8486a"]), shoes: w("bubble-sneakers", ["#ffffff", "#d8486a", "#ffffff"]) } },
    { name: "Nova", pose: "hip", expression: "confident",
      look: { skin: "#6f4029", eyeColor: "#7a5bc9", eyeColor2: "#dcc4ff", hairStyle: "cloud-coils", hairColor: "#17110f", hairTips: "#2a2020", makeup: { lips: "#7a2338", shadow: "#5fa8e8", shadowAmount: 0.8, dramatic: true, liner: 1, brow: "#1c1311" } },
      outfit: { top: w("baby-tee", ["#ffffff", "#3b7fd6", "#bfe6ff"]), bottom: w("plaid-mini", ["#3b7fd6", "#ffffff", "#f0cf78"], "plaid"), outer: w("cloud-puffer", ["#9ce8ff", "#ffffff"]), legs: w("thigh-socks", ["#ffffff", "#3b7fd6"]), shoes: w("bubble-sneakers", ["#ffffff", "#9ce8ff", "#3b7fd6"]) } },
  ],
  poses: ["hip", "sassy", "bothhips", "peace", "runway", "dance", "blowkiss", "callme", "hairflip", "overshoulder", "kickback", "sidestep", "heartsup", "wave", "dollbox"],
  reveal: "#ffb0f0",
  slip: "#7a5be0",
  music: "bounce",
};
