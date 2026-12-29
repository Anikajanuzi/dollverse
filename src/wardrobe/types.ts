import type { Pattern, Slot } from "@/core/types";

export interface GarmentDef {
  id: string;
  name: string;
  slot: Slot;
  collection: string;
  /** Wardrobe drawer it is filed under. */
  category: Category;
  blurb: string;
  /** Names of the recolourable zones, in shader zone order. */
  zones: string[];
  colors: string[];
  pattern?: Pattern;
  /** false hides the fabric picker (metal, stones, tights...). */
  patternable?: boolean;
  /** Said beside the piece when something else has to be worn for it to show. */
  needs?: string;
  /** Words it can also be found by: "gown", "boots", "crown"... */
  tags?: string[];
}

export const CATEGORIES = [
  "dresses", "tops", "bottoms", "outerwear", "shoes", "jewelry", "bags", "accessories", "glasses", "piercings", "fantasy", "creature",
] as const;
export type Category = (typeof CATEGORIES)[number];

export interface Collection {
  id: string;
  name: string;
  story: string;
  /** Collections without an unlock are open from the start. */
  unlock?: { kind: "saveOutfit" | "takePhoto"; count: number; hint: string };
}
