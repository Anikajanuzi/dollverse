import { sound } from "@/audio/sound";
import { pet, wave, type Act, type Thing } from "@/engine/things";

const FLOOR = -0.14, { ease, hop } = wave;
const LEFT = { at: [-1.5, FLOOR, -0.72], narrow: [-0.5, FLOOR, -1.65], yaw: 0.35 } satisfies Partial<Thing>;
const RIGHT = { at: [1.55, FLOOR, -0.85], narrow: [0.52, FLOOR, -1.75], yaw: -0.35 } satisfies Partial<Thing>;
const PET = { at: [1.0, 0, 0.3], narrow: [0.27, 0, 0.9], yaw: -0.35, narrowScale: 0.78 } satisfies Partial<Thing>;
const NEAR = { at: [-1.12, 0, 0.18], narrow: [-0.33, 0, 0.88], yaw: 0.35 } satisfies Partial<Thing>;
const ABOVE = { at: [-1.18, 1.8, -1.1], narrow: [-0.42, 1.84, -1.1], narrowScale: 0.8 } satisfies Partial<Thing>;
/** Seconds into an answer that lasts `n`, or 0 when at rest. */
const now = (since: number, n: number) => (since < n ? since : 0);
/** Rises, holds and settles again over an answer that lasts `n` seconds. */
const swell = (since: number, n: number, quick = 2) => (since < n ? ease(Math.min(1, since * quick)) * ease(Math.min(1, (n - since) * quick)) : 0);
const PINK = "#ff8fd0", MINT = "#8fffc0", GOLD = "#ffe08a";

const petted = pet({ tail: 2, ears: true }), perched = pet({ tail: 3 }), wobble = pet({ tail: 1.2 });
/** Flies on the spot; a pat makes the bat loop and flap faster. */
const flutter = (a: Act) => {
  petted(a); const k = swell(a.since, 4, 2), s = a.t * (a.calm ? 2 : 9) + now(a.since, 4) * 14, f = Math.sin(s) * (a.calm ? 0.15 : 0.5);
  a.part("wingL").rotation.z = f; a.part("wingR").rotation.z = -f; a.root.position.y += 0.10 + 0.035 * Math.sin(a.t * 1.7) + 0.12 * k;
};
/** Pours bubbles upward: a few at rest, plenty when touched. */
const bubble = ({ part, since, t }: Act, lasts: number, y0: number, top: number, wide: number) => {
  const on = since < lasts;
  for (let i = 0; i < 9; i++) {
    const b = part(`bubble${i}`), q = ((on ? since * 0.55 : t * 0.16) + i / 9) % 1; b.visible = on ? since > i * 0.1 : i % 3 === 0;
    b.position.set(Math.sin(i * 2.4 + q * 3) * wide * (0.5 + 0.5 * q), y0 + q * top * (on ? 1 : 0.45), Math.cos(i * 1.7 + q * 3) * wide * 0.7); b.scale.setScalar(Math.max(0.001, Math.min(1, q * 6) * Math.min(1, (1 - q) * 10)));
  }
};

