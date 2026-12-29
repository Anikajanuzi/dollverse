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
  starters: [],
  poses: ["runway", "hip", "overshoulder", "princesswave", "bothhips", "sassy", "blowkiss", "hairflip", "wave", "kickback", "heartsup", "callme", "curtsy", "shyfold", "dollbox"],
  reveal: "#a8e8ff",
  slip: "#4a3cb0",
  music: "orbit",
};
