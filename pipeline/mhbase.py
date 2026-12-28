"""Loads the CC0 MakeHuman base mesh (hm08), its targets and rig, and turns them into
the stylised Dollverse body. Everything downstream (hair, garments, jewellery) is
modelled against the arrays this module exposes.

Units: metres. Axes: +Y up, +Z towards the camera, +X is the doll's left.
"""
import json
import os

import numpy as np

from sculpt import EYE_AT, EYE_RAD, Sculpt

MH = os.environ.get("MAKEHUMAN_DATA", os.path.expanduser("~/mh/makehuman/data"))


def _load_obj(path):
    v, vt, faces, fuv, groups, g = [], [], [], [], [], None
    for line in open(path):
        p = line.split()
        if not p:
            continue
        if p[0] == "v":
            v.append([float(x) for x in p[1:4]])
        elif p[0] == "vt":
            vt.append([float(x) for x in p[1:3]])
        elif p[0] == "g":
            g = p[1]
        elif p[0] == "f":
            c = [q.split("/") for q in p[1:]]
            faces.append([int(q[0]) - 1 for q in c])
            fuv.append([int(q[1]) - 1 for q in c])
            groups.append(g)
    return np.array(v), np.array(vt), faces, fuv, np.array(groups)


BASE_V, BASE_VT, FACES, FACES_UV, GROUPS = _load_obj(f"{MH}/3dobjs/base.obj")


def target(name):
    """Dense delta (decimetres) for one MakeHuman .target file."""
    d = np.zeros_like(BASE_V)
    for line in open(f"{MH}/targets/{name}.target"):
        if line.startswith("#") or not line.strip():
            continue
        i, x, y, z = line.split()
        d[int(i)] = float(x), float(y), float(z)
    return d


def both(name):
    """Left + right version of a target written as 'eyes/{}-eye-scale-incr'."""
    return target(name.format("l")) + target(name.format("r"))


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


RIG = json.load(open(f"{MH}/rigs/default.mhskel"))
WEIGHTS = json.load(open(f"{MH}/rigs/default_weights.mhw"))["weights"]


def joint(v, bone, end="head"):
    return v[RIG["joints"][RIG["bones"][bone][end]]].mean(0)


# ---------------------------------------------------------------- base shape
_U = "macrodetails/universal-female-young-averagemuscle-"
MACRO = (
    0.34 * target("macrodetails/caucasian-female-young")
    + 0.33 * target("macrodetails/african-female-young")
    + 0.33 * target("macrodetails/asian-female-young")
    + target(_U + "averageweight")
    + 0.55 * target("macrodetails/proportions/female-young-averagemuscle-averageweight-idealproportions")
)
DOLL_NECK = 0.95 * target("neck/neck-scale-horiz-decr") + 0.7 * target("neck/neck-scale-depth-decr")
DOLL_BODY = (
    0.75 * target("armslegs/upperlegs-height-incr") + 0.75 * target("armslegs/lowerlegs-height-incr")
    + 0.45 * target("torso/torso-scale-horiz-decr") + 0.3 * target("torso/torso-scale-depth-decr")
    + 0.55 * both("armslegs/{}-upperarm-fat-decr") + 0.45 * both("armslegs/{}-upperarm-scale-horiz-decr") + 0.45 * both("armslegs/{}-lowerarm-scale-horiz-decr")
    + 0.5 * both("armslegs/{}-upperarm-shoulder-muscle-decr") + 0.3 * both("armslegs/{}-upperleg-fat-decr") + 0.4 * both("armslegs/{}-lowerleg-scale-horiz-decr")
    + 0.35 * both("armslegs/{}-hand-scale-decr") + 0.5 * both("armslegs/{}-foot-scale-decr") + 0.35 * both("armslegs/{}-hand-fingers-length-incr")
    + target("breast/nipple-size-decr") + target("breast/nipple-point-decr")
)
_EXPR = "expression/units/caucasian/"
RAW = BASE_V + MACRO + DOLL_NECK + DOLL_BODY
VM = {g: np.unique(np.concatenate([FACES[i] for i in np.where(GROUPS == g)[0]])) for g in np.unique(GROUPS)}
_EYE_C = {s: RAW[VM[f"helper-{s}-eye"]].mean(0) for s in "lr"}
_EYE_R = np.ptp(RAW[VM["helper-l-eye"]][:, 1]) / 2
_HEAD = joint(RAW, "head")
_NECK = joint(RAW, "neck01")
HEAD_SCALE = np.array([0.22, 0.21, 0.22])


