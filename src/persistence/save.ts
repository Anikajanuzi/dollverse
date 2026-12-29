import type { SaveData } from "@/core/types";

export const emptySave = (): SaveData => ({
  characters: {}, outfits: {}, photos: {}, progress: {}, tombstones: [],
  settings: { music: 0.5, sfx: 0.7, muted: false, quality: "auto", favorites: [], recent: [], petsMove: true, petNames: {}, updatedAt: 0 },
});

type Stamped = { updatedAt: number };
function newest<T extends Stamped>(a: Record<string, T>, b: Record<string, T>): Record<string, T> {
  const out = { ...a };
  for (const [id, v] of Object.entries(b)) if (!out[id] || v.updatedAt > out[id].updatedAt) out[id] = v;
  return out;
}

/** Joins two copies of someone's progress. Each doll, outfit, photo and world is compared
 *  on its own, the newer edit wins, and nothing is dropped unless it was deleted. */
export function merge(a: SaveData, b: SaveData): SaveData {
  const dead = new Map([...a.tombstones, ...b.tombstones].map((t) => [`${t.kind}:${t.id}`, t]));
  const alive = <T,>(kind: "characters" | "outfits" | "photos", all: Record<string, T>) => Object.fromEntries(Object.entries(all).filter(([id]) => !dead.has(`${kind}:${id}`)));
  const progress = newest(a.progress, b.progress);
  for (const id of Object.keys(progress)) { // an unlocked collection stays unlocked
    const both = new Set([...(a.progress[id]?.unlocked ?? []), ...(b.progress[id]?.unlocked ?? [])]);
    progress[id] = { ...progress[id], unlocked: [...both].sort() };
  }
  return {
    characters: alive("characters", mergeCharacters(a, b)), outfits: alive("outfits", newest(a.outfits, b.outfits)), photos: alive("photos", newest(a.photos, b.photos)),
    progress, settings: b.settings.updatedAt > a.settings.updatedAt ? b.settings : a.settings,
    lastUniverse: a.lastUniverse ?? b.lastUniverse, tombstones: [...dead.values()],
  };
}

/** A doll edited on two devices keeps what she wore in each world, even if only one copy knows it. */
function mergeCharacters(a: SaveData, b: SaveData) {
  const out = newest(a.characters, b.characters);
  for (const id of Object.keys(out)) {
    const other = out[id] === a.characters[id] ? b.characters[id] : a.characters[id];
    if (other) out[id] = { ...out[id], outfits: { ...other.outfits, ...out[id].outfits } };
  }
  return out;
}

/** Accepts anything that was stored before and fills in what is missing. */
export function revive(raw: unknown): SaveData {
  const e = emptySave();
  if (!raw || typeof raw !== "object") return e;
  const r = raw as Partial<SaveData>;
  return { ...e, ...r, settings: { ...e.settings, ...r.settings }, tombstones: r.tombstones ?? [] };
}
