import type { Collection, GarmentDef } from "@/wardrobe/types";

export const collections: Collection[] = [
  { id: "sea-folk", name: "Sea Folk", story: "Tails, fins, gills and one lamp. Legs are optional down here." },
];

const G = (id: string, name: string, slot: GarmentDef["slot"], category: GarmentDef["category"], collection: string, blurb: string, zones: string[], colors: string[], more: Partial<GarmentDef> = {}): GarmentDef =>
  ({ id, name, slot, category, collection, blurb, zones, colors, ...more });

const M = { patternable: false };
/** A tail takes the place of legs, so whatever is on her legs and feet waits underneath. */
const TAIL = { needs: "Covers legs, stockings and shoes while she wears it." };

export const garments: GarmentDef[] = [
  // Sea Folk
  G("moonscale-tail", "Moonscale tail", "bottom", "creature", "sea-folk", "Eight hundred scales, and she polishes them all on Sundays.", ["Scales", "Fins and bright scales", "Shells and pearls"], ["#2fc8bc", "#ff8fc0", "#fff4ea"], { ...TAIL, pattern: "iridescent" }),
  G("betta-tail", "Veiltail", "bottom", "creature", "sea-folk", "Nine fins, and each one arrives a moment after she does.", ["Scales", "Veils", "Gold and pearls"], ["#5a3ad8", "#ff5fa8", "#ffe0a0"], { ...TAIL, pattern: "iridescent" }),
  G("koi-tail", "Koi tail", "bottom", "creature", "sea-folk", "Brings good luck, mostly to her.", ["Pale scales", "Patches and cord", "Coin"], ["#fff6ee", "#ff6a3c", "#ffd060"], TAIL),
  G("orca-tail", "Orca tail", "bottom", "creature", "sea-folk", "Built for speed. Also for splashing people.", ["Back", "Belly", "Silver"], ["#1c2a5c", "#f4faff", "#dce8f4"], { ...TAIL, ...M }),
  G("seahorse-tail", "Seahorse tail", "bottom", "creature", "sea-folk", "Curls up tight when she is thinking.", ["Skin", "Ridges and fin", "Pearls"], ["#ffb84c", "#ff7a5c", "#fff4ea"], TAIL),
  G("octopus-skirt", "Eight arms", "bottom", "creature", "sea-folk", "Finally enough hands for all her bags.", ["Skin", "Suckers and spots", "Gold"], ["#b04ad8", "#ffc4e8", "#ffd878"], TAIL),
  G("fin-ears", "Fin ears", "horns", "creature", "sea-folk", "She can hear a pearl drop two bays away.", ["Fins", "Spines", "Pearls"], ["#7fe8e0", "#ff8fb8", "#fff8f0"], M),
  G("coral-antlers", "Coral antlers", "horns", "creature", "sea-folk", "A new branch every birthday.", ["Coral", "Tips", "Pearls"], ["#ff7a6a", "#ffd0c0", "#fff8f0"], M),
  G("angler-lure", "Little lamp", "horns", "creature", "sea-folk", "Handy for reading. Less handy for hide and seek.", ["Stalk", "Light"], ["#5a4ad8", "#a8fff0"], M),
  G("axolotl-gills", "Feather gills", "horns", "creature", "sea-folk", "They fluff up when she is pleased.", ["Stems", "Feathers"], ["#ffb0c8", "#ff5f98"], M),
  G("tide-marks", "Tide marks", "marks", "creature", "sea-folk", "They curl the other way at low tide.", ["Waves", "Drops"], ["#1fb0c0", "#a8fff4"], M),
  G("starfish-freckles", "Starfish freckles", "marks", "creature", "sea-folk", "One for each summer.", ["Stars", "Other stars"], ["#ff8a5c", "#ffd05c"], M),
  G("pearl-tears", "Pearl tears", "marks", "creature", "sea-folk", "Happy ones only.", ["Pearls", "Drops"], ["#fff8f4", "#8fe8ff"], M),
  G("sail-fin", "Sail fin", "fantasy", "creature", "sea-folk", "Folds flat for doorways. In theory.", ["Fins", "Spines", "Pearls"], ["#8fe0f4", "#5a7ae8", "#fff8f0"], M),
];
