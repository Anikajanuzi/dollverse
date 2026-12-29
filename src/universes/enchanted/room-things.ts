import { sound } from "@/audio/sound";
import { wave, type Thing } from "@/engine/things";

const FLOOR = -0.14, { ease, hop } = wave;
/** Rises to 1 at the start of a movement and falls back at its end. */
const swell = (s: number, lasts: number) => (s < lasts ? ease(Math.min(1, s * 2.5)) * ease(Math.min(1, (lasts - s) * 1.6)) : 0);
const beside = { at: [-1.5, FLOOR, -0.72], narrow: [-0.5, FLOOR, -1.65] } satisfies Partial<Thing>;

/** The bluebird leaves the bath, circles over it while singing, and lands again. */
export const bluebird: Thing = {
  id: "bluebird", name: "Listen to the bluebird", ...beside, narrowScale: 0.8, yaw: 0.45, scale: 1.25, shadow: 0.34, lasts: 5, burst: { shape: "note", color: "#8fd0ff", from: [0, 1.05, 0.2] },
  onTap: () => sound.chime([27, 31, 34, 31, 36, 34, 39, 36, 34, 31, 34, 39], 0.17, 0.07),
  move: ({ part, since, t }) => {
    const k = swell(since, 5), b = part("bird"), s = since < 5 ? since : 0, a = s * 2.514; // two rounds in five seconds
    const y0 = (b.userData.y0 ??= b.position.y) as number, z0 = (b.userData.z0 ??= b.position.z) as number;
    b.position.set(Math.sin(a) * 0.27 * k, y0 + 0.30 * k + 0.02 * k * Math.sin(s * 9) + 0.012 * hop((t * 0.31) % 1 * 6), z0 * (1 - k) + Math.cos(a) * 0.27 * k);
    b.rotation.set(0.12 * Math.sin(t * 1.7) * (1 - k), k > 0.02 ? (a + Math.PI / 2) * k : 0.5 * Math.sin(t * 0.6), -0.18 * k);
    for (const [w, d] of [["wingL", 1], ["wingR", -1]] as const) { const q = part(w); if (q.parent !== b) b.attach(q); q.rotation.z = d * (k * (1.15 + 0.75 * Math.sin(t * 26)) + 0.05 * Math.sin(t * 2)); }
  },
};
const SONG = [3, 7, 10, 15, 19], ORDER = [0, 1, 2, 3, 4, 2, 3, 1, 0];
/** Each toadstool is a note, and hops when it sounds. */
export const toadstools: Thing = {
  id: "toadstools", name: "Play the singing toadstools", ...beside, narrowScale: 0.85, yaw: 0.3, scale: 1.35, shadow: 0.5, lasts: 3.4, burst: { shape: "note", color: "#fff0a0", from: [0.05, 0.6, 0.1] },
  onTap: () => sound.chime(ORDER.map((i) => SONG[i]), 0.3, 0.12),
  move: ({ part, since, t }) => { for (let i = 0; i < 5; i++) { let h = 0; ORDER.forEach((q, n) => { if (q === i) h += hop((since - n * 0.3) / 0.34); }); const m = part(`m${i}`), sway = 0.04 * Math.sin(t * 1.3 + i * 1.8); m.position.y = ((m.userData.y0 ??= m.position.y) as number) + 0.09 * h; m.scale.set(1 - 0.10 * h, 1 + 0.16 * h, 1 - 0.10 * h); m.rotation.z = sway; } },
};
/** Glides among the painted waves; when called she sails across and bows. */
export const swan: Thing = {
  id: "swan", name: "Call the swan", at: [0, FLOOR + 0.16, -4.12], scale: 1.5, narrowScale: 0.8, lasts: 6.5, burst: { shape: "star", color: "#fff0b8", from: [0.2, 0.9, 0.1] }, onTap: () => sound.chime([15, 14, 10, 12, 8, 7, 3, 7, 10, 15], 0.36, 0.10),
  move: ({ part, root, home, t, since }) => {
    const k = swell(since, 6.5), sail = (root.userData.sail = ((root.userData.sail as number | undefined) ?? 0) + (root.userData.t === undefined ? 0 : (t - (root.userData.t as number)) * (0.22 + 0.55 * k))); root.userData.t = t;
    const x = Math.sin(sail) * 1.75, turn = Math.cos(sail); root.position.set(home.x + x, home.y + 0.03 * Math.sin(t * 1.5), home.z); root.rotation.set(0, turn > 0 ? 0.35 * (1 - turn) : Math.PI - 0.35 * (1 + turn), 0.03 * Math.sin(t * 1.5 + 1));
    part("neck").rotation.z = -0.55 * Math.max(0, Math.sin((since < 6.5 ? since / 6.5 : 0) * Math.PI * 2)) * k + 0.05 * Math.sin(t * 0.9);
  },
};
export const horse: Thing = {
  id: "horse", name: "Rock the rocking horse", at: [1.72, FLOOR, -1.15], narrow: [0.46, FLOOR, -1.75], narrowScale: 0.78, yaw: -2.5, scale: 1.05, shadow: 0.42, lasts: 5, burst: { shape: "heart", color: "#d0a0ff", from: [0.1, 0.95, 0.1] }, onTap: () => sound.chime([10, 7, 10, 7, 12, 10, 7, 3], 0.3, 0.09),
  move: ({ part, since, t }) => { const k = since < 5 ? Math.exp(-since * 0.55) * Math.min(1, since * 4) : 0, a = 0.30 * k * Math.sin(since < 5 ? since * 5.2 : 0) + 0.02 * Math.sin(t * 1.1), h = part("horse"); h.rotation.z = -a; h.position.x = 0.54 * Math.sin(a); h.position.y = 0.54 * (1 - Math.cos(a)); },
};
