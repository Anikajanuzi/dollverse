import { create } from "zustand";
import { DEFAULT_LOOK, mergeLook, type LookPatch } from "@/core/looks";
import type { Character, Outfit, Pattern, Pet, SaveData, Settings, Slot, WornItem } from "@/core/types";
import { garment, universe } from "@/universes/registry";
import { newPet, petDef } from "@/pets";
import { emptySave } from "@/persistence/save";
import { defaultItem, remove, wear } from "@/wardrobe/rules";
import { surprise } from "@/wardrobe/surprise";
import type { GarmentDef } from "@/wardrobe/types";

type Snapshot = { look: Character["look"]; outfit: Outfit };
export type Panel = "wardrobe" | "pets" | "creator" | "poses" | "rooms" | "outfits" | "gallery" | null;
export type SaveState = "idle" | "saving" | "saved" | "error";

interface Game {
  ready: boolean;
  save: SaveData;
  saveState: SaveState;
  /** null while choosing a world. */
  world: string | null;
  characterId: string | null;
  panel: Panel;
  /** Set for a moment when something opens, so the interface can celebrate it. */
  unlockedNow: string | null;
  past: Snapshot[];
  future: Snapshot[];

  hydrate: (s: SaveData) => void;
  setSaveState: (s: SaveState) => void;
  enter: (world: string) => void;
  leave: () => void;
  open: (p: Panel) => void;
  createDoll: (starter: number, name: string) => void;
  selectDoll: (id: string) => void;
  renameDoll: (name: string) => void;
  deleteDoll: (id: string) => void;
  editLook: (p: LookPatch, group?: string) => void;
  toggleItem: (id: string) => void;
  takeOff: (slot: Slot) => void;
  /** Dresses the doll in something new from these garments; a theme keeps the main piece within one collection. */
  surpriseMe: (pool: GarmentDef[], theme?: string | null) => void;
  /** Takes everything off. The pet stays. */
  startOver: () => void;
  toggleFavorite: (id: string) => void;
  /** Brings a pet along, or sends it home. */
  setPet: (id: string | null) => void;
  editPet: (p: Partial<Omit<Pet, "id" | "name">>, group?: string) => void;
  namePet: (name: string) => void;
  dye: (slot: Slot, zone: number, color: string) => void;
  setPattern: (slot: Slot, p: Pattern) => void;
  undo: () => void;
  redo: () => void;
  setPose: (id: string) => void;
  setExpression: (id: string) => void;
  setBackdrop: (id: string) => void;
  saveOutfit: (name: string, thumb?: string) => void;
  wearOutfit: (id: string) => void;
  deleteOutfit: (id: string) => void;
  addPhoto: (src: string, caption: string) => void;
  deletePhoto: (id: string) => void;
  setSettings: (p: Partial<Settings>) => void;
}

const uid = () => crypto.randomUUID();
let lastGroup = "", lastAt = 0;

