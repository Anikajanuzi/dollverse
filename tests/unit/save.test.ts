import { describe, expect, it } from "vitest";
import type { Character } from "@/core/types";
import { DEFAULT_LOOK } from "@/core/looks";
import { emptySave, merge, revive } from "@/persistence/save";

const doll = (id: string, updatedAt: number, outfits: Character["outfits"] = {}): Character => ({ id, name: id + updatedAt, homeUniverse: "enchanted", look: DEFAULT_LOOK, outfits, pose: "dollbox", expression: "sweet", createdAt: 1, updatedAt });

describe("merging saves", () => {
  it("keeps dolls from both devices and prefers the newer edit", () => {
    const a = { ...emptySave(), characters: { x: doll("x", 5), y: doll("y", 1) } }, b = { ...emptySave(), characters: { x: doll("x", 9), z: doll("z", 2) } };
    const m = merge(a, b);
    expect(Object.keys(m.characters).sort()).toEqual(["x", "y", "z"]); expect(m.characters.x.name).toBe("x9");
  });
  it("keeps outfits per world when each device visited a different one", () => {
    const o = (id: string) => ({ top: { id, colors: [], pattern: "plain" as const } });
    const m = merge({ ...emptySave(), characters: { x: doll("x", 5, { enchanted: o("a") }) } }, { ...emptySave(), characters: { x: doll("x", 9, { district: o("b") }) } });
    expect(m.characters.x.outfits).toEqual({ enchanted: o("a"), district: o("b") });
  });
  it("does not bring back something deleted elsewhere", () => {
    const m = merge({ ...emptySave(), characters: { x: doll("x", 50) } }, { ...emptySave(), tombstones: [{ kind: "characters", id: "x" }] });
    expect(m.characters.x).toBeUndefined();
  });
  it("never loses an unlocked collection", () => {
    const p = (unlocked: string[], updatedAt: number) => ({ ...emptySave(), progress: { enchanted: { unlocked, updatedAt } } });
    expect(merge(p(["fairy"], 1), p([], 9)).progress.enchanted.unlocked).toEqual(["fairy"]);
  });
  it("survives old or broken data", () => { expect(revive(null)).toEqual(emptySave()); expect(revive({ settings: { muted: true } }).settings.sfx).toBe(0.7); });
});
