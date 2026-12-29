"use client";
import { useMemo, useState } from "react";
import { sound } from "@/audio/sound";
import { BROWS, EYES, FACE_SLIDERS, DEFAULT_LOOK, HAIR_NAMES, HAIRS, LIPS, MAKEUP_LOOKS, SHADOWS, SHAPES, SKINS } from "@/core/looks";
import type { Pattern } from "@/core/types";
import { EXPRESSIONS, POSES } from "@/engine/poses";
import { useDoll, useGame, useOutfit } from "@/state/game";
import { collection, garment, homeOf, wardrobeOf } from "@/universes/registry";
import { placeOf, type Universe } from "@/universes/types";
import type { DirectorRef } from "@/view/World";
import { CATEGORIES, type Category } from "@/wardrobe/types";
import { art, Gloss, Round, Slider, Swatches, Tabs } from "./bits";
import { Icon } from "./icons";

/** The hosted preview runs in a frame that blocks downloads, so the button is left out there. */
const DOWNLOADS = process.env.NEXT_PUBLIC_PREVIEW !== "1";
const DYES = ["#ffffff", "#fff0d8", "#f7c6dc", "#ff7ab8", "#d8486a", "#8a1f3a", "#ff9a6b", "#f0cf78", "#8fd08a", "#2f9d86", "#9ce8ff", "#3b7fd6", "#26306e", "#b8a0f0", "#6b4bb0", "#2a1a24"];
const PATTERNS: { id: Pattern; name: string }[] = [
  { id: "plain", name: "Plain" }, { id: "plaid", name: "Plaid" }, { id: "stripes", name: "Stripes" }, { id: "dots", name: "Dots" }, { id: "hearts", name: "Hearts" }, { id: "stars", name: "Stars" },
  { id: "floral", name: "Floral" }, { id: "sparkle", name: "Glitter" }, { id: "iridescent", name: "Pearl" }, { id: "galaxy", name: "Galaxy" },
];
const TITLE: Record<Category, string> = { dresses: "Dresses", tops: "Tops", bottoms: "Bottoms", outerwear: "Outerwear", shoes: "Shoes", jewelry: "Jewelry", bags: "Bags", accessories: "Accessories", glasses: "Glasses", piercings: "Piercings", fantasy: "Magic" };

