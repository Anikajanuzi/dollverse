import { existsSync } from "node:fs";
import { describe, expect, it } from "vitest";
import type { Outfit } from "@/core/types";
import { UNIVERSES, collection, wardrobeOf } from "@/universes/registry";
import { defaultItem, wear } from "@/wardrobe/rules";

describe("wardrobe contents", () => {
  const all = wardrobeOf(null);
  it("has a model, a picture and a collection for every piece", () => {
    for (const g of all) {
      expect(existsSync(`public/assets/garments/${g.id}.glb`), g.id).toBe(true);
      expect(existsSync(`public/assets/ui/${g.id}.webp`), g.id).toBe(true);
      expect(collection(g.collection), g.id).toBeTruthy();
      expect(g.zones.length, g.id).toBe(g.colors.length);
    }
    expect(new Set(all.map((g) => g.id)).size).toBe(all.length);
  });
  it("lets a hat, a clip, a scarf, a belt, a bracelet, a backpack, a bag and a prop be worn together", () => {
    let o: Outfit = {};
    for (const id of ["star-cap", "side-bow", "stripe-scarf", "studded-belt", "big-watch", "mini-backpack", "heart-bag", "bubble-tea"]) { const g = all.find((x) => x.id === id)!; o = wear(o, g, defaultItem(g)); }
    expect(Object.keys(o)).toHaveLength(8);
    expect(UNIVERSES.every((u) => wardrobeOf(u).length > 50)).toBe(true);
  });
});
