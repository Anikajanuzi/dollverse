import * as THREE from "three";

const NX = 50, NY = 44, X0 = 0.25, Y0 = 0.8, Y1 = 1.56;
const CELLS = NX * NY;

/** A handful of skinned sample points standing in for a garment or the bare body. */
interface Samples { pos: Float32Array; bone: Uint16Array; weight: Float32Array; n: number }

/** Keeps hair resting on top of whatever is worn. Every frame the torso, sleeves and
 *  collars are reduced to how far they reach forwards and backwards at each (x, height);
 *  the hair shader lifts strands on to that surface, so any style works with any garment. */
export class HairCollider {
  readonly uniforms = { uHull: { value: null as THREE.DataTexture | null }, uToRest: { value: new THREE.Matrix4() }, uFromRest: { value: new THREE.Matrix4() } };
  private data = new Uint16Array(CELLS * 2);
  private front = new Float32Array(CELLS);
  private back = new Float32Array(CELLS);
  private tmp = new Float32Array(CELLS);
  private cache = new WeakMap<THREE.BufferGeometry, Samples>();

  constructor(private skeleton: THREE.Skeleton, private chest: number) {
    const t = new THREE.DataTexture(this.data, NX, NY, THREE.RGFormat, THREE.HalfFloatType);
    t.magFilter = t.minFilter = THREE.LinearFilter;
    this.uniforms.uHull.value = t;
  }

  private sample(g: THREE.BufferGeometry): Samples {
    let s = this.cache.get(g);
    if (s) return s;
    const p = g.attributes.position, c = g.attributes._cov, si = g.attributes.skinIndex, sw = g.attributes.skinWeight;
    const seen = new Set<number>(), pos: number[] = [], bone: number[] = [], weight: number[] = [];
    if (si) for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
      if (y < Y0 - 0.05 || y > Y1 + 0.02 || (c && c.getY(i) > 0.62)) continue;
      const key = Math.round(x * 90) + 200 + 400 * (Math.round(y * 90) + 400 * (Math.round(z * 90) + 200));
      if (seen.has(key)) continue;
      seen.add(key); pos.push(x, y, z);
      for (let k = 0; k < 4; k++) { bone.push(si.getComponent(i, k)); weight.push(sw.getComponent(i, k)); }
    }
    s = { pos: new Float32Array(pos), bone: new Uint16Array(bone), weight: new Float32Array(weight), n: pos.length / 3 };
    this.cache.set(g, s);
    return s;
  }

  update(root: THREE.Object3D, bodies: THREE.BufferGeometry[]) {
    const { bones, boneInverses } = this.skeleton, inv = _a.copy(root.matrixWorld).invert();
    this.uniforms.uFromRest.value.multiplyMatrices(inv, bones[this.chest].matrixWorld).multiply(boneInverses[this.chest]);
    const toRest = this.uniforms.uToRest.value.copy(this.uniforms.uFromRest.value).invert();
    const M = bones.map((b, i) => { const m = _pool[i] ??= new THREE.Matrix4(); return m.multiplyMatrices(inv, b.matrixWorld).multiply(boneInverses[i]).premultiply(toRest).elements; });
    const F = this.front, B = this.back; F.fill(0); B.fill(0);
    for (const g of bodies) {
      const s = this.sample(g);
      for (let i = 0; i < s.n; i++) {
        const x = s.pos[i * 3], y = s.pos[i * 3 + 1], z = s.pos[i * 3 + 2];
        let X = 0, Y = 0, Z = 0;
        for (let k = 0; k < 4; k++) {
          const w = s.weight[i * 4 + k]; if (w < 0.01) continue;
          const m = M[s.bone[i * 4 + k]];
          X += w * (m[0] * x + m[4] * y + m[8] * z + m[12]); Y += w * (m[1] * x + m[5] * y + m[9] * z + m[13]); Z += w * (m[2] * x + m[6] * y + m[10] * z + m[14]);
        }
        const v = ((Y - Y0) / (Y1 - Y0)) * NY - 0.5; if (v < -1 || v > NY) continue;
        const u = ((X + X0) / (2 * X0)) * NX - 0.5, u0 = Math.floor(u), v0 = Math.floor(v);
        for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) {
          const uu = u0 + a, vv = v0 + b; if (uu < 0 || uu >= NX || vv < 0 || vv >= NY) continue;
          const at = vv * NX + uu; if (F[at] < Z) F[at] = Z; if (B[at] < -Z) B[at] = -Z;
        }
      }
    }
    this.settle(F); this.settle(B);
    for (let i = 0; i < CELLS; i++) { this.data[i * 2] = THREE.DataUtils.toHalfFloat(F[i]); this.data[i * 2 + 1] = THREE.DataUtils.toHalfFloat(B[i]); }
    this.uniforms.uHull.value!.needsUpdate = true;
  }
  /** Hair is stiff: it bridges gaps instead of diving into them. */
  private settle(R: Float32Array) {
    const T = this.tmp, dy = (Y1 - Y0) / NY, dx = (2 * X0) / NX;
    for (let j = NY - 2; j >= 0; j--) for (let i = 0; i < NX; i++) { const at = j * NX + i; R[at] = Math.max(R[at], R[at + NX] - 0.7 * dy); }
    for (let j = 1; j < NY; j++) for (let i = 0; i < NX; i++) { const at = j * NX + i; R[at] = Math.max(R[at], R[at - NX] - 0.9 * dy); }
    for (let j = 0; j < NY; j++) {
      const row = j * NX;
      for (let i = 1; i < NX; i++) R[row + i] = Math.max(R[row + i], R[row + i - 1] - 0.9 * dx);
      for (let i = NX - 2; i >= 0; i--) R[row + i] = Math.max(R[row + i], R[row + i + 1] - 0.9 * dx);
    }
    for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) {
      const at = j * NX + i, l = R[i ? at - 1 : at], r = R[i < NX - 1 ? at + 1 : at], d = R[j ? at - NX : at], u = R[j < NY - 1 ? at + NX : at];
      T[at] = Math.max(R[at], (l + r + d + u + 2 * R[at]) / 6);
    }
    R.set(T);
  }
  dispose() { this.uniforms.uHull.value?.dispose(); }
}
const _a = new THREE.Matrix4(), _pool: THREE.Matrix4[] = [];

export const HULL_PARS = /* glsl */ `uniform sampler2D uHull; uniform mat4 uToRest, uFromRest; attribute float _rest;`;
/** Runs after skinning. */
export const HULL_MAIN = /* glsl */ `{
  vec3 q = (uToRest * vec4(transformed, 1.)).xyz;
  if (q.y < ${Y1} && abs(_rest) > 1e-4) {
    vec2 C = texture2D(uHull, vec2((q.x + ${X0}) / ${2 * X0}, (max(q.y, ${Y0}) - ${Y0}) / ${(Y1 - Y0).toFixed(4)})).rg;
    float k = smoothstep(${Y1}, ${Y1 - 0.05}, q.y), side = sign(_rest);
    float need = (side > 0. ? C.r : C.g) * k + abs(_rest);
    if (k > 0. && side * q.z < need) { q.z = side * mix(side * q.z, need, k * min(1., abs(_rest) / .004)); transformed = (uFromRest * vec4(q, 1.)).xyz; }
  }
}`;
