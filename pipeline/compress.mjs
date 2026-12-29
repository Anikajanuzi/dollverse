// Shrinks the generated .glb files. Dolls, hair and clothes are packed without losing precision
// (the engine reads their vertices); static sets are also quantised. Safe to run repeatedly.
import { readdirSync, statSync } from "node:fs";
import { join } from "node:path";
import { NodeIO } from "@gltf-transform/core";
import { EXTMeshoptCompression, KHRMeshQuantization } from "@gltf-transform/extensions";
import { quantize, reorder, weld } from "@gltf-transform/functions";
import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer";

const root = "public/assets", io = new NodeIO().registerExtensions([EXTMeshoptCompression, KHRMeshQuantization]).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder });
await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const files = readdirSync(root, { recursive: true }).map(String).filter((f) => f.endsWith(".glb"));
let before = 0, after = 0;
for (const f of files) {
  const p = join(root, f), size = statSync(p).size, doc = await io.read(p); before += size;
  if (!doc.getRoot().listExtensionsUsed().some((e) => e.extensionName === "EXT_meshopt_compression")) {
    if (/^(sets|pets)/.test(f)) await doc.transform(weld(), reorder({ encoder: MeshoptEncoder }), quantize({ quantizePosition: 14, quantizeNormal: 8, quantizeColor: 8, pattern: /^(POSITION|NORMAL|COLOR_0|TANGENT)$/ }));
    doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: f.startsWith("sets") ? EXTMeshoptCompression.EncoderMethod.QUANTIZE : EXTMeshoptCompression.EncoderMethod.QUANTIZE });
    await io.write(p, doc);
  }
  after += statSync(p).size;
}
console.log(`${files.length} files: ${(before / 1e6).toFixed(1)} MB -> ${(after / 1e6).toFixed(1)} MB`);
