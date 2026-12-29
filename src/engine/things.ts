import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { BASE } from "./assets";

/** What a thing gets to work with each frame. `since` is seconds since it was last touched, Infinity before that. */
export interface Act { part: (name: string) => THREE.Object3D; root: THREE.Object3D; home: THREE.Vector3; t: number; dt: number; since: number; count: number; calm: boolean; light: (level: number, turn: number) => void; spark: (from: [number, number, number], shape: "heart" | "star" | "note", color: string) => void }
/** One thing in a room that answers when touched. A world lists its own; the engine knows none of them. */
export interface Thing {
  id: string;
  /** The model file it lives in, when it visits from another room: `<from>-things.glb`. */
  from?: string;
  /** What the player is told it does. */
  name: string;
  at: [number, number, number]; yaw?: number; scale?: number;
  /** Where it stands on a tall, narrow screen, when that differs. */
  narrow?: [number, number, number]; narrowScale?: number;
  /** Radius of the soft shadow under it; 0 for things that hang or fly. */
  shadow?: number;
  /** Seconds its answer lasts. */
  lasts: number;
  move: (a: Act) => void;
  /** What flies out of it when touched. */
  burst?: { shape: "heart" | "star" | "note"; color: string; from: [number, number, number] };
  onTap?: (count: number) => void;
}
interface Live { def: Thing; root: THREE.Group; parts: Map<string, THREE.Object3D>; home: THREE.Vector3; since: number; count: number; box: THREE.Box3 }

const MAX = 48;
export class Things {
  root = new THREE.Group();
  loaded: Promise<void>;
  private live: Live[] = [];
  private bits: { mesh: THREE.Points; at: Float32Array; v: THREE.Vector3[]; life: Float32Array; next: number };
  private spots?: { group: THREE.Group; level: { value: number } };
  private ray = new THREE.Raycaster();
  private isNarrow = false;
  private crowded = false;
  private dead = false;

  constructor(file: string, private defs: Thing[], private calm: boolean) {
    this.bits = this.makeBits(); this.root.add(this.bits.mesh);
    this.loaded = this.load(file);
  }

