"use client";
import { useState } from "react";
import { sound } from "@/audio/sound";
import { useGame } from "@/state/game";
import { useAccount } from "@/state/sync";
import { UNIVERSES, UPCOMING } from "@/universes/registry";
import { art, Dust, Round } from "./bits";
import { Teaser } from "./Teaser";

/** Which two portraits a world's card shows, when not the first two. */
const STARS: Record<string, [number, number]> = { district: [1, 2] };
const CHIMES = { bat: [3, 6, 9, 15, 12], shell: [15, 19, 22, 26, 29], planet: [22, 29, 34, 41, 36] };

export function WorldSelect({ onEnter, onAccount, onSettings }: { onEnter: (id: string) => void; onAccount: () => void; onSettings: () => void }) {
  const save = useGame((g) => g.save), email = useAccount((a) => a.email), muted = save.settings.muted, setSettings = useGame((g) => g.setSettings);
  const [aim, setAim] = useState(save.lastUniverse ?? UNIVERSES[0].id), star = UNIVERSES.find((u) => u.id === aim) ?? UNIVERSES[0];
  const [asked, setAsked] = useState<{ id: string; n: number } | null>(null);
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
        {UPCOMING.map((u) => {
          const on = asked?.id === u.id;
          return (
            <button type="button" key={u.id} className="poster upcoming" data-world={u.id} data-asked={on} style={{ "--gloss-a": u.colors[1], "--gloss-b": u.colors[0], "--frame": u.colors[2], "--frame-lo": u.colors[1], "--frame-hi": "#ffffff", "--night": "#1a0a34", "--night-2": u.colors[0] } as React.CSSProperties}
              onPointerMove={lean} onPointerLeave={rest} onClick={() => { sound.wake(); sound.chime(CHIMES[u.motif], 0.1, 0.08); setAsked({ id: u.id, n: (asked?.n ?? 0) + 1 }); }}>
              <span className="arch" key={on ? asked.n : 0}><Teaser motif={u.motif} /></span>
              <span className="plate"><strong>{u.name}</strong><em>{on ? u.promise : u.tagline}</em><b>{on ? "You can\u2019t go in yet" : "Not built yet"}</b></span>
            </button>
          );
        })}
      </div>
      <p className="hush" role="status">{asked ? `${UPCOMING.find((u) => u.id === asked.id)!.name} is not built yet, so you can\u2019t go inside.` : ""}</p>
    </main>
  );
}
