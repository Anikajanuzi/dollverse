"""Small things that finish an outfit: hats, hair ornaments, belts, bracelets, scarves, bags and props.
Every piece is modelled in a local frame (x right, y up, z towards the viewer) and then placed."""
import numpy as np
from scipy.ndimage import gaussian_filter1d

from garments import BAG_AT, G, HEAD_C, bag, collar, crown_ring, earrings, garment, held, lobe, necklace, pair, rbox, ring_points
from geom import Shell, finish, gem, grid_tris, merge, ray, skin_near, smooth, sphere, tube
from hair import scalp
from holds import palm
from jewels import ear_edge, face_at, front_z, ring, worn_morphs
from mhbase import EYE_C, J, V, VM

PI2 = 2 * np.pi
NO = {"hide": []}


# ---------------------------------------------------------------- shapes in the local frame
def loft(rows, wrap=True):
    """rows: (n rings, m points, 3)."""
    R = np.asarray(rows)
    n, m = R.shape[:2]
    return R.transpose(1, 0, 2).reshape(-1, 3), grid_tris(m, n, wrap)


def star2(r, k=0.42, n=5):
    a = np.arange(2 * n) * np.pi / n
    q = np.where(np.arange(2 * n) % 2 == 0, r, r * k)
    return np.stack([np.sin(a) * q, np.cos(a) * q], 1)


def heart2(r, n=40):
    a = np.linspace(0, PI2, n, endpoint=False)
    return np.stack([16 * np.sin(a) ** 3, 13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a) + 2.5], 1) * r / 16


def pillow(o, depth, rows=6, back=1.0):
    """A closed outline puffed into a soft solid."""
    o = np.asarray(o, float); c = o.mean(0)
    P = []
    for s in (1, -1):
        for k in (np.linspace(0, 1, rows) if s == 1 else np.linspace(1, 0, rows)[1:]):
            q = c + (o - c) * max(k, 1e-3)
            P.append(np.column_stack([q, np.full(len(o), s * depth * (1 if s == 1 else back) * np.sqrt(max(1 - k ** 2.4, 0)))]))
    p, t = loft(P)
    return p, t[:, ::-1]


def facet(o, depth):
    """Outline raised to a sharp point, flat shaded."""
    n, P = len(o), []
    r = np.column_stack([o, np.zeros(n)])
    for i in range(n):
        P += [[0, 0, depth], r[(i + 1) % n], r[i], [0, 0, -depth * 0.6], r[i], r[(i + 1) % n]]
    return np.array(P, float), np.arange(6 * n).reshape(-1, 3)


def bow(w, h, tail=0.0, puff=0.42, droop=0.12):
    """Two gathered loops, a knot and optional tails. Folds run out from the knot."""
    out = []
    u = np.linspace(0, 1, 22)
    a = np.linspace(0, PI2, 40, endpoint=False)
    prof = h * (0.20 + 0.80 * smooth(0, 0.62, u)) * np.sqrt(np.clip(1 - np.clip((u - 0.72) / 0.29, 0, 1) ** 2.6, 0, 1)) + 1e-4
    for s in (1, -1):
        rows = []
        for i, k in enumerate(u):
            fold = 1 + 0.20 * (1 - k) ** 1.3 * np.cos(a * 7)
            thick = puff * (0.45 + 0.9 * np.sin(np.pi * min(k * 0.95 + 0.08, 1)))
            rows.append(np.stack([s * w * k + 0 * a, prof[i] * np.sin(a) * fold - droop * w * k ** 2, prof[i] * thick * np.cos(a) * fold], 1))
        p, t = loft(rows)
        out.append((p, t if s == -1 else t[:, ::-1]))
    out.append(sphere((0, 0, h * 0.10), h * 0.34, 16, 10, (0.85, 1.05, 0.9)))
    if tail:
        t = np.linspace(0, 1, 18)
        v = np.linspace(-1, 1, 7)
        for s in (1, -1):
            wd = h * (0.18 + 0.32 * t)
            rows = [np.stack([s * (0.10 * w + 0.42 * w * k ** 0.8) + v * wd[i], -tail * k + (0.10 * tail * np.abs(v) if i == 17 else 0) - 0 * v,
                              -0.02 * h + h * 0.10 * np.sin(k * 7 + s) + h * 0.07 * np.cos(v * np.pi) * (0.4 + k)], 1) for i, k in enumerate(t)]
            out.append(loft(rows, False))
    return out


def butterfly(r, lift=0.55):
    """(wings, body). Wings fold up towards the viewer."""
    W = []
    a = np.linspace(0, PI2, 34, endpoint=False)
    for cx, cy, rx, ry, rot in ((0.56, 0.36, 0.60, 0.40, 0.62), (0.42, -0.36, 0.42, 0.32, -0.75)):
        o = np.stack([rx * np.cos(a) * (1 + 0.10 * np.cos(3 * a)), ry * np.sin(a)], 1)
        c, s = np.cos(rot), np.sin(rot)
        o = o @ np.array([[c, s], [-s, c]]) + [cx, cy]
        p, t = pillow(o * r, 0.035 * r, 4)
        for g in (1, -1):
            q = p.copy()
            q[:, 2] += lift * np.abs(q[:, 0]) + 0.02 * r
            W.append((q * [g, 1, 1], t if g == 1 else t[:, ::-1]))
    b = [tube(np.stack([0 * a[:9], np.linspace(0.42, -0.46, 9) * r, 0.05 * r + 0 * a[:9]], 1), 0.075 * r * np.sin(np.linspace(0.25, 2.9, 9)) ** 0.6, 8)[:2], sphere((0, 0.48 * r, 0.06 * r), 0.09 * r, 10, 7)]
    for g in (1, -1):
        k = np.linspace(0, 1, 9)
        b.append(tube(np.stack([g * 0.30 * r * k, r * (0.50 + 0.42 * k ** 0.7), r * (0.08 + 0.16 * k)], 1), 0.018 * r, 5)[:2])
        b.append(sphere((g * 0.30 * r, 0.92 * r, 0.24 * r), 0.04 * r, 6, 5))
    return W, b


def put(parts, c, z, up=(0, 1.0, 0), roll=0.0):
    """Local frame to the doll: origin c, facing z."""
    z = np.asarray(z, float) / np.linalg.norm(z)
    x = np.cross(up, z); x /= np.linalg.norm(x)
    y = np.cross(z, x)
    M = np.stack([np.cos(roll) * x + np.sin(roll) * y, -np.sin(roll) * x + np.cos(roll) * y, z])
    return [(p @ M + c, t) for p, t in parts]


def on_hair(ph, el, off=0.022):
    c = scalp(ph, el, off)
    n = scalp(ph, el, off + 0.05) - c
    return c, n / np.linalg.norm(n)


def H(name, parts, kind, zone, **k):
    return finish(name, *merge(parts), kind, zone, w="head", torso=False, **k)


# ---------------------------------------------------------------- hats and headbands
@garment("royal-crown")
def _():
    a, base = crown_ring(0.86, 120, 0.020, tilt=0.10)
    ax = np.array([0, 0.97, -0.10])
    out = base - (HEAD_C + [0, 0.02, 0]); out[:, 1] = 0; out /= np.linalg.norm(out, axis=1, keepdims=True)
    big = np.abs(np.cos(a * 4)) ** 5
    small = np.abs(np.sin(a * 4)) ** 9
    h = 0.020 + 0.040 * big * (1 + 0.45 * np.exp(-(((a + np.pi) % PI2 - np.pi) / 0.4) ** 2)) + 0.016 * small
    top = base + ax * h[:, None] + out * (h * 0.32)[:, None]
    g = [tube(base, 0.0042, 8, closed=True)[:2], tube(base + ax * 0.013 + out * 0.003, 0.0024, 7, closed=True)[:2], tube(top, 0.0024, 7, closed=True)[:2]]
    s, pl = [], []
    for i in range(0, 120, 5):
        if h[i] > 0.030:
            g.append(tube(np.linspace(base[i], top[i], 5), 0.0015, 5)[:2])
    for i in range(0, 120, 15):
        tip = top[i] + ax * 0.004
        pl.append(sphere(tip, 0.0052, 12, 8))
        m = base[i] * 0.55 + top[i] * 0.45 + out[i] * 0.002
        s.append(gem(m, 0.0068 if i else 0.0095, 10, 0.6, out[i]))
        j = (i + 7) % 120
        pl.append(sphere(top[j] + ax * 0.003, 0.0034, 10, 7))
    for i in range(0, 120, 3):
        s.append(gem(base[i] + ax * 0.0065 + out[i] * 0.004, 0.0026, 6, 0.7, out[i]))
    return [H("crown", g, "gold", 0), H("stones", s, "gem", 1), H("pearls", pl, "pearl", 2)], NO


def hat_axes(tilt=(0.0, 0.0)):
    ax = np.array([tilt[0], 1.0, tilt[1]]); ax /= np.linalg.norm(ax)
    x = np.cross(ax, [0, 0, 1.0]); x /= np.linalg.norm(x)
    return np.stack([x, ax, np.cross(x, ax)])


