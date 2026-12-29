import { sound } from "@/audio/sound";
import { pet, wave, type Act, type Thing } from "@/engine/things";

const FLOOR = -0.14, { ease, hop } = wave;
const LEFT = { at: [-1.6, FLOOR, -0.75], narrow: [-0.5, FLOOR, -1.65], yaw: 0.35 } satisfies Partial<Thing>;
const RIGHT = { at: [1.6, FLOOR, -0.85], narrow: [0.52, FLOOR, -1.75], yaw: -0.35 } satisfies Partial<Thing>;
const PET = { at: [1.05, 0, 0.3], narrow: [0.27, 0, 0.9], yaw: -0.35, narrowScale: 0.78 } satisfies Partial<Thing>;
const NEAR = { at: [-1.12, 0, 0.18], narrow: [-0.33, 0, 0.88], yaw: 0.35 } satisfies Partial<Thing>;
const ABOVE = { at: [-1.18, 1.8, -1.1], narrow: [-0.42, 1.84, -1.1], narrowScale: 0.8, shadow: 0 } satisfies Partial<Thing>;
/** Swimming free on the right, out of the way of what stands below. */
const ALOFT = { at: [1.18, 0.98, -0.5], narrow: [0.40, 1.36, -1.1], narrowScale: 0.8, shadow: 0, yaw: -0.5 } satisfies Partial<Thing>;
/** Seconds into an answer that lasts `n`, or 0 when at rest. */
const now = (since: number, n: number) => (since < n ? since : 0);
/** Rises, holds and settles again over an answer that lasts `n` seconds. */
const swell = (since: number, n: number, quick = 2) => (since < n ? ease(Math.min(1, since * quick)) * ease(Math.min(1, (n - since) * quick)) : 0);
const rest = (o: { userData: Record<string, unknown>; position: { y: number } }) => (o.userData.y0 ??= o.position.y) as number;
const PINK = "#ff9cc4", AQUA = "#8ffff0", GOLD = "#ffe08a";

const petted = pet({ tail: 2 }), eared = pet({ tail: 1.2, ears: true });
/** Swims on the spot, and does a full loop when petted. */
const swims = (a: Act, fins: string[], roll: "x" | "y") => {
  petted(a); const k = swell(a.since, 4, 2), s = now(a.since, 4), f = Math.sin(a.t * (a.calm ? 1.5 : 5) + s * 9) * 0.35;
  for (const n of fins) a.part(n).rotation.z = n.endsWith("L") ? f : -f;
  a.root.position.y += 0.035 * Math.sin(a.t * 1.3) + 0.10 * k; const y0 = (a.root.userData.r0 ??= a.root.rotation.y) as number, turn = a.calm ? 0 : ease(Math.min(1, s / 1.6)) * Math.PI * 2;
  if (roll === "y") a.root.rotation.y = y0 + turn; else a.root.rotation.x = 0.05 * Math.sin(a.t * 1.3 + 1) - turn;
};

