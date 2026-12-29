"""Glamour World: hats, jewels, bags and things to hold. Same local-frame workflow as trinkets.py."""
import numpy as np
from scipy.ndimage import gaussian_filter1d

from couture import rosette, tuft_ring, tufts
from garments import BAG_AT, HEAD_C, bag, collar, crown_ring, earrings, garment, held, lobe, necklace, pair, rbox, ring_points, side
from geom import Shell, bone_mix, carry, finish, gem, grid_tris, merge, piping, ray, ruffle, skin_near, smooth, sphere, tube
from hair import scalp
from holds import palm
from mhbase import J
from trinkets import (A, B, FACE, FWD, H, HAT_C, HOLD, NO, PI2, R, SIDE, UPR, W, _HA, _ax, band, bow, chain, dangle, dense, facet, grip, hat_axes, heart2, loft, long_loop,
                      on_hair, pillow, put, spun, star2, strap, waist_ring, wrist)


def even(p, gap):
    """Evenly spaced points along a closed line, with the index they came from."""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.roll(p, -1, 0) - p, axis=1))]
    u = np.linspace(0, s[-1], max(int(s[-1] / gap), 3), endpoint=False)
    q = np.vstack([p, p[:1]])
    return np.stack([np.interp(u, s, q[:, i]) for i in range(3)], 1), np.minimum(np.searchsorted(s, u, side="right") - 1, len(p) - 1)


def shift(parts, d):
    return [(p + np.asarray(d), t) for p, t in parts]


def circle(r, n=40, z=0.0, ry=None):
    a = np.linspace(0, PI2, n, endpoint=False)
    return np.stack([r * np.cos(a), (ry or r) * np.sin(a), 0 * a + z], 1)


def disc(r, d, n=36):
    return pillow(circle(r, n)[:, :2], d, 4)


# ---------------------------------------------------------------- ears and necks
@garment("bow-studs")
def _():
    l = lobe() + [0.006, -0.002, 0.004]; z = (.7, 0, .7)
    return earrings([("bows", *merge(put(bow(.0165, .0085, .013), l, z)), "vinyl", 0), ("stones", *merge(put([gem((0, 0, .004), .0038, 8, .7)], l, z)), "gem", 1)])


@garment("pearl-clusters")
def _():
    l = lobe() + [0.006, 0, 0.004]; z = (.75, 0, .66)
    P = [sphere((np.cos(k) * .0082, np.sin(k) * .0082, 0), .0044, 12, 8) for k in np.arange(6) * PI2 / 6] + [sphere((0, 0, .003), .0058, 14, 9)]
    rim = [tube(circle(.0118), .0011, 6, closed=True)[:2]] + [sphere((np.cos(k) * .0118, np.sin(k) * .0118, .001), .0018, 7, 5) for k in np.arange(12) * PI2 / 12]
    d = [sphere((0, -.022, 0), .0062, 14, 9)]
    return earrings([("pearls", *merge(put(P + d, l, z)), "pearl", 0), ("gold", *merge(put(rim, l, z)), "gold", 1)])


@garment("chandelier-drops")
def _():
    l = lobe() + [0.005, 0.001, 0.004]; z = (.8, 0, .6)
    S, M = [gem((0, 0, .002), .0062, 10, .6)], [tube(circle(.0068), .0009, 6, closed=True)[:2]]
    a = np.linspace(np.pi, PI2, 20); M.append(tube(np.stack([.017 * np.cos(a), -.018 + .012 * np.sin(a), 0 * a], 1), .0012, 6)[:2]); M.append(tube(np.array([[0, -.006, 0], [-.017, -.018, 0]]), .0007, 5)[:2]); M.append(tube(np.array([[0, -.006, 0], [.017, -.018, 0]]), .0007, 5)[:2])
    for k in range(5):
        b = np.pi + np.pi * (k + .5) / 5 if k not in (0, 4) else (np.pi if k == 0 else PI2); x, y = .017 * np.cos(b), -.018 + .012 * np.sin(b); L = .014 + .012 * (1 - abs(k - 2) / 2)
        S.append(gem((x, y, .0015), .0030, 8, .7)); M.append(tube(np.array([[x, y, 0], [x, y - L, 0]]), .0006, 4)[:2]); q = gem(np.zeros(3), .0040, 8, .6); S.append((q[0] * [1, 1.7, 1] + [x, y - L - .004, 0], q[1]))
    return earrings([("stones", *merge(put(S, l, z)), "gem", 0), ("silver", *merge(put(M, l, z)), "silver", 1)])


@garment("pineapple-drops")
def _():
    l = lobe() + [0.004, 0.001, 0.004]; c = l + [0.002, -.030, 0]
    F = [sphere(c, .0105, 18, 12, (1, 1.30, 1))]
    for i in range(46):
        t = i * 2.39996; y = 1 - 2 * (i + .5) / 46; r = np.sqrt(1 - y * y); F.append(sphere(c + np.array([np.sin(t) * r * .0106, y * .0138, np.cos(t) * r * .0106]), .0019, 6, 4))
    Lf = [tube(c + [0, .012, 0] + np.outer(np.linspace(0, 1, 6), [np.sin(k) * .008 * m, .015 * (1.2 - .3 * m), np.cos(k) * .008 * m]), .0028 * np.sin(np.linspace(.5, 3.05, 6)), 6, flat=.35)[:2] for m, n in ((.3, 3), (1, 7)) for k in np.arange(n) * PI2 / n + m]
    return earrings([("fruit", *merge(F), "gold", 0), ("leaves", *merge(Lf), "satin", 1), ("hook", *merge([sphere(l, .0030, 9, 6), tube(np.linspace(l, c + [0, .02, 0], 4), .0008, 5)[:2]]), "gold", 0)])


@garment("star-hoops")
def _():
    l = lobe() + [0.004, 0, 0]; r = .027; a = np.linspace(0, PI2, 60, endpoint=False); c = l - [0, r, 0]
    z = np.array([.62, 0, .78]); x = np.array([z[2], 0, -z[0]])
    hoop = tube(c + np.outer(np.cos(a) * r, x) + np.outer(np.sin(a) * r, [0, 1, 0]), .0022, 9, closed=True)[:2]
    st = put([facet(star2(.0155), .0045)], c + [0, .001, 0], z)
    return earrings([("hoop", *merge([hoop, tube(np.array([c + [0, r, 0], c + [0, .015, 0]]), .0007, 5)[:2]]), "gold", 0), ("star", *merge(st), "gem", 1)])


@garment("heart-locket")
def _():
    p, n = long_loop(.072, .056, .0050, 160); c = p[0] + [0, -.018, .004]
    ms = [finish("chain", *merge(chain(p, n, .0008, .0050)), "gold", 0)]
    h = shift([pillow(heart2(.0165), .0062, 7, .4)], c); rim = shift([tube(np.column_stack([heart2(.0172, 60), 0 * np.zeros(60)]), .0013, 7, closed=True)[:2], sphere((0, .0145, 0), .0024, 8, 6)], c)
    return ms + [finish("heart", *merge(h), "vinyl", 1, w="chest"), finish("rim", *merge(rim + shift(put([gem((0, 0, 0), .0036, 8, .7)], np.array([0, .001, .0060]), (0, 0, 1)), c)), "gold", 0, w="chest")], NO


@garment("pearl-ropes")
def _():
    P, C = [], []
    for d, hw, r in ((.040, .050, .0050), (.092, .060, .0050), (.158, .066, .0052)):
        p, n = long_loop(d, hw, .004 + r, 160); q, i = even(p, r * 2.03); P += [sphere(v, r, 10, 7) for v in q]
        if d == .040:
            k = 14; C = shift(put([pillow(heart2(.0125), .005, 6)], p[k] + n[k] * .004, n[k]), 0); C2 = [gem(p[k] + n[k] * .0095, .0042, 8, .7, n[k])]
    return [finish("pearls", *merge(P), "pearl", 0), finish("clasp", *merge(C + C2), "gem", 1)], NO