def spun(c, M, R, Y, n=96, sq=(1.0, 1.10), f=None):
    """Surface of revolution, slightly longer front to back."""
    a = np.linspace(0, PI2, n, endpoint=False)
    p = np.stack([np.outer(np.sin(a), R) * sq[0], np.tile(Y, (n, 1)).astype(float), np.outer(np.cos(a), R) * sq[1]], -1)
    if f is not None:
        p = f(a, p)
    return p.reshape(-1, 3) @ M + c, grid_tris(n, len(R), True), p @ M + c


def dense(keys, n):
    k = np.asarray(keys, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(k, axis=0), axis=1))]
    u = np.linspace(0, s[-1], n)
    return np.stack([gaussian_filter1d(np.interp(u, s, k[:, i]), 1.1, mode="nearest") for i in (0, 1)], 1)


HAT_C = np.array([0, 1.7180, 0.0360])


@garment("bucket-hat")
def _():
    M = hat_axes((0.0, -0.10))
    k = dense([[0.001, 0.088], [0.060, 0.088], [0.092, 0.078], [0.106, 0.030], [0.1135, -0.004]], 26); k[0, 0] = 0.0005
    crown, t1, _g = spun(HAT_C, M, k[:, 0], k[:, 1])
    b = dense([[0.1135, -0.004], [0.134, -0.028], [0.156, -0.054]], 14)
    wave = lambda a, p: p + np.stack([0 * p[..., 0], 0.006 * np.sin(a * 3 + 0.6)[:, None] * smooth(0.108, 0.15, np.hypot(p[..., 0], p[..., 2])), 0 * p[..., 0]], -1)
    brim, t2, g = spun(HAT_C, M, b[:, 0], b[:, 1], f=wave)
    rows = [tube(g[:, j], 0.0009, 5, closed=True)[:2] for j in (4, 7, 10)]
    ms = [H("crown", [(crown, t1)], "cotton", 0), H("brim", [(brim, t2)], "cotton", 0), H("edge", [tube(g[:, -1], 0.0024, 8, closed=True)[:2], tube(g[:, 0] + [0, 0.004, 0], 0.0026, 8, closed=True)[:2]] + rows, "cotton", 1)]
    c = _g[2, 15] + (_g[2, 15] - HAT_C) * 0.03
    fl = [sphere((0.0075 * np.cos(q), 0.0075 * np.sin(q), 0), 0.0055, 10, 6, (1, 1, 0.35)) for q in np.arange(5) * PI2 / 5]
    n = c - HAT_C; n[1] = 0
    ms += [H("flower", put(fl, c, n), "vinyl", 1), H("eye", put([sphere((0, 0, 0.001), 0.0042, 10, 6, (1, 1, 0.6))], c, n), "gold", 2)]
    return ms, {"hide": [], "hat": 1.712}


@garment("star-cap")
def _():
    M = hat_axes((0.0, -0.06))
    k = dense([[0.001, 0.080], [0.045, 0.074], [0.086, 0.050], [0.106, 0.016], [0.110, -0.012]], 26); k[0, 0] = 0.0005
    seam = lambda a, p: p * (1 - 0.012 * np.exp(-(((a[:, None] * 6 / PI2) % 1 - 0.5) / 0.05) ** 2))[..., None]
    crown, t1, g = spun(HAT_C, M, k[:, 0], k[:, 1], n=120, f=seam)
    a = np.linspace(-1.02, 1.02, 40)
    rows = []
    for s in np.linspace(0, 1, 12):
        R = 0.1090 + 0.078 * s * np.cos(np.clip(a / 1.02, -1, 1) * np.pi / 2) ** 0.62
        rows.append(np.stack([np.sin(a) * R, -0.008 - 0.018 * s - 0.018 * np.abs(np.sin(a)) ** 2 * s - 0.010 * np.sin(a) ** 2, np.cos(a) * R * 1.10], 1) @ M + HAT_C)
    top = loft(rows, False)
    bill = [top, (top[0] - [0, 0.0028, 0], top[1][:, ::-1])]
    ms = [H("crown", [(crown, t1)], "cotton", 0), H("bill", bill, "cotton", 1),
          H("trim", [tube(rows[-1] - [0, 0.0014, 0], 0.0022, 7)[:2], sphere(HAT_C + M[1] * 0.081, 0.006, 12, 7, (1, 0.6, 1)), tube(g[:, -1], 0.0022, 7, closed=True)[:2]], "cotton", 1)]
    c = g[0, 16]
    s = put([facet(star2(0.021), 0.006)], c + [0, 0.004, 0.002], (0, 0.42, 1))
    return ms + [H("star", s, "gold", 2)], {"hide": [], "hat": 1.702}


def band(off=0.022, r=0.005, flat=0.5, lo=-0.05, y=0.0, n=60):
    """Alice band: ear to ear over the crown."""
    t = np.linspace(0, 1, n)
    e = np.where(t < 0.5, 1, -1)
    ph = np.where(e > 0, 1.42, -1.42)
    el = lo + (np.pi / 2 - lo) * (1 - np.abs(2 * t - 1))
    p = scalp(ph, el, off)
    for i in range(3):
        p[:, i] = gaussian_filter1d(p[:, i], 2.0, mode="nearest")
    p[:, 2] += y
    up = p - HEAD_C; up /= np.linalg.norm(up, axis=1, keepdims=True)
    return p, up, tube(p, r, 10, flat=flat, up=up)[:2]


@garment("cat-ears")
def _():
    p, up, b = band(0.021, 0.0048, 0.55)
    ms, fur, inn, st = [], [], [], []
    for s in (1, -1):
        c = p[int(np.argmin(np.abs(p[:, 0] - s * 0.052) + (p[:, 1] < 1.70)))]
        n = np.array([s * 0.12, 0.10, 1.0])
        o = np.array([[-0.030, 0], [-0.020, 0.030], [-0.003, 0.056], [0.003, 0.056], [0.020, 0.030], [0.030, 0]])
        k = np.linspace(0, 5, 34)
        q = np.stack([np.interp(k, range(6), o[:, i]) for i in (0, 1)], 1)
        q = np.vstack([q, np.stack([np.linspace(0.027, -0.027, 10), -0.004 * np.sin(np.linspace(0, np.pi, 10))], 1)])
        fur += put([pillow(q, 0.0075, 6)], c - [0, 0.003, 0], n, roll=-s * 0.36)
        inn += put([(pp + [0, 0.004, 0.0052], tt) for pp, tt in [pillow(q * 0.66, 0.0050, 5, 0.1)]], c - [0, 0.003, 0], n, roll=-s * 0.36)
        for i in range(3):
            st += put([gem((-0.012 + 0.012 * i, -0.001, 0.0095), 0.0024, 8, 0.7)], c, n, roll=-s * 0.36)
    return [H("band", [b], "velvet", 0), H("ears", fur, "velvet", 0), H("inner", inn, "satin", 1), H("stones", st, "gem", 2)], NO


@garment("chunky-headphones")
def _():
    p, up, b = band(0.030, 0.0085, 0.55, lo=-0.12)
    cup, soft, ringp = [], [], []
    for s in (1, -1):
        e = np.array([s * 0.112, 1.622, 0.026])
        n = np.array([s, 0.0, 0.10])
        a = np.linspace(0, PI2, 40, endpoint=False)
        prof = dense([[0.0005, 0.021], [0.020, 0.021], [0.031, 0.015], [0.034, 0.002], [0.032, -0.006]], 16); prof[0, 0] = 0.0004
        rows = [np.stack([r * np.cos(a), 1.12 * r * np.sin(a), z + 0 * a], 1) for r, z in prof]
        pp, tt = loft(rows)
        cup += put([(pp, tt[:, ::-1])], e, n)
        o = np.stack([0.026 * np.cos(a), 0.030 * np.sin(a), -0.009 + 0 * a], 1)
        soft += put([tube(o, 0.0095, 10, closed=True)[:2]], e, n)
        ringp += put([tube(np.stack([0.021 * np.cos(a), 0.0235 * np.sin(a), 0.0200 + 0 * a], 1), 0.0018, 6, closed=True)[:2], (lambda q: (q[0] + [0, -0.001, 0.0215], q[1]))(pillow(heart2(0.0105), 0.004, 5, 0.2))], e, n)
        cup.append(tube(np.linspace(p[0 if s > 0 else -1], e + [0, 0.028, 0], 5), 0.006, 8)[:2])
    pad = tube(p[17:43] - up[17:43] * 0.003, 0.0125, 10, flat=0.6, up=up[17:43])[:2]
    return [H("band", [b] + cup, "vinyl", 0), H("cushion", soft + [pad], "leather", 1), H("trim", ringp, "glow", 2)], NO


# ---------------------------------------------------------------- hair ornaments (worn together with a hat or tiara)
@garment("velvet-bow")
def _():
    c, n = on_hair(np.pi, 0.62, 0.030)
    parts = put(bow(0.082, 0.040, 0.15), c + n * 0.014, [0, 0.25, -1.0])
    k = len(parts) - 2
    ms = [H("bow", parts[:k], "velvet", 0), H("tails", parts[k:], "velvet", 0, sway=np.tile(np.repeat(np.linspace(0, 0.35, 18), 1), 1)[np.tile(np.arange(18), 14)])]
    ms.append(H("pin", put([gem((0, 0, 0.018), 0.0075, 10, 0.6)], c + n * 0.014, [0, 0.25, -1.0]), "gem", 1))
    return ms, NO


