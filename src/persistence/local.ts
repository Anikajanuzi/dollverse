import { del, get, set } from "idb-keyval";
import type { SaveData } from "@/core/types";
import { revive } from "./save";

/** Saves are kept apart per account, so two people sharing a computer never mix. */
const key = (owner: string) => `dollverse:save:${owner}`;
export const GUEST = "guest";

export const local = {
  load: async (owner: string): Promise<SaveData> => revive(await get(key(owner))),
  save: (owner: string, data: SaveData) => set(key(owner), data),
  clear: (owner: string) => del(key(owner)),
};
