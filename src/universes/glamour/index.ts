import { THINGS } from "./things";
import type { WornItem } from "@/core/types";
import { dots } from "../patterns";
import type { Universe } from "../types";
import { BACKDROPS, FLOORS } from "./stage";
import { collections, garments } from "./wardrobe";

const w = (id: string, colors: string[], pattern: WornItem["pattern"] = "plain"): WornItem => ({ id, colors, pattern });

export const glamour: Universe = {
  id: "glamour",
  name: "Glamour World",
  tagline: "A pink dream house with its own runway",
  intro: "The curtains are open, the pool is warm and the closet has a closet.",
  artStyle: { district: 0.35 },
  theme: {
    "--ink": "#7a1650", "--ink-soft": "#a84a80", "--paper": "#fff7fa", "--paper-2": "#ffdcea", "--frame": "#f0a8c4", "--frame-lo": "#c24f86", "--frame-hi": "#fffafc",
    "--gloss-a": "#ff9ccb", "--gloss-b": "#f0287f", "--gloss-ink": "#ffffff", "--accent": "#e0287e", "--night": "#8a1a5c", "--night-2": "#ff7ab8",
    "--pattern": "radial-gradient(circle, var(--paper-2) 24%, transparent 26%) 0 0 / 26px 26px, radial-gradient(circle, var(--paper-2) 24%, transparent 26%) 13px 13px / 26px 26px",
    "--pattern-soft": dots(13, "#ff9cc6", 0.5), "--pattern-hot": dots(13, "#ffffff", 0.3),
    "--display": "'Pacifico', cursive", "--radius": "28px",
  },
  rooms: [
    { id: "bedroom", name: "Dream bedroom", set: { file: "glamour-bedroom", floor: FLOORS.bedroom }, things: THINGS.bedroom, backdrops: BACKDROPS.bedroom },
    { id: "closet", name: "Walk-in closet", set: { file: "glamour-closet", floor: FLOORS.closet }, things: THINGS.closet, backdrops: BACKDROPS.closet },
    { id: "terrace", name: "Pool terrace", set: { file: "glamour-terrace", floor: FLOORS.terrace }, things: THINGS.terrace, backdrops: BACKDROPS.terrace },
    { id: "premiere", name: "Premiere night", set: { file: "glamour-premiere", floor: FLOORS.premiere }, things: THINGS.premiere, backdrops: BACKDROPS.premiere },
    { id: "paris", name: "Paris street", set: { file: "paris", floor: FLOORS.paris }, things: THINGS.paris, backdrops: BACKDROPS.paris },
    { id: "beach", name: "Sunny beach", set: { file: "beach", floor: FLOORS.beach }, things: THINGS.beach, backdrops: BACKDROPS.beach },
    { id: "dressing", name: "Hollywood dressing room", set: { file: "dressing", floor: FLOORS.dressing }, things: THINGS.dressing, backdrops: BACKDROPS.dressing },
  ],
  collections,
  garments,
  hairStyles: ["big-blowout", "ribbon-ponytail", "starlet-waves", "storybook-waves", "half-up", "mermaid-waves", "flick-bob", "cloud-coils", "box-braids", "royal-ringlets", "sleek-long", "city-bob", "cloud-puffs", "prima-bun", "pop-pigtails", "star-ponytail", "space-buns", "woodland-braid", "twin-plaits", "plaited-crown"],
  starters: [
    { name: "Coco", pose: "hip", expression: "happy",
      look: { skin: "#f6cfb4", eyeColor: "#2f7fd0", eyeColor2: "#9fe0ff", hairStyle: "big-blowout", hairColor: "#e0a84e", hairTips: "#ffe6a0", makeup: { lips: "#f0508a", shadow: "#ff9fc8", shadowAmount: 0.7, liner: 0.7, brow: "#9a6a34", gloss: 0.9 } },
      outfit: { dress: w("dreamday-dress", ["#ff8fc0", "#ffffff", "#ff4f9a"], "dots"), shoes: w("ribbon-heels", ["#ff5fa8", "#ff9ccb", "#ffffff"]), ears: w("bow-studs", ["#ff5fa8", "#ffffff"]), neck: w("heart-locket", ["#f0cf78", "#ff5fa8"]) } },
    { name: "Bijou", pose: "runway", expression: "confident",
      look: { skin: "#8a5236", eyeColor: "#6a3a1c", eyeColor2: "#d89a52", hairStyle: "starlet-waves", hairColor: "#1c1210", hairTips: "#4a2a20", makeup: { lips: "#d02a5c", shadow: "#e8c060", shadowAmount: 0.8, liner: 1, brow: "#1c1311", glow: 0.6 } },
      outfit: { top: w("bow-blouse", ["#fff6f8", "#ffb3d4", "#ffffff"]), bottom: w("tweed-skirt", ["#ffa8cc", "#fff4f8", "#f0cf78"], "plaid"), outer: w("tweed-jacket", ["#ffa8cc", "#fff4f8", "#f0cf78"], "plaid"), shoes: w("two-tone-slingbacks", ["#fbe4d8", "#ff6fa8", "#f0cf78"]), ears: w("pearl-clusters", ["#fff6f2", "#f0cf78"]) } },
    { name: "Marina", pose: "kickback", expression: "sweet",
      look: { skin: "#d9a074", eyeColor: "#2f8f6b", eyeColor2: "#b8f2c4", hairStyle: "ribbon-ponytail", hairColor: "#7a3218", hairTips: "#d8743a", makeup: { lips: "#ff7a72", shadow: "#ffb08a", shadowAmount: 0.6, liner: 0.6, brow: "#5a2a18", freckles: 0.4 } },
      outfit: { dress: w("palm-sundress", ["#ffd06a", "#ffffff", "#ff5f98"], "floral"), shoes: w("espadrille-wedges", ["#ff6fae", "#ffffff", "#e8c48e"]), ears: w("pineapple-drops", ["#ffc93c", "#4fb87a"]), clip: w("hibiscus-clip", ["#ff5f88", "#ffd84a"]) } },
  ],
  poses: ["hip", "kickback", "runway", "blowkiss", "hairflip", "princesswave", "bothhips", "overshoulder", "heartsup", "callme", "curtsy", "wave", "shyfold", "sassy", "dollbox"],
  reveal: "#ffd0ec",
  slip: "#ff9cc8",
  music: "shimmer",
};