def _tilt(d, scale, angle):
    q = d * scale
    c, s = np.cos(angle), np.sin(angle)
    return np.stack([q[:, 0] * c - q[:, 1] * s, q[:, 0] * s + q[:, 1] * c, q[:, 2]], 1)


def _eye_field(p, c, radius, scale, tilt, out=0.0, reach=3.4):
    """Scale / tilt an eye region in the plane of the face. The weight is flat across the
    lids and eyeball, so they move as one, and fades out before the nose bridge."""
    d = p - c
    side = np.sign(c[0])
    ky = np.where(d[:, 1] < 0, 1.45, 1.0)
    r = np.linalg.norm(np.stack([d[:, 0] * 0.92, d[:, 1] * ky, d[:, 2] * 0.45], 1), axis=1) / radius
    x = side * p[:, 0] / abs(c[0])
    nose = smooth(0.2, 0.9, -d[:, 1] / radius) * (1 - smooth(0.4, 0.75, x))
    w = (1 - smooth(1.0, reach, r)) * smooth(0.0, 0.42, x) * (1 - nose)
    return (_tilt(d, scale, tilt * side) - d + np.array([out * side, 0, 0])) * w[:, None]


SKIN_HEAD = np.zeros(len(BASE_V))
for _b, _pairs in WEIGHTS.items():
    _q = _b
    while _q and _q != "head":
        _q = RIG["bones"].get(_q, {}).get("parent")
    if _q == "head":
        for _i, _w in _pairs:
            SKIN_HEAD[_i] += _w
_REF = BASE_V + MACRO  # the sculpt is authored on the neutral head ...
_LIFT = joint(RAW, "head") - joint(_REF, "head")  # ... which longer legs carry upwards
_h = VM["body"][SKIN_HEAD[VM["body"]] > 0.5]
_back = _h[(_REF[_h, 2] < 0.55) & (np.abs(_REF[_h, 0]) < 0.69)][::9]
_low = VM["body"][(np.abs(_REF[VM["body"], 1] - 5.45) < 0.08) & (np.abs(_REF[VM["body"], 0]) < 1)]
_SCULPT = Sculpt(_REF[_h], _REF[np.r_[_back, _low[::4]]])


def stylise(p):
    """Storybook face and a slightly large head. A pure function of position, so
    anything modelled in raw space can be pushed through it."""
    p = _SCULPT(p - _LIFT) + _LIFT
    w = smooth(_NECK[1] + 0.1, _HEAD[1] + 0.25, p[:, 1]) * smooth(-2.2, -1.2, -np.abs(p[:, 0]))
    return p + (p - _HEAD) * HEAD_SCALE * w[:, None]


_S = stylise(RAW)
for _s, _g in (("l", 1), ("r", -1)):  # the eyeballs are placed, not warped
    _i = VM[f"helper-{_s}-eye"]
    _c = EYE_AT * [_g, 1, 1] + _LIFT
    _S[_i] = _c + (RAW[_i] - RAW[_i].mean(0)) / (np.ptp(RAW[_i], axis=0) / 2) * EYE_RAD
    _S[_i] += (_S[_i] - _HEAD) * HEAD_SCALE
_FLOOR = _S[VM["body"], 1].min()


def to_m(p):
    return (p - [0, _FLOOR, 0]) / 10


def _edges(groups):
    e = set()
    for i in np.where(np.isin(GROUPS, groups))[0]:
        f = FACES[i]
        for a, b in zip(f, f[1:] + f[:1]):
            e.add((min(a, b), max(a, b)))
    return np.array(sorted(e))


BODY_EDGES = _edges(["body"])


def relax(p, weight, n, edges=BODY_EDGES):
    """n steps of weighted Laplacian smoothing."""
    a, b = edges.T
    deg = np.maximum(np.bincount(np.r_[a, b], minlength=len(p)), 1)[:, None]
    p = p.copy()
    for _ in range(n):
        s = np.zeros_like(p)
        np.add.at(s, a, p[b])
        np.add.at(s, b, p[a])
        p += (s / deg - p) * weight[:, None] * 0.6
    return p


def _mannequin_mask():
    """Doll-smooth torso: no anatomical detail under the clothes."""
    y, m = _S[:, 1] - _FLOOR, np.zeros(len(_S))
    b = VM["body"]
    arms = smooth(1.35, 1.6, np.abs(_S[:, 0]))
    m[b] = (smooth(7.4, 8.0, y) * (1 - smooth(12.6, 13.4, y)) * (1 - arms))[b]
    return m


_q = (_S - _HEAD) / (1 + HEAD_SCALE) + _HEAD - _LIFT
_under = np.exp(-(((np.abs(_q[:, 0]) - 0.33) / 0.16) ** 2 + ((_q[:, 1] - 6.42) / 0.10) ** 2))  # tear trough