export function Wardrobe({ world, director }: { world: Universe; director: DirectorRef }) {
  const outfit = useOutfit(), progress = useGame((g) => g.save.progress), { toggleItem, takeOff, dye, setPattern } = useGame.getState();
  const [cat, setCat] = useState<Category>("dresses"), [all, setAll] = useState(false), [focus, setFocus] = useState<string | null>(null);
  const items = useMemo(() => wardrobeOf(all ? null : world).filter((g) => g.category === cat), [all, world, cat]);
  const shut = (id: string) => { const g = garment(id)!, home = homeOf(id), c = home?.collections.find((q) => q.id === g.collection); return c?.unlock && !progress[home!.id]?.unlocked.includes(c.id) ? c : null; };
  const worn = Object.entries(outfit).map(([slot, w]) => ({ slot, w: w!, d: garment(w!.id)! })).filter((x) => x.d);
  const now = worn.find((x) => x.d.id === focus) ?? worn.find((x) => x.d.category === cat);
  const sets = [...new Set(items.map((g) => g.collection))].map(collection);
  return (
    <>
      <Tabs label="Wardrobe drawers" items={CATEGORIES.map((c) => ({ id: c, name: TITLE[c], icon: c }))} value={cat} onPick={(c) => { const small = (k: Category) => k === "glasses" || k === "piercings", d = director.current; if (d && small(c)) d.zoom = 0.9; else if (d && small(cat)) d.zoom = 0; setCat(c); setFocus(null); }} />
      <div className="scroll">
        <div className="switch"><button type="button" aria-pressed={!all} onClick={() => setAll(false)}>This world</button><button type="button" aria-pressed={all} onClick={() => setAll(true)}>All worlds</button></div>
        {sets.map((c) => { const pieces = items.filter((g) => g.collection === c.id), locked = shut(pieces[0].id); return (
          <section key={c.id} className="collection"><h3>{c.name}</h3><p>{locked ? locked.unlock!.hint : c.story}</p>
            <ul className="rail">{pieces.map((g) => { const on = outfit[g.slot]?.id === g.id; return (
              <li key={g.id}><button type="button" className="piece" aria-pressed={on} disabled={!!locked} title={g.blurb} onClick={() => { if (!on) sound.play("dress"); else sound.play("undo"); if (director.current && g.slot === "navel") director.current.zoom = 0; toggleItem(g.id); setFocus(on ? null : g.id); }}>
                <img src={art(g.id)} alt="" /><span>{g.name}</span>{locked && <Icon name="lock" size={24} />}</button></li>); })}</ul>
          </section>); })}
        {now && (
          <section className="tailor" aria-label={`Change ${now.d.name}`}>
            <header><h3>{now.d.name}</h3><Gloss tone="small" onClick={() => { takeOff(now.d.slot); setFocus(null); }}>Take off</Gloss></header>
            {now.d.needs && !(outfit.top && outfit.bottom) && <p role="note">{now.d.needs}</p>}
            {now.d.zones.map((z, i) => <Swatches key={z} label={z} colors={DYES} value={now.w.colors[i] ?? "#ffffff"} onPick={(c) => dye(now.d.slot, i, c)} />)}
            {now.d.patternable !== false && <div className="fabrics" role="group" aria-label="Fabric">{PATTERNS.map((p) => <button type="button" key={p.id} aria-pressed={now.w.pattern === p.id} onClick={() => { sound.play("sparkle"); setPattern(now.d.slot, p.id); }}>{p.name}</button>)}</div>}
          </section>
        )}
        {worn.length > 0 && <section className="wearing"><h3>Wearing now</h3><ul>{worn.map(({ d }) => <li key={d.id}><button type="button" className="chip" onClick={() => { setCat(d.category); setFocus(d.id); }}><img src={art(d.id)} alt="" />{d.name}</button><button type="button" className="off" aria-label={`Take off ${d.name}`} onClick={() => { sound.play("undo"); takeOff(d.slot); }}><Icon name="close" size={14} /></button></li>)}</ul></section>}
      </div>
    </>
  );
}

