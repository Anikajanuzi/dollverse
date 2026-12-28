import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import type { HideBox } from "./fabric";

/** Prefix for hosting under a sub-path. */
export const BASE = process.env.NEXT_PUBLIC_ASSET_BASE ?? "/assets";

export interface Part {
  name: string; material: string; geometry: THREE.BufferGeometry; morphNames: string[];
  zone: number; tri: boolean; wing: boolean; pattern?: string; attach?: { bone: string; at: [number, number, number]; from?: [number, number, number] };
}
export interface Model {
  parts: Part[];
  meta: { id?: string; hide?: HideBox[]; heel?: number; lift?: number; carry?: string; arms?: number; grip?: string; hat?: number; face?: { w: number; y0: number; h: number }; mouth?: [number, number] };
  /** Only kept for the character file. */
  bones?: { name: string; parent: string | null; position: THREE.Vector3 }[];
}

const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const cache = new Map<string, Promise<Model>>();

export function loadModel(path: string): Promise<Model> {
  let p = cache.get(path);
  if (!p) {
    p = loader.loadAsync(`${BASE}/${path}`).then(parse);
    p.catch(() => cache.delete(path)); // a failed download can be retried
    cache.set(path, p);
  }
  return p;
}
export const garmentPath = (id: string) => `garments/${id}.glb`;
export const hairPath = (id: string) => `hair/${id}.glb`;

function parse(g: { scene: THREE.Group }): Model {
  const parts: Part[] = [], bones: NonNullable<Model["bones"]> = [];
  g.scene.updateMatrixWorld(true);
  g.scene.traverse((o) => {
    const m = o as THREE.SkinnedMesh;
    if (!m.isMesh) return;
    // joint order must match the skin indices, so read it from the skin, not the node tree
    if (!bones.length) for (const b of m.skeleton.bones) bones.push({ name: b.name, parent: (b.parent as THREE.Bone)?.isBone ? b.parent!.name : null, position: b.position.clone() });
    const e = m.userData, geo = m.geometry;
    if (!geo.attributes.uv) geo.setAttribute("uv", new THREE.BufferAttribute(new Float32Array(geo.attributes.position.count * 2), 2));
    // bounds must cover posed limbs and swinging hems
    geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0.9, 0), 1.8);
    parts.push({
      name: m.name, material: (m.material as THREE.Material).name, geometry: geo, morphNames: Object.keys(m.morphTargetDictionary ?? {}),
      zone: e.zone ?? 0, tri: !!e.tri, wing: !!e.wing, pattern: e.pattern, attach: e.attach,
    });
  });
  return { parts, meta: g.scene.userData as Model["meta"], bones };
}

const textures = new THREE.TextureLoader();
export function loadMask(file: string): Promise<THREE.Texture> {
  return textures.loadAsync(`${BASE}/${file}`).then((t) => { t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; return t; });
}
