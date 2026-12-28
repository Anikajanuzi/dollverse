import type { Collection, GarmentDef } from "@/wardrobe/types";

export const collections: Collection[] = [
  { id: "starlit-ball", name: "Starlit Ball", story: "Gowns cut for the night the whole castle dances." },
  { id: "swan-rehearsal", name: "Swan Rehearsal", story: "Tulle, ribbons and satin slippers from the mirror room." },
  { id: "fairy-midnight", name: "Fairy Midnight", story: "Wings and wishes, found only after dark.", unlock: { kind: "takePhoto", count: 1, hint: "Take your first photograph to open this collection." } },
];

const G = (id: string, name: string, slot: GarmentDef["slot"], category: GarmentDef["category"], collection: string, blurb: string, zones: string[], colors: string[], more: Partial<GarmentDef> = {}): GarmentDef =>
  ({ id, name, slot, category, collection, blurb, zones, colors, ...more });

export const garments: GarmentDef[] = [
  G("rosewood-gown", "Rosewood gown", "dress", "dresses", "starlit-ball", "Velvet and brocade with great balloon sleeves.", ["Velvet", "Brocade and lace", "Cord"], ["#d9688f", "#fbe3d6", "#e8b64c"]),
  G("moonrise-ballgown", "Moonrise ballgown", "dress", "dresses", "starlit-ball", "Star-dusted tulle over midnight satin.", ["Satin", "Bodice and tulle", "Pearls and trim"], ["#7f9be6", "#efe2ff", "#f0cf78"]),
  G("starfall-skirt", "Starfall skirt", "bottom", "bottoms", "starlit-ball", "A floor-length skirt that glitters when she turns.", ["Satin", "Veil", "Trim"], ["#5a6fc0", "#c8d4ff", "#f0cf78"]),
  G("lace-corset", "Lace-up bodice", "top", "tops", "starlit-ball", "Brocade, ribbon-laced down the front.", ["Brocade", "Lace", "Ribbon"], ["#7a9ad8", "#f6dff0", "#d86a9a"]),
  G("twilight-cape", "Twilight cape", "outer", "outerwear", "starlit-ball", "A velvet cape that sweeps the stairs.", ["Velvet", "Lining", "Cord"], ["#6b4bb0", "#8d6be0", "#f0cf78"]),
  G("crystal-heels", "Crystal heels", "shoes", "shoes", "starlit-ball", "Clear as ice, and only a little impractical.", ["Crystal", "Jewel", "Sole"], ["#d8ecff", "#8fb8ff", "#e6e6f0"], { patternable: false }),
  G("opera-gloves", "Opera gloves", "hands", "accessories", "starlit-ball", "Satin to above the elbow.", ["Satin", "Edge"], ["#fff3f8", "#f0cf78"]),
  G("swan-tiara", "Swan tiara", "head", "jewelry", "starlit-ball", "Two gold wings meeting over a stone.", ["Metal", "Stones"], ["#f0cf78", "#b06ad8"], { patternable: false }),
  G("teardrop-earrings", "Teardrop earrings", "ears", "jewelry", "starlit-ball", "They swing when she laughs.", ["Metal", "Stone"], ["#f0cf78", "#8fb8ff"], { patternable: false }),
  G("pearl-collar", "Pearl collar", "neck", "jewelry", "starlit-ball", "Five soft rows of pearls.", ["Pearls"], ["#fff6ee"], { patternable: false }),
  G("swan-tutu", "Swan tutu", "dress", "dresses", "swan-rehearsal", "A stiff classical tutu, five layers deep.", ["Bodice", "Tulle", "Beading"], ["#f3f1ff", "#dfe6ff", "#c8d4f0"]),
  G("rehearsal-wrap", "Rehearsal wrap", "top", "tops", "swan-rehearsal", "The soft knit every dancer lives in.", ["Knit", "Shoulder", "Tie"], ["#f3b8cf", "#ffffff", "#d86a9a"]),
  G("petal-skirt", "Petal skirt", "bottom", "bottoms", "swan-rehearsal", "Layers of tulle cut like petals.", ["Outer petals", "Inner petals", "Waistband"], ["#f7c6dc", "#fff0f6", "#d86a9a"]),
  G("feather-shrug", "Feather shrug", "outer", "outerwear", "swan-rehearsal", "Hundreds of feathers for cold wings.", ["Feathers"], ["#ffffff"], { patternable: false }),
  G("pointe-slippers", "Pointe slippers", "shoes", "shoes", "swan-rehearsal", "Ribbon-tied and ready.", ["Satin", "Ribbons", "Sole"], ["#f3b8cf", "#e58ab0", "#d8b08a"]),
  G("silk-tights", "Silk tights", "legs", "accessories", "swan-rehearsal", "Sheer as breath.", ["Silk"], ["#fbdce6"], { patternable: false }),
  G("satin-pouch", "Satin pouch", "bag", "bags", "swan-rehearsal", "Holds hairpins and one secret note.", ["Satin", "Cord"], ["#e58ab0", "#f0cf78"]),
  G("fairy-wings", "Fairy wings", "fantasy", "fantasy", "fairy-midnight", "They flutter when they think nobody is looking.", ["Wings", "Veins"], ["#bfe9ff", "#f6e0a0"], { patternable: false }),
  G("starlight-wand", "Starlight wand", "held", "fantasy", "fairy-midnight", "One wish, still warm.", ["Rod", "Star"], ["#f0cf78", "#fff2b0"], { patternable: false }),
  G("rose-wreath", "Rose wreath", "head", "accessories", "fairy-midnight", "Picked from the ballroom columns.", ["Roses", "Leaves"], ["#f08ab8", "#5d9a6a"], { patternable: false }),
  G("moon-pendant", "Moon pendant", "neck", "jewelry", "fairy-midnight", "Glows a little on clear nights.", ["Chain", "Stone"], ["#f0cf78", "#a8c8ff"], { patternable: false }),
];