type Part = "skin" | "hair" | "eyes" | "face" | "makeup" | "magic";
export function Creator({ world, director }: { world: Universe; director: DirectorRef }) {
  const doll = useDoll(), { editLook, renameDoll } = useGame.getState(), [part, setPart] = useState<Part>("hair");
  if (!doll) return null;
  const l = doll.look, m = { ...DEFAULT_LOOK.makeup, ...l.makeup }, edit = (k: string) => (p: Parameters<typeof editLook>[0]) => editLook(p, k);
  const pick = (p: Part) => { setPart(p); if (director.current) director.current.zoom = p === "skin" ? 0 : p === "hair" ? 0.7 : 1; };
  const S = (label: string, key: "lipsAmount" | "gloss" | "shadowAmount" | "shimmer" | "blushAmount" | "liner" | "browBold" | "freckles" | "shadow2Amount" | "glow" | "ombre") => <Slider label={label} value={m[key]} onChange={(v) => edit(key)({ makeup: { [key]: v } })} />;
  return (
    <>
      <Tabs label="What to change" value={part} onPick={pick} items={[{ id: "hair", name: "Hair" }, { id: "eyes", name: "Eyes" }, { id: "face", name: "Face" }, { id: "makeup", name: "Make-up" }, { id: "skin", name: "Skin & shape" }, { id: "magic", name: "Magic" }]} />
      <div className="scroll">
        {part === "hair" && <>
          <ul className="rail">{world.hairStyles.map((h) => <li key={h}><button type="button" className="piece" aria-pressed={l.hairStyle === h} onClick={() => { sound.play("sparkle"); editLook({ hairStyle: h }); }}><img src={art(`hair-${h}`)} alt="" /><span>{HAIR_NAMES[h]}</span></button></li>)}</ul>
          <Swatches label="Colour" colors={HAIRS} value={l.hairColor} onPick={(c, t) => edit("hair")(t ? { hairColor: c, hairTips: t } : { hairColor: c })} />
          <Swatches label="Tips" colors={HAIRS.map((h) => h[1])} value={l.hairTips} onPick={(c) => edit("tips")({ hairTips: c })} />
        </>}
        {part === "eyes" && <>
          <Swatches label="Eye colour" colors={EYES} value={l.eyeColor} onPick={(c, t) => edit("eye")(t ? { eyeColor: c, eyeColor2: t } : { eyeColor: c })} />
          <Swatches label="Inner glow" colors={EYES.map((e) => e[1])} value={l.eyeColor2} onPick={(c) => edit("eye2")({ eyeColor2: c })} />
          <Swatches label="Her other eye" colors={EYES} value={l.otherEye?.[0] ?? ""} onPick={(c, t) => edit("other")({ otherEye: [c, t ?? c] })} />
          <div className="fabrics"><button type="button" aria-pressed={!l.otherEye} onClick={() => editLook({ otherEye: null })}>Matching eyes</button></div>
          <div className="fabrics" role="group" aria-label="Pupils">{(["round", "star", "heart", "cat", "flower"] as const).map((p) => <button type="button" key={p} aria-pressed={l.pupil === p} onClick={() => editLook({ pupil: p })}>{{ round: "Round", star: "Star", heart: "Heart", cat: "Cat", flower: "Flower" }[p]} pupils</button>)}</div>
        </>}
        {part === "face" && FACE_SLIDERS.map((f) => <Slider key={f.key} label={f.name} min={f.min} max={1} value={l.face[f.key] ?? 0} onChange={(v) => edit(f.key)({ face: { [f.key]: v } })} />)}
        {part === "makeup" && <>
          <h3>Whole looks</h3><ul className="rail">{MAKEUP_LOOKS.map((k) => <li key={k.id}><button type="button" className="piece" aria-pressed={Object.entries(k.makeup).every(([a, b]) => m[a as keyof typeof m] === b)} onClick={() => { sound.play("sparkle"); editLook({ makeup: k.makeup }); }}><img src={art(`makeup-${k.id}`)} alt="" /><span>{k.name}</span></button></li>)}</ul>
          <Swatches label="Lips" colors={LIPS} value={m.lips} onPick={(c) => edit("lips")({ makeup: { lips: c } })} />{S("Lip colour", "lipsAmount")}{S("Gloss", "gloss")}{S("Darker edges", "ombre")}
          <Swatches label="Eyeshadow" colors={SHADOWS} value={m.shadow} onPick={(c) => edit("shadow")({ makeup: { shadow: c } })} />{S("Eyeshadow strength", "shadowAmount")}<Swatches label="Outer corner" colors={SHADOWS} value={m.shadow2Amount ? m.shadow2 : ""} onPick={(c) => edit("shadow2")({ makeup: { shadow2: c, shadow2Amount: m.shadow2Amount || 1 } })} />{S("Outer corner strength", "shadow2Amount")}{S("Shimmer", "shimmer")}{S("Eyeliner", "liner")}
          <label className="check"><input type="checkbox" checked={m.dramatic} onChange={(e) => editLook({ makeup: { dramatic: e.target.checked } })} /> Winged shadow up to the brow</label>
          <Swatches label="Blush" colors={["#e8788a", "#f58fb4", "#e8705a", "#c0506a", "#a8583f", "#b06ad8"]} value={m.blush} onPick={(c) => edit("blush")({ makeup: { blush: c } })} />{S("Blush strength", "blushAmount")}{S("Highlighter", "glow")}
          <Swatches label="Lashes" colors={["#120a0e", "#5a3216", "#4a2a8a", "#2a5fc0", "#e0457b", "#dcecff", "#e8c060"]} value={m.lash} onPick={(c) => edit("lash")({ makeup: { lash: c } })} />
          <Swatches label="Brows" colors={BROWS} value={m.brow} onPick={(c) => edit("brow")({ makeup: { brow: c } })} />{S("Brow thickness", "browBold")}{S("Freckles", "freckles")}
        </>}
        {part === "skin" && <>
          <label className="name">Name<input value={doll.name} maxLength={40} onChange={(e) => renameDoll(e.target.value)} /></label>
          <Swatches label="Skin" colors={SKINS} value={l.skin} onPick={(c) => edit("skin")({ skin: c })} /><Slider label="Cool to warm" value={l.undertone} onChange={(v) => edit("under")({ undertone: v })} />
          <div className="fabrics" role="group" aria-label="Body shape">{SHAPES.map((s) => <button type="button" key={s.id} aria-pressed={l.shape === s.id} onClick={() => editLook({ shape: s.id })}>{s.name}</button>)}</div>
          {l.shape !== "classic" && <Slider label="How much" value={l.shapeAmount} onChange={(v) => edit("amt")({ shapeAmount: v })} />}
          <Slider label="Height" min={0.92} max={1.07} value={l.height} onChange={(v) => edit("height")({ height: v })} />
        </>}
        {part === "magic" && <>
          <Slider label="Fairy ears" value={l.elfEars} onChange={(v) => edit("elf")({ elfEars: v })} />
          <div className="fabrics" role="group" aria-label="Face paint">{(["none", "stars", "vine", "heart", "butterfly", "gems", "moon", "frost"] as const).map((p) => <button type="button" key={p} aria-pressed={m.paint === p} onClick={() => { sound.play("sparkle"); editLook({ makeup: { paint: p } }); }}>{{ none: "No paint", stars: "Stardust", vine: "Vines", heart: "Hearts", butterfly: "Butterfly", gems: "Crystals", moon: "Moon crown", frost: "Snowflakes" }[p]}</button>)}</div>
          <Swatches label="Paint colour" colors={["#ffe9a8", "#ffffff", "#ff9fd0", "#9ce8ff", "#b6f7d8", "#e0b8ff"]} value={m.paintColor} onPick={(c) => edit("paint")({ makeup: { paintColor: c } })} />
          <Swatches label="Fantasy skin" colors={["#c9b2e8", "#a8dcd0", "#a9c8f0", "#f3b8cf"]} value={l.skin} onPick={(c) => edit("skin")({ skin: c })} />
        </>}
      </div>
    </>
  );
}

