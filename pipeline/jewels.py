"""Eyewear with clear lenses, and piercings. They belong to every world, not to one collection.

Glasses stay rigid: the front moves as one piece with the bridge of the nose, and only the arms bend towards
the ears, so a face slider or another world's art style never warps a lens. Piercings follow the exact spot
of skin they go through, expressions included, without being stretched."""
import numpy as np

from garments import G, garment, pair
from geom import BODY_N, finish, gem, grid_tris, merge, ray, skin_near, smooth, sphere, tube, SM
from mhbase import EYE_C, SKIN, V, VM, district, head_morphs

_ids = VM["body"]
_HM = head_morphs()
FACE_KEYS = ["f_noseLength", "f_noseBridge", "f_eyeSize", "f_round", "f_cheek", "f_jaw", "f_elf"]
BRIDGE = np.array([0, 1.622, 0.156])


def near(p, field, soft=0.006, k=10):
    """A skin displacement field read at free points."""
    d = np.linalg.norm(V[_ids][None] - np.atleast_2d(p)[:, None], axis=2)
    i = np.argsort(d, 1)[:, :k]
    q = np.take_along_axis(d, i, 1)
    w = np.exp(-((q - q[:, :1]) / soft) ** 2)
    return (field[_ids][i] * (w / w.sum(1, keepdims=True))[..., None]).sum(1)


# ---------------------------------------------------------------- glasses
LENS_C = np.array([0.0405, 1.6325])
HINGE = np.array([0.0795, 1.6440, 0.1390])
EAR = np.array([0.0925, 1.6490, 0.0120])


def front_z(x):
    """Depth of the frame front: clear of the longest lashes, gently wrapped around the face."""
    return 0.1600 - 2.4 * np.asarray(x) ** 2


def _front_fit():
    """The district face is larger. Scale and move the whole front by the best uniform match."""
    a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    p = np.concatenate([np.stack([s * (LENS_C[0] + 0.030 * np.cos(a)), LENS_C[1] + 0.02 * np.sin(a), front_z(LENS_C[0] + 0.030 * np.cos(a))], 1) for s in (1, -1)])
    d = p + district(p)
    c, e = p.mean(0), d.mean(0)
    s = np.ptp(d[:, 0]) / np.ptp(p[:, 0]), np.ptp(d[:, 1]) / np.ptp(p[:, 1])
    return c, e + [0, 0, 0.0035], np.array([s[0], (s[0] + s[1]) / 2, 1.0])


_C, _E, _S = _front_fit()


def worn_morphs(p):
    """Rigid front, arms that blend to wherever the ear goes."""
    t = smooth(0.0, 1.0, np.clip((HINGE[2] - p[:, 2]) / (HINGE[2] - EAR[2]), 0, 1))[:, None]
    side = np.sign(p[:, :1])
    front = _E + (p - _C) * _S - p
    h = HINGE * [1, 1, 1]
    # the arms keep their thickness: they are translated, never scaled
    hinge = np.where(side > 0, _E + (h - _C) * _S - h, (_E + (h * [-1, 1, 1] - _C) * _S - h * [-1, 1, 1]))
    ear = np.where(side > 0, district(EAR[None])[0], district((EAR * [-1, 1, 1])[None])[0])
    arm = np.abs(p[:, 0]) > HINGE[0] - 0.0015
    out = {"district": np.where((arm & (p[:, 2] < HINGE[2] + 0.001))[:, None], hinge * (1 - t) + ear * t, front)}
    for k in FACE_KEYS:
        b = near(BRIDGE, _HM[k])[0] * [0, 1, 1]
        if k == "f_eyeSize":
            b = np.array([0, 0, 0.0016])
        e = near(EAR + [0.004, 0, 0.006], _HM[k], 0.02)[0] * ([1, 0.25, 0] if k == "f_elf" else [1, 1, 0])
        out[k] = b * (1 - t) + e * [1, 1, 1] * t * np.concatenate([side, np.ones((len(p), 2))], 1)
    return out


