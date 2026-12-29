import * as THREE from "three";
import { wornItems, type Look, type Outfit, type Pattern, type Slot } from "@/core/types";
import { LAYER } from "@/wardrobe/rules";
import { Animator } from "./animator";
import { HairCollider } from "./collider";
import { garmentPath, hairPath, loadMask, loadModel, type Model, type Part } from "./assets";
import { type FabricMaterial, type HideBox, makeFabric, makeShared, setHide, setPattern } from "./fabric";
import { applySkin, type HairMaterial, makeEye, makeHair, makeSkin } from "./flesh";

/** White cloth sends back about three quarters of the light, never all of it: keeps folds and seams readable. */
const calm = (c: THREE.Color) => c.multiplyScalar(1 - 0.27 * Math.min(1, 0.3 * c.r + 0.59 * c.g + 0.11 * c.b));

interface Worn { id: string; slot: Slot; model: Model; group: THREE.Group; fabrics: { m: FabricMaterial; part: Part }[]; reveal: number; attached: { node: THREE.Group; part: Part }[] }

const VARIANT = new Set(["satin", "cotton", "knit", "velvet", "wool", "vinyl", "leather", "brocade", "sequin", "denim"]);

/** How far something reaches to the side below the hips, in metres. */
function reach(o: THREE.Object3D) {
  let w = 0;
  o.traverse((q) => { const m = q as THREE.Mesh; if (!m.isMesh || !m.visible) return; const g = m.geometry; if (g.userData.girth === undefined) { const p = g.attributes.position; let far = 0; if (p) for (let i = 0; i < p.count; i += 3) if (p.getY(i) < 0.7) far = Math.max(far, Math.abs(p.getX(i))); g.userData.girth = far; } w = Math.max(w, g.userData.girth as number); });
  return w;
}

/** The colour of the cloth that covers the front of the body between two heights. */
function clothAt(w: Worn, lo: number, hi: number) {
  let best = w.fabrics[0], most = -1;
  for (const f of w.fabrics) {
    if (f.part.attach || f.m.transparent) continue;
    const g = f.part.geometry, key = `cover${lo}`; if (g.userData[key] === undefined) { const p = g.attributes.position; let n = 0; if (p) for (let i = 0; i < p.count; i++) { const y = p.getY(i); if (y > lo && y < hi && p.getZ(i) > 0) n++; } g.userData[key] = n; }
    if ((g.userData[key] as number) > most) { most = g.userData[key] as number; best = f; }
  }
  return best.m.color;
}

/** Where the cloth ends on the middle of the back, going up from the waist. A strap higher up does not count. */
function backEdge(model: Model) {
  const ys: number[] = [];
  for (const { attach, geometry } of model.parts) { const p = geometry.attributes.position; if (!attach && p) for (let i = 0; i < p.count; i++) if (Math.abs(p.getX(i)) < 0.03 && p.getZ(i) < 0 && p.getY(i) > 0.98) ys.push(p.getY(i)); }
  ys.sort((a, b) => a - b); let top = ys[0] ?? 9;
  for (const y of ys) { if (y - top > 0.035) break; top = y; }
  return top;
}
const HIDES = new WeakMap<Model, HideBox[]>();
/** What a garment hides. Where its back is cut lower than its front, the skin of the back stays. */
function hides(w: Worn): HideBox[] {
  let h = HIDES.get(w.model);
  if (!h) {
    const edge = w.slot === "dress" || w.slot === "top" ? backEdge(w.model) - 0.012 : 9;
    h = (w.model.meta.hide ?? []).flatMap((b) => (!b.back && b.arm[0] < -1 && b.y[1] < 9 && b.y[0] < edge && b.y[1] > edge ? [{ ...b, y: [b.y[0], edge] as [number, number] }, { ...b, y: [edge, b.y[1]] as [number, number], back: -1 }] : [b]));
    HIDES.set(w.model, h);
  }
  return h;
}

/** Too small, or too high, for hair to rest on. */
const SMALL = new Set<Slot>(["face", "helix", "nose", "septum", "brow", "lip", "navel", "clip", "waist", "wrist", "horns", "tail", "fangs", "marks"]);

/** Some pieces could not be loaded; everything else is on. */
export class MissingPieces extends Error { constructor(readonly ids: string[]) { super(`could not load ${ids.join(", ")}`); } }

