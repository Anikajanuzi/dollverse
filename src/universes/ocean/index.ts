import type { WornItem } from "@/core/types";
import { scales } from "../patterns";
import type { Universe } from "../types";
import { BACKDROPS, FLOORS } from "./stage";
import { THINGS } from "./things";
import { collections, garments } from "./wardrobe";

const w = (id: string, colors: string[], pattern: WornItem["pattern"] = "plain"): WornItem => ({ id, colors, pattern });

export const ocean: Universe = {
  id: "ocean",
  name: "Ocean Kingdom",
  tagline: "Tails, pearls and sunken treasure",
  intro: "Take a deep breath. The castle gates are open and the tide has brought you something to wear.",
  artStyle: { enchanted: 0.5 },
  theme: {
    "--ink": "#0b4a6c", "--ink-soft": "#3a7a94", "--paper": "#f2fffc", "--paper-2": "#c8f2ec", "--frame": "#5fcfcf", "--frame-lo": "#0f7a94", "--frame-hi": "#fff0f4",
    "--gloss-a": "#3fd0c8", "--gloss-b": "#0f7fa8", "--gloss-ink": "#ffffff", "--accent": "#e8507c", "--night": "#062c54", "--night-2": "#148aa8",
    "--pattern": scales(52, { line: "#2fa8b4", fill: "#8fe4dc", shell: "#ff8fa8", pearl: "#ffffff" }, 0.34),
    "--pattern-soft": scales(30, { line: "#2fa8b4", fill: "#8fe4dc", shell: "#ff8fa8", pearl: "#ffffff" }, 0.42), "--pattern-hot": scales(30, { line: "#ffffff", fill: "#0a5a8c", shell: "#ffc0d0", pearl: "#ffffff" }, 0.34),
    "--display": "'Spirax', cursive", "--radius": "30px",
  },
  rooms: [
    { id: "gate", name: "Castle gates", set: { file: "ocean-gate", floor: FLOORS.gate }, things: THINGS.gate, backdrops: BACKDROPS.gate },
    { id: "clam", name: "Clam shell bedroom", set: { file: "ocean-clam", floor: FLOORS.clam }, things: THINGS.clam, backdrops: BACKDROPS.clam },
    { id: "wreck", name: "Sunken ship", set: { file: "ocean-wreck", floor: FLOORS.wreck }, things: THINGS.wreck, backdrops: BACKDROPS.wreck },
    { id: "deep", name: "Glowing deep", set: { file: "ocean-deep", floor: FLOORS.deep }, things: THINGS.deep, backdrops: BACKDROPS.deep },
    { id: "stage", name: "Coral concert", set: { file: "ocean-stage", floor: FLOORS.stage }, things: THINGS.stage, backdrops: BACKDROPS.stage },
    { id: "cove", name: "Mermaid cove", set: { file: "ocean-cove", floor: FLOORS.cove }, things: THINGS.cove, backdrops: BACKDROPS.cove },
  ],
  collections,
  garments,
  hairStyles: ["siren-curls", "seafoam-bob", "tide-braid", "coral-updo", "jellyfish-cut", "mermaid-waves", "storybook-waves", "starlet-waves", "royal-ringlets", "cloud-coils", "box-braids", "cloud-puffs", "twin-plaits", "half-up", "space-buns", "pop-pigtails", "flick-bob", "city-bob", "sleek-long", "star-ponytail", "prima-bun", "woodland-braid", "plaited-crown", "wild-shag"],
  starters: [
    { name: "Nerida", pose: "hip", expression: "sweet",
      look: { skin: "#f2c4a4", eyeColor: "#178a9c", eyeColor2: "#a6fff0", hairStyle: "siren-curls", hairColor: "#ff6f7c", hairTips: "#ffc48a", makeup: { lips: "#f0607a", lipsAmount: 0.75, gloss: 1, shadow: "#8fe8e0", shadowAmount: 0.8, shadow2: "#1f8a9c", shadow2Amount: 0.7, shimmer: 1, liner: 0.8, brow: "#b8604a", blush: "#ff8a90", blushAmount: 0.6, freckles: 0.5, glow: 0.7 } },
      outfit: { top: w("pearl-lattice-corset", ["#ffb8c8", "#fff8f4", "#f0c860"]), bottom: w("moonscale-tail", ["#2fc4b8", "#ff9ab8", "#f0d080"]), horns: w("fin-ears", ["#7fe8e0", "#ff8fb8", "#fff8f0"]), neck: w("pearl-rope", ["#fff4f0", "#f0c050"]), wrist: w("pearl-cuffs", ["#fff6f2", "#f0c050"]) } },
    { name: "Coralie", pose: "sassy", expression: "happy",
      look: { skin: "#7a4a32", eyeColor: "#c98a1e", eyeColor2: "#fff0a0", hairStyle: "cloud-coils", hairColor: "#3a1c20", hairTips: "#ff7a5c", makeup: { lips: "#e0507a", lipsAmount: 0.85, gloss: 1, shadow: "#ffb84c", shadowAmount: 0.9, shadow2: "#e0506a", shadow2Amount: 0.8, shimmer: 1, liner: 0.9, brow: "#2a1410", blush: "#f0705a", blushAmount: 0.6, glow: 0.8 } },
      outfit: { top: w("angelfish-top", ["#ffc83c", "#ff6a5c", "#fff4d0"]), bottom: w("koi-tail", ["#fff6ee", "#ff6a3c", "#ffd060"]), clip: w("crab-clip", ["#ff6a5c", "#ffd060", "#2a1a24"]), ears: w("seahorse-earrings", ["#ffb03c", "#ff7a5c", "#fff4ea"]), marks: w("starfish-freckles", ["#ff8a5c", "#ffd05c"]) } },
    { name: "Abyssa", pose: "princesswave", expression: "confident",
      look: { skin: "#8f9be8", eyeColor: "#3fd8c8", eyeColor2: "#e0fff4", hairStyle: "jellyfish-cut", hairColor: "#2c2470", hairTips: "#5ff0e0", makeup: { lips: "#5a2aa0", lipsAmount: 0.9, gloss: 1, shadow: "#8ffff0", shadowAmount: 0.9, shadow2: "#1c1a70", shadow2Amount: 1, dramatic: true, shimmer: 1, liner: 1, brow: "#2c2470", blush: "#c070f0", blushAmount: 0.5, glow: 1 } },
      outfit: { top: w("trench-top", ["#241c60", "#5a4ad8", "#8ffff0"]), bottom: w("octopus-skirt", ["#5a3ad0", "#9ff4ec", "#c8b0ff"]), horns: w("angler-lure", ["#5a4ad8", "#a8fff0"]), hands: w("abyss-gloves", ["#241c60", "#8ffff0"]), ears: w("light-drop-earrings", ["#c8b0ff", "#8ffff0"]) } },
    { name: "Perla", pose: "curtsy", expression: "sweet",
      look: { skin: "#ffe0d0", eyeColor: "#8a6ad8", eyeColor2: "#ffd0f0", hairStyle: "coral-updo", hairColor: "#ffd0c4", hairTips: "#ff8fa0", makeup: { lips: "#e87a90", lipsAmount: 0.7, gloss: 1, shadow: "#ffd0e0", shadowAmount: 0.9, shadow2: "#b07ac8", shadow2Amount: 0.7, shimmer: 1, liner: 0.8, brow: "#d09a8a", blush: "#ff9ab0", blushAmount: 0.7, glow: 1 } },
      outfit: { dress: w("pearl-court-gown", ["#ffd0dc", "#ff9cb8", "#ffe2a8"]), hands: w("court-gloves", ["#fff2ee", "#f0c050", "#fffaf6"]), ears: w("oyster-earrings", ["#f0c050", "#ffc8d0", "#ffffff"]), held: w("coral-sceptre", ["#ff6a5c", "#fff8f4", "#f0c050"]), shoes: w("conch-heels", ["#ffb0a4", "#c86a6a", "#fff0e4"]), marks: w("pearl-tears", ["#fff8f4", "#8fe8ff"]) } },
    { name: "Kailani", pose: "wave", expression: "happy",
      look: { skin: "#b87a4c", eyeColor: "#5a3a1c", eyeColor2: "#e0a860", hairStyle: "tide-braid", hairColor: "#2a1814", hairTips: "#c07a3c", makeup: { lips: "#d0685a", lipsAmount: 0.7, gloss: 0.9, shadow: "#ffc88a", shadowAmount: 0.6, liner: 0.7, brow: "#2a1814", blush: "#f07a5a", blushAmount: 0.6, freckles: 0.5, glow: 0.9 } },
      outfit: { dress: w("dolphin-wetsuit-dress", ["#2f6ad8", "#ff8fb0", "#e8f4ff"]), back: w("sunrise-surfboard", ["#ffd060", "#ff6f7c", "#ffffff"]), shoes: w("platform-flip-flops", ["#ff7a9c", "#ffd84a", "#fff8f0"]), neck: w("puka-shell-choker", ["#fff6ea", "#3fc8c0"]), marks: w("zinc-stripes", ["#ff8fc0", "#ffffff"]), wrist: w("friendship-cords", ["#ff7a5c", "#3fc8c0", "#ffd84a"]) } },
    { name: "Undine", pose: "bothhips", expression: "confident",
      look: { skin: "#8fd8cc", eyeColor: "#e8a02c", eyeColor2: "#fff4a8", hairStyle: "seafoam-bob", hairColor: "#1f7a9c", hairTips: "#c8fff0", makeup: { lips: "#1f6a8c", lipsAmount: 0.7, gloss: 1, shadow: "#ffd878", shadowAmount: 0.9, shadow2: "#1f5a8c", shadow2Amount: 0.9, dramatic: true, shimmer: 1, liner: 1, brow: "#1f5a70", blush: "#50b8c8", blushAmount: 0.5, glow: 0.8 } },
      outfit: { outer: w("captains-tailcoat", ["#b02a48", "#f0c050", "#fff0dc"]), top: w("galleon-blouse", ["#fff6e8", "#ffffff", "#b02a48"]), bottom: w("deckhand-breeches", ["#2f6a8a", "#6a3a2c", "#f0c050"], "stripes"), shoes: w("bucket-boots", ["#6a3a2c", "#a8603c", "#f0c050"]), head: w("tricorn-hat", ["#3a2438", "#f0c050", "#ff6f8c"]), neck: w("doubloon-necklace", ["#f0c050", "#28c8a8"]) } },
  ],
  poses: ["hip", "princesswave", "sassy", "overshoulder", "blowkiss", "bothhips", "runway", "hairflip", "curtsy", "wave", "shyfold", "heartsup", "kickback", "dollbox"],
  reveal: "#a8fff0",
  slip: "#8fdcd8",
  music: "tide",
};
