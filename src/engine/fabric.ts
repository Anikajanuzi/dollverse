import * as THREE from "three";
import type { Pattern } from "@/core/types";

/** Uniforms shared by the body and everything worn on it. */
export interface SharedUniforms {
  uTime: { value: number };
  uSway: { value: THREE.Vector3 };
  uTwist: { value: number };
}
export const makeShared = (): SharedUniforms => ({
  uTime: { value: 0 }, uSway: { value: new THREE.Vector3() }, uTwist: { value: 0 },
});

/** back: -1 hides only the front; 1 hides only behind the arms; 2 also hides beside a long coat's opening (never the legs, which show between its edges). */
export interface HideBox { y: [number, number]; arm: [number, number]; back?: number }
export const MAX_HIDE = 10;
export const makeHide = () => ({
  uHide: { value: Array.from({ length: MAX_HIDE }, () => new THREE.Vector4(9, 9, 9, 9)) },
  uHideBack: { value: new Float32Array(MAX_HIDE) },
  uHideN: { value: 0 },
});
export function setHide(u: ReturnType<typeof makeHide>, boxes: HideBox[]) {
  u.uHideN.value = Math.min(boxes.length, MAX_HIDE);
  boxes.slice(0, MAX_HIDE).forEach((b, i) => {
    u.uHide.value[i].set(b.y[0], b.y[1], b.arm[0], b.arm[1]);
    u.uHideBack.value[i] = b.back ?? 0;
  });
}

export const VERT_PARS = /* glsl */ `
attribute vec2 _cov;
#ifdef HAS_SWAY
attribute float _sway;
#endif
#ifdef HAS_LOCK
attribute float _lock; attribute vec3 _flow;
varying float vLock; varying vec3 vFlow;
#endif
uniform float uTime; uniform vec3 uSway; uniform float uTwist; uniform float uWing;
varying vec3 vRest; varying vec2 vCov; varying vec2 vUv2; varying float vSwayAmt;
`;
/** Secondary motion: vertices lag behind the doll by an amount painted in the pipeline. */
export const VERT_MAIN = /* glsl */ `
vRest = position; vCov = _cov; vUv2 = uv; vSwayAmt = 0.0;
#ifdef HAS_LOCK
vLock = _lock;
vec4 flowS = vec4(_flow, 0.0);
#ifdef USE_SKINNING
flowS = skinMatrix * flowS;
#endif
vFlow = normalize((modelViewMatrix * flowS).xyz);
#endif
#ifdef HAS_SWAY
{
  float s = _sway; vSwayAmt = s;
  float ph = position.x * 9.0 + position.z * 7.0 + position.y * 3.0;
  if (uWing > 0.5) {
    float beat = sin(uTime * 2.6) * 0.5 + sin(uTime * 0.9) * 0.3;
    float side = sign(position.x);
    transformed.z -= s * (0.10 + 0.32 * beat);
    transformed.x -= side * s * 0.12 * (beat + 0.5);
  } else {
    transformed += uSway * s;
    transformed.xz += vec2(transformed.z, -transformed.x) * uTwist * s;
    transformed.x += sin(uTime * 1.3 + ph) * 0.0035 * s;
    transformed.z += cos(uTime * 1.1 + ph) * 0.0035 * s;
  }
}
#endif
`;
export const FRAG_PARS = /* glsl */ `
varying vec3 vRest; varying vec2 vCov; varying vec2 vUv2; varying float vSwayAmt;
uniform float uTime;
uniform vec4 uHide[${MAX_HIDE}]; uniform float uHideBack[${MAX_HIDE}]; uniform int uHideN;
bool hidden() {
  for (int i = 0; i < ${MAX_HIDE}; i++) {
    if (i >= uHideN) break;
    vec4 h = uHide[i];
    if (vRest.y > h.x && vRest.y < h.y && vCov.y > h.z && vCov.y < h.w && (uHideBack[i] < -0.5 ? vRest.z >= 0.01 : uHideBack[i] < 0.5 || vRest.z < 0.01 || (uHideBack[i] > 1.5 && abs(vRest.x) > 0.075 + 0.05 * (1.0 - smoothstep(0.4, 1.0, vRest.y))))) return true;
  }
  return false;
}
float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f);
  return mix(mix(h21(i), h21(i+vec2(1,0)), f.x), mix(h21(i+vec2(0,1)), h21(i+vec2(1,1)), f.x), f.y); }
`;

