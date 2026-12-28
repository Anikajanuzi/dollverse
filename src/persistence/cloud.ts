import { createClient, type Session, type SupabaseClient } from "@supabase/supabase-js";
import type { Character, Photo, SaveData, SavedOutfit, Settings, UniverseProgress } from "@/core/types";
import { emptySave } from "./save";

const url = process.env.NEXT_PUBLIC_SUPABASE_URL, key = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY;
/** null when the game runs without a Supabase project: guest saving still works. */
export const supabase: SupabaseClient | null = url && key ? createClient(url, key) : null;
export type { Session };

const BUCKET = "photos";
const ms = (t: string) => new Date(t).getTime(), iso = (t: number) => new Date(t || 1).toISOString();
function ok<T>(r: { data: T; error: { message: string } | null }): NonNullable<T> { if (r.error) throw new Error(r.error.message); return (r.data ?? []) as NonNullable<T>; }

/** What has already reached the server, so each autosave only sends what changed. */
export class Cloud {
  private sent = new Map<string, number>();
  constructor(private db: SupabaseClient, readonly userId: string) {}

  async load(): Promise<SaveData> {
    const [ch, of, ph, pr, me] = await Promise.all([
      this.db.from("characters").select("id,data,updated_at,deleted_at"), this.db.from("saved_outfits").select("id,data,updated_at,deleted_at"),
      this.db.from("photos").select("id,universe,character_name,caption,path,updated_at,deleted_at"), this.db.from("universe_progress").select("universe,data,updated_at"),
      this.db.from("profiles").select("settings,last_universe").maybeSingle(),
    ]);
    const s = emptySave();
    const rows = <T extends { updatedAt: number }>(kind: "characters" | "outfits", list: { id: string; data: T; updated_at: string; deleted_at: string | null }[], into: Record<string, T>) => {
      for (const r of list) { if (r.deleted_at) s.tombstones.push({ kind, id: r.id }); else { into[r.id] = { ...r.data, id: r.id, updatedAt: ms(r.updated_at) }; } this.sent.set(`${kind}:${r.id}`, r.deleted_at ? Infinity : ms(r.updated_at)); }
    };
    rows<Character>("characters", ok(ch) as never, s.characters); rows<SavedOutfit>("outfits", ok(of) as never, s.outfits);
    const photos = ok(ph), live = photos.filter((p) => !p.deleted_at);
    const signed = live.length ? ok(await this.db.storage.from(BUCKET).createSignedUrls(live.map((p) => p.path), 60 * 60 * 24)) : [];
    const src = new Map(signed.map((q) => [q.path, q.signedUrl]));
    for (const p of photos) {
      this.sent.set(`photos:${p.id}`, p.deleted_at ? Infinity : ms(p.updated_at));
      if (p.deleted_at) s.tombstones.push({ kind: "photos", id: p.id });
      else s.photos[p.id] = { id: p.id, universe: p.universe, characterName: p.character_name, caption: p.caption, src: src.get(p.path) ?? "", updatedAt: ms(p.updated_at) } satisfies Photo;
    }
    for (const r of ok(pr)) { s.progress[r.universe] = { ...(r.data as UniverseProgress), updatedAt: ms(r.updated_at) }; this.sent.set(`progress:${r.universe}`, ms(r.updated_at)); }
    const p = me.error ? ok(me) : me.data as { settings: Settings | null; last_universe: string | null } | null;
    if (p?.settings) { s.settings = { ...s.settings, ...p.settings }; this.sent.set("profile", s.settings.updatedAt); }
    if (p?.last_universe) s.lastUniverse = p.last_universe;
    return s;
  }

  async push(s: SaveData): Promise<void> {
    const user_id = this.userId;
    const fresh = <T extends { updatedAt: number }>(kind: string, all: Record<string, T>) => Object.entries(all).filter(([id, v]) => (this.sent.get(`${kind}:${id}`) ?? -1) < v.updatedAt);
    const chars = fresh("characters", s.characters), fits = fresh("outfits", s.outfits), prog = fresh("progress", s.progress), pics = fresh("photos", s.photos);
    const put = async (table: string, conflict: string, rows: object[]) => { if (rows.length) ok(await this.db.from(table).upsert(rows, { onConflict: conflict })); };
    await put("characters", "user_id,id", chars.map(([id, c]) => ({ user_id, id, name: c.name, home_universe: c.homeUniverse, data: c, updated_at: iso(c.updatedAt) })));
    await put("saved_outfits", "user_id,id", fits.map(([id, o]) => ({ user_id, id, universe: o.universe, name: o.name, data: o, updated_at: iso(o.updatedAt) })));
    await put("universe_progress", "user_id,universe", prog.map(([universe, data]) => ({ user_id, universe, data, updated_at: iso(data.updatedAt) })));
    for (const [id, p] of pics) {
      const path = `${user_id}/${id}.jpg`;
      if (p.src.startsWith("data:")) ok(await this.db.storage.from(BUCKET).upload(path, await (await fetch(p.src)).blob(), { upsert: true, contentType: "image/jpeg" }));
      await put("photos", "user_id,id", [{ user_id, id, universe: p.universe, character_name: p.characterName, caption: p.caption, path, updated_at: iso(p.updatedAt) }]);
    }
    for (const [k, list] of [["characters", chars], ["outfits", fits], ["progress", prog], ["photos", pics]] as const) for (const [id, v] of list) this.sent.set(`${k}:${id}`, v.updatedAt);
    for (const t of s.tombstones) {
      const k = `${t.kind}:${t.id}`, known = this.sent.get(k);
      if (known === undefined || known === Infinity) continue;
      if (t.kind === "photos") ok(await this.db.storage.from(BUCKET).remove([`${user_id}/${t.id}.jpg`]));
      ok(await this.db.from(t.kind === "outfits" ? "saved_outfits" : t.kind).update({ deleted_at: new Date().toISOString() }).eq("id", t.id).eq("user_id", user_id));
      this.sent.set(k, Infinity);
    }
    const stamp = `${s.settings.updatedAt}:${s.lastUniverse}`;
    if (this.profile !== stamp) { await put("profiles", "user_id", [{ user_id, settings: s.settings, last_universe: s.lastUniverse ?? null }]); this.profile = stamp; }
  }
  private profile = "";
}
