import { beforeEach, describe, expect, it } from "vitest";
import { emptySave } from "@/persistence/save";
import { useGame } from "@/state/game";
import { garment, universe, UPCOMING } from "@/universes/registry";
import { defaultItem, wear } from "@/wardrobe/rules";
import type { Outfit } from "@/core/types";

const g = () => useGame.getState(), ocean = universe("ocean");
beforeEach(() => { useGame.setState({ world: null, characterId: null }); g().hydrate(emptySave()); });

describe("Ocean Kingdom", () => {
  it("is open", () => { expect(ocean.id).toBe("ocean"); expect(UPCOMING.map((u) => u.id)).not.toContain("ocean"); });
  it("lets a tail, fin ears, a sail fin and freckles be worn with a whole outfit", () => {
    let o: Outfit = {}; const ids = ["pearl-lattice-corset", "moonscale-tail", "fin-ears", "sail-fin", "starfish-freckles", "pearl-rope", "queen-conch-crown", "coral-sceptre"]; for (const id of ids) o = wear(o, garment(id)!, defaultItem(garment(id)!));
    expect(Object.values(o).map((x) => x!.id).sort()).toEqual([...ids].sort());
  });
  it("covers her legs and shoes with every tail", () => {
    for (const x of ocean.garments.filter((y) => y.collection === "sea-folk" && y.slot === "bottom")) expect(x.needs, x.id).toBeTruthy();
  });
  it("keeps its own dolls and leaves the other worlds alone", () => {
    g().enter("enchanted"); g().createDoll(0, "Ada"); const before = structuredClone(g().save.characters[g().characterId!].outfits.enchanted);
    g().enter("ocean"); g().createDoll(0, "Nerida"); expect(g().save.characters[g().characterId!].outfits.ocean).toBeTruthy();
    g().enter("enchanted"); expect(g().save.characters[g().characterId!].name).toBe("Ada"); expect(g().save.characters[g().characterId!].outfits.enchanted).toEqual(before);
  });
  it("has something to tap in every room", () => { for (const r of ocean.rooms) expect(r.things.length, r.id).toBeGreaterThanOrEqual(3); });
});
