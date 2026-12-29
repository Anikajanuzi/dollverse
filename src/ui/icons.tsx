/** Hand-drawn icon set. Two tones: `a` is the light fill, `b` the shade; lines use the ink colour. */
const P: Record<string, React.ReactNode> = {
  wardrobe: <><path className="a" d="M12 14c0-3 1-4 3-5M4 30c-2-2 0-4 3-6l9-7 9 7c3 2 5 4 3 6z" /><path className="l" d="M16 17v-3c0-2 4-2 4-5a4 4 0 0 0-8 0" /></>,
  creator: <><circle className="a" cx="16" cy="17" r="10" /><path className="b" d="M5 18C3 6 10 3 16 3s14 3 11 15c-1-5-4-7-6-8-4 3-10 3-13 3-2 1-3 3-3 5z" /><circle className="d" cx="12" cy="18" r="1.6" /><circle className="d" cx="20" cy="18" r="1.6" /><path className="l" d="M13 23c2 1.6 4 1.6 6 0" /></>,
  poses: <><circle className="a" cx="16" cy="6" r="4" /><path className="b" d="M16 11c-4 0-4 6-5 9h10c-1-3-1-9-5-9z" /><path className="a" d="M11 20h10l4 6H7z" /><path className="l" d="M12 13 5 9M20 13l7-5M13 26v5M19 26v5" /></>,
  rooms: <><path className="a" d="M4 29V14C4 7 9 3 16 3s12 4 12 11v15z" /><path className="b" d="M10 29V16c0-4 2-7 6-7s6 3 6 7v13z" /><circle className="a" cx="19" cy="20" r="1.4" /><path className="l" d="M2 29h28" /></>,
  outfits: <><path className="a" d="M7 4h18v26l-9-6-9 6z" /><path className="b" d="m16 8 2 4 4 .5-3 3 .8 4.2L16 17.6l-3.8 2.1.8-4.2-3-3 4-.5z" /></>,
  gallery: <><rect className="b" x="8" y="4" width="20" height="22" rx="2" transform="rotate(8 18 15)" /><rect className="a" x="4" y="6" width="20" height="23" rx="2" /><rect className="b" x="7" y="9" width="14" height="13" /></>,
  worlds: <><circle className="a" cx="16" cy="16" r="9" /><path className="l" d="M3 21c4 3 24-6 26-12" /><path className="b" d="m26 20 1 3 3 1-3 1-1 3-1-3-3-1 3-1z" /></>,
  undo: <path className="l" d="M12 8 5 14l7 6M6 14h12a7 7 0 0 1 0 14h-5" />,
  redo: <path className="l" d="m20 8 7 6-7 6M26 14H14a7 7 0 0 0 0 14h5" />,
  camera: <><path className="a" d="M3 10h6l3-4h8l3 4h6v17H3z" /><circle className="b" cx="16" cy="18" r="6" /><circle className="a" cx="16" cy="18" r="2.6" /></>,
  sound: <><path className="a" d="M4 12h6l8-7v22l-8-7H4z" /><path className="l" d="M22 11c3 3 3 7 0 10M25 7c6 5 6 13 0 18" /></>,
  mute: <><path className="a" d="M4 12h6l8-7v22l-8-7H4z" /><path className="l" d="m22 12 8 8M30 12l-8 8" /></>,
  account: <><path className="a" d="M4 13 9 5l7 7 7-7 5 8-3 14H7z" /><circle className="b" cx="16" cy="19" r="3" /></>,
  save: <><path className="a" d="M16 28C2 18 4 6 11 6c3 0 5 3 5 3s2-3 5-3c7 0 9 12-5 22z" /><path className="l" d="M16 12v9M11.5 16.500h9" /></>,
  close: <path className="l" d="m8 8 16 16M24 8 8 24" />,
  plus: <path className="l" d="M16 6v20M6 16h20" />,
  minus: <path className="l" d="M6 16h20" />,
  twirl: <><path className="l" d="M26 12a11 11 0 1 0 1 7" /><path className="b" d="m21 12 7 1 1-7z" /></>,
  walk: <><path className="a" d="M3 8c5 2 6 8 14 11 5 2 10 1 12 3v4H12C6 24 4 18 3 8z" /><path className="b" d="M4 19h3l1 9H5z" /></>,
  magic: <><path className="l" d="M5 28 18 15" /><path className="a" d="m21 3 2 6 6 2-6 2-2 6-2-6-6-2 6-2z" /><path className="b" d="m8 6 1 3 3 1-3 1-1 3-1-3-3-1 3-1z" /></>,
  trash: <><path className="a" d="M7 10h18l-2 19H9z" /><path className="l" d="M4 9h24M12 9V5h8v4" /></>,
  lock: <><rect className="a" x="6" y="14" width="20" height="15" rx="4" /><path className="l" d="M10 14v-4a6 6 0 0 1 12 0v4" /><circle className="b" cx="16" cy="21" r="2.500" /></>,
  view: <><path className="a" d="M2 16c7-11 21-11 28 0-7 11-21 11-28 0z" /><circle className="b" cx="16" cy="16" r="5" /></>,
  download: <path className="l" d="M16 4v16m-7-6 7 7 7-7M5 27h22" />,
  dresses: <><path className="a" d="M11 4h10l-1 10 7 15H5l7-15z" /><path className="b" d="M11.500 13h9v3h-9z" /></>,
  tops: <path className="a" d="m11 5-8 5 3 7 4-2v13h12V15l4 2 3-7-8-5c-2 4-8 4-10 0z" />,
  bottoms: <path className="a" d="M9 4h14l3 24h-7l-3-14-3 14H6z" />,
  outerwear: <><path className="a" d="M11 4 4 9l1 19h22l1-19-7-5-5 6z" /><path className="l" d="M16 10v18" /></>,
  shoes: <><path className="a" d="M3 8c5 2 6 8 14 11 5 2 10 1 12 3v4H12C6 24 4 18 3 8z" /><path className="b" d="M4 19h3l1 9H5z" /></>,
  jewelry: <><path className="l" d="M5 5c1 11 5 14 11 14S26 16 27 5" /><path className="b" d="m16 17 5 5-5 7-5-7z" /></>,
  bags: <><path className="l" d="M10 13c0-10 12-10 12 0" /><path className="a" d="M5 13h22l-2 15H7z" /><circle className="b" cx="16" cy="18" r="2" /></>,
  accessories: <><path className="a" d="M16 16C10 8 4 8 4 11v10c0 3 6 3 12-5zM16 16c6-8 12-8 12-5v10c0 3-6 3-12-5z" /><circle className="b" cx="16" cy="16" r="3" /></>,
  glasses: <><path className="l" d="M2 13 5 9M30 13l-3-4M13 16c1-2 5-2 6 0" /><rect className="a" x="2" y="12" width="11.500" height="9" rx="3" /><rect className="a" x="18.500" y="12" width="11.500" height="9" rx="3" /></>,
  piercings: <><path className="l" d="M12 11a8 8 0 1 0 8 0" /><circle className="b" cx="16" cy="9" r="4.500" /></>,
  fantasy: <><path className="a" d="M15 17C10 4 2 3 3 11c0 5 6 6 12 6zM17 17C22 4 30 3 29 11c0 5-6 6-12 6z" /><path className="b" d="M15 18c-6 0-9 4-7 8s7-1 7-8zM17 18c6 0 9 4 7 8s-7-1-7-8z" /></>,
};
export function Icon({ name, size = 26 }: { name: string; size?: number }) { return <svg className="icon" viewBox="0 0 32 32" width={size} height={size} aria-hidden="true">{P[name]}</svg>; }

