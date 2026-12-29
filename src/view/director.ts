import * as THREE from "three";
import { wornItems, type Character, type Outfit } from "@/core/types";
import { garmentPath, hairPath, loadModel } from "@/engine/assets";
import { Doll, MissingPieces } from "@/engine/doll";
import { Companion } from "@/engine/companion";
import { petDef } from "@/pets";
import { Post } from "@/engine/post";
import { Stage } from "@/engine/stage";
import { Things } from "@/engine/things";
import { placeOf, type Backdrop, type Room, type Universe } from "@/universes/types";

const HEAD = 1.58, BODY = 0.88;
/** The part of the screen the doll may use, as fractions, so panels never cover her. */
export interface Frame { left: number; right: number; top: number; bottom: number }

/** Runs one dressing room: set, doll, camera, film grade. Plain Three.js; React only mounts it. */
export class Director {
  doll?: Doll;
  frame: Frame = { left: 0, right: 0, top: 0, bottom: 0 };
  /** Nothing is drawn until the graphics driver has every material of the set ready. */
  private open = false;
  /** Set when the driver rejects a material, so the player is told instead of seeing a gap. */
  onTrouble?: (detail: string) => void;
  /** 0 shows the whole outfit, 1 is a close-up of the face. */
  zoom = 0;
  private zoomNow = 0;
  private lift = 0;
  private liftNow = 0;
  private pan = new THREE.Vector4();
  private pointer = new THREE.Vector2();
  private stage: Stage;
  private things: Things;
  private pal = new Companion();
  petsMove = true;
  private girth = 0.3;
  private room: Room;
  private backdrop: Backdrop;
  /** Counts walks between rooms, so a change of mind on the way cancels the earlier one. */
  private trip = 0;
  private post = new Post();
  private time = 0;
  private slow = 0;
  private seen = 0;
  private ratio = 1;
  private size = { w: 0, h: 0, ratio: 0 };
  private wornKey = "";
  private lookKey: unknown = null;
  private character?: string;
  private dead = false;
  /** Seconds the camera takes to glide in when a world opens. */
  private arrival = 0;
  low: boolean;

  constructor(private r: THREE.WebGLRenderer, private scene: THREE.Scene, private cam: THREE.PerspectiveCamera, private world: Universe, quality: "auto" | "high" | "low", private calm: boolean, backdrop?: string) {
    this.low = quality === "low"; this.auto = quality === "auto";
    this.ratio = Math.min(devicePixelRatio || 1, this.low ? 1 : this.auto ? 1.5 : 2);
    r.debug.onShaderError = (gl, program) => { const d = gl.getProgramInfoLog(program) || "unknown"; console.error("shader", d); this.onTrouble?.(d.slice(0, 160)); };
    r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.toneMapping = THREE.NoToneMapping;
    ({ room: this.room, backdrop: this.backdrop } = placeOf(world, backdrop));
    ({ stage: this.stage, things: this.things } = this.build(this.room));
    scene.background = null; scene.add(this.stage.root, this.things.root, this.pal.root); this.pal.root.visible = false; this.pal.prepare = (o) => this.prepare(o);
    this.arrival = calm ? 1 : 0;
  }
  private auto: boolean;
  private build(room: Room) {
    const stage = new Stage(room.set.file, room.set.floor, this.low), things = new Things(room.set.file, room.things, this.calm);
    room.set.dress?.(stage); things.root.visible = false; return { stage, things };
  }

  /** Compiles an object's materials off the main thread where the browser can. */
  private async prepare(o: THREE.Object3D, instead?: THREE.Object3D) {
    if (this.dead) return; const was = instead?.visible; if (instead) instead.visible = false; // the lights of the room being left must not count
    const seen: [THREE.Object3D, boolean][] = []; o.traverse((q) => { seen.push([q, q.visible]); q.visible = true; });
    const old = this.r.getRenderTarget(); this.r.setRenderTarget(this.post.target);
    const done = this.r.compileAsync(o, this.cam, this.scene); this.r.setRenderTarget(old);
    for (const [q, v] of seen) q.visible = v; if (instead) instead.visible = was!;
    await Promise.race([done, new Promise((ok) => setTimeout(ok, 90_000))]);
  }
  /** Fetches what a doll is about to wear while the player is still choosing. */
  preload(hair: string, outfit: Outfit) { for (const p of [hairPath(hair), ...wornItems(outfit).map(([, w]) => garmentPath(w.id))]) void loadModel(p).catch(() => {}); }