def part(name, parts, kind, zone):
    p, t = merge(parts)
    return finish(name, p, t, kind, zone, w="head", morphs=worn_morphs(p))


def both(parts):
    """Mirror (points, triangles) to the other side of the face."""
    return parts + [(p * [-1, 1, 1], np.asarray(t)[:, ::-1]) for p, t in parts]


def superellipse(rx, ry, n=2.0, count=72, skew=0.0, lift=0.0, drop=0.0):
    """Lens outline around the pupil. skew raises the outer corner, drop widens the bottom."""
    a = np.linspace(0, 2 * np.pi, count, endpoint=False)
    c, s = np.cos(a), np.sin(a)
    x, y = rx * np.sign(c) * np.abs(c) ** (2 / n), ry * np.sign(s) * np.abs(s) ** (2 / n)
    y = y + skew * (x / rx) * (0.5 + 0.5 * y / ry) + lift * np.exp(-((x - rx) / (0.42 * rx)) ** 2) * (y > 0)
    x = x * (1 - drop * (y / ry))
    return np.stack([x, y], 1)


def to_face(o, cx=LENS_C[0], cy=LENS_C[1]):
    x = cx + o[:, 0]
    return np.stack([x, cy + o[:, 1], front_z(x)], 1)


def rounded(points, r=0.004, n=8):
    """Closed polygon with softened corners."""
    P, out = np.asarray(points, float), []
    for i in range(len(P)):
        a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]
        u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        t = np.linspace(0, 1, n)[:, None]
        out.append((b + u * r) * (1 - t) ** 2 + b * 2 * t * (1 - t) + (b + v * r) * t ** 2)
    q = np.concatenate(out)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([q, q[:1]]), axis=0), axis=1))]
    g = np.linspace(0, s[-1], 80, endpoint=False)
    return np.stack([np.interp(g, s, np.r_[q[:, k], q[0, k]]) for k in (0, 1)], 1)


def lens(o):
    """A shallow dome filling the outline."""
    n, rows = len(o), 7
    s = np.linspace(1, 0, rows)
    c = o.mean(0)
    p = np.concatenate([to_face(c + (o - c) * k) + [0, 0, 0.0022 * (1 - k ** 2)] for k in s])
    idx = np.arange(rows * n).reshape(rows, n)
    T = []
    for r in range(rows - 1):
        a, b = idx[r], idx[r + 1]
        a1, b1 = np.roll(a, -1), np.roll(b, -1)
        T += [np.stack([a, a1, b1], 1), np.stack([a, b1, b], 1)]
    return p, np.concatenate(T)


def rim(o, r, flat=1.0, sides=8):
    p = to_face(o)
    return tube(p, r, sides, closed=True, flat=flat, up=np.tile([0, 0, 1.0], (len(p), 1)))[:2]


def bridge(o, r, y=0.004, arch=0.004, flat=1.0):
    """From one lens to the other, resting on the nose."""
    i = np.argmin(np.abs(o[:, 1] - y) + 10 * np.maximum(o[:, 0] - (o[:, 0].min() + 0.006), 0))
    e = to_face(o)[i]
    t = np.linspace(-1, 1, 17)
    p = np.stack([t * e[0], e[1] + arch * (1 - t ** 2), front_z(e[0]) + (0.1625 - front_z(e[0])) * (1 - t ** 2)], 1)
    return tube(p, r, 8, flat=flat, up=np.tile([0, 0, 1.0], (17, 1)))[:2]


def arm_path(start, n=60):
    """Hinge to ear, then down behind it. Runs just outside the temple."""
    K = np.array([start, HINGE + [0.0005, start[1] - HINGE[1], -0.006], [0.0862, (start[1] + EAR[1]) / 2, 0.095], [0.0915, 1.6500, 0.050], EAR, [0.0850, 1.6360, -0.0040], [0.0790, 1.6240, -0.0060]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))]
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(s / s[-1], K)(np.linspace(0, 1, n))


