import type { Collection, GarmentDef } from "@/wardrobe/types";

export const collections: Collection[] = [
  { id: "starlit-ball", name: "Starlit Ball", story: "Gowns cut for the night the whole castle dances." },
  { id: "swan-rehearsal", name: "Swan Rehearsal", story: "Tulle, ribbons and satin slippers from the mirror room." },
  { id: "fairy-midnight", name: "Fairy Midnight", story: "Wings and wishes, found only after dark.", unlock: { kind: "takePhoto", count: 1, hint: "Take your first photograph to open this collection." } },
  { id: "rose-garden", name: "Rose Garden", story: "Tea at four, among the climbing roses. Gloves optional." },
  { id: "winter-court", name: "Winter Court", story: "Fur, silver and velvet for the first snow of the year." },
];

const G = (id: string, name: string, slot: GarmentDef["slot"], category: GarmentDef["category"], collection: string, blurb: string, zones: string[], colors: string[], more: Partial<GarmentDef> = {}): GarmentDef =>
  ({ id, name, slot, category, collection, blurb, zones, colors, ...more });

const M = { patternable: false };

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
  G("royal-crown", "Royal crown", "head", "jewelry", "starlit-ball", "Eight points, eight pearls, one very straight back.", ["Metal", "Stones", "Pearls"], ["#f0cf78", "#d8486a", "#fff6ee"], M),
  G("masquerade-mask", "Masquerade mask", "face", "accessories", "starlit-ball", "Everyone knows it is her. Nobody says so.", ["Velvet", "Gold trim", "Plume and stones"], ["#5a2a7a", "#f0cf78", "#f3b8ff"], M),
  G("crystal-necklace", "Crystal necklace", "neck", "jewelry", "starlit-ball", "Thirty-three stones, each a little smaller than the last.", ["Stones", "Setting"], ["#a8d0ff", "#e4e8f0"], M),
  G("jewelled-girdle", "Jewelled girdle", "waist", "jewelry", "starlit-ball", "A golden belt with three drops that sway as she walks.", ["Gold", "Stones"], ["#f0cf78", "#d8486a"], M),
  G("gold-cuffs", "Golden cuffs", "wrist", "jewelry", "starlit-ball", "One for each wrist, set with stones.", ["Gold", "Stones"], ["#f0cf78", "#6fc7c0"], M),
  G("pearl-pins", "Pearl pins", "clip", "accessories", "starlit-ball", "A spray of pearls on either side.", ["Pearls", "Stones", "Pins"], ["#fff6ee", "#cfe4ff", "#f0cf78"], M),
  G("painted-fan", "Rose fan", "held", "accessories", "starlit-ball", "For secrets, and for warm ballrooms.", ["Leaf", "Ribs and edge", "Roses"], ["#fbe3ea", "#f0cf78", "#d8486a"]),
  G("swan-tutu", "Swan tutu", "dress", "dresses", "swan-rehearsal", "A stiff classical tutu, five layers deep.", ["Bodice", "Tulle", "Beading"], ["#f3f1ff", "#dfe6ff", "#c8d4f0"]),
  G("rehearsal-wrap", "Rehearsal wrap", "top", "tops", "swan-rehearsal", "The soft knit every dancer lives in.", ["Knit", "Shoulder", "Tie"], ["#f3b8cf", "#ffffff", "#d86a9a"]),
  G("petal-skirt", "Petal skirt", "bottom", "bottoms", "swan-rehearsal", "Layers of tulle cut like petals.", ["Outer petals", "Inner petals", "Waistband"], ["#f7c6dc", "#fff0f6", "#d86a9a"]),
  G("feather-shrug", "Feather shrug", "outer", "outerwear", "swan-rehearsal", "Hundreds of feathers for cold wings.", ["Feathers"], ["#ffffff"], { patternable: false }),
  G("pointe-slippers", "Pointe slippers", "shoes", "shoes", "swan-rehearsal", "Ribbon-tied and ready.", ["Satin", "Ribbons", "Sole"], ["#f3b8cf", "#e58ab0", "#d8b08a"]),
  G("ballet-sash", "Ballet sash", "waist", "accessories", "swan-rehearsal", "A wide satin sash with an enormous bow behind.", ["Satin"], ["#f08ab8"]),
  G("ribbon-choker", "Cameo ribbon", "neck", "jewelry", "swan-rehearsal", "A satin ribbon with a tiny carved rose.", ["Ribbon", "Cameo", "Rim and rose"], ["#5a3a6a", "#f3b8cf", "#f0cf78"], M),
  G("pearl-drops", "Pearl drops", "ears", "jewelry", "swan-rehearsal", "Three pearls, small to large.", ["Pearls", "Metal"], ["#fff6ee", "#f0cf78"], M),
  G("pearl-bracelets", "Pearl bracelets", "wrist", "jewelry", "swan-rehearsal", "Three strands on each wrist.", ["Pearls", "Clasp"], ["#fff6ee", "#f3a8d0"], M),
  G("leg-warmers", "Leg warmers", "legs", "accessories", "swan-rehearsal", "Slouchy, ribbed and worn until the music starts.", ["Knit", "Cuffs"], ["#f3b8cf", "#ffffff"]),
  G("rose-bouquet", "Curtain-call roses", "held", "accessories", "swan-rehearsal", "Thrown from the third row.", ["Roses", "Leaves", "Wrap and ribbon"], ["#e0567f", "#5d9a6a", "#fff3f8"], M),
  G("silk-tights", "Silk tights", "legs", "accessories", "swan-rehearsal", "Sheer as breath.", ["Silk"], ["#fbdce6"], { patternable: false }),
  G("satin-pouch", "Satin pouch", "bag", "bags", "swan-rehearsal", "Holds hairpins and one secret note.", ["Satin", "Cord"], ["#e58ab0", "#f0cf78"]),
  G("fairy-wings", "Fairy wings", "fantasy", "fantasy", "fairy-midnight", "They flutter when they think nobody is looking.", ["Wings", "Veins"], ["#bfe9ff", "#f6e0a0"], { patternable: false }),
  G("starlight-wand", "Starlight wand", "held", "fantasy", "fairy-midnight", "One wish, still warm.", ["Rod", "Star"], ["#f0cf78", "#fff2b0"], { patternable: false }),
  G("wishing-stars", "Wishing stars", "back", "fantasy", "fairy-midnight", "They follow her around the room.", ["Stars", "Dust"], ["#ffd860", "#ffd0f0"], M),
  G("fairy-lantern", "Fairy lantern", "held", "fantasy", "fairy-midnight", "The star inside is only borrowed.", ["Metal", "Light", "Glass"], ["#f0cf78", "#fff2b0", "#ffffff"], M),
  G("butterfly-earrings", "Butterfly earrings", "ears", "jewelry", "fairy-midnight", "They never quite sit still.", ["Wings", "Metal"], ["#bfa8ff", "#f0cf78"], M),
  G("moon-bag", "Moon bag", "bag", "bags", "fairy-midnight", "A velvet crescent with a pocketful of stars.", ["Velvet", "Stars", "Chain"], ["#4a3f9a", "#ffe9a8", "#f0cf78"]),
  G("rose-wreath", "Rose wreath", "head", "accessories", "fairy-midnight", "Picked from the ballroom columns.", ["Roses", "Leaves"], ["#f08ab8", "#5d9a6a"], { patternable: false }),
  G("moon-pendant", "Moon pendant", "neck", "jewelry", "fairy-midnight", "Glows a little on clear nights.", ["Chain", "Stone"], ["#f0cf78", "#a8c8ff"], { patternable: false }),
  G("moonlit-tutu", "Moonlit tutu", "dress", "dresses", "swan-rehearsal", "Long, soft and made for the second act.", ["Satin and first net", "Net and lace", "Stones and sash"], ["#e9eefc", "#cfdcff", "#a8c4f0"]),
  G("petal-dress", "Petal dress", "dress", "dresses", "fairy-midnight", "Twenty-seven petals, still growing.", ["Petals", "Inner petals and blossom", "Vine"], ["#f58fbd", "#ffd9ea", "#6fae72"], M),
  G("rosebud-dress", "Rosebud tea dress", "dress", "dresses", "rose-garden", "Lace petticoat, ribbon roses, very good manners.", ["Cotton", "Lace and petticoat", "Roses and sash"], ["#ffd3e2", "#fffaf4", "#e0567f"], { pattern: "floral" }),
  G("lace-blouse", "Lace cascade blouse", "top", "tops", "rose-garden", "A waterfall of lace and one good brooch.", ["Cotton", "Lace", "Buttons and brooch"], ["#fff8f2", "#ffffff", "#e0567f"]),
  G("tiered-skirt", "Garden party skirt", "bottom", "bottoms", "rose-garden", "Three tiers, one enormous bow.", ["First and third tier", "Second tier", "Lace and bow"], ["#f7a9c4", "#ffe3ec", "#fffaf4"], { pattern: "floral" }),
  G("rose-flats", "Rose slippers", "shoes", "shoes", "rose-garden", "Quiet on gravel.", ["Satin", "Rose, strap and sole", "Leaves"], ["#f7a9c4", "#e0567f", "#7fae78"]),
  G("frost-gown", "First frost gown", "dress", "dresses", "winter-court", "Silver snowflakes stitched all the way round.", ["Velvet", "Fur and stones", "Silver thread"], ["#5b86d6", "#f7fbff", "#e4e8f0"]),
  G("snow-cloak", "Snow cloak", "outer", "outerwear", "winter-court", "Warm enough for a sleigh with no roof.", ["Velvet", "Fur", "Silver"], ["#e8f0ff", "#ffffff", "#e4e8f0"]),
  G("ice-boots", "Laced ice boots", "shoes", "shoes", "winter-court", "Fur at the top, silver at the heel.", ["Satin", "Fur and laces", "Heel and sole"], ["#a8c4f0", "#ffffff", "#e4e8f0"], M),
];
