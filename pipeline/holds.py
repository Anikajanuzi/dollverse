"""How the right hand holds things: solves arm and finger rotations from directions, and writes
them to src/engine/holds.ts. Objects hang on the palm point given by `palm`, so they sit in the fingers."""
import numpy as np
from scipy.spatial.transform import Rotation as Q

from mhbase import J


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def basis(d, h):
    """Right-handed frame with x along d and z as close to h as possible."""
    d = unit(d); h = np.asarray(h, float); h = unit(h - d * (h @ d))
    return np.stack([d, np.cross(h, d), h], 1)


S, E, H = J("upperArmR"), J("foreArmR"), J("handR")
KN = [J(f"{f}1R") for f in ("index", "middle", "ring", "pinky")]
F0 = unit(np.mean(KN, 0) - H)  # hand direction at rest
SIDE = unit(KN[3] - KN[0])
N0 = np.cross(F0, SIDE); N0 = unit(N0 * np.sign(N0 @ (unit(J("middle3R") - J("middle2R")) - F0)))  # out of the palm


def palm(r):
    """Point (bind pose) where the axis of a bar of radius r lies in the closed hand."""
    return H * 0.22 + np.mean(KN, 0) * 0.78 + F0 * 0.004 + N0 * (0.0125 + r)


def solve(upper, fore, hand, normal, curl, thumb, spread=0.0):
    out, W = {}, {}

    def put(bone, parent, R):
        W[bone] = R
        out[bone] = [round(float(v), 1) for v in (W.get(parent, Q.identity()).inv() * R).as_euler("XYZ", degrees=True)]
    hinge0, hinge = np.cross(E - S, H - E), np.cross(upper, fore)
    put("upperArmR", "", Q.from_matrix(basis(upper, hinge) @ basis(E - S, hinge0).T))
    straight = Q.from_matrix(basis(fore, hinge) @ basis(H - E, hinge0).T)
    Rh = Q.from_matrix(basis(hand, normal) @ basis(F0, N0).T)
    # the forearm takes most of the twist, so the wrist does not wring
    d = unit(fore); rel = (Rh * straight.inv()).as_rotvec()
    put("foreArmR", "upperArmR", Q.from_rotvec(d * (rel @ d) * 0.65) * straight)
    put("handR", "foreArmR", Rh)
    axis = unit(np.cross(F0, N0))
    for k, f in enumerate(("index", "middle", "ring", "pinky")):
        fan = Q.from_rotvec(N0 * np.radians(spread * (k - 1.5)))
        for j, c in enumerate(curl):
            c = c + 4 * k * (j < 2)
            out[f"{f}{j + 1}R"] = [round(float(v), 1) for v in ((fan if j == 0 else Q.identity()) * Q.from_rotvec(axis * np.radians(c))).as_euler("XYZ", degrees=True)]
    up = -unit(np.mean(KN[2:], 0) - np.mean(KN[:2], 0))
    seg = [J("thumb2R") - J("thumb1R"), J("thumb3R") - J("thumb2R"), J("thumb3R") - J("thumb2R")]
    P = Q.identity()
    for j, (n, f, u) in enumerate(thumb):
        t = unit(N0 * n + F0 * f + up * u)
        a = unit(seg[j]); v = np.cross(a, t); s = np.linalg.norm(v)
        R = Q.from_rotvec(v / max(s, 1e-9) * np.arctan2(s, a @ t))
        out[f"thumb{j + 1}R"] = [round(float(x), 1) for x in (P.inv() * R).as_euler("XYZ", degrees=True)]
        P = R
    out["clavicleR"] = [0, 0, 0]
    return out


UP = np.array([0, 1.0, 0])
fwd = unit([-0.30, 0.16, 0.94]); med = unit([0.95, 0.0, 0.32])
HOLDS = {
    # palm inwards round an upright thing
    "cup": solve([-0.24, -0.95, 0.02], [-0.22, 0.34, 0.90], fwd, med, (22, 38, 30), ((0.75, 0.60, 0.1), (0.95, 0.35, 0.05), (0.75, 0.65, 0))),
    "rod": solve([-0.24, -0.95, 0.02], [-0.22, 0.34, 0.90], fwd, med, (62, 82, 48), ((0.70, 0.70, 0.0), (0.55, 0.85, -0.25), (0.1, 0.95, -0.3))),
    # palm down, fingers hooked under a handle
    "hook": solve([-0.30, -0.93, 0.02], [-0.30, 0.10, 0.93], unit([-0.22, -0.18, 0.95]), [0.22, -0.96, -0.1], (52, 74, 40), ((0.45, 0.85, 0.0), (0.45, 0.85, -0.2), (0.2, 0.95, -0.3))),
}

if __name__ == "__main__":
    import json
    import os
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../src/engine/holds.ts")
    s = "/** Written by pipeline/holds.py: how the right arm and fingers hold things. */\nimport type { Vec3 } from \"./poses\";\n\nexport const HOLDS: Record<string, Record<string, Vec3>> = {\n"
    for k, b in HOLDS.items():
        s += f"  {k}: {{\n" + "".join(f"    {n}: {json.dumps(v)},\n" for n, v in b.items()) + "  },\n"
    open(p, "w").write(s + "};\n")