@garment("side-bow")
def _():
    c, n = on_hair(1.02, 0.66, 0.024)
    P = put(bow(0.040, 0.021, 0.034, droop=0.05), c + n * 0.006, n * [1, 0.5, 1] + [0, 0, 0.35], roll=-0.45)
    return [H("bow", P, "satin", 0), H("pin", put([sphere((0, 0, 0.010), 0.0046, 12, 8)], c + n * 0.006, n * [1, 0.5, 1] + [0, 0, 0.35]), "pearl", 1)], NO


@garment("butterfly-pins")
def _():
    W, B = [], []
    for ph, el, r, ro in ((0.62, 0.82, 0.021, -0.5), (0.98, 0.58, 0.017, -0.9), (1.28, 0.84, 0.014, -0.2), (-0.86, 0.70, 0.019, 0.7), (-1.22, 0.52, 0.014, 0.3)):
        c, n = on_hair(ph, el, 0.027)
        w, b = butterfly(r)
        W += put(w, c, n, roll=ro); B += put(b, c, n, roll=ro)
    return [H("wings", W, "satin", 0), H("bodies", B, "gold", 1)], NO


@garment("pearl-pins")
def _():
    P, S, M = [], [], []
    for s in (1, -1):
        for i, (ph, el) in enumerate(((0.70, 0.86), (0.86, 0.72), (1.02, 0.58), (1.18, 0.44), (0.80, 0.92), (1.00, 0.77), (1.18, 0.62))):
            c, n = on_hair(s * ph, el, 0.0215)
            r = (0.0058, 0.0066, 0.0060, 0.0050, 0.0036, 0.0042, 0.0038)[i]
            (P if i not in (1, 5) else S).append(sphere(c, r, 14, 9) if i not in (1, 5) else gem(c, r, 10, 0.7, n))
            M.append(sphere(c - n * 0.003, r * 0.8, 8, 5))
    return [H("pearls", P, "pearl", 0), H("stones", S, "gem", 1), H("pins", M, "gold", 2)], NO


@garment("heart-clips")
def _():
    A, B = [], []
    for s in (1, -1):
        for ph, el, ro in ((0.78, 0.66, 0.5), (0.98, 0.50, 0.5)):
            c, n = on_hair(s * ph, el, 0.0275)
            A += put([pillow(heart2(0.0125), 0.0050, 5, 0.3)], c, n, roll=-s * ro)
            B += put([tube(np.array([[-0.021, -0.006, -0.001], [0, -0.004, 0.0], [0.020, 0.0, -0.001]]), 0.0022, 7)[:2]], c, n, roll=-s * ro)
    return [H("hearts", A, "vinyl", 0), H("clips", B, "gold", 1)], NO


# ---------------------------------------------------------------- necks
def long_loop(drop, half=0.060, off=0.0075, n=120, y0=1.474):
    """Around the back of the neck, then a U down the chest. It clears a T-shirt collar, and never lies along the shoulders."""
    b, bn = ring_points(lambda a: y0, 200, off=0.004, zc=-0.004)
    keep = np.abs(np.arctan2(b[:, 0], b[:, 2])) > np.arctan2(half, 0.035)
    back = b[keep]  # from the left side, behind, to the right side
    e0, e1 = back[-1], back[0]
    t = np.linspace(0, np.pi, 90)[1:-1]
    x = e0[0] * (1 + np.cos(t)) / 2 + e1[0] * (1 - np.cos(t)) / 2
    y = y0 - drop * np.sin(t) ** 0.9
    z = np.array([ray(np.array([a, c, 0.0]), np.array([0, 0, 1.0])) for a, c in zip(x, y)]) + off
    z = gaussian_filter1d(z, 3, mode="nearest")
    q = np.vstack([back, np.stack([x, y, z], 1)])
    q = np.stack([gaussian_filter1d(q[:, i], 2.0, mode="wrap") for i in range(3)], 1)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.roll(q, -1, 0) - q, axis=1))]
    front = s[len(back) + 44]
    u = (front - np.linspace(0, s[-1], n, endpoint=False)) % s[-1]
    q = np.stack([np.interp(u, s, np.r_[q[:, i], q[0, i]]) for i in range(3)], 1)
    nn = np.column_stack([q[:, 0] * 0.6, 0 * u, q[:, 2] + 0.02]); nn /= np.linalg.norm(nn, axis=1, keepdims=True)
    return q, nn


@garment("crystal-necklace")
def _():
    p, n = necklace(0.050, 0.004, "gem", n=90, off=0.0040)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(p, -1, 0) - p, axis=1))]
    S, M = [], [tube(p - n * 0.002, 0.0010, 5, closed=True)[:2]]
    at = lambda u: (np.stack([np.interp(u % L[-1], L, np.r_[p[:, k], p[0, k]]) for k in range(3)]), np.stack([np.interp(u % L[-1], L, np.r_[n[:, k], n[0, k]]) for k in range(3)]))
    u, side = 0.0, 1
    for i in range(17):
        r = 0.0078 * (1 - 0.040 * i)
        for s in ((1,) if i == 0 else (1, -1)):
            c, nn = at(s * u)
            S.append(gem(c, r, 10, 0.6, nn)); M.append(sphere(c - nn * r * 0.35, r * 1.06, 12, 6, (1, 1, 0.5)))
        u += r * 2.02 + 0.0004
    for i, d in ((0, 0.026), (4, 0.018), (86, 0.018)):
        c = p[i] + [0, -d, 0.004]
        S.append((lambda q: (q[0] * [1, 1.35, 1] + c, q[1]))(gem(np.zeros(3), 0.0075 if i == 0 else 0.0052, 10, 0.6)))
        M.append(tube(np.linspace(p[i], c, 4), 0.0008, 5)[:2])
    return [finish("stones", *merge(S), "gem", 0), finish("metal", *merge(M), "silver", 1)], NO


@garment("ribbon-choker")
def _():
    p, n = collar(1.502, 0.0032)
    q, t, _u = tube(p, 0.0085, 8, closed=True, flat=0.22, up=n)
    c = p[0] + [0, -0.004, 0.0065]
    o = np.linspace(0, PI2, 40, endpoint=False)
    oval = np.stack([0.0095 * np.cos(o), 0.0125 * np.sin(o)], 1)
    cameo = [(a + c, b) for a, b in [pillow(oval, 0.0032, 5, 0.3)]]
    rim = [(a + c, b) for a, b in [tube(np.column_stack([oval * 1.06, 0 * o]), 0.0014, 6, closed=True)[:2]] + [sphere((1.22 * 0.0095 * np.cos(k), 1.18 * 0.0125 * np.sin(k), 0), 0.0012, 7, 5) for k in np.linspace(0, PI2, 18, endpoint=False)]]
    rose = [(a + c + [0, 0, 0.0028], b) for a, b in [sphere((0.0028 * np.cos(k), 0.0028 * np.sin(k) + 0.001, 0), 0.0024, 8, 6, (1, 1, 0.5)) for k in np.arange(5) * PI2 / 5] + [sphere((0, 0.001, 0.0008), 0.0018, 8, 6)]]
    W = lambda m: skin_near(m[0])
    b, r, k = merge(cameo), merge(rim), merge(rose)
    return [finish("ribbon", q, t, "satin", 0, w=skin_near(q)), finish("cameo", *b, "vinyl", 1, w=W(b)), finish("rose", *k, "pearl", 2, w=W(k)), finish("rim", *r, "gold", 2, w=W(r))], NO


def chain(p, n, wire, step):
    """Oval links, alternating flat and on edge."""
    L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(p, -1, 0) - p, axis=1))]
    N, out = max(int(L[-1] / step) // 2 * 2, 4), []
    o = np.linspace(0, PI2, 14, endpoint=False)
    for i in range(N):
        u = (i + 0.5) / N * L[-1]
        k = min(np.searchsorted(L, u, side="right") - 1, len(p) - 1)
        q = p[(k + 1) % len(p)]
        c = p[k] + (q - p[k]) * (u - L[k]) / max(L[k + 1] - L[k], 1e-9)
        t = (q - p[k]) / np.linalg.norm(q - p[k])
        b = n[k] if i % 2 else np.cross(t, n[k])
        out.append(tube(c + np.outer(np.cos(o) * step * 0.78, t) + np.outer(np.sin(o) * step * 0.42, b), wire, 5, closed=True)[:2])
    return out


@garment("charm-chains")
def _():
    a, na = long_loop(0.050, 0.056)
    b, nb = long_loop(0.105, 0.064)
    M = chain(a, na, 0.0011, 0.0072) + chain(b, nb, 0.0009, 0.0058)
    C, w = [], "chest"
    c = b[0] + [0, -0.020, 0.004]
    heart = [(q + c, t) for q, t in [pillow(heart2(0.0145), 0.0055, 6, 0.4)]]
    M.append(tube(np.linspace(b[0], c + [0, 0.010, 0], 4), 0.0011, 5)[:2])
    for i, f in ((3, star2(0.0085)), (-3, star2(0.0085))):
        d = a[i] + [0, -0.012, 0.003]
        C += [(q + d, t) for q, t in [facet(f, 0.003)]]
    return [finish("chains", *merge(M), "gold", 0), finish("heart", *merge(heart), "vinyl", 1, w=w), finish("stars", *merge(C), "gem", 2)], NO


@garment("candy-beads")
def _():
    A, B = [], []
    for d, r, hw in ((0.034, 0.0052, 0.054), (0.078, 0.0064, 0.064)):
        p, n = long_loop(d, hw, 0.004 + r, 90)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(p, -1, 0) - p, axis=1))]
        N = int(L[-1] / (r * 2.0)) // 3 * 3
        for i in range(N):
            u = i / N * L[-1]
            k = min(np.searchsorted(L, u, side="right") - 1, 89)
            c = p[k] + (p[(k + 1) % 90] - p[k]) * (u - L[k]) / max(L[k + 1] - L[k], 1e-9)
            if i % 6 == 3:
                B += put([pillow(star2(r * 1.7, 0.5), r * 0.8, 4)], c, n[k])
            else:
                (A if i % 2 else B).append(sphere(c, r, 12, 8))
    return [finish("beads", *merge(A), "vinyl", 0), finish("mix", *merge(B), "vinyl", 1)], NO


