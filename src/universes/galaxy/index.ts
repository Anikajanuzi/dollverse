import type { WornItem } from "@/core/types";
import { orbits } from "../patterns";
import type { Universe } from "../types";
import { BACKDROPS, FLOORS } from "./stage";
import { THINGS } from "./things";
import { collections, garments } from "./wardrobe";

const w = (id: string, colors: string[], pattern: WornItem["pattern"] = "plain"): WornItem => ({ id, colors, pattern });

export const galaxy: Universe = {
  id: "galaxy",
  name: "Galaxy World",
  tagline: "Couture for zero gravity",
  intro: "The star liner is waiting. Step aboard, float to your dressing room and get ready to shine.",
  artStyle: { district: 0.3 },
  theme: {
    "--ink": "#241a6c", "--ink-soft": "#5650a8", "--paper": "#f4f4ff", "--paper-2": "#dcdcff", "--frame": "#9aa4f4", "--frame-lo": "#3a36a8", "--frame-hi": "#ffffff",
    "--gloss-a": "#6f8cff", "--gloss-b": "#4a2cc8", "--gloss-ink": "#ffffff", "--accent": "#4a36d8", "--night": "#0c0a38", "--night-2": "#4a30b0",
    "--pattern": orbits(92, { line: "#6a78e8", planet: "#7a5af0", moon: "#ff7a9c", star: "#28b8c8" }, 0.24, 1.15),
    "--pattern-soft": orbits(48, { line: "#6a78e8", planet: "#7a5af0", moon: "#ff7a9c", star: "#28b8c8" }, 0.34, 0.72), "--pattern-hot": orbits(48, { line: "#ffffff", planet: "#ffd0f4", moon: "#ffe98a", star: "#a8fff4" }, 0.38, 0.72),
    "--display": "'Righteous', cursive", "--radius": "30px",
  },
  rooms: [
    { id: "deck", name: "Star liner deck", set: { file: "galaxy-deck", floor: FLOORS.deck }, things: THINGS.deck, backdrops: BACKDROPS.deck },
    { id: "moon", name: "Crystal moon garden", set: { file: "galaxy-moon", floor: FLOORS.moon }, things: THINGS.moon, backdrops: BACKDROPS.moon },
    { id: "disco", name: "Zero gravity disco", set: { file: "galaxy-disco", floor: FLOORS.disco }, things: THINGS.disco, backdrops: BACKDROPS.disco },
    { id: "pod", name: "Dream pod", set: { file: "galaxy-pod", floor: FLOORS.pod }, things: THINGS.pod, backdrops: BACKDROPS.pod },
    { id: "diner", name: "Milky Way diner", set: { file: "galaxy-diner", floor: FLOORS.diner }, things: THINGS.diner, backdrops: BACKDROPS.diner },
    { id: "observatory", name: "Constellation hall", set: { file: "galaxy-observatory", floor: FLOORS.observatory }, things: THINGS.observatory, backdrops: BACKDROPS.observatory },
  ],
  collections,
  garments,
  hairStyles: ["saturn-buns", "comet-ponytail", "zero-g-waves", "nova-bob", "orbit-loops", "space-buns", "sleek-long", "city-bob", "half-up", "box-braids", "twin-plaits", "cloud-puffs", "cloud-coils", "flick-bob", "pop-pigtails", "mermaid-waves", "storybook-waves", "star-ponytail", "prima-bun", "plaited-crown", "moonlit-straight", "midnight-beehive", "wild-shag", "royal-ringlets"],
  starters: [
    { name: "Astra", pose: "hip", expression: "happy",
      look: { skin: "#7a4a32", eyeColor: "#8a5ae0", eyeColor2: "#ffb0e8", hairStyle: "saturn-buns", hairColor: "#ff7ac0", hairTips: "#ffe08a", makeup: { lips: "#d83a7c", lipsAmount: 0.85, gloss: 0.9, shadow: "#b090ff", shadowAmount: 0.9, shadow2: "#5a2ab0", shadow2Amount: 0.9, shimmer: 1, liner: 0.9, brow: "#3a1a2c", blush: "#ff6f9c", blushAmount: 0.5, glow: 0.6 } },
      outfit: { dress: w("ringed-planet-gown", ["#ff9ab8", "#ffe0a0", "#a890ff"]), marks: w("star-freckles", ["#fff0a0"]), shoes: w("orbit-heels", ["#7a68e0", "#f2d08a", "#ffb0c8"]), ears: w("planet-drop-earrings", ["#ff8fb0", "#f2d08a"]), neck: w("solar-system-necklace", ["#f2d08a", "#ff7a9c", "#c8e0ff"]), hands: w("milky-gloves", ["#34308c", "#f2d08a", "#fff4c8"]) } },
    { name: "Lumi", pose: "princesswave", expression: "sweet",
      look: { skin: "#b8c4f4", eyeColor: "#2a8ac8", eyeColor2: "#a8fff4", hairStyle: "zero-g-waves", hairColor: "#a89aff", hairTips: "#9ff4e4", makeup: { lips: "#8a5ad0", lipsAmount: 0.8, gloss: 1, shadow: "#a8fff0", shadowAmount: 0.8, shadow2: "#4a5ae0", shadow2Amount: 0.9, shimmer: 1, liner: 0.8, brow: "#6a60c0", blush: "#c890f0", blushAmount: 0.6, glow: 0.7 } },
      outfit: { dress: w("aurora-gown", ["#7ad8d0", "#a890ff", "#ff9ad8"]), neck: w("frostlight-collar", ["#e8ecff", "#a8e8ff", "#ff9ad8"]), hands: w("crystal-gauntlets", ["#a8b8ff", "#c8f0ff", "#e8ecff"]), shoes: w("icicle-heels", ["#c8e4ff", "#a890ff", "#e8ecff"]), held: w("starlight-sceptre", ["#e8ecff", "#a8c8ff", "#fff0a0"]), marks: w("star-freckles", ["#e8fff8"]) } },
    { name: "Cosma", pose: "bothhips", expression: "happy",
      look: { skin: "#f0c4a0", eyeColor: "#3a9a6a", eyeColor2: "#d0ff90", hairStyle: "comet-ponytail", hairColor: "#ff6a4c", hairTips: "#ffd87a", makeup: { lips: "#e0506a", lipsAmount: 0.7, gloss: 0.9, shadow: "#8fe0ff", shadowAmount: 0.7, shadow2: "#4a68d8", shadow2Amount: 0.7, liner: 0.8, brow: "#a84420", blush: "#ff8a80", blushAmount: 0.6, freckles: 0.7 } },
      outfit: { dress: w("puffer-spacesuit", ["#fff6fb", "#ff7a8c", "#7df0e8"]), shoes: w("moon-boots", ["#ffffff", "#ff9ab0", "#7df0e8"]), hands: w("cadet-gloves", ["#fff6fb", "#ff7a8c"]), back: w("jetpack", ["#fff6fb", "#ff7a8c", "#ffd060"]), bag: w("rocket-bag", ["#fff6fb", "#ff7a8c", "#7df0e8"]) } },
    { name: "Vega", pose: "sassy", expression: "confident",
      look: { skin: "#4a2c22", eyeColor: "#e07a1e", eyeColor2: "#ffe08a", hairStyle: "nova-bob", hairColor: "#2a1a44", hairTips: "#ff5fa0", makeup: { lips: "#b01c5c", lipsAmount: 0.95, gloss: 0.8, shadow: "#ff9a4c", shadowAmount: 1, shadow2: "#a01a6c", shadow2Amount: 1, dramatic: true, shimmer: 0.8, liner: 1, brow: "#1a0e14", blush: "#d0406c", blushAmount: 0.5, glow: 0.6 } },
      outfit: { top: w("eruption-corset", ["#3a2a4c", "#ff8a4c", "#ff6fb0"]), bottom: w("crater-mini", ["#4a3460", "#ffa04c", "#ff6fb0"]), outer: w("shard-jacket", ["#33244a", "#ff7a6a", "#c08aff"]), legs: w("lava-tights", ["#3a2a4c", "#ff8a5c"]), shoes: w("meteor-boots", ["#3a2a4c", "#ff8a4c", "#ff6fb0"]), ears: w("shard-earrings", ["#ff6fb0", "#ffb04c"]), held: w("comet-guitar", ["#ff4f8c", "#ffd060", "#eef0ff"]) } },
    { name: "Juno", pose: "hip", expression: "happy",
      look: { skin: "#c08a5c", eyeColor: "#4a6ae0", eyeColor2: "#a8f0ff", hairStyle: "orbit-loops", hairColor: "#4a3ad0", hairTips: "#7df0e8", makeup: { lips: "#e04a9c", lipsAmount: 0.85, gloss: 1, shadow: "#7df0ff", shadowAmount: 0.9, shadow2: "#d03ab0", shadow2Amount: 0.9, shimmer: 1, liner: 1, brow: "#2a1c4c", blush: "#f0609c", blushAmount: 0.6 } },
      outfit: { dress: w("light-wave-dress", ["#8a68f0", "#7df0ff", "#ff8fd8"]), legs: w("light-line-tights", ["#5a4ac0", "#7df0ff"]), shoes: w("hover-platforms", ["#c0a8ff", "#7df0ff", "#ff8fd8"]), wrist: w("glow-bangles", ["#ff8fd8", "#7df0ff", "#fff0a0"]), ears: w("pixel-star-earrings", ["#ffd84c", "#fff8d0"]), bag: w("pixel-heart-bag", ["#ff5fa8", "#ffd0f0"]) } },
    { name: "Zeph", pose: "wave", expression: "happy",
      look: { skin: "#9fe0b8", eyeColor: "#c0408a", eyeColor2: "#ffc0e8", hairStyle: "pop-pigtails", hairColor: "#7a4ae0", hairTips: "#ff9ad8", makeup: { lips: "#c04a9c", lipsAmount: 0.8, gloss: 0.9, shadow: "#ffd84c", shadowAmount: 0.8, shadow2: "#8a4ae0", shadow2Amount: 0.8, liner: 0.9, brow: "#5a3ab0", blush: "#f08ab8", blushAmount: 0.7, freckles: 0.4 } },
      outfit: { top: w("mission-tee", ["#3a3aa8", "#fff0c0", "#ff7a8c"]), outer: w("space-puffer-jacket", ["#9fd8ff", "#ff7a8c", "#fff0a0"]), bottom: w("inflatable-skirt", ["#8fe0ff", "#ff8fd8", "#fff0a0"]), shoes: w("moon-boots", ["#ffffff", "#ff9ab0", "#7df0e8"]), horns: w("signal-antennae", ["#dfe4f6", "#ffd84c"]), marks: w("orbit-brow", ["#ff7a9c", "#f2d08a"]) } },
  ],
  poses: ["runway", "hip", "overshoulder", "princesswave", "bothhips", "sassy", "blowkiss", "hairflip", "wave", "kickback", "heartsup", "callme", "curtsy", "shyfold", "dollbox"],
  reveal: "#a8e8ff",
  slip: "#4a3cb0",
  music: "orbit",
};