def arm(o, r, tall=1.0, y=None):
    """tall stretches the section vertically for acetate arms."""
    q = to_face(o)
    e = q[np.argmax(o[:, 0] + (0 if y is None else -20 * np.abs(o[:, 1] - y)))]
    p = arm_path(e)
    if tall == 1.0:
        return tube(p, r, 8)[:2]
    k = np.linspace(0, 1, len(p))
    h = r * (tall * (1 - 0.55 * smooth(0.05, 0.6, k)))
    return tube(p, h, 10, flat=r / h, up=np.tile([1.0, 0, 0], (len(p), 1)))[:2]


def pads(o):
    """Little nose pads for the wire frames."""
    c = np.array([0.0105, 1.6180, 0.1515])
    e = to_face(o)
    i = np.argmin(np.linalg.norm(e - (c + [0.003, 0, 0]), axis=1))
    return [sphere(c, 0.0030, 10, 8, (0.45, 1.25, 0.8)), tube(np.linspace(e[i], c, 5), 0.0005, 5)[:2]]


def frame(o, r, metal=True, tall=1.0, flat=1.0, by=0.004, arch=0.004, ay=None, extra=(), arms=True):
    kind = "silver" if metal else "vinyl"
    f = both([rim(o, r, flat)]) + [bridge(o, r * (1.0 if metal else 1.15), by, arch)]
    a = both([arm(o, r if metal else r * 0.62, tall, ay)] + (pads(o) if metal else [])) if arms else both(pads(o))
    return [part("frame", f + list(extra), kind, 0), part("arms", a, kind, 1), part("lens", both([lens(o)]), "clear", 2)]


def _spiral(c, r0, r1, a0, turns, n=34):
    a = a0 + np.linspace(0, 1, n) * turns * 2 * np.pi
    r = r0 + (r1 - r0) * np.linspace(0, 1, n) ** 0.8
    return np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)], 1)


@garment("swirl-rectangles")
def _():
    """Silver rectangles. Each arm is open silverwork: scrolls curling away from each other with a gem in every curl."""
    o = superellipse(0.0305, 0.0185, 6.5, 96)
    f = both([rim(o, 0.00135)]) + [bridge(o, 0.0013, 0.006, 0.0035)]
    e = to_face(o)[np.argmax(o[:, 0] - 20 * np.abs(o[:, 1] - 0.008))]
    path = arm_path(e, 200)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    at = lambda u: np.stack([np.interp(u, s, path[:, k]) for k in range(3)], -1)

    def flat_on(q):
        """(along, up) in metres -> on the outside of the arm."""
        p = at(q[:, 0])
        return p + np.stack([0 * q[:, 0], q[:, 1], 0 * q[:, 0]], 1)
    L0, L1 = 0.010, 0.078  # where the silverwork sits
    silver, stones = [], []
    # end piece at the corner, then two fine rails that open around the scrolls and close again
    u = np.linspace(0, L0 + 0.002, 14)
    silver.append(tube(at(u), 0.0019 - 0.0004 * u / L0, 8)[:2])
    u = np.linspace(L0, L1, 60)
    k = (u - L0) / (L1 - L0)
    h = 0.0090 * np.sin(np.pi * np.clip(k, 0, 1)) ** 0.45 * (1 - 0.30 * k)
    for g in (1, -1):
        silver.append(tube(flat_on(np.stack([u, g * h], 1)), 0.00095, 6)[:2])
    n = 4
    for i in range(n):
        c = L0 + (L1 - L0) * (i + 0.62) / (n + 0.25)
        r = 0.0068 * (1 - 0.09 * i)
        g = 1 if i % 2 == 0 else -1
        q = _spiral((c, 0), r, 0.0021, -g * np.pi / 2, -g * 1.45, 46)
        silver.append(tube(flat_on(q), np.linspace(0.00115, 0.00075, 46), 6)[:2])
        if i < n - 1:  # the tail that flows into the next scroll
            c2 = L0 + (L1 - L0) * (i + 1.62) / (n + 0.25)
            t = np.linspace(0, 1, 16)
            silver.append(tube(flat_on(np.stack([c + (c2 - c) * t, -g * r + 2 * g * 0.95 * r * smooth(0, 1, t)], 1)), 0.0009, 6)[:2])
        m = flat_on(np.array([[c, 0]]))[0]
        stones.append(gem(m + [0.0002, 0, 0], 0.0031 - 0.00022 * i, 8, 0.75, (1, 0, 0.12)))
        silver.append(sphere(m - [0.0004, 0, 0], 0.0028, 10, 6, (0.35, 1, 1)))
        for w in (-1, 1):
            b = flat_on(np.array([[c + 0.0085, w * 0.0058 * (1 - 0.1 * i)]]))[0]
            stones.append(gem(b, 0.0013, 6, 0.8, (1, 0, 0)))
    stones.append(gem(e + [0.0018, 0, 0.0012], 0.0024, 8, 0.7, (0.6, 0, 1)))
    u = np.linspace(L1 - 0.001, s[-1], 40)
    silver.append(tube(at(u), 0.0013 + 0.0007 * smooth(0.05, 0.10, u - L1), 8)[:2])
    return [part("frame", f + both(silver + pads(o)), "silver", 0), part("gems", both(stones), "gem", 1), part("lens", both([lens(o)]), "clear", 2)], {"hide": []}


