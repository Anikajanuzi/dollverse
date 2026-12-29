import { beforeEach, describe, expect, it } from "vitest";
import { existsSync } from "node:fs";
import { emptySave } from "@/persistence/save";
import type { Outfit } from "@/core/types";
import { useGame } from "@/state/game";
import { collection, garment, UNIVERSES, wardrobeOf } from "@/universes/registry";
import { placeOf } from "@/universes/types";
import { everywhereGarments } from "@/wardrobe/everywhere";
import { defaultItem, wear } from "@/wardrobe/rules";
import { POSES, EXPRESSIONS } from "@/engine/poses";

const g = () => useGame.getState();
const worn = () => g().save.characters[g().characterId!].outfits[g().world!];
beforeEach(() => { useGame.setState({ world: null, characterId: null }); g().hydrate(emptySave()); g().enter("enchanted"); g().createDoll(0, "Ada"); });

describe("dressing", () => {
  it("wears, swaps and removes, with undo and redo", () => {
    g().toggleItem("lace-corset"); expect(worn().dress).toBeUndefined(); expect(worn().top?.id).toBe("lace-corset");
    g().toggleItem("starfall-skirt"); g().toggleItem("starfall-skirt"); expect(worn().bottom).toBeUndefined();
    g().undo(); expect(worn().bottom?.id).toBe("starfall-skirt");
    g().undo(); g().undo(); expect(worn().dress?.id).toBe("rosewood-gown");
    g().redo(); expect(worn().top?.id).toBe("lace-corset");
    g().toggleItem("moonrise-ballgown"); expect(g().future).toHaveLength(0);
  });
  it("treats one drag through the colour picker as a single step", () => {
    const n = g().past.length; for (const c of ["#111111", "#222222", "#333333"]) g().dye("dress", 0, c);
    expect(g().past).toHaveLength(n + 1); g().undo(); expect(worn().dress?.colors[0]).toBe("#d9688f");
  });
  it("lets a pinafore keep the top beneath it", () => {
    g().enter("district"); g().createDoll(0, "Bee"); g().toggleItem("pinafore-dress"); expect(worn().top?.id).toBe("baby-tee"); expect(worn().bottom).toBeUndefined();
  });
});

describe("worlds", () => {
  it("never touches another world's progress", () => {
    g().toggleItem("moonrise-ballgown"); const before = structuredClone(worn()), ada = g().characterId!;
    g().enter("district"); g().createDoll(1, "Bee"); g().selectDoll(ada); g().toggleItem("cargo-pants"); g().leave(); g().enter("enchanted");
    expect(g().characterId).toBe(ada); expect(worn()).toEqual(before);
  });
  it("opens a collection when its condition is met", () => { expect(g().save.progress.enchanted.unlocked).toEqual([]); g().addPhoto("data:,", ""); expect(g().save.progress.enchanted.unlocked).toEqual(["fairy-midnight"]); });
});

describe("every universe is complete", () => {
  for (const u of UNIVERSES) it(u.name, () => {
    for (const d of u.garments) { expect(existsSync(`public/assets/garments/${d.id}.glb`), d.id).toBe(true); expect(d.colors.length, d.id).toBe(d.zones.length); expect(u.collections.some((c) => c.id === d.collection), d.id).toBe(true); }
    for (const h of u.hairStyles) expect(existsSync(`public/assets/hair/${h}.glb`), h).toBe(true);
    for (const p of u.poses) expect(POSES[p], p).toBeDefined();
    const locked = new Set(u.collections.filter((c) => c.unlock).map((c) => c.id));
    for (const s of u.starters) { expect(EXPRESSIONS[s.expression]).toBeDefined(); for (const w of Object.values(s.outfit)) { const d = u.garments.find((x) => x.id === w!.id); expect(d, w!.id).toBeDefined(); expect(locked.has(d!.collection), w!.id).toBe(false); } }
    const lights = u.rooms.flatMap((r) => r.backdrops.map((b) => b.id)); expect(new Set(lights).size).toBe(lights.length);
    expect(new Set(u.rooms.map((r) => r.id)).size).toBe(u.rooms.length);
    for (const r of u.rooms) {
      for (const f of [r.set.file, ...new Set(r.things.map((q) => `${q.from ?? r.set.file}-things`))]) expect(existsSync(`public/assets/sets/${f}.glb`), f).toBe(true);
      for (const b of r.backdrops) expect(placeOf(u, b.id)).toEqual({ room: r, backdrop: b });
      expect(existsSync(`public/assets/ui/mood-${u.id}-${r.backdrops[0].id}.webp`), r.id).toBe(true);
    }
    expect(placeOf(u, "a room that was taken away").room).toBe(u.rooms[0]);
  });
});

describe("glasses and piercings", () => {
  it("hang in every world and are worn together", () => {
    const all = everywhereGarments, slots = new Set(all.map((g) => g.slot));
    for (const u of UNIVERSES) for (const g of all) expect(wardrobeOf(u)).toContain(g);
    let o: Outfit = {}; for (const s of slots) { const g = all.find((x) => x.slot === s)!; o = wear(o, g, defaultItem(g)); }
    expect(Object.keys(o)).toHaveLength(slots.size);
    for (const g of all) { expect(garment(g.id)).toBe(g); expect(collection(g.collection)).toBeTruthy(); expect(existsSync(`public/assets/garments/${g.id}.glb`) && existsSync(`public/assets/ui/${g.id}.webp`)).toBe(true); }
  });
});