@garment("stripe-scarf")
def _():
    a = np.linspace(0, PI2, 140, endpoint=False)
    p, n = ring_points(lambda q: 1.500, 140, off=0.0, zc=-0.004)
    pl = lambda k: 1 + 0.10 * np.sin(a * 5 + k) + 0.05 * np.sin(a * 11 + 2 * k)
    flat_y = np.stack([0 * a, 1 + 0 * a, 0 * a], 1)
    low = np.stack([0 * a, -0.026 * np.clip(np.cos(a), 0, 1) - 0.006 * np.clip(-np.cos(a), 0, 1), 0 * a], 1)
    q1 = tube(p + n * 0.020 + [0, 0.010, 0] + low * 0.4, 0.0205 * pl(0.3), 18, closed=True, flat=1.05, up=n)[:2]
    q2 = tube(p + n * 0.027 + [0, -0.020, 0] + low + flat_y * (0.004 * np.sin(a * 2 + 1))[:, None], 0.0200 * pl(2.0), 18, closed=True, flat=1.05, up=n)[:2]
    ms = [finish("wrap", *merge([q1, q2]), "knit", 0, extras={"pattern": "stripes"})]
    fr = []
    for x0, end, dz, w0 in ((0.042, 1.115, 0.0, 0.034), (0.070, 1.215, 0.010, 0.032)):
        t = np.linspace(0, 1, 34)
        y = 1.462 + (end - 1.462) * t
        z = np.array([ray(np.array([min(x0, 0.085), k, 0]), np.array([0, 0, 1.0])) for k in y])
        z = gaussian_filter1d(np.maximum.accumulate(z[::-1])[::-1] * 0.35 + z * 0.65, 2.5, mode="nearest") + 0.024 + dz
        c = np.stack([x0 + 0.012 * t + 0.004 * np.sin(t * 5), y, z], 1)
        o = np.linspace(0, PI2, 22, endpoint=False)
        rows = [c[i] + np.stack([np.cos(o) * w0 * (0.75 + 0.25 * smooth(0, 0.3, t[i])), 0 * o, np.sin(o) * 0.0065 + 0.0035 * np.cos(np.cos(o) * 5 + t[i] * 2)], 1) for i in range(34)]
        pp, tt = loft(rows)
        s = np.repeat(np.linspace(0, 1, 34)[None], 22, 0).reshape(-1)
        ms.append(finish("end", pp, tt, "knit", 0, w="chest", sway=0.30 * s ** 1.5, extras={"pattern": "stripes"}))
        for k in np.linspace(-0.92, 0.92, 11):
            u = np.linspace(0, 1, 5)
            fr.append(tube(c[-1] + np.stack([k * w0 + 0.002 * np.sin(k * 40) * u, -0.030 * u, 0.0035 * np.cos(k * 5 + 2) + 0 * u], 1), 0.0022, 5)[:2])
    ms.append(finish("fringe", *merge(fr), "knit", 1, w="chest", sway=0.32))
    return ms, NO


# ---------------------------------------------------------------- ears
def dangle(l, d):
    return np.linspace(l, l + np.asarray(d), 6)


@garment("pearl-drops")
def _():
    l = lobe() + [0.004, 0.002, 0.004]
    st = [tube(dangle(l, (0, -0.036, 0)), 0.0007, 5)[:2], sphere(l, 0.0030, 10, 7)]
    return earrings([("wire", *merge(st), "gold", 1), ("pearls", *merge([sphere(l + [0, -0.012, 0], 0.0040, 12, 8), sphere(l + [0, -0.022, 0], 0.0052, 12, 8), sphere(l + [0, -0.036, 0], 0.0076, 16, 10)]), "pearl", 0)])


@garment("butterfly-earrings")
def _():
    l = lobe() + [0.005, 0.001, 0.005]
    w, b = butterfly(0.017)
    at = l + [0.002, -0.022, 0.002]
    z = (0.75, 0, 0.66)
    return earrings([("wings", *merge(put(w, at, z)), "wing", 0), ("body", *merge(put(b, at, z) + [tube(dangle(l, (0.002, -0.014, 0.001)), 0.0007, 5)[:2], sphere(l, 0.0028, 9, 6)]), "gold", 1)])


@garment("cherry-drops")
def _():
    l = lobe() + [0.004, 0.001, 0.004]
    t = np.linspace(0, 1, 10)[:, None]
    A, S = [sphere(l, 0.0034, 10, 7)], []
    for dx, dz, dy in ((0.004, 0.010, -0.036), (0.003, -0.010, -0.042)):
        e = l + [dx, dy, dz]
        A.append(tube(l * (1 - t) + e * t + np.sin(np.pi * t) * np.array([0, 0.004, dz * 0.5]), 0.0010, 6)[:2])
        S.append(sphere(e - [0, 0.006, 0], 0.0088, 16, 11, (1, 0.94, 1)))
    k = np.linspace(0, 1, 8)
    A.append(tube(l + np.stack([0.003 + 0 * k, -0.004 - 0.006 * k, 0.018 * k], 1), 0.0052 * np.sin(np.clip(k, 0.05, 0.96) * np.pi) ** 0.8, 8, flat=0.25, up=np.tile([1.0, 0, 0], (8, 1)))[:2])
    return earrings([("stems", *merge(A), "satin", 1), ("cherries", *merge(S), "vinyl", 0)])


@garment("star-drops")
def _():
    l = lobe() + [0.005, 0.001, 0.004]
    z = (0.8, 0, 0.6)
    S = put([facet(star2(0.0075), 0.003)], l, z) + put([facet(star2(0.0120), 0.004)], l + [0, -0.024, 0], z) + put([facet(star2(0.0165), 0.005)], l + [0, -0.056, 0], z)
    return earrings([("stars", *merge(S), "gold", 0), ("wire", *merge([tube(dangle(l, (0, -0.050, 0)), 0.0007, 5)[:2]]), "gold", 0)])


# ---------------------------------------------------------------- belts: they rest just outside any waistband
def waist_ring(y, off, dip=0.0, n=150):
    p, nn = ring_points(lambda a: y - dip * np.cos(a), n, off=off)
    return p, nn


def W(name, parts, kind, zone, **k):
    p, t = merge(parts)
    return finish(name, p, t, kind, zone, **k)


@garment("jewelled-girdle")
def _():
    p, n = waist_ring(1.168, 0.026, 0.022)
    g, s = [tube(p + [0, d, 0], 0.0016, 6, closed=True)[:2] for d in (0.007, -0.007)], []
    for i in range(0, 150, 5):
        c = p[i] + n[i] * 0.001
        if i % 10 == 0:
            s.append(gem(c, 0.0066, 8, 0.6, n[i])); g.append(sphere(c - n[i] * 0.002, 0.0072, 10, 6, (1, 1, 1)))
        else:
            g.append(sphere(c, 0.0035, 8, 6))
    c = p[0] + [0, -0.004, 0.004]
    s.append(gem(c, 0.0130, 12, 0.55)); g.append(sphere(c - [0, 0, 0.004], 0.0148, 16, 8, (1, 1, 0.5)))
    drop = []
    for k, (dx, L) in enumerate(((0, 0.085), (-0.011, 0.055), (0.011, 0.055))):
        u = np.arange(0.018, L, 0.010)
        q = c + np.stack([dx * smooth(0, 0.03, u), -u, 0.55 * u + 0.002], 1)
        drop += [sphere(v, 0.0026, 7, 5) for v in q]
        drop.append(sphere(q[-1] - [0, 0.012, 0], 0.0070, 12, 9, (0.8, 1.35, 0.8)))
    pd, td = merge(drop)
    return [W("girdle", g, "gold", 0), W("stones", s, "gem", 1), finish("drops", pd, td, "gold", 0, sway=0.4 * smooth(0, 0.08, c[1] - pd[:, 1]))], NO


@garment("ballet-sash")
def _():
    p, n = waist_ring(1.160, 0.024, 0.006)
    q = [tube(p + [0, d, 0] + n * e, 0.0105, 10, closed=True, flat=0.25, up=n)[:2] for d, e in ((0.013, 0.0), (0.0, 0.002), (-0.013, 0.0))]
    b = p[75] + [0, 0, -0.012]
    lb = bow(0.115, 0.052, 0.20, droop=0.22)
    lb[-2:] = [(q + np.outer(np.maximum(-q[:, 1], 0), [0, 0, 0.85]), t) for q, t in lb[-2:]]
    parts = put(lb, b, (0, 0.05, -1.0))
    tl = parts[-2:]
    s = np.tile(np.linspace(0, 1, 18), 14)
    return [W("sash", q, "satin", 0), W("bow", parts[:-2], "satin", 0, w="spine01" if False else None), W("tails", tl, "satin", 0, sway=0.7 * s)], NO


