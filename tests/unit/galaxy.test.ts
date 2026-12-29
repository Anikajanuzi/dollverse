import { beforeEach, describe, expect, it } from "vitest";
import { emptySave } from "@/persistence/save";
import { useGame } from "@/state/game";
import { garment, universe, UPCOMING } from "@/universes/registry";
import { defaultItem, wear } from "@/wardrobe/rules";
import type { Outfit } from "@/core/types";

const g = () => useGame.getState(), galaxy = universe("galaxy");
beforeEach(() => { useGame.setState({ world: null, characterId: null }); g().hydrate(emptySave()); });

describe("Galaxy World", () => {
  it("is open", () => { expect(galaxy.id).toBe("galaxy"); expect(UPCOMING.map((u) => u.id)).not.toContain("galaxy"); });
  it("lets antennae, a comet tail, freckles and a jetpack be worn with a spacesuit", () => {
    let o: Outfit = {}; const ids = ["puffer-spacesuit", "moon-boots", "cadet-gloves", "bubble-helmet", "signal-antennae", "comet-tail", "star-freckles", "star-fangs", "jetpack", "gravity-belt", "comet-ear-climber"]; for (const id of ids) o = wear(o, garment(id)!, defaultItem(garment(id)!));
    expect(Object.values(o).map((x) => x!.id).sort()).toEqual([...ids].sort());
  });
  it("keeps its own dolls and leaves the other worlds alone", () => {
    g().enter("enchanted"); g().createDoll(0, "Ada"); const before = structuredClone(g().save.characters[g().characterId!].outfits.enchanted);
    g().enter("galaxy"); g().createDoll(0, "Astra"); expect(g().save.characters[g().characterId!].outfits.galaxy).toBeTruthy();
    g().enter("enchanted"); expect(g().save.characters[g().characterId!].name).toBe("Ada"); expect(g().save.characters[g().characterId!].outfits.enchanted).toEqual(before);
  });
  it("has something to tap in every room", () => { for (const r of galaxy.rooms) expect(r.things.length, r.id).toBeGreaterThanOrEqual(3); });
});