def _fair_mask():
    """Cheeks, under-eyes, brow and jaw: redrawn as one soft surface. Lids, nose, lips
    and ears keep their sculpted edges."""
    q = (_S - _HEAD) / (1 + HEAD_SCALE) + _HEAD - _LIFT
    w = SKIN_HEAD * smooth(0.55, 0.75, q[:, 2]) * (1 - smooth(0.62, 0.70, np.abs(q[:, 0])))
    a = np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1)
    e = (a - [0.316, 6.594, 1.2]) / [0.188, np.nan, 1]
    e[:, 1] = np.where(a[:, 1] > 6.594, (a[:, 1] - 6.594) / 0.125, (a[:, 1] - 6.594) / 0.094)
    w = w * smooth(1.0, 1.25, np.hypot(e[:, 0], e[:, 1]))
    w = w * smooth(0.95, 1.35, np.hypot(a[:, 0] / 0.235, (a[:, 1] - 6.07) / 0.125))
    w = w * (0.45 + 0.55 * smooth(0.9, 1.5, np.hypot(a[:, 0] / 0.135, (a[:, 1] - 6.36) / 0.15))) * smooth(0.8, 1.3, np.hypot(a[:, 0] / 0.12, (a[:, 1] - 6.285) / 0.05))
    on = np.zeros(len(_S))
    on[VM["body"]] = w[VM["body"]]
    return on


_fm = _fair_mask()
for _ in range(14):  # shrink-free (Taubin) smoothing
    _S = relax(_S, _fm, 1)
    _S = relax(_S, -1.04 * _fm, 1)
_S = relax(_S, _fm * _under, 22)
_S = relax(_S, _mannequin_mask(), 10)


def _doll_chest(p, r=0.34):
    """Replace anatomical detail with a plain curved surface fitted to its surroundings."""
    b = VM["body"]
    for sg in (1, -1):
        y = p[b, 1] - _FLOOR
        k = b[(p[b, 0] * sg > 0.3) & (p[b, 0] * sg < 1.1) & (y > 11.8) & (y < 13.4) & (p[b, 2] > 0.2)]
        c = p[k[np.argmax(p[k, 2])]].copy()
        d = np.hypot(p[k, 0] - c[0], p[k, 1] - c[1])
        ring = k[(d > r) & (d < 1.9 * r)]
        f = lambda q: np.stack([np.ones(len(q)), q[:, 0] - c[0], q[:, 1] - c[1], (q[:, 0] - c[0]) ** 2, (q[:, 1] - c[1]) ** 2, (q[:, 0] - c[0]) * (q[:, 1] - c[1])], 1)
        co = np.linalg.lstsq(f(p[ring]), p[ring, 2], rcond=None)[0]
        w = 1 - smooth(0.75 * r, 1.35 * r, d)
        p[k, 2] = p[k, 2] * (1 - w) + (f(p[k]) @ co) * w
    return p


_S = _doll_chest(_S)
V = to_m(_S)
HEAD_J = to_m(stylise(_HEAD[None]))[0]
NECK_J = to_m(stylise(_NECK[None]))[0]
EYE_C = {s: V[VM[f"helper-{s}-eye"]].mean(0) for s in "lr"}
EYE_R = np.ptp(V[VM["helper-l-eye"]][:, 1]) / 2


def eye_growth(delta):
    """How much a raw-space target scales the eyeball."""
    g = VM["helper-l-eye"]
    return np.ptp((RAW + delta)[g], axis=0).mean() / np.ptp(RAW[g], axis=0).mean() - 1
MOUTH_C = to_m(stylise(joint(RAW, "oris05", "tail")[None]))[0]


def morph(delta):
    """Raw-space delta -> stylised, metre-space delta."""
    d = (stylise(RAW + delta) - stylise(RAW)) / 10
    return d


def district(p):
    """Fashion District art direction as a displacement field (metres): bigger head,
    almond eyes, full lips, tapered chin. Being a field, it applies equally to the
    body, hair, hats and collars."""
    q = p + sum(_eye_field(p, EYE_C[s], EYE_R, [1.12, 0.97, 1.0], 0.13, 0.001, 2.6) for s in "lr")
    front = smooth(0.0, 0.05, q[:, 2] - HEAD_J[2])[:, None]
    d = q - MOUTH_C
    w = np.exp(-((d[:, 0] / 0.024) ** 2 + (d[:, 1] / 0.013) ** 2))[:, None] * front
    q = q + d * [0.05, 0.42, 0] * w + np.array([0, 0, 0.0035]) * w
    chin = smooth(MOUTH_C[1] + 0.035, MOUTH_C[1] - 0.045, q[:, 1]) * smooth(HEAD_J[1] - 0.05, HEAD_J[1] - 0.01, q[:, 1])
    q[:, 0] -= q[:, 0] * 0.17 * chin * front[:, 0]
    w = smooth(NECK_J[1] + 0.015, HEAD_J[1] + 0.03, q[:, 1]) * smooth(-0.32, -0.2, -np.abs(q[:, 0]))
    q = q + (q - HEAD_J) * [0.17, 0.13, 0.13] * w[:, None]
    return q - p


