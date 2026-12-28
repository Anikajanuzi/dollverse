import type { Collection, GarmentDef } from "./types";

/** Pieces that belong to the doll rather than to a world: they are in the wardrobe of every universe. */
export const everywhereCollections: Collection[] = [
  { id: "ribbon-box", name: "Ribbon Box", story: "For the hair. Wear them with a hat or a crown too." },
  { id: "spectacles", name: "Spectacles", story: "Clear lenses for seeing the world properly. Tint them if you like." },
  { id: "piercings", name: "Piercings", story: "Wear as many together as you want." },
];

const G = (id: string, name: string, slot: GarmentDef["slot"], blurb: string, zones: string[], colors: string[], more: Partial<GarmentDef> = {}): GarmentDef => {
  const glasses = slot === "face";
  return { id, name, slot, category: glasses ? "glasses" : "piercings", collection: glasses ? "spectacles" : "piercings", blurb, zones, colors, patternable: false, ...more };
};
const SILVER = "#e4e8f0", GOLD = "#f0cf78", CLEAR = "#ffffff";

const clip = (id: string, name: string, blurb: string, zones: string[], colors: string[], more: Partial<GarmentDef> = {}): GarmentDef =>
  ({ id, name, slot: "clip", category: "accessories", collection: "ribbon-box", blurb, zones, colors, ...more });

export const everywhereGarments: GarmentDef[] = [
  clip("velvet-bow", "Big velvet bow", "Tied at the back, with two long tails.", ["Velvet", "Stone"], ["#c23a6a", "#ffffff"]),
  clip("side-bow", "Side bow", "Small, neat, a little off-centre.", ["Satin", "Pearl"], ["#ff9ccf", "#fff6ee"]),
  clip("butterfly-pins", "Butterfly pins", "Five butterflies that decided to stay.", ["Wings", "Bodies"], ["#8fc8ff", "#f0cf78"], { patternable: false }),
  G("swirl-rectangles", "Silver swirls", "face", "Slim silver rectangles, with scrolls and gems along the arms.", ["Frame", "Gems", "Lens"], [SILVER, "#9b6be8", CLEAR]),
  G("round-wires", "Round wires", "face", "For the one who always knows the answer.", ["Frame", "Arms", "Lens"], [GOLD, GOLD, CLEAR]),
  G("cat-eyes", "Cat eyes", "face", "Winged corners, three little stones.", ["Frame", "Arms", "Lens"], ["#b3202f", "#8a1f3a", CLEAR]),
  G("big-squares", "Big squares", "face", "Bold, thick and proud of it.", ["Frame", "Arms", "Lens"], ["#2a1a24", "#2a1a24", CLEAR]),
  G("aviators", "Clear aviators", "face", "A double bridge and a head for heights.", ["Frame", "Arms", "Lens"], [GOLD, GOLD, CLEAR]),
  G("browlines", "Browlines", "face", "Strong on top, light as wire below.", ["Wire", "Brow and arms", "Lens"], [GOLD, "#5a2e1e", CLEAR]),
  G("slim-ovals", "Slim ovals", "face", "Small, neat and very 2001.", ["Frame", "Arms", "Lens"], [SILVER, SILVER, CLEAR]),
  G("rimless-hex", "Rimless six", "face", "Six sides, almost no frame at all.", ["Edge", "Arms", "Lens"], ["#f0c0b0", "#f0c0b0", CLEAR]),
  G("sweethearts", "Sweethearts", "face", "Everything looks lovelier through these.", ["Frame", "Arms", "Lens"], ["#ff7ab8", "#ff7ab8", CLEAR]),

  G("lobe-trio", "Lobe trio", "ears", "Three stones climbing each ear.", ["Metal", "Stones"], [SILVER, "#ffffff"]),
  G("helix-hoops", "Helix hoops", "helix", "Three small hoops along the rim of the ear.", ["Metal"], [SILVER]),
  G("industrial-bar", "Industrial bar", "helix", "One straight bar across the top of the ear.", ["Metal", "End ball"], [SILVER, "#ff7ab8"]),
  G("nose-stud", "Nose stud", "nose", "A single spark.", ["Metal", "Stone"], [SILVER, "#ffffff"]),
  G("nose-ring", "Nose ring", "nose", "A fine hoop around the nostril.", ["Metal"], [GOLD]),
  G("septum-clicker", "Septum ring", "septum", "A little arc of stones.", ["Metal", "Stones"], [GOLD, "#8fb8ff"]),
  G("brow-barbell", "Brow barbell", "brow", "Just past the arch.", ["Metal", "Lower ball"], [SILVER, "#e4e8f0"]),
  G("lip-ring", "Lip ring", "lip", "Hugs the lower lip.", ["Metal"], [SILVER]),
  G("labret-stud", "Labret stud", "lip", "A stone right under the lower lip.", ["Metal", "Stone"], [SILVER, "#ffffff"]),
  G("beauty-stud", "Beauty stud", "lip", "Where a beauty spot would be.", ["Metal", "Stone"], [GOLD, "#ffffff"]),
  G("navel-gem", "Navel gem", "navel", "Two stones on a curved bar.", ["Metal", "Stone"], [SILVER, "#ff7ab8"], { needs: "Shows with a short top and separate bottoms." }),
  G("navel-star", "Navel star", "navel", "A star on a tiny chain that swings.", ["Metal", "Stone"], [GOLD, "#9ce8ff"], { needs: "Shows with a short top and separate bottoms." }),
];
