import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { BASE } from "./assets";

type Light = { color: string; intensity: number; position?: [number, number, number] };
/** Everything that changes when the player picks another backdrop of the same set. */
export interface Mood {
  sky: [string, string, string]; key: Light; fill: Light; rim: Light; rim2: Light; hemi: { sky: string; ground: string; intensity: number };
  setTint: string; setLevel: number; far: string; glow: string; shafts: string; shaftLevel: number;
  particles: "fireflies" | "snow" | "petals" | "confetti" | "stars" | "bubbles"; particleColor: string;
  env: number; stars: number; moon: number;
}
export interface FloorSpec { a: string; b: string; line: string; pattern: (typeof FLOORS)[number]; gloss: number; radius: number; dais: number; daisColor: string;
  /** How bright the floor's own colour is; matte floors such as grass need more. */ light?: number;
  /** The same for the dais. */ daisLight?: number;
  /** What is drawn on the dais. */ mark?: (typeof MARKS)[number] }

const FLOORS = ["medallion", "checker", "planks", "grass", "paving", "terrazzo"] as const, MARKS = ["star", "rings", "boards", "moss"] as const;
const FLOOR_Y = -0.14;
const NOISE = /* glsl */ `
float h2(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(h2(i), h2(i+vec2(1,0)), f.x), mix(h2(i+vec2(0,1)), h2(i+vec2(1,1)), f.x), f.y); }
float fbm(vec2 p){ float a = .5, s = 0.; for (int i = 0; i < 5; i++) { s += a * n2(p); p = p * 2.03 + 7.1; a *= .5; } return s; }`;

/** A universe's set: baked architecture, sky, mirror floor, light shafts, drifting
 *  particles and the light rig that falls on the doll. Framework-free. */
