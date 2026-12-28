import * as THREE from "three";
import { CARRY, EXPRESSIONS, POSES, type Vec3 } from "./poses";
import { HOLDS } from "./holds";
import type { SharedUniforms } from "./fabric";

const D = Math.PI / 180;
const tmpE = new THREE.Euler(), tmpQ = new THREE.Quaternion(), tmpV = new THREE.Vector3();
const quat = ([x, y, z]: Vec3, out = new THREE.Quaternion()) => out.setFromEuler(tmpE.set(x * D, y * D, z * D, "XYZ"));
const ease = (t: number) => t * t * (3 - 2 * t);
const clamp = THREE.MathUtils.clamp;

export type Performance = "none" | "twirl" | "walk" | "transform";

/** Drives the skeleton: blends poses and layers breathing, weight shifts, gaze, blinking,
 *  runway walks and twirls on top. No React in here. */
export class Animator {
  pose = "dollbox";
  expression = "sweet";
  shoes = { heel: 0, lift: 0 };
  /** Degrees the arms must stay clear of a wide skirt. */
  clear = 0;
  /** Resting eyelid droop that belongs to a world's doll style. */
  lids = 0;
  carry = false;
  /** Which way the right hand is holding something: a key of HOLDS. */
  grip = "";
  /** Viewer direction in doll space, -1..1, so the doll can look back at you. */
  look = new THREE.Vector2();
  yaw = 0;
  spin = 0;
  root = new THREE.Vector3();
  morphs: Record<string, number> = {};
  gaze = new THREE.Vector2();
  private t = Math.random() * 20;
  private cur = new Map<string, THREE.Quaternion>();
  private perf: Performance = "none";
  private pt = 0;
  private blinkAt = 1.5;
  private blink = 0;
  private sway = new THREE.Vector3();
  private swayV = new THREE.Vector3();
  private twist = 0;
  private twistV = 0;
  private lastYaw = 0;
  private lastRoot = new THREE.Vector3();
  private hipOff = new THREE.Vector3();
  private glance = new THREE.Vector2();
  private glanceAt = 3;
  private react: { morphs: Record<string, number>; until: number } | null = null;
  private restHips = new THREE.Vector3();
  private rest: { ankle: number };
  walkDepth = 1.5;

  constructor(private bones: Record<string, THREE.Bone>, private shared: SharedUniforms) {
    this.restHips.copy(bones.hips.position);
    for (const n in bones) this.cur.set(n, quat(POSES.dollbox.bones[n] ?? [0, 0, 0]));
    bones.hips.updateMatrixWorld(true);
    this.rest = { ankle: 0.066 };
  }

  /** Starts a performance straight away; whatever was playing blends out instead of snapping. */
  perform(p: Performance) { if (this.perf === p && p !== "none" && this.pt < 0.4) return; const d = this.outYaw - this.yaw; this.left = Math.atan2(Math.sin(d), Math.cos(d)); this.perf = p; this.pt = 0; }
  private left = 0;
  get performing() { return this.perf; }
  smileAt(kind: string, seconds: number) { this.react = { morphs: EXPRESSIONS[kind].morphs, until: this.t + seconds }; }