  private async load(file: string) {
    const files = [...new Set(this.defs.map((d) => d.from ?? file))], loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
    const scenes = new Map(await Promise.all(files.map(async (f) => [f, (await loader.loadAsync(`${BASE}/sets/${f}-things.glb`)).scene] as const)));
    if (this.dead) return;
    const std = (o: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial({ vertexColors: true, ...o });
    const mats: Record<string, THREE.Material> = {
      soft: std({ roughness: 0.92, sheen: 0.8, sheenRoughness: 0.5, sheenColor: new THREE.Color("#fff0f4"), envMapIntensity: 0.5 }),
      shiny: std({ roughness: 0.38, clearcoat: 0.55, clearcoatRoughness: 0.2, envMapIntensity: 0.8 }),
      gold: std({ roughness: 0.25, metalness: 0.95, envMapIntensity: 1.7 }),
      mirror: std({ roughness: 0.08, metalness: 1, envMapIntensity: 3.2 }),
      glow: new THREE.MeshBasicMaterial({ vertexColors: true }),
      wing: std({ roughness: 0.6, emissive: new THREE.Color("#ffffff"), emissiveIntensity: 0, side: THREE.DoubleSide }),
      glass: std({ roughness: 0.04, transparent: true, opacity: 0.22, envMapIntensity: 2.4, depthWrite: false }),
    };
    (mats.glow as THREE.MeshBasicMaterial).color.setScalar(1.5);
    for (const def of this.defs) {
      const root = scenes.get(def.from ?? file)!.getObjectByName(def.id) as THREE.Group | undefined; if (!root) { console.error("missing thing", def.id); continue; }
      const parts = new Map<string, THREE.Object3D>();
      root.traverse((o) => {
        if (o.userData.part) parts.set(o.userData.part as string, o);
        const m = o as THREE.Mesh; if (!m.isMesh) return;
        const kind = (m.material as THREE.Material).name; (m.material as THREE.Material).dispose(); m.material = mats[kind] ?? mats.shiny;
        m.castShadow = kind !== "glass" && kind !== "glow"; m.receiveShadow = kind === "soft" || kind === "shiny"; if (kind === "glass") m.renderOrder = 3;
      });
      root.scale.setScalar(def.scale ?? 1); root.rotation.y = def.yaw ?? 0;
      const box = new THREE.Box3().setFromObject(root).expandByScalar(0.03);
      const l: Live = { def, root, parts, home: new THREE.Vector3(...def.at), since: Infinity, count: 0, box };
      root.position.copy(l.home); this.root.add(root); this.live.push(l);
      if (def.shadow) { const s = this.makeShadow(def.shadow); s.userData.of = l; this.root.add(s); }
    }
    this.place();
  }

  get ids() { return this.live.map((l) => l.def.id); }
  setNarrow(n: boolean) { if (n !== this.isNarrow) { this.isNarrow = n; this.place(); } }
  /** On a narrow screen the doll's own pet needs the spot by her feet, so what usually stands there moves back. */
  setCrowded(c: boolean) { if (c !== this.crowded) { this.crowded = c; this.place(); } }
  private place() {
    for (const l of this.live) { l.home.set(...((this.isNarrow && l.def.narrow) || l.def.at)); if (this.isNarrow && this.crowded && l.home.x < 0 && l.home.z > 0.5) l.home.set(-0.62, l.home.y, -0.35); l.root.position.copy(l.home); const k = this.isNarrow ? l.def.narrowScale ?? 1 : 1; l.root.userData.k = k; l.root.scale.setScalar((l.def.scale ?? 1) * k); }
    for (const o of this.root.children) { const l = o.userData.of as Live | undefined; if (l) { o.position.set(l.home.x, l.home.y + 0.004, l.home.z); o.scale.setScalar(l.root.userData.k as number); } }
  }

  /** The thing under a point on the screen, unless the doll stands in front of it. */
  pick(x: number, y: number, cam: THREE.Camera, doll?: THREE.Vector3): string | null {
    this.ray.setFromCamera(new THREE.Vector2(x, y), cam); const hit = new THREE.Vector3(), ray = this.ray.ray; let best: string | null = null, near = Infinity;
    if (doll) { const b = new THREE.Box3(new THREE.Vector3(doll.x - 0.17, 0, doll.z - 0.12), new THREE.Vector3(doll.x + 0.17, 1.75, doll.z + 0.12)); if (ray.intersectBox(b, hit)) near = hit.distanceTo(ray.origin); }
    for (const l of this.live) {
      const moved = l.box.clone().translate(l.root.position); if (moved.getSize(hit).x < 0.24) moved.expandByScalar(0.06); // small things get a finger-sized target
      if (ray.intersectBox(moved, hit)) { const d = hit.distanceTo(ray.origin); if (d < near) { near = d; best = l.def.id; } }
    }
    return best;
  }

  touch(id: string): boolean {
    const l = this.live.find((q) => q.def.id === id); if (!l) return false;
    l.since = 0; l.count++; l.def.onTap?.(l.count);
    const b = l.def.burst; if (b) this.burst(new THREE.Vector3(...b.from).multiplyScalar(l.def.scale ?? 1).add(l.root.position), b.shape, b.color);
    return true;
  }

  update(t: number, dt: number) {
    for (const l of this.live) {
      l.since += dt;
      l.def.move({ part: (n) => l.parts.get(n) ?? l.root, root: l.root, home: l.home, t: this.calm ? 0 : t, dt, since: l.since < l.def.lasts ? l.since : Infinity, count: l.count, calm: this.calm, light: (a, b) => this.light(a, b), spark: (f, s, c) => this.burst(new THREE.Vector3(...f).multiplyScalar(l.def.scale ?? 1).add(l.root.position), s, c) });
    }
    const { at, v, life, mesh } = this.bits; let any = false;
    for (let i = 0; i < MAX; i++) if (life[i] > 0) { any = true; life[i] = Math.max(0, life[i] - dt / 1.6); v[i].y -= dt * 0.35; v[i].multiplyScalar(1 - dt * 0.9); at[i * 3] += v[i].x * dt; at[i * 3 + 1] += v[i].y * dt; at[i * 3 + 2] += v[i].z * dt; }
    mesh.visible = any; if (any) { mesh.geometry.attributes.position.needsUpdate = true; mesh.geometry.attributes.life.needsUpdate = true; }
    if (this.spots) this.spots.group.visible = this.spots.level.value > 0.01;
  }

  /** Hearts or stars for something that is not one of the room's own things. */
  cheer(from: [number, number, number], shape: "heart" | "star" | "note", color: string) { this.burst(new THREE.Vector3(...from), shape, color); }

  /** Coloured light spots that wander over the walls, for mirror balls. */
  light(level: number, turn: number) {
    if (!this.spots) {
      const u = { value: 0 }, group = new THREE.Group(), geo = new THREE.CircleGeometry(0.11, 20), cols = ["#ff9ad8", "#9ae8ff", "#fff0a8", "#c8a0ff"];
      const mats = cols.map((c) => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { c: { value: new THREE.Color(c) }, k: u },
        vertexShader: "varying vec2 v; void main(){ v = uv - .5; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }", fragmentShader: "varying vec2 v; uniform vec3 c; uniform float k; void main(){ gl_FragColor = vec4(c * k * smoothstep(.5, .25, length(v)), 1.); }" }));
      for (let i = 0; i < 64; i++) { const a = i * 2.39996, y = -0.1 + 3.3 * ((i * 0.618) % 1), r = 4.15, m = new THREE.Mesh(geo, mats[i % 4]); m.position.set(Math.sin(a) * r, y, Math.cos(a) * r); m.lookAt(0, y, 0); m.scale.set(1.5, 1, 1); m.renderOrder = 4; group.add(m); }
      this.spots = { group, level: u }; this.root.add(group);
    }
    this.spots.level.value = level; this.spots.group.rotation.y = turn;
  }

  private burst(from: THREE.Vector3, shape: "heart" | "star" | "note", color: string) {
    const b = this.bits, m = b.mesh.material as THREE.ShaderMaterial; m.uniforms.c.value.set(color); m.uniforms.kind.value = { heart: 0, star: 1, note: 2 }[shape];
    for (let i = 0; i < (this.calm ? 5 : 14); i++) {
      const j = (b.next = (b.next + 1) % MAX), a = Math.random() * 6.283; b.life[j] = 0.75 + Math.random() * 0.25; b.at.set([from.x + Math.cos(a) * 0.05, from.y, from.z + Math.sin(a) * 0.05], j * 3);
      b.v[j].set(Math.cos(a) * 0.32 * Math.random(), 0.42 + Math.random() * 0.42, Math.sin(a) * 0.25 * Math.random() + 0.1);
    }
  }
  private makeBits() {
    const at = new Float32Array(MAX * 3), life = new Float32Array(MAX), g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(at, 3)); g.setAttribute("life", new THREE.BufferAttribute(life, 1));
    const m = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, uniforms: { c: { value: new THREE.Color("#ff7ab0") }, kind: { value: 0 }, px: { value: 900 } },
      vertexShader: "attribute float life; varying float l; uniform float px; void main(){ l = life; vec4 q = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * q; gl_PointSize = life > 0. ? .085 * smoothstep(0., .25, life) * px / -q.z : 0.; }",
      fragmentShader: /* glsl */ `varying float l; uniform vec3 c; uniform int kind; void main(){ vec2 q = (gl_PointCoord - .5) * 2.; q.y = -q.y; float d;
        if (kind == 0) { vec2 h = vec2(abs(q.x), q.y * 1.05 + .32); d = h.y + h.x > 1. ? length(h - vec2(.25, .75)) - .3535 : min(length(h - vec2(0., 1.)), length(h - .5 * max(h.x + h.y, 0.))) * sign(h.x - h.y); d *= .9; }
        else if (kind == 1) { float a = atan(q.x, q.y), r = length(q); d = r - mix(.30, .85, pow(abs(cos(a * 2.)), 6.)); }
        else { d = min(length((q - vec2(-.22, -.45)) * vec2(.85, 1.15)) - .24, max(abs(q.x - .0) - .05, abs(q.y - .08) - .55)); d = min(d, max(abs(q.y - .55 + (q.x - .2) * .6) - .10, abs(q.x - .22) - .24)); }
        float a = smoothstep(.06, -.04, d) * smoothstep(0., .3, l); if (a < .02) discard; gl_FragColor = vec4(c * 1.25, a); }`,
    });
    const mesh = new THREE.Points(g, m); mesh.frustumCulled = false; mesh.renderOrder = 6; mesh.visible = false;
    return { mesh, at, life, v: Array.from({ length: MAX }, () => new THREE.Vector3()), next: 0 };
  }
  private makeShadow(r: number) {
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, vertexShader: "varying vec2 v; void main(){ v = uv - .5; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }", fragmentShader: "varying vec2 v; void main(){ float d = length(v) * 2.; gl_FragColor = vec4(.10, .03, .14, .62 * smoothstep(1., .25, d)); }" });
    const o = new THREE.Mesh(new THREE.PlaneGeometry(r * 2, r * 2), m); o.rotation.x = -Math.PI / 2; o.renderOrder = 1; return o;
  }
  setPixels(h: number) { (this.bits.mesh.material as THREE.ShaderMaterial).uniforms.px.value = h * 2; }

  dispose() {
    this.dead = true; this.root.removeFromParent(); const seen = new Set<THREE.Material>();
    this.root.traverse((o) => { const m = o as THREE.Mesh; if (!m.geometry) return; m.geometry.dispose(); seen.add(m.material as THREE.Material); }); for (const m of seen) m.dispose();
  }
}