const ROOMS: Record<"hall" | "lab" | "crypt" | "yard" | "cafe" | "ball", Thing[]> = {
  hall: [
    { id: "batty", name: "Pet the baby bat", ...PET, scale: 1.08, shadow: 0.2, lasts: 4, move: flutter, burst: { shape: "heart", color: PINK, from: [0, 0.62, 0.08] }, onTap: () => sound.voice("squeak") },
    {
      id: "locker", name: "Open the haunted locker", ...LEFT, scale: 0.98, narrowScale: 0.72, shadow: 0.34, lasts: 5, burst: { shape: "star", color: "#ffffff", from: [0, 0.9, 0.35] }, onTap: () => sound.voice("boo"),
      move: ({ part, since, t }) => {
        const k = swell(since, 5, 2.4), g = part("ghost"), y0 = (g.userData.y0 ??= g.position.y) as number, z0 = (g.userData.z0 ??= g.position.z) as number;
        part("door").rotation.y = -1.95 * k + (since > 5 ? 0.03 * hop(((t * 0.21) % 1) * 8) * Math.sin(t * 60) : 0); g.visible = k > 0.05;
        const out = ease(Math.max(0, k * 1.5 - 0.5)); g.position.set(0.05 * Math.sin(now(since, 5) * 2.6) * out, y0 + 0.30 * out + 0.02 * Math.sin(t * 3), z0 + 0.24 * out); g.scale.setScalar(0.55 + 0.45 * out); g.rotation.z = 0.12 * out * Math.sin(now(since, 5) * 5);
      },
    },
    {
      id: "skull", name: "Make the skull giggle", ...NEAR, scale: 0.95, shadow: 0.17, lasts: 3, burst: { shape: "note", color: PINK, from: [0, 0.38, 0.1] }, onTap: () => sound.chime([24, 27, 24, 28, 24, 29, 26, 31], 0.11, 0.09),
      move: ({ part, since, t }) => { const k = swell(since, 3, 4), s = now(since, 3), h = part("head"), y0 = (h.userData.y0 ??= h.position.y) as number, c = Math.abs(Math.sin(s * 14)) * k; h.position.y = y0 + 0.035 * c; h.rotation.set(-0.16 * c, 0.14 * Math.sin(t * 0.6) * (1 - k), 0.12 * k * Math.sin(s * 7)); part("jaw").rotation.x = 0.10 * c; },
    },
    {
      id: "bell", name: "Ring the midnight bell", ...ABOVE, lasts: 5, burst: { shape: "star", color: GOLD, from: [0, 0.1, 0.12] }, onTap: () => sound.chime([5, 5, 5], 0.7, 0.16),
      move: ({ part, since, t }) => { const k = since < 5 ? Math.exp(-since * 0.6) : 0, s = now(since, 5); part("swing").rotation.z = 0.02 * Math.sin(t) + 0.55 * k * Math.sin(s * 4.5); part("clap").rotation.z = 0.02 * Math.sin(t) + 0.8 * k * Math.sin(s * 4.5 - 0.6); },
    },
  ],
  lab: [
    { id: "slimeling", name: "Tickle the slime", ...PET, scale: 1.2, shadow: 0.2, lasts: 4, move: (a) => { wobble(a); const w = 0.05 * Math.sin(a.t * 2.4) + 0.12 * swell(a.since, 4, 3) * Math.sin(now(a.since, 4) * 13); a.root.children.forEach((c) => c.scale.set(1 - w * 0.5, 1 + w, 1 - w * 0.5)); }, burst: { shape: "heart", color: MINT, from: [0, 0.3, 0.05] }, onTap: () => sound.chime([12, 15, 11, 17], 0.12, 0.12) },
    {
      id: "cauldron", name: "Stir the cauldron", ...LEFT, at: [-1.74, FLOOR, -0.8], scale: 1.15, narrowScale: 0.74, shadow: 0.34, lasts: 7, burst: { shape: "star", color: MINT, from: [0, 0.6, 0.1] }, onTap: () => sound.chime([14, 17, 13, 19, 16, 21, 18, 24], 0.18, 0.09),
      move: (a) => { bubble(a, 7, 0.47, 0.95, 0.15); a.part("spoon").rotation.y += a.dt * ((a.t ? 0.25 : 0) + 5 * swell(a.since, 7, 1.4)); },
    },
    {
      id: "plant", name: "Feed the snapping plant", ...RIGHT, scale: 1.2, narrowScale: 0.8, shadow: 0.24, lasts: 3.2, burst: { shape: "heart", color: PINK, from: [0.05, 0.85, 0.2] }, onTap: () => sound.chime([19, 12, 19, 12, 24], 0.2, 0.1),
      move: ({ part, since, t }) => {
        const k = swell(since, 3.2, 4), s = now(since, 3.2), open = 0.20 + 0.05 * Math.sin(t * 1.3) + k * (0.35 * Math.abs(Math.sin(s * 7.8)) - 0.12), top = part("top"), low = part("low"), stem = part("stem");
        top.rotation.x = -open; low.rotation.x = open * 0.45; const lean = 0.05 * Math.sin(t * 1.1) + 0.10 * k * Math.sin(s * 3.9); stem.rotation.z = lean; for (const q of [top, low]) { const x0 = (q.userData.x0 ??= q.position.x) as number; q.position.x = x0 - lean * 0.44; q.rotation.z = lean; }
      },
    },
    {
      id: "plasma", name: "Touch the lightning ball", ...NEAR, scale: 1.05, shadow: 0.14, lasts: 4, burst: { shape: "star", color: "#e0b0ff", from: [0, 0.32, 0.15] }, onTap: () => sound.play("sparkle"),
      move: ({ part, since, t, calm }) => { const k = swell(since, 4, 3); for (let i = 0; i < 8; i++) { const a = part(`arc${i}`), f = calm ? 1 : Math.sin(t * (7 + i) + i * 2) ; a.visible = k > 0.2 || i % 2 === 0; a.rotation.y = t * (i % 2 ? 0.8 : -0.6) + i; a.rotation.x = 0.4 * Math.sin(t * 1.4 + i); a.scale.setScalar(0.86 + 0.10 * f + 0.06 * k); } },
    },
  ],
  crypt: [
    {
      id: "musicbox", name: "Wind up the bone ballerina", ...NEAR, scale: 1.12, shadow: 0.17, lasts: 8, burst: { shape: "note", color: PINK, from: [0, 0.45, 0.08] }, onTap: () => sound.chime([24, 28, 31, 28, 24, 28, 31, 36, 35, 31, 28, 31], 0.26, 0.08),
      move: ({ part, since, dt }) => { const k = swell(since, 8, 1.4), s = part("spin"), y0 = (s.userData.y0 ??= s.position.y) as number; s.rotation.y += dt * 3.2 * k; s.position.y = y0 + 0.012 * k * Math.abs(Math.sin(now(since, 8) * 6)); part("key").rotation.x -= dt * 4 * k; },
    },
    {
      id: "spider", name: "Say hello to the spider", ...ABOVE, scale: 1.15, lasts: 4.5, burst: { shape: "heart", color: PINK, from: [0, -0.3, 0.12] }, onTap: () => sound.chime([29, 33, 36, 33], 0.12, 0.08),
      move: ({ part, since, t }) => { const k = swell(since, 4.5, 1.6), s = now(since, 4.5), w = 0.08 * Math.sin(t * 2) + 0.35 * k * Math.sin(s * 11), d = part("drop"), y = 0.03 * Math.sin(t * 0.9) - 0.34 * k + 0.05 * k * Math.sin(s * 8); for (const [n, sg] of [["drop", 0], ["base", 0], ["legsL", 1], ["legsR", -1]] as const) { const q = part(n), y0 = (q.userData.y0 ??= q.position.y) as number; q.position.y = y0 + y; if (sg) q.rotation.z = sg * w; } d.rotation.z = 0; },
    },
    {
      id: "jackbox", name: "Pop the jack-in-the-box", ...RIGHT, scale: 1.25, narrowScale: 0.8, shadow: 0.26, lasts: 5, burst: { shape: "star", color: GOLD, from: [0, 0.6, 0.1] }, onTap: () => sound.play("unlock"),
      move: ({ part, since, t }) => {
        const s = now(since, 5), up = since < 5 ? ease(Math.min(1, s * 5)) * ease(Math.min(1, (5 - s) * 2.4)) : 0, spring = Math.exp(-s * 1.1) * up, d = part("doll");
        part("lid").rotation.x = -2.0 * up; part("crank").rotation.x = s * 5 * up; d.visible = up > 0.03; d.scale.set(1, Math.max(0.15, up * (1.35 + 0.35 * spring * Math.sin(s * 15))), 1); d.scale.x = d.scale.z = 1; d.rotation.z = 0.28 * spring * Math.sin(s * 9) + 0.04 * up * Math.sin(t * 2);
      },
    },
  ],
  yard: [
    { id: "raven", name: "Stroke the raven", ...RIGHT, scale: 1.12, narrowScale: 0.78, shadow: 0.26, lasts: 4, burst: { shape: "heart", color: "#c8a8ff", from: [0, 0.85, 0.1] }, onTap: () => sound.voice("caw"),
      move: (a) => { perched(a); a.root.position.y = a.home.y; a.part("base").scale.setScalar(1); const k = swell(a.since, 4, 3), f = k * (0.5 + 0.5 * Math.sin(now(a.since, 4) * 16)); a.part("wingL").rotation.z = 1.1 * f; a.part("wingR").rotation.z = -1.1 * f; } },
    {
      id: "hand", name: "Give the hand a high five", ...NEAR, scale: 1.0, shadow: 0, lasts: 3, burst: { shape: "star", color: MINT, from: [0, 0.42, 0.06] }, onTap: () => sound.chime([19, 26, 31], 0.09, 0.12),
      move: ({ part, since, t }) => { const k = swell(since, 3, 4), s = now(since, 3), a = part("arm"), y0 = (a.userData.y0 ??= a.position.y) as number; a.position.y = y0 - 0.05 + 0.02 * Math.sin(t * 1.2) + 0.07 * k; a.rotation.z = 0.10 * Math.sin(t * 1.6) + 0.42 * k * Math.sin(s * 9); a.rotation.x = -0.35 * hop(s / 0.4); },
    },
    {
      id: "jackolantern", name: "Peek inside the pumpkin", ...LEFT, at: [-1.74, FLOOR, -0.8], scale: 1.15, narrowScale: 0.76, shadow: 0.34, lasts: 5, burst: { shape: "star", color: "#ffc060", from: [0, 0.6, 0.1] }, onTap: () => sound.chime([17, 21, 24, 29], 0.12, 0.1),
      move: ({ part, since, t }) => { const k = swell(since, 5, 2), s = now(since, 5), p = part("sprite"), y0 = (p.userData.y0 ??= p.position.y) as number; part("lid").rotation.x = -1.35 * k; p.visible = k > 0.1; p.position.y = y0 + 0.26 * ease(Math.max(0, k * 1.5 - 0.5)) + 0.02 * k * Math.sin(s * 6); p.rotation.y = 0.5 * k * Math.sin(s * 3); p.scale.setScalar(0.9 + 0.05 * Math.sin(t * 12)); },
    },
    {
      id: "ghosty", name: "Play peekaboo with the ghost", ...ABOVE, at: [-1.12, 1.62, -0.9], narrow: [-0.42, 1.8, -1.0], scale: 1.1, lasts: 4.5, burst: { shape: "heart", color: "#e8d8ff", from: [0, 0.1, 0.14] }, onTap: () => sound.voice("boo"),
      move: ({ part, since, root, home, t }) => { const k = swell(since, 4.5, 2.4), s = now(since, 4.5), hide = since < 4.5 ? hop((s - 0.5) / 1.3) : 0; root.position.y = home.y + 0.05 * Math.sin(t * 1.3) + 0.06 * k; part("body").rotation.z = 0.06 * Math.sin(t * 0.9) + 0.16 * k * Math.sin(s * 4); part("body").rotation.y = 0; const l = part("armL"), r = part("armR"); l.rotation.set(0, -1.5 * hide, 0.25 * Math.sin(t * 2) + 0.7 * hide + 0.5 * k * Math.sin(s * 9)); r.rotation.set(0, 1.5 * hide, -0.25 * Math.sin(t * 2) - 0.7 * hide - 0.5 * k * Math.sin(s * 9)); },
    },
  ],
  cafe: [
    {
      id: "jukebox", name: "Start the coffin jukebox", ...LEFT, scale: 1.05, narrowScale: 0.74, shadow: 0.32, lasts: 7.2, burst: { shape: "note", color: PINK, from: [0, 1.1, 0.25] }, onTap: () => sound.beat(),
      move: ({ part, since, dt, t, root }) => { const k = swell(since, 7.2, 2), s = now(since, 7.2); part("disc").rotation.z -= dt * 5 * k; for (let i = 0; i < 5; i++) part(`bar${i}`).scale.y = 0.6 + 0.15 * Math.sin(t + i) + k * 2.0 * Math.abs(Math.sin(s * (5 + i * 1.3) + i)); root.rotation.z = 0.018 * k * Math.sin(s * 6.98); },
    },
    {
      id: "cupcake", name: "Wink at the cupcake", ...NEAR, scale: 1.1, shadow: 0.16, lasts: 3, burst: { shape: "heart", color: MINT, from: [0, 0.45, 0.06] }, onTap: () => sound.chime([28, 33], 0.16, 0.1),
      move: ({ part, since, t }) => { const s = now(since, 3), e = part("eye"), look = since < 3 ? 0 : 0.45 * Math.sin(t * 0.7), blink = Math.max(((t * 0.23) % 1) > 0.965 ? 1 : 0, since < 3 ? Math.max(hop((s - 0.15) / 0.55), hop((s - 1.1) / 0.4)) : 0); e.rotation.y = look; e.rotation.x = 0.1 * Math.sin(t * 0.5); part("shut").rotation.x = -0.75 + 1.55 * blink; },
    },
    {
      id: "shake", name: "Sip the monster shake", ...RIGHT, scale: 1.08, narrowScale: 0.76, shadow: 0.24, lasts: 3.4, burst: { shape: "heart", color: "#ffb0dc", from: [0, 1.0, 0.12] }, onTap: () => sound.chime([31, 29, 27, 25, 23, 21, 19], 0.08, 0.07),
      move: ({ part, since, t, root }) => { const k = swell(since, 3.4, 4), s = now(since, 3.4), c = part("cherry"), y0 = (c.userData.y0 ??= c.position.y) as number; c.position.y = y0 + 0.14 * hop((s - 0.2) / 0.6) + 0.06 * hop((s - 0.8) / 0.4); part("straw").rotation.z = 0.04 * Math.sin(t) + 0.22 * k * Math.sin(s * 10); root.rotation.z = 0.04 * k * Math.sin(s * 8); },
    },
  ],
  ball: [
    {
      id: "crystalball", name: "Ask the crystal ball", ...LEFT, at: [-1.74, FLOOR, -0.8], scale: 1.12, narrowScale: 0.76, shadow: 0.24, lasts: 5, burst: { shape: "star", color: "#d8b8ff", from: [0, 0.8, 0.15] }, onTap: () => sound.chime([19, 22, 26, 29, 34, 38], 0.15, 0.07),
      move: ({ part, since, count, t, dt, light }) => { const k = swell(since, 5, 1.8), m = part("mist"); m.rotation.y += dt * ((t ? 0.6 : 0) + 4 * k); m.scale.setScalar(1 - 0.45 * k); const pick = Math.max(0, count - 1) % 3; for (let i = 0; i < 3; i++) { const g = part(`sign${i}`); g.visible = since < 5 && i === pick && k > 0.1; g.scale.setScalar(Math.max(0.01, k)); g.rotation.y = 0.5 * Math.sin(now(since, 5) * 2); } light(0.35 * k, t * 0.3); },
    },
    {
      id: "candelabra", name: "Light the candles", ...RIGHT, scale: 1.1, narrowScale: 0.78, shadow: 0.24, lasts: 8, burst: { shape: "star", color: GOLD, from: [0, 1.1, 0.05] }, onTap: () => sound.chime([22, 26, 29, 33, 38], 0.2, 0.08),
      move: ({ part, since, t, light }) => { for (let i = 0; i < 5; i++) { const f = part(`flame${i}`), lit = since < 8 ? ease(Math.max(0, Math.min(1, (since - i * 0.2) * 4))) * ease(Math.min(1, (8 - since) * 1.5)) : 0; f.scale.set(0.55 + 0.6 * lit, (0.5 + 0.8 * lit) * (1 + 0.10 * Math.sin(t * 9 + i * 2)), 0.55 + 0.6 * lit); f.rotation.z = 0.08 * Math.sin(t * 5 + i); } light(0.5 * swell(since, 8, 1), t * 0.15); },
    },
  ],
};

/** Up in the air on the right, out of the way of what stands below. */
const ALOFT = { at: [1.2, 1.12, -0.6], narrow: [0.42, 1.42, -1.1], shadow: 0 } satisfies Partial<Thing>;
/** A plaything borrowed from another room of the school. */
const visit = (room: keyof typeof ROOMS, id: string, o: Partial<Thing> = {}): Thing => ({ ...ROOMS[room].find((x) => x.id === id)!, from: `monster-${room}`, ...o });
export const THINGS: typeof ROOMS = {
  ...ROOMS,
  crypt: [visit("hall", "batty", ALOFT), ...ROOMS.crypt],
  cafe: [visit("lab", "slimeling"), ...ROOMS.cafe],
  ball: [visit("hall", "batty", ALOFT), ...ROOMS.ball, visit("crypt", "musicbox"), visit("yard", "ghosty")],
};