  async load(report: (done: number) => void) {
    let n = 0; const tick = <T,>(p: Promise<T>) => p.then((v) => { report(++n / 5); return v; });
    const [doll] = await Promise.all([tick(Doll.create()), tick(this.stage.loaded)]);
    if (this.dead) { doll.dispose(); return; }
    doll.revealColor.set(this.world.reveal); doll.setSlip(this.world.slip); doll.setStyle(this.world.artStyle, true);
    doll.root.visible = false; doll.prepare = (o) => this.prepare(o); this.scene.add(doll.root);
    this.light(this.backdrop); await Promise.resolve();
    await tick(this.prepare(this.stage.root)); await tick(this.prepare(doll.root)); if (this.dead) return;
    this.doll = doll; this.open = true;
    this.unpack(this.things);
  }
  /** The room's playthings arrive after the doll, so a slow connection never waits for them. */
  private unpack(t: Things) { void t.loaded.then(() => (t === this.things ? this.prepare(t.root) : undefined)).then(() => { t.root.visible = !this.dead && t === this.things; if (t.root.visible && this.wish) this.touch(this.wish); }).catch((e) => console.error("things", e)); }

  private light(b: Backdrop) { this.backdrop = b; this.stage.setMood(b.mood); this.stage.applyEnvironment(this.r, this.scene); this.post.set(b.grade); }
  /** The room she is standing in, and its light. */
  get place() { return { room: this.room.id, backdrop: this.backdrop.id }; }

  /** Changes the light, or walks to another room when the backdrop belongs to one. The old room stays until the new one is ready,
   *  so when a download fails she is still somewhere. */
  async setBackdrop(id: string | undefined) {
    const { room, backdrop } = placeOf(this.world, id), mine = ++this.trip; this.wish = null;
    if (room === this.room) { this.light(backdrop); return; }
    const next = this.build(room), gone = () => this.dead || mine !== this.trip, drop = () => { next.stage.dispose(); next.things.dispose(); };
    next.things.loaded.catch(() => {}); // reported when they are unpacked
    try { await next.stage.loaded; if (!gone()) { next.stage.setMood(backdrop.mood); await Promise.resolve(); await this.prepare(next.stage.root, this.stage.root); } } catch (e) { drop(); throw e; }
    if (gone()) { drop(); return; }
    const old = { stage: this.stage, things: this.things };
    this.scene.add(next.stage.root, next.things.root); next.stage.mirrored = old.stage.mirrored; this.stage = next.stage; this.things = next.things; this.room = room; this.light(backdrop);
    old.stage.root.removeFromParent(); old.stage.dispose(); old.things.dispose(); this.unpack(this.things);
  }

  async show(c: Character | undefined, outfit: Outfit) {
    const d = this.doll; if (!d) return;
    if (!c) { d.root.visible = false; void this.pal.set(null); this.character = undefined; return; }
    const fresh = this.character !== c.id;
    if (fresh) { d.root.visible = false; this.pal.root.visible = false; }
    if (this.lookKey !== c.look) { d.setLook(c.look); this.lookKey = c.look; }
    if (d.animator.pose !== c.pose && d.animator.performing === "walk") d.animator.perform("none"); // a new pose shows at once
    d.animator.pose = c.pose; d.animator.expression = c.expression;
    const ids = wornItems(outfit).map(([k, v]) => `${k}:${v.id}`).sort().join(), changed = ids !== this.wornKey;
    const gained = ids.split(",").some((x) => x && !this.wornKey.includes(x));
    this.wornKey = ids; this.character = c.id;
    if (fresh) d.animator.yaw = 0;
    const lost: string[] = [];
    await Promise.all([
      this.pal.set(outfit.pet).catch((e) => { console.error("pet", e); lost.push(petDef(outfit.pet!.id)?.name ?? "your pet"); }),
      d.setOutfit(outfit, !fresh).catch((e) => { if (e instanceof MissingPieces) lost.push(...e.ids); else throw e; }),
      d.hairReady.catch((e) => { console.error("hair", e); lost.push(c.look.hairStyle); }),
    ]).finally(() => { if (!this.dead && this.character === c.id) { d.root.visible = true; this.girth = d.girth(); this.pal.root.visible = true; } }); // whatever happens, she appears
    if (this.dead || this.character !== c.id) return;
    if (lost.length) { this.wornKey = ""; throw new MissingPieces(lost); }
    if (fresh) { if (!this.calm) d.animator.perform("twirl"); }
    else if (changed && gained) { d.animator.smileAt("happy", 1.8); if (!this.calm && this.zoomNow < 0.35 && d.animator.performing === "none") d.animator.perform("twirl"); }
  }

