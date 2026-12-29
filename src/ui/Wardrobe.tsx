"use client";
import { useMemo, useState } from "react";
import { sound } from "@/audio/sound";
import { wornItems, type Pattern } from "@/core/types";
import { useGame, useOutfit } from "@/state/game";
import { collection, garment, homeOf, wardrobeOf } from "@/universes/registry";
import type { Universe } from "@/universes/types";
import type { DirectorRef } from "@/view/World";
import { describe, FAMILIES, search, type Family } from "@/wardrobe/catalogue";
import { CATEGORIES, type Category } from "@/wardrobe/types";
import { art, Gloss, Round, Swatches, Tabs } from "./bits";
import { Icon } from "./icons";

const DYES = ["#ffffff", "#fff0d8", "#f7c6dc", "#ff7ab8", "#d8486a", "#8a1f3a", "#ff9a6b", "#f0cf78", "#8fd08a", "#2f9d86", "#9ce8ff", "#3b7fd6", "#26306e", "#b8a0f0", "#6b4bb0", "#2a1a24"];
const PATTERNS: { id: Pattern; name: string }[] = [
  { id: "plain", name: "Plain" }, { id: "plaid", name: "Plaid" }, { id: "stripes", name: "Stripes" }, { id: "dots", name: "Dots" }, { id: "hearts", name: "Hearts" }, { id: "stars", name: "Stars" },
  { id: "floral", name: "Floral" }, { id: "sparkle", name: "Glitter" }, { id: "iridescent", name: "Pearl" }, { id: "galaxy", name: "Galaxy" },
];
type Drawer = Category | "all";
const TITLE: Record<Drawer, string> = { all: "Everything", dresses: "Dresses", tops: "Tops", bottoms: "Bottoms", outerwear: "Outerwear", shoes: "Shoes", jewelry: "Jewelry", bags: "Bags", accessories: "Accessories", glasses: "Glasses", piercings: "Piercings", fantasy: "Magic", creature: "Creature" };
const DRAWERS: Drawer[] = ["all", ...CATEGORIES];
const PAGE = 48;