export function Poses({ world, director, onPhoto }: { world: Universe; director: DirectorRef; onPhoto: () => void }) {
  const doll = useDoll(), { setPose, setExpression } = useGame.getState();
  if (!doll) return null;
  const perform = (k: "twirl" | "walk" | "transform") => { const d = director.current; if (!d) return; d.zoom = 0; sound.play(k === "transform" ? "enter" : "whoosh"); d.doll?.animator.perform(k); };
  return (
    <div className="scroll">
      <div className="acts"><Gloss icon="twirl" onClick={() => perform("twirl")}>Twirl</Gloss><Gloss icon="walk" onClick={() => perform("walk")}>Runway</Gloss><Gloss icon="magic" onClick={() => perform("transform")}>Transform</Gloss><Gloss icon="camera" tone="alt" onClick={onPhoto}>Photo</Gloss></div>
      <h3>Pose</h3><div className="fabrics">{world.poses.map((p) => <button type="button" key={p} aria-pressed={doll.pose === p} onClick={() => { sound.play("tap"); setPose(p); }}>{POSES[p].name}</button>)}</div>
      <h3>Expression</h3><div className="fabrics">{Object.entries(EXPRESSIONS).map(([id, e]) => <button type="button" key={id} aria-pressed={doll.expression === id} onClick={() => { sound.play("tap"); setExpression(id); }}>{e.name}</button>)}</div>
    </div>
  );
}