const PATTERN: Record<Pattern, number> = {
  plain: 0, sparkle: 1, plaid: 2, floral: 3, stars: 4, dots: 5, stripes: 6, hearts: 7, iridescent: 8, galaxy: 9,
};
/** Surface character per material name exported by the asset pipeline. */
interface Kind {
  id: number; rough: number; metal?: number; sheen?: number; coat?: number; irid?: number; opacity?: number; env?: number; emissive?: number; bump?: number;
}
const KINDS: Record<string, Kind> = {
  satin: { id: 0, rough: 0.34, sheen: 0.5, env: 1.0 },
  cotton: { id: 1, rough: 0.82, bump: 0.35 },
  knit: { id: 2, rough: 0.92, sheen: 0.4, bump: 1.6 },
  denim: { id: 3, rough: 0.86, bump: 0.6 },
  velvet: { id: 4, rough: 0.75, sheen: 1.0 },
  brocade: { id: 5, rough: 0.42, sheen: 0.4, bump: 0.8 },
  wool: { id: 6, rough: 0.9, sheen: 0.35, bump: 0.4 },
  leather: { id: 7, rough: 0.34, coat: 0.55, bump: 0.25 },
  vinyl: { id: 8, rough: 0.2, coat: 1.0 },
  tulle: { id: 9, rough: 0.55, opacity: 0.42, sheen: 0.5 },
  lace: { id: 10, rough: 0.7, opacity: 1 },
  sequin: { id: 11, rough: 0.22, metal: 0.65 },
  gold: { id: 12, rough: 0.24, metal: 1, env: 1.4 },
  silver: { id: 12, rough: 0.2, metal: 1, env: 1.5 },
  pearl: { id: 13, rough: 0.22, coat: 0.8, irid: 0.8 },
  gem: { id: 14, rough: 0.06, metal: 0.15, coat: 1, env: 2.2 },
  crystal: { id: 15, rough: 0.05, coat: 1, irid: 1, opacity: 0.62, env: 2.0 },
  feather: { id: 16, rough: 0.8, sheen: 0.8 },
  stocking: { id: 17, rough: 0.6, opacity: 0.72, sheen: 0.3 },
  wing: { id: 18, rough: 0.18, coat: 1, irid: 1, opacity: 0.5, env: 1.6 },
  glow: { id: 19, rough: 0.4, emissive: 1.9 },
  clear: { id: 21, rough: 0.03, coat: 1, opacity: 0.12, env: 2.2 },
  lens: { id: 20, rough: 0.05, coat: 1, opacity: 0.58, env: 1.8 },
};

export interface FabricOptions { tri: boolean; wing: boolean; shared: SharedUniforms; pattern?: Pattern; lockPattern?: Pattern }

