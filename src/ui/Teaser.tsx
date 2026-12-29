import type { CSSProperties, ReactNode } from "react";
import type { UpcomingUniverse } from "@/universes/types";

/** A layer of the drawing. Higher depth slides further with the pointer. */
const Layer = ({ depth, children }: { depth: number; children: ReactNode }) => <g className="layer" style={{ "--d": depth } as CSSProperties}>{children}</g>;
const spread = (n: number, f: (i: number, a: number, b: number) => ReactNode) => Array.from({ length: n }, (_, i) => f(i, (i * 0.618034) % 1, (i * 0.754878) % 1));
const Star = ({ x, y, r }: { x: number; y: number; r: number }) => <path transform={`translate(${x} ${y}) scale(${r})`} d="M0-1 .16-.16 1 0 .16.16 0 1-.16.16-1 0-.16-.16z" />;

function Galaxy() {
  return <>
    <defs><linearGradient id="ga-sky" x2=".3" y2="1"><stop stopColor="#0d0a38" /><stop offset=".5" stopColor="#3f2a9c" /><stop offset="1" stopColor="#e07be0" /></linearGradient><linearGradient id="ga-pl" x2="1" y2="1"><stop stopColor="#ffd0f4" /><stop offset=".5" stopColor="#c67af0" /><stop offset="1" stopColor="#4f3ac0" /></linearGradient><linearGradient id="ga-holo" x2="1" y2="1"><stop stopColor="#a8fff0" /><stop offset=".35" stopColor="#c8b0ff" /><stop offset=".7" stopColor="#ffb0e8" /><stop offset="1" stopColor="#fff4a8" /></linearGradient></defs>
    <rect width="300" height="430" fill="url(#ga-sky)" />
    <Layer depth={3}><g fill="#fff">{spread(46, (i, a, b) => i % 4 ? <circle key={i} cx={a * 300} cy={b * 330} r={0.8 + (i % 3) * 0.5} /> : <g key={i} className="lit" style={{ animationDelay: `${i * 0.2}s` }}><Star x={a * 300} y={b * 300} r={3 + (i % 5)} /></g>)}</g></Layer>
    <Layer depth={9}><g transform="translate(182 118) rotate(-16)"><path fill="none" stroke="#fff0a8" strokeWidth="7" d="M-60-6c-40 8-50 20-34 26 28 10 160-8 188-28 14-12-2-20-36-16" opacity=".75" /><circle r="62" fill="url(#ga-pl)" /><path fill="#fff" opacity=".25" d="M-60-14q60 20 119-8l3 14q-62 26-122 6zM-52 26q54 16 106-6l-6 16q-46 16-92 2z" /><path fill="none" stroke="#ffe08a" strokeWidth="7" strokeLinecap="round" d="M-94 20c28 10 160-8 188-28" /></g><circle cx="52" cy="72" r="18" fill="#8fe8ff" /><circle cx="46" cy="66" r="5" fill="#fff" opacity=".6" /></Layer>
    <Layer depth={14}><g transform="translate(0 -62)"><path fill="#2b1c78" d="M0 520V322q80-34 160-16t140-10v224z" />{[[40, 316, 26], [92, 304, 18], [262, 298, 28]].map(([x, y, r]) => <g key={x}><path fill="#8f7af0" d={`M${x - r} ${y}a${r} ${r} 0 0 1 ${r * 2} 0z`} /><path fill="#fff" opacity=".35" d={`M${x - r * 0.7} ${y - 4}a${r} ${r} 0 0 1 ${r * 0.7}-${r * 0.75}l2 5a${r} ${r} 0 0 0-${r * 0.5} ${r * 0.65}z`} /><path fill="#ffe08a" className="lit" d={`M${x - 5} ${y}v-9h10v9z`} /><path stroke="#ffb0e8" strokeWidth="3" d={`M${x} ${y - r}v-14`} /><circle cx={x} cy={y - r - 16} r="4" fill="#ffe08a" /></g>)}<path fill="#1c1260" d="M0 520v-152q90-30 170-10t130-14v176z" /></g></Layer>
    <Layer depth={22}><g transform="translate(150 288)"><ellipse cy="30" rx="66" ry="14" fill="#7a68ea" /><ellipse cy="24" rx="66" ry="14" fill="#c8bcff" /><g className="hover"><path fill="url(#ga-holo)" d="M-14-96q14 10 28 0l4 34q30 38 40 78-58 20-116 0 10-40 40-78z" /><path fill="#fff" opacity=".55" d="M-8-58q-22 38-30 72l10 3q6-40 24-74zM12-58q18 36 22 74l-10 3q-4-42-16-76z" /><path fill="#fff4a8" d="M-19-66h38v7h-38z" /><g fill="#fff"><Star x={-20} y={-6} r={7} /><Star x={18} y={-22} r={6} /><Star x={4} y={8} r={8} /></g></g></g></Layer>
    <g className="react">{spread(5, (i, a, b) => <g key={i} className="comet" style={{ animationDelay: `${i * 0.9}s` }}><path fill="#fff4c8" d={`M${20 + a * 200} ${20 + b * 150}l74-34-66 44z`} opacity=".8" /><g fill="#fff"><Star x={22 + a * 200} y={24 + b * 150} r={9} /></g></g>)}</g>
  </>;
}

const SCENES = { planet: Galaxy };
/** An original drawing of a world that is still to be made. It moves, but it never pretends to be a way in. */
export function Teaser({ motif }: { motif: UpcomingUniverse["motif"] }) { const Scene = SCENES[motif]; return <svg className="teaser" viewBox="0 0 300 430" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><Scene /></svg>; }
