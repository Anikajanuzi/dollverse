import { beforeEach, describe, expect, it } from "vitest";
import { emptySave } from "@/persistence/save";
import { useGame } from "@/state/game";
import { garment, universe, UPCOMING } from "@/universes/registry";
import { defaultItem, wear } from "@/wardrobe/rules";
import type { Outfit } from "@/core/types";

const g = () => useGame.getState(), monster = universe("monster");
beforeEach(() => { useGame.setState({ world: null, characterId: null }); g().hydrate(emptySave()); });

describe("Monster Academy", () => {
  it("is open", () => { expect(monster.id).toBe("monster"); expect(UPCOMING.map((u) => u.id)).not.toContain("monster"); });
  it("lets horns, a tail, fangs and stitches be worn with a whole outfit", () => {
    let o: Outfit = {}; const ids = ["vampire-prep-dress", "fang-choker", "bat-bow", "imp-horns", "heart-tail", "little-fangs", "cheek-stitches", "umbra-wings"]; for (const id of ids) o = wear(o, garment(id)!, defaultItem(garment(id)!));
    expect(Object.values(o).map((x) => x!.id).sort()).toEqual([...ids].sort());
  });
  it("keeps its own dolls and leaves the other worlds alone", () => {
    g().enter("enchanted"); g().createDoll(0, "Ada"); const before = structuredClone(g().save.characters[g().characterId!].outfits.enchanted);
    g().enter("monster"); g().createDoll(0, "Vesper"); expect(g().save.characters[g().characterId!].outfits.monster).toBeTruthy();
    g().enter("enchanted"); expect(g().save.characters[g().characterId!].name).toBe("Ada"); expect(g().save.characters[g().characterId!].outfits.enchanted).toEqual(before);
  });
  it("has something to tap in every room", () => { for (const r of monster.rooms) expect(r.things.length, r.id).toBeGreaterThanOrEqual(3); });
});
