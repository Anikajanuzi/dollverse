import * as THREE from "three";
import type { Look, Outfit, Pattern, Slot } from "@/core/types";
import { LAYER } from "@/wardrobe/rules";
import { Animator } from "./animator";
import { HairCollider } from "./collider";
import { garmentPath, hairPath, loadMask, loadModel, type Model, type Part } from "./assets";
import { type FabricMaterial, type HideBox, makeFabric, makeShared, setHide, setPattern } from "./fabric";
import { applySkin, type HairMaterial, makeEye, makeHair, makeSkin } from "./flesh";

interface Worn { id: string; slot: Slot; model: Model; group: THREE.Group; fabrics: { m: FabricMaterial; part: Part }[]; reveal: number; attached: { node: THREE.Group; part: Part }[] }

const VARIANT = new Set(["satin", "cotton", "knit", "velvet", "wool", "vinyl", "leather", "brocade", "sequin", "denim"]);

/** The living doll: one skeleton that body, hair and any number of garments share.
 *  Framework-free so it can be reused outside React (thumbnails, tests). */
export class Doll {
  root = new THREE.Group();
  shared = makeShared();
  animator!: Animator;
  onArrive?: (slot: Slot) => void;
  private skeleton!: THREE.Skeleton;
  private collider!: HairCollider;
  private bodyGeo!: THREE.BufferGeometry;
  private bones: Record<string, THREE.Bone> = {};
  private skin!: ReturnType<typeof makeSkin>;
  private bodySkin!: ReturnType<typeof makeSkin>;
  private eyes!: { L: ReturnType<typeof makeEye>; R: ReturnType<typeof makeEye> };
  private lash = new THREE.MeshStandardMaterial({ color: "#140b12", roughness: 0.6, side: THREE.DoubleSide });
  private worn = new Map<Slot, Worn>();
  private hair?: { id: string; group: THREE.Group; mat: HairMaterial; ties: FabricMaterial[]; reveal: number };
  private morphMeshes = new Set<THREE.Mesh>();
  private staticMorphs: Record<string, number> = {};
  private style: Record<string, number> = {};
  private styleTarget: Record<string, number> = {};
  private want: { outfit: Outfit; look?: Look } = { outfit: {} };
  private ticket = 0;
  revealColor = new THREE.Color("#fff2b0");
  shadows = true;

  static async create() {
    const d = new Doll();
    const [model, a, b, c, e] = await Promise.all([loadModel("character.glb"), ...["face_a.webp", "face_b.webp", "face_c.webp", "face_d.webp"].map(loadMask)] as const) as [Model, ...THREE.Texture[]];
    for (const { name, position } of model.bones!) { const bone = new THREE.Bone(); bone.name = name; bone.position.copy(position); d.bones[name] = bone; }
    for (const { name, parent } of model.bones!) if (parent) d.bones[parent].add(d.bones[name]);
    d.root.add(d.bones.hips);
    d.bones.hips.updateMatrixWorld(true);
    d.skeleton = new THREE.Skeleton(model.bones!.map((q) => d.bones[q.name]));
    d.collider = new HairCollider(d.skeleton, model.bones!.findIndex((q) => q.name === "chest"));
    d.bodyGeo = model.parts.find((p) => p.name === "body")!.geometry;
    const masks = { a, b, c, d: e, rect: model.meta.face!, mouth: model.meta.mouth! };
    d.skin = makeSkin(masks, d.shared); d.bodySkin = makeSkin(masks, d.shared);
    d.eyes = { L: makeEye(1), R: makeEye(-1) };
    const mats: Record<string, THREE.Material> = {
      body: d.bodySkin, face: d.skin, lashes: d.lash, teeth: new THREE.MeshStandardMaterial({ color: "#fbf6f2", roughness: 0.25 }),
    };
    for (const p of model.parts) {
      const m = d.mesh(p, p.name === "eye_l" ? d.eyes.L : p.name === "eye_r" ? d.eyes.R : mats[p.name]);
      if (p.name === "lashes" || p.name.startsWith("eye")) m.castShadow = false;
      if (p.name.startsWith("eye")) m.receiveShadow = false;
      d.root.add(m);
    }
    d.animator = new Animator(d.bones, d.shared);
    return d;
  }

