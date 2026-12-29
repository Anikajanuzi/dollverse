import type { WornItem } from "@/core/types";
import { cobweb } from "../patterns";
import type { Universe } from "../types";
import { BACKDROPS, FLOORS } from "./stage";
import { THINGS } from "./things";
import { collections, garments } from "./wardrobe";

const w = (id: string, colors: string[], pattern: WornItem["pattern"] = "plain"): WornItem => ({ id, colors, pattern });

export const monster: Universe = {
  id: "monster",
  name: "Monster Academy",
  tagline: "Lace, lockers and a full moon",
  intro: "The bell rings at midnight. Your coffin locker is open and the bats have saved you a seat.",
  artStyle: { district: 0.62 },
  theme: {
    "--ink": "#3a1468", "--ink-soft": "#6a48a0", "--paper": "#f8f2ff", "--paper-2": "#e2d2fb", "--frame": "#a884e8", "--frame-lo": "#4a2492", "--frame-hi": "#d8ffe8",
    "--gloss-a": "#a070f0", "--gloss-b": "#5c22b8", "--gloss-ink": "#ffffff", "--accent": "#7a2ad0", "--night": "#180834", "--night-2": "#6a30b8",
    "--pattern": cobweb(76, { thread: "#8a5cd8", bat: "#6a34c0", moon: "#3fbf88" }, 0.24),
    "--pattern-soft": cobweb(38, { thread: "#8a5cd8", bat: "#6a34c0", moon: "#3fbf88" }, 0.34, 0.8), "--pattern-hot": cobweb(38, { thread: "#ffffff", bat: "#1c0840", moon: "#8fffc4" }, 0.36, 0.8),
    "--display": "'Griffy', cursive", "--radius": "26px",
  },
  rooms: [
    { id: "hall", name: "Coffin locker hall", set: { file: "monster-hall", floor: FLOORS.hall }, things: THINGS.hall, backdrops: BACKDROPS.hall },
    { id: "lab", name: "Potions lab", set: { file: "monster-lab", floor: FLOORS.lab }, things: THINGS.lab, backdrops: BACKDROPS.lab },
    { id: "crypt", name: "Crypt dorm", set: { file: "monster-crypt", floor: FLOORS.crypt }, things: THINGS.crypt, backdrops: BACKDROPS.crypt },
    { id: "yard", name: "Graveyard courtyard", set: { file: "monster-yard", floor: FLOORS.yard }, things: THINGS.yard, backdrops: BACKDROPS.yard },
    { id: "cafe", name: "Creepy café", set: { file: "monster-cafe", floor: FLOORS.cafe }, things: THINGS.cafe, backdrops: BACKDROPS.cafe },
    { id: "ball", name: "Full moon ball", set: { file: "monster-ball", floor: FLOORS.ball }, things: THINGS.ball, backdrops: BACKDROPS.ball },
  ],
  collections,
  garments,
  hairStyles: ["moonlit-straight", "batwing-buns", "wild-shag", "midnight-beehive", "snake-locks", "cloud-coils", "sleek-long", "city-bob", "half-up", "box-braids", "twin-plaits", "space-buns", "cloud-puffs", "flick-bob", "pop-pigtails", "mermaid-waves", "storybook-waves", "royal-ringlets", "starlet-waves", "prima-bun", "star-ponytail", "woodland-braid", "plaited-crown"],
  starters: [
    { name: "Vesper", pose: "hip", expression: "confident",
      look: { skin: "#d4c0ee", eyeColor: "#c0306a", eyeColor2: "#ffb0d8", hairStyle: "moonlit-straight", hairColor: "#ece8f8", hairTips: "#a060e8", makeup: { lips: "#a01848", lipsAmount: 0.9, gloss: 0.8, shadow: "#c090f0", shadowAmount: 0.9, shadow2: "#5a1a5c", shadow2Amount: 1, dramatic: true, shimmer: 0.6, liner: 1, brow: "#8a7ab0", blush: "#e070b0", blushAmount: 0.5 } },
      outfit: { dress: w("vampire-prep-dress", ["#b01848", "#2a1430", "#f0e8ff"], "plaid"), legs: w("bat-stockings", ["#4a2a50", "#1c0c24"]), shoes: w("fang-platforms", ["#2a1430", "#b01848", "#fff4f0"]), neck: w("fang-choker", ["#2a1430", "#fffaf0", "#e4e0f0"]), clip: w("bat-bow", ["#d01850", "#2a1430", "#ff9ac0"]), fangs: w("little-fangs", ["#ffffff"]) } },
    { name: "Patches", pose: "sassy", expression: "happy",
      look: { skin: "#a8c8f0", eyeColor: "#2f9d5a", eyeColor2: "#c8ff90", otherEye: ["#8a3fc8", "#f0b0ff"], hairStyle: "batwing-buns", hairColor: "#ff7a4c", hairTips: "#ffd060", makeup: { lips: "#e0507a", lipsAmount: 0.8, gloss: 0.9, shadow: "#8fffc0", shadowAmount: 0.8, shadow2: "#5a5ae0", shadow2Amount: 0.8, liner: 0.9, brow: "#a84a24", blush: "#ff8ab0", blushAmount: 0.7, freckles: 0.4 } },
      outfit: { dress: w("patchwork-dress", ["#58c8a0", "#8a5ae0", "#ff6fb0"], "plaid"), legs: w("odd-stockings", ["#3a2a5c", "#5fe0a0"]), shoes: w("bolt-boots", ["#4a3a8c", "#241a40", "#c8f8d8"]), ears: w("bolt-earrings", ["#ffe060", "#8a5ae0"]), marks: w("cheek-stitches", ["#3a1a5c"]) } },
    { name: "Lupa", pose: "bothhips", expression: "happy",
      look: { skin: "#7a4a32", eyeColor: "#c98a1e", eyeColor2: "#fff0a0", pupil: "cat", hairStyle: "wild-shag", hairColor: "#4a2418", hairTips: "#e0803c", makeup: { lips: "#c04a5c", lipsAmount: 0.8, gloss: 0.8, shadow: "#ffb84c", shadowAmount: 0.8, shadow2: "#6a2a4c", shadow2Amount: 0.9, liner: 0.9, brow: "#2a1410", blush: "#d8604a", blushAmount: 0.6, freckles: 0.6 } },
      outfit: { top: w("moonlit-crop-tee", ["#ff8a5c", "#3a2050", "#fff0a8"]), bottom: w("fur-hem-skirt", ["#6a4ad0", "#fff0e0", "#ffd060"], "plaid"), outer: w("howl-varsity", ["#4a48b0", "#ffb84c", "#fff4c8"]), shoes: w("paw-boots", ["#5a48a0", "#fff0e0", "#ffd060"]), horns: w("wolf-ears", ["#8a4a2c", "#f0c0b0"]), tail: w("wolf-tail", ["#8a4a2c", "#ffe8d0"]), neck: w("moon-tag-collar", ["#c04a5c", "#e4e0f0", "#fff0a8"]) } },
    { name: "Neferet", pose: "princesswave", expression: "sweet",
      look: { skin: "#c08a5c", eyeColor: "#178a9c", eyeColor2: "#a6fff0", hairStyle: "city-bob", hairColor: "#17110f", hairTips: "#1f6a8a", makeup: { lips: "#b85a48", lipsAmount: 0.85, gloss: 0.9, shadow: "#f0c050", shadowAmount: 1, shadow2: "#1f8a9c", shadow2Amount: 1, dramatic: true, shimmer: 1, liner: 1, brow: "#17110f", glow: 0.8 } },
      outfit: { top: w("gilded-wrap-top", ["#1f8a9c", "#e8b84c", "#ff7a5c"]), bottom: w("nile-linen-skirt", ["#fff6e4", "#e8b84c", "#1f8a9c"]), shoes: w("scarab-sandals", ["#e8b84c", "#8a5a34", "#1fb0a0"]), neck: w("sun-disc-collar", ["#e8b84c", "#1f8a9c", "#ff7a5c"]), head: w("asp-crown", ["#e8b84c", "#1f8a9c", "#ff6a4c"]), hands: w("linen-arm-wraps", ["#f0e4cc", "#e8b84c"]) } },
    { name: "Silka", pose: "overshoulder", expression: "sweet",
      look: { skin: "#8fcf98", eyeColor: "#7a4ad8", eyeColor2: "#e0b0ff", hairStyle: "midnight-beehive", hairColor: "#2a1a50", hairTips: "#a060e8", makeup: { lips: "#5a1a6c", lipsAmount: 0.9, gloss: 1, shadow: "#d0a0ff", shadowAmount: 0.9, shadow2: "#1c1440", shadow2Amount: 1, dramatic: true, shimmer: 0.8, liner: 1, brow: "#2a1a40", blush: "#c070d0", blushAmount: 0.5 } },
      outfit: { top: w("widow-top", ["#5a2a9c", "#2a1840", "#e8e4f8"]), bottom: w("spun-skirt", ["#2a1840", "#a888f0", "#f0ecff"]), legs: w("web-tights", ["#4a3a70", "#efeaff"]), shoes: w("eight-eyed-heels", ["#3a2480", "#1c1030", "#8fffd0"]), ears: w("dangling-spiders", ["#e8e4f8", "#6a3ad0"]), head: w("spider-tiara", ["#e8e4f8", "#8a4af0"]) } },
    { name: "Zissa", pose: "runway", expression: "confident",
      look: { skin: "#b87a56", eyeColor: "#c9a21e", eyeColor2: "#d8ff90", pupil: "cat", hairStyle: "snake-locks", hairColor: "#1f8a62", hairTips: "#c8f080", makeup: { lips: "#1f6a5c", lipsAmount: 0.75, gloss: 1, shadow: "#8fffc0", shadowAmount: 0.9, shadow2: "#0f5a5c", shadow2Amount: 1, dramatic: true, shimmer: 1, liner: 1, brow: "#2a3a24", glow: 0.7 } },
      outfit: { dress: w("spider-silk-gown", ["#0f6a5c", "#c8f080", "#b0ffe0"]), wrist: w("asp-armlet", ["#e8b84c", "#5fe0a0"]), ears: w("scarab-earrings", ["#e8b84c", "#3fd08a"]), marks: w("dragon-scales", ["#5fe0b8"]), shoes: w("eight-eyed-heels", ["#0f6a5c", "#1c3024", "#e8ff90"]) } },
  ],
  poses: ["hip", "sassy", "overshoulder", "bothhips", "princesswave", "runway", "kickback", "blowkiss", "hairflip", "curtsy", "wave", "shyfold", "callme", "heartsup", "dollbox"],
  reveal: "#c8a0ff",
  slip: "#3a2260",
  music: "creep",
};
