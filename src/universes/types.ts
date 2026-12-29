import type { TuneName } from "@/audio/sound";
import type { Look, Outfit } from "@/core/types";
import type { LookPatch } from "@/core/looks";
import type { Grade } from "@/engine/post";
import type { FloorSpec, Mood, Stage } from "@/engine/stage";
import type { Thing } from "@/engine/things";
import type { Collection, GarmentDef } from "@/wardrobe/types";

/** One light a room can be seen in. Its id is what a save remembers, so it must be unique within the world. */
export interface Backdrop { id: string; name: string; mood: Mood; grade: Grade }

/** A place the doll can be dressed in: its own 3D set, floor and playthings, seen in one or more lights. */
export interface Room {
  id: string;
  name: string;
  /** The model file is fetched only when the player walks in. */
  set: { file: string; floor: FloorSpec; dress?: (s: Stage) => void };
  /** Things in the room that answer when touched. */
  things: Thing[];
  backdrops: Backdrop[];
}

export interface Starter { name: string; look: LookPatch; outfit: Outfit; pose: string; expression: string }

/** A universe is a module: art direction + set + wardrobe + sound. Adding one means adding
 *  a folder that exports this and one line in registry.ts. The engine never names a world. */
export interface Universe {
  id: string;
  name: string;
  tagline: string;
  intro: string;
  /** Morph targets that give this world its own doll style, e.g. { district: 1 }. */
  artStyle: Record<string, number>;
  /** CSS custom properties applied to the interface, and the lettering of its titles. `--pattern` is the
   *  world's own menu wallpaper: one or more CSS background layers (dots, stripes, scales, a tiny SVG…). */
  theme: Record<`--${string}`, string>;
  /** The first room is where a new player starts. */
  rooms: Room[];
  collections: Collection[];
  garments: GarmentDef[];
  hairStyles: string[];
  starters: Starter[];
  poses: string[];
  /** Colour of the light that sweeps a garment in. */
  reveal: string;
  /** Colour of the doll's built-in slip. */
  slip: string;
  music: TuneName;
}

/** Worlds that are designed but not built. Their cards move and answer, but always say the world is not ready. */
export interface UpcomingUniverse { id: string; name: string; tagline: string; colors: [string, string, string]; motif: "bat" | "shell" | "planet"; /** Said when its card is pressed. */ promise: string }

/** Where a saved backdrop is: the room and the light. Unknown ids lead to the world's first room. */
export function placeOf(u: Universe, backdrop: string | undefined): { room: Room; backdrop: Backdrop } {
  for (const room of u.rooms) for (const b of room.backdrops) if (b.id === backdrop) return { room, backdrop: b };
  return { room: u.rooms[0], backdrop: u.rooms[0].backdrops[0] };
}

export type { Look };