  private mesh(p: Part, mat: THREE.Material) {
    const m = new THREE.SkinnedMesh(p.geometry, mat);
    m.name = p.name; m.bind(this.skeleton, new THREE.Matrix4());
    m.frustumCulled = false; m.castShadow = true; m.receiveShadow = true;
    m.morphTargetDictionary = Object.fromEntries(p.morphNames.map((n, i) => [n, i]));
    m.morphTargetInfluences = p.morphNames.map((n) => this.staticMorphs[n] ?? this.style[n] ?? 0);
    if (p.morphNames.length) this.morphMeshes.add(m);
    return m;
  }

  setStyle(style: Record<string, number>, instant = false) { this.styleTarget = style; if (instant) this.style = { ...style }; }
  setSlip(color: string) { this.skin.u.uSlip.value.set(color); this.bodySkin.u.uSlip.value.set(color); }

  setLook(l: Look) {
    this.want.look = l;
    applySkin(this.skin, l); applySkin(this.bodySkin, l);
    const s: Record<string, number> = { s_curvy: 0, s_slim: 0, s_straight: 0, f_elf: l.elfEars };
    if (l.shape !== "classic") s["s_" + l.shape] = l.shapeAmount;
    for (const [k, v] of Object.entries(l.face)) s["f_" + k] = v;
    this.staticMorphs = s;
    this.root.scale.setScalar(l.height);
    for (const e of [this.eyes.L, this.eyes.R]) { e.u.uC1.value.set(l.eyeColor); e.u.uC2.value.set(l.eyeColor2); e.u.uPupil.value = { round: 0, star: 1, heart: 2 }[l.pupil]; }
    this.lash.color.set(l.makeup.brow).multiplyScalar(0.18);
    if (this.hair) this.tintHair(l);
    if (this.hair?.id !== l.hairStyle) void this.swapHair(l.hairStyle);
  }
  private tintHair(l: Look) {
    const h = this.hair!;
    h.mat.color.set(l.hairColor); h.mat.u.uTip.value.set(l.hairTips);
    for (const t of h.ties) t.color.set(this.tieColor());
  }
  private tieColor() { const o = this.want.outfit; const w = o.dress ?? o.top ?? o.outer; return w?.colors[w.colors.length > 1 ? 1 : 0] ?? "#f7a8cf"; }

  private async swapHair(id: string) {
    const model = await loadModel(hairPath(id));
    if (this.want.look?.hairStyle !== id || this.hair?.id === id) return;
    const group = new THREE.Group(), mat = makeHair(this.shared, this.collider.uniforms), ties: FabricMaterial[] = [];
    for (const p of model.parts) {
      if (p.material === "hair") group.add(this.mesh(p, mat));
      else { const f = makeFabric(p.material, { tri: true, wing: false, shared: this.shared }); ties.push(f); group.add(this.mesh(p, f)); }
    }
    const first = !this.hair;
    if (this.hair) this.discard(this.hair.group, [this.hair.mat, ...this.hair.ties]);
    this.hair = { id, group, mat, ties, reveal: first ? 3 : 1.0 };
    mat.u.uRevealColor.value.copy(this.revealColor);
    this.tintHair(this.want.look); this.root.add(group); this.fitHat();
  }

  /** Reconcile what is worn with `outfit`. Safe to call on every change; stale downloads are dropped. */
  async setOutfit(outfit: Outfit, animate = true): Promise<void> {
    this.want.outfit = outfit;
    const ticket = ++this.ticket;
    for (const [slot, w] of this.worn) if (outfit[slot]?.id !== w.id && !outfit[slot]) this.takeOff(slot);
    this.refresh();
    const jobs = (Object.entries(outfit) as [Slot, NonNullable<Outfit[Slot]>][]).map(async ([slot, item]) => {
      if (this.worn.get(slot)?.id === item.id) { this.dye(this.worn.get(slot)!, item.colors, item.pattern); return; }
      const model = await loadModel(garmentPath(item.id));
      const now = this.want.outfit[slot];
      if (ticket !== this.ticket && now?.id !== item.id) return;
      if (this.worn.get(slot)?.id === item.id) return;
      if (this.worn.has(slot)) this.takeOff(slot);
      this.putOn(slot, item.id, model, animate);
      this.dye(this.worn.get(slot)!, (now ?? item).colors, (now ?? item).pattern);
      this.refresh();
      if (animate) this.onArrive?.(slot);
    });
    const res = await Promise.allSettled(jobs);
    const bad = res.find((r) => r.status === "rejected") as PromiseRejectedResult | undefined;
    if (bad) throw bad.reason;
  }

