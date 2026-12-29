"use client";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { sound } from "@/audio/sound";
import { useDoll, useGame, useOutfit, type Panel } from "@/state/game";
import { universe } from "@/universes/registry";
import type { Director, Frame } from "@/view/director";
import { World, type Trouble } from "@/view/World";
import { art, Dialog, Form, Gloss, Round } from "./bits";
import { Creator, Gallery, Outfits, Poses, Rooms } from "./panels";
import { Pets } from "./Pets";
import { Wardrobe } from "./Wardrobe";

const DOCK: { id: Exclude<Panel, null>; name: string }[] = [{ id: "wardrobe", name: "Wardrobe" }, { id: "pets", name: "Pets" }, { id: "creator", name: "Look" }, { id: "poses", name: "Pose" }, { id: "rooms", name: "Rooms" }, { id: "outfits", name: "Outfits" }, { id: "gallery", name: "Album" }];

function useWide() { const [w, set] = useState(true); useEffect(() => { const q = matchMedia("(min-width: 800px)"), f = () => set(q.matches); f(); q.addEventListener("change", f); return () => q.removeEventListener("change", f); }, []); return w; }

export function DressingRoom({ onLeave, onAccount, onSettings }: { onLeave: () => void; onAccount: () => void; onSettings: () => void }) {
  const world = universe(useGame((g) => g.world)!), doll = useDoll(), panel = useGame((g) => g.panel), save = useGame((g) => g.save), state = useGame((g) => g.saveState), unlocked = useGame((g) => g.unlockedNow);
  const past = useGame((g) => g.past.length), future = useGame((g) => g.future.length), { undo, redo, open, addPhoto, saveOutfit, setSettings } = useGame.getState();
  const director = useRef<Director | null>(null), wide = useWide(), [progress, setProgress] = useState(0), [ready, setReady] = useState(false), [error, setError] = useState<Trouble | null>(null), [attempt, setAttempt] = useState(0), [busy, setBusy] = useState(false), [retry, setRetry] = useState(0), [travel, setTravel] = useState<string | null>(null);
  const [dolls, setDolls] = useState(false), [making, setMaking] = useState(false), [snap, setSnap] = useState<string | null>(null), [flash, setFlash] = useState(false), [naming, setNaming] = useState<string | null>(null);
  const pet = !!useOutfit().pet;
  const frame = useMemo<Frame>(() => (wide ? { left: pet ? 0.13 : 0.07, right: panel ? 0.34 : 0.02, top: 0.03, bottom: 0.03 } : { left: 0, right: 0, top: 0.08, bottom: panel ? 0.5 : 0.12 }), [wide, panel, pet]);
  const creating = making || (ready && !doll);

  useEffect(() => { sound.playTune(world.music); return () => sound.playTune(null); }, [world]);
  useEffect(() => { if (unlocked) sound.play("unlock"); }, [unlocked]);
  useEffect(() => { if (director.current && panel !== "creator") director.current.zoom = 0; if (director.current && panel === "creator") director.current.zoom = 0.7; }, [panel]);
  useEffect(() => {
    const k = (e: KeyboardEvent) => { if ((e.target as HTMLElement).tagName === "INPUT") return; const z = e.key.toLowerCase() === "z" && (e.ctrlKey || e.metaKey); if (z || (e.key.toLowerCase() === "y" && e.ctrlKey)) { e.preventDefault(); if (z && !e.shiftKey) undo(); else redo(); } };
    addEventListener("keydown", k); return () => removeEventListener("keydown", k);
  }, [undo, redo]);
  const photo = () => { const d = director.current; if (!d) return; sound.play("shutter"); setSnap(d.photograph(900, 1080)); setFlash(true); setTimeout(() => setFlash(false), 450); };
  const onReady = useCallback(() => setReady(true), []), onError = useCallback((t: Trouble) => setError(t), []);
  const restart = (low = false) => { if (low) setSettings({ quality: "low" }); setError(null); setReady(false); setProgress(0); setAttempt((n) => n + 1); };
  useEffect(() => { for (const h of world.hairStyles) new Image().src = art(`hair-${h}`); }, [world]);

  return (
    <main className="room" data-panel={!!panel} data-world={world.id} style={world.theme as React.CSSProperties}>
      <World key={attempt} world={world} director={director} frame={frame} onProgress={setProgress} onReady={onReady} onBusy={setBusy} onError={onError} onTravel={setTravel} retry={retry} />
      <Curtains to={travel} />
      <header className="bar">
        <Round icon="worlds" label="Choose another world" onClick={onLeave} />
        {doll && <button type="button" className="tag" onClick={() => { sound.play("tap"); setDolls(true); }}><strong>{doll.name}</strong><small aria-live="polite">{{ idle: "tap to switch dolls", saving: "saving…", saved: "saved", error: "not saved yet, trying again" }[state]}</small></button>}
        <div className="tools"><Round icon="undo" label="Undo" disabled={!past} onClick={() => { sound.play("undo"); undo(); }} /><Round icon="redo" label="Redo" disabled={!future} onClick={() => { sound.play("undo"); redo(); }} /><Round icon={save.settings.muted ? "mute" : "sound"} label={save.settings.muted ? "Turn sound on" : "Mute sound"} onClick={() => setSettings({ muted: !save.settings.muted })} /><Round icon="account" label="Account and settings" onClick={wide ? onAccount : onSettings} /></div>
      </header>
      <nav className="dock" aria-label="Dressing room">{DOCK.map((d) => <Round key={d.id} icon={d.id} label={d.name} text active={panel === d.id} disabled={!doll} onClick={() => open(d.id)} />)}</nav>
      <div className="lens"><Round icon="plus" label="Zoom in" onClick={() => director.current?.zoomBy(0.34)} /><Round icon="minus" label="Zoom out" onClick={() => director.current?.zoomBy(-0.34)} /><Round icon="camera" label="Take a photo" disabled={!doll} onClick={photo} /></div>
      {panel && doll && (
        <aside className="frame panel" aria-label={DOCK.find((d) => d.id === panel)!.name}><div className="inner">
          <header><h2>{DOCK.find((d) => d.id === panel)!.name}</h2><Round icon="close" label="Close" onClick={() => open(null)} /></header>
          {panel === "wardrobe" && <Wardrobe world={world} director={director} />}{panel === "pets" && <Pets director={director} />}{panel === "creator" && <Creator world={world} director={director} />}{panel === "poses" && <Poses world={world} director={director} onPhoto={photo} />}
          {panel === "rooms" && <Rooms world={world} director={director} />}
          {panel === "outfits" && <Outfits world={world} onSave={() => setNaming(director.current?.photograph(300, 400, true) ?? "")} />}{panel === "gallery" && <Gallery onPhoto={photo} />}
        </div></aside>
      )}
      {flash && <div className="flash" aria-hidden="true" />}
      {unlocked && <div className="unlocked" role="status"><span>New collection</span><strong>{unlocked}</strong></div>}
      {busy && ready && doll && !error && <div className="busy" role="status"><i />Getting {doll.name} dressed…</div>}
      {error && ready && <div className="toast" role="alert"><span>{error.message}{error.detail && <small>{error.detail}</small>}</span><button type="button" onClick={() => { if (error.slow) restart(true); else { setError(null); if (error.again) error.again(); else setRetry((n) => n + 1); } }}>{error.slow ? "Restart in Fastest mode" : "Try again"}</button><button type="button" onClick={() => setError(null)}>Close</button></div>}
      {snap && <PhotoCard src={snap} name={doll?.name ?? ""} onKeep={(c) => { addPhoto(snap, c); setSnap(null); }} onDrop={() => setSnap(null)} />}
      {naming !== null && <NameOutfit thumb={naming} onDone={(n) => { if (n !== null) { saveOutfit(n, naming || undefined); sound.play("sparkle"); } setNaming(null); }} />}
      {dolls && <DollPicker onClose={() => setDolls(false)} onNew={() => { setDolls(false); setMaking(true); }} />}
      {creating && <NewDoll onAim={(i) => { const s = world.starters[i]; director.current?.preload(s.look.hairStyle!, s.outfit); }} cancel={doll ? () => setMaking(false) : undefined} done={() => setMaking(false)} />}
      <Loading name={world.name} line={world.intro} image={art(`mood-${world.id}-${world.rooms[0].backdrops[0].id}`)} progress={progress} done={ready} key={`l${attempt}`} error={ready ? null : error} retry={() => restart(error?.slow)} leave={onLeave} />
    </main>
  );
}

