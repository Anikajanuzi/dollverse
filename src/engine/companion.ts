import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { BASE } from "./assets";

export interface CompanionLook { id: string; colors: string[]; charm: string | null; charmColor: string }
type Dye = { value: THREE.Color }[];
const NOISE = /* glsl */ `
  float h13(vec3 p){ p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
  float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(mix(h13(i),h13(i+vec3(1,0,0)),f.x),mix(h13(i+vec3(0,1,0)),h13(i+vec3(1,1,0)),f.x),f.y),mix(mix(h13(i+vec3(0,0,1)),h13(i+vec3(1,0,1)),f.x),mix(h13(i+vec3(0,1,1)),h13(i+vec3(1,1,1)),f.x),f.y),f.z); }`;

/** A dyeable material: the vertex colour says how much of each zone's colour a point takes. */
function dyed(dye: Dye, o: THREE.MeshPhysicalMaterialParameters, fur: number, gleam = 0) {
  const m = new THREE.MeshPhysicalMaterial({ vertexColors: true, ...o });
  m.onBeforeCompile = (s) => {
    s.uniforms.d0 = dye[0]; s.uniforms.d1 = dye[1]; s.uniforms.d2 = dye[2];
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vAt;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvAt = (modelMatrix * vec4(position, 1.)).xyz * 0. + position;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>\nvarying vec3 vAt; uniform vec3 d0, d1, d2;${NOISE}`)
      .replace("#include <color_fragment>", `vec3 zc = d0 * vColor.r + d1 * vColor.g + d2 * vColor.b; ${fur ? `float fz = n3(vAt * vec3(520., 150., 520.)) * .6 + n3(vAt * vec3(210., 70., 210.)) * .4; zc *= mix(1., .74 + .44 * fz, ${fur.toFixed(2)});` : ""} diffuseColor.rgb *= zc;`)
      .replace("#include <opaque_fragment>", `float rm = pow(1. - saturate(dot(normalize(normal), normalize(vViewPosition))), 3.); outgoingLight += zc * rm * ${(fur ? 0.34 : 0.16).toFixed(2)};${gleam ? ` outgoingLight += (.5 + .5 * cos(6.283 * (rm * 1.4 + vAt.y * 3. + vec3(0., .33, .67)))) * rm * ${gleam.toFixed(2)};` : ""}\n#include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => `pet${fur}:${gleam}`;
  return m;
}
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), files = new Map<string, Promise<THREE.Group>>();
function fetchPet(id: string) { let p = files.get(id); if (!p) { p = loader.loadAsync(`${BASE}/pets/${id}.glb`).then((g) => g.scene); p.catch(() => files.delete(id)); files.set(id, p); } return p; }

