import { sound } from "@/audio/sound";
import { pet, wave, type Act, type Thing } from "@/engine/things";

const FLOOR = -0.14, { ease, hop } = wave;
const LEFT = { at: [-1.6, FLOOR, -0.76], narrow: [-0.5, FLOOR, -1.65], yaw: 0.35 } satisfies Partial<Thing>;
const RIGHT = { at: [1.55, FLOOR, -0.85], narrow: [0.52, FLOOR, -1.75], yaw: -0.35 } satisfies Partial<Thing>;
const PET = { at: [1.0, 0, 0.3], narrow: [0.27, 0, 0.9], yaw: -0.35, narrowScale: 0.78 } satisfies Partial<Thing>;
const NEAR = { at: [-1.12, 0, 0.18], narrow: [-0.33, 0, 0.88], yaw: 0.35 } satisfies Partial<Thing>;
const ABOVE = { at: [-1.18, 1.75, -1.0], narrow: [-0.42, 1.80, -1.1], narrowScale: 0.8 } satisfies Partial<Thing>;
const now = (since: number, n: number) => (since < n ? since : 0);
/** Rises, holds and settles again over an answer that lasts `n` seconds. */
const swell = (since: number, n: number, quick = 2) => (since < n ? ease(Math.min(1, since * quick)) * ease(Math.min(1, (n - since) * quick)) : 0);
const PINK = "#ff9ae0", AQUA = "#7df0e8", LEMON = "#ffe98a", CORAL = "#ff8fa0";
/** Where a part was modelled, so that moves can be written as offsets. */
const rest = (o: ReturnType<Act["part"]>) => (o.userData.rest ??= o.position.clone()) as typeof o.position;
const lively = pet({ tail: 4, ears: true }), gentle = pet({ tail: 1.6, ears: true });