  private putOn(slot: Slot, id: string, model: Model, animate: boolean) {
    const group = new THREE.Group(), fabrics: Worn["fabrics"] = [], attached: Worn["attached"] = [];
    group.name = id;
    for (const part of model.parts) {
      const m = makeFabric(part.material, { tri: part.tri, wing: part.wing, shared: this.shared, pattern: part.pattern as Pattern | undefined });
      m.u.uRevealColor.value.copy(this.revealColor); m.u.uReveal.value = animate ? 0 : 3;
      fabrics.push({ m, part });
      // nudge outer layers forward in depth so cloth never z-fights the layer beneath
      m.polygonOffset = true; m.polygonOffsetFactor = -LAYER[slot] * 0.4; m.polygonOffsetUnits = -LAYER[slot];
      if (part.attach) {
        const node = new THREE.Group(), mesh = new THREE.Mesh(part.geometry, m);
        const [x, y, z] = part.attach.at; mesh.position.set(-x, -y, -z); mesh.castShadow = true; mesh.frustumCulled = false;
        node.add(mesh); group.add(node); attached.push({ node, part });
      } else {
        const mesh = this.mesh(part, m);
        mesh.renderOrder = m.transparent ? LAYER[slot] : 0;
        if (m.transparent) mesh.castShadow = false;
        group.add(mesh);
      }
    }
    this.root.add(group);
    this.worn.set(slot, { id, slot, model, group, fabrics, reveal: animate ? 0 : 3, attached });
  }

  private dye(w: Worn, colors: string[], pattern: Pattern) {
    const main = colors[0], b = colors[1] ?? "#ffffff", c = colors[2] ?? b;
    for (const { m, part } of w.fabrics) {
      m.color.set(colors[part.zone] ?? main);
      m.sheenColor.set(colors[part.zone] ?? main).lerp(new THREE.Color("#ffffff"), 0.55);
      m.u.uColB.value.set(part.zone === 0 ? b : main); m.u.uColC.value.set(c);
      setPattern(m, part.zone === 0 && VARIANT.has(m.kind) ? pattern : m.kind === "tulle" && pattern === "sparkle" ? "sparkle" : "plain");
    }
  }

  private takeOff(slot: Slot) { const w = this.worn.get(slot); if (!w) return; this.worn.delete(slot); this.discard(w.group, w.fabrics.map((f) => f.m)); }
  private discard(g: THREE.Group, mats: THREE.Material[]) {
    g.traverse((o) => this.morphMeshes.delete(o as THREE.Mesh)); g.removeFromParent(); mats.forEach((m) => m.dispose());
  }

  /** Recompute what hides what, shoe height and hand poses. */
  private refresh() {
    const all = [...this.worn.values()];
    const boxes = (min: number): HideBox[] => all.filter((w) => LAYER[w.slot] > min && w.reveal >= 2.2).flatMap((w) => w.model.meta.hide ?? []);
    setHide(this.bodySkin.u, boxes(0));
    for (const w of all) { const h = boxes(LAYER[w.slot]); for (const f of w.fabrics) setHide(f.m.u, h); }
    const s = this.worn.get("shoes")?.model.meta;
    this.animator.shoes = { heel: s?.heel ?? 0, lift: s?.lift ?? 0 };
    this.animator.clear = Math.max(0, ...all.map((w) => w.model.meta.arms ?? 0));
    this.bodySkin.u.uMidriff.value = this.worn.has("top") && this.worn.has("bottom") ? 1 : 0;
    this.bodySkin.u.uStrap.value = this.worn.has("dress") || this.worn.has("top") ? 0 : 1;
    this.animator.carry = !!this.worn.get("bag"); this.animator.grip = !!this.worn.get("held");
    if (this.hair) for (const t of this.hair.ties) t.color.set(this.tieColor());
    this.fitHat();
  }
  /** A beret sits on the hair: flatten whatever would poke through the crown. */
  private fitHat() {
    if (!this.hair) return;
    const hat = this.worn.get("head")?.model.meta.hat;
    const buns = ["prima-bun", "space-buns", "star-ponytail"].includes(this.hair.id);
    setHide(this.hair.mat.u, hat ? [{ y: [buns ? 1.735 : 1.76, 3], arm: [-9, 9] }] : []);
  }