@garment("chain-belt")
def _():
    p, n = waist_ring(1.036, 0.0185, 0.014, 220)
    g = chain(p, n, 0.0024, 0.0165)
    c = p[14] + n[14] * 0.004
    dr = []
    for (i, L) in ((14, 0.10), (26, 0.07)):
        c = p[i] + n[i] * 0.005
        if i == 14:
            e = p[70] + n[70] * 0.006
            t = np.linspace(0, 1, 40)[:, None]
            sw = c * (1 - t) + e * t + np.sin(np.pi * t) * np.array([0.035, -0.075, 0.018])
            up = np.tile(n[40], (40, 1))
            dr += [m for m in chain(np.vstack([sw, sw[::-1][1:-1] + n[40] * 1e-4]), np.vstack([up, up[1:-1]]), 0.0017, 0.0120)][: 60]
    h = p[4] + n[4] * 0.006 + [0, -0.026, 0.004]
    ch = [(a + h, b) for a, b in [pillow(heart2(0.017), 0.007, 6, 0.4)]]
    pd, td = merge(dr)
    return [W("belt", g + [tube(np.linspace(p[4] + n[4] * 0.004, h + [0, 0.012, 0], 4), 0.0014, 5)[:2]], "silver", 0), finish("swag", pd, td, "silver", 0, sway=0.35 * smooth(0, 0.07, 1.06 - pd[:, 1])), W("charm", ch, "gem", 1)], NO


@garment("studded-belt")
def _():
    p, n = waist_ring(1.058, 0.0205, 0.008)
    ms = [W("belt", [tube(p, 0.0165, 10, closed=True, flat=0.18, up=n)[:2]], "leather", 0)]
    st = []
    for i in range(0, 150, 3):
        if 4 < i < 147:
            for d in (0.0062, -0.0062):
                st.append(gem(p[i] + n[i] * 0.0028 + [0, d, 0], 0.0040, 4, 0.9, n[i]))
    c = p[0] + [0, 0, 0.007]
    star = [(a + c, b) for a, b in [facet(star2(0.030, 0.48), 0.007)]]
    return ms + [W("studs", st, "silver", 1), W("buckle", star, "silver", 1)], NO


# ---------------------------------------------------------------- wrists
_HA, _FA = J("handL"), J("foreArmL")
_ax = (_HA - _FA) / np.linalg.norm(_HA - _FA)
_ux = np.cross(_ax, [0, 0, 1.0]); _ux /= np.linalg.norm(_ux)
_uy = np.cross(_ax, _ux)


def wrist(back, off, n=48, tilt=0.0):
    """Loop around the left wrist, `back` metres up from the hand joint."""
    c = _HA - _ax * back
    P, N = [], []
    for a in np.linspace(0, PI2, n, endpoint=False):
        d = np.cos(a) * _ux + np.sin(a) * _uy
        t = ray(c, d, False, False)
        P.append(np.nan if np.isnan(t) else t); N.append(d)
    r = np.array(P); r = np.where(np.isnan(r), np.nanmedian(r), np.minimum(r, np.nanmedian(r) * 1.5))
    r = gaussian_filter1d(r, 2.0, mode="wrap")
    N = np.array(N)
    return c + N * (r + off)[:, None] + _ax * (tilt * np.cos(np.linspace(0, PI2, n, endpoint=False)))[:, None], N


def A(name, parts, kind, zone):
    p, t = merge(parts)
    return finish(name, p, t, kind, zone, torso=False, arm=1.9)


@garment("pearl-bracelets")
def _():
    P, D = [], []
    for k, r in ((0.016, 0.0040), (0.026, 0.0046), (0.037, 0.0040)):
        q, n = wrist(k, r + 0.002, 90, 0.0015)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(q, -1, 0) - q, axis=1))]
        for u in np.linspace(0, L[-1], int(L[-1] / (2 * r)), endpoint=False):
            i = np.searchsorted(L, u, side="right") - 1
            P.append(sphere(q[i % 90], r, 10, 7))
        if r > 0.0042:
            for i in (60, 63, 66):
                D.append(gem(q[i] + n[i] * r * 0.8, 0.0042, 8, 0.7, n[i]))
    return pair([A("pearls", P, "pearl", 0), A("clasp", D, "gem", 1)]), NO


@garment("gold-cuffs")
def _():
    g, s = [], []
    rows = [wrist(k, 0.0040 + 0.0016 * np.cos((k - 0.030) / 0.018 * np.pi / 2), 64)[0] for k in np.linspace(0.012, 0.048, 10)]
    p, t = loft(rows)
    g.append((p, t))
    for k in (0.012, 0.048):
        g.append(tube(wrist(k, 0.0042, 64)[0], 0.0022, 8, closed=True)[:2])
    q, n = wrist(0.030, 0.0062, 64)
    for i in range(0, 64, 8):
        s.append(gem(q[i], 0.0058 if i % 16 == 0 else 0.0036, 8, 0.6, n[i]))
    return pair([A("cuffs", g, "gold", 0), A("stones", s, "gem", 1)]), NO


@garment("jelly-bangles")
def _():
    a, b, c = [], [], []
    for i, k in enumerate(np.linspace(0.014, 0.062, 8)):
        q, n = wrist(k, 0.0050 + 0.0010 * (i % 3), 48, 0.0035 * np.sin(i * 2.3))
        (a, b, c)[i % 3].append(tube(q, 0.0026, 8, closed=True)[:2])
    return pair([A("one", a, "vinyl", 0), A("two", b, "vinyl", 1), A("three", c, "vinyl", 2)]), NO


@garment("big-watch")
def _():
    q, n = wrist(0.026, 0.0030, 64)
    strap = [tube(q, 0.0105, 10, closed=True, flat=0.22, up=n)[:2]]
    k = int(np.argmax(n @ np.array([0.45, 0.62, 0.64])))
    c, z = q[k] + n[k] * 0.003, n[k]
    o = np.linspace(0, PI2, 40, endpoint=False)
    circ = lambda r, h: np.stack([r * np.cos(o), r * np.sin(o), h + 0 * o], 1)
    case = [loft([circ(0.0175, -0.004), circ(0.0185, 0.001), circ(0.0175, 0.0055), circ(0.0148, 0.0060)]), tube(circ(0.0160, 0.0062), 0.0018, 7, closed=True)[:2], sphere((0.0195, 0, 0.001), 0.0026, 8, 6)]
    stones = [gem((0.0172 * np.cos(i), 0.0172 * np.sin(i), 0.0056), 0.0019, 6, 0.8) for i in np.linspace(0, PI2, 20, endpoint=False)]
    dial = [pillow(circ(0.0150, 0)[:, :2], 0.0012, 3)]
    dial = [(dial[0][0] + [0, 0, 0.0052], dial[0][1])]
    hands = [tube(np.array([[0, 0, 0.0070], [0.006, 0.006, 0.0070]]), 0.0009, 5)[:2], tube(np.array([[0, 0, 0.0070], [-0.004, 0.010, 0.0070]]), 0.0007, 5)[:2]] + [sphere((0.0118 * np.cos(i), 0.0118 * np.sin(i), 0.0062), 0.0010, 6, 4) for i in np.arange(12) * PI2 / 12]
    up = _ax
    P = lambda x: put(x, c, z, up)
    return [A("strap", strap, "vinyl", 0), A("dial", P(dial), "pearl", 1), A("case", P(case + hands), "gold", 2), A("stones", P(stones), "gem", 1)], NO


# ---------------------------------------------------------------- bags
def B(name, parts, kind, zone, **k):
    return finish(name, *merge(parts), kind, zone, w="foreArmL", torso=False, **k)


FACE = (0.62, 0, 0.78)
SIDE = (1.0, 0, 0)  # bags hang from the forearm and show their face to the outside


def strap(at, w, drop, r, flat=1.0, top=0.03):
    t = np.linspace(0, np.pi, 34)
    return tube(at + np.stack([0 * t, -drop + (drop + top) * np.sin(t) ** 0.6, -np.cos(t) * w], 1), r, 8, flat=flat)[:2]


@garment("heart-bag")
def _():
    at = BAG_AT
    c = at + [0, -0.170, 0]
    body = put([pillow(heart2(0.066, 60) * [1.0, 0.94], 0.026, 9)], c, SIDE)
    pipe = put([tube(np.column_stack([heart2(0.0665, 80) * [1.0, 0.94], np.zeros(80)]), 0.0030, 7, closed=True)[:2]], c, SIDE)
    M = put([sphere((0, 0.004, 0.027), 0.0085, 14, 8, (1, 1, 0.5)), pillow(heart2(0.0065) + [0, -0.010], 0.003, 4)], c, SIDE)
    M[1] = (M[1][0] + [0.028, 0, 0], M[1][1])
    links = strap(at, 0.050, 0.118, 0.0016)
    t = np.linspace(0, np.pi, 40)
    q = at + np.stack([0 * t, -0.118 + 0.148 * np.sin(t) ** 0.6, -np.cos(t) * 0.050], 1)
    pearls = [sphere(v, 0.0052, 10, 7) for v in np.stack([np.interp(np.linspace(0, 1, 44), np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))] / np.linalg.norm(np.diff(q, axis=0), axis=1).sum(), q[:, i]) for i in range(3)], 1)]
    return bag(at, [B("body", body, "vinyl", 0), B("piping", pipe, "vinyl", 1), B("clasp", M + [links], "gold", 2), B("pearls", pearls, "pearl", 1)])


