import type { Collection, GarmentDef } from "@/wardrobe/types";

export const collections: Collection[] = [
  { id: "mall-saturday", name: "Mall Saturday", story: "Meet at the fountain. Wear something loud." },
  { id: "plaid-academy", name: "Plaid Academy", story: "Dress code: technically followed." },
  { id: "after-dark", name: "After Dark", story: "For the party on the roof.", unlock: { kind: "saveOutfit", count: 1, hint: "Save your first outfit to open this collection." } },
];

const G = (id: string, name: string, slot: GarmentDef["slot"], category: GarmentDef["category"], collection: string, blurb: string, zones: string[], colors: string[], more: Partial<GarmentDef> = {}): GarmentDef =>
  ({ id, name, slot, category, collection, blurb, zones, colors, ...more });

export const garments: GarmentDef[] = [
  G("baby-tee", "Rhinestone baby tee", "top", "tops", "mall-saturday", "One star, sixty rhinestones.", ["Cotton", "Trim", "Rhinestones"], ["#ff9ccf", "#ffffff", "#ffe6f4"]),
  G("flare-jeans", "Super flares", "bottom", "bottoms", "mall-saturday", "Wide enough to hide the platforms.", ["Denim", "Belt", "Buckle and stitching"], ["#5a86c8", "#ffffff", "#f0cf78"]),
  G("cargo-pants", "Drawstring cargos", "bottom", "bottoms", "mall-saturday", "Six pockets, one lip gloss.", ["Cotton", "Belt and flaps"], ["#b8a88a", "#fff6e6"]),
  G("bubble-sneakers", "Bubble sneakers", "shoes", "shoes", "mall-saturday", "Very round, very bouncy.", ["Leather", "Sole", "Laces"], ["#ffffff", "#ff9ccf", "#8d6be0"], { patternable: false }),
  G("cloud-puffer", "Cloud puffer", "outer", "outerwear", "mall-saturday", "A cropped, shiny marshmallow.", ["Shell", "Ribbing"], ["#9ce8ff", "#ffffff"]),
  G("baguette-bag", "Baguette bag", "bag", "bags", "mall-saturday", "Tucks under the arm, just so.", ["Body", "Flap", "Clasp"], ["#ff7ab8", "#ffb6da", "#f0cf78"]),
  G("mega-hoops", "Mega hoops", "ears", "jewelry", "mall-saturday", "The bigger the better.", ["Metal"], ["#f0cf78"], { patternable: false }),
  G("tinted-shades", "Tinted shades", "face", "accessories", "mall-saturday", "The world, but pinker.", ["Lens", "Frame"], ["#ff8ac0", "#f0cf78"], { patternable: false }),
  G("pinafore-dress", "Plaid pinafore", "dress", "dresses", "plaid-academy", "Goes over any top in the drawer.", ["Wool", "Edging", "Buttons"], ["#d8486a", "#ffffff", "#f0cf78"], { pattern: "plaid" }),
  G("ribbed-turtleneck", "Ribbed turtleneck", "top", "tops", "plaid-academy", "Thin, soft, goes with everything.", ["Knit"], ["#fff6f0"]),
  G("plaid-mini", "Pleated mini", "bottom", "bottoms", "plaid-academy", "Pleats that swing when she turns.", ["Wool", "Belt", "Buckle"], ["#3b7fd6", "#ffffff", "#f0cf78"], { pattern: "plaid" }),
  G("plaid-blazer", "Class act blazer", "outer", "outerwear", "plaid-academy", "Student body president energy.", ["Wool", "Lapels", "Buttons"], ["#3b7fd6", "#ffffff", "#f0cf78"], { pattern: "plaid" }),
  G("thigh-socks", "Thigh-high socks", "legs", "accessories", "plaid-academy", "With a stripe at the top.", ["Knit", "Band"], ["#ffffff", "#d8486a"], { patternable: false }),
  G("plaid-beret", "Beret", "head", "accessories", "plaid-academy", "Tilted, never straight.", ["Wool", "Band"], ["#d8486a", "#7a2338"], { pattern: "plaid" }),
  G("halter-top", "Sequin halter", "top", "tops", "after-dark", "A disco ball you can wear.", ["Sequins", "Back", "Edge"], ["#8d6be0", "#ffffff", "#e0b8ff"]),
  G("skyscraper-boots", "Skyscraper boots", "shoes", "shoes", "after-dark", "Buckled to the knee, on a very tall sole.", ["Leather", "Sole and top", "Buckles"], ["#2a1a24", "#fff0f8", "#e6e6f0"], { patternable: false }),
  G("star-choker", "Star choker", "neck", "jewelry", "after-dark", "Velvet with one gold star.", ["Velvet", "Star"], ["#2a1a24", "#f0cf78"], { patternable: false }),
  G("arm-warmers", "Striped arm warmers", "hands", "accessories", "after-dark", "For dancing near open windows.", ["Knit"], ["#ff7ab8"]),
  G("neon-halo", "Neon halo", "head", "fantasy", "after-dark", "Definitely not from this mall.", ["Neon"], ["#ff9fe0"], { patternable: false }),
  G("bat-wings", "Bat wings", "fantasy", "fantasy", "after-dark", "Borrowed. She will give them back.", ["Membrane", "Bones"], ["#8d3fb8", "#2a1a24"], { patternable: false }),
];
