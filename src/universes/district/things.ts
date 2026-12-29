import { sound } from "@/audio/sound";
import { pet, wave, type Thing } from "@/engine/things";

const FLOOR = -0.14;
export const THINGS: Thing[] = [
  { id: "puppy", name: "Pet the puppy", at: [1.0, 0, 0.30], narrow: [0.27, 0, 0.90], narrowScale: 0.8, yaw: -0.35, scale: 1.12, shadow: 0.26, lasts: 4, move: pet({ tail: 5, ears: true }), burst: { shape: "heart", color: "#ff5fa8", from: [0, 0.40, 0.05] }, onTap: () => sound.voice("woof") },
  {
    id: "boombox", name: "Turn up the boombox", at: [-1.50, FLOOR, -0.72], narrow: [-0.50, FLOOR, -1.65], narrowScale: 0.72, yaw: 0.35, scale: 1.2, shadow: 0.36, lasts: 7.2, burst: { shape: "note", color: "#7ef0ff", from: [0, 0.95, 0.08] }, onTap: () => sound.beat(),
    move: ({ part, since, t, root, home }) => {
      const on = since < 7.2, b = on ? Math.exp(-((since % 0.45) / 0.45) * 4) : 0; for (const c of ["coneL", "coneR"]) part(c).scale.setScalar(1 + 0.18 * b);
      for (let i = 0; i < 7; i++) part(`bar${i}`).scale.y = on ? 0.35 + 0.75 * Math.abs(Math.sin(since * (6 + i * 1.3) + i)) : 0.22 + 0.06 * Math.sin(t * 1.5 + i);
      root.position.y = home.y; const k = 1.2 * (root.userData.k as number); root.scale.set(k * (1 + 0.017 * b), k * (1 - 0.017 * b), k);
    },
  },
  {
    id: "gumball", name: "Turn the gumball machine", at: [1.55, FLOOR, -0.85], narrow: [0.52, FLOOR, -1.75], narrowScale: 0.8, yaw: -0.35, scale: 1.15, shadow: 0.32, lasts: 3.4, burst: { shape: "star", color: "#ffe45c", from: [0, 0.75, 0.18] }, onTap: () => sound.play("unlock"),
    move: ({ part, since }) => {
      const s = since < 3.4 ? since : 0, b = part("ball"), k = part("knob"); k.rotation.z = -Math.PI * 2 * wave.ease(Math.min(1, s / 0.7));
      const u = s - 0.6; b.visible = since < 3.4 && u > 0 && s < 3.2; if (!b.visible) return;
      const fall = 0.47, y0 = 0.588, y1 = 0.022; let y: number; if (u < 0.34) y = y0 - (y0 - y1) * (u / 0.34) ** 2; else if (u < 0.34 + fall) y = y1 + 0.24 * wave.hop((u - 0.34) / fall); else y = y1 + 0.07 * wave.hop((u - 0.34 - fall) / 0.28);
      b.position.set(0, y, 0.150 + Math.min(u, 1.7) * 0.17); b.rotation.x = u * 9; b.scale.setScalar(Math.min(1, (3.2 - s) * 4));
    },
  },
  {
    id: "disco", name: "Spin the disco ball", at: [-1.18, 1.80, -1.10], narrow: [-0.42, 1.84, -1.1], narrowScale: 0.8, lasts: 9, burst: { shape: "star", color: "#ffffff", from: [0, -0.12, 0.1] }, onTap: () => sound.play("sparkle"),
    move: ({ part, since, dt, t, light }) => { const k = since < 9 ? wave.ease(Math.min(1, since * 1.5)) * wave.ease(Math.min(1, (9 - since) * 0.7)) : 0, b = part("ball"); b.rotation.y += dt * (t ? 0.25 : 0) + dt * 1.9 * k; light(0.05 + 0.75 * k, b.rotation.y * 0.35); },
  },
  {
    id: "lava", name: "Warm up the lava lamp", at: [-1.12, 0, 0.18], narrow: [-0.33, 0, 0.88], narrowScale: 0.9, scale: 1.0, shadow: 0.15, lasts: 6, burst: { shape: "star", color: "#ff9ae0", from: [0, 0.6, 0] }, onTap: () => sound.play("whoosh"),
    move: ({ part, since, t }) => { const k = since < 6 ? Math.sin((since / 6) * Math.PI) : 0; for (let i = 0; i < 5; i++) { const p = part(`blob${i}`), q = (Math.sin(t * (0.22 + 0.05 * i) + k * 5 * (i % 2 ? 1 : -1) + i * 1.9) + 1) / 2; p.position.y = 0.205 + 0.22 * q; const s = 1 - 0.45 * q; p.scale.set(s, s * (1 + 0.35 * Math.sin(t * 0.8 + i)), s); p.position.x = 0.018 * Math.sin(t * 0.3 + i * 2) * s; } },
  },
];
