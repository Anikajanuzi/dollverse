import * as THREE from "three";
import type { Look } from "@/core/types";
import { FRAG_PARS, makeHide, type SharedUniforms, VERT_MAIN, VERT_PARS } from "./fabric";

export interface FaceMasks { a: THREE.Texture; b: THREE.Texture; c: THREE.Texture; d: THREE.Texture; rect: { w: number; y0: number; h: number }; mouth: [number, number] }

/** Doll skin: soft wrapped light, warm shadows, layered make-up and a painted-on slip so
 *  the doll is never undressed. */
export function makeSkin(masks: FaceMasks, shared: SharedUniforms) {
  const m = new THREE.MeshPhysicalMaterial({ roughness: 0.5, sheen: 0.35, sheenRoughness: 0.4, clearcoat: 0.12, clearcoatRoughness: 0.4, envMapIntensity: 0.55 });
  const c = (h: string) => ({ value: new THREE.Color(h) });
  const u = {
    ...shared, ...makeHide(), uWing: { value: 0 },
    tA: { value: masks.a }, tB: { value: masks.b }, tC: { value: masks.c }, tD: { value: masks.d },
    uRect: { value: new THREE.Vector3(masks.rect.w, masks.rect.y0, masks.rect.h) },
    uLips: c("#c0506a"), uShadow: c("#b48ad8"), uBlush: c("#e8788a"), uBrow: c("#4a2f22"), uPaint: c("#ffe9a8"), uSlip: c("#f6dfee"), uWarm: c("#d0523f"),
    uAmt: { value: new THREE.Vector4(0.8, 0.5, 0.5, 0) }, uAmt2: { value: new THREE.Vector4(0, 0, 0, 0) }, uPaintSel: { value: new THREE.Vector3() }, uStrap: { value: 1 }, uMouth: { value: new THREE.Vector2(...masks.mouth) }, uGloss: { value: 0.5 }, uLiner: { value: 0.6 },
  };
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\n" + VERT_PARS + "varying vec3 vRestN;")
      .replace("#include <skinning_vertex>", "#include <skinning_vertex>\n" + VERT_MAIN + "\nvRestN = normal;");
    s.fragmentShader = s.fragmentShader
      .replace("#include <common>", "#include <common>\n" + FRAG_PARS + /* glsl */ `
        varying vec3 vRestN; uniform sampler2D tA, tB, tC, tD; uniform vec3 uRect, uLips, uShadow, uBlush, uBrow, uPaint, uSlip, uWarm, uPaintSel; uniform vec4 uAmt, uAmt2; uniform vec2 uMouth; uniform float uGloss, uLiner, uStrap; float slipM; float lipM; float shim;`)
      .replace("#include <color_fragment>", /* glsl */ `
        if (hidden()) discard;
        slipM = 0.; lipM = 0.; shim = 0.;
        vec3 sk = diffuseColor.rgb;
        sk = mix(sk, sk * uWarm * 1.6 + sk * .25, .10);
        vec2 fuv = vec2(vRest.x / uRect.x + .5, (vRest.y - uRect.y) / uRect.z);
        if (vRest.z > .06 && fuv.y > 0. && fuv.y < 1. && abs(fuv.x - .5) < .5) {
          float face = smoothstep(.05, .45, vRestN.z);
          vec3 A = texture2D(tA, fuv).rgb, B = texture2D(tB, fuv).rgb, C3 = texture2D(tC, fuv).rgb, D = texture2D(tD, fuv).rgb;
          float nose = smoothstep(.030, .0, length((vRest.xy - vec2(0., uMouth.y + .034)) * vec2(1., 1.15)));
          sk = mix(sk, sk * (uWarm * .7 + .55), nose * .22 * face);
          sk = mix(sk, sk * .52, C3.r * uAmt2.x * face);
          sk = mix(sk, uBlush, B.b * uAmt.z * .55 * face);
          float sh = mix(A.g, A.b, uAmt2.y) * uAmt.y; sk = mix(sk, uShadow, sh * .8); shim = sh * uAmt2.z;
          sk = mix(sk, vec3(.09,.05,.08), D.g * uLiner * .55 * smoothstep(-.2, .6, fuv.y));
          sk = mix(sk, uBrow, mix(B.r, B.g, uAmt.w) * .78 * face);
          lipM = A.r * face; vec3 natural = sk * vec3(.92,.62,.62); vec3 lp = mix(natural, uLips, uAmt.x); lp *= .86 + .20 * smoothstep(uMouth.y + .002, uMouth.y - .006, vRest.y); sk = mix(sk, lp, lipM);
          sk = mix(sk, uPaint, dot(vec3(C3.g, C3.b, D.r), uPaintSel) * face); shim += dot(vec3(C3.g, C3.b, D.r), uPaintSel) * .9;
        }
        { float inside = smoothstep(.15, -.25, vRestN.z) * step(length((vRest.xy - uMouth) / vec2(.034, .024)), 1.) * step(.07, vRest.z); sk = mix(sk, vec3(.10, .015, .025), inside); lipM *= 1. - inside; }
        { // built-in slip
          float ax = abs(vRest.x), k = smoothstep(-.03,.05,vRest.z);
          float top = 1.292 + .022 * exp(-pow((ax - .068) / .042, 2.)) * k - .03 * (1. - k);
          float strap = step(abs(ax - .092), .006) * step(vRest.y, 1.46) * step(1.2, vRest.y);
          float leg = vRest.y - .865 - .32 * max(ax - .012, 0.);
          float in1 = smoothstep(-.0015,.0015, top - vRest.y) * smoothstep(-.0015,.0015, leg) * step(vCov.y, .0);
          slipM = max(in1, strap * uStrap); float hem = (1. - smoothstep(.004,.006, abs(top - vRest.y - .004))) + (1. - smoothstep(.004,.006, abs(leg - .004)));
          sk = mix(sk, mix(uSlip, vec3(1.), .45 * clamp(hem, 0., 1.)), slipM);
        }
        diffuseColor.rgb = sk;`)
      .replace("#include <roughnessmap_fragment>", "float roughnessFactor = mix(roughness, mix(.55, .16, uGloss), lipM); roughnessFactor = mix(roughnessFactor, .4, slipM); roughnessFactor = mix(roughnessFactor, .25, clamp(shim, 0., 1.));")
      .replace("#include <emissivemap_fragment>", /* glsl */ `
        { vec3 V = normalize(vViewPosition); float f = pow(1. - clamp(dot(normalize(normal), V), 0., 1.), 2.6);
          totalEmissiveRadiance += (1. - slipM) * diffuseColor.rgb * mix(vec3(1.), uWarm * 1.5, .55) * f * .30;
          float sp = h21(floor(vRest.xy * 2400.)); totalEmissiveRadiance += shim * (.10 * diffuseColor.rgb + vec3(1.) * step(.93, sp) * (.5 + .5 * sin(uTime * 3. + sp * 90.)) * .8); }`)
      .replace("#include <lights_fragment_end>", /* glsl */ `#include <lights_fragment_end>
        reflectedLight.directDiffuse += reflectedLight.directDiffuse * (1. - slipM) * uWarm * .16; reflectedLight.indirectDiffuse *= mix(vec3(1.), vec3(1.10, .97, .95), 1. - slipM);`);
  };
  m.customProgramCacheKey = () => "skin";
  return Object.assign(m, { u });
}