/** Shared movements, so a new world can reuse them. */
const ease = (x: number) => x * x * (3 - 2 * x), hop = (x: number) => (x > 0 && x < 1 ? 4 * x * (1 - x) : 0);
export const wave = { ease, hop };
/** A small animal: breathes, blinks, flicks its tail, and hops about when petted. */
export function pet(o: { tail: number; ears?: boolean }) {
  return ({ part, root, home, t, since, count, calm }: Act) => {
    const on = since < 4, s = on ? since : 0, k = on ? ease(Math.min(1, s * 4)) * ease(Math.min(1, (4 - s) * 2)) : 0;
    const h = part("head"), tail = part("tail"), b = part("base");
    const jump = calm ? 0 : hop(s / 0.42) * 0.13 + hop((s - 0.42) / 0.36) * 0.07;
    root.position.y = home.y + (on ? jump : 0); const sq = on ? 1 - 0.10 * hop((s - 0.78) / 0.25) + jump * 0.5 : 1; b.scale.set(2 - sq, sq + Math.sin(t * 2.2) * 0.008, 2 - sq);
    h.rotation.set(Math.sin(t * 0.9) * 0.04 - k * 0.12, Math.sin(t * 0.43) * 0.28 * (1 - k), Math.sin(t * 0.6) * 0.06 + k * 0.22 * Math.sin(s * 5) * (count % 2 ? 1 : -1)); h.position.y = h.userData.y0 ??= h.position.y;
    tail.rotation.set(0, Math.sin(t * o.tail * (1 + k * 1.2)) * (0.22 + k * 0.45), Math.sin(t * 0.8) * 0.08);
    const cyc = (t * 0.29) % 1, shut = Math.max(cyc > 0.97 ? 1 : 0, k > 0.6 ? 0.82 : 0); for (const e of ["eyeL", "eyeR"]) { const q = part(e); if (q.parent !== h) h.attach(q); q.scale.y += ((1 - shut * 0.92) - q.scale.y) * 0.5; }
    if (o.ears) for (const [e, d] of [["earL", 1], ["earR", -1]] as const) { const q = part(e); if (q.parent !== h) h.attach(q); q.rotation.z = d * (0.05 * Math.sin(t * 1.3) + jump * 6 + k * 0.18 * Math.abs(Math.sin(s * 8))); }
  };
}