  /** Free-running input: called straight from pointer events. */
  turn(dx: number) { if (this.doll) this.doll.animator.yaw += dx; }
  fling(v: number) { if (this.doll) this.doll.animator.spin = THREE.MathUtils.clamp(v, -8, 8); }
  raise(dy: number) { this.lift = THREE.MathUtils.clamp(this.lift + dy, -1, 1); }
  zoomBy(d: number) { this.zoom = THREE.MathUtils.clamp(this.zoom + d, 0, 1); if (this.zoom === 0) this.lift = 0; }
  /** What the pointer is over, if it answers to a touch. */
  over(x: number, y: number) {
    const pal = this.pal; if (pal.here && pal.root.visible) {
      const r = new THREE.Raycaster(); r.setFromCamera(new THREE.Vector2(x, y), this.cam); const at = new THREE.Vector3();
      if (pal.hit(r.ray, at)) return "companion";
    }
    return this.thingAt(x, y);
  }
  private thingAt(x: number, y: number) { return this.things.root.visible ? this.things.pick(x, y, this.cam, this.doll?.root.visible ? this.doll.root.position : undefined) : null; }
  tap(x: number, y: number) { const id = this.over(x, y); return id ? this.touch(id) : false; }
  /** A cuddle for the doll's own pet. */
  cuddle() { const pal = this.pal; if (!pal.here) return false; pal.touch(); this.things.cheer(pal.heart, "heart", "#ff7ab0"); this.doll?.animator.smileAt("happy", 2.2); const tag = this.r.domElement.closest<HTMLElement>(".world")?.dataset; if (tag) tag.touched = `companion ${++this.touches}`; return true; }
  touch(id: string) {
    if (id === "companion") return this.cuddle();
    if (!this.things.root.visible || !this.things.touch(id)) { this.wish = id; return false; } // still on its way: it plays as soon as it is there
    this.wish = null;
    this.doll?.animator.smileAt("happy", 2.2); const tag = this.r.domElement.closest<HTMLElement>(".world")?.dataset; if (tag) tag.touched = `${id} ${++this.touches}`; return true;
  }
  private touches = 0; private wish: string | null = null;
  look(x: number, y: number) { this.pointer.set(x, y); }
  resetView() { this.zoom = 0; this.lift = 0; const a = this.doll?.animator; if (a) { a.spin = 0; a.yaw = 0; } }

  private aim(w: number, h: number, dt: number) {
    const k = 1 - Math.exp(-dt * 5), f = this.frame;
    this.arrival = Math.min(1, this.arrival + dt / 2.6); const glide = 1 - Math.pow(1 - this.arrival, 3);
    this.zoomNow += (this.zoom - this.zoomNow) * k; this.liftNow += (this.lift - this.liftNow) * k;
    this.pan.lerp(new THREE.Vector4(f.left, f.right, f.top, f.bottom), dt > 0.5 ? 1 : k);
    const p = this.pan, fw = Math.max(0.2, 1 - p.x - p.y), fh = Math.max(0.2, 1 - p.z - p.w);
    const z = this.zoomNow, fov = THREE.MathUtils.lerp(27, 24, z);
    // how much must fit into the free area, in metres
    const tall = THREE.MathUtils.lerp(2.12, 0.42, z), wide = THREE.MathUtils.lerp(1.25, 0.40, z);
    const visible = Math.max(tall / fh, wide / fw / (w / h));
    const dist = visible / 2 / Math.tan((fov * Math.PI) / 360) * (1 + 0.35 * (1 - glide));
    const y = THREE.MathUtils.lerp(BODY, HEAD, z) + this.liftNow * THREE.MathUtils.lerp(0.0, 0.62, Math.min(1, z * 2)) * (this.liftNow < 0 ? 1.4 : 0.25);
    const d = this.doll?.root.position; const x = d ? d.x * 0.6 : 0;
    this.cam.fov = fov; this.cam.aspect = w / h; this.cam.near = 0.05; this.cam.far = 60;
    this.cam.position.set(x, y + THREE.MathUtils.lerp(0.22, 0.04, z) + 0.5 * (1 - glide), dist); this.cam.lookAt(x, y, 0);
    this.cam.setViewOffset(w, h, ((p.y - p.x) / 2) * w, ((p.w - p.z) / 2) * h, w, h);
    this.cam.updateProjectionMatrix();
  }

  private gaze() {
    const a = this.doll?.animator; if (!a) return;
    const yaw = Math.atan2(Math.sin(a.outYaw), Math.cos(a.outYaw)), seen = Math.max(0, 1 - Math.max(0, Math.abs(yaw) - 1.0) / 0.7);
    a.look.set((this.pointer.x * 0.5 - yaw * 1.1) * seen, this.pointer.y * 0.4 * seen);
  }