/** One physically based cloth shader with procedural weaves, prints and a dressing reveal. */
export function makeFabric(kindName: string, o: FabricOptions) {
  const k = KINDS[kindName] ?? KINDS.satin;
  const soft = (k.opacity ?? 1) < 1;
  const m = new THREE.MeshPhysicalMaterial({
    roughness: k.rough, metalness: k.metal ?? 0, side: THREE.DoubleSide,
    transparent: soft, depthWrite: !soft || kindName === "crystal", opacity: k.opacity ?? 1,
    clearcoat: k.coat ?? 0, clearcoatRoughness: 0.18, iridescence: k.irid ?? 0, iridescenceIOR: 1.6,
    sheen: k.sheen ?? 0, sheenRoughness: 0.45, sheenColor: new THREE.Color("#ffffff"), envMapIntensity: k.env ?? 0.8,
    alphaTest: kindName === "lace" ? 0.4 : 0, forceSinglePass: true,
  });
  const u = {
    ...o.shared, ...makeHide(),
    uKind: { value: k.id }, uPattern: { value: PATTERN[o.pattern ?? "plain"] }, uTri: { value: o.tri ? 1 : 0 }, uWing: { value: o.wing ? 1 : 0 },
    uColB: { value: new THREE.Color("#ffffff") }, uColC: { value: new THREE.Color("#ffffff") },
    uReveal: { value: 3 }, uRevealColor: { value: new THREE.Color("#fff2b0") }, uBump: { value: k.bump ?? 0 }, uGlow: { value: k.emissive ?? 0 },
  };
  m.defines = { ...m.defines, HAS_SWAY: "" };
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader
      .replace("#include <common>", "#include <common>\n" + VERT_PARS)
      .replace("#include <skinning_vertex>", "#include <skinning_vertex>\n" + VERT_MAIN);
    s.fragmentShader = s.fragmentShader
      .replace("#include <common>", "#include <common>\n" + FRAG_PARS + FABRIC_PARS)
      .replace("#include <color_fragment>", FABRIC_COLOR)
      .replace("#include <normal_fragment_maps>", FABRIC_NORMAL)
      // tufts keep the normal of the coat beneath, or every second one would be lit from inside
      .replace("#include <normal_fragment_begin>", kindName === "feather" ? "vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal; float faceDirection = 1.0;" : "#include <normal_fragment_begin>")
      .replace("#include <roughnessmap_fragment>", "float roughnessFactor = clamp(roughness + fab.r, 0.04, 1.0);")
      .replace("#include <metalnessmap_fragment>", "float metalnessFactor = clamp(metalness + fab.g, 0.0, 1.0);")
      .replace("#include <emissivemap_fragment>", "totalEmissiveRadiance += fabGlow;");
  };
  m.customProgramCacheKey = () => (kindName === "feather" ? "fabric-fur" : "fabric");
  return Object.assign(m, { u, kind: kindName });
}
export type FabricMaterial = ReturnType<typeof makeFabric>;
export const setPattern = (m: FabricMaterial, p: Pattern) => { m.u.uPattern.value = PATTERN[p]; };

