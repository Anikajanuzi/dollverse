import type { Look, Outfit } from "@/core/types";
import type { LookPatch } from "@/core/looks";
import type { Grade } from "@/engine/post";
import type { FloorSpec, Mood, Stage } from "@/engine/stage";
import type { Thing } from "@/engine/things";
import type { Collection, GarmentDef } from "@/wardrobe/types";

export interface Backdrop { id: string; name: string; mood: Mood; grade: Grade }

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
  /** CSS custom properties applied to the interface, and the lettering of its titles. */
  theme: Record<`--${string}`, string>;
  set: { file: string; floor: FloorSpec; dress?: (s: Stage) => void };
  /** Things in the room that answer when touched. */
  things: Thing[];
  backdrops: Backdrop[];
  collections: Collection[];
  garments: GarmentDef[];
  hairStyles: string[];
  starters: Starter[];
  poses: string[];
  /** Colour of the light that sweeps a garment in. */
  reveal: string;
  /** Colour of the doll's built-in slip. */
  slip: string;
  music: "waltz" | "bounce";
}

/** Worlds that are designed but not built. They are shown as sealed, never as playable. */
export interface UpcomingUniverse { id: string; name: string; tagline: string; colors: [string, string, string]; motif: "heels" | "bat" | "shell" | "planet" }

export type { Look };