  update(dtRaw: number) {
    const dt = Math.min(dtRaw, 1 / 20), B = this.bones;
    this.t += dt; this.pt += dt;
    const t = this.t, pose = POSES[this.pose] ?? POSES.dollbox;
    let perfYaw = 0, walk = 0, phase = 0, armsUp = 0;
    const goal = new THREE.Vector3();

    if (this.perf === "twirl" || this.perf === "transform") {
      const T = this.perf === "twirl" ? 1.5 : 2.6, turns = this.perf === "twirl" ? 1 : 3;
      const k = clamp(this.pt / T, 0, 1);
      perfYaw = ease(ease(k)) * Math.PI * 2 * turns;
      armsUp = Math.sin(k * Math.PI);
      if (this.perf === "transform") goal.y = 0.10 * Math.sin(k * Math.PI);
      if (k >= 1) this.perf = "none";
    } else if (this.perf === "walk") {
      // down the runway, pose, turn, back, turn
      const speed = 0.72, leg = this.walkDepth / speed, turn = 0.9, hold = 1.5;
      const marks = [leg, leg + hold, leg + hold + turn, 2 * leg + hold + turn, 2 * leg + hold + 2 * turn];
      const p = this.pt, fade = (x: number) => clamp(x / 0.35, 0, 1);
      if (p < marks[0]) { goal.z = p * speed; walk = Math.min(fade(p), fade(marks[0] - p)); }
      else if (p < marks[1]) goal.z = this.walkDepth;
      else if (p < marks[2]) { goal.z = this.walkDepth; perfYaw = ease((p - marks[1]) / turn) * Math.PI; walk = 0.35; }
      else if (p < marks[3]) { goal.z = this.walkDepth - (p - marks[2]) * speed; perfYaw = Math.PI; walk = Math.min(fade(p - marks[2]), fade(marks[3] - p)); }
      else if (p < marks[4]) { perfYaw = Math.PI + ease((p - marks[3]) / turn) * Math.PI; walk = 0.35; }
      else this.perf = "none";
      phase = p * speed / 0.98 * Math.PI * 2;
    }

    // pose blending
    const k = 1 - Math.exp(-dt * 7);
    const target = new THREE.Quaternion();
    for (const n in B) {
      let r: Vec3 = pose.bones[n] ?? [0, 0, 0];
      if (this.carry && CARRY[n] && walk < 0.5) r = CARRY[n];
      const held = HOLDS[this.grip]?.[n];
      if (held) r = held;
      else if (this.clear && n.startsWith("upperArm") && r[0] > -20) { const s = n.endsWith("L") ? 1 : -1, z = Math.max(r[2] * s, -36 + this.clear); r = [r[0], r[1], z * s]; }
      quat(r, target);
      if (walk > 0) { const w = walkCycle(n, phase); if (w && !held && !(this.carry && CARRY[n])) target.slerp(quat(w, tmpQ), walk); }
      if (armsUp > 0) { const a = TWIRL[n]; if (a && !held) target.slerp(quat(a, tmpQ), armsUp * 0.85); }
      this.cur.get(n)!.slerp(target, walk > 0 ? 1 - Math.exp(-dt * 14) : k);
    }
    for (const n in B) B[n].quaternion.copy(this.cur.get(n)!);

    // breathing, balance and little shifts of weight
    const br = Math.sin(t * 1.55), slow = Math.sin(t * 0.43), slow2 = Math.sin(t * 0.31 + 2);
    const add = (n: string, x: number, y: number, z: number) => B[n].quaternion.multiply(quat([x, y, z], tmpQ));
    add("chest", -1.1 * br, 0.8 * slow2, 0.5 * slow); add("spine", 0.5 * br, 0, 0.9 * slow);
    add("clavicleL", 0, 0, 0.9 * br); add("clavicleR", 0, 0, -0.9 * br);
    add("upperArmL", 0, 0, -0.7 * br + 0.8 * slow2); add("upperArmR", 0, 0, 0.7 * br + 0.8 * slow);
    add("handL", 1.5 * slow, 0, 1.5 * slow2); add("handR", 1.5 * slow2, 0, 1.5 * slow);
    for (const s of ["L", "R"]) { const q = s === "L" ? 1 : -1; add("ring1" + s, 0, 0, q * 2 * slow2); add("index1" + s, 0, 0, q * 2 * slow); }

    // the doll follows the viewer with eyes first, then head
    if (t > this.glanceAt) { this.glanceAt = t + 2.2 + Math.random() * 3.5; this.glance.set((Math.random() - 0.5) * 0.10, (Math.random() - 0.4) * 0.05); if (Math.random() < 0.5) this.glance.set(0, 0); }
    const lx = clamp(this.look.x, -1, 1), ly = clamp(this.look.y, -1, 1);
    this.gaze.lerp(tmpV2.set(lx * 0.17 + this.glance.x, ly * 0.10 + this.glance.y), 1 - Math.exp(-dt * 12));
    this.headLook.lerp(tmpV2.set(lx, ly), 1 - Math.exp(-dt * 3.5));
    add("neck", -this.headLook.y * 5, this.headLook.x * 12, 0); add("head", -this.headLook.y * 7 + 0.7 * br, this.headLook.x * 18 + 1.2 * slow, 1.6 * slow2);

    // shoes pitch the foot; the root lifts by the sole height
    for (const s of ["L", "R"]) { B["foot" + s].quaternion.multiply(quat([this.shoes.heel / D, 0, 0], tmpQ)); B["toes" + s].quaternion.multiply(quat([-this.shoes.heel / D, 0, 0], tmpQ)); }

    // keep the lowest foot on the floor whatever the legs do
    const h = pose.hips ?? [0, 0, 0];
    this.hipOff.lerp(tmpV.set(h[0], h[1], h[2]), k);
    B.hips.position.copy(this.restHips).add(this.hipOff);
    B.hips.parent!.updateMatrixWorld(true);
    const inv = B.hips.parent!.getWorldPosition(new THREE.Vector3()).y;
    const sole = (s: string) => {
      const a = B["foot" + s].getWorldPosition(new THREE.Vector3()).y - inv, b = B["toes" + s].getWorldPosition(new THREE.Vector3()).y - inv;
      return Math.min(a - this.rest.ankle - this.shoes.lift, b - 0.023 - this.shoes.lift + this.liftAtToes());
    };
    B.hips.position.y -= Math.min(sole("L"), sole("R"));

    // root motion
    this.root.lerp(goal, this.perf === "walk" ? 1 : 1 - Math.exp(-dt * 6));
    this.yaw += this.spin * dt; this.spin *= Math.exp(-dt * 3.2);
    this.left *= Math.exp(-dt * 5); const yaw = this.yaw + perfYaw + this.left; this.outYaw = yaw;

    // secondary motion springs for hair, skirts, ribbons, earrings
    const vYaw = clamp((yaw - this.lastYaw) / Math.max(dt, 1e-3), -9, 9); this.lastYaw = yaw;
    const vel = tmpV.copy(this.root).sub(this.lastRoot).divideScalar(Math.max(dt, 1e-3)); this.lastRoot.copy(this.root);
    const hipV = Math.sin(phase) * walk * 0.12;
    vel.applyAxisAngle(UP, -yaw).multiplyScalar(-0.13).add(new THREE.Vector3(hipV * 0.35, Math.abs(Math.sin(phase)) * walk * 0.012, 0));
    this.swayV.addScaledVector(vel.sub(this.sway), dt * 60).multiplyScalar(Math.exp(-dt * 6)); this.sway.addScaledVector(this.swayV, dt);
    this.twistV += (-vYaw * 0.11 - this.twist) * dt * 55; this.twistV *= Math.exp(-dt * 5); this.twist += this.twistV * dt;
    this.sway.clampLength(0, 0.22);
    // a fast spin lifts skirts and hair a little
    this.shared.uSway.value.copy(this.sway); this.shared.uSway.value.y += Math.min(Math.abs(this.twist) * 0.08, 0.05);
    this.shared.uTwist.value = clamp(this.twist, -0.75, 0.75); this.shared.uTime.value = t;

    // face
    if (t > this.blinkAt) { this.blinkAt = t + (Math.random() < 0.18 ? 0.28 : 2 + Math.random() * 3.6); this.blink = 0.0001; }
    if (this.blink > 0) { this.blink += dt / 0.19; if (this.blink >= 1) this.blink = 0; }
    const lid = this.blink > 0 ? Math.sin(this.blink * Math.PI) : 0;
    if (this.react && t > this.react.until) this.react = null;
    const want = this.react?.morphs ?? (EXPRESSIONS[this.expression] ?? EXPRESSIONS.sweet).morphs;
    for (const n of FACE) { const v = this.faceNow[n] ?? 0; this.faceNow[n] = v + ((want[n] ?? 0) - v) * (1 - Math.exp(-dt * 8)); }
    for (const n of FACE) this.morphs[n] = this.faceNow[n];
    this.morphs.smile += 0.05 * Math.sin(t * 0.6);
    this.morphs.blinkL = Math.max(this.morphs.blinkL, lid, this.lids); this.morphs.blinkR = Math.max(this.morphs.blinkR, lid, this.lids);
  }
  outYaw = 0;
  private headLook = new THREE.Vector2();
  private faceNow: Record<string, number> = {};
  /** With a heel, ankle and ball sit at different heights above the floor. */
  private liftAtToes() { const c = Math.cos(this.shoes.heel), s = Math.sin(this.shoes.heel); return 0.066 * c + 0.118 * s - 0.066; }
}
const UP = new THREE.Vector3(0, 1, 0), tmpV2 = new THREE.Vector2();
const FACE = ["blinkL", "blinkR", "smile", "sad", "mouthOpen", "pout", "browUp", "browDown", "wide"];