@garment("moon-bag")
def _():
    at = BAG_AT
    c = at + [0, -0.165, 0]
    a = np.linspace(-2.45, 2.45, 44)
    r = 0.030 * np.cos(a / 2.6 * np.pi / 2) ** 0.8 + 0.002
    q = np.stack([-0.040 * np.sin(a), 0.004 - 0.040 * np.cos(a), 0 * a], 1)
    moon = put([tube(q, r, 18, flat=0.55, up=np.tile([0, 0, 1.0], (44, 1)))[:2]], c, FACE)
    st = put([gem((-0.040 * np.sin(k), 0.004 - 0.047 * np.cos(k), 0.0150 * np.cos(k / 2.6 * np.pi / 2) + 0.001), 0.0042 - 0.0008 * abs(k), 8, 0.7) for k in np.linspace(-1.5, 1.5, 9)], c, FACE)
    star = put([facet(star2(0.016), 0.006)], c + [0, 0.012, 0], FACE)
    tas = [tube(np.linspace(c + [0, -0.062, 0], c + [0, -0.110, 0], 6), np.linspace(0.003, 0.0085, 6), 10)[:2], sphere(c + [0, -0.062, 0], 0.0058, 10, 7)]
    ch = [strap(at, 0.038, 0.140, 0.0020)]
    return bag(at, [B("moon", moon, "velvet", 0), B("stars", star + st, "gem", 1), B("chain", ch + tas, "gold", 2)])


@garment("shopping-bags")
def _():
    at = BAG_AT
    ms = []
    for i, (h, w, d, dx, dz) in enumerate(((0.070, 0.056, 0.026, 0.012, -0.034), (0.052, 0.044, 0.022, 0.018, 0.050))):
        c = at + [dx, -0.120 - h, dz]
        zc = i
        box = rbox(np.zeros(3), (w, h, d), exp=0.14, n=40, m=20)
        ms.append(B("paper", put([box], c, SIDE), "vinyl", zc))
        for s in (1, -1):
            t = np.linspace(0, np.pi, 24)
            ms.append(B("cord", [tube(c + np.stack([s * d * 0.75 * (1 - np.sin(t)) + (at[0] - c[0]) * np.sin(t), h - 0.004 + (0.120 + 0.010 - 0.004) * np.sin(t) ** 0.7, np.cos(t) * w * 0.55 + (at[2] - c[2]) * np.sin(t) ** 2], 1), 0.0022, 6)[:2]], "satin", 2))
        face = [pillow(heart2(0.021), 0.0022, 4, 0.2)] if i == 0 else [facet(star2(0.021), 0.003)]
        ms.append(B("logo", put([(p + [0, 0, d + 0.0005], t) for p, t in face], c, SIDE), "gold", 2))
        tissue = []
        rng = np.random.default_rng(i)
        for _k in range(7):
            u = rng.uniform(-0.7, 0.7); v = rng.uniform(-0.4, 0.4)
            tissue.append((lambda q: (q[0] * [1, 1, 1] + [u * w, h - 0.004, v * d], q[1]))(pillow(star2(0.015, 0.6, 3), 0.004, 3)))
        ms.append(B("tissue", put(tissue, c, SIDE), "satin", 1 - zc))
    return bag(at, ms)


@garment("mini-backpack")
def _():
    y = 1.285
    zb = min(-ray(np.array([x, k, 0]), np.array([0, 0, -1.0])) for x in (0, 0.04, 0.07) for k in (y - 0.06, y, y + 0.07))
    c = np.array([0, y, zb - 0.050])
    T = lambda parts: [(p * [1, 1, -1] + c, t[:, ::-1]) for p, t in parts]  # local z points away from her back
    body = T([rbox(np.zeros(3), (0.074, 0.092, 0.034), exp=0.45, n=44, m=26, taper=0.10)])
    pocket = T([rbox((0, -0.034, 0.030), (0.052, 0.042, 0.018), exp=0.45, n=36, m=20)])
    top = T([rbox((0, 0.050, 0.012), (0.066, 0.040, 0.030), exp=0.5, n=36, m=20)])
    star = T([(p + [0, -0.034, 0.047], t) for p, t in [facet(star2(0.017), 0.005)]])
    o = np.linspace(0, np.pi, 18)
    hoop = T([tube(np.stack([0.020 * np.cos(o), 0.086 + 0.024 * np.sin(o), 0 * o], 1), 0.0040, 8)[:2]])
    ms = [finish("body", *merge(body), "vinyl", 0, w="chest"), finish("pocket", *merge(pocket + top), "vinyl", 1, w="chest"), finish("star", *merge(star), "gold", 2, w="chest"), finish("hoop", *merge(hoop), "vinyl", 1, w="chest")]
    # straps: over the shoulder, down the front of the chest and back under the arm
    P = []
    x = 0.090
    ang = np.linspace(-0.05, np.pi + 0.95, 60)
    pts = []
    o0 = np.array([x, 1.335, 0.0])
    for a in ang:
        d = np.array([0, np.sin(a), -np.cos(a)])
        d = np.array([0.0, np.cos(a - np.pi / 2), -np.sin(np.pi / 2 - a)]) if False else np.array([0, np.sin(a), -np.cos(a)])
        r = ray(o0, d, True, False)
        pts.append(o0 + d * ((0.1 if np.isnan(r) else r) + 0.019))
    pts = np.array(pts)
    for i in range(3):
        pts[:, i] = gaussian_filter1d(pts[:, i], 2.5, mode="nearest")
    up = pts - o0; up /= np.linalg.norm(up, axis=1, keepdims=True)
    q = tube(pts, 0.0105, 8, flat=0.28, up=up)[:2]
    ms += pair([finish("strap", *q, "vinyl", 1)])
    return ms, NO


# ---------------------------------------------------------------- things to hold
HOLD = J("middle1R") * 0.6 + J("handR") * 0.4 + np.array([0.0, -0.018, 0.012])
UPR = np.array([-0.22, 0.86, 0.46]); UPR = UPR / np.linalg.norm(UPR)


def R(name, parts, kind, zone, **k):
    return finish(name, *merge(parts), kind, zone, w="handR", torso=False, **k)




def grip(kind):
    return {"hide": [], "grip": kind}


FWD = np.array([0.10, -0.40, 0.9])


@garment("painted-fan")
def _():
    a = np.linspace(-1.15, 1.15, 45)
    leaf, ribs, lace = [], [], []
    z = 0.0022 * np.where(np.arange(45) % 2, 1, -1)
    ro, ri = 0.205, 0.095
    rows = [np.stack([np.sin(a) * r, np.cos(a) * r, z * r / ro], 1) for r in np.linspace(ri, ro, 8)]
    leaf.append(loft(rows, False))
    for i in range(0, 45, 4):
        ribs.append(tube(np.stack([np.sin(a[i]) * np.linspace(0, ro - 0.012, 6), np.cos(a[i]) * np.linspace(0, ro - 0.012, 6), np.full(6, -0.002)], 1), np.linspace(0.0030, 0.0018, 6), 6, flat=0.5)[:2])
    edge = np.stack([np.sin(a) * (ro + 0.001), np.cos(a) * (ro + 0.001), z], 1)
    lace.append(tube(edge, 0.0022, 6)[:2])
    for i in range(1, 45, 2):
        lace.append(sphere(edge[i] * 1.012, 0.0036, 8, 6))
    lace.append(sphere((0, 0, 0), 0.0068, 12, 8))
    k = np.linspace(0, 1, 12)
    lace.append(tube(np.stack([0.006 * np.sin(k * 4), -0.075 * k, 0 * k], 1), 0.0012, 5)[:2])
    lace.append(tube(np.array([[0, -0.075, 0], [0, -0.115, 0]]), np.array([0.003, 0.0075]), 9)[:2])
    P = lambda x: put(x, HOLD - UPR * 0.012, FWD, UPR)
    ro_ = []
    for x0, y0, r in ((0, 0.158, 0.015), (-0.052, 0.138, 0.011), (0.052, 0.138, 0.011)):
        for q in range(6):
            an = q * 2.4
            ro_.append(sphere((x0 + np.cos(an) * r * 0.16 * q ** 0.8, y0 + np.sin(an) * r * 0.16 * q ** 0.8, 0.004), r * 0.42, 9, 6, (1, 1, 0.35)))
    return held([R("leaf", P(leaf), "satin", 0), R("ribs", P(ribs + lace), "gold", 1), R("roses", P(ro_), "velvet", 2)], "handR", palm(0.006), HOLD + UPR * 0.012), grip("rod")