@garment("diamond-collar")
def _():
    S, M, X = [], [], []
    p, n = long_loop(.030, .056, .0060, 160)
    q, ix = even(p, .0118)
    f = lambda v: max(0, 1 - abs(np.arctan2(v[0], v[2])) / 1.10)
    for v, i in zip(q, ix):
        r = .0050; S.append(gem(v, r, 8, .6, n[i])); M.append(sphere(v - n[i] * r * .4, r * 1.10, 10, 6, (1, 1, .6)))
        k = f(v)
        if k > .05:
            for j in range(1 + int(k * 2.6)):
                w = v + np.array([0, -.0115 * (j + 1), .0032 * (j + 1)]); rr = .0052 - .0004 * j
                S.append(gem(w, rr, 8, .65, n[i])); M.append(sphere(w - n[i] * rr * .4, rr * 1.05, 9, 5, (1, 1, .6)))
    c = p[0] + [0, -.046, .013]; X.append((lambda g: (g[0] * [1, 1.3, 1] + c, g[1]))(gem(np.zeros(3), .0110, 12, .6)))
    M.append(sphere(c - [0, 0, .003], .0125, 14, 8, (1, 1.3, .5)))
    for k in np.arange(14) * PI2 / 14:
        S.append(gem(c + [np.cos(k) * .0138, np.sin(k) * .0172, 0], .0026, 6, .7))
    return [finish("stones", *merge(S), "gem", 0), finish("silver", *merge(M), "silver", 1), finish("centre", *merge(X), "gem", 2)], NO


@garment("flower-lei")
def _():
    F = [[], []]; C = []
    p, n = long_loop(.150, .066, .016, 170); q, ix = even(p, .0205)
    for j, (v, i) in enumerate(zip(q, ix)):
        for s, o in ((0, 0), ):
            z = n[i] + np.array([np.sin(j * 2.1) * .35, .25 + np.cos(j * 1.7) * .25, .1]); r = .0145 + .002 * (j % 3)
            pet = [sphere((np.cos(k) * r * .62, np.sin(k) * r * .62, .002), r * .56, 9, 6, (1, 1, .32)) for k in np.arange(5) * PI2 / 5 + j]
            F[j % 2] += put(pet, v, z); C += put([sphere((0, 0, .0045), r * .30, 8, 6, (1, 1, .8))], v, z)
    return [finish("one", *merge(F[0]), "satin", 0), finish("two", *merge(F[1]), "satin", 1), finish("eyes", *merge(C), "vinyl", 2)], NO


# ---------------------------------------------------------------- scarves
@garment("silk-neckscarf")
def _():
    a = np.linspace(0, PI2, 140, endpoint=False)
    p, n = collar(1.500, .0060, n=140)
    q = [tube(p + [0, d, 0] + n * e, r * (1 + .10 * np.sin(a * 7 + d * 900)), 12, closed=True, flat=.55, up=n)[:2] for d, e, r in ((.007, .003, .0105), (-.006, .005, .0110))]
    k = 13; c = p[k] + n[k] * .017 + [0, -.002, 0]; z = n[k] + [0, .1, 0]
    B_ = bow(.050, .026, .085, droop=.35)
    return [finish("wrap", *merge(q), "satin", 0), finish("knot", *merge(put(B_, c, z, roll=.25)), "satin", 0, w=bone_mix(sum(len(v[0]) for v in B_), chest=.6, neck=.4))], NO


@garment("neckerchief")
def _():
    a = np.linspace(0, PI2, 120, endpoint=False); p, n = ring_points(lambda q: 1.478 - .012 * np.cos(q), 120, off=.004, zc=-.004)
    roll = tube(p + n * .008, .0115 * (1 + .09 * np.sin(a * 9)), 12, closed=True, flat=.9, up=n)[:2]
    U, V_ = np.meshgrid(np.linspace(-1, 1, 41), np.linspace(0, 1, 22), indexing="ij"); wd = .088 * (1 - V_ ** 1.15) + .001
    x = U * wd; y = 1.468 - .150 * V_ + .020 * np.abs(U) ** 1.6 * (1 - V_); z = np.array([[ray(np.array([i, min(j, 1.46), 0]), np.array([0, 0, 1.])) for i, j in zip(r, s)] for r, s in zip(x, y)])
    z = gaussian_filter1d(gaussian_filter1d(z, 2, axis=0, mode="nearest"), 2, axis=1, mode="nearest") + .017 + .0045 * np.cos(U * 9 + V_ * 3) * V_ ** .5
    P = np.stack([x, y, z], -1).reshape(-1, 3); t = grid_tris(41, 22)
    if np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]])[:, 2].sum() < 0: t = t[:, ::-1]
    b = p[60] + n[60] * .022; B_ = bow(.030, .012, .075, droop=.5)
    return [finish("roll", *roll, "cotton", 0), finish("point", P, t, "cotton", 0, sway=.18 * V_.reshape(-1) ** 1.5), finish("tie", *merge(put(B_, b, (0, .1, -1))), "cotton", 0, w="chest")], NO


@garment("feather-boa")
def _():
    p, n = ring_points(lambda a: 1.474 - .020 * np.cos(a), 200, off=.020, zc=-.004)
    ang = np.arctan2(p[:, 0], p[:, 2]); keep = np.abs(ang) > .62; back = p[keep]; o = np.argsort(np.arctan2(back[:, 0], -back[:, 2])); back = back[o]
    def fall(s, L, dx):
        k = np.linspace(0, 1, 60); y0 = 1.445; y = y0 - L * k; x = s * (.066 + dx * np.sin(k * 2.2))
        z = np.array([ray(np.array([a, max(b, .9), 0]), np.array([0, 0, 1.])) for a, b in zip(x, y)]); z = gaussian_filter1d(np.maximum(np.nan_to_num(z, nan=.08), .085), 5, mode="nearest") + .034
        return np.stack([x, y, z], 1)
    left, right = fall(1, .78, .030), fall(-1, .52, .020)
    if back[0, 0] > 0: back = back[::-1]
    c = np.vstack([right[::-1], back, left]); c = gaussian_filter1d(c, 3, axis=0, mode="nearest")
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; u = np.linspace(0, s[-1], 220); c = np.stack([np.interp(u, s, c[:, i]) for i in range(3)], 1)
    N = c - [0, 1.30, 0]; N[:, 1] *= .3; N /= np.linalg.norm(N, axis=1, keepdims=True)
    sw = .55 * smooth(1.35, .75, c[:, 1]) * (c[:, 2] > 0); wt = skin_near(np.c_[c[:, 0], np.maximum(c[:, 1], 1.12), c[:, 2]], torso=True, k=30, soft=.06)
    lp = {"p": c, "n": N, "w": wt, "m": {k: v for k, v in carry(c, torso=True).items() if k != "district"}, "sway": sw, "arm": np.full(220, -.25)}
    f = tuft_ring(lp, 1900, .052, .0080, 0, seed=4, r=.020)[1]
    core = tube(c, .019 * np.sin(np.linspace(.15, np.pi - .15, 220)) ** .2, 8)[:2]
    # the ring helper closes its line; tufts at the two ends would be torn, so keep those strictly inside
    return [finish("core", *core, "velvet", 0, w=np.repeat(wt, 8, 0), sway=np.repeat(sw, 8)), f], NO


