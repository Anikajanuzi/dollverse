"use client";
import { useState } from "react";
import { sound } from "@/audio/sound";
import { useGame } from "@/state/game";
import { useAccount } from "@/state/sync";
import { UNIVERSES, UPCOMING } from "@/universes/registry";
import { art, Dust, Round } from "./bits";
import { Icon, Motif } from "./icons";

export function WorldSelect({ onEnter, onAccount, onSettings }: { onEnter: (id: string) => void; onAccount: () => void; onSettings: () => void }) {
  const save = useGame((g) => g.save), email = useAccount((a) => a.email), muted = save.settings.muted, setSettings = useGame((g) => g.setSettings);
  const [aim, setAim] = useState(save.lastUniverse ?? UNIVERSES[0].id), star = UNIVERSES.find((u) => u.id === aim) ?? UNIVERSES[0];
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
            <button type="button" key={u.id} className="poster" style={u.theme as React.CSSProperties} data-world={u.id} onPointerEnter={() => setAim(u.id)} onFocus={() => setAim(u.id)} onClick={() => { sound.wake(); sound.play("enter"); onEnter(u.id); }}>
              <span className="arch"><img src={art(`star-${u.id}-${u.id === "district" ? 1 : 0}`)} alt="" /><img className="second" src={art(`star-${u.id}-${u.id === "district" ? 2 : 1}`)} alt="" /></span>
              <span className="plate"><strong>{u.name}</strong><em>{u.tagline}</em><b>{last ? "Continue your story" : dolls ? "Go back inside" : "Step inside"}{dolls > 0 && <i>{dolls === 1 ? "1 doll" : `${dolls} dolls`}</i>}</b></span>
            </button>
          );
        })}
      </div>
      <section className="sealed" aria-label="Worlds still being made"><h2>Still being made</h2><ul>
        {UPCOMING.map((u) => <li key={u.id} style={{ "--a": u.colors[0], "--b": u.colors[1], "--c": u.colors[2] } as React.CSSProperties}><Motif kind={u.motif} /><span><strong>{u.name}</strong><em>{u.tagline}</em></span><Icon name="lock" size={20} /></li>)}
      </ul></section>
    </main>
  );
}
