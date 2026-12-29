import type { Outfit, Slot } from "@/core/types";
import { familyOf } from "./catalogue";
import { defaultItem, wear } from "./rules";
import type { GarmentDef } from "./types";

/** How often each finishing touch joins a surprise outfit. Piercings and glasses stay the player's own choice. */
const EXTRAS: [Slot, number][] = [["shoes", 1], ["ears", 0.65], ["neck", 0.5], ["bag", 0.55], ["head", 0.5], ["outer", 0.3], ["legs", 0.25], ["hands", 0.2], ["back", 0.16], ["held", 0.22], ["wrist", 0.2], ["waist", 0.18]];
const CALM = new Set(["white", "grey", "yellow", "black"]);

/** Puts a whole outfit together. One collection sets the tone; the rest is chosen to go with its colours. */
export function surprise(pool: GarmentDef[], keep: Outfit = {}, themeId?: string | null, random: () => number = Math.random): Outfit {
  const pick = <T,>(list: T[]) => list[Math.floor(random() * list.length)], of = (list: GarmentDef[], s: Slot) => list.filter((g) => g.slot === s);
  const mains = pool.filter((g) => g.slot === "dress" || g.slot === "top" || g.slot === "bottom"), themed = mains.filter((g) => g.collection === themeId), main = themed.length ? themed : mains; if (!main.length) return keep;
  const lead = pick(main), theme = pool.filter((g) => g.collection === lead.collection), tones = new Set(lead.colors.map(familyOf));
  const suits = (g: GarmentDef) => { const f = familyOf(g.colors[0]); return tones.has(f) || CALM.has(f); };
  const find = (s: Slot) => { const own = of(theme, s); if (own.length && random() < 0.8) return pick(own); const all = of(pool, s), good = all.filter(suits); return pick(good.length ? good : all); };
  let next: Outfit = {}; const put = (g?: GarmentDef) => { if (g) next = wear(next, g, defaultItem(g)); };
  if (lead.slot === "bottom") { put(find("top")); put(lead); } else { put(lead); if (lead.slot === "top") put(find("bottom")); }
  if (!next.dress && !(next.top && next.bottom)) put(pick(of(pool, "dress"))); // half an outfit is no outfit
  for (const [s, chance] of EXTRAS) if (random() < chance && !(s === "waist" && next.dress)) put(find(s));
  return keep.pet ? { ...next, pet: keep.pet } : next;
}