export class Stage {
  root = new THREE.Group();
  private u = { uTime: { value: 0 } };
  private sky; private floor; private dais; private parts: THREE.Points; private shafts = new THREE.Group();
  private mats = {
    matte: new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide }),
    far: new THREE.MeshBasicMaterial({ vertexColors: true }),
    glow: new THREE.MeshBasicMaterial({ vertexColors: true }),
    gold: new THREE.MeshStandardMaterial({ vertexColors: true, metalness: 0.95, roughness: 0.27 }),
    glass: new THREE.MeshPhysicalMaterial({ vertexColors: true, metalness: 0.1, roughness: 0.04, transparent: true, opacity: 0.62, envMapIntensity: 2.2 }),
  };
  key = new THREE.SpotLight("#fff", 1, 0, 0.42, 0.7, 0);
  private fill = new THREE.DirectionalLight(); private rim = new THREE.DirectionalLight(); private rim2 = new THREE.DirectionalLight(); private hemi = new THREE.HemisphereLight();
  private mirror?: { rt: THREE.WebGLRenderTarget; cam: THREE.PerspectiveCamera; matrix: THREE.Matrix4 };
  private range = 1;
  private daisLight = 1;
  private env?: THREE.Texture;
  loaded: Promise<void>;

  constructor(set: string, floor: FloorSpec, private low = false) {
    this.daisLight = floor.daisLight ?? 1;
    this.sky = this.makeSky(); this.floor = this.makeFloor(floor); this.dais = this.makeDais(floor); this.parts = this.makeParticles(low ? 90 : 220);
    this.root.add(this.sky, this.floor, this.dais, this.parts, this.shafts, this.key, this.key.target, this.fill, this.rim, this.rim2, this.hemi);
    this.key.target.position.set(0, 0.95, 0);
    this.key.castShadow = true; this.key.shadow.mapSize.setScalar(low ? 1024 : 2048); this.key.shadow.bias = -0.0004; this.key.shadow.normalBias = 0.012; this.key.shadow.radius = 9; this.key.shadow.intensity = 0.62;
    this.key.shadow.camera.near = 1.5; this.key.shadow.camera.far = 9;
    if (!low) this.mirror = { rt: new THREE.WebGLRenderTarget(640, 640, { type: THREE.HalfFloatType }), cam: new THREE.PerspectiveCamera(), matrix: (this.floor.material as THREE.ShaderMaterial).uniforms.uMirrorM.value };
    this.loaded = this.load(set);
  }

  private async load(set: string) {
    const g = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(`${BASE}/sets/${set}.glb`);
    this.range = (g.scene.userData.range as number) ?? 1;
    for (const o of [...g.scene.children]) {
      const m = o as THREE.Mesh, k = m.name as keyof Stage["mats"];
      if (!m.isMesh || !this.mats[k]) continue;
      (m.material as THREE.Material).dispose(); m.material = this.mats[k];
      m.matrixAutoUpdate = false; m.updateMatrix();
      if (k === "glass") m.renderOrder = 2;
      this.root.add(m);
    }
  }

  setMood(m: Mood) {
    const s = this.sky.material.uniforms; s.c0.value.set(m.sky[0]); s.c1.value.set(m.sky[1]); s.c2.value.set(m.sky[2]); s.stars.value = m.stars; s.moon.value = m.moon;
    void this.loaded.then(() => this.mats.matte.color.set(m.setTint).multiplyScalar(m.setLevel * this.range));
    this.mats.far.color.set(m.far); this.mats.glow.color.set(m.glow).multiplyScalar(2.6); this.mats.gold.color.set("#ffffff");
    const l = (x: THREE.Light, d: Light) => { x.color.set(d.color); x.intensity = d.intensity; if (d.position) x.position.set(...d.position); };
    l(this.key, m.key); l(this.fill, m.fill); l(this.rim, m.rim); l(this.rim2, m.rim2);
    this.hemi.color.set(m.hemi.sky); this.hemi.groundColor.set(m.hemi.ground); this.hemi.intensity = m.hemi.intensity;
    const f = this.floor.material.uniforms; f.uTint.value.set(m.setTint); f.uLevel.value = m.setLevel;
    this.dais.material.color.set(m.setTint).multiplyScalar(0.42 * this.daisLight);
    const p = (this.parts.material as THREE.ShaderMaterial).uniforms; p.uColor.value.set(m.particleColor); p.uKind.value = ["fireflies", "snow", "petals", "confetti", "stars", "bubbles"].indexOf(m.particles);
    for (const c of this.shafts.children) { const q = ((c as THREE.Mesh).material as THREE.ShaderMaterial).uniforms; q.color.value.set(m.shafts); q.level.value = m.shaftLevel; }
    this.envLevel = m.env;
  }
  envLevel = 0.3;
  /** Switched off on devices that cannot keep up. */
  mirrored = true;

  /** Reflections for metal, eyes and satin. */
  applyEnvironment(r: THREE.WebGLRenderer, scene: THREE.Scene) {
    if (!this.env) { const p = new THREE.PMREMGenerator(r); this.env = p.fromScene(new RoomEnvironment(), 0.04).texture; p.dispose(); }
    scene.environment = this.env; scene.environmentIntensity = this.envLevel;
    this.mats.gold.envMapIntensity = 1.6 / Math.max(this.envLevel, 0.05) * 0.5;
  }

  /** Moonbeams through the windows: call once per opening. */
  addShaft(from: [number, number, number], to: [number, number, number], width: number) {
    const a = new THREE.Vector3(...from), b = new THREE.Vector3(...to), len = a.distanceTo(b);
    const m = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { ...this.u, color: { value: new THREE.Color() }, level: { value: 0 }, seed: { value: a.x * 3.1 } },
      vertexShader: "varying vec2 v; varying vec3 n, w; void main(){ v = uv; n = normalize(normalMatrix * normal); vec4 p = modelViewMatrix * vec4(position, 1.); w = p.xyz; gl_Position = projectionMatrix * p; }",
      fragmentShader: `${NOISE} varying vec2 v; varying vec3 n, w; uniform vec3 color; uniform float level, uTime, seed; void main(){ float e = pow(abs(dot(normalize(n), normalize(w))), 2.2); float d = .55 + .45 * n2(vec2(v.x * 9. + seed, uTime * .10)); gl_FragColor = vec4(color * level * e * d * smoothstep(0., .5, v.y) * smoothstep(1., .86, v.y), 1.); }`,
    });
    const q = new THREE.Mesh(new THREE.CylinderGeometry(width * 0.5, width * 0.95, len, 24, 1, true), m);
    q.position.copy(a).add(b).multiplyScalar(0.5); q.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), a.clone().sub(b).normalize()); q.renderOrder = 4;
    this.shafts.add(q);
  }

  private makeSky() {
    const m = new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false, uniforms: { ...this.u, c0: { value: new THREE.Color() }, c1: { value: new THREE.Color() }, c2: { value: new THREE.Color() }, stars: { value: 1 }, moon: { value: 1 } },
      vertexShader: "varying vec3 d; void main(){ d = position; gl_Position = projectionMatrix * vec4(mat3(modelViewMatrix) * position, 1.); gl_Position.z = gl_Position.w * .9999; }",
      fragmentShader: `${NOISE} varying vec3 d; uniform vec3 c0, c1, c2; uniform float stars, moon, uTime;
        void main(){ vec3 q = normalize(d); float h = q.y; vec3 c = mix(c2, c1, smoothstep(-.08, .16, h)); c = mix(c, c0, smoothstep(.10, .55, h));
          vec2 p = vec2(atan(q.x, -q.z), h); float cl = fbm(p * vec2(3.2, 9.) + vec2(uTime * .006, 0.)); c = mix(c, c2 * 1.25, smoothstep(.45, .85, cl) * .55 * smoothstep(.5, .0, h));
          vec2 g = p * vec2(46., 52.); vec2 i = floor(g), f = fract(g) - .5; float r = h2(i); vec2 o = vec2(h2(i + 3.1), h2(i + 7.7)) * .6 - .3; float s = smoothstep(.10 * r + .02, .0, length(f - o)) * step(.80, r);
          c += vec3(1., .96, .88) * s * stars * (1.2 + .9 * sin(uTime * (1. + 3. * r) + r * 40.)) * smoothstep(.02, .22, h);
          vec2 mp = p - vec2(-.62, .33); float md = length(mp * vec2(.95, 1.)); c += moon * (vec3(1.5, 1.42, 1.25) * smoothstep(.068, .062, md) * (.85 + .3 * n2(mp * 60.)) + vec3(.55, .5, .8) * exp(-md * 7.) * .55);
          gl_FragColor = vec4(c, 1.); }`,
    });
    const s = new THREE.Mesh(new THREE.SphereGeometry(40, 32, 20), m); s.frustumCulled = false; s.renderOrder = -10; return s;
  }

  private makeFloor(f: FloorSpec) {
    const m = new THREE.ShaderMaterial({
      uniforms: { ...this.u, uA: { value: new THREE.Color(f.a) }, uB: { value: new THREE.Color(f.b) }, uL: { value: new THREE.Color(f.line) }, uTint: { value: new THREE.Color() }, uLevel: { value: 1 }, uGloss: { value: f.gloss }, uR: { value: f.radius },
        uMirror: { value: null as THREE.Texture | null }, uMirrorM: { value: new THREE.Matrix4() }, uHas: { value: 0 }, uPat: { value: FLOORS.indexOf(f.pattern) }, uOwn: { value: f.light ?? 1 } },
      vertexShader: "varying vec3 w; varying vec4 mv; uniform mat4 uMirrorM; void main(){ vec4 p = modelMatrix * vec4(position, 1.); w = p.xyz; mv = uMirrorM * p; gl_Position = projectionMatrix * viewMatrix * p; }",
      fragmentShader: /* glsl */ `${NOISE} varying vec3 w; varying vec4 mv; uniform vec3 uA, uB, uL, uTint; uniform float uLevel, uGloss, uR, uHas, uOwn; uniform int uPat; uniform sampler2D uMirror;
        float ln(float d, float t){ float a = fwidth(d) * 1.2; return 1. - smoothstep(t - a, t + a, abs(d)); }
        void main(){ vec2 p = w.xz; float r = length(p), a = atan(p.x, p.y); if (r > uR + .05 && p.y < 1.) discard;
          float vein = pow(1. - abs(fbm(p * 1.4 + fbm(p * 2.3)) * 2. - 1.), 9.);
          vec3 c; float gold = 0.;
          if (uPat == 0) {
            float k = floor((a / 6.28318 + 1.) * 24.), ring = floor(r / .72); float chk = mod(k + ring, 2.); c = mix(uA, uB, chk);
            float petal = abs(sin(a * 8.)) * .26 + 2.35; gold = max(ln(r - petal, .012), max(ln(r - 2.75, .016), max(ln(r - 3.9, .014), ln(r - 2.02, .02))));
            gold = max(gold, ln(fract((a / 6.28318 + 1.) * 24.) - .0, .0) ); c = mix(c, uA * 1.05, smoothstep(petal + .01, petal - .01, r) * .8);
          } else if (uPat == 2) { float b = floor(p.x / .17), o = h2(vec2(b, 3.)) * 3., e = floor((p.y + o) / 1.7), k = h2(vec2(b, e)); float grain = n2(vec2(p.x * 46. + k * 40., p.y * 2.2 + k * 9.));
            c = mix(uA, uB, k * .75 + .25 * grain) * (.88 + .2 * grain); gold = max(ln(abs(fract(p.x / .17) - .5) - .5, .012), ln(abs(fract((p.y + o) / 1.7) - .5) - .5, .0015)); vein = 0.;
          } else if (uPat == 3) { float big = fbm(p * .9), fine = n2(p * 60.) * .5 + n2(p * 26.) * .5; c = mix(uB, uA, clamp(big * .7 + fine * .55, 0., 1.)); c *= .8 + .35 * fine; float fl = h2(floor(p * 7.)); vec2 fo = fract(p * 7.) - .5; c = mix(c, uL, step(.93, fl) * smoothstep(.13, .09, length(fo + (vec2(h2(floor(p * 7.) + 2.), h2(floor(p * 7.) + 5.)) - .5) * .5))); vein = 0.;
          } else if (uPat == 4) { float row = floor(p.y / .42); vec2 g = vec2(p.x / .58 + .5 * mod(row, 2.), p.y / .42); vec2 q = abs(fract(g) - .5); float k = h2(floor(g) + 1.7); c = mix(uA, uB, k * .8) * (.86 + .22 * fbm(p * 6.)); gold = max(smoothstep(.465, .485, q.x), smoothstep(.45, .475, q.y)); vein = 0.;
          } else if (uPat == 5) { c = uA; for (int i = 0; i < 3; i++) { float s = 9. + 7. * float(i); vec2 g = p * s + float(i) * 3.3, id = floor(g); float k = h2(id + float(i)); vec2 o = vec2(h2(id + 1.3), h2(id + 4.1)) - .5; float d = length((fract(g) - .5 - o * .5) * vec2(1., .7 + k)); c = mix(c, k > .66 ? uB : (k > .33 ? uL : uA * .8), smoothstep(.22, .17, d) * step(.45, h2(id + 8.))); } gold = max(ln(abs(fract(p.x / 1.9 + .5) - .5) - .5, .003), ln(abs(fract(p.y / 1.9 + .5) - .5) - .5, .003)); vein *= .3;
          } else { vec2 g = p / .62; float chk = mod(floor(g.x + .5) + floor(g.y + .5), 2.); c = mix(uA, uB, chk); gold = max(ln(abs(fract(g.x + .5) - .5) - .5, .008), ln(abs(fract(g.y + .5) - .5) - .5, .008)); }
          c = mix(c, c * .72, vein * .55); c = mix(c, uL, gold * .85);
          float ao = mix(.38, 1., smoothstep(1.80, 2.35, r)) * mix(1., .42, smoothstep(uR * .72, uR, r));
          float pool = exp(-r * r * .055);
          vec3 lit = c * uTint * uLevel * uOwn * ao * (.10 + .24 * pool);
          vec3 V = normalize(cameraPosition - w); float fr = .10 + .90 * pow(1. - max(V.y, 0.), 4.);
          if (uHas > .5) { vec2 uv = mv.xy / mv.w; vec3 s = vec3(0.); float bl = .0022 + .010 * smoothstep(1.8, 6., r) ; vec2 j = (vec2(n2(p * 34.), n2(p * 34. + 9.)) - .5) * .004;
            for (int i = 0; i < 9; i++) { float t = float(i) * 2.4; s += texture2D(uMirror, uv + j + vec2(cos(t), sin(t)) * bl * sqrt(float(i) / 9.) * vec2(1., 2.4)).rgb; }
            lit += min(s / 9., vec3(2.5)) * uGloss * mix(.35, 1., fr) * mix(vec3(1.), c * 1.4, .45); }
          gl_FragColor = vec4(lit, 1.); }`,
    });
    const o = new THREE.Mesh(new THREE.CircleGeometry(14, 64), m); o.rotation.x = -Math.PI / 2; o.position.y = FLOOR_Y; return o;
  }

  /** Top of the dais: a real lit surface, so the doll casts her shadow on it. */
  private makeDais(f: FloorSpec) {
    const m = new THREE.MeshStandardMaterial({ roughness: 0.32, metalness: 0, envMapIntensity: 0.5 });
    const c = new THREE.Color(f.daisColor), l = new THREE.Color(f.line);
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, { dC: { value: c }, dL: { value: l }, dM: { value: MARKS.indexOf(f.mark ?? "star") } });
      s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec2 dP;").replace("#include <begin_vertex>", "#include <begin_vertex>\ndP = position.xy;");
      s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>\nvarying vec2 dP; uniform vec3 dC, dL; uniform int dM; ${NOISE}`).replace("#include <color_fragment>", /* glsl */ `
        { float r = length(dP), a = atan(dP.x, dP.y); float w = fwidth(r) * 1.2; vec3 c = dC * (1. - .16 * pow(1. - abs(fbm(dP * 2.2 + fbm(dP * 3.)) * 2. - 1.), 8.));
          float star = .62 + .34 * pow(abs(cos(a * 4.)), 6.); float g = 0.; g = max(g, 1. - smoothstep(.007, .007 + w, abs(r - star))); g = max(g, 1. - smoothstep(.006, .006 + w, abs(r - 1.22))); g = max(g, 1. - smoothstep(.010, .010 + w, abs(r - 1.36)));
          if (dM == 1) { star = .8; g = max(1. - smoothstep(.006, .006 + w, abs(r - 1.22)), 1. - smoothstep(.012, .012 + w, abs(r - 1.36))); g = max(g, 1. - smoothstep(.006, .006 + w, abs(r - .8))); }
          if (dM == 2) { float b = floor(dP.x / .15), k = h2(vec2(b, 5.)), gr = n2(vec2(dP.x * 50. + k * 30., dP.y * 2.4 + k * 8.)); c = dC * (.80 + .16 * k + .16 * gr); g = smoothstep(.47, .49, abs(fract(dP.x / .15) - .5)) * .8; star = 0.; g = max(g, 1. - smoothstep(.012, .012 + w, abs(r - 1.42))); }
          if (dM == 3) { float m = fbm(dP * 3.), n = n2(dP * 48.); c = dC * (.62 + .5 * m + .26 * n); g = step(.95, h2(floor(dP * 9.))) * smoothstep(.16, .1, length(fract(dP * 9.) - .5)); star = 0.; }
          c = mix(c, c * vec3(.94, .80, .93), smoothstep(star + w, star - w, r) * .6); c = mix(c, dL, g * .9); diffuseColor.rgb *= c; }`);
    };
    const o = new THREE.Mesh(new THREE.CircleGeometry(f.dais, 96), m); o.rotation.x = -Math.PI / 2; o.position.y = 0.002; o.receiveShadow = true; return o;
  }

  private makeParticles(n: number) {
    const g = new THREE.BufferGeometry(), p = new Float32Array(n * 3), s = new Float32Array(n);
    for (let i = 0; i < n; i++) { const a = Math.random() * 6.283, r = 0.9 + Math.random() * 4; p.set([Math.sin(a) * r, Math.random() * 3.6, Math.cos(a) * r - 0.6], i * 3); s[i] = Math.random(); }
    g.setAttribute("position", new THREE.BufferAttribute(p, 3)); g.setAttribute("seed", new THREE.BufferAttribute(s, 1));
    const m = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { ...this.u, uColor: { value: new THREE.Color() }, uKind: { value: 0 }, uPx: { value: 900 } },
      vertexShader: /* glsl */ `attribute float seed; varying float s, tw; uniform float uTime, uPx; uniform int uKind;
        void main(){ s = seed; vec3 p = position; float t = uTime * (.12 + .2 * seed);
          if (uKind == 0 || uKind == 4) { p += vec3(sin(t * 2.1 + seed * 40.), sin(t * 1.7 + seed * 23.), cos(t * 1.9 + seed * 31.)) * .35; }
          else { float dir = uKind == 5 ? 1. : -1.; p.y = mod(p.y + dir * uTime * (.10 + .16 * seed), 3.7); p.x += sin(uTime * .7 + seed * 30.) * .2; }
          tw = .45 + .55 * sin(uTime * (1.2 + 2. * seed) + seed * 50.); vec4 q = modelViewMatrix * vec4(p, 1.); gl_Position = projectionMatrix * q; gl_PointSize = min((uKind == 2 || uKind == 3 ? .045 : .034) * (.5 + seed) * uPx / max(-q.z, .1), uPx * .022); }`,
      fragmentShader: /* glsl */ `varying float s, tw; uniform vec3 uColor; uniform float uTime; uniform int uKind;
        void main(){ vec2 q = gl_PointCoord - .5; float r = length(q) * 2.; float a;
          if (uKind == 0 || uKind == 4) a = (exp(-r * r * 7.) + .8 * smoothstep(.22, .0, r)) * tw;
          else if (uKind == 1) a = smoothstep(1., .2, r) * .7;
          else if (uKind == 5) a = smoothstep(1., .92, r) * (smoothstep(.6, .95, r) * .7 + .08);
          else { float t = uTime * (1. + s) + s * 40.; vec2 k = mat2(cos(t), -sin(t), sin(t), cos(t)) * q; k.y *= 1.6 + sin(t * 1.3); a = smoothstep(.42, .36, length(k * vec2(1., 1.25)) * 1.2); }
          if (a < .01) discard; gl_FragColor = vec4(uColor * (uKind == 0 ? 2.2 : 1.) * a, a); }`,
    });
    const o = new THREE.Points(g, m); o.frustumCulled = false; o.renderOrder = 5; return o;
  }

  update(t: number, pxHeight: number) { this.u.uTime.value = t; (this.parts.material as THREE.ShaderMaterial).uniforms.uPx.value = pxHeight * 2; }

  /** Renders the reflection for the polished floor. Call before the main render. */
  reflect(r: THREE.WebGLRenderer, scene: THREE.Scene, cam: THREE.PerspectiveCamera) {
    const f = this.floor.material.uniforms; if (!this.mirror || !this.mirrored) { f.uHas.value = 0; return; }
    const { rt, cam: c } = this.mirror;
    cam.updateMatrixWorld();
    c.copy(cam, false);
    const pos = new THREE.Vector3().setFromMatrixPosition(cam.matrixWorld), dir = new THREE.Vector3(0, 0, -1).transformDirection(cam.matrixWorld);
    pos.y = 2 * FLOOR_Y - pos.y; dir.y = -dir.y;
    c.position.copy(pos); c.up.set(0, 1, 0); c.lookAt(pos.clone().add(dir)); c.updateMatrixWorld(); c.updateProjectionMatrix();
    // Cut away everything below the floor by tilting the near plane. Global clipping planes would do the
    // same but make every material compile a second time, which takes very long on Windows graphics drivers.
    const plane = new THREE.Plane(new THREE.Vector3(0, 1, 0), -FLOOR_Y - 0.002).applyMatrix4(c.matrixWorldInverse), e = c.projectionMatrix.elements;
    const q = new THREE.Vector4((Math.sign(plane.normal.x) + e[8]) / e[0], (Math.sign(plane.normal.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]);
    const cut = new THREE.Vector4(plane.normal.x, plane.normal.y, plane.normal.z, plane.constant); cut.multiplyScalar(2 / cut.dot(q));
    e[2] = cut.x; e[6] = cut.y; e[10] = cut.z + 1; e[14] = cut.w;
    this.floor.visible = this.dais.visible = this.shafts.visible = this.parts.visible = false;
    const sh = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false;
    r.setRenderTarget(rt); r.clear(); r.render(scene, c); r.setRenderTarget(null);
    r.shadowMap.autoUpdate = sh;
    this.floor.visible = this.dais.visible = this.shafts.visible = this.parts.visible = true;
    f.uMirrorM.value.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse);
    f.uMirror.value = rt.texture; f.uHas.value = 1;
  }

  dispose() {
    this.mirror?.rt.dispose(); this.env?.dispose();
    this.root.traverse((o) => { const m = o as THREE.Mesh; m.geometry?.dispose(); if (m.material) (Array.isArray(m.material) ? m.material : [m.material]).forEach((x) => x.dispose()); });
  }
}
