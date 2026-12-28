"use client";
import { useEffect, useId, useRef, type ReactNode } from "react";
import { sound } from "@/audio/sound";
import { Icon } from "./icons";

export const art = (n: string) => `${process.env.NEXT_PUBLIC_ASSET_BASE ?? "/assets"}/ui/${n}.webp`;

export function Gloss({ children, icon, onClick, tone = "", ...p }: { children?: ReactNode; icon?: string; tone?: string } & React.ButtonHTMLAttributes<HTMLButtonElement>) {
  return <button type="button" className={`gloss ${tone}`} onClick={(e) => { sound.play("tap"); onClick?.(e); }} {...p}>{icon && <Icon name={icon} size={22} />}{children && <span>{children}</span>}</button>;
}
export function Round({ icon, label, active, onClick, text, ...p }: { icon: string; label: string; active?: boolean; text?: boolean } & React.ButtonHTMLAttributes<HTMLButtonElement>) {
  return <button type="button" className="round" aria-label={label} title={label} aria-pressed={active} onClick={(e) => { sound.play("tap"); onClick?.(e); }} {...p}><span className="orb"><Icon name={icon} /></span>{text && <small>{label}</small>}</button>;
}
export function Swatches({ label, colors, value, onPick, custom = true }: { label: string; colors: (string | [string, string])[]; value: string; onPick: (c: string, second?: string) => void; custom?: boolean }) {
  return (
    <fieldset className="swatches"><legend>{label}</legend><div>
      {colors.map((c) => { const [a, b] = Array.isArray(c) ? c : [c, undefined]; return <button type="button" key={a} aria-label={`${label} ${a}`} aria-pressed={a.toLowerCase() === value.toLowerCase()} className="swatch" style={{ background: b ? `linear-gradient(135deg, ${a} 45%, ${b})` : a }} onClick={() => { sound.play("tap"); onPick(a, b); }} />; })}
      {custom && <label className="swatch any" title="Any colour"><input type="color" aria-label={`${label}, any colour`} value={value || "#ffffff"} onChange={(e) => onPick(e.target.value)} /></label>}
    </div></fieldset>
  );
}
export function Slider({ label, value, min = 0, max = 1, onChange }: { label: string; value: number; min?: number; max?: number; onChange: (v: number) => void }) {
  const id = useId();
  return <div className="slider"><label htmlFor={id}>{label}</label><input id={id} type="range" min={min} max={max} step={0.02} value={value} style={{ "--at": `${((value - min) / (max - min)) * 100}%` } as React.CSSProperties} onChange={(e) => onChange(+e.target.value)} /></div>;
}
export function Tabs<T extends string>({ items, value, onPick, label }: { items: { id: T; name: string; icon?: string }[]; value: T; onPick: (id: T) => void; label: string }) {
  return <div className="tabs" role="group" aria-label={label}>{items.map((t) => <button type="button" key={t.id} aria-pressed={t.id === value} onClick={() => { sound.play("tap"); onPick(t.id); }}>{t.icon && <Icon name={t.icon} size={22} />}<span>{t.name}</span></button>)}</div>;
}
/** A framed window over the game. Uses the browser's own dialog for focus and Escape. */
export function Dialog({ title, onClose, children }: { title: string; onClose: () => void; children: ReactNode }) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => { const d = ref.current; d?.showModal(); return () => d?.close(); }, []);
  return <dialog ref={ref} className="frame dialog" aria-label={title} onCancel={(e) => { e.preventDefault(); onClose(); }} onClick={(e) => e.target === ref.current && onClose()}><div className="inner"><header><h2>{title}</h2><Round icon="close" label="Close" onClick={onClose} /></header>{children}</div></dialog>;
}
const DUST = Array.from({ length: 34 }, (_, i) => ({ left: `${(i * 61.8) % 100}%`, top: `${(i * 38.2 + (i % 5) * 9) % 100}%`, "--s": 0.5 + ((i * 7) % 10) / 8, animationDelay: `${-(i * 0.37) % 4}s` }) as React.CSSProperties);
export const Dust = () => <div className="dust" aria-hidden="true">{DUST.map((s, i) => <i key={i} style={s} />)}</div>;

/** Some places that embed the game silently block form submission, so buttons and Enter call the action themselves. */
export function Form({ className, action, children }: { className?: string; action: () => void; children: ReactNode }) {
  return <form className={className} onSubmit={(e) => e.preventDefault()} onKeyDown={(e) => { const t = e.target as HTMLElement; if (e.key === "Enter" && !e.nativeEvent.isComposing && t.tagName === "INPUT") { e.preventDefault(); action(); } }}>{children}</form>;
}