const FABRIC_PARS = /* glsl */ `
uniform int uKind; uniform int uPattern; uniform float uTri; uniform vec3 uColB; uniform vec3 uColC; uniform float uReveal; uniform vec3 uRevealColor; uniform float uBump; uniform float uGlow;
vec2 rot2(vec2 p, float a){ float c = cos(a), s = sin(a); return vec2(c*p.x - s*p.y, s*p.x + c*p.y); }
float aa(float d){ float w = fwidth(d) + 1e-5; return 1.0 - smoothstep(-w, w, d); }
float sdHeart(vec2 p, float r){ p /= r; p.y += .25; p.x = abs(p.x); if (p.y + p.x > 1.) return (length(p - vec2(.25,.75)) - .35355)*r; 
  return sqrt(min(dot(p-vec2(0.,1.),p-vec2(0.,1.)), dot(p-.5*max(p.x+p.y,0.),p-.5*max(p.x+p.y,0.)))) * sign(p.x-p.y) * r; }
/* rgb of a print at p (metres) on base colour */
vec3 printOn(vec2 p, vec3 base){
  if (uPattern == 0) return base;
  if (uPattern == 2) { // plaid
    vec2 q = p / 0.052; vec2 f = fract(q);
    vec2 band = smoothstep(vec2(.08), vec2(.10), f) * (1. - smoothstep(vec2(.46), vec2(.48), f));
    vec2 ln = smoothstep(vec2(.66), vec2(.675), f) * (1. - smoothstep(vec2(.71), vec2(.725), f));
    vec2 ln2 = smoothstep(vec2(.80), vec2(.81), f) * (1. - smoothstep(vec2(.83), vec2(.84), f));
    float tw = .5 + .5 * sin((p.x + p.y) * 2400.); tw = mix(tw, .5, smoothstep(.0006, .002, fwidth(p.x + p.y)));
    vec3 dark = base * .28;
    vec3 c = mix(base, dark, (band.x * mix(.35,.65,tw) + band.y * mix(.65,.35,tw)) * .92);
    c = mix(c, uColB, max(ln.x, ln.y) * .85); return mix(c, uColC, max(ln2.x, ln2.y) * .8);
  }
  if (uPattern == 3) { // florals
    vec2 q = p / 0.034; vec2 id = floor(q); vec2 f = fract(q) - .5; float r = h21(id);
    f -= (vec2(h21(id + 3.1), h21(id + 7.7)) - .5) * .34; f = rot2(f, r * 6.28); float a = atan(f.y, f.x), d = length(f);
    float pet = d - (.20 + .07 * cos(a * 5.)) * (.75 + .4 * r); float leaf = min(length((f - vec2(.24,-.12)) * vec2(1.,2.4)) - .10, length((f + vec2(.22,.16)) * vec2(2.4,1.)) - .10);
    vec3 c = mix(base, mix(uColC, base, .35), aa(leaf) * .8); c = mix(c, mix(uColB, vec3(1.), .25 * r), aa(pet)); return mix(c, uColC, aa(d - .06));
  }
  if (uPattern == 4) { vec2 q = p / 0.030; q.x += mod(floor(q.y), 2.) * .5; vec2 id = floor(q); vec2 f = rot2(fract(q) - .5, h21(id) * .9 - .45); float r = .16 + .14 * h21(id + 2.); 
    float a = abs(mod(atan(f.x, f.y) + .6283, 1.2566) - .6283); float d = length(f) * cos(a) - r * mix(1., .42, a / .6283) * cos(a); return mix(base, uColB, aa(d)); }
  if (uPattern == 5) { vec2 q = p / 0.022; q.x += mod(floor(q.y), 2.) * .5; return mix(base, uColB, aa(length(fract(q) - .5) - .24)); }
  if (uPattern == 6) { float f = fract(p.y / 0.030); return mix(base, uColB, smoothstep(.48,.5,f) * (1. - smoothstep(.98,1.,f))); }
  if (uPattern == 7) { vec2 q = p / 0.028; q.x += mod(floor(q.y), 2.) * .5; return mix(base, uColB, aa(sdHeart(rot2(fract(q) - .5, .15) + vec2(0.,.08), .40))); }
  if (uPattern == 8) { float t = dot(normalize(vViewPosition), vec3(0.,.4,.9)) * 2.2 + p.x * 7. + p.y * 5.; vec3 ir = .5 + .5 * cos(6.2831 * (t + vec3(0.,.33,.67))); return mix(base, ir * .75 + base * .45, .55); }
  if (uPattern == 9) { float n = vn(p * 9.) * .6 + vn(p * 23.) * .4; return mix(base * .35, mix(uColB, base, .5), smoothstep(.3,.85,n)); }
  return base;
}
vec4 fab; vec3 fabGlow;
/* small-scale relief, used for normals */
float relief(vec2 p){
  if (uKind == 2) { float r = sin(p.x * 900.); float v = sin(p.y * 520. + abs(sin(p.x * 450.)) * 2.4); return (r * .6 + v * .4); }
  if (uKind == 3) return sin((p.x * .8 + p.y) * 2100.) * .6 + vn(p * 700.);
  if (uKind == 1 || uKind == 6) return vn(p * 900.) + vn(p * 420.) * .8;
  if (uKind == 7) return vn(p * 380.) * 1.4;
  return 0.;
}
float brocade(vec2 p){ vec2 q = p / 0.030; vec2 f = fract(q) - .5; float d = length(f), a = atan(f.y, f.x); float w = .012 + fwidth(d) * 1.5;
  float m = smoothstep(w, -w, abs(d - .30 - .07 * cos(a * 4.)) - .035) + smoothstep(w, -w, d - .11 - .05 * cos(a * 8.));
  vec2 g = fract(q + .5) - .5; float d2 = length(g), a2 = atan(g.y, g.x); return clamp(m + smoothstep(w, -w, d2 - .15 - .06 * cos(a2 * 6.)), 0., 1.); }
/* tiny lights that twinkle as the view changes */
float twinkle(vec2 p, float cell, float dens){ vec2 q = p / cell; vec2 id = floor(q); float r = h21(id); if (r > dens) return 0.;
  vec2 f = fract(q) - .5 - (vec2(h21(id + 1.), h21(id + 2.)) - .5) * .6; float tw = pow(.5 + .5 * sin(uTime * (1.5 + 3. * h21(id + 5.)) + h21(id + 9.) * 6.28 + dot(vViewPosition, vec3(40.,30.,20.))), 6.);
  float d = length(f); return tw * (smoothstep(.22, .0, d) + .5 * smoothstep(.035, .0, min(abs(f.x), abs(f.y))) * smoothstep(.5, .0, d)); }
`;

