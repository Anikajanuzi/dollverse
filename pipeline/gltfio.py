"""Small glTF 2.0 writer for skinned, morphable meshes on the shared Dollverse rig.
Files open in Blender (File > Import > glTF 2.0); see docs/ASSET_PIPELINE.md."""
import json
import struct

import numpy as np

from mhbase import BI, BONE_NAMES, BONES, JOINTS


def normals(p, t):
    n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    out = np.zeros_like(p)
    for k in range(3):
        np.add.at(out, t[:, k], n)
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)


class Mesh:
    """p positions, t triangles, w dense skin weights (or a bone name), attrs extra
    float attributes, morphs name -> delta."""

    def __init__(self, name, p, t, w="head", uv=None, n=None, material="cloth", attrs=None, morphs=None, extras=None):
        self.name, self.p, self.t = name, np.asarray(p, float), np.asarray(t, int)
        if isinstance(w, str):
            d = np.zeros((len(self.p), len(BONE_NAMES)))
            d[:, BI[w]] = 1
            w = d
        self.w, self.uv, self.n = w, uv, normals(self.p, self.t) if n is None else n
        self.material, self.attrs, self.morphs = material, attrs or {}, morphs or {}
        self.extras = extras or {}


def join(name, meshes, material=None):
    off, out = 0, {k: [] for k in "ptnw"}
    uv, keys, mkeys = [], set(), []
    for m in meshes:
        keys |= set(m.attrs)
        mkeys += [k for k in m.morphs if k not in mkeys]
    at, mo = {k: [] for k in keys}, {k: [] for k in mkeys}
    for m in meshes:
        out["p"].append(m.p); out["t"].append(m.t + off); out["n"].append(m.n); out["w"].append(m.w)
        uv.append(m.uv if m.uv is not None else np.zeros((len(m.p), 2)))
        for k in keys:
            at[k].append(m.attrs.get(k, np.zeros(len(m.p))))
        for k in mkeys:
            mo[k].append(m.morphs.get(k, np.zeros_like(m.p)))
        off += len(m.p)
    c = np.concatenate
    return Mesh(name, c(out["p"]), c(out["t"]), c(out["w"]), c(uv), c(out["n"]), material or meshes[0].material,
                {k: c(v) for k, v in at.items()}, {k: c(v) for k, v in mo.items()})


class _Buf:
    def __init__(self):
        self.b, self.views, self.acc = bytearray(), [], []

    def _view(self, a, tgt=None):
        while len(self.b) % 4:
            self.b.append(0)
        v = {"buffer": 0, "byteOffset": len(self.b), "byteLength": a.nbytes}
        if tgt:
            v["target"] = tgt
        self.b += a.tobytes()
        self.views.append(v)
        return len(self.views) - 1

    def add(self, a, ctype, kind, tgt=34962, mm=False, norm=False):
        acc = {"bufferView": self._view(a, tgt), "componentType": ctype, "count": len(a), "type": kind}
        if norm:
            acc["normalized"] = True
        if mm:
            acc["min"], acc["max"] = a.min(0).tolist(), a.max(0).tolist()
        self.acc.append(acc)
        return len(self.acc) - 1

    def sparse(self, d):
        """Morph delta stored sparsely when most vertices do not move."""
        d = d.astype("<f4")
        idx = np.where(np.abs(d).max(1) > 1e-5)[0]
        if len(idx) == 0:
            idx = np.array([0])
        if len(idx) > 0.7 * len(d):
            return self.add(d, 5126, "VEC3", mm=True)
        v = d[idx]
        self.acc.append({
            "componentType": 5126, "count": len(d), "type": "VEC3",
            "min": np.minimum(v.min(0), 0).tolist(), "max": np.maximum(v.max(0), 0).tolist(),
            "sparse": {"count": len(idx), "indices": {"bufferView": self._view(idx.astype("<u4")), "componentType": 5125},
                       "values": {"bufferView": self._view(v)}}})
        return len(self.acc) - 1


def write_glb(path, meshes, extras=None):
    B, nodes, gm, mats = _Buf(), [], [], []
    for i, b in enumerate(BONE_NAMES):
        par = BONES[b][0]
        nodes.append({"name": b, "translation": (JOINTS[i] - (JOINTS[BI[par]] if par else 0)).tolist()})
    for i, b in enumerate(BONE_NAMES):
        if BONES[b][0]:
            nodes[BI[BONES[b][0]]].setdefault("children", []).append(i)
    ibm = np.tile(np.eye(4), (len(JOINTS), 1, 1))
    ibm[:, 3, :3] = -JOINTS  # column-major
    ibm_i = B.add(ibm.astype("<f4").reshape(-1, 16), 5126, "MAT4", None)
    roots = [0]
    for m in meshes:
        order = np.argsort(-m.w, 1)[:, :4]
        w = np.take_along_axis(m.w, order, 1)
        w = np.round(w / w.sum(1, keepdims=True) * 255).astype(int)
        w[:, 0] += 255 - w.sum(1)
        order = np.where(w > 0, order, 0)
        a = {"POSITION": B.add(m.p.astype("<f4"), 5126, "VEC3", mm=True),
             "NORMAL": B.add(m.n.astype("<f4"), 5126, "VEC3"),
             "JOINTS_0": B.add(order.astype("u1"), 5121, "VEC4"),
             "WEIGHTS_0": B.add(w.astype("u1"), 5121, "VEC4", norm=True)}
        if m.uv is not None:
            a["TEXCOORD_0"] = B.add(m.uv.astype("<f4"), 5126, "VEC2")
        for k, v in m.attrs.items():
            v = np.asarray(v, "<f4")
            a["_" + k.upper()] = B.add(v, 5126, "SCALAR" if v.ndim == 1 else f"VEC{v.shape[1]}")
        prim = {"attributes": a, "material": len(mats),
                "indices": B.add(m.t.reshape(-1).astype("<u4" if len(m.p) > 65535 else "<u2"), 5125 if len(m.p) > 65535 else 5123, "SCALAR", 34963)}
        g = {"name": m.name, "primitives": [prim], "extras": m.extras}
        if m.morphs:
            prim["targets"] = [{"POSITION": B.sparse(d)} for d in m.morphs.values()]
            g["weights"] = [0.0] * len(m.morphs)
            g["extras"] = {**m.extras, "targetNames": list(m.morphs)}
        mats.append({"name": m.material, "doubleSided": True, "pbrMetallicRoughness": {"metallicFactor": 0, "roughnessFactor": 0.6}})
        gm.append(g)
        nodes.append({"name": m.name, "mesh": len(gm) - 1, "skin": 0})
        roots.append(len(nodes) - 1)
    doc = {"asset": {"version": "2.0", "generator": "dollverse-pipeline"}, "scene": 0, "scenes": [{"nodes": roots, "extras": extras or {}}],
           "nodes": nodes, "meshes": gm, "materials": mats, "skins": [{"joints": list(range(len(BONE_NAMES))), "inverseBindMatrices": ibm_i, "skeleton": 0}],
           "accessors": B.acc, "bufferViews": B.views, "buffers": [{"byteLength": len(B.b)}]}
    j = json.dumps(doc, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    b = bytes(B.b) + b"\0" * (-len(B.b) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(j) + len(b)))
        f.write(struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(b), 0x004E4942) + b)
    return 28 + len(j) + len(b)
