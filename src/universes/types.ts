import type { ComponentType } from "react";
import type { Look, Outfit } from "@/core/types";
import type { Collection, GarmentDef } from "@/wardrobe/types";

export interface Backdrop {
  id: string;
  name: string;
  /** Palette and light rig handed to the universe's scene. */
  sky: [string, string, string];
  key: { color: string; intensity: number; position: [number, number, number] };
  fill: { color: string; intensity: number };
  rim: { color: string; intensity: number };
  ambient: { color: string; intensity: number };
  fog: string;
  particles: "fireflies" | "snow" | "petals" | "confetti" | "stars" | "bubbles";
  particleColor: string;
  exposure: number;
  /** Multiplies the baked light of the set. */
  setTint: string;
  glow: string;
}

export interface UniverseTheme {
  /** CSS custom properties applied to the interface. */
  vars: Record<string, string>;
  displayFont: string;
  swatch: string[];
}

/** A universe is a module: art direction + scene + wardrobe + sound. Adding one means
 *  adding a folder that exports this and one line in registry.ts. */
export interface Universe {
  id: string;
  name: string;
  tagline: string;
  intro: string;
  /** 0..1 blend towards the "district" face sculpt; future universes can add new morphs. */
  artStyle: Record<string, number>;
  theme: UniverseTheme;
  backdrops: Backdrop[];
  Scene: ComponentType<{ backdrop: Backdrop; low: boolean }>;
  collections: Collection[];
  garments: GarmentDef[];
  hairStyles: string[];
  starterLooks: { name: string; look: Partial<Look>; outfit: Outfit }[];
  poses: string[];
  /** How a garment arrives: a glowing hemline of light, or a camera-flash wipe. */
  reveal: { color: string; style: "magic" | "flash" };
  music: "waltz" | "bounce";
  slipColor: string;
}

export interface UpcomingUniverse {
  id: string; name: string; tagline: string; colors: [string, string, string]; motif: string;
}