@garment("round-wires")
def _():
    return frame(superellipse(0.0275, 0.0262), 0.0012, arch=0.0050, ay=0.004), {"hide": []}


@garment("cat-eyes")
def _():
    o = superellipse(0.0305, 0.0185, 2.15, 84, skew=0.0055, lift=0.0)
    o[:, 1] += 0.0105 * smooth(-0.004, 0.0305, o[:, 0]) ** 1.6 * smooth(-0.004, 0.010, o[:, 1])
    o[:, 0] += 0.0030 * smooth(0.010, 0.030, o[:, 0]) * smooth(0.004, 0.020, o[:, 1])
    ms = frame(o, 0.0028, False, tall=3.0, flat=0.7, by=0.003, arch=0.0022, ay=0.016)
    e = to_face(o)[np.argmax(o[:, 0] - 20 * np.abs(o[:, 1] - 0.016))]
    g = [gem(e + [-0.0010 - 0.0040 * i, 0.0016 - 0.0012 * i, 0.0024 + 0.0014 * i], 0.0014 - 0.0002 * i, 8, 0.7) for i in range(3)]
    p, t = merge(both(g))
    return ms + [finish("sparkle", p, t, "crystal", 2, w="head", morphs=worn_morphs(p))], {"hide": []}


@garment("big-squares")
def _():
    return frame(superellipse(0.0320, 0.0255, 4.2, 84, drop=0.05), 0.0030, False, tall=3.4, flat=0.7, by=0.006, arch=0.0018, ay=0.012), {"hide": []}


@garment("aviators")
def _():
    o = superellipse(0.0310, 0.0255, 2.7, 84, drop=-0.02)
    o[:, 0] -= 0.004 * np.minimum(o[:, 1] / 0.0255, 0) * -1
    o[:, 1] += -0.0035 * np.exp(-((o[:, 0] - 0.008) / 0.02) ** 2) * (o[:, 1] < 0)
    q = to_face(o)
    i = np.argmin(np.abs(o[:, 0] + 0.017) + 10 * (o[:, 1] < 0))
    t = np.linspace(-1, 1, 15)
    bar = np.stack([t * q[i, 0], q[i, 1] + 0 * t, front_z(q[i, 0]) + (0.1610 - front_z(q[i, 0])) * (1 - t ** 2)], 1)
    return frame(o, 0.0012, arch=0.0030, by=0.004, ay=0.013, extra=[tube(bar, 0.0012, 8)[:2]]), {"hide": []}