  /** Tries again after something did not load. */
  retry(c: Character | undefined, outfit: Outfit) { this.doll?.retryHair(); return this.show(c, outfit); }

  frameTick(dt: number, w: number, h: number) {
    if (!this.open) return;
    this.time += Math.min(dt, 0.1);
    if (this.auto) this.adapt(dt);
    const s = this.size;
    if (s.w !== w || s.h !== h || s.ratio !== this.ratio) { this.size = { w, h, ratio: this.ratio }; this.r.setPixelRatio(this.ratio); this.r.setSize(w, h, false); this.post.setSize(w, h, this.ratio, this.low ? 0 : 4); }
    const tag = this.r.domElement.closest<HTMLElement>(".world")?.dataset; // for tests and support
    if (tag) { const on = this.doll?.root.visible ? "shown" : "none", act = this.doll?.animator.performing ?? "none"; if (tag.doll !== on) tag.doll = on; if (tag.act !== act) tag.act = act; if (tag.room !== this.room.id) tag.room = this.room.id; }
    this.gaze(); this.doll?.update(Math.min(dt, 0.1)); this.aim(w, h, dt);
    this.things.setNarrow(w / h < 0.8); this.things.setPixels(h * this.ratio); this.keepCompany(w / h < 0.8, Math.min(dt, 0.1)); if (this.things.root.visible) this.things.update(this.time, Math.min(dt, 0.1));
    this.stage.update(this.time, h * this.ratio); this.stage.reflect(this.r, this.scene, this.cam);
    this.post.render(this.r, this.scene, this.cam, this.time);
  }

  /** The pet stands clear of whatever the doll is wearing: beside a slim dress, further out next to a ball gown. */
  private keepCompany(narrow: boolean, dt: number) {
    const p = this.pal; this.things.setCrowded(p.here); if (!p.here) return; const half = Math.min(0.34, Math.max(p.box.max.x, -p.box.min.x));
    if (narrow) p.home.set(-0.36, 0, 0.84); else if (p.height) p.home.set(-Math.max(0.52, this.girth * 0.7 + 0.24), 0, 0.30); else p.home.set(-Math.min(0.98, Math.max(0.5, this.girth + half * 0.75 + 0.06)), 0, 0.34);
    p.moves = this.petsMove && !this.calm; p.update(this.time, dt); p.root.scale.setScalar(narrow ? 0.82 : 1); const tag = this.r.domElement.closest<HTMLElement>(".world")?.dataset; if (tag && tag.pet !== p.id) tag.pet = p.id ?? "";
  }

  /** Lowers the resolution, then the mirror floor, when frames take too long. */
  private adapt(dt: number) {
    if (++this.seen < 12) return;
    this.slow = this.slow * 0.9 + (dt > 1 / 32 ? 0.1 : 0);
    if (this.slow < 0.62) return;
    this.slow = 0; this.seen = 0;
    if (this.ratio > 1) this.ratio = Math.max(1, this.ratio - 0.5); else if (this.stage.mirrored) this.stage.mirrored = false; else if (this.ratio > 0.7) this.ratio = 0.7;
  }

  /** Takes a real photograph of the scene, without panels, at a fixed size. */
  photograph(w: number, h: number, close = false, quality = 0.86): string {
    const keep = { frame: { ...this.frame }, zoom: this.zoomNow, pan: this.pan.clone(), lift: this.liftNow, arrival: this.arrival };
    this.pan.set(0, 0, 0.02, 0.02); this.frame = { left: 0, right: 0, top: 0.02, bottom: 0.02 }; this.arrival = 1; if (close) { this.zoomNow = 0; this.liftNow = 0; }
    this.r.setPixelRatio(1); this.r.setSize(w, h, false); this.post.setSize(w, h, 1, 4);
    this.aim(w, h, 0); this.stage.update(this.time, h); this.stage.reflect(this.r, this.scene, this.cam); this.post.render(this.r, this.scene, this.cam, this.time);
    const url = this.r.domElement.toDataURL("image/jpeg", quality);
    this.frame = keep.frame; this.zoomNow = keep.zoom; this.pan.copy(keep.pan); this.liftNow = keep.lift; this.arrival = keep.arrival; this.size.w = 0;
    return url;
  }

  dispose() { this.dead = true; this.pal.dispose(); this.doll?.root.removeFromParent(); this.doll?.dispose(); this.stage.root.removeFromParent(); this.stage.dispose(); this.things.dispose(); this.post.dispose(); this.scene.environment = null; }
}