# ---------------------------------------------------------------- heads
@garment("satin-headband")
def _():
    p, up, _b = band(.033, .010, .6, lo=.02)
    t = np.linspace(0, 1, 60); r = .0125 + .0075 * np.sin(t * np.pi) ** 2 + .0016 * np.sin(t * 40)
    q = tube(p, r, 14, flat=.62, up=up)[:2]; P = [sphere(p[i] + up[i] * (r[i] * .62 + .0015) + [0, 0, s * .004], .0038, 10, 7) for i in range(6, 55, 3) for s in (1,)]
    k = 30; kn = [tube(p[k - 3:k + 4] + up[k - 3:k + 4] * .002, .0225, 14, flat=.62, up=up[k - 3:k + 4])[:2]]
    return [H("band", [q] + kn, "satin", 0), H("pearls", [v for i, v in enumerate(P) if abs(i - 8) > 1], "pearl", 1)], NO


@garment("pillbox-hat")
def _():
    M = hat_axes((.16, -.10)); c = HAT_C + [.016, .020, -.008]
    k = dense([[.0005, .044], [.060, .044], [.074, .038], [.077, .004], [.076, -.004]], 26)
    crown, t, g = spun(c, M, k[:, 0], k[:, 1])
    ms = [H("crown", [(crown, t)], "velvet", 0), H("edge", [tube(g[:, -1], .0036, 8, closed=True)[:2]], "satin", 1)]
    b = g[8, 17] + (g[8, 17] - c) * .06; ms.append(H("bow", put(bow(.040, .019, .0), b, (g[8, 17] - c) * [1, .2, 1]), "satin", 1))
    ms.append(H("pin", put([gem((0, 0, .012), .0062, 10, .6)], b, (g[8, 17] - c) * [1, .2, 1]), "gem", 1))
    # a short veil: net falling just over the brow
    a = np.linspace(-1.55, 1.55, 60); v = np.linspace(0, 1, 14)
    top = np.stack([np.sin(a) * .078, 0 * a - .002, np.cos(a) * .086], 1) @ M + c
    low = np.stack([np.sin(a) * .118, 1.682 + .016 * np.abs(np.sin(a)) ** 2 - 0 * a, .034 + np.cos(a) * .142], 1)
    G_ = top[:, None] * (1 - v[None, :, None]) + low[:, None] * v[None, :, None]; d = G_ - [0, 1.66, .034]; d[..., 1] = 0; d /= np.linalg.norm(d, axis=-1, keepdims=True); G_ = G_ + d * (.016 * np.sin(v * np.pi))[None, :, None]
    ms.append(finish("veil", G_.reshape(-1, 3), grid_tris(60, 14)[:, ::-1], "tulle", 2, w="head", torso=False, uv=np.stack([np.repeat(a * .12, 14), np.tile(v * .08, 60)], 1)))
    ms.append(H("veiledge", [sphere(G_[i, -1], .0021, 7, 5) for i in range(0, 60, 2)], "pearl", 2))
    return ms, {"hide": [], "hat": 1.716}


@garment("star-tiara")
def _():
    n = 90; a, base = crown_ring(.80, n, .021, a0=-1.25, a1=1.25, tilt=.16); ax = np.array([0, .96, .10])
    out = base - (HEAD_C + [0, .02, 0]); out[:, 1] = 0; out /= np.linalg.norm(out, axis=1, keepdims=True)
    M, S = [tube(base, .0032, 8)[:2], tube(base + ax * .010 + out * .001, .0018, 6)[:2]], []
    for i in range(2, n - 1, 3): S.append(gem(base[i] + ax * .005 + out[i] * .003, .0026, 6, .7, out[i]))
    for j, (i, h, r) in enumerate(((44, .062, .0185), (30, .046, .0135), (58, .046, .0135), (17, .033, .0105), (71, .033, .0105), (6, .021, .0075), (82, .021, .0075))):
        tip = base[i] + ax * h + out[i] * .004; S += put([facet(star2(r), r * .32)], tip, out[i] + [0, .1, 0])
        for s in (-6, 6):
            k = int(np.clip(i + s, 0, n - 1)); q = np.linspace(0, 1, 12)[:, None]; e = base[k] * (1 - q) + tip * q + (out[i] * .008 + ax * .006) * np.sin(q * np.pi); M.append(tube(e, .0016, 6)[:2])
        M.append(tube(np.linspace(base[i], tip, 5), .0013, 5)[:2])
    return [H("silver", M, "silver", 0), H("stars", S, "gem", 1)], NO


@garment("sun-hat")
def _():
    M = hat_axes((.02, -.10)); k = dense([[.0005, .096], [.050, .094], [.088, .078], [.104, .034], [.1135, .000]], 26)
    crown, t1, g0 = spun(HAT_C, M, k[:, 0], k[:, 1]); b = dense([[.1135, .000], [.160, -.010], [.220, -.022], [.268, -.040]], 24)
    f = lambda a, p: p + np.stack([0 * p[..., 0], (.016 * np.sin(a * 2 + .8) + .008 * np.sin(a * 5))[:, None] * smooth(.13, .26, np.hypot(p[..., 0], p[..., 2])) + .010 * smooth(.12, .27, p[..., 2]), 0 * p[..., 0]], -1)
    brim, t2, g = spun(HAT_C, M, b[:, 0], b[:, 1], n=128, f=f)
    ms = [H("crown", [(crown, t1), (brim, t2)], "knit", 0), H("edge", [tube(g[:, -1], .0028, 7, closed=True)[:2]] + [tube(g[:, j] + [0, .0008, 0], .0011, 5, closed=True)[:2] for j in range(5, 23, 4)], "knit", 0)]
    ms.append(H("ribbon", [tube(g0[:, j] * 1 + (g0[:, j] - HAT_C) * .012, .0085, 8, closed=True, flat=.3, up=(g0[:, j] - HAT_C))[:2] for j in (19, 21, 23)], "satin", 1))
    i = 14; c = g0[i, 21]; z = (c - HAT_C) * [1, .0, 1]; c = c + z * .16; ms.append(H("bow", put(bow(.058, .025, .110, droop=.3), c, z + [0, .03, 0]), "satin", 1))
    ms.append(H("flower", rosette(c + z * .16, .022, z, 11), "satin", 2))
    return ms, {"hide": [], "hat": 1.716}


@garment("cowgirl-hat")
def _():
    M = hat_axes((.0, -.10)); k = dense([[.0005, .094], [.040, .098], [.074, .090], [.098, .044], [.1115, -.002]], 28)
    def pinch(a, p):
        q = p.copy(); r = np.hypot(p[..., 0], p[..., 2]); q[..., 1] -= .026 * np.exp(-(p[..., 0] / .020) ** 2) * smooth(.095, .02, r) * smooth(.02, .08, p[..., 1])
        q[..., 0] *= 1 - .16 * smooth(.04, .09, p[..., 1]) * smooth(-.02, .08, p[..., 2]); return q
    crown, t1, g0 = spun(HAT_C, M, k[:, 0], k[:, 1], f=pinch); b = dense([[.1115, -.002], [.150, -.010], [.198, -.008]], 20)
    def curl(a, p):
        q = p.copy(); s = np.abs(np.sin(a))[:, None]; r = smooth(.112, .198, np.hypot(p[..., 0], p[..., 2]))
        q[..., 1] += .072 * r ** 1.4 * s ** 3 - .016 * r * (1 - s); q[..., 0] *= 1 - .16 * r * s ** 2; return q
    brim, t2, g = spun(HAT_C, M, b[:, 0], b[:, 1], n=128, f=curl)
    ms = [H("felt", [(crown, t1), (brim, t2)], "velvet", 0), H("edge", [tube(g[:, -1], .0034, 7, closed=True)[:2], tube(g0[:, 24] + (g0[:, 24] - HAT_C) * .010, .0080, 8, closed=True, flat=.3, up=g0[:, 24] - HAT_C)[:2]], "satin", 1)]
    S = []
    for i in range(-14, 15, 2):
        j = i % 96; o = (g0[j, 24] - HAT_C) * [1, 0, 1]; S.append(gem(g0[j, 24] + o * .040, .0034, 6, .7, o))
    a_ = np.array([.0, .034, 0.0]); c = g0[0, 20] + [0, .004, .010]; st = put([facet(star2(.026), .008)], c, (0, .25, 1)) + put([facet(star2(.013), .005)], g0[7, 21] + [.002, 0, .008], (.4, .2, 1)) + put([facet(star2(.013), .005)], g0[-7, 21] + [-.002, 0, .008], (-.4, .2, 1))
    return ms + [H("star", st, "gold", 2), H("stones", S, "gem", 1)], {"hide": [], "hat": 1.712}