const ROOMS: Record<"gate" | "clam" | "wreck" | "deep" | "stage" | "cove", Thing[]> = {
  gate: [
    { id: "seahorse", name: "Pet the seahorse", ...ALOFT, at: [0.98, 0.92, -0.3], scale: 1.15, lasts: 4, burst: { shape: "heart", color: PINK, from: [0, 0.6, 0.1] }, onTap: () => sound.chime([31, 34, 38, 34], 0.1, 0.08),
      move: (a) => { swims(a, [], "y"); a.part("fin").rotation.y = 0.35 * Math.sin(a.t * (a.calm ? 2 : 14)); } },
    { id: "conchhorn", name: "Blow the conch horn", ...LEFT, scale: 1.1, narrowScale: 0.76, shadow: 0.28, lasts: 4, burst: { shape: "note", color: GOLD, from: [0.12, 0.85, 0.35] }, onTap: () => sound.voice("conch"),
      move: ({ part, since, t }) => {
        const k = swell(since, 4, 3), s = now(since, 4), h = part("horn"), r = part("ring"), q = (s * 1.4) % 1; h.scale.setScalar(1 + k * (0.05 + 0.025 * Math.sin(s * 30))); h.rotation.x = -0.12 * k + 0.012 * Math.sin(t * 1.1);
        r.visible = since < 3.4; r.scale.setScalar(0.6 + 1.6 * q); const z0 = (r.userData.z0 ??= r.position.z) as number; r.position.z = z0 + 0.35 * q;
      } },
    { id: "puffer", name: "Tickle the pufferfish", ...NEAR, at: [-0.98, 0.26, 0.4], narrow: [-0.33, 0.12, 0.88], scale: 1.05, shadow: 0, lasts: 4, burst: { shape: "star", color: GOLD, from: [0, 0.4, 0.1] }, onTap: () => sound.voice("puff"),
      move: ({ part, root, home, since, t, calm }) => {
        const k = since < 4 ? ease(Math.min(1, since * 5)) * ease(Math.min(1, (4 - since) * 0.8)) : 0, r = 1 + 0.62 * k; part("body").scale.setScalar(r); part("spikes").scale.setScalar(r * (0.80 + 0.30 * k)); part("tail").position.z = -0.10 * r;
        const blink = (t * 0.27) % 1 > 0.965 ? 0.1 : 1; for (const e of ["eyeL", "eyeR"]) { part(e).scale.set(r, r * blink, r); }
        for (const [n, d] of [["finL", 1], ["finR", -1]] as const) { const f = part(n); f.position.x = d * 0.10 * r; f.rotation.z = d * 0.4 * Math.sin(t * (calm ? 2 : 11 + 8 * k)); }
        part("tail").rotation.y = 0.35 * Math.sin(t * 4); root.position.y = home.y + 0.03 * Math.sin(t * 1.5) + 0.12 * k; root.rotation.z = 0.12 * k * Math.sin(now(since, 4) * 6);
      } },
  ],
  clam: [
    { id: "octobaby", name: "Tickle the baby octopus", ...PET, scale: 1.2, shadow: 0.22, lasts: 4, burst: { shape: "heart", color: PINK, from: [0, 0.42, 0.1] }, onTap: () => sound.voice("squeak"),
      move: (a) => { petted(a); const b = a.part("bow"), h = a.part("head"); if (b.parent !== h) h.attach(b); a.part("base").rotation.y = 0.06 * Math.sin(a.t * 0.8) + 0.5 * swell(a.since, 4, 2) * Math.sin(now(a.since, 4) * 6); } },
    { id: "shellphone", name: "Answer the shell phone", ...NEAR, scale: 1.1, shadow: 0.18, lasts: 4.6, burst: { shape: "heart", color: "#ffd0e4", from: [0, 0.7, 0.08] }, onTap: () => sound.chime([31, 34, 31, 34, 31, 34, 31, 34], 0.07, 0.08),
      move: ({ part, since, t }) => {
        const s = now(since, 4.6), h = part("handset"), y0 = rest(h), ring = since < 4.6 ? hop(s / 0.6) * Math.sin(s * 70) : 0, up = since < 4.6 ? ease(Math.max(0, Math.min(1, (s - 0.7) * 3))) * ease(Math.min(1, (4.6 - s) * 2.5)) : 0;
        h.position.y = y0 + 0.02 * Math.abs(ring) + 0.17 * up + 0.012 * up * Math.sin(t * 5); h.rotation.z = 0.10 * ring + up * (0.7 + 0.08 * Math.sin(s * 9)); h.rotation.y = -0.3 * up;
      } },
    { id: "jellylamp", name: "Wake the jellyfish lamp", ...ABOVE, lasts: 7, burst: { shape: "star", color: PINK, from: [0, 0.1, 0.16] }, onTap: () => sound.chime([19, 26, 31, 34, 38], 0.18, 0.07),
      move: ({ part, since, t, light, calm }) => { const k = swell(since, 7, 1.4), p = calm ? 0 : Math.sin(t * (1.6 + 1.6 * k)); part("bell").scale.set(1 + 0.05 * p * (1 + k), 1 - 0.06 * p * (1 + k), 1 + 0.05 * p * (1 + k)); for (let i = 0; i < 8; i++) { const a = part(`arm${i}`); a.scale.y = 1 + 0.08 * p; a.rotation.set(0.12 * Math.sin(t * 1.2 + i), 0, (0.12 + 0.25 * k) * Math.sin(t * (1.1 + k) + i * 0.8)); } light(0.7 * k, t * 0.4); } },
  ],
  wreck: [
    { id: "treasure", name: "Open the treasure chest", ...LEFT, scale: 1.15, narrowScale: 0.8, shadow: 0.40, lasts: 5.5, burst: { shape: "star", color: GOLD, from: [0, 0.6, 0.15] }, onTap: () => sound.play("unlock"),
      move: ({ part, since, t }) => { const k = swell(since, 5.5, 2), s = now(since, 5.5), p = part("pearl"), y0 = rest(p), up = ease(Math.max(0, k * 1.6 - 0.6)); part("lid").rotation.x = -1.75 * k - (since > 5.5 ? 0.05 * hop(((t * 0.17) % 1) * 7) : 0); p.visible = k > 0.15; p.position.y = y0 - 0.12 + 0.36 * up + 0.015 * Math.sin(t * 3); p.rotation.y = s * 2; p.scale.setScalar(0.6 + 0.5 * up); } },
    { id: "shipwheel", name: "Spin the ship's wheel", ...RIGHT, scale: 1.05, narrowScale: 0.76, shadow: 0.26, lasts: 4.5, burst: { shape: "star", color: "#fff4d0", from: [0, 1.0, 0.25] }, onTap: () => sound.chime([7, 12, 7, 12, 7], 0.32, 0.12),
      move: ({ part, since, t, root }) => { const s = now(since, 4.5), e = since < 4.5 ? 1 - (1 - s / 4.5) ** 3 : 0; part("wheel").rotation.z = 0.10 * Math.sin(t * 0.6) * (since < 4.5 ? s / 4.5 : 1) - e * Math.PI * 4; root.rotation.z = 0.02 * Math.sin(s * 5) * swell(since, 4.5); } },
    { id: "bottle", name: "Read the message in the bottle", ...NEAR, at: [-1.0, 0, 0.25], scale: 1.15, shadow: 0.24, lasts: 6, burst: { shape: "heart", color: PINK, from: [0, 0.45, 0.1] }, onTap: () => sound.chime([14, 19, 22, 26, 31], 0.15, 0.09),
      move: ({ part, since, t }) => { const s = now(since, 6), k = since < 6 ? ease(Math.max(0, Math.min(1, (s - 0.35) * 2))) * ease(Math.min(1, (6 - s) * 2.2)) : 0, c = part("cork"), f = part("sheet"), x0 = (c.userData.x0 ??= c.position.x) as number, y0 = rest(c), fy = rest(f), pop = since < 6 ? ease(Math.min(1, s * 5)) * ease(Math.min(1, (6 - s) * 3)) : 0; c.position.set(x0 + 0.05 * pop, y0 + 0.10 * pop + 0.10 * hop(s / 0.6), 0); c.rotation.z = -1.2 * pop; part("note").visible = k < 0.05; f.visible = k > 0.05; f.scale.setScalar(Math.max(0.01, k)); f.position.y = fy - 0.18 * (1 - k) + 0.012 * Math.sin(t * 2); f.rotation.z = 0.06 * Math.sin(t * 1.6); } },
  ],
  deep: [
    { id: "angler", name: "Switch on the anglerfish", ...ALOFT, scale: 1.25, lasts: 4.5, burst: { shape: "star", color: AQUA, from: [0, 0.5, 0.25] }, onTap: () => sound.chime([12, 15, 19, 24, 31], 0.09, 0.1),
      move: ({ part, since, t, root, home, calm, light }) => {
        const k = swell(since, 4.5, 3), s = now(since, 4.5), jaw = part("jaw"), l = part("lure"), b = part("bulb"); if (b.parent !== l) l.attach(b); l.rotation.x = 0.10 * Math.sin(t * 1.7) + 0.25 * k * Math.sin(s * 5); b.scale.setScalar(1 + 0.06 * Math.sin(t * 3) + k * (0.55 + 0.15 * Math.sin(s * 12)));
        jaw.rotation.x = 0.05 + 0.03 * Math.sin(t * 1.2) + 0.34 * k; part("eyes").scale.y = (t * 0.21) % 1 > 0.97 ? 0.1 : 1 + 0.10 * k; const f = (calm ? 0.1 : 0.35) * Math.sin(t * 5); part("finL").rotation.y = f; part("finR").rotation.y = -f; part("tail").rotation.y = (0.25 + 0.3 * k) * Math.sin(t * (3 + 4 * k)); root.position.y = home.y + 0.035 * Math.sin(t * 1.1); light(0.5 * k, 0);
      } },
    { id: "glowpipes", name: "Play the glowing pipes", ...LEFT, scale: 1.12, narrowScale: 0.76, shadow: 0.36, lasts: 4.4, burst: { shape: "note", color: AQUA, from: [0, 0.95, 0.1] }, onTap: (n) => sound.chime(n % 2 ? [15, 19, 22, 27, 22, 19, 15, 22, 27, 31] : [27, 24, 22, 19, 22, 24, 27, 31, 34, 39], 0.36, 0.12),
      move: ({ part, since, t }) => { const s = now(since, 4.4), beat = Math.floor(s / 0.36), at = [0, 1, 2, 3, 4, 5, 6, 4, 2, 3, 5, 3][beat % 12]; for (let i = 0; i < 7; i++) { const on = since < 4.4 && i === at, q = (s % 0.36) / 0.36, p = part(`puff${i}`), y0 = rest(p); p.visible = on; p.position.y = y0 + 0.16 * q; p.scale.setScalar(0.5 + 0.9 * q); part(`pipe${i}`).scale.set(1, on ? 1 + 0.12 * hop(q) : 1 + 0.012 * Math.sin(t * 1.4 + i), 1); } } },
    { id: "seaslug", name: "Cuddle the sea slug", ...PET, scale: 1.35, shadow: 0.2, lasts: 4, burst: { shape: "heart", color: "#d8a8ff", from: [0, 0.32, 0.12] }, onTap: () => sound.voice("squeak"),
      move: (a) => { eared(a); const w = 0.03 * Math.sin(a.t * 2.2); a.part("base").scale.z *= 1 + w; } },
  ],
  stage: [
    { id: "crab", name: "Dance with the crab", ...PET, scale: 1.2, shadow: 0.24, lasts: 6, burst: { shape: "note", color: GOLD, from: [0, 0.5, 0.1] }, onTap: () => sound.voice("maracas"),
      move: ({ part, root, home, since, t }) => {
        const k = swell(since, 6, 3), s = now(since, 6), h = part("head"); for (const [e, d] of [["eyeL", 1], ["eyeR", -1]] as const) { const q = part(e); if (q.parent !== h) h.attach(q); q.scale.y = (t * 0.29 + d * 0.004) % 1 > 0.97 ? 0.1 : 1; }
        root.position.x = home.x + 0.11 * k * Math.sin(s * 5.2); root.position.y = home.y + 0.035 * k * Math.abs(Math.sin(s * 10.4)); root.rotation.z = 0.10 * k * Math.sin(s * 5.2); h.rotation.z = 0.05 * Math.sin(t * 0.9) - 0.16 * k * Math.sin(s * 5.2);
        part("armL").rotation.z = 0.05 * Math.sin(t * 1.4) + 0.45 * k * Math.sin(s * 20.8); part("armR").rotation.z = -0.05 * Math.sin(t * 1.4) + 0.45 * k * Math.sin(s * 20.8 + 1.6);
      } },
    { id: "choir", name: "Start the clam choir", ...LEFT, scale: 1.15, narrowScale: 0.76, shadow: 0.42, lasts: 5.4, burst: { shape: "note", color: PINK, from: [0, 0.7, 0.2] }, onTap: () => sound.voice("choir"),
      move: ({ part, since, t }) => { const s = now(since, 5.4), k = swell(since, 5.4, 4); for (let i = 0; i < 3; i++) { const sing = k * (0.35 + 0.30 * Math.abs(Math.sin(s * 3.45 + i * 1.05))); part(`top${i}`).rotation.x = -(0.10 + 0.03 * Math.sin(t * 1.2 + i * 2) + sing); part(`low${i}`).rotation.x = 0.10 * sing; } } },
    { id: "kelpharp", name: "Strum the kelp harp", ...RIGHT, at: [1.9, FLOOR, -0.95], scale: 1.0, narrowScale: 0.76, shadow: 0.24, lasts: 3.6, burst: { shape: "note", color: "#b8ffa8", from: [0, 0.75, 0.1] }, onTap: (n) => sound.chime(n % 2 ? [10, 15, 19, 22, 27, 31, 34] : [34, 31, 27, 24, 19, 15, 12], 0.09, 0.12),
      move: ({ part, since, t }) => { for (let i = 0; i < 7; i++) { const s = now(since, 3.6) - i * 0.09, k = s > 0 ? Math.exp(-s * 1.8) : 0; part(`string${i}`).rotation.z = 0.004 * Math.sin(t + i) + 0.035 * k * Math.sin(s * 34); part(`string${i}`).scale.x = 1 + 0.3 * k; } } },
  ],
  cove: [
    { id: "dolphin", name: "Play with the baby dolphin", ...ALOFT, at: [1.3, 0.72, -0.5], narrow: [0.36, 1.30, -1.1], yaw: -0.85, scale: 1.35, narrowScale: 0.72, lasts: 4, burst: { shape: "heart", color: "#a8e0ff", from: [0, 0.6, 0.15] }, onTap: () => sound.voice("dolphin"), move: (a) => swims(a, ["finL", "finR"], "x") },
    { id: "turtle", name: "Say hello to the turtle", ...PET, scale: 1.25, shadow: 0.26, lasts: 4, burst: { shape: "heart", color: "#c8ffa8", from: [0, 0.34, 0.15] }, onTap: () => sound.chime([19, 22, 19, 24], 0.14, 0.09),
      move: (a) => { petted(a); const k = swell(a.since, 4, 2), f = 0.08 * Math.sin(a.t * 1.2) + 0.5 * k * Math.sin(now(a.since, 4) * 9); for (const [n, d] of [["fL", 1], ["fR", -1], ["bL", 0.6], ["bR", -0.6]] as const) a.part(n).rotation.z = d * Math.max(-0.05, f); } },
    { id: "sandcastle", name: "Raise the sandcastle flag", ...NEAR, scale: 1.2, shadow: 0.28, lasts: 5, burst: { shape: "star", color: GOLD, from: [0, 0.6, 0.05] }, onTap: () => sound.chime([12, 12, 12, 19, 24], 0.14, 0.11),
      move: ({ part, since, t }) => { const s = now(since, 5), f = part("flag"), y0 = rest(f), up = since < 5 ? ease(Math.min(1, s * 1.2)) * ease(Math.min(1, (5 - s) * 1.6)) : 0; f.position.y = y0 + 0.14 * up; f.rotation.y = 0.35 * Math.sin(t * 2.2) - 0.1; const c = part("crabling"), z0 = (c.userData.z0 ??= c.position.z) as number, out = since < 5 ? ease(Math.max(0, Math.min(1, (s - 0.5) * 2))) * ease(Math.min(1, (5 - s) * 2)) : 0; c.position.z = z0 - 0.08 + 0.10 * out; c.position.x = 0.05 * out * Math.sin(s * 6); c.rotation.z = 0.2 * out * Math.sin(s * 12); } },
  ],
};

/** A friend who has swum over from another room. */
const visit = (room: keyof typeof ROOMS, id: string, o: Partial<Thing> = {}): Thing => ({ ...ROOMS[room].find((x) => x.id === id)!, from: `ocean-${room}`, ...o });
export const THINGS: typeof ROOMS = {
  ...ROOMS,
  gate: [...ROOMS.gate, visit("cove", "turtle")],
  clam: [...ROOMS.clam, visit("gate", "seahorse")],
  wreck: [...ROOMS.wreck, visit("clam", "octobaby")],
  deep: [...ROOMS.deep, visit("gate", "puffer", { ...ABOVE, at: [-1.05, 1.42, -0.9] })],
  stage: [...ROOMS.stage, visit("gate", "puffer", { ...ABOVE, at: [-1.18, 1.5, -1.0] })],
};
