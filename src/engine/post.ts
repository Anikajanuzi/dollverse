import * as THREE from "three";
import { FullScreenQuad } from "three/examples/jsm/postprocessing/Pass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";

export interface Grade { exposure: number; bloom: number; lift: string; warmth: number; vignette: number }

/** Bloom, soft diffusion and a film grade: the hazy glow of early animated movies. */
export class Post {
  private rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 });
  private bloom = new UnrealBloomPass(new THREE.Vector2(4, 4), 0.35, 0.6, 1.25);
  private quad: FullScreenQuad;
  private u = {
    t: { value: null as THREE.Texture | null }, exposure: { value: 1 }, lift: { value: new THREE.Color("#1a1030") }, warmth: { value: 0 }, vignette: { value: 0.3 }, time: { value: 0 },
  };
  /** What the scene is drawn into; materials must be prepared for this target. */
  get target() { return this.rt; }

  constructor() {
    // One pixel that is not a number would be blurred over the whole picture and turn it black, so such pixels never reach the blur.
    const high = this.bloom.materialHighPassFilter, line = "vec4 texel = texture2D( tDiffuse, vUv );";
    if (!high.fragmentShader.includes(line)) console.error("bloom guard: the shader has changed");
    high.fragmentShader = high.fragmentShader.replace(line, `${line} if (any(isnan(texel)) || any(isinf(texel))) texel = vec4(0., 0., 0., 1.);`);
    this.quad = new FullScreenQuad(new THREE.ShaderMaterial({
      uniforms: this.u, depthTest: false, depthWrite: false,
      vertexShader: "varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }",
      fragmentShader: /* glsl */ `
        varying vec2 v; uniform sampler2D t; uniform float exposure, warmth, vignette, time; uniform vec3 lift;
        vec3 aces(vec3 x){ return clamp((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0., 1.); }
        void main(){
          vec3 c = texture2D(t, v).rgb * exposure; if (any(isnan(c)) || any(isinf(c))) { c = texture2D(t, v + vec2(.004, .003)).rgb * exposure; if (any(isnan(c)) || any(isinf(c))) c = vec3(0.); } // borrow from beside it
          c = mix(c, aces(c), .72);                     // softer shoulder than pure ACES keeps skin rosy
          float l = dot(c, vec3(.3, .59, .11));
          c = mix(vec3(l), c, 1.10); c += lift * (1. - smoothstep(0., .55, l)) * .55;
          c *= mix(vec3(1.), vec3(1.05, .995, .93), warmth);
          vec2 q = v - .5; c *= 1. - vignette * smoothstep(.25, .85, length(q) * 1.25);
          c = pow(clamp(c, 0., 1.), vec3(1. / 2.2));
          c += (fract(sin(dot(gl_FragCoord.xy + fract(time), vec2(12.9898, 78.233))) * 43758.5453) - .5) / 255.;
          gl_FragColor = vec4(c, 1.);
        }`,
    }));
  }
  set(g: Grade) { this.u.exposure.value = g.exposure; this.bloom.strength = g.bloom; this.u.lift.value.set(g.lift); this.u.warmth.value = g.warmth; this.u.vignette.value = g.vignette; }
  setSize(w: number, h: number, ratio: number, samples = 4) {
    const W = Math.max(2, Math.floor(w * ratio)), H = Math.max(2, Math.floor(h * ratio));
    if (this.rt.samples !== samples) { this.rt.dispose(); this.rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples }); }
    this.rt.setSize(W, H); this.bloom.setSize(W, H);
  }
  render(r: THREE.WebGLRenderer, scene: THREE.Scene, cam: THREE.Camera, time: number) {
    const tone = r.toneMapping; r.toneMapping = THREE.NoToneMapping;
    r.setRenderTarget(this.rt); r.clear(); r.render(scene, cam);
    if (this.bloom.strength > 0) this.bloom.render(r, null as unknown as THREE.WebGLRenderTarget, this.rt, 0, false);
    this.u.t.value = this.rt.texture; this.u.time.value = time;
    r.setRenderTarget(null); this.quad.render(r);
    r.toneMapping = tone;
  }
  dispose() { this.rt.dispose(); this.bloom.dispose(); this.quad.dispose(); }
}