@garment("sleep-mask")
def _():
    o = np.linspace(0, PI2, 72, endpoint=False); x = .078 * np.cos(o); y = .030 * np.sign(np.sin(o)) * np.abs(np.sin(o)) ** .8 * (1 - .30 * np.exp(-(x / .012) ** 2) * (np.sin(o) < 0))
    C, U = [], []
    def lay(q, h):
        az = q[:, 0] / .098; el = .62 + q[:, 1] / .118
        return scalp(az, el, .020 + h)
    p, t = pillow(np.stack([x, y], 1), .009, 7, .0); P = lay(p, p[:, 2]); ed = np.stack([x, y], 1); lace = lay(ed * 1.0, .001 + 0 * x); lace2 = lay(ed * np.array([1.09, 1.20]) + 0, .002 * np.sin(o * 36))
    G_ = np.stack([lace, lace2], 1).reshape(-1, 3)
    La = []
    for s in (1, -1):
        u = np.linspace(0, np.pi, 14); q = np.stack([s * .037 + .021 * np.cos(u), -.002 - .012 * np.sin(u)], 1); La.append(tube(lay(q, .0095 + 0 * u), .0015, 6)[:2])
        for k in np.linspace(.35, np.pi - .35, 5):
            e = np.array([s * .037 + .021 * np.cos(k), -.002 - .012 * np.sin(k)]); La.append(tube(lay(np.array([e, e + [.008 * np.cos(k), -.011]]), np.array([.0095, .0085])), .0012, 5)[:2])
    b = np.linspace(.80, PI2 - .80, 60); st = tube(gaussian_filter1d(scalp(b, .62 - .30 * np.sin((b - .8) / (PI2 - 1.6) * np.pi), .024), 2, axis=0, mode="nearest"), .0072, 8, flat=.25, up=np.stack([np.sin(b), 0 * b, np.cos(b)], 1))[:2]
    return [H("mask", [(P, t), st], "satin", 0), finish("lace", G_, grid_tris(72, 2, True), "lace", 1, w="head", torso=False, uv=np.stack([np.repeat(o * .055, 2), np.tile([0, .012], 72)], 1)), H("lashes", La, "satin", 2)], NO


@garment("long-ribbon")
def _():
    c, n = on_hair(np.pi, .50, .034); z = [0, .2, -1.]
    parts = put(bow(.070, .032, .46, droop=.22), c + n * .012, z); k = len(parts) - 2
    tl = []
    for p, t in parts[k:]:
        q = p.copy(); d = np.maximum(c[1] - p[:, 1], 0); q[:, 2] = c[2] - .020 - .030 * smooth(0, .15, d) - .010 * np.sin(d * 22); tl.append((q, t))
    s = np.tile(np.linspace(0, .8, 18), 14)
    return [H("bow", parts[:k], "satin", 0), H("tails", tl, "satin", 0, sway=s), H("pin", put([gem((0, 0, .014), .0068, 10, .6)], c + n * .012, z), "gem", 1)], NO


@garment("hibiscus-clip")
def _():
    c, n = on_hair(1.18, .42, .030); z = n * [1, .4, 1] + [0, 0, .35]; P, E = [], []
    for k in np.arange(5) * PI2 / 5:
        s = np.linspace(0, 1, 10); L = .046; q = np.stack([np.cos(k) * L * s, np.sin(k) * L * s, .014 * np.sin(s * 2.2) - .004 * s], 1); P.append(tube(q, .0185 * np.sin(np.clip(.10 + .84 * s ** .8, 0, 1) * np.pi) ** .7, 12, flat=.20, up=np.tile([0, 0, 1.], (10, 1)))[:2])
    E.append(tube(np.array([[0, 0, 0], [.004, .008, .020], [.010, .020, .036]]), .0018, 7)[:2]); E += [sphere((.010 + .003 * np.cos(i * 2.4) - .001 * i * .3, .020 + .003 * np.sin(i * 2.4) - .0014 * i, .036 - .002 * i), .0022, 7, 5) for i in range(8)]
    return [H("petals", put(P, c, z), "satin", 0), H("centre", put(E, c, z), "vinyl", 1)], NO


@garment("hair-rollers")
def _():
    Q, P = [], []
    for ph, el, r in ((0, .86, .021), (.0, 1.22, .021), (.02, 1.60, .021), (.78, .92, .019), (-.78, .92, .019), (1.30, .62, .018), (-1.30, .62, .018), (1.9, .95, .019), (-1.9, .95, .019)):
        c, n = on_hair(ph, el, .024 + r); ax = np.cross(n, [np.cos(ph), 0, -np.sin(ph)]); ax = np.array([np.cos(ph), 0, -np.sin(ph)]); f = np.linspace(-.030, .030, 16)
        Q.append(tube(c + np.outer(f, ax), r, 20)[:2])
        for e in f[[1, 4, 8, 11, 14]]: Q.append(tube(c + ax * e, r, 4)[:2]) if False else None
        u = np.cross(ax, n); a = np.linspace(0, PI2, 28, endpoint=False)
        for e in np.linspace(-.028, .028, 6): P.append(tube(c + ax * e + np.outer(np.cos(a) * r * 1.03, n) + np.outer(np.sin(a) * r * 1.03, u), .0016, 5, closed=True)[:2])
        P.append(tube(np.array([c + n * r * 1.12 - ax * .036, c + n * r * 1.16, c + n * r * 1.12 + ax * .036]), .0019, 6)[:2])
    Q = [q for q in Q if q is not None]
    return [H("rollers", Q, "velvet", 0), H("pins", P, "vinyl", 1)], {"hide": []}


# ---------------------------------------------------------------- hands, wrists, waists
@garment("wrist-gloves")
def _():
    ms = []
    for s in (1, -1):
        g = Shell(lambda x, y, z, a: a - 1.80, side(s), offset=.0022, relax=2); ms.append(g.mesh("glove", "satin", 0)); lp = min(g.loops(), key=lambda l: l["arm"].mean()); ms.append(ruffle("frill", lp, .012, down=lambda b, n: np.tile(-_ax * [s, 1, 1], (len(b), 1)), kind="satin", zone=1, flare=.5, amp=.002)); ms.append(piping("edge", lp, .0024, "satin", 1))
    q, n = wrist(.002, .0055, 48); k = int(np.argmax(n @ np.array([.35, .5, .8])))
    return ms + pair([A("pearl", [sphere(q[k], .0052, 12, 8)], "pearl", 1)]), {"hide": []}


@garment("satin-gloves")
def _():
    ms = []; from garments import sleeve
    for s in (1, -1):
        g = Shell(lambda x, y, z, a: a - .62, side(s), offset=.0024, relax=3); ms.append(g.mesh("glove", "satin", 0)); lp = min(g.loops(), key=lambda l: l["arm"].mean()); ms.append(piping("edge", lp, .0042, "satin", 1))
        if s == 1:
            k = int(np.argmax(lp["n"] @ np.array([.5, .3, .8]))); B_ = put(bow(.034, .016, .040), lp["p"][k] + lp["n"][k] * .009, lp["n"][k], up=-_ax); m = merge(B_); bw = finish("bow", *m, "satin", 1, w=np.repeat(lp["w"][k:k + 1], len(m[0]), 0), torso=False, arm=1.0)
    return ms + pair([bw]), {"hide": []}