# ---------------------------------------------------------------- skeleton
# bone: (parent, MakeHuman joint bone, MakeHuman bones whose weights merge here)
BONES = {
    "hips": (None, "spine05", ["root", "spine05", "pelvis.L", "pelvis.R"]),
    "spine": ("hips", "spine04", ["spine04", "spine03"]),
    "chest": ("spine", "spine02", ["spine02", "spine01", "breast.L", "breast.R"]),
    "neck": ("chest", "neck01", ["neck01", "neck02", "neck03"]),
    "head": ("neck", "head", ["head"]),
}
for S in "LR":
    BONES[f"clavicle{S}"] = ("chest", f"clavicle.{S}", [f"clavicle.{S}"])
    BONES[f"upperArm{S}"] = (f"clavicle{S}", f"upperarm01.{S}", [f"shoulder01.{S}", f"upperarm01.{S}", f"upperarm02.{S}"])
    BONES[f"foreArm{S}"] = (f"upperArm{S}", f"lowerarm01.{S}", [f"lowerarm01.{S}", f"lowerarm02.{S}"])
    BONES[f"hand{S}"] = (f"foreArm{S}", f"wrist.{S}", [f"wrist.{S}"] + [f"metacarpal{i}.{S}" for i in range(1, 5)])
    for i, f in enumerate(["thumb", "index", "middle", "ring", "pinky"], 1):
        for k in (1, 2, 3):
            BONES[f"{f}{k}{S}"] = (f"hand{S}" if k == 1 else f"{f}{k-1}{S}", f"finger{i}-{k}.{S}", [f"finger{i}-{k}.{S}"])
    BONES[f"upperLeg{S}"] = ("hips", f"upperleg01.{S}", [f"upperleg01.{S}", f"upperleg02.{S}"])
    BONES[f"lowerLeg{S}"] = (f"upperLeg{S}", f"lowerleg01.{S}", [f"lowerleg01.{S}", f"lowerleg02.{S}"])
    BONES[f"foot{S}"] = (f"lowerLeg{S}", f"foot.{S}", [f"foot.{S}"])
    BONES[f"toes{S}"] = (f"foot{S}", f"toe3-1.{S}", [f"toe{i}-{k}.{S}" for i in range(1, 6) for k in (1, 2, 3)])
BONE_NAMES = list(BONES)
BI = {b: i for i, b in enumerate(BONE_NAMES)}
JOINTS = np.array([joint(V, BONES[b][1]) for b in BONE_NAMES])


def J(name):
    return JOINTS[BI[name]]


def _skin():
    owner = {m: BI[b] for b in BONES for m in BONES[b][2]}

    def find(m):
        while m not in owner:
            m = RIG["bones"][m]["parent"]
        return owner[m]

    w = np.zeros((len(V), len(BONE_NAMES)))
    for m, pairs in WEIGHTS.items():
        if m in RIG["bones"]:
            k = find(m)
            for i, x in pairs:
                w[i, k] += x
    cloth = ("body", "helper-tights", "helper-skirt", "helper-genital")
    for g in VM:  # eyes, lashes, teeth and tongue ride rigidly on the head
        if g not in cloth and not g.startswith("joint"):
            w[VM[g]] = 0
            w[VM[g], BI["head"]] = 1
    w[w.sum(1) == 0, BI["hips"]] = 1
    return w / w.sum(1, keepdims=True)


SKIN = _skin()


# ---------------------------------------------------------------- morph targets
def _t(*pairs):
    return morph(sum(w * target(n) for n, w in pairs))


