import type { Slot } from "@/core/types";
import { LAYER } from "./rules";
import type { GarmentDef } from "./types";

/** Colour families for the colour filter, each with the swatch that stands for it. */
export const FAMILIES = [
  { id: "pink", name: "Pink", swatch: "#ff8ac0" }, { id: "red", name: "Red", swatch: "#d62848" }, { id: "orange", name: "Orange", swatch: "#ff9a4a" }, { id: "yellow", name: "Yellow and gold", swatch: "#f3cf5a" },
  { id: "green", name: "Green", swatch: "#5faa62" }, { id: "blue", name: "Blue", swatch: "#4a8ae0" }, { id: "purple", name: "Purple", swatch: "#9a6ad8" }, { id: "brown", name: "Brown", swatch: "#8a5a34" },
  { id: "white", name: "White and cream", swatch: "#fffaf2" }, { id: "grey", name: "Silver and grey", swatch: "#b8bcc8" }, { id: "black", name: "Black", swatch: "#2a1a24" },
] as const;
export type Family = (typeof FAMILIES)[number]["id"];

export function familyOf(hex: string): Family {
  const n = parseInt(hex.slice(1), 16), r = (n >> 16) / 255, g = ((n >> 8) & 255) / 255, b = (n & 255) / 255;
  const max = Math.max(r, g, b), min = Math.min(r, g, b), c = max - min, l = (max + min) / 2, s = c === 0 ? 0 : c / (1 - Math.abs(2 * l - 1));
  if (l < 0.17) return "black";
  if (c < 0.10 && l > 0.88) return "white";
  if (c < 0.09) return l > 0.88 ? "white" : l < 0.24 ? "black" : "grey";
  const h = (max === r ? ((g - b) / c + 6) % 6 : max === g ? (b - r) / c + 2 : (r - g) / c + 4) * 60;
  if (h >= 14 && h < 52 && l > 0.86) return "white";
  if (h >= 14 && h < 50 && (l < 0.44 || (s < 0.42 && l < 0.7))) return "brown";
  if (h < 14 || h >= 346) return l > 0.68 ? "pink" : "red";
  if (h < 36) return "orange";
  if (h < 66) return "yellow";
  if (h < 172) return "green";
  if (h < 246) return "blue";
  if (h < 292) return "purple";
  return "pink";
}

/** Everything the wardrobe knows about a piece besides its definition. Derived, so it can never disagree with the data. */
export interface Entry {
  def: GarmentDef;
  /** File names under /assets. */
  image: string; model: string;
  /** Inside-to-outside order, from the slot. */
  layer: number;
  families: Set<Family>;
  words: string;
}
const plain = (s: string) => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
/** What people call the things in a slot, whatever the piece itself is named. */
const ALSO: Partial<Record<Slot, string>> = { outer: "coat jacket", shoes: "shoes", neck: "necklace", ears: "earrings", hands: "gloves", bag: "bag handbag purse", head: "hat headwear hair", face: "glasses", held: "prop hold", back: "wings back", scarf: "scarf", waist: "belt", wrist: "bracelet", legs: "socks tights stockings", clip: "hair", horns: "horns ears monster", tail: "tail monster", fangs: "teeth fangs monster", marks: "stitches scales monster", bottom: "bottoms", top: "top", dress: "dress" };

export function describe(def: GarmentDef, collectionName = ""): Entry {
  return {
    def, image: `ui/${def.id}.webp`, model: `garments/${def.id}.glb`, layer: LAYER[def.slot],
    families: new Set(def.colors.slice(0, 2).map(familyOf)),
    words: plain([def.name, def.category, ALSO[def.slot] ?? "", collectionName, ...(def.tags ?? []), ...def.zones, def.blurb].join(" ")),
  };
}

export interface Query { text?: string; category?: GarmentDef["category"] | null; collection?: string | null; family?: Family | null; only?: Set<string> | null }
export function search(all: Entry[], q: Query): Entry[] {
  const words = plain(q.text ?? "").split(/\s+/).filter(Boolean).map((w) => (w.length > 3 ? w.replace(/(ss|sh|ch|x)es$/, "$1").replace(/([^s])s$/, "$1") : w)); // "boots" finds "boot"
  return all.filter((e) => (!q.category || e.def.category === q.category) && (!q.collection || e.def.collection === q.collection) && (!q.family || e.families.has(q.family)) && (!q.only || q.only.has(e.def.id)) && words.every((w) => e.words.includes(w)));
}
