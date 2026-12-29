import type { CSSProperties, ReactNode } from "react";
import type { UpcomingUniverse } from "@/universes/types";

/** A layer of the drawing. Higher depth slides further with the pointer. */
const Layer = ({ depth, children }: { depth: number; children: ReactNode }) => <g className="layer" style={{ "--d": depth } as CSSProperties}>{children}</g>;
const spread = (n: number, f: (i: number, a: number, b: number) => ReactNode) => Array.from({ length: n }, (_, i) => f(i, (i * 0.618034) % 1, (i * 0.754878) % 1));
const Star = ({ x, y, r }: { x: number; y: number; r: number }) => <path transform={`translate(${x} ${y}) scale(${r})`} d="M0-1 .16-.16 1 0 .16.16 0 1-.16.16-1 0-.16-.16z" />;
const Fish = ({ a, b }: { a: string; b: string }) => <><path fill={b} d="m-12 0-11-9c3 6 3 12 0 18z" /><path fill={a} d="M-14 0C-6-12 10-12 17 0 10 12-6 12-14 0z" /><path fill={b} d="M-2-9c4-7 9-7 12-5-2 2-4 5-4 7zM0-8c4 5 4 11 0 16l5-1c4-5 4-10 0-14z" /><circle cx="11" cy="-2" r="1.8" fill="#123" /></>;

function Ocean() {
  const tower = (x: number, y: number, h: number, w: number, c: string, s = "#ff9fc8") => <g key={x}><path fill={c} d={`M${x - w} ${y + h}V${y}h${w * 2}v${h}z`} /><path fill={s} d={`M${x - w - 6} ${y + 2}C${x - w - 10} ${y - w * 1.2} ${x - 6} ${y - w * 2.2} ${x} ${y - w * 2.9} ${x + 6} ${y - w * 2.2} ${x + w + 10} ${y - w * 1.2} ${x + w + 6} ${y + 2}z`} /><path fill="none" stroke="#fff" strokeOpacity=".65" strokeWidth="2" d={`M${x} ${y - w * 2.6}V${y}M${x - w * 0.55} ${y}q-2-${w * 1.1} ${w * 0.4}-${w * 1.9}M${x + w * 0.55} ${y}q2-${w * 1.1}-${w * 0.4}-${w * 1.9}`} /><circle cx={x} cy={y - w * 3} r="5" fill="#fffbe8" /><path className="lit" fill="#fff6b8" d={`M${x - 6} ${y + 34}v-14q6-10 12 0v14z`} /></g>;
  return <>
    <defs><linearGradient id="oc-sea" x2="0" y2="1"><stop stopColor="#aef6ee" /><stop offset=".4" stopColor="#2fb4c8" /><stop offset="1" stopColor="#0b3f7e" /></linearGradient><linearGradient id="oc-ray" x2="0" y2="1"><stop stopColor="#fff" stopOpacity=".5" /><stop offset="1" stopColor="#fff" stopOpacity="0" /></linearGradient></defs>
    <rect width="300" height="430" fill="url(#oc-sea)" />
    <Layer depth={4}><g className="rays" fill="url(#oc-ray)"><path d="M40-10h34L20 330h-80zM120-10h26l30 330h-80zM210-10h40l100 330h-90z" /></g></Layer>
    <Layer depth={8}><g opacity=".95">{tower(70, 206, 130, 18, "#8fdfe6", "#c9a4ee")}{tower(232, 196, 140, 19, "#8fdfe6", "#c9a4ee")}{tower(110, 166, 170, 22, "#c6f2f0")}{tower(194, 170, 166, 21, "#c6f2f0")}{tower(152, 128, 210, 28, "#eafcf6", "#ff8fbc")}<path fill="#fff6e8" d="M126 336v-40q26-42 52 0v40z" /><path fill="#1f7fa8" d="M136 336v-34q16-28 32 0v34z" /></g></Layer>
    <Layer depth={14}><g transform="translate(0 -62)"><path fill="#ffe2bd" d="M0 520V336q60-22 140-8t160-8v200z" /><path fill="#f7c99c" d="M0 520v-150q90-22 170-4t130-6v160z" />{[[24, "#ff7f98"], [276, "#ff9f6a"], [250, "#d98af0"]].map(([x, c], i) => <path key={i} className="sway" style={{ animationDelay: `${-i}s` }} stroke={c as string} strokeWidth="9" strokeLinecap="round" fill="none" d={`M${x} 388V330m0 34-20-22v-22m20 26 18-20v-20m-18 24V296`} />)}</g></Layer>
    <Layer depth={22}><g transform="translate(150 296)"><path fill="#ff9cc0" d="M-54 0C-66-44-34-68-28-62c4-16 18-18 28-8 10-10 24-8 28 8 6-6 38 18 26 62z" /><path stroke="#fff" strokeOpacity=".7" strokeWidth="3" fill="none" d="M0-4v-62M-16-4l-12-54M16-4l12-54M-32-4l-16-38M32-4l16-38" /><path fill="#ffc6da" d="M-56 0h112c-6 26-30 32-56 32S-50 26-56 0z" /><ellipse cy="2" rx="48" ry="9" fill="#d65f92" /><circle cy="-8" r="15" fill="#fffaf0" /><circle cx="-5" cy="-13" r="5" fill="#fff" /></g></Layer>
    <g className="react">{spread(5, (i, a, b) => <g key={i} transform={`translate(${40 + a * 220} ${70 + b * 230}) scale(${(i % 2 ? -1 : 1) * (0.7 + 0.12 * i)} ${0.7 + 0.12 * i})`}><g className="swim" style={{ animationDelay: `${-i * 0.7}s` }}><Fish a={["#ffd36b", "#ff8fb8", "#b7f0a8"][i % 3]} b={["#ff9a5a", "#d95fa8", "#4fbf9a"][i % 3]} /></g></g>)}{spread(14, (i, a, b) => <circle key={`b${i}`} className="bubble" style={{ animationDelay: `${-i * 0.6}s` }} cx={12 + a * 276} cy={120 + b * 300} r={3 + (i % 4) * 2.4} fill="#fff" fillOpacity=".22" stroke="#fff" strokeWidth="1.4" />)}</g>
  </>;
}

const SCENES = { shell: Ocean };
/** An original drawing of a world that is still to be made. It moves, but it never pretends to be a way in. */
export function Teaser({ motif }: { motif: UpcomingUniverse["motif"] }) { const Scene = SCENES[motif]; return <svg className="teaser" viewBox="0 0 300 430" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><Scene /></svg>; }
