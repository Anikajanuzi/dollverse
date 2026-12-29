/** Shared data model. Everything here is plain JSON: it is what gets saved. */

export const SLOTS = [
  "dress", "top", "bottom", "outer", "legs", "shoes", "neck", "ears", "hands", "bag", "head", "face", "fantasy", "held",
  "helix", "nose", "septum", "brow", "lip", "navel",
  "clip", "scarf", "waist", "wrist", "back",
  "horns", "tail", "fangs", "marks",
] as const;
export type Slot = (typeof SLOTS)[number];

export type Pattern = "plain" | "sparkle" | "plaid" | "floral" | "stars" | "dots" | "stripes" | "hearts" | "iridescent" | "galaxy";

export interface WornItem {
  id: string;
  /** One colour per garment zone: main, second, trim. */
  colors: string[];
  pattern: Pattern;
}
/** The companion who goes everywhere with the doll. Saved with the outfit; outfits from before pets simply have none. */
export interface Pet {
  id: string;
  name: string;
  /** One colour per zone of the pet, like a garment. */
  colors: string[];
  /** What it wears round its neck, and in which colour. */
  charm: string | null;
  charmColor: string;
}
export type Outfit = Partial<Record<Slot, WornItem>> & { pet?: Pet };
/** The garments of an outfit, without the pet. */
export const wornItems = (o: Outfit): [Slot, WornItem][] => SLOTS.flatMap((s) => (o[s] ? [[s, o[s]] as [Slot, WornItem]] : []));

export interface Look {
  skin: string;
  undertone: number;
  eyeColor: string;
  eyeColor2: string;
  pupil: "round" | "star" | "heart" | "cat" | "flower";
  /** The second eye, when it differs from the first. */
  otherEye?: [string, string] | null;
  hairStyle: string;
  hairColor: string;
  hairTips: string;
  /** Face sliders, -1..1, keyed by morph name without the f_ prefix. */
  face: Record<string, number>;
  shape: "classic" | "curvy" | "slim" | "straight";
  shapeAmount: number;
  height: number;
  makeup: {
    lips: string; lipsAmount: number; gloss: number;
    shadow: string; shadowAmount: number; dramatic: boolean; shimmer: number;
    blush: string; blushAmount: number; liner: number;
    brow: string; browBold: number;
    freckles: number;
    paint: "none" | "stars" | "vine" | "heart" | "butterfly" | "gems" | "moon" | "frost"; paintColor: string;
    /** Added later, so saves from before may lack them: read them over DEFAULT_LOOK. */
    shadow2: string; shadow2Amount: number; glow: number; ombre: number; lash: string;
  };
  elfEars: number;
}

export interface Character {
  id: string;
  name: string;
  homeUniverse: string;
  look: Look;
  /** What this character last wore, separately per universe. */
  outfits: Record<string, Outfit>;
  pose: string;
  expression: string;
  createdAt: number;
  updatedAt: number;
}

export interface SavedOutfit {
  id: string;
  name: string;
  universe: string;
  outfit: Outfit;
  thumb?: string;
  updatedAt: number;
}

export interface Photo {
  id: string;
  universe: string;
  characterName: string;
  caption: string;
  /** data: URL locally; a signed URL once stored in the cloud. */
  src: string;
  updatedAt: number;
}

export interface UniverseProgress {
  characterId?: string;
  backdrop?: string;
  unlocked: string[];
  updatedAt: number;
}

export interface Settings {
  music: number;
  sfx: number;
  muted: boolean;
  quality: "auto" | "high" | "low";
  /** Garment ids the player put a heart on, and the ones tried on last, newest first. */
  favorites: string[];
  recent: string[];
  /** Whether pets move about or sit still. */
  petsMove: boolean;
  /** What the player called each kind of pet, so a returning one keeps its name. */
  petNames: Record<string, string>;
  updatedAt: number;
}

export interface SaveData {
  characters: Record<string, Character>;
  outfits: Record<string, SavedOutfit>;
  photos: Record<string, Photo>;
  progress: Record<string, UniverseProgress>;
  settings: Settings;
  lastUniverse?: string;
  /** Ids deleted locally that the server may not know about yet. */
  tombstones: { kind: "characters" | "outfits" | "photos"; id: string }[];
}
