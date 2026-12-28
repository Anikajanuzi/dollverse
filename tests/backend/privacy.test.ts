import { createClient, type SupabaseClient } from "@supabase/supabase-js";
import { execSync } from "node:child_process";
import { beforeAll, describe, expect, it } from "vitest";
import { DEFAULT_LOOK } from "@/core/looks";
import { Cloud } from "@/persistence/cloud";
import { emptySave } from "@/persistence/save";

const url = "http://localhost:8000", key = execSync("node tests/backend/gateway.mjs key").toString().trim();
const player = async () => { const db = createClient(url, key, { auth: { persistSession: false } }), r = await db.auth.signUp({ email: `p${crypto.randomUUID()}@example.com`, password: "sparkle-shoes-9" }); if (r.error) throw r.error; return { db, id: r.data.user!.id }; };
const tables = ["profiles", "characters", "saved_outfits", "universe_progress", "photos", "closet_uploads"];
const PIXEL = "data:image/jpeg;base64,/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////wgALCAABAAEBAREA/8QAFBABAAAAAAAAAAAAAAAAAAAAAP/aAAgBAQABPxA=";
const save = () => { const s = emptySave(); s.characters.a = { id: "a", name: "Ada", homeUniverse: "enchanted", look: DEFAULT_LOOK, outfits: {}, pose: "dollbox", expression: "sweet", createdAt: 1, updatedAt: 5000 }; s.outfits.o = { id: "o", name: "Ball", universe: "enchanted", outfit: {}, updatedAt: 5000 }; s.photos.p = { id: "p", universe: "enchanted", characterName: "Ada", caption: "hi", src: PIXEL, updatedAt: 5000 }; s.progress.enchanted = { unlocked: ["fairy-midnight"], updatedAt: 5000 }; s.settings.updatedAt = 5000; s.settings.muted = true; s.lastUniverse = "enchanted"; return s; };

let ann: { db: SupabaseClient; id: string }, bob: typeof ann, anon: SupabaseClient;
beforeAll(async () => { [ann, bob] = [await player(), await player()]; anon = createClient(url, key); await new Cloud(ann.db, ann.id).push(save()); });

describe("one player's things", () => {
  it("come back complete on another device", async () => {
    const s = await new Cloud(ann.db, ann.id).load();
    expect(s.characters.a.name).toBe("Ada"); expect(s.outfits.o.name).toBe("Ball"); expect(s.progress.enchanted.unlocked).toEqual(["fairy-midnight"]); expect(s.settings.muted).toBe(true); expect(s.lastUniverse).toBe("enchanted");
    expect(s.photos.p.src).toContain("token=");
  });
  for (const t of tables) it(`cannot be read from ${t} by anyone else`, async () => {
    expect((await bob.db.from(t).select("*")).data).toEqual([]); const a = await anon.from(t).select("*"); expect(a.data ?? []).toEqual([]); expect(a.error).not.toBeNull();
  });
  it("cannot be changed, deleted or forged by anyone else", async () => {
    await bob.db.from("characters").update({ name: "Mine" }).eq("user_id", ann.id); await bob.db.from("characters").delete().eq("user_id", ann.id);
    expect((await bob.db.from("characters").insert({ user_id: ann.id, id: "z", name: "z", home_universe: "x", data: {}, updated_at: new Date().toISOString() })).error).not.toBeNull();
    expect((await ann.db.from("characters").select("name")).data).toEqual([{ name: "Ada" }]);
  });
  it("include photographs nobody else can open, replace or drop into", async () => {
    const f = `${ann.id}/p.jpg`;
    expect((await ann.db.storage.from("photos").download(f)).error).toBeNull(); expect((await bob.db.storage.from("photos").download(f)).error).not.toBeNull(); expect((await anon.storage.from("photos").download(f)).error).not.toBeNull();
    expect((await bob.db.storage.from("photos").createSignedUrl(f, 60)).error).not.toBeNull(); expect((await bob.db.storage.from("photos").upload(`${ann.id}/x.jpg`, new Blob(["x"]), { contentType: "image/jpeg" })).error).not.toBeNull();
    await bob.db.storage.from("photos").remove([f]); expect((await ann.db.storage.from("photos").download(f)).error).toBeNull(); expect((await fetch(`${url}/storage/v1/object/public/photos/${f}`)).ok).toBe(false);
  });
});
describe("syncing", () => {
  it("does not let an old device overwrite a newer edit", async () => {
    const s = save(); s.characters.a = { ...s.characters.a, name: "New", updatedAt: 9000 }; await new Cloud(ann.db, ann.id).push(s); await new Cloud(ann.db, ann.id).push(save());
    expect((await new Cloud(ann.db, ann.id).load()).characters.a.name).toBe("New");
  });
  it("deletes for good, photo file included", async () => {
    const c = new Cloud(ann.db, ann.id), s = await c.load(); delete s.photos.p; s.tombstones.push({ kind: "photos", id: "p" }); await c.push(s);
    const again = await new Cloud(ann.db, ann.id).load(); expect(again.photos.p).toBeUndefined(); expect(again.tombstones).toContainEqual({ kind: "photos", id: "p" }); expect((await ann.db.storage.from("photos").download(`${ann.id}/p.jpg`)).error).not.toBeNull();
  });
  it("removes everything when the account is removed", () => {
    const q = (sql: string) => execSync(`docker exec dv-db psql -U postgres -tAc "${sql}"`).toString().trim();
    q(`delete from auth.users where id = '${ann.id}'`); expect(q(`select count(*) from public.characters where user_id = '${ann.id}'`)).toBe("0");
  });
});