const TWIRL: Record<string, Vec3> = {
  clavicleL: [0, 0, 4], clavicleR: [0, 0, -4], upperArmL: [-10, -10, 26], upperArmR: [-10, 10, -26], foreArmL: [-10, -8, 24], foreArmR: [-10, 8, -24], handL: [0, 0, 14], handR: [0, 0, -14], head: [-6, 0, 0],
  upperLegL: [0, 0, -5], upperLegR: [0, 0, 5], lowerLegL: [0, 0, 1], lowerLegR: [0, 0, -1],
};

/** Hip-led catwalk: feet land on one line, arms swing opposite. */
function walkCycle(n: string, ph: number): Vec3 | null {
  const s = n.endsWith("L") ? 1 : -1, p = s > 0 ? ph : ph + Math.PI, w = Math.sin(p), lift = Math.max(0, Math.cos(p));
  switch (n) {
    case "hips": return [2, -8 * Math.sin(ph), 5 * Math.cos(ph)];
    case "spine": return [-1, 6 * Math.sin(ph), -4.5 * Math.cos(ph)];
    case "chest": return [-2, 9 * Math.sin(ph), -2 * Math.cos(ph)];
    case "neck": return [0, -4 * Math.sin(ph), 1 * Math.cos(ph)];
    case "head": return [1, -3 * Math.sin(ph), 0];
    case "upperLegL": case "upperLegR": return [-24 * w - 6 * lift, 0, -7.5 * s];
    case "lowerLegL": case "lowerLegR": return [4 + 46 * lift * lift + 6 * Math.max(0, -w), 0, 1.5 * s];
    case "footL": case "footR": return [-6 * w + 10 * Math.max(0, -w) - 8 * lift, 0, 4 * s];
    case "toesL": case "toesR": return [-22 * Math.max(0, -w), 0, 0];
    case "upperArmL": case "upperArmR": return [22 * w + 4, 0, -30 * s];
    case "foreArmL": case "foreArmR": return [-6 - 10 * Math.max(0, -w), 0, -5 * s];
    case "handL": case "handR": return [4 * w, 0, 8 * s];
  }
  return null;
}
