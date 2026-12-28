"use client";
import { useEffect, useState } from "react";
import { sound } from "@/audio/sound";
import { useGame } from "@/state/game";
import { signIn, signOut, startSync, useAccount } from "@/state/sync";
import { Dialog, Dust, Gloss, Slider } from "./bits";
import { DressingRoom } from "./DressingRoom";
import { WorldSelect } from "./WorldSelect";

export default function Game() {
  const ready = useGame((g) => g.ready), world = useGame((g) => g.world), settings = useGame((g) => g.save.settings), { enter, leave } = useGame.getState(), [box, setBox] = useState<"account" | "settings" | null>(null);
  useEffect(() => startSync(), []);
  useEffect(() => { const w = () => sound.wake(); addEventListener("pointerdown", w); addEventListener("keydown", w); return () => { removeEventListener("pointerdown", w); removeEventListener("keydown", w); }; }, []);
  useEffect(() => sound.set(settings), [settings]);
  return (
    <>
      {!ready ? <main className="select"><Dust /><h1 className="logo"><span data-text="Dollverse">Dollverse</span><small role="status">Opening the toy box…</small></h1></main>
        : world ? <DressingRoom key={world} onLeave={leave} onAccount={() => setBox("account")} onSettings={() => setBox("settings")} /> : <WorldSelect onEnter={enter} onAccount={() => setBox("account")} onSettings={() => setBox("settings")} />}
      {box === "account" && <Account onClose={() => setBox(null)} onSettings={() => setBox("settings")} />}
      {box === "settings" && <SettingsBox onClose={() => setBox(null)} onAccount={() => setBox("account")} />}
    </>
  );
}
function Account({ onClose, onSettings }: { onClose: () => void; onSettings: () => void }) {
  const { available, email, busy, note } = useAccount(), [mail, setMail] = useState(""), [pass, setPass] = useState(""), [isNew, setNew] = useState(false);
  return (
    <Dialog title={email ? "Your account" : "Keep your dolls safe"} onClose={onClose}>
      {!available ? <p>Accounts are not connected in this version yet. Everything you make is saved in this browser, on this device.</p>
        : email ? <><p>Signed in as <strong>{email}</strong>. Your dolls, outfits and photos follow you to any device.</p>{note && <p role="alert">{note}</p>}<Gloss onClick={() => void signOut()}>Sign out</Gloss></>
        : <form className="fields" onSubmit={(e) => { e.preventDefault(); void signIn(mail, pass, isNew); }}>
            <p>{isNew ? "Make an account and everything you have made here comes with you." : "Sign in to find your dolls on any device."}</p>
            <label className="name">Email<input type="email" required autoComplete="email" value={mail} onChange={(e) => setMail(e.target.value)} /></label>
            <label className="name">Password<input type="password" required minLength={8} autoComplete={isNew ? "new-password" : "current-password"} value={pass} onChange={(e) => setPass(e.target.value)} /></label>
            {note && <p role="alert">{note}</p>}
            <div className="acts"><button className="gloss" disabled={busy}><span>{busy ? "One moment…" : isNew ? "Create account" : "Sign in"}</span></button><Gloss tone="alt" onClick={() => setNew(!isNew)}>{isNew ? "I have an account" : "I am new here"}</Gloss></div></form>}
      <button type="button" className="link" onClick={onSettings}>Sound and picture settings</button>
    </Dialog>
  );
}
function SettingsBox({ onClose, onAccount }: { onClose: () => void; onAccount: () => void }) {
  const s = useGame((g) => g.save.settings), set = useGame((g) => g.setSettings);
  return (
    <Dialog title="Settings" onClose={onClose}>
      <label className="check"><input type="checkbox" checked={s.muted} onChange={(e) => set({ muted: e.target.checked })} /> Mute everything</label>
      <Slider label="Music" value={s.music} onChange={(v) => set({ music: v })} /><Slider label="Sound effects" value={s.sfx} onChange={(v) => set({ sfx: v })} />
      <div className="fabrics" role="group" aria-label="Picture quality">{(["auto", "high", "low"] as const).map((q) => <button type="button" key={q} aria-pressed={s.quality === q} onClick={() => set({ quality: q })}>{{ auto: "Automatic", high: "Most beautiful", low: "Fastest" }[q]}</button>)}</div>
      <button type="button" className="link" onClick={onAccount}>Your account</button>
    </Dialog>
  );
}