@garment("diamond-cuffs")
def _():
    S, M = [], []
    for k in np.linspace(.014, .050, 4):
        q, n = wrist(k, .0050, 90); e, ix = even(q, .0086); S += [gem(v, .0040, 6, .65, n[i]) for v, i in zip(e, ix)]; M.append(tube(q - n * .0015, .0036, 7, closed=True)[:2])
    return pair([A("stones", S, "gem", 0), A("silver", M, "silver", 1)]), NO


@garment("candy-bracelet")
def _():
    Z = [[], [], []]
    for j, k in enumerate((.014, .026, .038)):
        q, n = wrist(k, .0062, 90, .001); e, ix = even(q, .0092)
        for i, (v, x) in enumerate(zip(e, ix)):
            t = np.cross(n[x], _ax); a = np.linspace(0, PI2, 16, endpoint=False); Z[(i + j) % 3].append(tube(v + np.outer([-.0036, -.0028, .0028, .0036], t), np.array([.0036, .0052, .0052, .0036]), 12)[:2])
    return pair([A(f"b{i}", z, "cotton", i) for i, z in enumerate(Z)]), NO


@garment("pearl-belt")
def _():
    P = []
    for d, r in ((.011, .0046), (0, .0058), (-.012, .0046)):
        p, n = waist_ring(1.158 + d, .020 + r, .006, 200); e, ix = even(p, r * 2.04); P += [sphere(v, r, 10, 7) for v in e if abs(v[0]) > .016 or v[2] < 0]
    p, n = waist_ring(1.158, .030, .006); c = p[0]
    ms = [W("pearls", P, "pearl", 0), W("clasp", shift([pillow(heart2(.022), .009, 7, .3)], c), "vinyl", 1), W("rim", shift([tube(np.column_stack([heart2(.0232, 60), np.zeros(60)]), .0020, 7, closed=True)[:2], gem((0, 0, .008), .0052, 8, .6)], c), "gem", 0)]
    return ms, NO


@garment("big-buckle")
def _():
    p, n = waist_ring(1.050, .0210, .012); ms = [W("belt", [tube(p, .0170, 10, closed=True, flat=.18, up=n)[:2]], "leather", 0)]
    c = p[0] + [0, 0, .006]; plate = [(q * [1.45, 1, 1], t) for q, t in [disc(.031, .007)]]; rope = [(q * [1.45, 1, 1], t) for q, t in [tube(circle(.0315, 60) + np.array([0, 0, .002]), .0032, 7, closed=True)[:2]]]
    rays = [tube(np.array([[np.cos(a) * .026, np.sin(a) * .016, .0060], [np.cos(a) * .040, np.sin(a) * .026, .0036]]), .0010, 5)[:2] for a in np.arange(20) * PI2 / 20]
    st = [gem(p[i] + n[i] * .0035, .0036, 6, .7, n[i]) for i in range(8, 143, 5)]
    return ms + [W("buckle", shift(plate + rope + rays, c), "gold", 1), W("star", shift(put([facet(star2(.018), .006)], np.array([0, 0, .007]), (0, 0, 1)), c), "gem", 2), W("studs", st, "gold", 1)], NO


@garment("flamingo-ring")
def _():
    y0 = .985; a = np.linspace(0, PI2, 90, endpoint=False); p, n = ring_points(lambda q: y0, 90, off=.078)
    r_ = np.hypot(p[:, 0], p[:, 2]); rr = r_.max() * .62 + r_ * .38; p = np.stack([np.sin(a) * rr * 1.03, 0 * a + y0, np.cos(a) * rr], 1); up = np.stack([np.sin(a), 0 * a, np.cos(a)], 1)
    w = lambda m: bone_mix(len(m[0]), hips=1); T = tube(p, .066, 18, closed=True, up=up)[:2]
    f = p[82]; d = up[82]; s = np.linspace(0, 1, 36)  # the neck curls up from the front of the ring
    from scipy.interpolate import CubicSpline
    e = CubicSpline(np.linspace(0, 1, 6), np.array([[0, .00], [.095, .085], [.100, .185], [.040, .255], [.035, .315], [.085, .345]]))(s); c = f + np.outer(e[:, 0], d) + np.outer(e[:, 1], [0, 1, 0])
    neck = tube(c, .043 - .017 * s, 16)[:2]; hd = c[-1]; head = sphere(hd, .037, 20, 14, (1, .95, 1.05)); side_ = np.cross([0, 1, 0], d)
    q = np.linspace(0, 1, 12); bk = hd + np.outer(.030 + .055 * q, d) + np.outer(-.004 - .060 * q ** 1.8, [0, 1, 0]); beak = tube(bk, .0175 * (1 - q ** 2) + .002, 12)[:2]; k = 5
    pale = tube(bk[:k + 1], .0182 * (1 - q[:k + 1] ** 2) + .002, 12)[:2]
    eyes = [sphere(hd + side_ * g * .031 + d * .014 + [0, .010, 0], .0068, 12, 8) for g in (1, -1)]
    F = []
    for g in (1, -1):  # little wings on the ring
        i = (82 + g * 16) % 90
        for j in range(4):
            u = np.linspace(0, 1, 10); o = p[i] + up[i] * .062 + [0, .024 - .020 * j, 0]; tg = np.cross([0, 1, 0], up[i]) * g; F.append(tube(o + np.outer(u * (.100 - .015 * j), tg) + np.outer(.030 * u ** 2 - .008 * j * u, [0, 1, 0]) - np.outer(u ** 2 * .018, up[i]), .0150 * np.sin(np.clip(.15 + .82 * u, 0, 1) * np.pi) ** .6, 9, flat=.5, up=np.tile(up[i], (10, 1)))[:2])
    tail = [tube(p[37] + up[37] * .05 + np.outer(np.linspace(0, .11, 9), up[37] * .55 + [0, .8, 0] + side_ * j * .35), .017 * np.sin(np.linspace(.6, 3.0, 9)) ** .7, 9, flat=.5)[:2] for j in (-1, 0, 1)]
    mk = lambda nm, ps, k_, z: (lambda m: finish(nm, *m, k_, z, w=w(m), morphs={x: np.zeros_like(m[0]) for x in ("district",)}))(merge(ps))
    return [mk("ring", [T, neck, head], "vinyl", 0), mk("beak", [beak] + eyes, "vinyl", 1), mk("wings", F + tail + [pale], "vinyl", 2)], {"hide": [], "arms": 40}


# ---------------------------------------------------------------- bags
@garment("dream-bag")
def _():
    at = BAG_AT; c = at + [0, -.168, 0]
    body = put([rbox(np.zeros(3), (.078, .056, .034), exp=.28, n=48, m=26, taper=.16)], c, FACE); flap = put([rbox((0, .026, .005), (.0745, .032, .0325), exp=.28, n=48, m=22)], c, FACE)
    h = strap(at, .042, .118, .0050); bw = put(bow(.036, .017, .040), c + [.041, .012, 0], SIDE); g = put([gem((0, 0, .046), .0070, 10, .6), sphere((.044, .046, 0), .0065, 10, 7), sphere((-.044, .046, 0), .0065, 10, 7)] + [sphere((x, -.056, z), .0050, 8, 6) for x in (-.058, .058) for z in (-.022, .022)], c, FACE)
    ln = put([tube(np.column_stack([np.array([-.0755, -.072, 0, .072, .0755]), np.array([.020, -.004, -.0075, -.004, .020]), np.array([.024, .0368, .0378, .0368, .024])]), .0020, 6)[:2]], c, FACE)
    return bag(at, [B("body", body, "leather", 0), B("flap", flap + bw + [h], "leather", 1), B("metal", g + ln, "gold", 2)])


