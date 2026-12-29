import { everywhereCollections, everywhereGarments } from "@/wardrobe/everywhere";
import { storyCollections, storyGarments } from "@/wardrobe/stories";
import type { Collection, GarmentDef } from "@/wardrobe/types";
import { district } from "./district";
import { enchanted } from "./enchanted";
import { glamour } from "./glamour";
import { monster } from "./monster";
import { ocean } from "./ocean";
import type { Universe, UpcomingUniverse } from "./types";

/** Add a finished world here; nothing else in the game needs to change. */
export const UNIVERSES: Universe[] = [enchanted, district, glamour, monster, ocean];

export const UPCOMING: UpcomingUniverse[] = [
  { id: "galaxy", name: "Galaxy World", tagline: "Couture for zero gravity", colors: ["#1a1450", "#6a5be0", "#ff9ff0"], motif: "planet", promise: "Zero gravity gowns and a wardrobe among the stars." },
];

const byId = new Map(UNIVERSES.map((u) => [u.id, u]));
export const universe = (id: string | undefined): Universe => byId.get(id ?? "") ?? UNIVERSES[0];
export const isUniverse = (id: string) => byId.has(id);

const garments = new Map<string, GarmentDef>([...UNIVERSES.flatMap((u) => u.garments), ...everywhereGarments, ...storyGarments].map((g) => [g.id, g] as const));
export const garment = (id: string) => garments.get(id);
/** What hangs in one world's wardrobe, or in all of them together. */
export const wardrobeOf = (u: Universe | null) => [...(u ? u.garments : UNIVERSES.flatMap((q) => q.garments)), ...everywhereGarments, ...storyGarments];
export const COLLECTIONS: Collection[] = [...storyCollections, ...UNIVERSES.flatMap((u) => u.collections), ...everywhereCollections];
const sets = new Map(COLLECTIONS.map((c) => [c.id, c]));
export const collection = (id: string): Collection => sets.get(id)!;
/** The universe a garment belongs to; none for pieces that are at home everywhere. */
export const homeOf = (id: string) => UNIVERSES.find((u) => u.garments.some((g) => g.id === id));
