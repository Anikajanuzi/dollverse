"use client";
import { useState } from "react";
import { sound } from "@/audio/sound";
import { CHARMS, FAMILIES, petDef, PETS, type PetFamily } from "@/pets";
import { useGame, useOutfit } from "@/state/game";
import type { DirectorRef } from "@/view/World";
import { art, Gloss, Swatches, Tabs } from "./bits";

const COATS = ["#ffffff", "#fff0dc", "#e9dfe6", "#ecbc74", "#e8783a", "#c98a58", "#7a4326", "#4a3430", "#1a1420", "#9aa0b4", "#ffb8d2", "#ff7ab8", "#e8483a", "#ffd860", "#7cc8a4", "#8fc4f4", "#5a7ae0", "#c8a8f0", "#7a58b8"];
const RIBBONS = ["#ff5fa8", "#ff8fc8", "#e0486a", "#ff9a4a", "#ffd34a", "#6fc48a", "#7fd0f0", "#4a8ae0", "#8a6ae0", "#d8b0f0", "#ffffff", "#2a1a2a"];

export function Pets({ director }: { director: DirectorRef }) {
  const pet = useOutfit().pet, moves = useGame((g) => g.save.settings.petsMove), { setPet, editPet, namePet, setSettings } = useGame.getState();
  const [family, setFamily] = useState<PetFamily | "all">("all"), def = pet && petDef(pet.id), shown = PETS.filter((p) => family === "all" || p.family === family);
  const cuddle = () => { const d = director.current; if (d) { d.zoom = 0; d.cuddle(); } };
  return (
    <>
      <Tabs label="Kinds of pets" items={[{ id: "all" as const, name: "All" }, ...FAMILIES]} value={family} onPick={setFamily} />
      <div className="scroll">
        {!pet && <p className="empty">Who would you like to bring along? Your pet stays with your doll in every room and is saved with the outfit.</p>}
        {pet && def && (
          <section className="tailor petcard" aria-label={`Your pet ${pet.name}`}>
            <label className="name">Your {def.name.toLowerCase()} is called<input value={pet.name} maxLength={24} onChange={(e) => namePet(e.target.value)} /></label>
            <div className="acts"><Gloss icon="heart" tone="small" onClick={cuddle}>Cuddle</Gloss><Gloss tone="small alt" onClick={() => { sound.play("undo"); setPet(null); }}>Send home</Gloss></div>
          </section>)}
        <ul className="rail">{shown.map((p) => { const on = pet?.id === p.id; return <li key={p.id}><button type="button" className="piece" aria-pressed={on} title={p.about} onClick={() => { sound.play(on ? "undo" : "sparkle"); setPet(on ? null : p.id); }}><img src={art(`pet-${p.id}`)} alt="" loading="lazy" /><span>{p.name}</span></button></li>; })}</ul>
        {pet && def && <>
          <h3>Dress {pet.name || def.called} up</h3>
          <ul className="rail">{CHARMS.map((c) => { const on = pet.charm === c.id; return <li key={c.id}><button type="button" className="piece" aria-pressed={on} onClick={() => { sound.play(on ? "undo" : "dress"); editPet(on ? { charm: null } : { charm: c.id, charmColor: c.color }); }}><img src={art(`charm-${c.id}`)} alt="" loading="lazy" /><span>{c.name}</span></button></li>; })}</ul>
          <section className="tailor" aria-label={`Colours for ${pet.name}`}>
            {pet.charm && <Swatches label={CHARMS.find((c) => c.id === pet.charm)?.name ?? "Collar"} colors={RIBBONS} value={pet.charmColor} onPick={(c) => editPet({ charmColor: c }, "charm")} />}
            {def.zones.map((z, i) => <Swatches key={z} label={z} colors={COATS} value={pet.colors[i] ?? "#ffffff"} onPick={(c) => editPet({ colors: def.colors.map((d, k) => (k === i ? c : pet.colors[k] ?? d)) }, `coat${i}`)} />)}
            <Gloss tone="small alt" onClick={() => editPet({ colors: [...def.colors] })}>Natural colours</Gloss>
          </section></>}
        <label className="check"><input type="checkbox" checked={moves} onChange={(e) => setSettings({ petsMove: e.target.checked })} /> Let pets move about</label>
      </div>
    </>
  );
}