@garment("browlines")
def _():
    o = superellipse(0.0300, 0.0205, 3.2, 96, lift=0.0015)
    ms = frame(o, 0.0011, arch=0.0035, by=0.008, ay=0.012)
    top = o[o[:, 1] > 0.0035]
    top = top[np.argsort(top[:, 0])]
    k = np.linspace(0, 1, len(top))
    p = to_face(top)
    brow = tube(p, 0.0036 * np.sin(np.pi * np.clip(k, 0.03, 0.97)) ** 0.35, 10, flat=0.7, up=np.tile([0, 0, 1.0], (len(p), 1)))[:2]
    ms[1] = part("arms", both([arm(o, 0.0019, 2.6, 0.012), brow] + pads(o)[:1]), "vinyl", 1)
    return ms, {"hide": []}


@garment("slim-ovals")
def _():
    return frame(superellipse(0.0285, 0.0150, 2.2), 0.0013, arch=0.0040, by=0.003, ay=0.002), {"hide": []}


@garment("rimless-hex")
def _():
    a = np.arange(6) * np.pi / 3
    o = rounded(np.stack([0.0315 * np.cos(a), 0.0245 * np.sin(a)], 1), 0.0035)
    q = to_face(o)
    screws = [sphere(q[np.argmin(np.abs(o[:, 0] - x) + 5 * np.abs(o[:, 1] - 0.001))] + [d, 0, 0.0010], 0.0011, 8, 6) for x, d in ((0.0310, -0.0025), (-0.0310, 0.0025))]
    ms = [part("edge", both([rim(o, 0.00035)] + screws) + [bridge(o, 0.0011, 0.001, 0.0050)], "silver", 0), part("arms", both([arm(o, 0.0011, 1.0, 0.001)] + pads(o)), "silver", 1), part("lens", both([lens(o)]), "clear", 2)]
    return ms, {"hide": []}


@garment("sweethearts")
def _():
    a = np.linspace(0, 2 * np.pi, 90, endpoint=False)
    o = np.stack([16 * np.sin(a) ** 3, 13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)], 1) * [0.00192, 0.00172] + [0, 0.0040]
    from scipy.ndimage import gaussian_filter1d
    o = gaussian_filter1d(o, 1.2, axis=0, mode="wrap")
    return frame(o, 0.0026, False, tall=2.8, flat=0.75, by=0.010, arch=0.0010, ay=0.012), {"hide": []}


# ---------------------------------------------------------------- piercings
def face_at(x, y):
    """Point and outward direction of the skin, seen from the front."""
    # the lips have seams a single ray can slip through, so look at a few spots around it
    z = [ray(np.array([x + a, y + b, 0.0]), np.array([0, 0, 1.0])) for a, b in ((0, 0), (4e-4, 3e-4), (-4e-4, 3e-4), (3e-4, -4e-4), (-3e-4, -4e-4))]
    p = np.array([x, y, np.nanmedian(z)])
    i = _ids[np.argsort(np.linalg.norm(V[_ids] - p, axis=1))[:5]]
    n = BODY_N[i].mean(0)
    return p, n / np.linalg.norm(n)


def through(name, parts, kind, zone, spot, w="head"):
    """Moves with one spot of skin, whatever the face does, and keeps its own shape."""
    p, t = merge(parts)
    mo = {"district": np.tile(district(np.atleast_2d(spot))[0], (len(p), 1))}
    for k, f in {**SM, **(_HM if w == "head" else {})}.items():
        d = near(spot, f)[0]
        if np.abs(d).max() > 1e-5:
            mo[k] = np.tile(d, (len(p), 1))
    return finish(name, p, t, kind, zone, w=np.repeat(skin_near(np.atleast_2d(spot)), len(p), 0) if w is None else w, morphs=mo)


