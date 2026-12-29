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
  hairStyles: ["mermaid-waves", "storybook-waves"],
  starters: [{ name: "Nerida", pose: "hip", expression: "sweet", look: { hairStyle: "mermaid-waves", hairColor: "#ff7a8c" }, outfit: { dress: w("coral-reef-gown", ["#3fc8c0", "#ff9ab0", "#fff0e0"]) } }],
  poses: ["hip", "princesswave", "sassy", "overshoulder", "blowkiss", "bothhips", "runway", "hairflip", "curtsy", "wave", "shyfold", "heartsup", "kickback", "dollbox"],
  reveal: "#a8fff0",
  slip: "#8fdcd8",
  music: "waltz" as never,
};