export function Rooms({ world, director }: { world: Universe; director: DirectorRef }) {
  const { room, backdrop } = placeOf(world, useGame((g) => g.save.progress[world.id]?.backdrop)), { setBackdrop } = useGame.getState();
  const toys = room.things.filter((q) => q.name);
  return (
    <div className="scroll">
      <h3>Where to?</h3>
      <ul className="views doors">{world.rooms.map((r) => <li key={r.id}><button type="button" aria-pressed={r === room} onClick={() => { if (r === room) return; sound.play("enter"); setBackdrop(r.backdrops[0].id); }}><img src={art(`mood-${world.id}-${r.backdrops[0].id}`)} alt="" /><span>{r.name}</span></button></li>)}</ul>
      {room.backdrops.length > 1 && <><h3>Light and weather</h3><div className="fabrics" role="group" aria-label="Light and weather">{room.backdrops.map((b) => <button type="button" key={b.id} aria-pressed={b === backdrop} onClick={() => { sound.play("whoosh"); setBackdrop(b.id); }}>{b.name}</button>)}</div></>}
      {toys.length > 0 && <><h3>Play in this room</h3><div className="fabrics">{toys.map((q) => <button type="button" key={q.id} onClick={() => { const d = director.current; if (d) { d.zoom = 0; d.touch(q.id); } }}>{q.name}</button>)}</div></>}
    </div>
  );
}

export function Outfits({ world, onSave }: { world: Universe; onSave: () => void }) {
  const outfits = useGame((g) => g.save.outfits), { wearOutfit, deleteOutfit } = useGame.getState();
  const mine = Object.values(outfits).filter((o) => o.universe === world.id).sort((a, b) => b.updatedAt - a.updatedAt);
  return (
    <div className="scroll"><Gloss icon="save" onClick={onSave}>Save this outfit</Gloss>
      {mine.length === 0 && <p className="empty">Nothing hanging here yet. Dress your doll, then save the whole look to wear it again in one tap.</p>}
      <ul className="views tall">{mine.map((o) => <li key={o.id}><button type="button" onClick={() => { sound.play("dress"); wearOutfit(o.id); }}>{o.thumb ? <img src={o.thumb} alt="" /> : <Icon name="dresses" size={64} />}<span>{o.name}</span></button><Round icon="trash" label={`Delete ${o.name}`} onClick={() => deleteOutfit(o.id)} /></li>)}</ul>
    </div>
  );
}

export function Gallery({ onPhoto }: { onPhoto: () => void }) {
  const photos = useGame((g) => g.save.photos), { deletePhoto } = useGame.getState(), all = Object.values(photos).sort((a, b) => b.updatedAt - a.updatedAt);
  return (
    <div className="scroll"><Gloss icon="camera" onClick={onPhoto}>Take a photo</Gloss>
      {all.length === 0 && <p className="empty">Your album is empty. Pick a pose and take the first picture.</p>}
      <ul className="album">{all.map((p) => <li key={p.id} className="polaroid"><img src={p.src} alt={`${p.characterName}, ${p.caption}`} loading="lazy" /><p>{p.caption || p.characterName}</p><div>{DOWNLOADS && <a className="round" href={p.src} download={`dollverse-${p.characterName || "photo"}.jpg`} aria-label="Download photo"><span className="orb"><Icon name="download" size={18} /></span></a>}<Round icon="trash" label="Delete photo" onClick={() => deletePhoto(p.id)} /></div></li>)}</ul>
    </div>
  );
}
