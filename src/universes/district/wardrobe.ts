import type { Collection, GarmentDef } from "@/wardrobe/types";

export const collections: Collection[] = [
  { id: "mall-saturday", name: "Mall Saturday", story: "Meet at the fountain. Wear something loud." },
  { id: "plaid-academy", name: "Plaid Academy", story: "Dress code: technically followed." },
  { id: "after-dark", name: "After Dark", story: "For the party on the roof.", unlock: { kind: "saveOutfit", count: 1, hint: "Save your first outfit to open this collection." } },
];

const G = (id: string, name: string, slot: GarmentDef["slot"], category: GarmentDef["category"], collection: string, blurb: string, zones: string[], colors: string[], more: Partial<GarmentDef> = {}): GarmentDef =>
  ({ id, name, slot, category, collection, blurb, zones, colors, ...more });

const M = { patternable: false };

export const garments: GarmentDef[] = [
  G("baby-tee", "Rhinestone baby tee", "top", "tops", "mall-saturday", "One star, sixty rhinestones.", ["Cotton", "Trim", "Rhinestones"], ["#ff9ccf", "#ffffff", "#ffe6f4"]),
  G("flare-jeans", "Super flares", "bottom", "bottoms", "mall-saturday", "Wide enough to hide the platforms.", ["Denim", "Belt", "Buckle and stitching"], ["#5a86c8", "#ffffff", "#f0cf78"]),
  G("cargo-pants", "Drawstring cargos", "bottom", "bottoms", "mall-saturday", "Six pockets, one lip gloss.", ["Cotton", "Belt and flaps"], ["#b8a88a", "#fff6e6"]),
  G("bubble-sneakers", "Bubble sneakers", "shoes", "shoes", "mall-saturday", "Very round, very bouncy.", ["Leather", "Sole", "Laces"], ["#ffffff", "#ff9ccf", "#8d6be0"], { patternable: false }),
  G("cloud-puffer", "Cloud puffer", "outer", "outerwear", "mall-saturday", "A cropped, shiny marshmallow.", ["Shell", "Ribbing"], ["#9ce8ff", "#ffffff"]),
  G("baguette-bag", "Baguette bag", "bag", "bags", "mall-saturday", "Tucks under the arm, just so.", ["Body", "Flap", "Clasp"], ["#ff7ab8", "#ffb6da", "#f0cf78"]),
  G("mega-hoops", "Mega hoops", "ears", "jewelry", "mall-saturday", "The bigger the better.", ["Metal"], ["#f0cf78"], { patternable: false }),
  G("tinted-shades", "Tinted shades", "face", "accessories", "mall-saturday", "The world, but pinker.", ["Lens", "Frame"], ["#ff8ac0", "#f0cf78"], { patternable: false }),
  G("bucket-hat", "Daisy bucket hat", "head", "accessories", "mall-saturday", "One vinyl flower, permanent summer.", ["Cotton", "Flower and edge", "Flower centre"], ["#9ce8ff", "#ffffff", "#ffd84a"]),
  G("chunky-headphones", "Chunky headphones", "head", "accessories", "mall-saturday", "Playing the same song on repeat.", ["Shell", "Cushions", "Lights"], ["#ffffff", "#ffb6da", "#ff7ad0"], M),
  G("heart-clips", "Heart clips", "clip", "accessories", "mall-saturday", "Snap, snap, snap, snap.", ["Hearts", "Clips"], ["#ff5fa8", "#f0cf78"], M),
  G("charm-chains", "Charm chains", "neck", "jewelry", "mall-saturday", "Two chains, two stars, one big heart.", ["Chains", "Heart", "Stars"], ["#f0cf78", "#ff5fa8", "#ffffff"], M),
  G("candy-beads", "Candy beads", "neck", "jewelry", "mall-saturday", "Do not actually eat them.", ["Beads", "Second colour"], ["#ff8ac4", "#7fe0e8"], M),
  G("cherry-drops", "Cherry earrings", "ears", "jewelry", "mall-saturday", "A matching pair, twice.", ["Cherries", "Stems"], ["#d8203f", "#5d9a4a"], M),
  G("jelly-bangles", "Jelly bangles", "wrist", "jewelry", "mall-saturday", "Eight on each arm. They click.", ["First", "Second", "Third"], ["#ff5fa8", "#7fe0e8", "#ffe04a"], M),
  G("heart-bag", "Heart bag", "bag", "bags", "mall-saturday", "Pearl handle, no room for anything.", ["Body", "Edge and pearls", "Clasp"], ["#ff5f98", "#fff0f6", "#f0cf78"]),
  G("shopping-bags", "Shopping bags", "bag", "bags", "mall-saturday", "She only came in for one thing.", ["Big bag", "Small bag", "Handles and logos"], ["#ff8ac4", "#9ce8ff", "#ffffff"]),
  G("flip-phone", "Flip phone", "held", "accessories", "mall-saturday", "Closing it is the best part.", ["Shell", "Keys", "Screen and charm"], ["#ff7ab8", "#ffffff", "#9ce8ff"], M),
  G("bubble-tea", "Bubble tea", "held", "accessories", "mall-saturday", "Extra pearls, always.", ["Tea", "Pearls", "Straw"], ["#e8b8a0", "#3a2018", "#ff7ab8"], M),
  G("pinafore-dress", "Plaid pinafore", "dress", "dresses", "plaid-academy", "Goes over any top in the drawer.", ["Wool", "Edging", "Buttons"], ["#d8486a", "#ffffff", "#f0cf78"], { pattern: "plaid" }),
  G("ribbed-turtleneck", "Ribbed turtleneck", "top", "tops", "plaid-academy", "Thin, soft, goes with everything.", ["Knit"], ["#fff6f0"]),
  G("plaid-mini", "Pleated mini", "bottom", "bottoms", "plaid-academy", "Pleats that swing when she turns.", ["Wool", "Belt", "Buckle"], ["#3b7fd6", "#ffffff", "#f0cf78"], { pattern: "plaid" }),
  G("plaid-blazer", "Class act blazer", "outer", "outerwear", "plaid-academy", "Student body president energy.", ["Wool", "Lapels", "Buttons"], ["#3b7fd6", "#ffffff", "#f0cf78"], { pattern: "plaid" }),
  G("star-cap", "Star cap", "head", "accessories", "plaid-academy", "Team captain of nothing in particular.", ["Crown", "Peak", "Star"], ["#3b7fd6", "#ffffff", "#f0cf78"]),
  G("stripe-scarf", "Striped scarf", "scarf", "accessories", "plaid-academy", "Long enough to share.", ["Knit", "Fringe"], ["#d8486a", "#ffffff"], { pattern: "stripes" }),
  G("studded-belt", "Studded belt", "waist", "accessories", "plaid-academy", "Not in the uniform handbook.", ["Leather", "Studs and star"], ["#2a1a24", "#e4e8f0"], { ...M, needs: "Sits on the hips, so a full gown covers it." }),
  G("big-watch", "Very big watch", "wrist", "jewelry", "plaid-academy", "Still late.", ["Strap", "Dial", "Case"], ["#ffffff", "#ffd6ec", "#f0cf78"], M),
  G("mini-backpack", "Mini backpack", "back", "bags", "plaid-academy", "Fits one book and nine lip balms.", ["Body", "Pocket and straps", "Star"], ["#ff9ccf", "#d8486a", "#f0cf78"]),
  G("thigh-socks", "Thigh-high socks", "legs", "accessories", "plaid-academy", "With a stripe at the top.", ["Knit", "Band"], ["#ffffff", "#d8486a"], { patternable: false }),
  G("plaid-beret", "Beret", "head", "accessories", "plaid-academy", "Tilted, never straight.", ["Wool", "Band"], ["#d8486a", "#7a2338"], { pattern: "plaid" }),
  G("halter-top", "Sequin halter", "top", "tops", "after-dark", "A disco ball you can wear.", ["Sequins", "Back", "Edge"], ["#8d6be0", "#ffffff", "#e0b8ff"]),
  G("skyscraper-boots", "Skyscraper boots", "shoes", "shoes", "after-dark", "Buckled to the knee, on a very tall sole.", ["Leather", "Sole and top", "Buckles"], ["#2a1a24", "#fff0f8", "#e6e6f0"], { patternable: false }),
  G("star-choker", "Star choker", "neck", "jewelry", "after-dark", "Velvet with one gold star.", ["Velvet", "Star"], ["#2a1a24", "#f0cf78"], { patternable: false }),
  G("arm-warmers", "Striped arm warmers", "hands", "accessories", "after-dark", "For dancing near open windows.", ["Knit"], ["#ff7ab8"]),
  G("cat-ears", "Cat ears", "head", "accessories", "after-dark", "Velvet, with three stones on each.", ["Velvet", "Inner ear", "Stones"], ["#2a1a24", "#ff9ccf", "#ffffff"], M),
  G("star-drops", "Falling stars", "ears", "jewelry", "after-dark", "Three stars, almost to the shoulder.", ["Metal"], ["#e4e8f0"], M),
  G("chain-belt", "Chain belt", "waist", "jewelry", "after-dark", "One heart, one long swinging loop.", ["Chain", "Heart"], ["#e4e8f0", "#ff4f98"], { ...M, needs: "Sits on the hips, so a full gown covers it." }),
  G("heart-balloon", "Heart balloon", "held", "fantasy", "after-dark", "Hold on tight.", ["Balloon", "String and bow"], ["#ff4f88", "#ffffff"], M),
  G("neon-halo", "Neon halo", "head", "fantasy", "after-dark", "Definitely not from this mall.", ["Neon"], ["#ff9fe0"], { patternable: false }),
  G("bat-wings", "Bat wings", "fantasy", "fantasy", "after-dark", "Borrowed. She will give them back.", ["Membrane", "Bones"], ["#8d3fb8", "#2a1a24"], { patternable: false }),
];