@garment("fairy-lantern")
def _():
    c = HOLD + [0, -0.115, 0.012]
    o = np.linspace(0, PI2, 6, endpoint=False)
    M, glow = [], []
    ringy = lambda r, y: np.stack([r * np.cos(o), y + 0 * o, r * np.sin(o)], 1)
    fine = np.linspace(0, PI2, 48, endpoint=False)
    for r, y in ((0.036, -0.046), (0.036, 0.034)):
        q = np.concatenate([np.linspace(ringy(r, y)[i], ringy(r, y)[(i + 1) % 6], 6)[:-1] for i in range(6)])
        M.append(tube(q + c, 0.0030, 7, closed=True)[:2])
    for i in range(6):
        M.append(tube(np.linspace(ringy(0.036, -0.046)[i], ringy(0.036, 0.034)[i], 4) + c, 0.0020, 6)[:2])
        M.append(tube(np.array([ringy(0.036, 0.034)[i], ringy(0.022, 0.054)[i], ringy(0.004, 0.066)[i]]) + c, 0.0018, 6)[:2])
    roof = loft([np.stack([r * np.cos(fine), y + 0 * fine, r * np.sin(fine)], 1) + c for r, y in ((0.038, 0.034), (0.030, 0.046), (0.014, 0.060), (0.003, 0.068))])
    base = loft([np.stack([r * np.cos(fine), y + 0 * fine, r * np.sin(fine)], 1) + c for r, y in ((0.037, -0.046), (0.030, -0.054), (0.001, -0.055))])
    M += [roof, base]
    h = np.linspace(-0.3, np.pi + 0.3, 24)
    M.append(tube(c + np.stack([0.020 * np.cos(h), 0.082 + 0.030 * np.sin(h), 0 * h], 1), 0.0022, 7)[:2])
    glass = [loft([np.stack([0.033 * np.cos(fine), y + 0 * fine, 0.033 * np.sin(fine)], 1) + c for y in (-0.044, 0.033)])]
    glow = put([facet(star2(0.018), 0.009)], c + [0, -0.006, 0], (0.2, 0, 1)) + [sphere(c + v, 0.0026, 7, 5) for v in ([0.016, 0.018, 0.006], [-0.015, -0.026, 0.010], [-0.012, 0.020, -0.012], [0.014, -0.030, -0.008])]
    return held([R("lantern", M, "gold", 0), R("light", glow, "glow", 1), R("glass", glass, "clear", 2)], "handR", palm(0.003), c + [0, 0.110, 0]), grip("hook")


@garment("rose-bouquet")
def _():
    rng = np.random.default_rng(5)
    d = np.array([-0.10, 0.80, 0.60]); d /= np.linalg.norm(d)
    x = np.cross(d, [0, 0, 1.0]); x /= np.linalg.norm(x); y = np.cross(d, x)
    T = lambda q: HOLD + q[:, :1] * x + q[:, 1:2] * d + q[:, 2:] * y
    fine = np.linspace(0, PI2, 60, endpoint=False)
    wave = 1 + 0.07 * np.sin(fine * 9)
    wrap = loft([T(np.stack([r * np.cos(fine) * (wave if h > 0.06 else 1), h + 0 * fine + (0.012 * np.sin(fine * 5) if h > 0.12 else 0), r * np.sin(fine) * (wave if h > 0.06 else 1)], 1)) for r, h in ((0.022, -0.070), (0.013, -0.015), (0.014, 0.010), (0.040, 0.080), (0.074, 0.135))])
    pet, leaf = [], []
    pts = [(0, 0)] + [(0.032, a) for a in np.arange(6) * PI2 / 6] + [(0.058, a) for a in np.arange(10) * PI2 / 10 + 0.2]
    for i, (r, a) in enumerate(pts):
        top = 0.158 - 3.0 * r ** 2
        n = np.array([np.cos(a) * r * 9, 1.0, np.sin(a) * r * 9]); n /= np.linalg.norm(n)
        u = np.cross(n, [0.3, 0.1, 1.0]); u /= np.linalg.norm(u); v = np.cross(n, u)
        c0 = np.array([np.cos(a) * r, top, np.sin(a) * r])
        if i > 6 and i % 3 == 0:
            for k in range(3):
                s = np.linspace(0, 1, 6)
                e = c0 - n * 0.02 + np.outer(s, n * 0.028 + (np.cos(k * 2.1) * u + np.sin(k * 2.1) * v) * 0.030)
                q = tube(e, 0.0085 * np.sin(np.clip(s, 0.06, 0.96) * np.pi) ** 0.8, 7, flat=0.25)[:2]
                leaf.append((T(q[0]), q[1]))
            continue
        sz = rng.uniform(0.016, 0.019)
        for q in range(10):
            an, rr = q * 2.4 + i, sz * (0.18 + 0.092 * q)
            pc = c0 + n * (0.010 - 0.0009 * q) + (np.cos(an) * u + np.sin(an) * v) * rr * 0.55
            pp, tt = sphere(np.zeros(3), 1, 8, 6)
            ra = np.cos(an) * u + np.sin(an) * v; tn = np.cross(n, ra)
            pp = pc + pp[:, :1] * tn * rr * 0.62 + pp[:, 1:2] * (n * 0.8 + ra * 0.5) * rr * 0.60 + pp[:, 2:] * ra * 0.0022
            pet.append((T(pp), tt))
    b = put(bow(0.040, 0.020, 0.075), HOLD + d * 0.012 + [0, 0, 0.026], (0, 0, 1))
    return held([R("roses", pet, "velvet", 0), R("leaves", leaf, "satin", 1), R("wrap", [wrap] + b, "satin", 2)], "handR", palm(0.013), HOLD), grip("rod")


@garment("flip-phone")
def _():
    z = np.array([0.25, 0.10, 1.0]); up = UPR
    c = HOLD + UPR * 0.018 + [0, 0, 0.004]
    shell = [rbox((0, -0.022, 0), (0.0235, 0.042, 0.0070), exp=0.3, n=36, m=22)]
    a = 0.42
    lid = rbox((0, 0.040, 0), (0.0235, 0.041, 0.0055), exp=0.3, n=36, m=22)
    rot = lambda p: np.stack([p[:, 0], 0.020 + (p[:, 1]) * np.cos(a), p[:, 1] * np.sin(a) + p[:, 2] * np.cos(a)], 1)
    shell += [(rot(lid[0]), lid[1]), tube(np.array([[-0.0235, 0.021, 0.004], [0.0235, 0.021, 0.004]]), 0.0072, 12)[:2]]
    scr = rbox((0, 0.042, 0.0052), (0.0180, 0.026, 0.0010), exp=0.25, n=28, m=12)
    keys = [rbox((-0.0125 + 0.0125 * i, -0.006 - 0.0125 * j, 0.0072), (0.0048, 0.0040, 0.0014), exp=0.4, n=12, m=8) for i in range(3) for j in range(4)]
    charm = [(p + [0.040, -0.066, 0.004], t) for p, t in [pillow(heart2(0.0095), 0.005, 5)]]
    k = np.linspace(0, 1, 10)
    cord = [tube(np.stack([0.023 + 0.017 * k, -0.050 * k ** 1.5 - 0.004, 0.004 + 0 * k], 1), 0.0010, 5)[:2]]
    P = lambda x: put(x, c, z, up)
    return held([R("phone", P(shell), "vinyl", 0), R("keys", P(keys + cord), "pearl", 1), R("screen", P([(rot(scr[0]), scr[1])] + charm), "glow", 2)], "handR", palm(0.021), c - UPR * 0.036), grip("cup")