export const useGame = create<Game>((set, get) => {
  const now = () => Date.now();
  const doll = () => { const g = get(); return g.characterId ? g.save.characters[g.characterId] : undefined; };
  const putDoll = (c: Character) => set((g) => ({ save: { ...g.save, characters: { ...g.save.characters, [c.id]: { ...c, updatedAt: now() } } } }));
  const progress = (p: Partial<SaveData["progress"][string]>) => set((g) => {
    if (!g.world) return {};
    const cur = g.save.progress[g.world] ?? { unlocked: [], updatedAt: 0 };
    return { save: { ...g.save, progress: { ...g.save.progress, [g.world]: { ...cur, ...p, updatedAt: now() } } } };
  });
  /** Applies a change that can be undone. Dragging a slider or colour counts as one step. */
  const change = (next: (s: Snapshot) => Snapshot, group = "") => {
    const c = doll(), { world } = get();
    if (!c || !world) return;
    const before: Snapshot = { look: c.look, outfit: c.outfits[world] ?? {} }, after = next(before);
    if (after === before) return;
    const joined = group !== "" && group === lastGroup && now() - lastAt < 900;
    lastGroup = group; lastAt = now();
    if (!joined) set((g) => ({ past: [...g.past.slice(-79), before], future: [] }));
    putDoll({ ...c, look: after.look, outfits: { ...c.outfits, [world]: after.outfit } });
  };
  const travel = (from: "past" | "future", to: "past" | "future") => {
    const g = get(), c = doll(), target = g[from].at(-1);
    if (!c || !g.world || !target) return;
    lastGroup = "";
    set({ [from]: g[from].slice(0, -1), [to]: [...g[to], { look: c.look, outfit: c.outfits[g.world] ?? {} }] } as Partial<Game>);
    putDoll({ ...c, look: target.look, outfits: { ...c.outfits, [g.world]: target.outfit } });
  };
  const unlock = (kind: "saveOutfit" | "takePhoto") => {
    const g = get(); if (!g.world) return;
    const n = Object.values(kind === "saveOutfit" ? g.save.outfits : g.save.photos).filter((x) => x.universe === g.world).length;
    const have = g.save.progress[g.world]?.unlocked ?? [];
    const got = universe(g.world).collections.filter((c) => c.unlock?.kind === kind && n >= c.unlock.count && !have.includes(c.id));
    if (got.length) { progress({ unlocked: [...have, ...got.map((c) => c.id)] }); set({ unlockedNow: got[0].name }); setTimeout(() => set({ unlockedNow: null }), 4200); }
  };
  const bury = (kind: "characters" | "outfits" | "photos", id: string) => set((g) => {
    const { [id]: _gone, ...rest } = g.save[kind];
    return { save: { ...g.save, [kind]: rest, tombstones: [...g.save.tombstones, { kind, id }] } };
  });
  const use = (id: string) => {
    const g = get(), c = g.save.characters[id]; if (!c || !g.world) return;
    set({ characterId: id, past: [], future: [] }); progress({ characterId: id });
    if (!c.outfits[g.world]) { // a doll visiting from another world is lent something to wear here
      const s = universe(g.world).starters[0]; putDoll({ ...c, outfits: { ...c.outfits, [g.world]: s.outfit } });
    }
  };

  return {
    ready: false, save: emptySave(), saveState: "idle", world: null, characterId: null, panel: null, unlockedNow: null, past: [], future: [],
    hydrate: (s) => set((g) => ({ save: s, ready: true, characterId: g.characterId && s.characters[g.characterId] ? g.characterId : g.world ? firstDoll(s, g.world) : null, past: [], future: [] })),
    setSaveState: (saveState) => set({ saveState }),
    enter: (world) => {
      set((g) => ({ world, panel: null, characterId: null, past: [], future: [], save: { ...g.save, lastUniverse: world } }));
      const id = firstDoll(get().save, world); if (id) use(id);
    },
    leave: () => set({ world: null, characterId: null, panel: null, past: [], future: [] }),
    open: (panel) => set((g) => ({ panel: g.panel === panel ? null : panel })),
    createDoll: (i, name) => {
      const { world } = get(); if (!world) return;
      const s = universe(world).starters[i], id = uid();
      putDoll({ id, name: name.trim().slice(0, 40) || s.name, homeUniverse: world, look: mergeLook(DEFAULT_LOOK, s.look), outfits: { [world]: s.outfit }, pose: s.pose, expression: s.expression, createdAt: now(), updatedAt: now() });
      use(id);
    },
    selectDoll: use,
    renameDoll: (name) => { const c = doll(); if (c && name.trim()) putDoll({ ...c, name: name.trim().slice(0, 40) }); },
    deleteDoll: (id) => { bury("characters", id); const g = get(); if (g.characterId === id) { set({ characterId: null, past: [], future: [] }); const n = g.world && firstDoll(get().save, g.world); if (n) use(n); } },
    editLook: (p, group = "") => change((s) => ({ ...s, look: mergeLook(s.look, p) }), group),
    toggleItem: (id) => {
      const d = garment(id), c = doll(), { world } = get(); if (!d || !c || !world) return;
      const on = c.outfits[world]?.[d.slot]?.id === id;
      change((s) => ({ ...s, outfit: on ? remove(s.outfit, d.slot) : wear(s.outfit, d, defaultItem(d)) }));
      if (!on) set((g) => ({ save: { ...g.save, settings: { ...g.save.settings, recent: [id, ...g.save.settings.recent.filter((r) => r !== id)].slice(0, 40), updatedAt: now() } } }));
    },
    surpriseMe: (pool, theme) => change((s) => ({ ...s, outfit: surprise(pool, s.outfit, theme) })),
    setPet: (id) => change((s) => {
      const { pet, ...rest } = s.outfit; if (!id) return pet ? { ...s, outfit: rest } : s;
      const d = petDef(id); if (!d) return s; // a new pet takes over the collar of the one before
      return { ...s, outfit: { ...rest, pet: { ...newPet(d, get().save.settings.petNames[id]), ...(pet ? { charm: pet.charm, charmColor: pet.charmColor } : {}) } } };
    }),
    editPet: (p, group = "") => change((s) => (s.outfit.pet ? { ...s, outfit: { ...s.outfit, pet: { ...s.outfit.pet, ...p } } } : s), group && `pet:${group}`),
    namePet: (name) => {
      const c = doll(), { world } = get(), pet = c && world ? c.outfits[world]?.pet : undefined; if (!pet) return; const n = name.slice(0, 24);
      change((s) => ({ ...s, outfit: { ...s.outfit, pet: { ...s.outfit.pet!, name: n } } }), "pet:name");
      set((g) => ({ save: { ...g.save, settings: { ...g.save.settings, petNames: { ...g.save.settings.petNames, [pet.id]: n.trim() }, updatedAt: now() } } }));
    },
    startOver: () => change((s) => (Object.keys(s.outfit).some((k) => k !== "pet") ? { ...s, outfit: s.outfit.pet ? { pet: s.outfit.pet } : {} } : s)),
    toggleFavorite: (id) => set((g) => { const f = g.save.settings.favorites; return { save: { ...g.save, settings: { ...g.save.settings, favorites: f.includes(id) ? f.filter((x) => x !== id) : [id, ...f], updatedAt: now() } } }; }),
    takeOff: (slot) => change((s) => (s.outfit[slot] ? { ...s, outfit: remove(s.outfit, slot) } : s)),
    dye: (slot, zone, color) => change((s) => edit(s, slot, (w) => ({ ...w, colors: w.colors.map((c, i) => (i === zone ? color : c)) })), `dye:${slot}:${zone}`),
    setPattern: (slot, pattern) => change((s) => edit(s, slot, (w) => ({ ...w, pattern }))),
    undo: () => travel("past", "future"),
    redo: () => travel("future", "past"),
    setPose: (pose) => { const c = doll(); if (c) putDoll({ ...c, pose }); },
    setExpression: (expression) => { const c = doll(); if (c) putDoll({ ...c, expression }); },
    setBackdrop: (backdrop) => progress({ backdrop }),
    saveOutfit: (name, thumb) => {
      const c = doll(), { world } = get(); if (!c || !world) return;
      const id = uid(); set((g) => ({ save: { ...g.save, outfits: { ...g.save.outfits, [id]: { id, name: name.trim().slice(0, 60) || "My outfit", universe: world, outfit: c.outfits[world] ?? {}, thumb, updatedAt: now() } } } }));
      unlock("saveOutfit");
    },
    wearOutfit: (id) => { const o = get().save.outfits[id]; if (o) change((s) => ({ ...s, outfit: s.outfit.pet && !o.outfit.pet ? { ...o.outfit, pet: s.outfit.pet } : o.outfit })); },
    deleteOutfit: (id) => bury("outfits", id),
    addPhoto: (src, caption) => {
      const { world } = get(), id = uid(); if (!world) return;
      set((g) => ({ save: { ...g.save, photos: { ...g.save.photos, [id]: { id, src, caption, universe: world, characterName: doll()?.name ?? "", updatedAt: now() } } } }));
      unlock("takePhoto");
    },
    deletePhoto: (id) => bury("photos", id),
    setSettings: (p) => set((g) => ({ save: { ...g.save, settings: { ...g.save.settings, ...p, updatedAt: now() } } })),
  };
});

function firstDoll(s: SaveData, world: string): string | null {
  const last = s.progress[world]?.characterId;
  if (last && s.characters[last]) return last;
  const all = Object.values(s.characters).sort((a, b) => a.createdAt - b.createdAt);
  return all.find((c) => c.homeUniverse === world)?.id ?? null;
}
function edit(s: Snapshot, slot: Slot, f: (w: WornItem) => WornItem): Snapshot { const w = s.outfit[slot]; return w ? { ...s, outfit: { ...s.outfit, [slot]: f(w) } } : s; }

export const useDoll = () => useGame((g) => (g.characterId ? g.save.characters[g.characterId] : undefined));
export const EMPTY: Outfit = {};
export const useOutfit = () => useGame((g) => (g.characterId && g.world ? g.save.characters[g.characterId]?.outfits[g.world] ?? EMPTY : EMPTY));