@garment("quilted-bag")
def _():
    at = BAG_AT; c = at + [0, -.205, 0]; W_, H_, D = .074, .050, .024
    u, v = np.meshgrid(np.linspace(-1, 1, 65), np.linspace(-1, 1, 45), indexing="ij"); X, Y = u * W_, v * H_
    q = np.abs(np.sin((X + Y) * np.pi / .024) * np.sin((X - Y) * np.pi / .024)) ** .45; edge = np.minimum(1 - np.abs(u), 1 - np.abs(v)); fall = smooth(0, .22, edge) ** .5
    P = []
    for s in (1, -1): P.append((np.stack([X, Y, s * (D * (.35 + .65 * fall) + .0050 * q * fall)], -1).reshape(-1, 3), grid_tris(65, 45) if s > 0 else grid_tris(65, 45)[:, ::-1]))
    P.append(rbox(np.zeros(3), (W_, H_, D * .62), exp=.16, n=44, m=18))
    s = np.linspace(-1, 1, 30); fl = tube(np.column_stack([s * W_ * .98, -.004 - .018 * np.cos(s * np.pi / 2) ** .6, D * 1.18 - .012 * np.abs(s) ** 6]), .0032, 7)[:2]
    clasp = [pillow(heart2(.0130), .005, 6), ]; clasp = shift(clasp, (0, -.022, D * 1.18 + .003))
    t = np.linspace(0, np.pi, 90); hp = at + np.stack([0 * t, -.160 + .190 * np.sin(t) ** .5, -np.cos(t) * .062], 1); nn = np.tile([1., 0, 0], (90, 1)); lk = chain(np.vstack([hp, hp[::-1][1:-1] + [1e-4, 0, 0]]), np.vstack([nn, nn[1:-1]]), .0016, .0100); lk = lk[:len(lk) // 2 + 1]
    return bag(at, [B("body", put(P, c, FACE), "leather", 0), B("clasp", put(clasp, c, FACE), "gem", 1), B("line", put([fl], c, FACE), "leather", 0), B("chain", lk, "gold", 2)])


@garment("telephone-purse")
def _():
    at = BAG_AT; c = at + [0, -.200, 0]
    k = dense([[.0005, .050], [.030, .050], [.044, .040], [.060, -.010], [.078, -.040], [.080, -.052], [.0005, -.053]], 34); a = np.linspace(0, PI2, 56, endpoint=False)
    sq = lambda v: np.sign(v) * np.abs(v) ** .62
    body = loft([np.stack([r * sq(np.cos(a)), y + 0 * a, r * .72 * sq(np.sin(a))], 1) for r, y in k]); body = (body[0], body[1])
    t = np.linspace(-1, 1, 30); rec = [tube(np.stack([t * .076, .074 + .016 * np.cos(t * np.pi / 2), 0 * t], 1), .0115, 14)[:2]] + [sphere((s * .076, .064, 0), .0235, 18, 11, (1, .82, 1)) for s in (1, -1)]; cradle = [rbox((s * .034, .058, 0), (.010, .014, .018), exp=.4) for s in (1, -1)]
    zc = np.array([0, -.004, .040]); dl = [disc(.033, .006)]; holes = [sphere((np.cos(q) * .0225, np.sin(q) * .0225, .0065), .0056, 10, 6, (1, 1, .45)) for q in np.arange(10) * PI2 / 11 + .6]; hub = [pillow(heart2(.0100), .0045, 5)]
    F = lambda ps: put(put(shift(ps, (0, 0, 0)), zc, (0, .42, 1)), c, FACE); w = np.linspace(0, 1, 160); cord = tube(np.stack([-.076 + .020 * w + .006 * np.cos(w * 90), .045 - .085 * w, -.006 + .006 * np.sin(w * 90)], 1) + [-.012, 0, 0], .0017, 5)[:2]
    h = strap(at, .058, .118, .0032)
    return bag(at, [B("phone", put([body] + cradle, c, FACE), "vinyl", 0), B("receiver", put(rec + [cord], c, FACE), "vinyl", 1), B("dial", F(dl), "vinyl", 1), B("holes", F(holes) + [h], "gold", 2), B("hub", F(shift(hub, (0, 0, .006))), "gem", 2)])


@garment("puppy-purse")
def _():
    at = BAG_AT; c = at + [0, -.205, 0]
    a = np.linspace(0, PI2, 52, endpoint=False); k = dense([[.0005, -.050], [.052, -.050], [.062, -.040], [.066, .010], [.062, .030]], 24); body = loft([np.stack([r * 1.08 * np.cos(a), y + 0 * a + .004 * np.cos(2 * a) * (y > 0), r * .72 * np.sin(a)], 1) for r, y in k]); rim = tube(np.stack([.0675 * np.cos(a), .031 + .004 * np.cos(2 * a), .0455 * np.sin(a)], 1), .0055, 8, closed=True)[:2]
    q = np.stack([(np.arange(8) / 8 * PI2)], 1)[:, 0]
    fur = lambda o, r, n, m=.42, sc=(1, 1, 1): [sphere(o, r * .86, 14, 10, sc)] + [sphere(o + np.array([np.sin(i * 2.39996) * np.sqrt(1 - ((2 * i + 1) / n - 1) ** 2), (2 * i + 1) / n - 1, np.cos(i * 2.39996) * np.sqrt(1 - ((2 * i + 1) / n - 1) ** 2)]) * r * .78 * np.array(sc), r * m, 8, 6) for i in range(n)]
    h = np.array([0, .066, .006]); P = fur(h + [0, .030, -.004], .027, 26) + [sphere(h, .027, 18, 12)] + [sphere(h + [0, -.008, .026], .0135, 14, 9, (1, .85, 1.35))]
    for s in (1, -1): P += fur(h + [s * .033, -.004, -.004], .0175, 18, .45, (.8, 1.35, .9)); P += [sphere((s * .024, .036, .036), .0115, 12, 8, (1, .8, 1.1))]
    P += fur(np.array([0, .034, .010]), .030, 22, .42, (1.2, .7, 1))
    E = [sphere(h + [s * .0105, .004, .0235], .0044, 10, 8) for s in (1, -1)] + [sphere(h + [0, -.003, .0440], .0046, 10, 7, (1.3, .9, .8))]
    BW = put(bow(.024, .012, 0), h + np.array([.0, .058, .012]), (0, .3, 1)) + put(bow(.030, .014, .020), np.array([0, .006, .050]), (0, 0, 1))
    hd = [strap(at, .050, .165, .0040)]
    return bag(at, [B("purse", put([body, rim], c, FACE) + hd, "leather", 0), B("poodle", put(P, c, FACE), "velvet", 1), B("bows", put(BW, c, FACE), "satin", 2), B("face", put(E, c, FACE), "glass" if False else "vinyl", 3 if False else 2)])


@garment("hatbox-stack")
def _():
    at = BAG_AT; ms = []; a = np.linspace(0, PI2, 56, endpoint=False)
    can = lambda r, y0, y1: loft([np.stack([q * np.cos(a), y + 0 * a, q * np.sin(a)], 1) for q, y in ((.0005, y1), (r, y1), (r, y0), (.0005, y0))])
    big, small = -.265, -.170
    c = lambda y: at + [.010, y, 0]
    ms.append(B("big", shift([can(.082, -.045, .045)], c(big)), "satin", 0)); ms.append(B("biglid", shift([can(.0855, .026, .049)], c(big)), "satin", 1)); ms.append(B("small", shift([can(.060, -.044, .030)], c(small)), "satin", 1)); ms.append(B("smalllid", shift([can(.0630, .012, .034)], c(small)), "satin", 0))
    rb = [tube(np.array([[s * .0865 * np.cos(b), -.045, s * .0865 * np.sin(b)], [s * .0865 * np.cos(b), .050, s * .0865 * np.sin(b)]]), .0065, 6, flat=.3, up=np.tile([np.cos(b), 0, np.sin(b)], (2, 1)))[:2] for b in (0, np.pi / 2) for s in (1, -1)]
    rs = [tube(np.array([[s * .0640 * np.cos(b), -.044, s * .0640 * np.sin(b)], [s * .0640 * np.cos(b), .035, s * .0640 * np.sin(b)], [.004 * s * np.cos(b), .037, .004 * s * np.sin(b)]]), .0055, 6, flat=.35)[:2] for b in (0, np.pi / 2) for s in (1, -1)]
    ms.append(B("ribbon", shift(rb, c(big)) + shift(rs, c(small)) + put(bow(.046, .022, .0), c(small) + [0, .048, 0], (.6, .7, .4)) + [strap(at, .040, .130, .0026)], "satin", 2))
    return bag(at, ms)


@garment("beach-tote")
def _():
    at = BAG_AT; c = at + [.006, -.215, 0]; a = np.linspace(0, PI2, 72, endpoint=False); y = np.linspace(-.066, .056, 40)
    r = .074 + .020 * (y + .066) / .122; weave = lambda yy, k: 1 + .014 * np.sin(yy * PI2 / .0100) * np.sign(np.sin(a * 18 + k * np.pi))
    rows = [np.stack([R * np.cos(a) * weave(v, int(v / .005)) * .46, v + 0 * a, R * np.sin(a) * weave(v, int(v / .005))], 1) for R, v in zip(r, y)]; body = [loft([rows[0] * [.01, 1, .01]] + rows)]
    rim = [tube(np.stack([.0945 * np.cos(a) * .46, .056 + 0 * a, .0945 * np.sin(a)], 1), .0052, 8, closed=True)[:2]]
    PM = [sphere((.0945 * np.cos(k) * .50, .045, .0945 * np.sin(k) * 1.04), .0105, 12, 8) for k in np.arange(20) * PI2 / 20]; t = np.linspace(0, np.pi, 30)
    hs = [tube(np.vstack([at + [s * .012, -.160, -.050], at + np.stack([s * .012 * (1 - np.sin(t)), -.130 + .160 * np.sin(t) ** .6, -np.cos(t) * .046], 1), at + [s * .012, -.160, .050]]) + [.003, 0, 0], .0045, 8)[:2] for s in (1, -1)]
    tw = put([rbox((.0, .070, .0), (.052, .022, .020), exp=.6)], c, FACE)
    return bag(at, [B("straw", shift(body + rim, c), "knit", 0), B("pompoms", shift(PM, c), "velvet", 1), B("handles", hs + tw, "leather", 2)])


# ---------------------------------------------------------------- things to hold
def upright(parts, c=None, d=UPR):
    """Local y runs along the held axis."""
    z = np.array([.10, -.25, 1.]); z = z - d * (z @ d); return put(parts, HOLD if c is None else c, z, d)


def turned(prof, n=40):
    a = np.linspace(0, PI2, n, endpoint=False); return loft([np.stack([r * np.cos(a), y + 0 * a, r * np.sin(a)], 1) for r, y in prof][::-1])


@garment("lipstick-clutch")
def _():
    case = [turned([(.0005, -.075), (.026, -.075), (.028, -.071), (.028, .010), (.0005, .010)])]; gold = [turned([(.0285, .000), (.0300, .003), (.0300, .012), (.0240, .014), (.0240, .058), (.0005, .058)]), tube(circle(.0285, 40)[:, [0, 2, 1]] + [0, -.050, 0], .0022, 7, closed=True)[:2]]
    a = np.linspace(0, PI2, 40, endpoint=False); rows = []
    for v in np.linspace(0, 1, 16):
        r = .0205 * np.sqrt(np.clip(1 - np.clip((v - .72) / .285, 0, 1) ** 2, 0, 1)) + .0003; rows.append(np.stack([r * np.cos(a), .056 + .070 * v + 1.05 * r * np.cos(a) * smooth(.4, 1, v) * .75, r * np.sin(a)], 1))
    st = [loft(rows[::-1])]; hs = [(p + [0, -.022, .0275], t) for p, t in [pillow(heart2(.0125), .003, 5, .2)]]
    return held([R("stick", upright(st), "vinyl", 0), R("case", upright(case), "vinyl", 1), R("bands", upright(gold + hs), "gold", 2)], "handR", palm(.026), HOLD - UPR * .030), grip("cup")


@garment("star-award")
def _():
    base = [turned([(.0005, -.052), (.034, -.052), (.035, -.048), (.032, -.030), (.026, -.026), (.0005, -.026)])]; G_ = [turned([(.0005, -.028), (.020, -.028), (.012, -.018), (.0085, .010), (.0085, .050), (.014, .066), (.0005, .070)]), tube(circle(.0335, 40)[:, [0, 2, 1]] + [0, -.034, 0], .0020, 7, closed=True)[:2]]
    G_ += [(p + [0, .122, 0], t) for p, t in [facet(star2(.062, .46), .020)]]
    for s in (1, -1):
        t = np.linspace(0, 1, 16); G_.append(tube(np.stack([s * (.010 + .034 * np.sin(t * 2.6)), .030 + .055 * t, 0 * t], 1), .0040 * (1 - .5 * t), 8)[:2])
    return held([R("base", upright(base), "vinyl", 1), R("gold", upright(G_), "gold", 0)], "handR", palm(.010), HOLD + UPR * .02), grip("rod")


@garment("beach-ball")
def _():
    c = HOLD + np.array([-.035, .085, .075]); r = .098; Z = [[], [], []]; b = np.linspace(.08, np.pi - .08, 20); R_ = np.array([[.92, .38, 0], [-.38, .92, 0], [0, 0, 1.]])
    for k in range(6):
        a = np.linspace(k * PI2 / 6, (k + 1) * PI2 / 6, 12); p = np.stack([np.sin(b)[None] * np.sin(a)[:, None], np.broadcast_to(np.cos(b), (12, 20)), np.sin(b)[None] * np.cos(a)[:, None]], -1).reshape(-1, 3) * r; t = grid_tris(12, 20)
        if (np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]) * p[t[:, 0]]).sum() < 0: t = t[:, ::-1]
        Z[(k % 2) if k % 2 else (0 if k % 4 == 0 else 2)].append((p @ R_ + c, t))
    Z[1] += [(sphere(np.array([0, s * r * .985, 0]), .014, 12, 6, (1, .3, 1))[0] @ R_ + c, sphere(np.zeros(3), 1, 12, 6)[1]) for s in (1, -1)]
    return held([R(f"s{i}", z, "vinyl", i) for i, z in enumerate(Z)], "handR", palm(.030), c - np.array([-.030, .080, .035])), grip("cup")


