import type { Pet } from "@/core/types";
import data from "./pets.json";

export type PetFamily = "cats" | "dogs" | "small" | "woodland" | "birds" | "ponies" | "magical";
export interface PetDef {
  id: string; name: string; family: PetFamily;
  /** The name it answers to until the player picks another. */
  called: string;
  /** What each dyeable part is called, with its natural colour. */
  zones: string[]; colors: string[];
  about: string;
}
/** Every companion. To add one, model it in pipeline/pets.py and describe it in pets.json. */
export const PETS = data as PetDef[];
export const FAMILIES: { id: PetFamily; name: string }[] = [{ id: "cats", name: "Cats" }, { id: "dogs", name: "Dogs" }, { id: "small", name: "Little ones" }, { id: "woodland", name: "Woodland" }, { id: "birds", name: "Birds" }, { id: "ponies", name: "Ponies" }, { id: "magical", name: "Magical" }];
export const CHARMS: { id: string; name: string; color: string }[] = [
  { id: "bell-collar", name: "Bell collar", color: "#ff5fa8" }, { id: "ribbon-bow", name: "Ribbon bow", color: "#8a6ae0" }, { id: "pearl-strand", name: "Pearls and a heart", color: "#ff5f9e" }, { id: "bandana", name: "Dotty bandana", color: "#e0486a" },
  { id: "daisy-chain", name: "Daisy chain", color: "#ffffff" }, { id: "bow-tie", name: "Bow tie", color: "#4a8ae0" }, { id: "tiny-crown", name: "Tiny crown", color: "#ff6fae" }, { id: "head-bow", name: "Hair bow", color: "#ff8fc8" },
];
const byId = new Map(PETS.map((p) => [p.id, p]));
export const petDef = (id: string) => byId.get(id);
export const newPet = (d: PetDef, name?: string): Pet => ({ id: d.id, name: name || d.called, colors: [...d.colors], charm: null, charmColor: "#ff5fa8" });