def ring(c, r, wire, axis, gap=0.0, start=0.0, n=40):
    """axis is the direction you look through the ring."""
    z = np.asarray(axis, float) / np.linalg.norm(axis)
    x = np.cross([0, 1.0, 0], z); x /= np.linalg.norm(x)
    y = np.cross(z, x)
    a = start + np.linspace(gap / 2, 2 * np.pi - gap / 2, n, endpoint=gap > 0)
    p = c + r * (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y)
    return tube(p, wire, 8, closed=gap == 0)[:2], p


@garment("nose-stud")
def _():
    p, n = face_at(0.0152, 1.5965)
    return [through("cup", [sphere(p + n * 0.0002, 0.0020, 10, 7)], "silver", 0, p), through("stone", [gem(p + n * 0.0012, 0.0022, 8, 0.7, n)], "gem", 1, p)], {"hide": []}


@garment("nose-ring")
def _():
    p, n = face_at(0.0150, 1.5930)
    c = p + [-0.0010, -0.0030, 0.0004]
    out = np.array([n[0], 0, n[2]]) / np.hypot(n[0], n[2])
    r, _q = ring(c, 0.0054, 0.0008, np.cross(out, [0, 1.0, 0]))
    return [through("ring", [r], "silver", 0, p)], {"hide": []}


@garment("septum-clicker")
def _():
    s = np.array([0, 1.5880, 0.1605])
    r, q = ring(s + [0, -0.0030, 0.0005], 0.0060, 0.00075, (0, -0.15, 1.0))
    g = [gem(s + [0.0060 * np.sin(a), -0.0030 - 0.0060 * np.cos(a), 0.0014], 0.00115 if a else 0.0015, 8, 0.7) for a in (-0.95, -0.48, 0, 0.48, 0.95)]
    return [through("ring", [r], "silver", 0, s), through("stones", g, "gem", 1, s)], {"hide": []}


@garment("brow-barbell")
def _():
    a, na = face_at(0.0510, 1.6785)
    b, nb = face_at(0.0535, 1.6640)
    m = (a + b) / 2
    t = np.linspace(0, 1, 12)[:, None]
    bar = (a + na * 0.0008) * (1 - t) + (b + nb * 0.0008) * t - (na + nb) / 2 * np.sin(np.pi * t) * 0.0012
    return [through("bar", [tube(bar, 0.0006, 6)[:2], sphere(a + na * 0.0014, 0.0022, 12, 8)], "silver", 0, m), through("ball", [sphere(b + nb * 0.0014, 0.0022, 12, 8)], "gem", 1, m)], {"hide": []}


@garment("lip-ring")
def _():
    p, n = face_at(0.0095, 1.5640)
    r, _q = ring(p + [0.0006, 0, 0.0035], 0.0066, 0.0009, (0.8, 0, -0.6))
    return [through("ring", [r], "silver", 0, p)], {"hide": []}


@garment("labret-stud")
def _():
    p, n = face_at(0.0, 1.5535)
    return [through("cup", [sphere(p + n * 0.0004, 0.0019, 12, 8)], "silver", 0, p), through("stone", [gem(p + n * 0.0016, 0.0022, 8, 0.7, n)], "gem", 1, p)], {"hide": []}


@garment("beauty-stud")
def _():
    p, n = face_at(0.0190, 1.5850)
    return [through("cup", [sphere(p - n * 0.0010, 0.0015, 10, 7)], "silver", 0, p), through("stone", [gem(p - n * 0.0004, 0.0020, 8, 0.7, n)], "gem", 1, p)], {"hide": []}


def ear_edge(y):
    """Outer rim of the left ear at a height."""
    e = V[_ids]
    e = e[(e[:, 0] > 0.088) & (np.abs(e[:, 1] - y) < 0.007) & (e[:, 2] < 0.06)]
    w = np.exp(-(((e[:, 1] - y) / 0.004) ** 2) + (e[:, 0] - e[:, 0].max()) / 0.002)
    return (e * w[:, None]).sum(0) / w.sum()