@garment("ice-lolly")
def _():
    o = heart2(.052, 90) * [1.0, 1.06]; a = np.arctan2(o[:, 0] - .040, o[:, 1] - .036); bc = np.array([.046, .030]); d = np.linalg.norm(o - bc, axis=1); br = .021
    o = np.where((d < br)[:, None], bc + (o - bc) / np.maximum(d, 1e-6)[:, None] * br * -0.55 + 0 * o, o); body = [(p + [0, .112, 0], t) for p, t in [pillow(o, .0145, 8)]]
    ic = heart2(.0535, 90) * [1.0, 1.06]; ic[:, 1] = np.maximum(ic[:, 1], .000 + .006 * np.sin(ic[:, 0] * 170)); ic = np.where((np.linalg.norm(ic - bc, axis=1) < br + .001)[:, None], bc + (ic - bc) * -.5, ic); ice = [(p * [1, 1, 1.12] + [0, .1125, 0], t) for p, t in [pillow(ic, .0148, 8)]]
    rng = np.random.default_rng(2); sp = [sphere((rng.uniform(-.036, .026), .112 + rng.uniform(.010, .036), .0165), .0026, 7, 5, (1.6, .7, .8)) for _ in range(16)]
    st = [rbox((0, .015, 0), (.0075, .055, .0028), exp=.35)]
    return held([R("ice", upright(body), "vinyl", 0), R("icing", upright(ice), "satin", 1), R("sprinkles", upright(sp), "vinyl", 0), R("stick", upright(st), "cotton", 2)], "handR", palm(.004), HOLD), grip("rod")


