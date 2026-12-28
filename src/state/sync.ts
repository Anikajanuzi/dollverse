import { create } from "zustand";
import type { SaveData } from "@/core/types";
import { Cloud, supabase, type Session } from "@/persistence/cloud";
import { GUEST, local } from "@/persistence/local";
import { emptySave, merge } from "@/persistence/save";
import { useGame } from "./game";

interface Account { available: boolean; email: string | null; busy: boolean; note: string | null }
export const useAccount = create<Account>(() => ({ available: !!supabase, email: null, busy: false, note: null }));

let owner = GUEST, cloud: Cloud | null = null, latest: SaveData | null = null, timer: ReturnType<typeof setTimeout> | undefined, running: Promise<void> = Promise.resolve();

/** Writes to this device first, then to the account. Runs one at a time, newest wins. */
async function flush() {
  const data = latest; if (!data) return; latest = null;
  const game = useGame.getState(); game.setSaveState("saving");
  try { await local.save(owner, data); if (cloud) await cloud.push(data); if (!latest) useGame.getState().setSaveState("saved"); }
  catch (e) { console.warn("save", e); latest ??= data; useGame.getState().setSaveState("error"); clearTimeout(timer); timer = setTimeout(queue, 8000); }
}
const queue = () => { running = running.then(flush); return running; };
/** Anything still waiting is written now (before signing out or closing the tab). */
export const saveNow = () => { clearTimeout(timer); return queue(); };

let applied: SaveData | null = null;
async function adopt(session: Session | null) {
  const next = session?.user.id ?? GUEST;
  if (next === owner && useGame.getState().ready) return;
  await saveNow();
  owner = next; cloud = session && supabase ? new Cloud(supabase, next) : null;
  let data = await local.load(owner).catch(emptySave);
  if (cloud) {
    try {
      data = merge(await cloud.load(), data);
      const guest = await local.load(GUEST); // what was made before signing in comes along, once
      if (Object.keys(guest.characters).length) { data = merge(data, guest); await local.clear(GUEST); }
      latest = data;
    } catch (e) { console.warn("load", e); useAccount.setState({ note: "Your account could not be reached. You can keep playing; it will save here and try again." }); latest = data; }
  }
  applied = data;
  useAccount.setState({ email: session?.user.email ?? null });
  useGame.getState().hydrate(data);
  if (latest) void saveNow();
}

/** Starts autosave and follows sign-in. Returns a function that stops both. */
export function startSync() {
  const stop = useGame.subscribe((g, before) => {
    if (!g.ready || g.save === before.save || g.save === applied) return;
    latest = g.save; clearTimeout(timer); timer = setTimeout(queue, 350);
    if (g.saveState !== "saving") g.setSaveState("saving"); // never claim "saved" while something is waiting
  });
  const hide = () => { if (document.visibilityState === "hidden") void saveNow(); };
  document.addEventListener("visibilitychange", hide); addEventListener("pagehide", hide);
  let off = () => {};
  if (supabase) {
    const { data } = supabase.auth.onAuthStateChange((_e, s) => { setTimeout(() => void adopt(s), 0); });
    off = () => data.subscription.unsubscribe();
  } else void adopt(null);
  return () => { stop(); off(); document.removeEventListener("visibilitychange", hide); removeEventListener("pagehide", hide); };
}

export async function signIn(email: string, password: string, isNew: boolean) {
  if (!supabase) return;
  useAccount.setState({ busy: true, note: null });
  const r = isNew ? await supabase.auth.signUp({ email, password, options: { emailRedirectTo: location.origin } }) : await supabase.auth.signInWithPassword({ email, password });
  useAccount.setState({ busy: false, note: r.error ? r.error.message : isNew && !r.data.session ? "Almost there: open the link we sent to your email, then sign in." : null });
}
export async function signOut() { if (!supabase) return; await saveNow(); await supabase.auth.signOut(); }
