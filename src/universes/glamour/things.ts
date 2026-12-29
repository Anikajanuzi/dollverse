import { sound } from "@/audio/sound";
import { pet, wave, type Thing } from "@/engine/things";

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

const poodle: Thing = {
  id: "poodle", name: "Pet the poodle", ...PET, scale: 1.12, shadow: 0.24, lasts: 4, move: pet({ tail: 7, ears: true }), burst: { shape: "heart", color: "#ff5fa8", from: [0, 0.45, 0.05] }, onTap: () => sound.voice("woof"),
};

const HOME: Record<"bedroom" | "closet" | "terrace" | "premiere", Thing[]> = {
  bedroom: [
    poodle,
    {
      id: "telephone", name: "Answer the telephone", ...LEFT, scale: 1.25, narrowScale: 0.72, shadow: 0.28, lasts: 3, burst: { shape: "heart", color: "#ff9ad0", from: [0, 0.72, 0.05] }, onTap: () => sound.chime([22, 26, 22, 26, 22, 26, 29], 0.09, 0.1),
      move: ({ part, since }) => {
        const k = swell(since, 3, 4), r = part("receiver"), y0 = (r.userData.y0 ??= r.position.y) as number, ring = since < 0.9 ? Math.sin(since * 70) * 0.05 : 0;
        r.position.y = y0 + k * 0.10 + Math.abs(ring) * 0.2; r.rotation.z = ring + k * 0.35 * Math.sin(now(since, 3) * 2.4); part("dial").rotation.z = -Math.PI * 1.4 * hop(since < 3 ? (since - 1) / 1.6 : 0);
      },
    },
    {
      id: "jewelbox", name: "Open the jewellery box", ...NEAR, scale: 0.95, shadow: 0.18, lasts: 5, burst: { shape: "star", color: "#ffe6a0", from: [0, 0.2, 0.05] }, onTap: () => sound.play("unlock"),
      move: ({ part, since }) => { const k = swell(since, 5, 1.6); part("lid").rotation.x = -1.75 * k; const r = part("ring"), y0 = (r.userData.y0 ??= r.position.y) as number; r.visible = k > 0.25; r.position.y = y0 + 0.15 * ease(Math.max(0, k * 1.6 - 0.6)); r.rotation.y = since < 5 ? since * 2.6 : 0; },
    },
    {
      id: "heartmobile", name: "Spin the heart mobile", ...ABOVE, lasts: 6, burst: { shape: "heart", color: "#ffb0d8", from: [0, -0.2, 0.1] }, onTap: () => sound.chime([15, 19, 22, 27, 22, 19, 24, 31], 0.16, 0.08),
      move: ({ part, since, dt, t }) => { const s = part("spin"); s.rotation.y += dt * ((t ? 0.22 : 0) + 2.6 * swell(since, 6, 0.8)); s.rotation.z = Math.sin(t * 0.8) * 0.025; },
    },
    {
      id: "atomiser", name: "Spritz the perfume", ...RIGHT, at: [1.42, 0, -0.42], narrow: [0.5, 0, -0.9], scale: 1.05, narrowScale: 0.8, shadow: 0.13, lasts: 1.8, burst: { shape: "star", color: "#ffd0ea", from: [0, 0.27, 0.1] }, onTap: () => sound.play("whoosh"),
      move: ({ part, since, root, home, spark }) => {
        const s = since < 1.8 ? since : 0, p = Math.max(hop(s / 0.35), hop((s - 0.5) / 0.35)); part("bulb").scale.set(1 - 0.35 * p, 1 - 0.15 * p, 1 - 0.35 * p); root.position.y = home.y + 0.02 * p;
        const again = since > 0.6 && since < 1.8; if (again && !root.userData.puffed) spark([0, 0.27, 0.1], "heart", "#ffa8d4"); root.userData.puffed = again;
      },
    },
  ],
  closet: [
    { id: "fluffycat", name: "Pet the cat", ...PET, scale: 1.12, shadow: 0.27, lasts: 4, move: pet({ tail: 1.7 }), burst: { shape: "heart", color: "#ff8fc4", from: [0, 0.42, 0.05] }, onTap: () => sound.voice("meow") },
    {
      id: "recordplayer", name: "Play a record", ...LEFT, scale: 1.18, narrowScale: 0.72, shadow: 0.3, lasts: 7.2, burst: { shape: "note", color: "#ff6fb8", from: [-0.05, 1.0, 0.2] }, onTap: () => sound.beat(),
      move: ({ part, since, dt, root, home }) => { const k = swell(since, 7.2, 2); part("disc").rotation.y -= dt * 5 * k; part("arm").rotation.y = 0.55 * (1 - k); root.position.y = home.y; root.rotation.z = k * 0.02 * Math.sin(now(since, 7.2) * 6.98); },
    },
    {
      id: "slipper", name: "Lift the glass slipper", ...RIGHT, scale: 1.12, narrowScale: 0.74, shadow: 0.3, lasts: 5, burst: { shape: "star", color: "#ffd0ea", from: [0, 0.75, 0.1] }, onTap: () => sound.play("sparkle"),
      move: ({ part, since, dt, t }) => { const k = swell(since, 5, 1.4), s = part("shoe"), y0 = (s.userData.y0 ??= s.position.y) as number; s.position.y = y0 + 0.07 * k + 0.006 * Math.sin(t * 1.4); s.rotation.y += dt * ((t ? 0.35 : 0) + 3 * k); s.rotation.x = -0.12 * k; },
    },
  ],
  terrace: [
    { id: "flamingo", name: "Dance with the flamingo", ...PET, at: [1.12, 0, 0.16], scale: 1.05, narrowScale: 0.72, shadow: 0.2, lasts: 4, move: pet({ tail: 4 }), burst: { shape: "heart", color: "#ff7aa8", from: [0, 0.8, 0.1] }, onTap: () => sound.chime([10, 14, 17, 14, 22], 0.1, 0.09) },
    {
      id: "bubblecart", name: "Start the bubble cart", ...LEFT, scale: 1.12, narrowScale: 0.72, shadow: 0.4, lasts: 8, burst: { shape: "star", color: "#bff0ff", from: [0, 0.6, 0.1] }, onTap: () => sound.chime([22, 27, 29, 34, 31, 36], 0.12, 0.06),
      move: ({ part, since, root, home, t }) => {
        const on = since < 8; root.position.y = home.y + (on ? 0.006 * Math.abs(Math.sin(since * 16)) : 0);
        for (let i = 0; i < 9; i++) {
          const b = part(`bubble${i}`), q = (((on ? since : t) * (on ? 0.42 : 0.1) + i / 9) % 1), show = on ? since > i * 0.12 : i % 3 === 0 && t > 0;
          b.visible = show; b.position.set(Math.sin(i * 2.4 + q * 4) * (0.05 + 0.24 * q), 0.56 + q * 1.15, 0.2 * q + Math.cos(i * 1.7 + q * 3) * 0.1 * q); b.scale.setScalar(Math.max(0.001, Math.min(1, q * 6) * Math.min(1, (1 - q) * 12)));
        }
      },
    },
    {
      id: "bigball", name: "Bounce the beach ball", ...RIGHT, at: [1.62, FLOOR, -0.55], scale: 1.0, narrowScale: 0.8, shadow: 0.2, lasts: 2.6, burst: { shape: "star", color: "#ffd36b", from: [0, 0.4, 0.1] }, onTap: () => sound.chime([10, 17, 22], 0.4, 0.08),
      move: ({ part, since }) => {
        const s = since < 2.6 ? since : 9, b = part("ball"), y = hop(s / 0.9) * 0.75 + hop((s - 0.9) / 0.7) * 0.42 + hop((s - 1.6) / 0.5) * 0.2 + hop((s - 2.1) / 0.35) * 0.07, flat = since < 2.6 ? 0.12 * Math.max(hop((s - 0.86) / 0.1), hop((s - 1.56) / 0.1)) : 0;
        b.position.y = 0.2 + y - 0.2 * flat; b.scale.set(1 + flat * 0.6, 1 - flat, 1 + flat * 0.6); b.rotation.set(-0.35, since < 2.6 ? ease(since / 2.6) * Math.PI * 2 : 0, 0.25);
      },
    },
    {
      id: "starpinata", name: "Tap the star piñata", ...ABOVE, scale: 1.05, lasts: 4.5, burst: { shape: "star", color: "#ffe08a", from: [0, 0, 0.12] }, onTap: () => sound.play("unlock"),
      move: ({ part, since, t, root, spark }) => { const k = since < 4.5 ? Math.exp(-since * 0.8) : 0, s = part("swing"); s.rotation.z = 0.03 * Math.sin(t * 0.9) + 0.42 * k * Math.sin(now(since, 4.5) * 5.2); s.rotation.y = 0.9 * k * Math.sin(now(since, 4.5) * 3); const late = since > 0.45 && since < 4.5; if (late && !root.userData.popped) spark([0, 0, 0.12], "heart", "#ff6fb0"); root.userData.popped = late; },
    },
  ],
  premiere: [
    { ...poodle, from: "glamour-bedroom" },
    {
      id: "filmcamera", name: "Roll the film camera", ...LEFT, yaw: 0.75, scale: 1.0, narrowScale: 0.68, shadow: 0.32, lasts: 5, burst: { shape: "star", color: "#ffffff", from: [0, 0.95, 0.3] }, onTap: () => sound.play("shutter"),
      move: ({ part, since, dt }) => { const k = swell(since, 5, 2); part("reelA").rotation.x += dt * 5 * k; part("reelB").rotation.x += dt * 4.4 * k; part("crank").rotation.x += dt * 9 * k; },
    },
    {
      id: "popcorn", name: "Pop some popcorn", ...RIGHT, scale: 1.12, narrowScale: 0.74, shadow: 0.3, lasts: 5, burst: { shape: "star", color: "#fff2c8", from: [0, 1.0, 0.1] }, onTap: () => sound.chime([31, 34, 29, 36, 32, 38, 30, 35, 33, 37], 0.13, 0.05),
      move: ({ part, since }) => { for (let i = 0; i < 10; i++) { const c = part(`corn${i}`), q = (now(since, 5) * 1.5 + i * 0.37) % 1, on = since < 5 && since > i * 0.09; c.visible = on; c.position.set(Math.sin(i * 2.4) * 0.09, 0.47 + 0.24 * hop(q), Math.cos(i * 2.4) * 0.07); c.rotation.set(q * 6, i, q * 4); } },
    },
    {
      id: "starlight", name: "Light up the star", ...ABOVE, lasts: 9, burst: { shape: "star", color: "#ffe6b0", from: [0, 0, 0.12] }, onTap: () => sound.play("sparkle"),
      move: ({ part, since, dt, t, light }) => { const k = swell(since, 9, 0.9), s = part("star"); s.rotation.y += dt * ((t ? 0.3 : 0) + 1.6 * k); s.scale.setScalar(1 + 0.05 * k * Math.sin(now(since, 9) * 5)); light(0.7 * k, s.rotation.y * 0.35); },
    },
  ],
};

/** A plaything borrowed from one of the rooms above. */
const visit = (room: keyof typeof HOME, id: string): Thing => { const q = HOME[room].find((x) => x.id === id)!; return { ...q, from: q.from ?? `glamour-${room}` }; };
export const THINGS = {
  ...HOME,
  paris: [{ ...poodle, from: "glamour-bedroom" }, visit("bedroom", "atomiser")],
  beach: [visit("terrace", "flamingo"), visit("terrace", "bubblecart")],
  dressing: [visit("closet", "fluffycat"), visit("premiere", "filmcamera"), visit("bedroom", "jewelbox")],
};