export function Motif({ kind }: { kind: "heels" | "bat" | "shell" | "planet" }) {
  return (
    <svg viewBox="0 0 100 100" aria-hidden="true" className="motif">
      {kind === "heels" && <path d="M14 28c16 4 20 30 44 40 14 6 28 4 30 12v8H42C28 78 22 58 18 48l4 40h-6z" />}
      {kind === "bat" && <path d="M50 40c-4-8-8-10-10-16 0 8-4 12-8 12C22 30 10 32 4 42c10-2 14 4 14 14 8-6 16-2 20 8 4-4 8-2 12 10 4-12 8-14 12-10 4-10 12-14 20-8 0-10 4-16 14-14-6-10-18-12-28-6-4 0-8-4-8-12-2 6-6 8-10 16z" />}
      {kind === "shell" && <path d="M50 84 40 92h20zM50 82C30 80 10 62 10 44c6 0 10 2 12 6-2-12 2-22 10-28 6 4 8 10 8 18 0-12 4-22 10-28 6 6 10 16 10 28 0-8 2-14 8-18 8 6 12 16 10 28 2-4 6-6 12-6 0 18-20 36-40 38z" />}
      {kind === "planet" && <><circle cx="50" cy="50" r="24" /><path fill="none" stroke="currentColor" strokeWidth="5" d="M24 58C6 70 4 80 22 76c22-4 56-26 68-42 8-12-4-14-20-6" /></>}
    </svg>
  );
}