def mirrored(ms):
    """Ear pieces come in pairs. The face morphs are symmetric, so mirroring them is exact."""
    return pair(ms), {"hide": []}


@garment("helix-hoops")
def _():
    ms = []
    for y in (1.6130, 1.6215, 1.6300):
        e = ear_edge(y)
        r, _q = ring(e - [0.0012, 0, 0.0006], 0.0044, 0.00068, (0.25, 1.0, 0.25))
        ms.append(through("hoop", [r], "silver", 0, e))
    return mirrored(ms)


@garment("industrial-bar")
def _():
    a, b = ear_edge(1.6380) + [0.0016, 0.001, 0], ear_edge(1.6200) + [0.0022, 0, -0.002]
    a = a + [0, 0.002, 0.008]
    ms = [through("bar", [tube(np.linspace(a, b, 4), 0.0008, 8)[:2], sphere(a, 0.0019, 12, 8)], "silver", 0, (a + b) / 2), through("ball", [sphere(b, 0.0019, 12, 8)], "gem", 1, (a + b) / 2)]
    return mirrored(ms)


@garment("lobe-trio")
def _():
    ms = []
    for i, y in enumerate((1.5895, 1.5975, 1.6050)):
        e = ear_edge(y) + [0.0004, 0, 0.0012]
        n = np.array([0.92, 0, 0.38])
        r = 0.0024 - 0.0004 * i
        ms += [through("cup", [sphere(e, r * 0.95, 10, 7)], "silver", 0, e), through("stone", [gem(e + n * r * 0.5, r, 8, 0.7, n)], "gem", 1, e)]
    return mirrored(ms)


NAVEL = 1.0780


@garment("navel-gem")
def _():
    p, n = face_at(0, NAVEL)
    a, b = p + [0, 0.0075, 0.0030], p + [0, -0.0060, 0.0040]
    return [through("bar", [tube(np.linspace(a, b, 6) - [[0, 0, 0.0005]] * 6, 0.0009, 6)[:2], sphere(a, 0.0030, 14, 9), sphere(b, 0.0050, 14, 9, (1, 1, 0.6))], "silver", 0, p, None),
            through("stone", [gem(b + [0, 0, 0.0018], 0.0047, 10, 0.6)], "gem", 1, p, None)], {"hide": []}


@garment("navel-star")
def _():
    p, n = face_at(0, NAVEL)
    a, b = p + [0, 0.0075, 0.0030], p + [0, -0.0050, 0.0040]
    links = []
    for i in range(2):
        r, _q = ring(b + [0, -0.0050 - 0.0034 * i, 0.0006], 0.0021, 0.00045, (1.0, 0, 0) if i % 2 else (0, 0, 1.0), n=18)
        links.append(r)
    c = b + [0, -0.0190, 0.0022]
    k = np.arange(10)
    q = np.where(k % 2 == 0, 0.0078, 0.0034)
    edge = c + np.stack([np.sin(k * np.pi / 5) * q, np.cos(k * np.pi / 5) * q, 0 * q], 1)
    P = []
    for i in range(10):
        P += [c + [0, 0, 0.0024], edge[(i + 1) % 10], edge[i], c - [0, 0, 0.0010], edge[i], edge[(i + 1) % 10]]
    star = through("star", [(np.array(P), np.arange(60).reshape(-1, 3))], "silver", 0, p, None)
    chain = through("bar", [tube(np.linspace(a, b, 6) - [[0, 0, 0.0005]] * 6, 0.0009, 6)[:2], sphere(a, 0.0030, 14, 9)] + links, "silver", 0, p, None)
    for m in (star, chain):
        m.attrs["sway"] = smooth(0.004, 0.03, b[1] - m.p[:, 1]) * 0.10
    return [chain, star, through("stone", [gem(b, 0.0040, 10, 0.7)], "gem", 1, p, None)], {"hide": []}