type RoomId = "deck" | "moon" | "disco" | "pod" | "diner" | "observatory";
const ROOMS: Record<RoomId, Thing[]> = {
  deck: [
    { id: "beep", name: "Pat Beep the robot pup", ...PET, scale: 1.08, shadow: 0.2, lasts: 3.5, move: lively, burst: { shape: "heart", color: CORAL, from: [0, 0.6, 0.08] }, onTap: () => sound.chime([24, 31, 28, 36], 0.09, 0.11) },
    {
      id: "launcher", name: "Launch the rocket", ...LEFT, scale: 1.0, narrowScale: 0.7, shadow: 0.32, lasts: 6, burst: { shape: "star", color: LEMON, from: [0, 0.4, 0.2] }, onTap: () => sound.chime([5, 5, 5, 12, 17, 24, 29, 36], 0.22, 0.09),
      move: ({ part, since, t, calm }) => {
        const s = now(since, 6), on = since < 6, up = on ? ease(Math.max(0, Math.min(1, (s - 0.8) / 2))) * ease(Math.max(0, Math.min(1, (5.8 - s) / 1.6))) : 0, r = part("rocket"), f = part("fire"), lit = on && s < 5.6, y = 0.95 * up;
        r.position.y = rest(r).y + y; r.position.x = rest(r).x + (lit && !calm ? 0.006 * Math.sin(t * 50) : 0); f.visible = lit; f.position.y = rest(f).y + y; f.scale.set(1, 0.8 + 0.25 * Math.sin(t * 34), 1);
        for (let i = 0; i < 6; i++) { const p = part(`puff${i}`), q = Math.min(1, Math.max(0, (s - 0.3 - i * 0.05) / 1.8)), a = i * 1.047 + 0.4; p.visible = on && q > 0 && q < 1; p.position.set(Math.sin(a) * 0.32 * q, rest(p).y - 0.06 + 0.12 * q, Math.cos(a) * 0.32 * q); p.scale.setScalar(Math.max(0.01, 1.5 * Math.sin(q * Math.PI))); }
      },
    },
    {
      id: "holomap", name: "Change the star map", ...RIGHT, scale: 1.12, narrowScale: 0.76, shadow: 0.24, lasts: 3, burst: { shape: "star", color: AQUA, from: [0, 0.95, 0.1] }, onTap: () => sound.chime([19, 26, 31], 0.1, 0.09),
      move: ({ part, since, count, t, dt }) => { const k = since < 0.5 ? ease(since * 2) : 1; for (let i = 0; i < 3; i++) { const g = part(`sign${i}`); g.visible = i === count % 3; g.scale.setScalar(Math.max(0.01, k * (1 + 0.03 * Math.sin(t * 2)))); g.rotation.y += dt * ((t ? 0.6 : 0) + 5 * swell(since, 3, 2)); g.position.y = rest(g).y + 0.012 * Math.sin(t * 1.6); } },
    },
    {
      id: "drifter", name: "Wave to the astronaut", ...ABOVE, scale: 1.25, lasts: 4, burst: { shape: "heart", color: PINK, from: [0, 0.2, 0.14] }, onTap: () => sound.chime([28, 33, 36], 0.13, 0.09),
      move: ({ part, since, root, home, t }) => { const k = swell(since, 4, 2.4), s = now(since, 4); root.position.y = home.y + 0.05 * Math.sin(t * 0.9); part("body").rotation.z = 0; root.rotation.z = 0.14 * Math.sin(t * 0.6); part("armL").rotation.z = 0.25 * Math.sin(t * 1.1) + k * (1.5 + 0.45 * Math.sin(s * 10)); part("armR").rotation.z = -0.25 * Math.sin(t * 1.3); part("legL").rotation.x = 0.3 * Math.sin(t) + 0.5 * k * Math.sin(s * 6); part("legR").rotation.x = -0.3 * Math.sin(t) - 0.5 * k * Math.sin(s * 6); },
    },
  ],
  moon: [
    { id: "mooncalf", name: "Stroke the mooncalf", ...PET, scale: 1.12, shadow: 0.2, lasts: 4, move: gentle, burst: { shape: "heart", color: PINK, from: [0, 0.5, 0.1] }, onTap: () => sound.chime([12, 16, 14, 19], 0.18, 0.12) },
    {
      id: "geode", name: "Wake the crystal in the geode", ...NEAR, scale: 1.05, shadow: 0.2, lasts: 5, burst: { shape: "star", color: PINK, from: [0, 0.3, 0.1] }, onTap: () => sound.play("sparkle"),
      move: ({ part, since, t }) => { const k = swell(since, 5, 2), s = now(since, 5), c = part("core"); part("right").rotation.z = -0.04 - 1.05 * k; part("left").rotation.z = 0.04 + 1.05 * k; c.position.y = rest(c).y + 0.10 * k + 0.02 * k * Math.sin(s * 5); c.rotation.y = 0.35 * k * Math.sin(s * 3); c.scale.setScalar(0.9 + 0.25 * k + 0.02 * Math.sin(t * 2)); },
    },
    {
      id: "rover", name: "Drive the moon rover", ...RIGHT, scale: 1.5, narrowScale: 0.95, shadow: 0.34, lasts: 4.5, burst: { shape: "star", color: LEMON, from: [0, 0.4, 0.2] }, onTap: () => sound.chime([7, 12, 7, 14, 7, 16], 0.14, 0.1),
      move: ({ part, since, dt, t, root, home }) => { const k = swell(since, 4.5, 2), s = now(since, 4.5), go = Math.sin((s / 4.5) * Math.PI * 2) * 0.30 * k, v = Math.cos((s / 4.5) * Math.PI * 2) * k; root.position.x = home.x + Math.sin(root.rotation.y) * go; root.position.z = home.z + Math.cos(root.rotation.y) * go; for (let i = 0; i < 6; i++) part(`wheel${i}`).rotation.x += dt * 9 * v; const b = part("body"); b.rotation.z = 0.05 * k * Math.sin(s * 15); part("dish").rotation.y += dt * ((t ? 0.5 : 0) + 5 * k); },
    },
    {
      id: "singers", name: "Let the star flowers sing", ...LEFT, scale: 1.08, narrowScale: 0.76, shadow: 0.3, lasts: 5, burst: { shape: "note", color: AQUA, from: [0, 0.9, 0.15] }, onTap: () => sound.chime([16, 19, 24, 28, 24, 26, 31, 28, 24], 0.42, 0.1),
      move: ({ part, since, t }) => { const k = swell(since, 5, 2), s = now(since, 5); for (let i = 0; i < 3; i++) { const sway = 0.05 * Math.sin(t * 1.1 + i) + 0.14 * k * Math.sin(s * 3.7 + i * 0.5), st = part(`stem${i}`), m = part(`mouth${i}`), r = rest(m), p = rest(st); st.rotation.z = sway; const dx = r.x - p.x, dy = r.y - p.y; m.position.x = p.x + dx * Math.cos(sway) - dy * Math.sin(sway); m.position.y = p.y + dx * Math.sin(sway) + dy * Math.cos(sway); m.scale.set(0.7 + 0.3 * k, 0.35 + 1.1 * k * Math.abs(Math.sin(s * 3.7 + i * 2.1)), 1); } },
    },
  ],
  disco: [
    {
      id: "dancebot", name: "Dance with the robot", ...LEFT, scale: 1.12, narrowScale: 0.76, shadow: 0.26, lasts: 7.2, burst: { shape: "note", color: PINK, from: [0, 0.95, 0.15] }, onTap: () => sound.beat(),
      move: ({ part, since, t }) => { const k = swell(since, 7.2, 2), s = now(since, 7.2) * 6.98, b = part("body"), h = part("head"), lean = 0.16 * k * Math.sin(s) + 0.015 * Math.sin(t); b.rotation.z = lean; b.position.y = rest(b).y + 0.02 * k * Math.abs(Math.sin(s)); h.rotation.z = -lean * 1.4; h.rotation.y = 0.3 * Math.sin(t * 0.5) * (1 - k) + 0.5 * k * Math.sin(s / 2); h.position.x = rest(h).x - 0.26 * Math.sin(lean); part("armL").rotation.z = 0.05 * Math.sin(t) + k * (0.6 + 0.8 * Math.sin(s)); part("armR").rotation.z = -0.05 * Math.sin(t) - k * (0.6 - 0.8 * Math.sin(s)); for (const n of ["armL", "armR"]) { const a = part(n); a.position.x = rest(a).x - 0.2 * Math.sin(lean); } },
    },
    {
      id: "lavalamp", name: "Warm up the lava lamp", ...RIGHT, scale: 1.05, narrowScale: 0.76, shadow: 0.2, lasts: 7, burst: { shape: "heart", color: CORAL, from: [0, 1.0, 0.1] }, onTap: () => sound.chime([7, 12, 16, 19, 23], 0.3, 0.09),
      move: (a) => { const k = swell(a.since, 7, 1.2), st = a.part("glass"), clock = ((st.userData.clock as number) ?? 0) + a.dt * (0.35 + 1.6 * k); st.userData.clock = clock; for (let i = 0; i < 5; i++) { const b = a.part(`blob${i}`), u = 0.5 - 0.5 * Math.cos(clock * (0.8 + 0.13 * i) + i * 1.7); b.position.set(0.03 * Math.sin(i * 2.4 + clock * 0.4), 0.30 + 0.44 * u, 0.03 * Math.cos(i * 1.7)); const q = 0.12 * Math.sin(clock * 1.9 + i); b.scale.set(1 - q, 1 + q * 1.6, 1 - q); } },
    },
    {
      id: "synth", name: "Play the synth", ...NEAR, scale: 1.0, shadow: 0.22, lasts: 2.6, burst: { shape: "note", color: AQUA, from: [0, 0.45, 0.1] },
      onTap: (n) => sound.chime([[12, 16, 19, 24, 19, 16, 12, 24], [14, 17, 21, 26, 21, 17, 14, 26], [9, 12, 16, 21, 24, 21, 16, 28]][n % 3], 0.15, 0.1),
      move: ({ part, since }) => { const step = since < 1.2 ? Math.floor(since / 0.15) : -1, order = [0, 2, 4, 7, 4, 2, 0, 7]; for (let i = 0; i < 8; i++) part(`key${i}`).rotation.x = step >= 0 && order[step] === i ? 0.13 : 0; },
    },
  ],
  pod: [
    {
      id: "starjar", name: "Open the jar of stars", ...NEAR, scale: 1.15, shadow: 0.13, lasts: 5.5, burst: { shape: "star", color: LEMON, from: [0, 0.32, 0.05] }, onTap: () => sound.chime([24, 28, 31, 35, 36, 40], 0.13, 0.08),
      move: ({ part, since, t }) => { const k = swell(since, 5.5, 2.4), s = now(since, 5.5); part("lid").rotation.x = -1.7 * k; for (let i = 0; i < 6; i++) { const o = part(`star${i}`), q = since < 5.5 ? ease(Math.max(0, Math.min(1, (s - 0.25 - i * 0.12) / 1.2))) * ease(Math.max(0, Math.min(1, (5.3 - s) / 1.1))) : 0, a = i * 1.05 + s * 1.1; o.visible = q > 0.01; o.position.set(Math.sin(a) * 0.22 * q, 0.12 + (0.28 + 0.06 * (i % 3)) * q + 0.02 * Math.sin(t * 3 + i), Math.cos(a) * 0.18 * q); o.rotation.y = s * 2 + i; o.scale.setScalar(Math.max(0.01, 0.5 + 0.5 * q)); } },
    },
    {
      id: "sleepymoon", name: "Wake the sleepy moon", ...ABOVE, scale: 1.2, lasts: 4, burst: { shape: "star", color: LEMON, from: [0, 0.1, 0.12] }, onTap: () => sound.chime([31, 28, 24, 19], 0.28, 0.1),
      move: ({ part, since, t, root }) => { const on = since < 4, s = now(since, 4), blink = on && (hop((s - 1.2) / 0.25) > 0.3 || hop((s - 2.4) / 0.25) > 0.3); root.rotation.z = 0.05 * Math.sin(t * 0.8) + 0.10 * swell(since, 4) * Math.sin(s * 5); part("open").visible = on && !blink; part("shut").visible = !on || blink; for (let i = 0; i < 3; i++) { const z = part(`z${i}`), q = (t * 0.22 + i / 3) % 1; z.visible = !on; z.position.set(0.10 + 0.13 * q, 0.16 + 0.26 * q, 0.02); z.scale.setScalar(Math.max(0.01, Math.sin(q * Math.PI) * (0.6 + 0.5 * q))); } },
    },
    {
      id: "mobile", name: "Wind up the planet mobile", ...RIGHT, scale: 1.0, narrowScale: 0.78, shadow: 0.26, lasts: 8, burst: { shape: "note", color: PINK, from: [0, 1.0, 0.3] }, onTap: () => sound.chime([24, 31, 28, 31, 26, 31, 28, 24, 23, 28, 24], 0.36, 0.08),
      move: ({ part, since, dt, t }) => { part("spin").rotation.y += dt * ((t ? 0.18 : 0) + 1.7 * swell(since, 8, 1)); },
    },
  ],
  diner: [
    {
      id: "ufo", name: "Beam up a doughnut", ...ABOVE, at: [-1.2, 1.72, -0.95], scale: 0.95, lasts: 5, burst: { shape: "star", color: LEMON, from: [0, -0.1, 0.15] }, onTap: () => sound.chime([12, 14, 16, 18, 20, 22, 24, 26, 28, 30], 0.16, 0.06),
      move: ({ part, since, t }) => { const on = since < 5, s = now(since, 5), k = swell(since, 5, 2.5), b = part("beam"), d = part("snack"), up = ease(Math.max(0, Math.min(1, (s - 0.6) / 2.6))); part("ship").rotation.y = t * 0.6; b.visible = k > 0.05; b.scale.set(0.3 + 0.7 * k, 1, 0.3 + 0.7 * k); d.visible = on && s > 0.3 && s < 3.6; d.position.y = rest(d).y + 0.36 * up; d.rotation.y = s * 2.5; d.scale.setScalar(Math.max(0.01, Math.min(1, (s - 0.3) * 4) * (1 - 0.75 * ease(Math.max(0, Math.min(1, (s - 2.6) / 0.9)))))); },
    },
    {
      id: "gumball", name: "Turn the planet gumball machine", ...RIGHT, scale: 1.08, narrowScale: 0.78, shadow: 0.24, lasts: 4, burst: { shape: "star", color: AQUA, from: [0, 0.4, 0.25] }, onTap: () => sound.chime([19, 17, 14, 12, 24], 0.14, 0.11),
      move: ({ part, since }) => { const s = now(since, 4), on = since < 4, b = part("ball"), f = Math.max(0, s - 0.8); part("knob").rotation.z = -ease(Math.min(1, s / 0.7)) * Math.PI * 2; b.visible = on && s > 0.8; const drop = Math.min(1, f / 0.42), bounce = f > 0.42 ? 0.14 * Math.abs(Math.cos((f - 0.42) * 6 + Math.PI / 2)) * Math.exp(-(f - 0.42) * 1.6) : 0; b.position.y = rest(b).y - 0.262 * drop * drop + bounce; b.position.z = rest(b).z + 0.07 * Math.min(1, f / 1.2); b.rotation.x = f * 3; b.scale.setScalar(Math.max(0.01, Math.min(1, (4 - s) * 3))); },
    },
    {
      id: "moonburger", name: "Lift the moon burger's lid", ...NEAR, scale: 1.18, shadow: 0.18, lasts: 4, burst: { shape: "heart", color: "#a8f0b8", from: [0, 0.4, 0.08] }, onTap: () => sound.voice("squeak"),
      move: ({ part, since, t }) => { const k = swell(since, 4, 2.6), s = now(since, 4), p = part("pal"), peek = 0.12 * hop(((t * 0.13) % 1) * 5) * (since > 4 ? 1 : 0); part("bun").rotation.x = -1.25 * k - peek; p.position.y = rest(p).y - 0.05 * (1 - k) + 0.05 * k + 0.02 * k * Math.sin(s * 8); p.rotation.z = 0.15 * k * Math.sin(s * 5); p.visible = k > 0.04 || peek > 0.01; },
    },
  ],
  observatory: [
    { id: "cometcat", name: "Tickle the comet cat", ...PET, scale: 1.12, shadow: 0.19, lasts: 4, move: lively, burst: { shape: "star", color: LEMON, from: [0, 0.5, 0.08] }, onTap: () => sound.voice("meow") },
    {
      id: "orrery", name: "Spin the planets", ...LEFT, scale: 1.05, narrowScale: 0.72, shadow: 0.3, lasts: 7, burst: { shape: "star", color: AQUA, from: [0, 1.0, 0.2] }, onTap: () => sound.chime([12, 19, 24, 26, 31, 36], 0.24, 0.08),
      move: ({ part, since, dt, t, light }) => { const k = swell(since, 7, 1); for (let i = 0; i < 4; i++) { const a = part(`arm${i}`); if (!a.userData.set) { a.userData.set = 1; a.rotation.y = i * 1.9; } a.rotation.y += dt * ((t ? 0.25 : 0) + 3.2 * k) * (1.5 - 0.28 * i); } light(0.4 * k, t * 0.2); },
    },
    {
      id: "lightharp", name: "Pluck the harp of light", ...RIGHT, scale: 1.05, narrowScale: 0.76, shadow: 0.26, lasts: 4, burst: { shape: "note", color: LEMON, from: [0, 0.8, 0.15] },
      onTap: (n) => sound.chime(n % 2 ? [12, 16, 19, 23, 24, 28, 31] : [31, 28, 24, 21, 19, 16, 12], 0.12, 0.09),
      move: ({ part, since, calm }) => { const s = now(since, 4); for (let i = 0; i < 7; i++) { const f = part(`string${i}`), q = since < 4 ? s - i * 0.12 : -1; f.position.z = q > 0 && !calm ? 0.018 * Math.exp(-q * 1.8) * Math.sin(q * 60) : 0; const g = q > 0 ? Math.exp(-q * 1.8) : 0; f.scale.set(1 + 0.02 * g, 1, 1 + 0.6 * g); } },
    },
  ],
};

/** Up in the air on the right, out of the way of what stands below. */
const ALOFT = { at: [1.25, 1.7, -0.9], narrow: [0.44, 1.8, -1.1] } satisfies Partial<Thing>;
/** A plaything borrowed from another room of the station. */
const visit = (room: RoomId, id: string, o: Partial<Thing> = {}): Thing => ({ ...ROOMS[room].find((x) => x.id === id)!, from: `galaxy-${room}`, ...o });
export const THINGS: typeof ROOMS = {
  ...ROOMS,
  disco: [visit("deck", "beep"), ...ROOMS.disco, visit("deck", "drifter")],
  pod: [visit("observatory", "cometcat"), ...ROOMS.pod],
  diner: [visit("moon", "mooncalf"), ...ROOMS.diner, visit("deck", "drifter", ALOFT)],
  observatory: [...ROOMS.observatory, visit("pod", "starjar")],
};