/** Garments that must never read as bare skin, whatever colour the player picks. */
const COVERS = new Set<string>(["dress", "top", "bottom"]);
/** Moves a fabric colour just far enough from the skin tone to be seen as fabric. */
function clearOfSkin(c: THREE.Color, skin: THREE.Color) {
  const a = c.clone().convertLinearToSRGB(), b = skin.clone().convertLinearToSRGB(), d = Math.hypot(a.r - b.r, a.g - b.g, a.b - b.b), need = 0.20;
  if (d >= need) return c;
  const lum = b.r * 0.3 + b.g * 0.59 + b.b * 0.11, k = (need - d) * 1.25;
  a.r += (lum > 0.45 ? -0.35 : 1) * k; a.g += (lum > 0.45 ? -1 : 0.7) * k; a.b += (lum > 0.45 ? -0.5 : 1) * k; // rosier on fair skin, paler on deep skin
  return c.setRGB(THREE.MathUtils.clamp(a.r, 0, 1), THREE.MathUtils.clamp(a.g, 0, 1), THREE.MathUtils.clamp(a.b, 0, 1), THREE.SRGBColorSpace);
}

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
  revealColor = new THREE.Color("#fff2b0");
  /** Set by the host: resolves once the graphics driver can draw this object without stalling. */
  prepare: (o: THREE.Object3D) => Promise<void> = async () => {};
  private hairJob: Promise<void> = Promise.resolve();

  static async create() {
    const d = new Doll();
    const [model, a, b, c, e, g, h] = await Promise.all([loadModel("character.glb"), ...["face_a.webp", "face_b.webp", "face_c.webp", "face_d.webp", "face_e.webp", "face_f.webp"].map(loadMask)] as const) as [Model, ...THREE.Texture[]];
    for (const { name, position } of model.bones!) { const bone = new THREE.Bone(); bone.name = name; bone.position.copy(position); d.bones[name] = bone; }
    for (const { name, parent } of model.bones!) if (parent) d.bones[parent].add(d.bones[name]);
    d.root.add(d.bones.hips);
    d.bones.hips.updateMatrixWorld(true);
    d.skeleton = new THREE.Skeleton(model.bones!.map((q) => d.bones[q.name]));
    d.collider = new HairCollider(d.skeleton, model.bones!.findIndex((q) => q.name === "chest"));
    d.bodyGeo = model.parts.find((p) => p.name === "body")!.geometry;
    const masks = { a, b, c, d: e, e: g, f: h, rect: model.meta.face!, mouth: model.meta.mouth! };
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
  setSlip(color: string) { this.slip = color; this.tintSlip(); }
  private slip = "#e8dcff";
  private tintSlip() { for (const m of [this.skin, this.bodySkin]) clearOfSkin(m.u.uSlip.value.set(this.slip), this.skin.color); }

  setLook(l: Look) {
    this.want.look = l;
    applySkin(this.skin, l); applySkin(this.bodySkin, l); this.tintSlip();
    for (const w of this.worn.values()) { const o = this.want.outfit[w.slot]; if (o && COVERS.has(w.slot)) this.dye(w, o.colors, o.pattern); }
    this.line();
    const s: Record<string, number> = { s_curvy: 0, s_slim: 0, s_straight: 0, f_elf: l.elfEars };
    if (l.shape !== "classic") s["s_" + l.shape] = l.shapeAmount;
    for (const [k, v] of Object.entries(l.face)) s["f_" + k] = v;
    this.staticMorphs = s;
    this.root.scale.setScalar(l.height);
    for (const e of [this.eyes.L, this.eyes.R]) { const own = e === this.eyes.R ? l.otherEye : null; e.u.uC1.value.set(own?.[0] ?? l.eyeColor); e.u.uC2.value.set(own?.[1] ?? l.eyeColor2); e.u.uPupil.value = { round: 0, star: 1, heart: 2, cat: 3, flower: 4 }[l.pupil]; }
    if (l.makeup.lash) this.lash.color.set(l.makeup.lash); else this.lash.color.set(l.makeup.brow).multiplyScalar(0.18);
    if (this.hair) this.tintHair(l);
    if (this.hair?.id !== l.hairStyle && this.wantHair !== l.hairStyle) this.hairJob = this.swapHair(this.wantHair = l.hairStyle);
  }
  private wantHair = "";
  /** Settles when the chosen hairstyle is on, or could not be loaded. */
  get hairReady() { return this.hairJob; }
  retryHair() { this.wantHair = ""; if (this.want.look) this.setLook(this.want.look); }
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
    this.root.add(group); group.visible = false; await this.prepare(group); group.visible = true;
    if (this.want.look?.hairStyle !== id) { this.discard(group, [mat, ...ties]); return; }
    if (this.hair) this.discard(this.hair.group, [this.hair.mat, ...this.hair.ties]);
    this.hair = { id, group, mat, ties, reveal: 3 };
    mat.u.uRevealColor.value.copy(this.revealColor);
    this.tintHair(this.want.look); this.fitHat();
  }

  /** Reconcile what is worn with `outfit`. Safe to call on every change; stale downloads are dropped. */
  async setOutfit(outfit: Outfit, animate = true): Promise<void> {
    this.want.outfit = outfit;
    for (const [slot, w] of this.worn) if (outfit[slot]?.id !== w.id && !outfit[slot]) this.takeOff(slot);
    this.refresh();
    const jobs = wornItems(outfit).map(async ([slot, item]) => {
      if (this.worn.get(slot)?.id === item.id) { this.dye(this.worn.get(slot)!, item.colors, item.pattern); this.line(); return; }
      const model = await loadModel(garmentPath(item.id));
      if (this.want.outfit[slot]?.id !== item.id || this.worn.get(slot)?.id === item.id) return;
      const made = this.make(slot, item.id, model, animate);
      made.group.visible = false; this.root.add(made.group); await this.prepare(made.group); made.group.visible = true;
      const now = this.want.outfit[slot];
      if (now?.id !== item.id || this.worn.get(slot)?.id === item.id) { this.discard(made.group, made.fabrics.map((f) => f.m)); return; }
      if (this.worn.has(slot)) this.takeOff(slot);
      this.worn.set(slot, made);
      this.dye(this.worn.get(slot)!, (now ?? item).colors, (now ?? item).pattern);
      this.refresh();
      if (animate) this.onArrive?.(slot);
    });
    // one piece that fails must not keep the rest, or the doll, off the stage
    const res = await Promise.allSettled(jobs), ids = wornItems(outfit).map(([, w]) => w.id);
    const bad = res.flatMap((r, i) => { if (r.status === "fulfilled") return []; console.error("garment", ids[i], r.reason); return [ids[i]]; });
    if (bad.length) throw new MissingPieces(bad);
  }

  private make(slot: Slot, id: string, model: Model, animate: boolean): Worn {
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
        const [x, y, z] = part.attach.from ?? part.attach.at; mesh.position.set(-x, -y, -z); mesh.castShadow = true; mesh.frustumCulled = false;
        node.add(mesh); group.add(node); attached.push({ node, part });
      } else {
        const mesh = this.mesh(part, m);
        mesh.renderOrder = m.transparent ? LAYER[slot] : 0;
        if (m.transparent) mesh.castShadow = false;
        group.add(mesh);
      }
    }
    return { id, slot, model, group, fabrics, reveal: animate ? 0 : 3, attached };
  }

  private dye(w: Worn, colors: string[], pattern: Pattern) {
    const main = colors[0], b = colors[1] ?? "#ffffff", c = colors[2] ?? b;
    for (const { m, part } of w.fabrics) {
      m.color.set(colors[part.zone] ?? main); if (COVERS.has(w.slot)) clearOfSkin(m.color, this.skin.color); if (VARIANT.has(m.kind)) calm(m.color);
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
    const boxes = (min: number): HideBox[] => all.filter((w) => LAYER[w.slot] > min && w.reveal >= 2.2).flatMap(hides);
    const close = (b: HideBox) => (b.back === 2 ? { ...b, back: 1 as const } : b); // legs and stockings show through an open robe
    setHide(this.bodySkin.u, boxes(0).map(close));
    const outer = this.worn.has("outer") ? reach(this.worn.get("outer")!.group) : 0; // a skirt wider than the coat falls in front of it
    for (const w of all) { const over = boxes(LAYER[w.slot]), h = w.slot === "legs" || (outer && (w.slot === "dress" || w.slot === "bottom") && reach(w.group) > outer) ? over.map(close) : over; for (const f of w.fabrics) setHide(f.m.u, h); }
    const s = this.worn.get("shoes")?.model.meta;
    // shoes waiting underneath a mermaid tail do not lift her off the floor
    const tail = [...this.worn.values()].some((w) => (w.slot === "bottom" || w.slot === "dress") && (w.model.meta.hide ?? []).some((b) => b.y[0] < -0.5 && b.y[1] > 0.9));
    this.animator.shoes = tail ? { heel: 0, lift: 0 } : { heel: s?.heel ?? 0, lift: s?.lift ?? 0 };
    this.animator.clear = Math.max(0, ...all.map((w) => w.model.meta.arms ?? 0));
    this.bodySkin.u.uMidriff.value = this.worn.has("top") && this.worn.has("bottom") ? 1 : 0;
    this.bodySkin.u.uCami.value = this.worn.has("dress") || this.worn.has("top") ? 0 : 1;
    this.line();
    const navel = this.worn.get("navel"); if (navel) navel.group.visible = this.worn.has("top") && this.worn.has("bottom"); // otherwise it would sit on the slip
    this.animator.carry = !!this.worn.get("bag"); this.animator.grip = this.worn.get("held")?.model.meta.grip ?? "";
    if (this.hair) for (const t of this.hair.ties) t.color.set(this.tieColor());
    this.fitHat();
  }
  /** Dressed, the built-in slip turns into the lining of what is worn, so it never shows as an undergarment. */
  private line() {
    const u = this.bodySkin.u, dress = this.worn.get("dress"), hip = dress ?? (this.worn.has("top") ? this.worn.get("bottom") : undefined);
    u.uBare.value = dress ? 1 : 0; u.uLined.value.set(dress ? 1 : 0, hip ? 1 : 0);
    if (dress) u.uLinTop.value.copy(clothAt(dress, 1.1, 1.3)); if (hip) u.uLinHip.value.copy(clothAt(hip, 0.84, 1.03));
  }
  /** A beret sits on the hair: flatten whatever would poke through the crown. */
  private fitHat() {
    if (!this.hair) return;
    const hat = this.worn.get("head")?.model.meta.hat;
    const buns = ["prima-bun", "space-buns", "star-ponytail", "half-up", "cloud-puffs", "plaited-crown", "ribbon-ponytail"].includes(this.hair.id);
    const under: HideBox[] = hat ? [{ y: [hat > 1 ? hat : buns ? 1.735 : 1.76, 3], arm: [-9, 9] }] : [];
    for (const m of [this.hair.mat, ...this.hair.ties]) setHide(m.u, under); // bows and bands go under the hat with the hair
  }

  slotOf(name: string) { for (const [s, w] of this.worn) if (w.id === name) return s; return null; }

  update(dt: number) {
    const an = this.animator;
    an.update(dt);
    this.root.position.set(an.root.x, an.root.y, an.root.z); this.root.rotation.y = an.outYaw;
    this.root.updateMatrixWorld(true);
    this.collider.update(this.root, [this.bodyGeo, ...[...this.worn.values()].filter((w) => w.slot !== "fantasy" && w.slot !== "held" && w.slot !== "bag" && w.id !== "wishing-stars" && !SMALL.has(w.slot)).flatMap((w) => w.fabrics.map((f) => f.part.geometry))]);
    for (const k of new Set([...Object.keys(this.style), ...Object.keys(this.styleTarget)])) {
      const v = this.style[k] ?? 0, g = this.styleTarget[k] ?? 0; this.style[k] = Math.abs(g - v) < 1e-3 ? g : v + (g - v) * (1 - Math.exp(-dt * 5));
    }
    for (const m of this.morphMeshes) {
      const inf = m.morphTargetInfluences!, d = m.morphTargetDictionary!;
      for (const n in d) inf[d[n]] = an.morphs[n] ?? this.staticMorphs[n] ?? this.style[n] ?? 0;
    }
    for (const e of [this.eyes.L, this.eyes.R]) { e.u.uGaze.value.copy(an.gaze); e.u.uIris.value = 0.58 + 0.10 * (this.style.district ?? 0); }
    an.lids = 0.11 + 0.23 * (this.style.district ?? 0);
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
  /** How far the clothes reach to the side near the floor, in metres. */
  girth() {
    let w = 0.16; for (const o of this.root.children) w = Math.max(w, reach(o));
    return Math.min(0.9, w);
  }
  dispose() { this.collider.dispose(); for (const s of [...this.worn.keys()]) this.takeOff(s); if (this.hair) this.discard(this.hair.group, [this.hair.mat, ...this.hair.ties]); this.skin.dispose(); this.bodySkin.dispose(); }
}