function Loading({ name, line, image, progress, done, error, retry, leave }: { name: string; line: string; image: string; progress: number; done: boolean; error: Trouble | null; retry: () => void; leave: () => void }) {
  const [gone, setGone] = useState(false); useEffect(() => { if (done) { const t = setTimeout(() => setGone(true), 1300); return () => clearTimeout(t); } }, [done]);
  const [long, setLong] = useState(false); useEffect(() => { const t = setTimeout(() => setLong(true), 9000); return () => clearTimeout(t); }, []);
  if (gone) return null;
  return (
    <div className="loading" data-done={done} role="status"><div className="curtain left" /><div className="curtain right" />
      <div className="card"><img src={image} alt="" /><h2>{name}</h2>{error ? <><p className="plain">{error.message}{error.detail && <small>{error.detail}</small>}</p><div className="acts"><Gloss onClick={retry}>Try again</Gloss><Gloss tone="alt" onClick={leave}>Back to the worlds</Gloss></div></> : <><p>{line}</p><div className="meter" role="progressbar" aria-label="Loading" aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round(progress * 100)}><i style={{ width: `${8 + progress * 92}%` }} /></div>{long && <p className="plain">The first visit takes longer while your computer prepares the dolls. Please keep this page open.</p>}</>}</div>
    </div>
  );
}
/** Stage curtains that close over the 3D view while the next room is set up behind them. */
function Curtains({ to }: { to: string | null }) {
  const [name, setName] = useState(to); if (to && to !== name) setName(to); // keeps the words while the curtains open again
  return <div className="travel" data-shut={!!to}><div className="curtain left" /><div className="curtain right" /><p role="status">{to && <>Off to the <strong>{to}</strong></>}{!to && <span aria-hidden="true">Off to the <strong>{name}</strong></span>}</p></div>;
}
function PhotoCard({ src, name, onKeep, onDrop }: { src: string; name: string; onKeep: (c: string) => void; onDrop: () => void }) {
  const [c, set] = useState("");
  return <Dialog title="Picture perfect" onClose={onDrop}><Form action={() => onKeep(c.trim())}><div className="polaroid big"><img src={src} alt={`Photo of ${name}`} /><input aria-label="Caption" placeholder={`${name}, write a caption`} maxLength={60} value={c} onChange={(e) => set(e.target.value)} /></div><div className="acts"><Gloss onClick={() => onKeep(c.trim())}>Keep it</Gloss><Gloss tone="alt" onClick={onDrop}>Throw away</Gloss></div></Form></Dialog>;
}
function NameOutfit({ thumb, onDone }: { thumb: string; onDone: (n: string | null) => void }) {
  const [n, set] = useState("");
  return <Dialog title="Save this outfit" onClose={() => onDone(null)}><Form action={() => onDone(n)}>{thumb && <img className="keepsake" src={thumb} alt="" />}<label className="name">Give it a name<input autoFocus value={n} maxLength={60} placeholder="My outfit" onChange={(e) => set(e.target.value)} /></label><div className="acts"><Gloss onClick={() => onDone(n)}>Save outfit</Gloss></div></Form></Dialog>;
}
function DollPicker({ onClose, onNew }: { onClose: () => void; onNew: () => void }) {
  const chars = useGame((g) => g.save.characters), current = useGame((g) => g.characterId), { selectDoll, deleteDoll } = useGame.getState(), [sure, setSure] = useState<string | null>(null);
  return (
    <Dialog title="Your dolls" onClose={onClose}><ul className="dolls">
      {Object.values(chars).sort((a, b) => a.createdAt - b.createdAt).map((c) => (
        <li key={c.id}><button type="button" aria-pressed={c.id === current} onClick={() => { sound.play("sparkle"); selectDoll(c.id); onClose(); }}><span className="face" style={{ background: `radial-gradient(circle at 50% 62%, ${c.look.skin} 42%, ${c.look.hairColor} 44%)` }} /><strong>{c.name}</strong><small>{universe(c.homeUniverse).name}</small></button>
          {sure === c.id ? <Gloss tone="small alt" onClick={() => { deleteDoll(c.id); setSure(null); }}>Delete forever</Gloss> : <Round icon="trash" label={`Delete ${c.name}`} onClick={() => setSure(c.id)} />}</li>))}
    </ul><Gloss icon="plus" onClick={onNew}>Make a new doll</Gloss></Dialog>
  );
}
function NewDoll({ cancel, done, onAim }: { cancel?: () => void; done: () => void; onAim: (i: number) => void }) {
  const world = universe(useGame((g) => g.world)!), create = useGame((g) => g.createDoll), [i, setI] = useState(0), [name, setName] = useState("");
  // eslint-disable-next-line react-hooks/exhaustive-deps
  useEffect(() => onAim(i), [i]);
  const go = () => { sound.wake(); sound.play("enter"); create(i, name); done(); };
  return (
    <div className="newdoll" role="dialog" aria-label="Make a doll"><Form className="frame" action={go}><div className="inner">
      <h2>Who will your doll be?</h2><p>Pick a doll to start from. You can change every detail afterwards.</p>
      <div className="casting" role="group" aria-label="Starting doll">{world.starters.map((s, k) => <button type="button" key={s.name} aria-pressed={k === i} onClick={() => { sound.wake(); sound.play("sparkle"); setI(k); }}><img src={art(`star-${world.id}-${k}`)} alt={`Starting look ${k + 1}`} /></button>)}</div>
      <label className="name">Name<input value={name} maxLength={40} placeholder={world.starters[i].name} onChange={(e) => setName(e.target.value)} /></label>
      <div className="acts"><Gloss onClick={go}>Bring to life</Gloss>{cancel && <Gloss tone="alt" onClick={cancel}>Not now</Gloss>}</div></div></Form></div>
  );
}
