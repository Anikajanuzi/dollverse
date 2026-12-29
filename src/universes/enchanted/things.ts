import { sound } from "@/audio/sound";
import { pet, wave, type Thing } from "@/engine/things";

const FLOOR = -0.14, STRINGS = 13, SCALE = [0, 2, 4, 7, 9];
/** The music box plays the opening of this world's waltz. */
const TUNE = [15, 19, 22, 19, 20, 17, 15, 13, 17, 20, 24, 22, 19, 22, 27];

export const THINGS: Thing[] = [
  { id: "kitten", name: "Pet the kitten", at: [0.98, 0, 0.30], narrow: [0.27, 0, 0.90], narrowScale: 0.8, yaw: -0.35, scale: 1.12, shadow: 0.24, lasts: 4, move: pet({ tail: 1.7 }), burst: { shape: "heart", color: "#ff7ab0", from: [0, 0.38, 0.05] }, onTap: () => sound.voice("meow") },
  {
    id: "musicbox", name: "Wind the music box", at: [-1.50, FLOOR, -0.72], narrow: [-0.50, FLOOR, -1.65], narrowScale: 0.72, yaw: 0.35, scale: 1.25, shadow: 0.34, lasts: 7.5, burst: { shape: "note", color: "#ffd98a", from: [0, 1.15, 0.05] }, onTap: () => sound.chime(TUNE, 0.42, 0.10),
    move: ({ part, since, t, dt }) => {
      const on = since < 7.5, k = on ? wave.ease(Math.min(1, since * 2)) * wave.ease(Math.min(1, (7.5 - since) * 0.8)) : 0, d = part("dancer");
      d.rotation.y += dt * (0.25 * (t ? 1 : 0) + 4.6 * k); d.position.y = (d.userData.y0 ??= d.position.y) + 0.012 * k * Math.abs(Math.sin(since * 3.74)); part("key").rotation.x += dt * 5 * k;
    },
  },
  {
    id: "harp", name: "Play the harp", at: [1.50, FLOOR, -1.05], narrow: [0.44, FLOOR, -1.85], narrowScale: 0.85, yaw: -0.45, shadow: 0.34, lasts: 3, burst: { shape: "note", color: "#ffe6a8", from: [-0.05, 0.85, 0.05] },
    onTap: (n) => sound.chime(Array.from({ length: STRINGS }, (_, i) => { const j = n % 2 ? i : STRINGS - 1 - i; return 3 + SCALE[j % 5] + 12 * Math.floor(j / 5); }), 0.075, 0.12),
    move: ({ part, since, count }) => { for (let i = 0; i < STRINGS; i++) { const s = since - (count % 2 ? i : STRINGS - 1 - i) * 0.075, a = s > 0 && s < 3 ? Math.exp(-s * 2.2) : 0; const q = part(`s${i}`); q.position.z = Math.sin(s * 70) * 0.014 * a; q.scale.x = q.scale.z = 1 + 1.6 * a; } },
  },
  ...Array.from({ length: 6 }, (_, i): Thing => {
    const a = i * 1.047 + 0.4, r = 1.05 + 0.32 * (i % 3), h = 1.15 + 0.17 * ((i * 5) % 6);
    return {
      id: `butterfly${i}`, name: "", at: [0, h, 0], scale: 1.25, lasts: 5, burst: { shape: "star", color: "#fff0b0", from: [0, 0, 0] }, onTap: () => sound.play("sparkle"),
      move: ({ part, root, home, t, since }) => {
        const k = since < 5 ? Math.sin(Math.min(1, since / 5) * Math.PI) : 0, w = t * (0.16 + 0.03 * (i % 4)) * (i % 2 ? 1 : -1) + a, rr = r * (1 - 0.45 * k);
        const x = Math.sin(w) * rr, z = Math.cos(w) * rr * 0.55 - 1.05; root.position.set(home.x + x, home.y + 0.10 * Math.sin(t * 0.9 + i * 2) + 0.28 * k + 0.02 * Math.sin(t * 9 + i), home.z + z);
        root.rotation.set(-0.35 - 0.3 * k, w + (i % 2 ? Math.PI / 2 : -Math.PI / 2), 0.15 * Math.sin(t + i)); const f = 0.55 + 0.75 * Math.sin(t * (9 + 5 * k) + i * 1.7); part("wingL").rotation.z = f; part("wingR").rotation.z = -f;
      },
    };
  }),
];