export function applySkin(m: ReturnType<typeof makeSkin>, l: Look) {
  const k = l.makeup, u = m.u;
  m.color.set(l.skin);
  const lum = m.color.r * 0.3 + m.color.g * 0.59 + m.color.b * 0.11;
  u.uWarm.value.setHSL(0.02 + 0.03 * l.undertone, 0.62, 0.36 + 0.22 * lum);
  m.sheenColor.set(l.skin).lerp(new THREE.Color("#fff"), 0.3);
  m.clearcoat = 0.12 + (1 - lum) * 0.22;
  u.uLips.value.set(k.lips); u.uShadow.value.set(k.shadow); u.uBlush.value.set(k.blush); u.uBrow.value.set(k.brow); u.uPaint.value.set(k.paintColor);
  u.uAmt.value.set(k.lipsAmount, k.shadowAmount, k.blushAmount, k.browBold);
  u.uAmt2.value.set(k.freckles, k.dramatic ? 1 : 0, k.shimmer, 0);
  u.uGloss.value = k.gloss; u.uLiner.value = k.liner;
  u.uPaintSel.value.set(k.paint === "stars" ? 1 : 0, k.paint === "vine" ? 1 : 0, k.paint === "heart" ? 1 : 0);
}

/** Big storybook eyes: painted iris, limbal ring, lid shadow and fixed catch-lights. */
export function makeEye(side: 1 | -1) {
  const u = { uC1: { value: new THREE.Color("#4a86c8") }, uC2: { value: new THREE.Color("#bfe6ff") }, uGaze: { value: new THREE.Vector2() }, uPupil: { value: 0 }, uSide: { value: side }, uIris: { value: 0.52 }, uDilate: { value: 1 } };
  const m = new THREE.MeshPhysicalMaterial({ roughness: 0.08, clearcoat: 1, clearcoatRoughness: 0.03, envMapIntensity: 0.9 });
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec2 vE;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvE = uv;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", /* glsl */ `#include <common>
      varying vec2 vE; uniform vec3 uC1, uC2; uniform vec2 uGaze; uniform int uPupil; uniform float uSide, uIris, uDilate;
      float hh(float n){ return fract(sin(n) * 43758.5453); } vec3 eyeGlow;`)
      .replace("#include <color_fragment>", /* glsl */ `
        vec2 q = vE - uGaze - vec2(-.045 * uSide, .0); float r = length(q) / uIris, a = atan(q.y, q.x);
        vec3 sc = mix(vec3(.97,.965,.98), vec3(.86,.78,.82), smoothstep(.55, .95, length(vE * vec2(1.05, 1.))));
        float n = 0.; for (int i = 0; i < 3; i++) { float f = 22. + 19. * float(i); float x = (a / 6.2831 + .5) * f; float i0 = floor(x); n += mix(hh(i0 + f), hh(mod(i0 + 1., f) + f), smoothstep(0., 1., fract(x))) / 3.; }
        vec3 ir = mix(uC2, uC1, smoothstep(.36 + .28 * n, .98, r)); ir = mix(ir, uC2 * 1.35, smoothstep(.0, .9, -q.y / uIris) * .55 * smoothstep(1., .5, r)); ir *= .72 + .5 * n;
        ir *= mix(1., .28, smoothstep(-.35, .75, q.y / uIris)); ir *= 1. - .72 * smoothstep(.80, 1., r);
        float pr = .40 * uDilate; float pd = r - pr;
        if (uPupil == 1) { float k = 1.25664; float b = abs(mod(atan(q.x, q.y) + k * .5, k) - k * .5); pd = r * cos(b) - pr * 1.35 * mix(1., .46, b / (k * .5)) * cos(b); }
        if (uPupil == 2) { vec2 h = q / uIris / (pr * 1.25); h.y += .1; h.x = abs(h.x); pd = (length(vec2(h.x, h.y - .75 * sqrt(h.x + .001) + .12)) - .92) * pr; }
        float w = fwidth(r) + .015; ir = mix(ir, vec3(.012,.008,.02), 1. - smoothstep(-w, w, pd));
        vec3 col = mix(ir, sc, smoothstep(1. - w, 1. + w * 2., r));
        col *= mix(.50, 1., smoothstep(.46, .02, vE.y)); 
        eyeGlow = vec3(0.); vec2 c1 = q / uIris - vec2(-.34, .36), c2 = q / uIris - vec2(.34, -.38), c3 = q / uIris - vec2(-.06,.50);
        eyeGlow += vec3(1.) * (1. - smoothstep(.12, .16, length(c1))) + vec3(.16) * (1. - smoothstep(.07, .13, length(c2))) + vec3(.0);
        eyeGlow += uC2 * .25 * smoothstep(.95, .45, r) * smoothstep(.1, -.8, q.y / uIris);
        diffuseColor.rgb = col;`)
      .replace("#include <emissivemap_fragment>", "totalEmissiveRadiance += eyeGlow * .95 + diffuseColor.rgb * .10;");
  };
  m.customProgramCacheKey = () => "eye";
  return Object.assign(m, { u });
}

/** Sculpted-lock hair with the glossy double highlight of early CG films. */
export function makeHair(shared: SharedUniforms) {
  const u = { ...shared, ...makeHide(), uWing: { value: 0 }, uTip: { value: new THREE.Color("#fff") }, uReveal: { value: 3 }, uRevealColor: { value: new THREE.Color("#fff2b0") } };
  const m = new THREE.MeshPhysicalMaterial({ roughness: 0.52, envMapIntensity: 0.35, side: THREE.DoubleSide });
  m.defines = { ...m.defines, HAS_SWAY: "", HAS_LOCK: "" };
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\n" + VERT_PARS).replace("#include <skinning_vertex>", "#include <skinning_vertex>\n" + VERT_MAIN);
    s.fragmentShader = s.fragmentShader
      .replace("#include <common>", "#include <common>\n" + FRAG_PARS + "varying float vLock; varying vec3 vFlow; uniform vec3 uTip; uniform float uReveal; uniform vec3 uRevealColor; float strand; vec3 hairT;")
      .replace("#include <color_fragment>", /* glsl */ `
        if (hidden() || vRest.y > uReveal) discard;
        { float x = vUv2.x * 9. + vLock * 31.; strand = vn(vec2(x * 2.2, vUv2.y * .9 + vLock * 9.)) * .6 + vn(vec2(x * 6.5, vUv2.y * 1.4)) * .4;
          strand = mix(strand, .5, smoothstep(.15, .9, fwidth(x) * 2.));
          float len = smoothstep(.30, 1., vUv2.y) * smoothstep(1.52, 1.15, vRest.y); vec3 c = mix(diffuseColor.rgb, uTip, len);
          c *= (.66 + .56 * strand) * (.88 + .24 * vLock); c *= mix(.62, 1., smoothstep(0., .5, vUv2.x + .25)); diffuseColor.rgb = c; }`)
      .replace("#include <normal_fragment_maps>", /* glsl */ `
        { vec3 t = vFlow - normal * dot(vFlow, normal); hairT = length(t) > 1e-4 ? normalize(t) : vec3(0., 1., 0.); }`)
      .replace("#include <lights_fragment_end>", /* glsl */ `#include <lights_fragment_end>
        { vec3 V = normalize(vViewPosition); vec3 spec = vec3(0.);
          #if NUM_DIR_LIGHTS > 0
          for (int i = 0; i < 1; i++) { vec3 L = directionalLights[0].direction; vec3 H = normalize(L + V);
            float sh = (strand - .5) * .34; vec3 T1 = normalize(hairT + normal * (.10 + sh)), T2 = normalize(hairT + normal * (-.16 + sh));
            float d1 = dot(T1, H), d2 = dot(T2, H); float ndl = clamp(dot(normal, L) * .7 + .3, 0., 1.);
            spec += directionalLights[0].color * ndl * (vec3(1.,.97,.92) * .10 * pow(sqrt(max(1. - d1 * d1, 0.)), 90.) + diffuseColor.rgb * .42 * pow(sqrt(max(1. - d2 * d2, 0.)), 22.)); }
          #endif
          reflectedLight.directSpecular = reflectedLight.directSpecular * .25 + spec; }`)
      .replace("#include <emissivemap_fragment>", /* glsl */ `
        { float f = pow(1. - abs(dot(normalize(normal), normalize(vViewPosition))), 3.); totalEmissiveRadiance += diffuseColor.rgb * f * .35 + uRevealColor * smoothstep(.05, 0., uReveal - vRest.y) * step(uReveal, 2.2) * 2.; }`);
  };
  m.customProgramCacheKey = () => "hair";
  return Object.assign(m, { u });
}
export type HairMaterial = ReturnType<typeof makeHair>;
