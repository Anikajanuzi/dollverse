import type { GarmentDef } from "@/wardrobe/types";
import { district } from "./district";
import { enchanted } from "./enchanted";
import type { Universe, UpcomingUniverse } from "./types";

/** Add a finished world here; nothing else in the game needs to change. */
export const UNIVERSES: Universe[] = [enchanted, district];

export const UPCOMING: UpcomingUniverse[] = [
  { id: "glamour", name: "Glamour World", tagline: "A pink dream house with its own runway", colors: ["#ff8ac4", "#ffd0e8", "#fff2d0"], motif: "heels" },
  { id: "monster", name: "Monster Academy", tagline: "Lace, lockers and a full moon", colors: ["#3a1f5e", "#7a4bb0", "#8fe0a0"], motif: "bat" },
  { id: "ocean", name: "Ocean Kingdom", tagline: "Pearls and palaces under the tide", colors: ["#0f6f9a", "#4fd0d0", "#ffc8e0"], motif: "shell" },
  { id: "galaxy", name: "Galaxy World", tagline: "Couture for zero gravity", colors: ["#1a1450", "#6a5be0", "#ff9ff0"], motif: "planet" },
];

const byId = new Map(UNIVERSES.map((u) => [u.id, u]));
export const universe = (id: string | undefined): Universe => byId.get(id ?? "") ?? UNIVERSES[0];
export const isUniverse = (id: string) => byId.has(id);

const garments = new Map<string, GarmentDef>(UNIVERSES.flatMap((u) => u.garments.map((g) => [g.id, g] as const)));
export const garment = (id: string) => garments.get(id);
/** The universe a garment belongs to (the global wardrobe shows everything together). */
export const homeOf = (id: string) => UNIVERSES.find((u) => u.garments.some((g) => g.id === id));
