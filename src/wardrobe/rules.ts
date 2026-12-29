import type { Outfit, Slot, WornItem } from "@/core/types";
import type { GarmentDef } from "./types";

/** Which slots a newly worn slot pushes out. A dress replaces separates, and vice versa. */
const CONFLICTS: Partial<Record<Slot, Slot[]>> = {
  dress: ["bottom"],
  bottom: ["dress"],
  top: [],
};
/** Garments worn over a top (a pinafore keeps the T-shirt beneath it). */
export const OVER_TOP = new Set(["pinafore-dress", "dungaree-dress"]);

export function wear(outfit: Outfit, def: GarmentDef, item: WornItem): Outfit {
  const next: Outfit = { ...outfit };
  for (const s of CONFLICTS[def.slot] ?? []) delete next[s];
  if (def.slot === "dress" && !OVER_TOP.has(def.id)) delete next.top;
  if (def.slot === "top" && next.dress && !OVER_TOP.has(next.dress.id)) delete next.dress;
  next[def.slot] = item;
  return next;
}

export function remove(outfit: Outfit, slot: Slot): Outfit {
  const next = { ...outfit };
  delete next[slot];
  return next;
}

export function defaultItem(def: GarmentDef): WornItem {
  return { id: def.id, colors: [...def.colors], pattern: def.pattern ?? "plain" };
}

/** Inside-to-outside order. A garment hides skin and every layer with a lower number. */
export const LAYER: Record<Slot, number> = {
  legs: 1, top: 2, dress: 3, bottom: 3, shoes: 2.5, hands: 2, outer: 5,
  neck: 9, ears: 9, bag: 9, head: 9, face: 9, fantasy: 9, held: 9,
  helix: 9, nose: 8, septum: 8, brow: 8, lip: 8, navel: 1.5, clip: 8, scarf: 9, waist: 4, wrist: 8, back: 9, horns: 9, tail: 9, fangs: 8, marks: 8, // the navel is skin: any garment over it wins
};
