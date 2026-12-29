import { sound } from "@/audio/sound";
import { wave, type Act, type Thing } from "@/engine/things";

const FLOOR = -0.14, { ease, hop } = wave;
/** Rises to 1 at the start of a movement and falls back at its end. */
const swell = (s: number, lasts: number) => (s < lasts ? ease(Math.min(1, s * 2.5)) * ease(Math.min(1, (lasts - s) * 1.6)) : 0);
/** True on the one frame in which the movement passes a moment. */
const passes = ({ since, dt }: Act, at: number) => since < Infinity && since >= at && since - dt < at;

/** Three flashes, then the pictures slide out. */
export const photobooth: Thing = {
  id: "photobooth", name: "Pose in the photo booth", at: [-1.62, FLOOR, -1.15], narrow: [-0.52, FLOOR, -2.0], narrowScale: 0.72, yaw: 0.42, scale: 0.92, shadow: 0.55, lasts: 6, onTap: () => sound.play("shutter"),
  move: (a) => {
    const { part, since, t, spark, calm } = a, s = since < 6 ? since : -1; let f = 0; for (const at of [0.05, 0.85, 1.65]) f += s > at ? Math.exp(-(s - at) * 6) : 0;
    if (passes(a, 0.85) || passes(a, 1.65)) sound.play("shutter"); if (passes(a, 2.4)) { sound.play("sparkle"); spark([0.27, 0.9, 0.35], "star", "#ffe45c"); }
    part("flash").scale.set(1 + (calm ? 0.2 : 1.1) * f, 1 + (calm ? 0.2 : 2.6) * f, 1); part("curtain").scale.x = 1 + 0.10 * Math.sin(t * 1.1) + 0.12 * f;
    const p = part("strip"), out = s > 2.3 ? ease(Math.min(1, (s - 2.3) / 0.9)) * (1 - ease(Math.max(0, Math.min(1, (s - 5.4) / 0.5)))) : 0; p.visible = out > 0.01; p.scale.y = Math.max(out, 0.01); p.rotation.x = 0; p.position.y = ((p.userData.y0 ??= p.position.y) as number) - 0.24 * out;
  },
};
const COLORS = ["#ff8ad0", "#7ef0ff", "#ffe45c"];
/** Three rockets, one after another. They are back in the crate for the next time. */
export const fireworks: Thing = {
  id: "fireworks", name: "Set off the fireworks", at: [1.5, FLOOR, -1.7], narrow: [0.45, FLOOR, -1.9], narrowScale: 0.8, yaw: -0.3, scale: 1.05, shadow: 0.36, lasts: 5, onTap: () => sound.play("whoosh"),
  move: (a) => {
    const { part, since, t, spark, calm } = a;
    for (let i = 0; i < 3; i++) {
      const s = since < 5 ? since - i * 0.75 : -1, r = part(`rocket${i}`), f = part(`flame${i}`); if (f.parent !== r) r.attach(f);
      const y0 = (r.userData.y0 ??= r.position.y) as number, x0 = (r.userData.x0 ??= r.position.x) as number, up = s > 0 ? Math.min(1, s / 0.8) : 0, side = (i - 1) * 0.35 - 0.2;
      r.visible = !(s > 0.8 && since < 4.6); r.position.set(x0 + side * up * up, y0 + (calm ? 1.2 : 1.75) * up * up, 0); r.rotation.z = -side * 0.5 * up; f.visible = s > 0 && up < 1; f.scale.y = 1 + 0.3 * Math.sin(t * 40);
      if (passes(a, i * 0.75 + 0.8)) { spark([x0 + side, 0.55 + (calm ? 1.2 : 1.75), 0.05], i === 1 ? "heart" : "star", COLORS[i]); sound.play("sparkle"); } if (i && passes(a, i * 0.75)) sound.play("whoosh");
    }
  },
};
export const sewing: Thing = {
  id: "sewing", name: "Run the sewing machine", at: [1.55, FLOOR, -0.9], narrow: [0.48, FLOOR, -1.75], narrowScale: 0.78, yaw: -0.35, scale: 1.0, shadow: 0.48, lasts: 4.5, burst: { shape: "heart", color: "#ff8fc4", from: [-0.2, 0.95, 0.1] }, onTap: () => sound.chime(Array.from({ length: 24 }, (_, i) => (i % 2 ? 3 : 6)), 0.15, 0.035),
  move: ({ part, since, dt }) => { const k = swell(since, 4.5), s = since < 4.5 ? since : 0, n = part("needle"), c = part("cloth"); n.position.y = ((n.userData.y0 ??= n.position.y) as number) - 0.018 * k * (0.5 + 0.5 * Math.sin(s * 34)); part("wheel").rotation.x += dt * 11 * k; const x0 = (c.userData.z0 ??= c.position.z) as number; c.position.z = x0 - 0.09 * Math.sin((s / 4.5) * Math.PI) + 0.002 * k * Math.sin(s * 34); },
};
export const jukebox: Thing = {
  id: "jukebox", name: "Pick a song on the jukebox", at: [-1.55, FLOOR, -0.95], narrow: [-0.5, FLOOR, -1.75], narrowScale: 0.75, yaw: 0.42, scale: 1.12, shadow: 0.5, lasts: 7.2, burst: { shape: "note", color: "#ff8ae0", from: [0, 1.2, 0.25] }, onTap: () => sound.beat(),
  move: ({ part, since, dt, t }) => { const k = swell(since, 7.2), b = since < 7.2 ? Math.exp(-((since % 0.45) / 0.45) * 4) : 0; part("record").rotation.z -= dt * (0.4 * (t ? 1 : 0) + 4.2 * k); for (let i = 0; i < 12; i++) part(`bulb${i}`).scale.setScalar(0.85 + 0.25 * Math.sin(t * 2 - i * 1.05) + 0.7 * k * Math.max(0, Math.sin(since * 9 - i * 1.05)) + 0.2 * b); },
};