def head_morphs():
    e = _EXPR
    return {
        "blinkL": morph(target(e + "eye-left-closure")),
        "blinkR": morph(target(e + "eye-right-closure")),
        "smile": _t((e + "mouth-corner-puller", 0.8), (e + "mouth-elevation", 0.12)),
        "sad": _t((e + "mouth-depression", 0.7), (e + "eyebrows-left-inner-up", 0.7), (e + "eyebrows-right-inner-up", 0.7)),
        "mouthOpen": _t((e + "mouth-open", 0.7)),
        "pout": _t((e + "mouth-pursing", 0.6), (e + "mouth-protusion", 0.35)),
        "browUp": _t((e + "eyebrows-left-up", 1), (e + "eyebrows-right-up", 1)),
        "browDown": _t((e + "eyebrows-left-down", 0.8), (e + "eyebrows-right-down", 0.8)),
        "wide": _t((e + "eye-left-opened-up", 0.6), (e + "eye-right-opened-up", 0.6)),
        "f_eyeSize": morph(both("eyes/{}-eye-scale-incr") * 0.6),
        "f_eyeTilt": morph(both("eyes/{}-eye-corner1-up") * 0.9),
        "f_noseWidth": _t(("nose/nose-scale-horiz-incr", 0.7), ("nose/nose-nostrils-width-incr", 0.6)),
        "f_noseLength": _t(("nose/nose-scale-vert-incr", 0.6), ("nose/nose-scale-depth-incr", 0.5)),
        "f_noseBridge": _t(("nose/nose-hump-incr", 0.8), ("nose/nose-greek-incr", 0.4)),
        "f_lips": _t(("mouth/mouth-upperlip-volume-incr", 0.8), ("mouth/mouth-lowerlip-volume-incr", 0.8),
                     ("mouth/mouth-upperlip-height-incr", 0.5), ("mouth/mouth-lowerlip-height-incr", 0.5)),
        "f_mouthWidth": _t(("mouth/mouth-scale-horiz-incr", 0.7)),
        "f_jaw": _t(("head/head-square", 0.7), ("chin/chin-width-incr", 0.5)),
        "f_round": _t(("head/head-round", 0.7), ("head/head-fat-incr", 0.5)),
        "f_cheek": morph(both("cheek/{}-cheek-bones-incr") * 0.8),
        "f_elf": morph(both("ears/{}-ear-shape-pointed") + both("ears/{}-ear-scale-vert-incr")),
    }


def _rejoint(d):
    """Remove the part of a body morph that would move joint centres, so a single rig
    and pose library work for every shape."""
    jd = np.array([d[RIG["joints"][RIG["bones"][BONES[b][1]]["head"]]].mean(0) for b in BONE_NAMES])
    return d - SKIN @ jd


def shape_morphs():
    avg = target(_U + "averageweight")
    male = sum(target(f"macrodetails/{r}-male-young") - target(f"macrodetails/{r}-female-young") for r in ("caucasian", "african", "asian")) / 3
    male = male + target("macrodetails/universal-male-young-averagemuscle-averageweight") - avg
    body = 1 - smooth(_NECK[1] - 0.9, _NECK[1] + 0.1, RAW[:, 1])
    on = np.zeros(len(V))
    on[VM["body"]] = body[VM["body"]]

    def make(d):
        return relax(_rejoint(morph(d)), on, 14) * body[:, None]
    return {
        "s_curvy": make((target(_U + "maxweight") - avg) * 1.0),
        "s_slim": make((target(_U + "minweight") - avg) * 0.6),
        "s_straight": make(male * 0.62),
    }


def _coverage():
    """(height, armT) per vertex. armT: 0 shoulder, 1 elbow, 2 wrist, >2 hand, negative
    off the arm. Garments use this pair to hide whatever they cover."""
    arm_t = np.full(len(V), -0.25)
    for s in "LR":
        a, b, c = J("upperArm" + s), J("foreArm" + s), J("hand" + s)
        cols = [i for i, n in enumerate(BONE_NAMES) if n.endswith(s) and not any(k in n for k in ("clav", "Leg", "foot", "toes"))]
        t1 = (V - a) @ (b - a) / ((b - a) @ (b - a))
        t2 = 1 + (V - b) @ (c - b) / ((c - b) @ (c - b))
        t = np.where(t1 < 1, t1, np.maximum(t2, 1))
        on = SKIN[:, cols].sum(1) > 0.02
        arm_t[on] = np.maximum(t[on], -0.25)
    return np.stack([V[:, 1], arm_t], 1)


COV = _coverage()


def triangles(groups):
    """(tri vertex ids, tri uv ids) for one or more base-mesh groups."""
    groups = [groups] if isinstance(groups, str) else groups
    t, u = [], []
    for i in np.where(np.isin(GROUPS, groups))[0]:
        f, q = FACES[i], FACES_UV[i]
        for k in range(1, len(f) - 1):
            t.append((f[0], f[k], f[k + 1]))
            u.append((q[0], q[k], q[k + 1]))
    return np.array(t), np.array(u)
