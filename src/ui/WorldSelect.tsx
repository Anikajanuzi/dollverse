"use client";
import { useState } from "react";
import { sound } from "@/audio/sound";
import { useGame } from "@/state/game";
import { useAccount } from "@/state/sync";
import { UNIVERSES } from "@/universes/registry";
import { art, Dust, Round } from "./bits";

/** Which two portraits a world's card shows, when not the first two. */
const STARS: Record<string, [number, number]> = { district: [1, 2] };

export function WorldSelect({ onEnter, onAccount, onSettings }: { onEnter: (id: string) => void; onAccount: () => void; onSettings: () => void }) {
  const save = useGame((g) => g.save), email = useAccount((a) => a.email), muted = save.settings.muted, setSettings = useGame((g) => g.setSettings);
  const [aim, setAim] = useState(save.lastUniverse ?? UNIVERSES[0].id), star = UNIVERSES.find((u) => u.id === aim) ?? UNIVERSES[0];
  /** The card leans towards the pointer; its layers slide against each other. */
  const lean = (e: React.PointerEvent<HTMLElement>) => { if (e.pointerType === "touch") return; const c = e.currentTarget, b = c.getBoundingClientRect(); c.style.setProperty("--mx", String(((e.clientX - b.left) / b.width - 0.5) * 2)); c.style.setProperty("--my", String(((e.clientY - b.top) / b.height - 0.5) * 2)); };
  const rest = (e: React.PointerEvent<HTMLElement>) => { e.currentTarget.style.removeProperty("--mx"); e.currentTarget.style.removeProperty("--my"); };
  return (
    <main className="select">
      {UNIVERSES.map((u) => <div key={u.id} className="skyline" data-on={u.id === star.id} style={{ backgroundImage: `url(${art(`mood-${u.id}-${u.rooms[0].backdrops[0].id}`)})` }} aria-hidden="true" />)}
      <Dust />
      <div className="corner"><Round icon={muted ? "mute" : "sound"} label={muted ? "Turn sound on" : "Mute sound"} onClick={() => setSettings({ muted: !muted })} /><Round icon="view" label="Settings" onClick={onSettings} /><Round icon="account" label={email ? "Your account" : "Sign in"} onClick={onAccount} /></div>
      <h1 className="logo"><span data-text="Dollverse">Dollverse</span><small>Which story are you in tonight?</small></h1>
      <div className="posters">
        {UNIVERSES.map((u) => {
          const dolls = Object.values(save.characters).filter((c) => c.homeUniverse === u.id).length, last = save.lastUniverse === u.id;
          return (
            <button type="button" key={u.id} className="poster" style={u.theme as React.CSSProperties} data-world={u.id} onPointerMove={lean} onPointerLeave={rest} onPointerEnter={() => setAim(u.id)} onFocus={() => setAim(u.id)} onClick={() => { sound.wake(); sound.play("enter"); onEnter(u.id); }}>
              <span className="arch"><img src={art(`star-${u.id}-${STARS[u.id]?.[0] ?? 0}`)} alt="" /><img className="second" src={art(`star-${u.id}-${STARS[u.id]?.[1] ?? 1}`)} alt="" /></span>
              <span className="plate"><strong>{u.name}</strong><em>{u.tagline}</em><b>{last ? "Continue your story" : dolls ? "Go back inside" : "Step inside"}{dolls > 0 && <i>{dolls === 1 ? "1 doll" : `${dolls} dolls`}</i>}</b></span>
            </button>
          );
        })}
      </div>
    </main>
  );
}