  slotOf(name: string) { for (const [s, w] of this.worn) if (w.id === name) return s; return null; }

  update(dt: number) {
    const an = this.animator;
    an.update(dt);
    this.root.position.set(an.root.x, an.root.y, an.root.z); this.root.rotation.y = an.outYaw;
    this.root.updateMatrixWorld(true);
    this.collider.update(this.root, [this.bodyGeo, ...[...this.worn.values()].filter((w) => w.slot !== "fantasy" && w.slot !== "held" && w.slot !== "bag").flatMap((w) => w.fabrics.map((f) => f.part.geometry))]);
    for (const k of new Set([...Object.keys(this.style), ...Object.keys(this.styleTarget)])) {
      const v = this.style[k] ?? 0, g = this.styleTarget[k] ?? 0; this.style[k] = Math.abs(g - v) < 1e-3 ? g : v + (g - v) * (1 - Math.exp(-dt * 5));
    }
    for (const m of this.morphMeshes) {
      const inf = m.morphTargetInfluences!, d = m.morphTargetDictionary!;
      for (const n in d) inf[d[n]] = an.morphs[n] ?? this.staticMorphs[n] ?? this.style[n] ?? 0;
    }
    for (const e of [this.eyes.L, this.eyes.R]) { e.u.uGaze.value.copy(an.gaze); e.u.uIris.value = 0.58 + 0.10 * (this.style.district ?? 0); }
    an.lids = 0.11 + 0.07 * (this.style.district ?? 0);
    let done = false;
    const speed = 1.75 / 0.85;
    for (const w of this.worn.values()) if (w.reveal < 2.2) {
      // start just under the garment so short pieces do not wait for the sweep
      if (w.reveal === 0) w.reveal = Math.max(0, Math.min(...w.fabrics.map((f) => f.part.geometry.boundingBox?.min.y ?? 0)) - 0.02);
      w.reveal += dt * speed; const v = w.reveal > 1.95 ? (done = true, w.reveal = 3) : w.reveal;
      for (const f of w.fabrics) f.m.u.uReveal.value = v;
    }
    if (this.hair && this.hair.reveal < 2.2) { this.hair.reveal += dt * 1.2; if (this.hair.reveal > 1.9) this.hair.reveal = 3; this.hair.mat.u.uReveal.value = this.hair.reveal; }
    if (done) this.refresh();
    for (const w of this.worn.values()) for (const a of w.attached) {
      const bone = this.bones[a.part.attach!.bone], rest = this.restOf(bone);
      const at = new THREE.Vector3(...a.part.attach!.at).sub(rest).applyMatrix4(bone.matrixWorld);
      a.node.position.copy(this.root.worldToLocal(at));
      const s = this.shared.uSway.value; a.node.rotation.set(-s.z * 2.2, this.shared.uTwist.value * 0.5, s.x * 2.2);
    }
  }
  private rests = new Map<string, THREE.Vector3>();
  private restOf(b: THREE.Bone) {
    let r = this.rests.get(b.name);
    if (!r) { r = new THREE.Vector3().setFromMatrixPosition(new THREE.Matrix4().copy(this.skeleton.boneInverses[this.skeleton.bones.indexOf(b)]).invert()); this.rests.set(b.name, r); }
    return r;
  }
  bonePosition(n: string, out = new THREE.Vector3()) { return this.bones[n].getWorldPosition(out); }
  dispose() { this.collider.dispose(); for (const s of [...this.worn.keys()]) this.takeOff(s); if (this.hair) this.discard(this.hair.group, [this.hair.mat, ...this.hair.ties]); this.skin.dispose(); this.bodySkin.dispose(); }
}