const FABRIC_COLOR = /* glsl */ `
if (hidden()) discard;
fab = vec4(0.); fabGlow = vec3(0.);
{
  float edge = uReveal - vRest.y;
  if (edge < 0.0) discard;
  vec3 gn = normalize(cross(dFdx(vRest), dFdy(vRest)));
  vec2 pA = vUv2, pB = vUv2; float wz = 1.0;
  if (uTri > 0.5) { pA = vRest.xy; pB = vRest.zy + 7.0; vec3 an = pow(abs(gn), vec3(5.)); wz = (an.z + .5 * an.y) / (an.x + an.y + an.z + 1e-5); }
  vec3 base = diffuseColor.rgb;
  vec3 c = wz > .02 ? printOn(pA, base) : base;
  if (uTri > 0.5 && wz < .98) c = mix(printOn(pB, base), c, wz);
  vec2 p = wz > .5 ? pA : pB;
  float a = diffuseColor.a;
  if (uKind == 3) { float t = sin((p.x*.8 + p.y) * 2100.); t = mix(t, 0., smoothstep(.0005,.002,fwidth(p.x + p.y))); c *= .92 + .10 * t; c = mix(c, vec3(dot(c, vec3(.33))) + .16, .38 * smoothstep(.45,.75, vn(vRest.xy * vec2(9.,4.)) ) * exp(-pow((vRest.y - .74) / .15, 2.)) * smoothstep(-.02, .06, vRest.z)); }
  if (uKind == 5) { float b = brocade(p); c = mix(c, mix(uColC, vec3(1.,.93,.75), .3), b * .62); fab.r = -.12 * b; fab.g = .55 * b; }
  if (uKind == 2) { float r = sin(p.x * 900.); r = mix(r, 0., smoothstep(.001,.004,fwidth(p.x))); c *= .93 + .08 * r; }
  c *= mix(1., .84, smoothstep(.72, 1., min(c.r, min(c.g, c.b))));  // white cloth keeps its folds under the key light
  if (uKind == 4) { c *= .82 + .18 * vn(p * 60.); }
  if (uKind == 9) { // tulle: denser where layers fold away from the eye
    float ndv = abs(dot(normalize(vViewPosition), normalize(cross(dFdx(vViewPosition), dFdy(vViewPosition)))));
    a *= mix(1.7, .72, ndv); float net = max(smoothstep(.80,.95,abs(sin(p.x*800.+p.y*460.))), smoothstep(.80,.95,abs(sin(p.x*800.-p.y*460.)))); a *= mix(.86 + .3 * net, 1., smoothstep(.0006,.0025,fwidth(p.x)));
    fabGlow += twinkle(p, .021, .30) * vec3(1.,.95,.82) * .9; a = min(a + twinkle(p, .021, .30), .95);
  }
  if (uKind == 10) { // lace: eyelets and scalloped edge along uv.y
    vec2 q = vUv2 / vec2(.0085,.0085); vec2 f = fract(q) - .5; float holes = smoothstep(.20,.26,length(f)); float sc = .5 + .5 * abs(sin(vUv2.x / .0085 * 3.14159)); if (uTri < .5) a = holes; }
  if (uKind == 11) { vec2 q = p / .0062; q.x += mod(floor(q.y), 2.) * .5; vec2 id = floor(q); float r = h21(id), d = length(fract(q) - .5); c *= .55 + .6 * r; c *= 1. - .5 * smoothstep(.40,.5,d); fab.r = r * .18; fabGlow += c * pow(.5 + .5 * sin(uTime * 2. + r * 40. + dot(vViewPosition, vec3(60.,45.,20.))), 14.) * 1.3; }
  if (uKind == 13) c = mix(c, vec3(1.,.97,.95), .55);
  if (uKind == 14) { fabGlow += c * .30 + vec3(.6) * pow(.5 + .5 * sin(uTime * 1.7 + vRest.x * 900. + vRest.y * 700. + dot(vViewPosition, vec3(50.,40.,30.))), 22.); }
  if (uKind == 15) { c = mix(c, vec3(1.), .35); fabGlow += c * .14 + twinkle(p, .012, .35); }
  if (uKind == 16) { c *= .84 + .3 * vn(vRest.xy * 130.); }
  if (uKind == 17) { float ndv = abs(dot(normalize(vViewPosition), normalize(cross(dFdx(vViewPosition), dFdy(vViewPosition))))); a = mix(1., a, ndv); }
  if (uKind == 18) { float r = vUv2.y; vec3 ir = .5 + .5 * cos(6.2831 * (r * .9 + vUv2.x * 2. + dot(normalize(vViewPosition), vec3(.5,.3,.4)) + vec3(0.,.33,.67))); c = mix(c, ir, .38); a = .30 + .45 * pow(r, 3.); 
    float vein = abs(fract(vUv2.x * 22. + sin(r * 7.) * .25) - .5); a += .22 * smoothstep(.07,.0,vein) * r; fabGlow += c * .22 + twinkle(vRest.xy, .024, .35) * vec3(1.,.95,.85) * 1.4; a = min(a + twinkle(vRest.xy, .024, .35), 1.); }
  if (uKind == 19) fabGlow += c * uGlow * (.85 + .15 * sin(uTime * 3.));
  if (uKind == 21) { // clear lens: almost nothing face on, a sheen at the edge, one soft diagonal glint
    float ndv = abs(dot(normalize(vViewPosition), normalize(cross(dFdx(vViewPosition), dFdy(vViewPosition)))));
    float tint = 1. - min(c.r, min(c.g, c.b)); float s = (vRest.x + vRest.y * .8) * 26. + vViewPosition.x * 6.; float g = smoothstep(.80, .97, sin(s * 2.4)) * .10;
    a = .035 + .42 * tint + .45 * pow(1. - ndv, 3.) + g; fabGlow += vec3(g * .8); }
  if (uKind == 20) { c = mix(c, c * .5 + .2, smoothstep(1.60, 1.63, vRest.y)); }
  if (uPattern == 1) { fabGlow += (twinkle(p, .0085, .42) + twinkle(p + 3.3, .016, .3)) * mix(vec3(1.), base, .35) * 1.15; c = mix(c, vec3(1.), .04); }
  if (uPattern == 9) fabGlow += twinkle(p, .012, .32) * vec3(1.) + c * .10;
  float lit = smoothstep(.055, .0, edge) * step(uReveal, 2.2);
  fabGlow += uRevealColor * lit * 3.0; a = mix(a, 1., lit);
  diffuseColor = vec4(c, a);
}
`;
const FABRIC_NORMAL = /* glsl */ `
if (uBump > 0.0) {
  vec2 p = uTri > .5 ? (abs(normalize(cross(dFdx(vRest), dFdy(vRest))).z) > .5 ? vRest.xy : vRest.zy) : vUv2;
  float fw = fwidth(p.x) + fwidth(p.y); float amt = uBump * (1. - smoothstep(.0008, .0035, fw));
  float hgt = uKind == 5 ? brocade(p) * 1.2 : relief(p);
  vec3 dpx = dFdx(-vViewPosition), dpy = dFdy(-vViewPosition); vec2 dh = vec2(dFdx(hgt), dFdy(hgt)) * amt * .0006;
  vec3 R1 = cross(dpy, normal), R2 = cross(normal, dpx); float det = dot(dpx, R1);
  normal = normalize(abs(det) * normal - sign(det) * (dh.x * R1 + dh.y * R2));
}
`;