export function Wardrobe({ world, director }: { world: Universe; director: DirectorRef }) {
  const outfit = useOutfit(), progress = useGame((g) => g.save.progress), loved = useGame((g) => g.save.settings.favorites), recent = useGame((g) => g.save.settings.recent);
  const { toggleItem, takeOff, dye, setPattern, surpriseMe, startOver, toggleFavorite } = useGame.getState();
  const [cat, setCat] = useState<Drawer>("dresses"), [all, setAll] = useState(false), [focus, setFocus] = useState<string | null>(null);
  const [text, setText] = useState(""), [set, setSet] = useState<string | null>(null), [family, setFamily] = useState<Family | null>(null), [only, setOnly] = useState<"loved" | "recent" | null>(null);
  const [browse, setBrowse] = useState(() => matchMedia("(min-width: 800px)").matches), [page, setPage] = useState({ key: "", n: PAGE });

  const pool = useMemo(() => wardrobeOf(all ? null : world).map((g) => describe(g, collection(g.collection).name)), [all, world]);
  const books = useMemo(() => [...new Set(pool.map((e) => e.def.collection))].map((id) => ({ ...collection(id), cover: (pool.find((e) => e.def.collection === id && e.def.slot === "dress") ?? pool.find((e) => e.def.collection === id))!.def.id })), [pool]);
  const found = useMemo(() => {
    const list = search(only ? wardrobeOf(null).map((g) => describe(g, collection(g.collection).name)) : pool, { text, category: cat === "all" ? null : cat, collection: set, family, only: only ? new Set(only === "loved" ? loved : recent) : null });
    if (only) { const order = only === "loved" ? loved : recent; list.sort((a, b) => order.indexOf(a.def.id) - order.indexOf(b.def.id)); }
    return list.map((e) => e.def);
  }, [pool, text, cat, set, family, only, loved, recent]);
  const key = [text, cat, set, family, only, all].join("|"), limit = page.key === key ? page.n : PAGE, shown = found.slice(0, limit), filtered = !!(text.trim() || set || family || only);

  const shut = (id: string) => { const g = garment(id)!, home = homeOf(id), c = home?.collections.find((q) => q.id === g.collection); return c?.unlock && !progress[home!.id]?.unlocked.includes(c.id) ? c : null; };
  const worn = wornItems(outfit).map(([slot, w]) => ({ slot, w, d: garment(w.id)! })).filter((x) => x.d);
  const now = worn.find((x) => x.d.id === focus) ?? (cat === "all" ? undefined : worn.find((x) => x.d.category === cat));
  // Browsing shows one shelf per collection; loved and recent pieces keep their own order on one shelf.
  const shelves = only ? (shown.length ? [{ id: only, name: only === "loved" ? "Pieces you love" : "Worn lately", story: "", pieces: shown }] : []) : [...new Set(shown.map((g) => g.collection))].map((id) => ({ ...collection(id), pieces: shown.filter((g) => g.collection === id) }));

  const look = (c: Drawer) => { const small = (k: Drawer) => k === "glasses" || k === "piercings" || k === "creature", d = director.current; if (d && small(c)) d.zoom = 0.9; else if (d && small(cat)) d.zoom = 0; setCat(c); };
  const clear = () => { setText(""); setSet(null); setFamily(null); setOnly(null); };
  const press = (id: string, on: boolean) => { sound.play(on ? "undo" : "dress"); if (director.current && garment(id)?.slot === "navel") director.current.zoom = 0; toggleItem(id); setFocus(on ? null : id); };

  return (
    <>
      <div className="finder" role="search">
        <label><Icon name="search" size={20} /><input type="search" aria-label="Search the wardrobe" placeholder="Search" value={text} maxLength={40} onChange={(e) => { setText(e.target.value); if (e.target.value.trim() && !text.trim()) look("all"); }} /></label>
        <Round icon="storybook" label="Collections and colours" active={browse} onClick={() => setBrowse(!browse)} />
        <Round icon={only === "loved" ? "loved" : "heart"} label="Pieces you love" active={only === "loved"} onClick={() => { setOnly(only === "loved" ? null : "loved"); look("all"); }} />
        <Round icon="recent" label="Worn lately" active={only === "recent"} onClick={() => { setOnly(only === "recent" ? null : "recent"); look("all"); }} />
        <Round icon="surprise" label="Surprise outfit" onClick={() => { sound.play("sparkle"); surpriseMe(pool.map((e) => e.def).filter((g) => !shut(g.id)), set); setFocus(null); }} />
        <Round icon="startover" label="Start over" disabled={!worn.length} onClick={() => { sound.play("undo"); startOver(); setFocus(null); }} />
      </div>
      <Tabs label="Wardrobe drawers" items={DRAWERS.filter((c) => c !== "creature" || pool.some((e) => e.def.category === c)).map((c) => ({ id: c, name: TITLE[c], icon: c }))} value={cat} onPick={(c) => { look(c); setFocus(null); }} />
      <div className="scroll">
        <div className="switch"><button type="button" aria-pressed={!all} onClick={() => { setAll(false); setSet(null); }}>This world</button><button type="button" aria-pressed={all} onClick={() => setAll(true)}>All worlds</button></div>
        {browse && !only && <>
          <div className="books" role="group" aria-label="Collections">{books.map((b) => <button type="button" key={b.id} aria-pressed={set === b.id} title={b.story} onClick={() => { sound.play("tap"); const on = set === b.id; setSet(on ? null : b.id); if (!on) look("all"); }}><img src={art(b.cover)} alt="" loading="lazy" /><span>{b.name}</span></button>)}</div>
          <div className="hues" role="group" aria-label="Colour">{FAMILIES.map((f) => <button type="button" key={f.id} aria-label={`Only ${f.name.toLowerCase()}`} title={f.name} aria-pressed={family === f.id} style={{ "--hue": f.swatch } as React.CSSProperties} onClick={() => { sound.play("tap"); setFamily(family === f.id ? null : f.id); }} />)}</div>
        </>}
        {filtered && <p className="found" role="status"><span>{found.length === 1 ? "1 piece" : `${found.length} pieces`}{set && ` from ${collection(set).name}`}{cat !== "all" && ` in ${TITLE[cat]}`}</span><button type="button" className="link" onClick={() => { sound.play("tap"); clear(); }}>Show everything again</button></p>}
        {!found.length && <p className="empty">{only === "loved" && !loved.length ? "Tap the heart on any piece and it will wait for you here." : only === "recent" && !recent.length ? "Nothing tried on yet. Everything you wear will be listed here." : "Nothing like that is hanging here. Try another word, colour or drawer."}</p>}
        {shelves.map((c) => { const locked = only ? null : shut(c.pieces[0].id); return (
          <section key={c.id} className="collection"><h3>{c.name}</h3>{(locked || c.story) && <p>{locked ? locked.unlock!.hint : c.story}</p>}
            <ul className="rail">{c.pieces.map((g) => { const on = outfit[g.slot]?.id === g.id, love = loved.includes(g.id), closed = !!shut(g.id); return (
              <li key={g.id}><button type="button" className="piece" aria-pressed={on} disabled={closed} title={g.blurb} onClick={() => press(g.id, on)}>
                <img src={art(g.id)} alt="" loading="lazy" /><span>{g.name}</span>{closed && <Icon name="lock" size={24} />}</button>
                {!closed && <button type="button" className="love" aria-label={`Love ${g.name}`} aria-pressed={love} onClick={() => { sound.play(love ? "undo" : "sparkle"); toggleFavorite(g.id); }}><Icon name={love ? "loved" : "heart"} size={18} /></button>}</li>); })}</ul>
          </section>); })}
        {found.length > limit && <Gloss tone="alt" onClick={() => setPage({ key, n: limit + PAGE })}>{`Show more (${found.length - limit} left)`}</Gloss>}
        {now && (
          <section className="tailor" aria-label={`Change ${now.d.name}`}>
            <header><h3>{now.d.name}</h3><Gloss tone="small" onClick={() => { takeOff(now.slot); setFocus(null); }}>Take off</Gloss></header>
            {now.d.needs && !(outfit.top && outfit.bottom) && <p role="note">{now.d.needs}</p>}
            {now.d.zones.map((z, i) => <Swatches key={z} label={z} colors={DYES} value={now.w.colors[i] ?? "#ffffff"} onPick={(c) => dye(now.slot, i, c)} />)}
            {now.d.patternable !== false && <div className="fabrics" role="group" aria-label="Fabric">{PATTERNS.map((p) => <button type="button" key={p.id} aria-pressed={now.w.pattern === p.id} onClick={() => { sound.play("sparkle"); setPattern(now.slot, p.id); }}>{p.name}</button>)}</div>}
          </section>
        )}
        {worn.length > 0 && <section className="wearing"><h3>Wearing now</h3><ul>{worn.map(({ d }) => <li key={d.id}><button type="button" className="chip" onClick={() => { clear(); look(d.category); setFocus(d.id); }}><img src={art(d.id)} alt="" />{d.name}</button><button type="button" className="off" aria-label={`Take off ${d.name}`} onClick={() => { sound.play("undo"); takeOff(d.slot); }}><Icon name="close" size={14} /></button></li>)}</ul></section>}
      </div>
    </>
  );
}