@garment("bubble-tea")
def _():
    c = HOLD + [0, 0.008, 0.016]
    o = np.linspace(0, PI2, 44, endpoint=False)
    L = lambda pr: loft([np.stack([r * np.cos(o), y + 0 * o, r * np.sin(o)], 1) + c for r, y in pr])
    cup = [L(((0.001, -0.062), (0.025, -0.062), (0.0265, -0.055), (0.034, 0.050), (0.0355, 0.053)))]
    drink = [L(((0.001, -0.059), (0.0235, -0.059), (0.0315, 0.034), (0.001, 0.034)))]
    dome = [L(tuple((0.035 * np.cos(k), 0.053 + 0.026 * np.sin(k)) for k in np.linspace(0, 1.45, 10)))]
    rng = np.random.default_rng(4)
    pearls = []
    for i in range(34):
        a, h = i * 2.4, -0.054 + 0.0052 * (i // 7)
        r = (0.0245 + (h + 0.06) * 0.08) * (1.0 if i % 7 else 0.4)
        pearls.append(sphere(c + [r * np.cos(a), h + rng.uniform(0, 0.003), r * np.sin(a)], 0.0044, 9, 6))
    straw = tube(np.array([c + [-0.004, -0.050, 0], c + [0.012, 0.120, 0.004]]), 0.0048, 12)[:2]
    lid = tube(np.stack([0.0355 * np.cos(o), 0.053 + 0 * o, 0.0355 * np.sin(o)], 1) + c, 0.0022, 7, closed=True)[:2]
    return held([R("drink", drink, "satin", 0), R("pearls", pearls, "vinyl", 1), R("straw", [straw, lid], "vinyl", 2), R("cup", cup + dome, "clear", 2)], "handR", palm(0.031), c), grip("cup")


@garment("heart-balloon")
def _():
    top = HOLD + np.array([-0.075, 0.560, -0.030])
    k = np.linspace(0, 1, 30)[:, None]
    s = HOLD * (1 - k) + (top - [0, 0.098, 0]) * k + np.sin(np.pi * k) * np.array([-0.020, 0, 0.012])
    b = put([pillow(heart2(0.112, 72), 0.052, 12)], top, (0.12, 0.05, 1.0))
    knot = [sphere(top - [0, 0.098, 0], 0.0075, 10, 7, (1, 0.7, 1))]
    p, t = merge(b + knot)
    str_ = tube(s, 0.0013, 5)[:2]
    curl = np.linspace(0, 1, 30)
    tail = tube(HOLD + np.stack([0.007 * np.sin(curl * 18), -0.10 * curl, 0.007 * np.cos(curl * 18)], 1), 0.0013, 5)[:2]
    pb = put(bow(0.024, 0.012, 0.03), top - [0, 0.112, -0.006], (0, 0, 1))
    return held([finish("balloon", p, t, "vinyl", 0, w="handR", torso=False, sway=0.55), finish("string", *str_, "satin", 1, w="handR", torso=False, sway=np.repeat(0.55 * k[:, 0] ** 1.5, 5)),
                 finish("bow", *merge(pb), "satin", 1, w="handR", torso=False, sway=0.55), R("tail", [tail], "satin", 1)], "handR", palm(0.002), HOLD), grip("rod")


# ---------------------------------------------------------------- magic
@garment("wishing-stars")
def _():
    rng = np.random.default_rng(11)
    S, D, sw = [], [], []
    for i in range(22):
        a = i * 2.39996
        h = 0.40 + 1.25 * i / 21
        r = 0.36 + 0.08 * np.sin(i * 1.7)
        c = np.array([np.sin(a) * r, h, np.cos(a) * r * 0.8])
        S += put([facet(star2(rng.uniform(0.010, 0.024)), 0.005)], c, np.array([np.sin(a) * 0.4, 0.1, 1.0]), roll=rng.uniform(-0.5, 0.5))
        for _k in range(3):
            D.append(sphere(c + rng.normal(0, 0.035, 3), rng.uniform(0.0018, 0.0032), 6, 5))
    return [finish("stars", *merge(S), "glow", 0, w="spine03" if False else "chest", sway=0.8), finish("dust", *merge(D), "glow", 1, w="chest", sway=0.8)], {"hide": []}


@garment("masquerade-mask")
def _():
    """Follows the face at a small distance, with almond eye openings and a plume at one side."""
    nx, ny = 97, 45
    xs, ys = np.linspace(-0.078, 0.078, nx), np.linspace(-1, 1, ny)
    top = lambda x: 0.034 + 0.016 * smooth(0.02, 0.078, np.abs(x)) - 0.008 * np.exp(-(x / 0.012) ** 2)
    bot = lambda x: -0.026 + 0.022 * np.exp(-(x / 0.010) ** 2) * 0.4 + 0.020 * smooth(0.045, 0.078, np.abs(x)) - 0.010 * np.exp(-((np.abs(x) - 0.022) / 0.014) ** 2)
    P = np.zeros((nx, ny, 3))
    for i, x in enumerate(xs):
        y = 1.6335 + (ys + 1) / 2 * (top(x) - bot(x)) + bot(x)
        P[i, :, 0], P[i, :, 1] = x, y
    P[..., 2] = 0.1600 - 2.6 * P[..., 0] ** 2 + 0.010 * np.exp(-(P[..., 0] / 0.012) ** 2) * smooth(1.655, 1.625, P[..., 1])
    q = P.reshape(-1, 3)
    from geom import _clip
    c0 = EYE_C["l"]
    f = np.full(len(q), 1.0)
    for s in (1, -1):
        u, v = (q[:, 0] * s - 0.0395) / 0.0275, (q[:, 1] - 1.6325 - 0.0040 * (q[:, 0] * s - 0.0395) / 0.0275) / 0.0170
        f = np.minimum(f, (np.abs(u) ** 1.9 + np.abs(v) ** 2.2) - 1)
    p, t, _i = _clip(q, grid_tris(nx, ny), f)
    t = t[:, ::-1]
    F = [(p, t)]
    a = np.linspace(0, PI2, 60, endpoint=False)
    zf = lambda x, y: 0.1606 - 2.6 * x ** 2 + 0.010 * np.exp(-(x / 0.012) ** 2) * smooth(1.655, 1.625, y)
    T = []
    for s in (1, -1):
        x = 0.0395 + 0.0275 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** (2 / 1.9)
        y = 1.6325 + 0.0040 * np.cos(a) + 0.0170 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** (2 / 2.2)
        T.append(tube(np.stack([s * x, y, zf(x, y)], 1), 0.0015, 6, closed=True)[:2])
    rim = np.concatenate([P[:, -1], P[::-1, 0]]) + [0, 0, 0.0004]
    T.append(tube(rim, 0.0018, 6, closed=True)[:2])
    for s in (1, -1):
        for x0, y0, tw in ((0.030, 1.6605, 1), (0.056, 1.6660, -1)):
            k = np.linspace(0, 1, 26); an = tw * (0.5 + 5.5 * k); rr = 0.0088 * (1 - 0.8 * k)
            x, y = x0 + rr * np.cos(an), y0 + rr * np.sin(an) * 0.8
            T.append(tube(np.stack([s * x, y, zf(x, y) + 0.0006], 1), 0.0010, 5)[:2])
    S = [gem((0, 1.6560, zf(0, 1.656) + 0.001), 0.0060, 10, 0.6)] + [gem((s * 0.0720, 1.6480, zf(0.072, 1.648) + 0.001), 0.0036, 8, 0.6, (s * 0.4, 0, 1)) for s in (1, -1)]
    # plume
    Fe = []
    for i in range(7):
        k = np.linspace(0, 1, 16)
        b = np.array([0.0700, 1.6700, zf(0.07, 1.67) - 0.001])
        L = 0.115 - 0.010 * abs(i - 3)
        an = 1.10 + 0.17 * (i - 3)
        c = b + np.stack([np.cos(an) * L * k + 0.030 * k ** 2, np.sin(an) * L * k - 0.030 * k ** 2, -0.050 * k ** 1.5 + 0.0012 * i], 1)
        Fe.append(tube(c, 0.0135 * np.sin(np.clip(0.06 + 0.92 * k, 0, 0.98) * np.pi) ** 0.7, 10, flat=0.16, up=np.tile([0, 0, 1.0], (16, 1)))[:2])
    S.append(gem((0.0705, 1.6710, zf(0.0705, 1.671) + 0.003), 0.0062, 10, 0.6, (0.4, 0, 1)))
    mk = lambda n, parts, kind, zone: (lambda m: finish(n, m[0], m[1], kind, zone, w="head", morphs=worn_morphs(m[0])))(merge(parts))
    return [mk("mask", F, "velvet", 0), mk("trim", T, "gold", 1), mk("stones", S, "gem", 2), mk("plume", Fe, "feather", 2)], NO


# ---------------------------------------------------------------- knitwear for legs
@garment("leg-warmers")
def _():
    """Slouched rib knit, lofted ring by ring so the folds are real geometry."""
    ys = np.linspace(0.455, 0.105, 62)
    o = np.linspace(0, PI2, 40, endpoint=False)
    b = V[VM["body"]]
    rows, cs = [], []
    for y in ys:
        near = b[(np.abs(b[:, 1] - y) < 0.05) & (b[:, 0] > 0.0) & (b[:, 0] < 0.25)]
        lo, hi = near.min(0), near.max(0)
        cs.append([(lo[0] + hi[0]) / 2, y, (lo[2] + hi[2]) / 2 if y > 0.13 else np.nan])
    cs = np.array(cs); bad = np.isnan(cs[:, 2]); cs[bad, 2] = cs[~bad, 2][-1]
    for i in (0, 2):
        cs[:, i] = gaussian_filter1d(cs[:, i], 5, mode="nearest")
    rad = np.array([[ray(c, np.array([np.sin(k), 0, np.cos(k)]), True, False) for k in o] for c in cs])
    rad = np.where(np.isnan(rad) | (rad > 0.075), 0.045, rad)
    from scipy.ndimage import gaussian_filter
    rad = gaussian_filter(rad, (3, 2), mode=("nearest", "wrap"))
    k = np.linspace(0, 1, 62)[:, None]
    bunch = smooth(0.12, 0.60, k) * (1 - 0.5 * smooth(0.92, 1.0, k))
    ph = k * 46 + 0.9 * np.sin(o[None] + k * 5) + 0.5 * np.sin(2 * o[None] + 1.3)
    fold = (0.5 + 0.5 * np.sin(ph)) ** 1.4
    R = rad + 0.0055 + 0.0145 * bunch * fold + 0.006 * bunch
    p = np.stack([cs[:, None, 0] + R * np.sin(o), cs[:, None, 1] - 0.004 * bunch * np.cos(ph), cs[:, None, 2] + R * np.cos(o)], -1)
    q, t = loft(p)
    uv = np.stack([np.repeat(o * 0.05, 62), np.tile(0.455 - ys, 40)], 1)
    top = tube(p[1], 0.0060, 8, closed=True)[:2]
    end = tube(p[-1], 0.0060, 8, closed=True)[:2]
    ms = [finish("warmers", q, t[:, ::-1], "knit", 0, uv=uv), finish("cuff", *merge([top, end]), "knit", 1)]
    return pair(ms), NO


if __name__ == "__main__":
    import sys
    import garments
    print(garments.build(sys.argv[1], sys.argv[2:]))