@garment("star-mic")
def _():
    S, M = [], [sphere((0, .110, 0), .0290, 22, 14)]
    for i in range(210):
        y = 1 - 2 * (i + .5) / 210; r = np.sqrt(1 - y * y); a = i * 2.39996; n = np.array([np.sin(a) * r, y, np.cos(a) * r]); S.append(gem(np.array([0, .110, 0]) + n * .0288, .0036, 6, .5, n))
    h = [turned([(.0005, -.105), (.0105, -.105), (.0125, -.095), (.0155, .070), (.021, .086), (.0005, .090)])]; b = [tube(circle(q, 36)[:, [0, 2, 1]] + [0, y, 0], .0026, 7, closed=True)[:2] for q, y in ((.0212, .086), (.0150, .040), (.0128, -.092))]
    st = [(p + [0, .058, .0155], t) for p, t in [facet(star2(.0095), .003)]]
    return held([R("stones", upright(S), "gem", 0), R("ball", upright(M), "silver", 0), R("handle", upright(h), "sequin", 1), R("bands", upright(b + st), "gold", 2)], "handR", palm(.013), HOLD), grip("rod")


@garment("heart-pillow")
def _():
    c = HOLD + np.array([.020, .100, .045]); z = (.15, .05, 1); o = heart2(.125, 110); body = [pillow(o, .046, 12)]
    k = np.arange(330); u = np.linspace(0, 1, 330, endpoint=False); e = np.stack([np.interp(u, np.linspace(0, 1, 111), np.r_[o[:, i], o[0, i]]) for i in (0, 1)], 1); n = e - np.array([0, .01]); n /= np.linalg.norm(n, axis=1, keepdims=True)
    rows = [np.column_stack([e + n * (w * (1 + .10 * np.sin(k * 1.1)))[:, None], .0075 * np.sin(k * .62) * w / .026]) for w in (-.004, .008, .018, .026)]; fr = loft(rows); fr = [fr, (fr[0] - [0, 0, .0012], fr[1][:, ::-1])]
    bt = [sphere((0, .014, .0400), .0085, 12, 8, (1, 1, .6))]
    return held([R("pillow", put(body, c, z), "satin", 0), R("frill", put(fr, c, z), "satin", 1), R("button", put(bt, c, z), "gold", 2)], "handR", palm(.030), HOLD + [0, .006, .010]), grip("cup")


# ---------------------------------------------------------------- backs and magic
@garment("heart-guitar")
def _():
    zb = min(-ray(np.array([x, k, 0]), np.array([0, 0, -1.])) for x in (0, .05, .08) for k in (1.05, 1.15, 1.25, 1.33)); c = np.array([.035, 1.100, zb - .060]); z = (0, 0, -1.); ro = .62
    P = lambda q: put(q, c, z, roll=ro); o = heart2(.150, 90); body = [pillow(o, .030, 9)]
    edge = [tube(np.column_stack([o * 1.0, 0 * o[:, 0]]), .0062, 7, closed=True)[:2]]; g = heart2(.090, 60) * [.9, .8] + [-.020, -.030]; guard = [(p + [0, 0, .0275], t) for p, t in [pillow(g, .0050, 4, .2)]]
    neck = [rbox((0, .290, .026), (.0170, .200, .0085), exp=.3)]; head = [(p + [0, .530, .024], t) for p, t in [facet(star2(.056, .55), .013)]]
    M = [tube(np.array([[-.0165, y, .0350], [.0165, y, .0350]]), .0014, 5)[:2] for y in .100 + .38 * (1 - .92 ** np.arange(13)) / (1 - .92 ** 13)] + [tube(np.array([[x, -.070, .040], [x, .490, .0375]]), .0008, 4)[:2] for x in (-.010, -.0033, .0033, .010)] + [rbox((0, -.072, .037), (.024, .007, .005), exp=.3), rbox((0, .020, .036), (.023, .010, .005), exp=.3)] + [sphere((.062, -.020 - .030 * i, .034), .0085, 12, 7, (1, 1, .7)) for i in range(2)]
    ch = lambda nm, q, k, zz: finish(nm, *merge(P(q)), k, zz, w="chest")
    ms = [ch("body", body + head, "vinyl", 0), ch("guard", edge + guard + neck, "vinyl", 1), ch("metal", M, "gold", 2)]
    # strap from the left shoulder across the chest to the right hip
    a = np.linspace(-.10, PI2 - .10, 110, endpoint=False); ctr = np.array([0, 1.245, 0.]); ax = np.array([-.60, .80, 0.]); u = np.array([.80, .60, 0]); D = np.outer(np.sin(a), u) + np.outer(np.cos(a), [0, 0, 1.]); r = np.array([ray(ctr, d) for d in D]); r = np.minimum(np.nan_to_num(r, nan=.2), .235); r = gaussian_filter1d(r, 3, mode="wrap"); q = ctr + D * (r + .0165)[:, None]
    ms.append(finish("strap", *tube(q, .0135, 8, closed=True, flat=.22, up=D)[:2], "leather", 1)); return ms, NO


@garment("ribbon-wings")
def _():
    y = 1.235; zb = min(-ray(np.array([x, k, 0]), np.array([0, 0, -1.])) for x in (0, .04) for k in (y - .04, y, y + .05)); c = np.array([0, y, zb - .050]); z = (0, .04, -1.); K, S = [], []
    out, sw = [], []
    for w, h, tilt, dy, dz in ((.340, .150, .42, .030, 0), (.250, .110, -.30, -.030, .022)):
        B_ = bow(w, h, 0, puff=.20, droop=.02)
        for i, s in enumerate((1, -1)):
            p, t = B_[i]; cs, sn = np.cos(tilt * s), np.sin(tilt * s); q = np.stack([p[:, 0] * cs - p[:, 1] * sn, p[:, 0] * sn + p[:, 1] * cs + dy, p[:, 2] + dz + .34 * np.abs(p[:, 0]) * .5], 1); out.append((q, t)); sw.append(np.abs(p[:, 0]) / w * .35)
    T = bow(.18, .090, .78); tl = T[-2:]; kn = [sphere((0, 0, .030), .036, 18, 12, (.9, 1.15, .8))]
    p, t = merge(put(out, c, z)); q, tt = merge(put(tl, c, z))
    return [finish("loops", p, t, "satin", 0, w="chest", sway=np.concatenate(sw)), finish("tails", q, tt, "satin", 0, w="chest", sway=np.tile(np.linspace(0, .9, 18), 14)), finish("knot", *merge(put(kn + [gem((0, 0, .058), .014, 12, .6)], c, z)), "satin", 1, w="chest")], NO


@garment("spotlight-hearts")
def _():
    rng = np.random.default_rng(3); S, D = [], []
    for i in range(24):
        a = i * 2.39996; r = .40 + .07 * np.sin(i * 1.7); c = np.array([np.sin(a) * r, .30 + 1.40 * i / 23, np.cos(a) * r * .8]); S += put([pillow(heart2(rng.uniform(.012, .028)), .007, 6)], c, np.array([np.sin(a) * .4, .1, 1.]), roll=rng.uniform(-.5, .5)); D += [sphere(c + rng.normal(0, .04, 3), rng.uniform(.0018, .0034), 6, 5) for _ in range(4)]
    return [finish("hearts", *merge(S), "glow", 0, w="chest", sway=.8), finish("sparks", *merge(D), "glow", 1, w="chest", sway=.8)], NO