/** Dresses one creature or collar in materials. Geometry is shared with the cached file; materials are its own. */
function dress(src: THREE.Group, dye: Dye) {
  const root = src.clone(true).children[0] as THREE.Object3D, parts = new Map<string, THREE.Object3D>(), std = (o: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial({ vertexColors: true, ...o });
  const make: Record<string, () => THREE.Material> = {
    fur: () => dyed(dye, { roughness: 0.94, sheen: 0.7, sheenRoughness: 0.5, sheenColor: new THREE.Color("#fff2f6"), envMapIntensity: 0.55 }, 1),
    sleek: () => dyed(dye, { roughness: 0.5, clearcoat: 0.25, clearcoatRoughness: 0.45, sheen: 0.4, sheenRoughness: 0.4, sheenColor: new THREE.Color("#fff2f6"), envMapIntensity: 0.7 }, 0),
    silk: () => dyed(dye, { roughness: 0.5, side: THREE.DoubleSide, sheen: 0.6, sheenRoughness: 0.35, sheenColor: new THREE.Color("#ffffff"), envMapIntensity: 0.7 }, 0, 0.28),
    silk2: () => dyed(dye, { roughness: 0.36, side: THREE.DoubleSide, sheen: 0.6, sheenRoughness: 0.3, sheenColor: new THREE.Color("#ffffff"), clearcoat: 0.25, clearcoatRoughness: 0.4, envMapIntensity: 0.9 }, 0),
    gem: () => dyed(dye, { roughness: 0.08, clearcoat: 1, envMapIntensity: 2.4 }, 0, 0.6),
    blush: () => std({ roughness: 0.85, envMapIntensity: 0.4 }),
    pearl: () => std({ roughness: 0.22, clearcoat: 0.8, iridescence: 0.7, iridescenceIOR: 1.6, envMapIntensity: 1.1 }),
    shiny: () => std({ roughness: 0.22, clearcoat: 0.9, clearcoatRoughness: 0.12, envMapIntensity: 0.9 }),
    gold: () => std({ roughness: 0.25, metalness: 0.95, envMapIntensity: 1.7 }),
    glow: () => { const m = new THREE.MeshBasicMaterial({ vertexColors: true }); m.color.setScalar(1.35); return m; },
  };
  const mats = new Map<string, THREE.Material>();
  root.traverse((o) => {
    if (o.userData.part) parts.set(o.userData.part as string, o);
    const m = o as THREE.Mesh; if (!m.isMesh) return; const kind = (m.material as THREE.Material).name;
    if (!mats.has(kind)) mats.set(kind, (make[kind] ?? make.shiny)()); m.material = mats.get(kind)!; m.castShadow = kind !== "glow"; m.receiveShadow = kind !== "glow";
  });
  return { root, parts, mats: [...mats.values()] };
}
type Dressed = ReturnType<typeof dress>;
const FLIES: Record<string, number> = { butterfly: 0.98, "moonpetal-sprite": 0.86 };
const BIG = new Set(["pony", "unicorn", "pegasus"]);
export const petScale = (id: string) => (BIG.has(id) ? 1.18 : FLIES[id] ? 1.05 : 1.12);
const ease = (x: number) => x * x * (3 - 2 * x), hop = (x: number) => (x > 0 && x < 1 ? 4 * x * (1 - x) : 0);

/** The pet at the doll's side: loads one creature, dyes it, puts on its collar and keeps it breathing. */
export class Companion {
  root = new THREE.Group();
  id: string | null = null;
  /** Sits still when false. */
  moves = true;
  private body?: Dressed;
  private charm?: Dressed;
  private charmId: string | null = null;
  private dye: Dye = [0, 1, 2].map(() => ({ value: new THREE.Color("#ffffff") }));
  private charmDye: Dye = [0, 1, 2].map(() => ({ value: new THREE.Color("#ffffff") }));
  private turn = 0;
  private since = Infinity;
  private count = 0;
  private grown = 1;
  private y0 = new Map<THREE.Object3D, THREE.Vector3>();
  /** The spot on the floor it belongs to. */
  home = new THREE.Vector3(-0.72, 0, 0.34);
  yaw = 0.42;
  box = new THREE.Box3();
  prepare?: (o: THREE.Object3D) => Promise<void>;
  private shadow: THREE.Mesh;

  constructor() {
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, vertexShader: "varying vec2 v; void main(){ v = uv - .5; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }", fragmentShader: "varying vec2 v; void main(){ float d = length(v) * 2.; gl_FragColor = vec4(.10, .03, .14, .55 * smoothstep(1., .2, d)); }" });
    this.shadow = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), m); this.shadow.rotation.x = -Math.PI / 2; this.shadow.renderOrder = 1; this.shadow.visible = false; this.root.add(this.shadow);
  }

  /** Shows this pet, or none. Colours change at once; a new creature appears when it has loaded. */
  async set(p: CompanionLook | null | undefined) {
    const mine = ++this.turn;
    const paint = () => { if (!p) return; for (let i = 0; i < 3; i++) this.dye[i].value.set(p.colors[i] ?? p.colors[0]); this.charmDye.forEach((c) => c.value.set(p.charmColor)); };
    if (!p) { this.clear(); return; }
    const need = p.id !== this.id, [src, extra] = await Promise.all([need ? fetchPet(p.id) : null, p.charm ? fetchPet(`charm-${p.charm}`) : null]); if (mine !== this.turn) return;
    if (src) { const b = dress(src, this.dye); if (this.prepare) await this.prepare(b.root); if (mine !== this.turn) { b.mats.forEach((m) => m.dispose()); return; } this.clear(); this.body = b; this.id = p.id; this.root.add(b.root); this.grown = 0; this.measure(); }
    paint();
    if (need || this.charmId !== p.charm) {
      this.charm?.root.removeFromParent(); this.charm?.mats.forEach((m) => m.dispose()); this.charm = undefined; this.charmId = p.charm;
      if (extra && this.body) {
        const c = dress(extra, this.charmDye), up = c.root.userData.thing === "top", at = this.body.root.userData[up ? "top" : "neck"] as number[] | undefined, host = this.body.parts.get(up ? "head" : "base")!;
        if (at) { const [x, y, z, r, tilt = 0] = at; c.root.position.set(x, y, z).sub(host.position); c.root.scale.setScalar(r); c.root.rotation.x = tilt; host.add(c.root); this.charm = c; if (this.prepare) await this.prepare(c.root); }
      }
    }
  }
  private measure() { const s = petScale(this.id!); this.body!.root.scale.setScalar(s); this.body!.root.updateMatrixWorld(true); this.box.makeEmpty(); this.body!.root.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) { m.geometry.computeBoundingBox(); const b = m.geometry.boundingBox!.clone(); let q: THREE.Object3D | null = m; while (q && q !== this.root) { q.updateMatrix(); b.applyMatrix4(q.matrix); q = q.parent; } this.box.union(b); } }); const w = Math.min(0.62, this.box.max.x - this.box.min.x, 0.9) * 1.2; this.shadow.scale.set(w, Math.max(w, (this.box.max.z - this.box.min.z) * 0.95), 1); this.shadow.visible = true; }
  private clear() { for (const d of [this.charm, this.body]) { d?.root.removeFromParent(); d?.mats.forEach((m) => m.dispose()); } this.charm = this.body = undefined; this.id = this.charmId = null; this.shadow.visible = false; this.y0.clear(); }

  get here() { return !!this.body; }
  get height() { return FLIES[this.id ?? ""] ?? 0; }
  touch() { this.since = 0; this.count++; }
  /** Where its hearts fly from. */
  get heart(): [number, number, number] { return [this.root.position.x, this.root.position.y + this.height + (this.box.max.y - 0.05), this.root.position.z + 0.12]; }
  hit(ray: THREE.Ray, out: THREE.Vector3) { if (!this.body) return null; const b = this.box.clone().translate(new THREE.Vector3(0, this.height, 0)).translate(this.root.position); return ray.intersectBox(b, out); }

  update(t: number, dt: number) {
    const b = this.body; if (!b) return; if (!this.moves) t = 0;
    this.since += dt; this.grown = Math.min(1, this.grown + dt / 0.5); this.root.position.lerp(this.home, 1 - Math.exp(-dt * 6));
    const on = this.since < 4, s = on ? this.since : 0, k = on ? ease(Math.min(1, s * 4)) * ease(Math.min(1, (4 - s) * 2)) : 0, fly = this.height, still = !this.moves, big = BIG.has(this.id!), part = (n: string) => b.parts.get(n);
    const rest = (o: THREE.Object3D) => { let v = this.y0.get(o); if (!v) { v = o.position.clone(); this.y0.set(o, v); } return v; };
    const jump = still ? 0 : (hop(s / 0.42) * 0.13 + hop((s - 0.42) / 0.36) * 0.07) * (big ? 0.5 : 1), sq = on && !still ? 1 - 0.10 * hop((s - 0.78) / 0.25) + jump * 0.5 : 1;
    const g = this.grown, pop = g < 1 ? Math.sin(g * Math.PI * 0.5) * (1 + 0.18 * Math.sin(g * Math.PI)) : 1; b.root.scale.setScalar(petScale(this.id!) * Math.max(0.001, pop));
    b.root.position.y = jump + (fly ? fly + Math.sin(t * 1.5) * 0.035 : 0); b.root.position.x = fly ? Math.sin(t * 0.7) * 0.03 : 0; b.root.rotation.y = this.yaw + (fly ? Math.sin(t * 0.5) * 0.12 : 0);
    const base = part("base"), h = part("head"), tail = part("tail");
    if (base && !fly) base.scale.set(2 - sq, sq + Math.sin(t * 2.2) * 0.007, 2 - sq);
    if (h) { const y = rest(h); h.position.y = y.y * (fly ? 1 : sq + Math.sin(t * 2.2) * 0.007); const m = big ? 0.6 : 1; h.rotation.set((Math.sin(t * 0.9) * 0.04 - k * 0.12) * m, Math.sin(t * 0.43) * 0.26 * (1 - k) * m, (Math.sin(t * 0.6) * 0.05 + k * 0.20 * Math.sin(s * 5) * (this.count % 2 ? 1 : -1)) * m); }
    if (tail) tail.rotation.set(0, Math.sin(t * (big ? 1.1 : 2.4) * (1 + k * 1.2)) * (0.16 + k * 0.4) * (big ? 0.6 : 1), Math.sin(t * 0.8) * 0.06);
    const cyc = (t * 0.27) % 1, shut = Math.max(cyc > 0.968 && !still ? 1 : 0, k > 0.6 ? 0.8 : 0);
    for (const e of ["eyeL", "eyeR"]) { const q = part(e); if (q && h) { if (q.parent !== h) h.attach(q); q.scale.y += (1 - shut * 0.92 - q.scale.y) * 0.5; } }
    for (const [e, d] of [["earL", 1], ["earR", -1]] as const) { const q = part(e); if (q && h) { if (q.parent !== h) h.attach(q); q.rotation.z = d * (0.045 * Math.sin(t * 1.3) + (Math.sin(t * 0.71 + d) > 0.96 && !still ? 0.12 : 0) + jump * 4 + k * 0.14 * Math.abs(Math.sin(s * 8))); } }
    for (const [e, d] of [["wingL", 1], ["wingR", -1]] as const) { const q = part(e); if (!q) continue; if (fly) q.rotation.y = -d * (0.25 + (0.5 + 0.5 * Math.sin(t * (5 + k * 6))) * 0.75) * (still ? 0.5 : 1); else { q.rotation.z = d * (0.03 * Math.sin(t * 1.1) + k * 0.28 * Math.abs(Math.sin(s * 6))); q.rotation.y = d * 0.04 * Math.sin(t * 0.8); } }
    const sh = this.shadow; sh.position.set(0, 0.004, 0); sh.rotation.z = this.yaw; sh.visible = pop > 0.4;
  }
  /** For photographs of the pets themselves: without its shadow, or only its collar. */
  present(shadow: boolean, charmOnly: boolean) { if (!shadow) this.shadow.visible = false; const keep = new Set<THREE.Object3D>(); this.charm?.root.traverse((o) => keep.add(o)); this.body?.root.traverse((o) => { if ((o as THREE.Mesh).isMesh) o.visible = !charmOnly || keep.has(o); }); }
  dispose() { this.turn++; this.clear(); this.shadow.geometry.dispose(); (this.shadow.material as THREE.Material).dispose(); this.root.removeFromParent(); }
}
