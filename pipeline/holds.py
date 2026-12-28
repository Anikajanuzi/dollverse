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



def reach(wrist, elbow):
    """Directions of upper arm and forearm that put the wrist there, elbow towards the hint."""
    t = np.asarray(wrist, float) - S
    a, b = np.linalg.norm(E - S), np.linalg.norm(H - E)
    d = min(np.linalg.norm(t), (a + b) * 0.995); u = unit(t)
    k = (a * a + d * d - b * b) / (2 * a * d)
    side = np.asarray(elbow, float); side = unit(side - u * (side @ u))
    up = u * k + side * np.sqrt(max(1 - k * k, 0))
    return up, unit(u * d - up * a)


FLAT = ((0.25, 0.95, 0.25), (0.15, 1.0, 0.1), (0.1, 1.0, 0.0))
GESTURES = {
    "kiss": solve(*reach([-0.062, 1.455, 0.235], [-0.8, -0.7, 0.1]), [0.20, 0.95, -0.12], [0.35, 0.05, -1], (10, 14, 10), FLAT),
    "wish": solve(*reach([-0.030, 1.285, 0.225], [-0.9, -0.6, -0.1]), [0.10, 0.98, 0.12], [1, -0.1, 0], (3, 5, 4), FLAT),
    "phone": solve(*reach([-0.150, 1.530, 0.120], [-0.9, -0.6, 0.2]), [0.02, 0.80, 0.45], [0.9, 0.0, -0.45], (70, 86, 45), ((0.2, 0.3, 0.95), (0.0, 0.2, 1.0), (0.0, 0.1, 1.0))),
    "wave": solve([-0.42, -0.88, 0.20], [-0.26, 0.93, 0.26], [-0.10, 0.98, 0.10], [0.15, 0, 1], (5, 7, 5), FLAT, 2.5),
    "hair": solve(*reach([-0.165, 1.625, -0.010], [-0.9, 0.05, 0.4]), [0.55, 0.62, -0.50], [0.8, -0.3, -0.35], (18, 24, 14), FLAT, 3),
}
for b, v in (("pinky1R", [0.0, 0.0, -8.0]), ("pinky2R", [0.0, 0.0, 0.0]), ("pinky3R", [0.0, 0.0, 0.0])):
    GESTURES["phone"][b] = v

if __name__ == "__main__":
    import json
    import os
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../src/engine/holds.ts")
    doc = {"HOLDS": HOLDS, "GESTURES": GESTURES}
    s = "/** Written by pipeline/holds.py: how the right arm and fingers hold things and gesture. */\nimport type { Vec3 } from \"./poses\";\n"
    for title, group in doc.items():
        s += f"\nexport const {title}: Record<string, Record<string, Vec3>> = {{\n"
        for k, b in group.items():
            s += f"  {k}: {{\n" + "".join(f"    {n}: {json.dumps(v)},\n" for n, v in b.items()) + "  },\n"
        s += "};\n"
    open(p, "w").write(s)
