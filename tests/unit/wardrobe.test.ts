import { beforeEach, describe, expect, it } from "vitest";
import { existsSync } from "node:fs";
import { wornItems, type Outfit } from "@/core/types";
import { emptySave, merge, revive } from "@/persistence/save";
import { CHARMS, newPet, petDef, PETS } from "@/pets";
import { useGame } from "@/state/game";
import { COLLECTIONS, garment, UNIVERSES, wardrobeOf } from "@/universes/registry";
import { describe as card, search } from "@/wardrobe/catalogue";
import { defaultItem, wear } from "@/wardrobe/rules";
import { storyCollections, storyGarments } from "@/wardrobe/stories";
import { surprise } from "@/wardrobe/surprise";

const g = () => useGame.getState(), worn = () => g().save.characters[g().characterId!].outfits[g().world!];
beforeEach(() => { useGame.setState({ world: null, characterId: null }); g().hydrate(emptySave()); g().enter("enchanted"); g().createDoll(0, "Ada"); });

describe("the story collections", () => {
  it("are twenty, each with at least ten finished pieces", () => {
    expect(storyCollections).toHaveLength(20);
    for (const c of storyCollections) expect(storyGarments.filter((x) => x.collection === c.id).length, c.id).toBeGreaterThanOrEqual(10);
  });
  it("have a model, a picture and a dye for every part", () => {
    for (const d of storyGarments) { expect(existsSync(`public/assets/garments/${d.id}.glb`), d.id).toBe(true); expect(existsSync(`public/assets/ui/${d.id}.webp`), d.id).toBe(true); expect(d.colors.length, d.id).toBe(d.zones.length); }
  });
  it("never share an id or a name with another piece", () => {
    const all = [...new Set([...UNIVERSES.flatMap((u) => u.garments), ...storyGarments])]; expect(new Set(all.map((d) => d.id)).size).toBe(all.length);
    const names = storyGarments.map((d) => d.name); expect(new Set(names).size).toBe(names.length); expect(new Set(COLLECTIONS.map((c) => c.id)).size).toBe(COLLECTIONS.length);
  });
  it("hang in every world", () => { for (const u of UNIVERSES) expect(wardrobeOf(u)).toEqual(expect.arrayContaining(storyGarments)); });
});

describe("finding things", () => {
  const all = [...new Set(wardrobeOf(null))].map((d) => card(d, COLLECTIONS.find((c) => c.id === d.collection)?.name));
  it("by word, whatever the case, accents or plural", () => {
    const boots = search(all, { text: "BOOTS" }); expect(boots.length).toBeGreaterThan(3); expect(search(all, { text: "boot" }).length).toBeGreaterThanOrEqual(boots.length);
    expect(search(all, { text: "under the sea" }).every((e) => e.def.collection === "under-the-sea")).toBe(true); expect(search(all, { text: "zzzz" })).toEqual([]);
  });
  it("by collection, drawer, colour and list together", () => {
    const r = search(all, { collection: "prom-night", category: "dresses" }); expect(r.length).toBeGreaterThan(0); expect(r.every((e) => e.def.collection === "prom-night" && e.def.category === "dresses")).toBe(true);
    for (const e of search(all, { family: "blue" })) expect(e.families.has("blue")).toBe(true);
    expect(search(all, { only: new Set(["coral-reef-gown"]) }).map((e) => e.def.id)).toEqual(["coral-reef-gown"]);
  });
});

describe("the surprise outfit", () => {
  it("is always complete, wearable and keeps the pet", () => {
    let seed = 7; const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647; const pool = wardrobeOf(UNIVERSES[0]), pet = newPet(PETS[0]);
    for (let i = 0; i < 300; i++) {
      const o = surprise(pool, { pet }, null, random); expect(o.pet).toEqual(pet); expect(!!o.dress || (!!o.top && !!o.bottom), JSON.stringify(o)).toBe(true);
      let again: Outfit = {}; for (const [slot, x] of wornItems(o)) { expect(garment(x.id)?.slot).toBe(slot); again = wear(again, garment(x.id)!, defaultItem(garment(x.id)!)); }
      expect(wornItems(again).length).toBe(wornItems(o).length); // nothing chosen pushes something else off
    }
  });
});

describe("pets", () => {
  it("are at least twenty-five, all drawn, with something to wear", () => {
    expect(PETS.length).toBeGreaterThanOrEqual(25); expect(new Set(PETS.map((p) => p.id)).size).toBe(PETS.length);
    for (const p of PETS) { expect(existsSync(`public/assets/pets/${p.id}.glb`) && existsSync(`public/assets/ui/pet-${p.id}.webp`), p.id).toBe(true); expect(p.colors.length, p.id).toBe(p.zones.length); }
    for (const c of CHARMS) expect(existsSync(`public/assets/pets/charm-${c.id}.glb`) && existsSync(`public/assets/ui/charm-${c.id}.webp`), c.id).toBe(true);
  });
  it("are named, dressed, saved with the outfit and brought back by it", () => {
    g().setPet("unicorn"); g().namePet("Comet"); g().editPet({ charm: "tiny-crown", charmColor: "#4a8ae0" }); g().saveOutfit("Parade"); const saved = structuredClone(worn().pet);
    expect(saved).toMatchObject({ id: "unicorn", name: "Comet", charm: "tiny-crown" }); g().setPet(null); expect(worn().pet).toBeUndefined();
    g().wearOutfit(Object.keys(g().save.outfits)[0]); expect(worn().pet).toEqual(saved);
    expect(petDef("unicorn")!.colors).toEqual(newPet(petDef("unicorn")!).colors);
  });
  it("stay when clothes change, and survive a reload", () => {
    g().setPet("black-cat"); g().toggleItem("moonrise-ballgown"); expect(worn().pet?.id).toBe("black-cat");
    const back = revive(JSON.parse(JSON.stringify(g().save))); expect(back.characters[g().characterId!].outfits.enchanted?.pet?.id).toBe("black-cat"); expect(merge(emptySave(), back).characters).toEqual(back.characters);
  });
});

describe("hearts, lately worn and starting over", () => {
  it("remembers them", () => {
    g().toggleFavorite("coral-reef-gown"); expect(g().save.settings.favorites).toContain("coral-reef-gown"); g().toggleFavorite("coral-reef-gown"); expect(g().save.settings.favorites).not.toContain("coral-reef-gown");
    g().toggleItem("coral-reef-gown"); g().toggleItem("seashell-crown"); expect(g().save.settings.recent.slice(0, 2)).toEqual(["seashell-crown", "coral-reef-gown"]);
  });
  it("undresses in one step that can be undone", () => { g().toggleItem("seashell-crown"); const before = structuredClone(worn()); g().startOver(); expect(wornItems(worn())).toHaveLength(0); g().undo(); expect(worn()).toEqual(before); });
});

describe("a save from before the expansion", () => {
  it("opens with every outfit as it was", () => {
    const o = { dress: { id: "rosewood-gown", colors: ["#d9688f", "#ffffff"], pattern: "plain" } }, old = JSON.parse(JSON.stringify(emptySave()));
    for (const k of ["favorites", "recent", "petsMove", "petNames"]) delete old.settings[k];
    old.characters.x = { ...g().save.characters[g().characterId!], id: "x", outfits: { enchanted: o } }; old.outfits.y = { id: "y", name: "Old", universe: "enchanted", outfit: o, updatedAt: 1 };
    const s = revive(old); expect(s.characters.x.outfits.enchanted).toEqual(o); expect(s.outfits.y.outfit).toEqual(o); expect(s.settings).toEqual(emptySave().settings);
  });
});
