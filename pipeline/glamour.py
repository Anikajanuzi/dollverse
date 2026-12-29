"""Glamour World: the clothes and shoes. Five collections, all original designs, cut with the same tools as the other worlds."""
import numpy as np
from scipy.ndimage import gaussian_filter1d

from couture import FRONT, on, on_front, pillow_at, rosette, shoulder_strap, tops, tuft_ring, tufts, turned_collar
from garments import (Last, above, arms_to, armhole, below, belt, braid, cut, foot_w, garment, heel_post, jacket_open, legs_only, lift_of, no_arms, pair, pants,
                      piece, puff, rbox, ring_points, scoop, side, sleeve, sweetheart, torso)
from geom import Shell, beads, bone_mix, carry, finish, gem, grid_tris, hem_ring, merge, piping, ray, ruffle, skirt, smooth, sphere, tube
from gltfio import Mesh
from mhbase import J, district
from trinkets import bow, facet, heart2, pillow, put, star2

PI2 = 2 * np.pi
ARM = J("handL") - J("foreArmL"); ARM = ARM / np.linalg.norm(ARM)


# ---------------------------------------------------------------- shared
def wide_straps(top=1.300, x=0.088, w=0.0125, back=0.035):
    """Sweetheart front with proper shoulder straps."""
    def f(px, y, z, a):
        k = smooth(-0.04, 0.05, z)
        t = top + 0.020 * np.exp(-((np.abs(px) - 0.066) / 0.040) ** 2) * k - back * (1 - k)
        return np.maximum(t - y, np.minimum(w - np.abs(np.abs(px) - x), 1.475 - y))
    return f


def sewn(name, parts, kind, zone, **k):
    parts = [q for q in parts if np.isfinite(q[0]).all()]  # stitches that fell past the edge of the cloth
    return finish(name, *merge(parts), kind, zone, **k)


def bow_at(name, x, y, w, h, tail, zone=2, kind="satin", out=0.010, z=(0, 0, 1)):
    return sewn(name, put(bow(w, h, tail), on_front(x, y) + [0, 0, out], z), kind, zone)


def buttons(xs, ys, r=0.0055, out=0.012, kind="gold", zone=2, name="buttons"):
    return sewn(name, [sphere(on_front(x, y, out), r, 12, 8, (1, 1, .55)) for x, y in zip(np.broadcast_to(xs, len(ys)), ys)], kind, zone)


def sleeves_of(b, lo=1.0):
    return [l for l in b.loops() if l["arm"].mean() > lo]


def open_front(m, deg, deg2=None):
    """Turns a closed skirt into the skirt of a coat: a gap down the front, wider towards the hem."""
    nu, nv = m.grid
    q = m.p[m.t].mean(1)
    a = np.degrees(np.abs(np.arctan2(q[:, 0], q[:, 2])))
    y0, y1 = m.p[:, 1].max(), m.p[:, 1].min()
    lim = deg + ((deg2 or deg) - deg) * (y0 - q[:, 1]) / (y0 - y1)
    m.t = m.t[a > lim]
    # the edge runs along the grid, so the front stays a clean line
    return m


def edge_line(m, deg, deg2, s):
    """The front edge of an opened skirt, waist to hem, for binding."""
    nu, nv = m.grid
    G, W, S = m.p.reshape(nu, nv, 3), m.w.reshape(nu, nv, -1), m.attrs["sway"].reshape(nu, nv)
    a = np.degrees(np.abs(np.arctan2(G[..., 0], G[..., 2])))
    P, w, sw = [], [], []
    for j in range(nv):
        lim = deg + ((deg2 or deg) - deg) * j / (nv - 1)
        ok = np.where((G[:, j, 0] * s > 0) & (a[:, j] >= lim) & (a[:, j] < 90))[0]
        i = ok[np.argmin(a[ok, j])]
        P.append(G[i, j]); w.append(W[i, j]); sw.append(S[i, j])
    return gaussian_filter1d(np.array(P), 1.0, axis=0, mode="nearest"), np.array(w), np.array(sw)


def bind(name, m, deg, deg2, r, kind, zone):
    out = []
    for s in (1, -1):
        p, w, sw = edge_line(m, deg, deg2, s)
        q = tube(p, r, 7)[:2]
        out.append(finish(name, *q, kind, zone, w=np.repeat(w, 7, 0), sway=np.repeat(sw, 7), morphs={k: np.zeros_like(q[0]) for k in m.morphs}))
    return out


def fringe(name, lp, count, length, kind, zone, d=(0, -1.0, 0), r=0.0022, sway=0.5, seed=1, step=5):
    """Loose strands hanging from a seam. d: direction, or one per point of the seam."""
    rng = np.random.default_rng(seed)
    P, N = lp["p"], len(lp["p"])
    d = np.broadcast_to(np.asarray(d, float), (N, 3))
    f = (np.arange(count) + 0.5) / count * (N - 1)
    s = np.linspace(0, 1, step)
    pts, tri, idx, sw = [], [], [], []
    for k, u in enumerate(f):
        i = int(round(u))
        i0 = int(u); q = P[i0] * (1 - (u - i0)) + P[min(i0 + 1, N - 1)] * (u - i0)
        L = length * rng.uniform(0.86, 1.06)
        c = q + d[i] * (s * L)[:, None] + lp["n"][i] * (0.003 + 0.004 * np.sin(s * 2.5))[:, None] + rng.normal(0, 0.0022, 3) * s[:, None]
        p, t = tube(c, r * np.array([1, 1, 1, .9, .5])[:step] if step == 5 else r, 4)[:2]
        pts.append(p); tri.append(t + 4 * step * k); idx += [i] * (4 * step); sw.append(np.repeat(s ** 1.2, 4) * sway)
    p = np.concatenate(pts); idx = np.array(idx)
    return Mesh(name, p, np.concatenate(tri), lp["w"][idx], material=kind, attrs={"sway": np.concatenate(sw) + lp["sway"][idx], "cov": np.stack([p[:, 1], lp["arm"][idx]], 1)},
                morphs={"district": district(p), **{k: v[idx] for k, v in lp["m"].items()}}, extras={"zone": zone, "tri": 1})


def on_skirt(sk, cells, build):
    """Ornaments sewn on a skirt: build(centre, normal, i) gives parts; they swing with the cloth."""
    n, r = sk.grid
    G, N = sk.p.reshape(n, r, 3), sk.n.reshape(n, r, 3)
    parts, at = [], []
    for q, (i, j) in enumerate(cells):
        i = int(i) % (n - 1)
        for p in build(G[i, j] + N[i, j] * 0.003, N[i, j], q):
            parts.append(p); at.append(np.full(len(p[0]), i * r + j))
    p, t = merge(parts); at = np.concatenate(at)
    return p, t, dict(w=sk.w[at], sway=sk.attrs["sway"][at], morphs={a: m[at] for a, m in sk.morphs.items()})


def dressed(name, sk, cells, build, kind, zone):
    p, t, k = on_skirt(sk, cells, build)
    return finish(name, p, t, kind, zone, **k)


# ---------------------------------------------------------------- shoes
def pump(kind, zone=0, sole=("leather", 1), heel=None, th=0.50, T=0.006, r=(0.017, 0.0055), point=0.014, vamp=0.0, off=0.0032, square=False):
    L = Last(off=off, point=point)
    f = lambda p: 0.055 - p[:, 1] - 0.062 * smooth(0.03, 0.10, p @ L.d) + 0.09 * smooth(0.125 - vamp, 0.150 - vamp, p @ L.d)
    p, t = cut(L.points(), L.tris(), f)
    ms = [piece("shoe", p, t, kind, zone), piece("sole", *L.sole(lambda u: 0.004 if u < 0.6 else T, wide=-0.001), *sole)]
    h = heel_post(th, T, *r, L, square=square)
    ms.append(piece("heel", *h, *(heel or (kind, zone)), w=bone_mix(len(h[0]), footL=1)))
    return L, ms, {"heel": th, "lift": lift_of(th, T), "hide": []}


def toe_at(L, s, y, x=0.0):
    k = int(np.argmin(np.abs(L.S - s)))
    c = L.d * s + L.x * (L.C[k, 0] + x); c[1] = y
    return c


def ankle(y, r, off=0.003, flat=0.3, n=40):
    o = J("footL").copy(); o[1] = y
    D = np.array([[np.sin(a), 0, np.cos(a)] for a in np.linspace(0, PI2, n, endpoint=False)])
    q = np.array([o + d * (ray(o, d, False, far=False) + off) for d in D])
    for _ in range(2):
        q = (np.roll(q, 1, 0) + 2 * q + np.roll(q, -1, 0)) / 4
    return tube(q, r, 8, closed=True, flat=flat, up=D)[:2], q, D


def over_foot(L, s, w, out=0.0015, flat=0.24, lo=-0.55):
    P = L.points().reshape(L.n, L.m, 3)
    top = sorted([j for j in range(L.m) if np.sin(L.ang[j]) > lo], key=lambda j: L.ang[j] if L.ang[j] < 4 else L.ang[j] - PI2)
    k = int(np.argmin(np.abs(L.S - s)))
    q = P[k, top]; up = q - (L.d * L.S[k] + L.x * L.C[k, 0] + np.array([0, L.C[k, 1], 0]))
    up /= np.linalg.norm(up, axis=1, keepdims=True)
    return tube(q + up * out, w, 8, flat=flat, up=up)[:2]


def shin(y):
    """Middle of the left lower leg at height y."""
    k = (y - .066) / .447
    o = J("footL") * (1 - k) + J("lowerLegL") * k
    o = o.copy(); o[1] = y
    return o


def on_shin(y, a, out):
    o = shin(y); d = np.array([np.sin(a), 0, np.cos(a)])
    return o + d * (ray(o, d, False, far=False) + out), d


# ================================================================ DREAM HOUSE
@garment("dreamday-dress")
def _():
    on()
    b = Shell(above(1.105, 0.03), wide_straps(1.298), no_arms(-0.02), offset=0.0062, relax=12, bridge=60).drape(-0.02, gravity=0.2, frames=14, bend=2.0)
    under = skirt("petticoat", "tulle", 1.12, 0.565, 0.235, folds=17, fold=0.022, power=0.70, legs=0.5, rows=18, n=144, zone=1, clear=0.007, seed=3, sway=0.8, drape={"bend": 0.3, "extra": 0.05})
    sk = skirt("skirt", "cotton", 1.13, 0.60, 0.225, folds=13, fold=0.024, power=0.68, legs=0.5, rows=26, n=168, zone=0, clear=0.013, sway=0.8, drape={"over": under, "bend": 0.8, "extra": 0.05})
    ms = [b.mesh("bodice", "cotton", 0), under, sk, piping("hem", hem_ring(sk), 0.0040, "satin", 1), ruffle("underlace", hem_ring(under), 0.020, kind="lace", zone=1, flare=0.3)]
    ms += [piping("edge", l, 0.0024, "satin", 1) for l in b.loops() if l["p"][:, 1].mean() > 1.2]
    ms.append(piping("sash", hem_ring(sk, 1), 0.0098, "satin", 2))
    on(b, sk)
    ms.append(bow_at("waistbow", 0.0, 1.126, 0.046, 0.021, 0.085, out=0.012))
    ms.append(sewn("pearls", [sphere(on_front(0, 1.292 - 0.026 * i, 0.011), 0.0046, 10, 7) for i in range(6)], "pearl", 1))
    return ms, {"arms": 20, "hide": [torso(0.82, 1.26)]}


@garment("heart-knit")
def _():
    on()
    vol = lambda x, y, z, a: 0.0085 + 0.034 * np.sin(np.pi * np.clip((a - 0.02) / 0.42, 0, 1)) ** 0.7 * (np.abs(x) > 0.10)
    b = Shell(above(1.075), scoop(0.086, 0.052, 0.024), arms_to(0.42), offset=vol, relax=12, bridge=50).drape(0.05, gravity=0.6, frames=18, bend=2.5)
    on(b)
    ms = [b.mesh("knit", "knit", 0)]
    ms += [piping("rib", l, 0.0050, "knit", 2) for l in b.loops()]
    p, t = pillow(heart2(0.043, 60), 0.0035, 8, 0.2)
    q = np.array([on_front(x, y + 1.258, 0.011) for x, y in p[:, :2]]); q[:, 2] += p[:, 2]
    ms.append(finish("heart", q, t, "sequin", 1))
    return ms, {"hide": [torso(1.11, 1.40), sleeve(-0.1, 0.34)]}


@garment("bubble-skirt")
def _():
    """Gathered at the waist and again at the hem, so the satin balloons."""
    on()
    sk = skirt("skirt", "satin", 1.085, 0.735, 0.10, folds=15, fold=0.014, rows=26, n=180, zone=0, power=0.55, legs=0.68, clear=0.010, sway=0.5)
    n, r = sk.grid
    G = sk.p.reshape(n, r, 3); t = np.linspace(0, 1, r)
    k = 1 + 0.16 * np.sin(np.pi * np.clip(t, 0, 1)) ** 0.8 - 0.23 * smooth(0.70, 1.0, t)
    G[..., 0] *= k; G[..., 2] *= k; G[..., 1] += 0.030 * smooth(0.80, 1.0, t) ** 2
    from gltfio import normals
    sk.p = G.reshape(-1, 3); sk.n = normals(sk.p, sk.t)
    N = sk.n.reshape(n, r, 3); N[0] = N[-1] = N[0] + N[-1]; sk.n = (N / np.linalg.norm(N, axis=2, keepdims=True)).reshape(-1, 3)
    ms = [sk, piping("band", hem_ring(sk, 0), 0.0105, "satin", 1), piping("hemband", hem_ring(sk), 0.0070, "satin", 1)]
    on(sk)
    ms.append(bow_at("bow", 0.075, 1.075, 0.040, 0.019, 0.070, zone=1, out=0.012, z=(0.35, 0, 1)))
    return ms, {"arms": 14, "hide": [torso(0.79, 1.06)]}


@garment("capri-pants")
def _():
    on()
    b = pants("capris", "cotton", 1.050, 0.285, 0.0066, relax=12)
    ms = [b.mesh("capris", "cotton", 0)] + belt(1.043, 0.0105, "satin", 1, 0.0115, False)
    B = []
    for l in b.loops():
        if l["p"][:, 1].mean() < 0.5:
            ms.append(piping("cuff", l, 0.0046, "satin", 1))
            s = np.sign(l["p"][:, 0].mean()); k = np.argmax(l["p"][:, 0] * s)
            B += put(bow(0.024, 0.012, 0.030), l["p"][k] + [s * 0.007, 0.004, 0], (s, 0, 0.25))
    p, t = merge(B); ms.append(finish("bows", p, t, "satin", 1, torso=False))
    on(b)
    ms.append(buttons([0.0], [1.043], 0.0060, 0.016, "pearl"))
    return ms, {"hide": [torso(0.30, 1.03)]}


@garment("pearl-cardigan")
def _():
    on()
    b = Shell(above(1.125), jacket_open(0.006, 0.050, 1.13, 1.45), scoop(0.074, 0.05, 0.022), arms_to(1.84), offset=lambda x, y, z, a: 0.0130 + 0.003 * smooth(0.3, 1.6, a), relax=14, thick=0.005, bridge=50).drape(0.03, gravity=0.7, frames=20, bend=3.0, gap=0.011)
    on(b)
    ms = [b.mesh("cardigan", "knit", 0)]
    for l in b.loops():
        ms.append(piping("rib", l, 0.0054 if l["arm"].mean() > 1 else 0.0046, "knit", 1))
    big = max(b.loops(), key=lambda l: len(l["p"]))
    ms.append(beads("pearls", big, 0.0026, 0.0105, "pearl", 2, out=0.0062))
    return ms, {"hide": [sleeve(0.05, 1.78), {"y": [1.16, 1.33], "arm": [-9, 0.05], "back": 1}]}


@garment("ribbon-heels")
def _():
    L, ms, ex = pump("satin", 0, ("leather", 1), th=0.50)
    c = toe_at(L, 0.112, 0.060)
    ms.append(piece("bow", *merge(put(bow(0.033, 0.016, 0.026), c, L.d * 0.55 + [0, 0.83, 0], up=(0, 0.6, -0.8))), "satin", 1))
    ms.append(piece("pin", *gem(c + L.d * 0.008 + [0, 0.012, 0], 0.0062, 10, .6, L.d * 0.55 + [0, 0.83, 0]), "gem", 2))
    return pair(ms), ex


# ================================================================ BOUTIQUE ROW
@garment("tweed-jacket")
def _():
    on()
    b = Shell(above(1.050), jacket_open(0.0045, 0.0085), scoop(0.076, 0.050, 0.022), arms_to(1.70), offset=lambda x, y, z, a: 0.0145 + 0.005 * smooth(0, 1.5, a), relax=18, thick=0.005, bridge=70).drape(0.02, gravity=0.7, frames=18, bend=6.0, stiff=20, gap=0.012)
    ms = [b.mesh("jacket", "wool", 0)]
    for l in b.loops():
        ms.append(braid("trim", l, 0.0036, "satin", 1, out=0.001))
        ms.append(piping("binding", l, 0.0044, "satin", 1))
    on(b)
    P, B, F = [], [], []
    for s in (1, -1):
        for x0, y0, w, h in ((0.078, 1.300, 0.029, 0.030), (0.072, 1.128, 0.034, 0.034)):  # patch pockets
            o = np.array([[-w, h], [w, h], [w, -h * .7], [w * .7, -h], [-w * .7, -h], [-w, -h * .7]])
            q = np.concatenate([np.linspace(o[i], o[(i + 1) % 6], 7)[:-1] for i in range(6)])
            c = np.array([on_front(s * (x0 + a), y0 + e, 0.022) for a, e in q])
            P.append(tube(c, 0.0024, 6, closed=True)[:2])
            F.append(tube(np.array([on_front(s * (x0 + a), y0 + h, 0.024) for a in np.linspace(-w, w, 12)]), 0.0044, 7, flat=.6)[:2])
            B.append(sphere(on_front(s * x0, y0 + h - 0.010, 0.026), 0.0048, 12, 8, (1, 1, .55)))
    for i in range(4):
        for s in (1, -1):
            B.append(sphere(on_front(s * 0.0145, 1.365 - 0.075 * i, 0.021), 0.0056, 12, 8, (1, 1, .55)))
    ms += [sewn("pockets", P + F, "satin", 1), sewn("buttons", B, "gold", 2)]
    return ms, {"hide": [sleeve(0.05, 1.63), {"y": [1.08, 1.36], "arm": [-9, 0.05]}]}


@garment("tweed-skirt")
def _():
    on()
    sk = skirt("skirt", "wool", 1.070, 0.665, 0.030, folds=1, fold=0.0, rows=22, n=168, zone=0, power=1.0, legs=0.72, clear=0.0095, sway=0.18)
    ms = [sk, piping("waist", hem_ring(sk, 0), 0.0088, "satin", 1), braid("hembraid", hem_ring(sk), 0.0040, "satin", 1, out=0.001), piping("hem", hem_ring(sk), 0.0046, "satin", 1)]
    on(sk)
    n, r = sk.grid; G = sk.p.reshape(n, r, 3)
    a = np.degrees(np.arctan2(G[:-1, 5, 0], G[:-1, 5, 2])); i = int(np.argmin(np.abs(a - 24)))
    c = G[i, :] + sk.n.reshape(n, r, 3)[i] * 0.002
    k = i * r + np.arange(r)
    ms.append(finish("placket", *tube(c, 0.0034, 6, flat=.6)[:2], "satin", 1, w=np.repeat(sk.w[k], 6, 0), sway=np.repeat(sk.attrs["sway"][k], 6), morphs={m: np.repeat(v[k], 6, 0) for m, v in sk.morphs.items()}))
    ms.append(dressed("buttons", sk, [(i - 4, j) for j in (2, 6, 10, 14, 18)], lambda c, n_, q: [sphere(c + n_ * .001, 0.0060, 12, 8, (1, 1, .7))], "gold", 2))
    return ms, {"hide": [torso(0.72, 1.045)]}


@garment("bow-blouse")
def _():
    on()
    vol = lambda x, y, z, a: 0.0065 + 0.030 * smooth(0.10, 0.5, a) * (0.60 + 0.40 * smooth(0.5, 1.5, a)) * smooth(1.76, 1.58, a)
    b = Shell(above(1.075), below(1.488), arms_to(1.74), offset=vol, relax=10, bridge=40).drape(0.06, gravity=0.8, frames=22, bend=1.2)
    on(b)
    ms = [b.mesh("blouse", "satin", 0)]
    n = min(tops(b, 1.38), key=lambda l: abs(l["p"][:, 0]).mean())
    ms.append(piping("band", n, 0.0085, "satin", 1, out=0.002))
    c = on_front(0, 1.452, 0.012) + [0, 0, 0.012]
    ms.append(sewn("bow", put(bow(0.074, 0.032, 0.150, droop=0.30), c, (0, 0.12, 1)), "satin", 1, w="chest"))
    for sg in (1, -1):
        cf = Shell(lambda x, y, z, a: a - 1.68, lambda x, y, z, a: 1.90 - a, side(sg), offset=0.0070, relax=6)
        ms.append(cf.mesh("cuff", "satin", 1))
    P = [sphere(on_front(0, 1.355 - 0.036 * i, 0.0125), 0.0042, 10, 7, (1, 1, .6)) for i in range(7)]
    A = []
    for k in (0.050, 0.068):
        o = J("handL") - ARM * k; d = np.array([0.2, 0.45, 0.87]); d -= ARM * (d @ ARM); d /= np.linalg.norm(d)
        A.append(sphere(o + d * (ray(o, d, False, False) + 0.009), 0.0044, 10, 7))
    ms.append(sewn("buttons", P, "pearl", 2))
    ms += pair([sewn("cuffbuttons", A, "pearl", 2, torso=False, arm=1.8)])
    return ms, {"hide": [torso(1.10, 1.45), sleeve(0.05, 1.86)]}


@garment("trapeze-coat")
def _():
    on()
    b = Shell(above(1.085), jacket_open(0.0035, 0.006), below(1.462), arms_to(1.62), offset=lambda x, y, z, a: 0.0175 + 0.010 * smooth(0.2, 1.5, a) + 0.006 * smooth(1.25, 1.08, y), relax=44, thick=0.006, bridge=150)
    sk = open_front(skirt("coat", "wool", 1.115, 0.675, 0.150, folds=7, fold=0.018, rows=22, n=240, zone=0, power=0.85, legs=0.45, clear=0.0245, sway=0.6), 1.6, 1.2)
    on(b, sk)
    ms = [b.mesh("bodice", "wool", 0), sk] + bind("edge", sk, 1.6, 1.2, 0.0036, "satin", 1)
    ms.append(ruffle("yoke", hem_ring(sk, 1), 0.001, kind="satin", zone=1, amp=0.0, flare=0.0))
    for l in sleeves_of(b):
        ms.append(piping("cuff", l, 0.0105, "velvet", 1))
    p, t, ids, edge, lp = turned_collar(b, 1.395, 0.020, 0.056, 0.016)
    ms.append(Mesh("collar", p, t, lp["w"][ids], material="velvet", attrs={"sway": np.zeros(len(p)), "cov": np.stack([p[:, 1], lp["arm"][ids]], 1)}, morphs={"district": district(p), **{k: v[ids] for k, v in lp["m"].items()}}, extras={"zone": 1, "tri": 1}))
    B = [sphere(on_front(s * 0.032, y, 0.024), 0.0115, 18, 10, (1, 1, .42)) for y in (1.335, 1.245, 1.155) for s in (1, -1)]
    ms.append(sewn("buttons", B, "pearl", 2))
    return ms, {"arms": 16, "hide": [sleeve(0.05, 1.55), {"y": [0.76, 1.44], "arm": [-9, 0.05]}]}


@garment("mod-shift")
def _():
    on()
    b = Shell(above(1.060), scoop(0.084, 0.046, 0.024), lambda x, y, z, a: 0.018 - armhole(1, 0.116)(x, y, z, a), lambda x, y, z, a: 0.018 - armhole(-1, 0.116)(x, y, z, a), offset=0.0095, relax=40, bridge=160)
    sk = skirt("skirt", "wool", 1.090, 0.690, 0.062, folds=3, fold=0.003, rows=20, n=168, zone=0, power=0.9, legs=0.70, clear=0.0098, sway=0.3)
    on(b, sk)
    ms = [b.mesh("bodice", "wool", 0), sk] + [piping("edge", l, 0.0034, "satin", 1) for l in b.loops() if l["p"][:, 1].mean() > 1.2]
    ms += [ruffle("band", hem_ring(sk, 17), 0.052, kind="wool", zone=1, amp=0.0, flare=0.10, out=0.0075), piping("seam", hem_ring(sk, 1), 0.0060, "satin", 1)]
    P = []
    for s in (1, -1):  # two contrast panels edged from bust to hip
        P.append(tube(np.array([on_front(s * (0.058 + 0.018 * np.cos((y - 1.10) / 0.20 * np.pi)), y, 0.0095) for y in np.linspace(1.33, 1.105, 24)]), 0.0026, 6)[:2])
    ms.append(sewn("lines", P, "satin", 1))
    ms.append(bow_at("bow", 0, 1.108, 0.034, 0.016, 0, zone=1, out=0.011)); ms.append(buttons([0, 0, 0], [1.30, 1.255, 1.21], 0.0072, 0.0125, "pearl"))
    return ms, {"hide": [torso(0.76, 1.36)]}


@garment("two-tone-slingbacks")
def _():
    L = Last(off=0.0032, point=0.012)
    s = lambda p: p @ L.d
    f = lambda p: np.minimum(0.055 - p[:, 1] - 0.062 * smooth(0.03, 0.10, s(p)) + 0.09 * smooth(0.118, 0.143, s(p)), s(p) - 0.052)
    p, t = cut(L.points(), L.tris(), f)
    a = cut(p, t, lambda q: 0.140 - s(q)); c = cut(p, t, lambda q: s(q) - 0.140)
    th, T = 0.40, 0.006
    ms = [piece("shoe", *a, "leather", 0), piece("toecap", *c, "vinyl", 1), piece("sole", *L.sole(lambda u: 0.004 if u < 0.6 else T, wide=-0.001), "leather", 1)]
    h = heel_post(th, T, 0.020, 0.013, L, square=True)
    ms.append(piece("heel", *h, "leather", 0, w=bone_mix(len(h[0]), footL=1)))
    (m, q, D) = ankle(0.062, 0.0040)
    # the sling runs from the vamp round the back of the heel
    k = [i for i in range(40) if D[i, 2] < 0.45]
    sl = q[k] + [0, 0.0, 0]; sl[:, 1] = 0.040 + 0.026 * smooth(0.45, -0.6, D[k, 2])
    ms.append(piece("sling", *tube(sl, 0.0040, 8, flat=.35, up=D[k])[:2], "leather", 0))
    ms.append(piece("buckle", *sphere(sl[3] + D[k[3]] * 0.003, 0.0052, 12, 8), "gold", 2))
    ms.append(piece("bow", *merge(put(bow(0.020, 0.009, 0), toe_at(L, 0.126, 0.052), L.d * .6 + [0, .8, 0], up=(0, .6, -.8))), "vinyl", 1))
    return pair(ms), {"heel": th, "lift": lift_of(th, T), "hide": []}


@garment("gogo-boots")
def _():
    on()
    L = Last(off=0.0050, top=0.12, toe=0.012)
    ms = [piece("foot", L.points(), L.tris(), "vinyl", 0)]
    sh = Shell(below(0.425), above(0.060), side(1), legs_only, offset=lambda x, y, z, a: 0.0072 + 0.005 * smooth(0.30, 0.42, y), relax=18, bridge=20)
    ms += [sh.mesh("shaft", "vinyl", 0), piping("top", max(sh.loops(), key=lambda l: l["p"][:, 1].mean()), 0.0052, "vinyl", 1)]
    th, T = 0.30, 0.012
    ms.append(piece("sole", *L.sole(lambda u: 0.006 + (T - .006) * smooth(.45, .6, u), wide=0.002), "vinyl", 1))
    h = heel_post(th, T, 0.025, 0.023, L, square=True); ms.append(piece("heel", *h, "vinyl", 1, w=bone_mix(len(h[0]), footL=1)))
    z = np.array([on_shin(y, 1.45, 0.0100)[0] for y in np.linspace(0.40, 0.09, 26)])
    ms.append(piece("zip", *merge([tube(z, 0.0022, 6)[:2], sphere(z[1] + [0.004, -0.008, 0], 0.0055, 10, 7, (.6, 1.6, 1))]), "gold", 2))
    ms.append(piece("bows", *merge(put(bow(0.028, 0.014, 0.030), on_shin(0.408, 0.5, 0.017)[0], on_shin(0.408, 0.5, 0)[1])), "vinyl", 1))
    return pair(ms), {"heel": th, "lift": lift_of(th, T), "hide": [torso(-1, 0.405)]}


# ================================================================ RED CARPET
@garment("premiere-gown")
def _():
    """Sequins to the knee, then a burst of tulle."""
    on()
    b = Shell(above(1.03), sweetheart(1.312, 0.030, 0.075), no_arms(0.0), offset=0.0060, relax=14, bridge=50).drape(-0.02, gravity=0.3, frames=14, bend=2.0)
    sk = skirt("skirt", "sequin", 1.060, 0.36, 0.030, folds=1, fold=0.0, rows=30, n=168, zone=0, power=1.0, legs=0.62, clear=0.0072, sway=0.25)
    n, r = sk.grid; G = sk.p.reshape(n, r, 3); y = G[0, :, 1]
    k = 1 - 0.17 * smooth(0.86, 0.52, y) ** 1.2  # drawn in over the knee
    G[..., 0] *= k; G[..., 2] *= k; sk.p = G.reshape(-1, 3)
    ms = [b.mesh("bodice", "sequin", 0), sk]
    base = hem_ring(sk, 22)
    from geom import _from_loop, smooth_loop
    for q, (z, L, fl, f0) in enumerate(((1, 0.500, 0.275, 13), (1, 0.485, 0.225, 17), (2, 0.455, 0.170, 11))):  # tulle tiers from the knee
        lp = smooth_loop(base, 2); m = 26; s = np.linspace(0, 1, m)
        a = np.arctan2(lp["p"][:, 0], lp["p"][:, 2]); N = len(a)
        rad = np.hypot(lp["p"][:, 0], lp["p"][:, 2])[:, None] + 0.003 * (3 - q) + fl * s ** 1.15 + (0.004 + 0.020 * s) * np.sin(f0 * a + q)[:, None] + 0.010 * s * np.sin(f0 * 2.6 * a + 2 * q)[:, None]
        yy = np.maximum(lp["p"][:, 1:2] - L * (1 - 0.10 * s) * s, 0.012) + 0.10 * s ** 2 * 0
        P = np.stack([np.sin(a)[:, None] * rad, np.broadcast_to(yy, rad.shape), np.cos(a)[:, None] * rad], -1).reshape(-1, 3)
        T_ = grid_tris(N, m, True)[:, ::-1]
        e = _from_loop(f"tulle{q}", lp, P, T_, np.repeat(np.arange(N), m), "tulle", z, uv=np.stack([np.repeat(a * 0.22, m), np.tile(s * L, N)], 1), extras={"sheer": 0.75} if q < 2 else {"stars": 1, "sheer": 0.7})
        side_ = smooth(-0.07, 0.07, P[:, 0]); kn = 0.35 * np.tile(s, N) + .25
        e.w = bone_mix(len(P), hips=0.45, upperLegL=.55 * side_ * (1 - kn), upperLegR=.55 * (1 - side_) * (1 - kn), lowerLegL=.55 * side_ * kn, lowerLegR=.55 * (1 - side_) * kn)
        e.attrs["sway"] = np.tile(0.25 + 0.75 * s ** 1.2, N); ms.append(e)
    top = max(b.loops(), key=lambda l: l["p"][:, 1].mean())
    ms.append(beads("neckstones", top, 0.0036, 0.0085, "gem", 2, out=0.001))
    ms.append(beads("kneestones", base, 0.0042, 0.0100, "gem", 2, out=0.004))
    on(b, sk)
    P = []
    for s in (1, -1):  # a spray of stones from the bust to the hip
        for i in range(16):
            u = i / 15; P.append(gem(on_front(s * (0.075 - 0.070 * np.sin(u * 2.6) + 0.02 * u), 1.290 - 0.30 * u, 0.0095), 0.0044 - 0.0014 * u, 8, .7))
    ms.append(sewn("spray", P, "gem", 2))
    return ms, {"arms": 14, "hide": [torso(0.40, 1.25)]}


@garment("cabbage-rose-gown")
def _():
    on()
    b = Shell(above(1.075, 0.05), sweetheart(1.300, 0.022, 0.05), no_arms(0.0), offset=0.0060, relax=12, bridge=40).drape(-0.03, gravity=0.2, frames=14, bend=2.0)
    under = skirt("net", "tulle", 1.095, 0.025, 0.375, folds=19, fold=0.030, rows=24, n=168, zone=1, power=0.78, clear=0.008, legs=0.4, sway=0.9, seed=4, drape={"bend": 0.3, "extra": 0.05})
    lift = lambda a, t: 0.34 * t * np.exp(-((((a + np.pi) % PI2) - np.pi - 0.35) / 0.55) ** 2)
    sk = skirt("skirt", "satin", 1.105, 0.050, 0.385, folds=11, fold=0.070, rows=36, n=220, zone=0, power=0.80, clear=0.016, legs=0.4, sway=0.8, lift=lift, seed=2)
    ms = [b.mesh("bodice", "satin", 0), under, sk, piping("waist", hem_ring(sk, 1), 0.0070, "satin", 2), ruffle("nethem", hem_ring(under), 0.022, kind="lace", zone=1, flare=.3)]
    n = sk.grid[0] - 1
    front = int(0.35 / PI2 * n)
    cells = [(front + d, j) for d, j in ((0, 27), (-5, 25), (6, 26), (-11, 29), (12, 30), (1, 21), (-3, 16), (4, 14), (0, 10), (18, 34), (-17, 34), (3, 5))]
    big = lambda c, m, q: rosette(c + m * .010, (.098, .074, .070, .066, .070, .074, .064, .056, .052, .062, .060, .040)[q], m + [0, .15, 0], 12, q)
    ms.append(dressed("roses", sk, cells, big, "satin", 2))
    leaf = lambda c, m, q: [tube(c + m * .006 + np.outer(np.linspace(0, .095, 7), np.cross(m, [0, np.cos(q * 2.1), np.sin(q * 2.1) + .2])), .024 * np.sin(np.linspace(.3, 3.0, 7)), 7, flat=.28, up=np.tile(m, (7, 1)))[:2]]
    ms.append(dressed("leaves", sk, [(front + d, j) for d, j in ((-8, 27), (9, 24), (-6, 20), (6, 18), (-4, 12), (15, 32), (-14, 31))], leaf, "satin", 1))
    top = max(b.loops(), key=lambda l: l["p"][:, 1].mean())
    ms.append(piping("neck", top, 0.0030, "satin", 2)); on(b)
    ms.append(sewn("corsage", sum([rosette(on_front(x, y) + [0, 0, .010], r, (x * 4, .2, 1), 10, i) for i, (x, y, r) in enumerate(((.082, 1.312, .024), (.052, 1.292, .018), (.100, 1.285, .016)))], []), "satin", 2))
    return ms, {"arms": 24, "hide": [torso(0.12, 1.25)]}


@garment("feather-mini")
def _():
    on()
    b = Shell(above(1.03), sweetheart(1.302, 0.016, 0.05), no_arms(0.0), offset=0.0062, relax=14, bridge=70).drape(0.0, gravity=0.3, frames=14, bend=2.0)
    sk = skirt("skirt", "sequin", 1.060, 0.760, 0.022, folds=1, fold=0.0, rows=18, n=168, zone=0, power=1.0, legs=0.74, clear=0.0080, sway=0.2)
    ms = [b.mesh("bodice", "sequin", 0), sk]
    ms += tuft_ring(hem_ring(sk), 900, 0.062, 0.0085, 1, seed=5, r=0.012, name="plumes")
    top = max(b.loops(), key=lambda l: l["p"][:, 1].mean())
    ms += tuft_ring(top, 460, 0.030, 0.0060, 1, seed=6, r=0.007)
    ms.append(piping("waist", hem_ring(sk, 1), 0.0068, "satin", 2)); on(b, sk)
    ms.append(sewn("brooch", put([gem((0, 0, 0), .0105, 12, .6)] + [gem((np.cos(k) * .0165, np.sin(k) * .0165, 0), .0050, 8, .7) for k in np.arange(8) * PI2 / 8], on_front(0.0, 1.090, .014), (0, 0, 1)), "gem", 2))
    return ms, {"hide": [torso(0.82, 1.25)]}


@garment("big-bow-column")
def _():
    on()
    top = lambda x, y, z, a: np.where(True, 1.318 + 0.95 * np.maximum(x - 0.015, 0) - 0.030 * smooth(0.02, -0.03, z) * (x < .05), 0) - y
    b = Shell(above(1.03), top, below(1.478), lambda x, y, z, a: np.where(x > 0, 0.020 - armhole(1, 0.112)(x, y, z, a), 0.0 - a), offset=0.0064, relax=14, bridge=70).drape(0.0, gravity=0.3, frames=14, bend=2.0)
    sk = skirt("skirt", "satin", 1.060, 0.018, 0.085, folds=6, fold=0.012, rows=36, n=168, zone=0, power=1.5, legs=0.6, clear=0.0080, sway=0.6)
    on(b, sk)
    ms = [b.mesh("bodice", "satin", 0), sk, piping("waist", hem_ring(sk, 1), 0.0085, "velvet", 1)]
    ms += [piping("edge", l, 0.0026, "velvet", 1) for l in b.loops() if l["p"][:, 1].mean() > 1.15]
    # an enormous bow on one hip, its tails trailing to the floor
    c = on_front(-0.105, 1.030) + [-0.02, 0, 0.022]
    B = put(bow(0.165, 0.078, 0.0, droop=0.10), c, (-0.55, 0.06, 1), roll=0.30)
    ms.append(sewn("bow", B, "satin", 2, w=bone_mix(sum(len(q[0]) for q in B), hips=1), torso=True))
    for q, (dx, L, z) in enumerate(((-0.085, 0.92, .055), (0.010, 0.80, .075))):
        s, v = np.meshgrid(np.linspace(0, 1, 40), np.linspace(-1, 1, 11), indexing="ij")
        w_ = 0.020 + 0.052 * smooth(0, .5, s)
        x = c[0] + dx * s ** .7 + v * w_ * .86; y = c[1] - L * s + .05 * np.abs(v) * (s > .97)
        body = np.interp(1.06 - y, np.linspace(0, 1.04, 36), np.hypot(sk.p.reshape(*sk.grid, 3)[0, :, 0], sk.p.reshape(*sk.grid, 3)[0, :, 2]).max() * 0 + np.abs(sk.p.reshape(*sk.grid, 3)[0, :, 2]))
        zz = np.sqrt(np.maximum(body ** 2 - (x * .80) ** 2, .02 ** 2)) + z * smooth(0, .25, s) * .5 + .034 + .020 * s + .010 * np.cos(v * 5 + s * 4 + q) * smooth(0, .3, s)
        p = np.stack([x, y, zz], -1).reshape(-1, 3); t = grid_tris(40, 11)[:, ::-1]
        sf = s.reshape(-1); sd = smooth(-.07, .07, p[:, 0]); lg = .55 * smooth(0, .5, sf)
        ms.append(finish(f"tail{q}", p, t, "satin", 2, w=bone_mix(len(p), hips=1 - lg, upperLegL=lg * sd, upperLegR=lg * (1 - sd)), sway=0.75 * sf ** 1.3, morphs=carry(np.c_[p[:, 0], np.maximum(p[:, 1], .9), p[:, 2]], k=24, torso=True, soft=.05)))
    ms.append(sewn("brooch", put([gem((0, 0, 0), .016, 12, .55)], c + [-.006, .002, .046], (-.4, 0, 1)), "gem", 1))
    return ms, {"arms": 12, "hide": [torso(0.10, 1.27)]}


@garment("glamour-stole")
def _():
    on()
    sh = Shell(lambda x, y, z, a: a + 0.24, lambda x, y, z, a: 0.95 - a, lambda x, y, z, a: np.where(z > 0.02, np.abs(x) - 0.100, 1), lambda x, y, z, a: y - 1.24, below(1.440), offset=0.016, relax=14)
    ms = [sh.mesh("stole", "velvet", 0), tufts(sh, 2300, 0.036, 0.0062, seed=4, stand=0.60)]
    rng = np.random.default_rng(1)
    for s in (1, -1):  # the ends fall down the front
        c = np.array([on_front(s * (0.092 - 0.020 * k), 1.335 - 0.250 * k, 0.026) for k in np.linspace(0, 1, 34)]); c = gaussian_filter1d(c, 3, axis=0, mode="nearest")
        lp = {"p": c, "n": np.tile([s * .25, 0, .97], (34, 1)), "w": bone_mix(34, chest=1.0), "m": {}, "sway": .35 * np.linspace(0, 1, 34) ** 1.4, "arm": np.full(34, -.25)}
        r = 0.024 * np.sin(np.linspace(.6, np.pi - .35, 34)) ** .5
        ms.append(finish("end", *tube(c, r, 9, flat=.6)[:2], "velvet", 0, w="chest", sway=np.repeat(lp["sway"], 9)))
        f = tuft_ring({**lp, "p": c, "n": lp["n"]}, 330, 0.034, 0.0062, 0, seed=8 + s, r=0.022)[1]; f.p = np.where(np.isfinite(f.p), f.p, 0); ms.append(f)
    ms.append(sewn("clasp", put([gem((0, 0, 0), .013, 12, .6)] + [gem((np.cos(k) * .020, np.sin(k) * .020, 0), .0052, 8, .7) for k in np.arange(9) * PI2 / 9], on_front(.092, 1.300, .050), (.3, 0, 1)), "gem", 1, w="chest"))
    return ms, {"hide": [sleeve(0.05, 0.80)]}


@garment("marabou-mules")
def _():
    L = Last(off=0.0034, point=0.004)
    f = lambda p: np.minimum(p @ L.d - 0.070, 0.120 - p @ L.d + 9 * (p[:, 1] < .012))
    p, t = cut(L.points(), L.tris(), f); th, T = 0.50, 0.010
    ms = [piece("vamp", p, t, "satin", 0), piece("sole", *L.sole(lambda u: 0.005 if u < .6 else T, wide=0.001, ytop=.005), "satin", 0)]
    h = heel_post(th, T, 0.016, 0.0060, L); ms.append(piece("heel", *h, "gold", 2, w=bone_mix(len(h[0]), footL=1)))
    P = L.points(0.004).reshape(L.n, L.m, 3); k = int(np.argmin(np.abs(L.S - .096)))
    top = sorted([j for j in range(L.m) if np.sin(L.ang[j]) > .10], key=lambda j: L.ang[j])
    c = P[k, top]; c = np.stack([np.interp(np.linspace(0, len(c) - 1, 40), np.arange(len(c)), c[:, i]) for i in range(3)], 1)
    n = c - (L.d * L.S[k] + L.x * L.C[k, 0] + [0, .010, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True)
    lp = {"p": c, "n": n, "w": foot_w(c), "m": {q: v for q, v in carry(c, torso=False).items() if q != "district"}, "sway": np.zeros(40), "arm": np.full(40, -.25)}
    fl = tuft_ring(lp, 330, 0.030, 0.0060, 1, seed=4, r=0.012)[1]
    ms.append(fl); ms.append(piece("jewel", *gem(c[20] + n[20] * .026, .0078, 10, .6, n[20]), "gem", 2))
    return pair(ms), {"heel": th, "lift": lift_of(th, T), "hide": []}


# ================================================================ PALM BAY
@garment("swim-skirtsuit")
def _():
    on()
    def h(x, y, z, a):
        w = 0.120 - np.maximum(y - 1.28, 0) * 0.27
        dip = 1.474 - 0.185 * np.exp(-(x / 0.034) ** 4)
        return np.where(z > 0.0, np.minimum(w - np.abs(x), dip - y), np.maximum(1.185 - y, np.minimum(y - 1.445, 1.468 - y)))
    b = Shell(above(0.985), h, no_arms(0.0), offset=0.0060, relax=12, bridge=60).drape(-0.02, gravity=0.3, frames=14, bend=2.0)
    ms = [b.mesh("suit", "satin", 0)] + [piping("edge", l, 0.0028, "satin", 1) for l in b.loops() if l["p"][:, 1].mean() > 1.1]
    sk = skirt("frill", "satin", 1.035, 0.845, 0.055, folds=14, fold=0.012, rows=14, n=180, zone=0, power=0.8, legs=0.55, clear=0.0095, sway=0.6)
    s2 = skirt("frill2", "satin", 1.030, 0.815, 0.040, folds=17, fold=0.010, rows=12, n=180, zone=1, power=0.8, legs=0.55, clear=0.0070, sway=0.6)
    ms += [s2, sk, piping("hipband", hem_ring(sk, 0), 0.0085, "satin", 1)]; on(b, sk)
    ms.append(bow_at("bow", 0, 1.290, 0.030, 0.015, 0.0, zone=1, out=0.007))
    a = np.linspace(0, PI2, 30, endpoint=False); c = on_front(0.085, 1.030) + [0, 0, .012]
    ms.append(sewn("ring", [tube(np.stack([.017 * np.cos(a), .017 * np.sin(a), 0 * a], 1) @ np.array([[.92, 0, -.4], [0, 1, 0], [.4, 0, .92]]) + c, .0038, 8, closed=True)[:2]], "gold", 2))
    return ms, {"arms": 10, "hide": [torso(0.90, 1.18)]}


@garment("palm-sundress")
def _():
    on()
    def h(x, y, z, a):
        w = 0.122 - np.maximum(y - 1.28, 0) * 0.27
        return np.where(z > 0.0, np.minimum(w - np.abs(x), 1.474 - y - .16 * np.exp(-(x / .034) ** 4)), np.maximum(1.215 - y, np.minimum(y - 1.445, 1.468 - y)))
    b = Shell(above(1.095), h, no_arms(0.0), offset=0.0072, relax=12, bridge=60).drape(0.03, gravity=0.6, frames=16, bend=1.5)
    ms = [b.mesh("bodice", "cotton", 0)] + [piping("edge", l, 0.0028, "satin", 1) for l in b.loops()]
    sk = skirt("skirt", "cotton", 1.115, 0.46, 0.120, folds=11, fold=0.020, power=0.85, rows=26, n=168, zone=0, clear=0.0095, legs=0.5, sway=0.8, drape={"bend": 0.8, "extra": .04})
    ms += [sk, ruffle("tier", hem_ring(sk), 0.185, kind="cotton", zone=0, flare=0.30, amp=0.016, freq=0.42), ruffle("tierlace", hem_ring(sk), 0.020, kind="lace", zone=1, flare=.6, amp=.003, out=.004)]
    ms.append(piping("waist", hem_ring(sk, 1), 0.0085, "satin", 1)); on(b, sk)
    P = []
    for i, x in enumerate((-.050, -.018, .016, .050)):  # hibiscus on the waistband
        c = on_front(x, 1.110 + .008 * (i % 2)) + [0, 0, .011]
        P += put([tube(np.array([[0, 0, 0], [np.cos(k) * .010, np.sin(k) * .010, .003], [np.cos(k) * .018, np.sin(k) * .018, .0015]]), np.array([.002, .0078, .003]), 8, flat=.35, up=np.tile([0, 0, 1.], (3, 1)))[:2] for k in np.arange(5) * PI2 / 5 + i], c, (x * 4, .1, 1))
    ms.append(sewn("flowers", P, "satin", 2))
    return ms, {"arms": 14, "hide": [torso(0.62, 1.20)]}


@garment("knot-blouse")
def _():
    on()
    neck = lambda x, y, z, a: np.where(z > 0, np.maximum(np.abs(x) - 0.010 - np.maximum(y - 1.262, 0) * 0.36, 1.262 - y), 1.0)
    b = Shell(above(1.150, -0.012, .04), neck, scoop(0.082, 0.05, 0.024), arms_to(0.36), offset=0.0090, relax=14, bridge=40).drape(0.05, gravity=0.7, frames=18, bend=2.0)
    ms = [b.mesh("blouse", "cotton", 0)] + [piping("cuff", l, 0.0050, "cotton", 1) for l in b.loops() if l["arm"].mean() > .1]
    on(b)
    try:
        p, t, ids, edge, lp = turned_collar(b, 1.36, 0.016, 0.036, 0.022)
        ms.append(Mesh("collar", p, t, lp["w"][ids], material="cotton", attrs={"sway": np.zeros(len(p)), "cov": np.stack([p[:, 1], lp["arm"][ids]], 1)}, morphs={"district": district(p), **{k: v[ids] for k, v in lp["m"].items()}}, extras={"zone": 1, "tri": 1}))
    except ValueError:
        pass
    c = on_front(0, 1.182, .010) + [0, 0, .012]
    ms.append(sewn("knot", put(bow(0.050, 0.020, 0.075, droop=.55), c, (0, .1, 1)), "cotton", 0, w="chest"))
    return ms, {"hide": [torso(1.20, 1.20), sleeve(0.0, 0.27)]}


@garment("sailor-shorts")
def _():
    on()
    b = pants("shorts", "cotton", 1.115, 0.775, 0.0085, baggy=0.007, relax=14)
    ms = [b.mesh("shorts", "cotton", 0)] + belt(1.106, 0.0110, "cotton", 1, 0.0140, False)
    for l in b.loops():
        if l["p"][:, 1].mean() < .9:
            ms.append(piping("cuff", l, 0.0078, "cotton", 1))
    on(b)
    ms.append(sewn("buttons", [sphere(on_front(s * x, y, .0155), .0066, 14, 9, (1, 1, .5)) for s in (1, -1) for x, y in ((.040, 1.082), (.043, 1.045), (.046, 1.008))], "gold", 2))
    ms.append(sewn("piping", [tube(np.array([on_front(s * (.054 + .006 * k), 1.098 - .125 * k, .0135) for k in np.linspace(0, 1, 14)]), .0018, 6)[:2] for s in (1, -1)], "satin", 1))
    return ms, {"hide": [torso(0.79, 1.095)]}


@garment("sarong-skirt")
def _():
    on()
    lift = lambda a, t: 0.30 * t ** 1.2 * np.exp(-((((a + np.pi) % PI2) - np.pi - 0.55) / 0.60) ** 2)
    sk = skirt("sarong", "satin", 1.045, 0.40, 0.055, folds=8, fold=0.014, rows=28, n=180, zone=0, power=1.0, legs=0.62, clear=0.0085, sway=0.7, lift=lift, seed=3)
    n, r = sk.grid
    ms = [sk, piping("roll", hem_ring(sk, 0), 0.0095, "satin", 0)]
    ms.append(fringe("fringe", hem_ring(sk), 230, 0.046, "satin", 1, r=.0016, sway=.4)); on(sk)
    c = on_front(.082, 1.036) + [.004, 0, .016]
    ms.append(sewn("knot", put(bow(0.058, 0.026, 0.20, droop=.35), c, (.5, .05, 1)), "satin", 0, w=bone_mix(sum(len(q[0]) for q in bow(0.058, 0.026, 0.20)), hips=1)))
    ms.append(sewn("shell", put([sphere((0, 0, .012), .0082, 12, 8, (1, 1.1, .6))], c, (.5, .05, 1)), "pearl", 2))
    return ms, {"hide": [torso(0.80, 1.02)]}


@garment("espadrille-wedges")
def _():
    L = Last(off=0.0040, toe=0.006); th, T = 0.38, 0.020
    S0, S1 = L.S[0], L.S[-1]; ball = J("toesL") @ L.d
    def thick(u):
        s = S0 + u * (S1 - S0)
        return T + max(ball - s, 0) * np.tan(th) * 1.0
    p, t = L.sole(thick, wide=0.004, ytop=0.005)
    ms = [piece("wedge", p, t, "knit", 2, w=np.where((p @ L.d < ball - .005)[:, None], bone_mix(len(p), footL=1), foot_w(p)))]
    S = [over_foot(L, .126, .0120), over_foot(L, .092, .0100)]
    m, q, D = ankle(.092, .0062, .0035, .3); S.append(m)
    for s in (1, -1):
        k = int(np.argmin(np.abs(L.S - (L.s0 + .014)))); S.append(tube(np.linspace(q[(20 + s * 7) % 40], L.x * (L.C[k, 0] + s * .022) + L.d * L.S[k] + [0, .008, 0], 8), .0066, 8, flat=.25)[:2])
    ms.append(piece("straps", *merge(S), "satin", 0))
    c = q[4] + D[4] * .006
    ms.append(piece("bow", *merge(put(bow(.030, .014, .045), c, D[4])), "satin", 1))
    fl = toe_at(L, .126, .058)
    ms.append(piece("flower", *merge(put([sphere((np.cos(k) * .0095, np.sin(k) * .0095, 0), .0070, 10, 7, (1, 1, .5)) for k in np.arange(5) * PI2 / 5], fl, L.d * .5 + [0, .86, 0], up=(0, .5, -.86))), "satin", 1))
    return pair(ms), {"heel": th, "lift": lift_of(th, T), "hide": []}


# ================================================================ SUPERSTAR TOUR
@garment("popstar-fringe-dress")
def _():
    on()
    b = Shell(above(1.03), sweetheart(1.302), no_arms(0.0), offset=0.0062, relax=14, bridge=60).drape(0.0, gravity=0.3, frames=14, bend=2.0)
    sk = skirt("skirt", "sequin", 1.060, 0.775, 0.018, folds=1, fold=0.0, rows=18, n=168, zone=0, power=1.0, legs=0.74, clear=0.0080, sway=0.15)
    ms = [b.mesh("bodice", "sequin", 0), sk]
    for q, (j, L) in enumerate(((1, .105), (7, .110), (13, .120))):
        ms.append(fringe(f"fringe{q}", hem_ring(sk, j), 230, L, "satin", 1, r=.0021, sway=.55, seed=q)); ms.append(beads(f"stones{q}", hem_ring(sk, j), .0030, .0085, "gem", 2, out=.004))
    on(b)
    ms.append(sewn("straps", [shoulder_strap(s, .080, r=.0032) for s in (1, -1)], "gem", 2))
    ms.append(sewn("star", put([facet(star2(.034), .007)], on_front(0, 1.235, .012), (0, 0, 1)), "gem", 2))
    top = max(b.loops(), key=lambda l: l["p"][:, 1].mean() if np.ptp(l["p"][:, 0]) > .1 else 0)
    ms.append(beads("neckstones", top, .0024, .0070, "gem", 2, out=.001))
    return ms, {"hide": [torso(0.82, 1.24)]}


@garment("fringe-jacket")
def _():
    on()
    b = Shell(above(1.115), jacket_open(0.032, 0.054), scoop(0.068, 0.045, 0.02), arms_to(1.82), offset=lambda x, y, z, a: 0.0140 + 0.003 * smooth(0, 1.6, a), relax=16, thick=0.005, bridge=60).drape(0.02, gravity=0.7, frames=18, bend=5.0, stiff=18, gap=0.012)
    ms = [b.mesh("jacket", "leather", 0)] + [piping("edge", l, 0.0038, "leather", 1) for l in b.loops()]
    on(b)
    p, t, ids, edge, lp = turned_collar(b, 1.400, 0.018, 0.044, 0.030)
    ms.append(Mesh("collar", p, t, lp["w"][ids], material="leather", attrs={"sway": np.zeros(len(p)), "cov": np.stack([p[:, 1], lp["arm"][ids]], 1)}, morphs={"district": district(p), **{k: v[ids] for k, v in lp["m"].items()}}, extras={"zone": 0, "tri": 1}))
    from geom import skin_near
    def seam(P, N, arm=-.25, tors=True):
        return {"p": P, "n": N, "w": skin_near(P, torso=tors), "m": {k: v for k, v in carry(P, torso=tors).items() if k != "district"}, "sway": np.zeros(len(P)), "arm": np.full(len(P), arm)}
    for s in (1, -1):  # western yoke, front
        x = np.linspace(.058, .138, 26); P = np.array([on_front(s * a, 1.352 - .34 * (a - .058), .020) for a in x])
        ms.append(fringe("yoke", seam(P, np.tile([s * .2, 0, .98], (26, 1))), 26, .095, "leather", 1, r=.0024, sway=.35, seed=3)); ms.append(finish("yokeline", *tube(P, .0026, 6)[:2], "leather", 1))
    n = np.array([0, 0, -1.0]); P = []
    for a in np.linspace(-.150, .150, 60):
        y = 1.350 - .060 * np.exp(-(a / .055) ** 2); P.append(np.array([a, y, -ray(np.array([a, y, 0]), n) - .0215]))
    P = gaussian_filter1d(np.array(P), 2, axis=0, mode="nearest"); ms.append(fringe("backyoke", seam(P, np.tile(n, (60, 1))), 66, .110, "leather", 1, r=.0024, sway=.35, seed=5)); ms.append(finish("backline", *tube(P, .0026, 6)[:2], "leather", 1))
    # strands down the back of both sleeves; they are cut along the arm so that they hang when it does
    o0, o1 = J("upperArmL"), J("handL"); el = J("foreArmL"); Q, N_ = [], []
    for k in np.linspace(.16, .90, 44):
        o = o0 + (el - o0) * k / .5 if k < .5 else el + (o1 - el) * (k - .5) / .5
        ax = (el - o0) if k < .5 else (o1 - el); ax = ax / np.linalg.norm(ax); d = np.array([0, -.35, -1.0]); d -= ax * (d @ ax); d /= np.linalg.norm(d)
        Q.append(o + d * (ray(o, d, False, False) + .0165)); N_.append(d)
    Q = gaussian_filter1d(np.array(Q), 2, axis=0, mode="nearest"); lp = seam(Q, np.array(N_), 1.0, False)
    dr = np.array([ARM * .80 + q * .55 for q in N_]); dr /= np.linalg.norm(dr, axis=1, keepdims=True)
    ms += pair([fringe("sleevefringe", lp, 48, .085, "leather", 1, d=dr, r=.0024, sway=.30, seed=7)])
    st = [facet(star2(.013), .004)]
    ms.append(sewn("studs", sum([put(st, on_front(s * .092, 1.372, .022), (s * .2, .1, 1)) for s in (1, -1)], []) + [sphere(on_front(s * (.040 + .0135 * i), 1.128, .021), .0034, 8, 6) for s in (1, -1) for i in range(7)], "gold", 2))
    return ms, {"hide": [sleeve(0.05, 1.76), {"y": [1.15, 1.33], "arm": [-9, 0.05], "back": 1}]}


@garment("star-bells")
def _():
    on()
    b = pants("bells", "satin", 1.050, 0.014, 0.0072, flare=0.098, knee=0.56)
    ms = [b.mesh("bells", "satin", 0)] + belt(1.042, 0.0125, "satin", 1, 0.0120, False)
    P, W_, S_ = [], [], []
    rng = np.random.default_rng(3)
    from gltfio import normals
    n = normals(b.p, b.T); y = b.p[:, 1]
    done = []
    for yy, r in ((.46, .009), (.38, .012), (.31, .014), (.25, .016), (.19, .019), (.12, .022), (.065, .015), (.42, .007), (.34, .008), (.22, .011), (.15, .012), (.08, .010)):
        for s in (1, -1):
            for ph in (.3, 1.25) if r > .011 else (.8,):
                k = np.where((np.abs(y - yy) < .02) & (b.p[:, 0] * s > 0))[0]; c0 = b.p[k].mean(0)
                a = ph * s + (.25 * np.sin(yy * 60)); d = np.array([np.sin(a), 0, np.cos(a)])
                i = k[np.argmax((b.p[k] - c0) @ d)]
                m = n[i] * np.sign(n[i] @ d)
                q = put([facet(star2(r), .0035)], b.p[i] + m * .003, m, roll=yy * 9); P += q; W_.append(np.tile(b.w[i], (len(q[0][0]), 1))); S_.append(np.full(len(q[0][0]), b.sway[i]))
    p, t = merge(P); ms.append(finish("stars", p, t, "gem", 2, w=np.concatenate(W_), sway=np.concatenate(S_), torso=False))
    return ms, {"hide": [torso(0.05, 1.02)]}


@garment("stage-corset")
def _():
    on()
    b = Shell(above(1.045, 0.045, .05), sweetheart(1.312, 0.028, 0.055), no_arms(0.0), offset=0.0066, relax=14, bridge=60).drape(-0.03, gravity=0.2, frames=14, bend=2.0)
    ms = [b.mesh("corset", "sequin", 0)] + [beads("edge", l, .0030, .0068, "pearl", 1, out=.002) for l in b.loops()]
    on(b); P, B = [], []
    for s in (1, -1):
        for x0, x1 in ((.032, .020), (.070, .050), (.105, .082)):
            P.append(tube(gaussian_filter1d(np.array([on_front(s * (x1 + (x0 - x1) * smooth(1.08, 1.29, y)), y, .009) for y in np.linspace(1.300, 1.065, 26)]), 1.2, axis=0, mode="nearest"), .0024, 6)[:2])
    ms.append(sewn("bones", P, "satin", 1))
    for i in range(5):
        B += put([facet(star2(.0115 - .0010 * i), .004)], on_front(0, 1.288 - .046 * i, .0115), (0, 0, 1))
    ms.append(sewn("stars", B, "gem", 2))
    return ms, {"hide": [torso(1.09, 1.27)]}


@garment("cowgirl-boots")
def _():
    on()
    L = Last(off=0.0050, top=0.12, point=0.020)
    ms = [piece("foot", L.points(), L.tris(), "leather", 0)]
    c0 = shin(.33)
    dip = lambda x, y, z, a: 0.345 - 0.040 * np.cos(2 * np.arctan2(x - c0[0], z - c0[2])) ** 2 * (np.abs(np.cos(np.arctan2(x - c0[0], z - c0[2]))) > .70) - y
    sh = Shell(dip, above(0.060), side(1), legs_only, offset=lambda x, y, z, a: 0.0085 + 0.007 * smooth(0.18, 0.34, y), relax=18, bridge=10)
    ms += [sh.mesh("shaft", "leather", 0), piping("top", max(sh.loops(), key=lambda l: l["p"][:, 1].mean()), 0.0040, "leather", 1)]
    th, T = 0.28, 0.008
    ms.append(piece("sole", *L.sole(lambda u: 0.005 if u < .55 else T, wide=0.003), "leather", 1))
    h = heel_post(th, T, 0.025, 0.018, L, square=True); ms.append(piece("heel", *h, "leather", 1, w=bone_mix(len(h[0]), footL=1)))
    S, G_ = [], []
    for a0 in (1.35, -1.35):
        for q in range(3):  # flame stitching on both sides
            u = np.linspace(0, 1, 26); A_ = a0 + (.16 + .15 * q) * np.sin(u * np.pi * 2) * (1 - .4 * u) + (q - 1) * .10; Y_ = .295 - .17 * u
            S.append(tube(np.array([on_shin(y, a, .0125 + .006 * smooth(.18, .33, y))[0] for y, a in zip(Y_, A_)]), .0014, 5)[:2])
    for a in (.05,):
        q, d = on_shin(.232, a, .0190); G_ += put([facet(star2(.024), .005)], q, d)
    for s in (1, -1):
        q, d = on_shin(.318, s * 1.45, .0185); a = np.linspace(0, np.pi, 12); S.append(tube(q + np.stack([0 * a, .024 * np.sin(a) - .004, .013 * np.cos(a)], 1), .0036, 6, flat=.5)[:2])
    ms += [piece("stitch", *merge(S), "satin", 1), piece("star", *merge(G_), "gold", 2)]
    c = toe_at(L, .162, .030); ms.append(piece("toetip", *merge([sphere(toe_at(L, L.S[-1] - .004, .016), .0125, 14, 9, (1, .8, 1))]), "gold", 2))
    return pair(ms), {"heel": th, "lift": lift_of(th, T), "hide": [torso(-1, 0.285)]}


# ================================================================ SLUMBER PARTY
@garment("pyjama-shirt")
def _():
    on()
    neck = lambda x, y, z, a: np.where(z > 0, np.maximum(np.abs(x) - np.maximum(y - 1.315, 0) * 0.42, 1.315 - y), 1.0)
    b = Shell(above(0.995), neck, scoop(0.074, 0.05, 0.022), arms_to(1.72), offset=lambda x, y, z, a: 0.0120 + 0.010 * smooth(0.2, 1.5, a), relax=14, thick=0.004, bridge=50).drape(0.05, gravity=0.9, frames=22, bend=1.4, gap=0.009)
    on(b)
    ms = [b.mesh("shirt", "satin", 0)] + [piping("edge", l, 0.0030, "satin", 1) for l in b.loops()]
    for l in sleeves_of(b):
        ms.append(piping("cuff", l, 0.0062, "satin", 0))
    p, t, ids, edge, lp = turned_collar(b, 1.355, 0.014, 0.040, 0.024)
    ms.append(Mesh("collar", p, t, lp["w"][ids], material="satin", attrs={"sway": np.zeros(len(p)), "cov": np.stack([p[:, 1], lp["arm"][ids]], 1)}, morphs={"district": district(p), **{k: v[ids] for k, v in lp["m"].items()}}, extras={"zone": 0, "tri": 1}))
    ms.append(finish("collarpipe", *tube(edge + [0, .002, .001], .0026, 6)[:2], "satin", 1))
    P = [tube(np.array([on_front(.012, y, .0145) for y in np.linspace(1.310, 1.005, 40)]), .0020, 6)[:2]]
    o = np.array([[-.027, .030], [.027, .030], [.027, -.022], [0, -.032], [-.027, -.022]]); q = np.concatenate([np.linspace(o[i], o[(i + 1) % 5], 7)[:-1] for i in range(5)])
    P.append(tube(np.array([on_front(.078 + a, 1.285 + e, .0150) for a, e in q]), .0020, 6, closed=True)[:2])
    ms.append(sewn("pipes", P, "satin", 1)); ms.append(buttons([0] * 5, [1.295, 1.235, 1.175, 1.115, 1.055], .0058, .0145, "pearl"))
    ms.append(finish("heart", *pillow_at(heart2(.012), on_front(.078, 1.283, .0150), .003), "satin", 1))
    return ms, {"hide": [sleeve(0.05, 1.63), torso(1.03, 1.28)]}


@garment("pyjama-bottoms")
def _():
    on()
    b = pants("bottoms", "satin", 1.040, 0.050, 0.0100, flare=0.022, knee=0.55, baggy=0.014, relax=18)
    ms = [b.mesh("bottoms", "satin", 0)] + belt(1.033, 0.0100, "satin", 0, 0.0150, False)
    for l in b.loops():
        if l["p"][:, 1].mean() < .2:
            ms.append(piping("cuff", l, 0.0042, "satin", 1)); ms.append(ruffle("frill", l, 0.022, kind="satin", zone=1, flare=.35, amp=.004))
    on(b); ms.append(bow_at("drawstring", 0, 1.030, 0.026, 0.012, 0.060, zone=1, out=0.014))
    return ms, {"hide": [torso(0.09, 1.015)]}


@garment("marabou-robe")
def _():
    on()
    b = Shell(above(1.080), jacket_open(0.034, 0.074, 1.08, 1.44), scoop(0.080, 0.05, 0.022), arms_to(1.62), offset=lambda x, y, z, a: 0.0170 + 0.022 * smooth(0.3, 1.5, a), relax=20, thick=0.004, bridge=40)
    sk = open_front(skirt("robe", "satin", 1.110, 0.200, 0.215, folds=10, fold=0.022, rows=34, n=240, zone=0, power=0.62, legs=0.42, clear=0.0270, sway=0.8, seed=2), 13, 15)
    ms = [b.mesh("bodice", "satin", 0), sk]
    def furry(P, w, sway, m, count, seed, arm=-.25):
        n = P - np.array([0, 0, -.01]) * 1.0; n[:, 1] = 0; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        lp = {"p": P, "n": n, "w": w, "m": m, "sway": sway, "arm": np.full(len(P), arm)}
        return tuft_ring(lp, count, .036, .0062, 1, seed=seed, r=.012)[1]
    zero = lambda P: {k: np.zeros_like(P) for k in sk.morphs if k != "district"}
    for s in (1, -1):
        p, w, sw = edge_line(sk, 13, 15, s); u = np.linspace(0, len(p) - 1, 90); i = np.round(u).astype(int)
        P = np.stack([np.interp(u, np.arange(len(p)), p[:, k]) for k in range(3)], 1); ms.append(furry(P, w[i], sw[i], zero(P), 260, 4 + s))
    G = hem_ring(sk); a = np.degrees(np.abs(np.arctan2(G["p"][:, 0], G["p"][:, 2]))); k = np.where(a > 15)[0]
    ms.append(furry(G["p"][k], G["w"][k], G["sway"][k], {q: v[k] for q, v in G["m"].items()}, 620, 8))
    lp = max(b.loops(), key=lambda l: len(l["p"])); keep = np.where((lp["p"][:, 1] > 1.10))[0]
    brk = np.where(np.diff(keep) > 1)[0]
    if len(brk):
        keep = np.r_[keep[brk[0] + 1:], keep[:brk[0] + 1]]
    P = lp["p"][keep]; f = tuft_ring({"p": P, "n": lp["n"][keep], "w": lp["w"][keep], "m": {q: v[keep] for q, v in lp["m"].items()}, "sway": lp["sway"][keep], "arm": lp["arm"][keep]}, 420, .034, .0060, 1, seed=12, r=.012)[1]; ms.append(f)
    for l in sleeves_of(b):
        ms += tuft_ring(l, 230, .038, .0062, 1, seed=15, r=.012)
    q, n = ring_points(lambda a: 1.105, 120, off=.028); ms.append(finish("belt", *tube(q, .0125, 9, closed=True, flat=.3, up=n)[:2], "satin", 2)); on(b)
    c = q[0] + [0.02, 0, .010]; ms.append(sewn("beltbow", put(bow(.060, .026, .26, droop=.30), c, (.1, .05, 1)), "satin", 2, w=bone_mix(sum(len(v[0]) for v in bow(.06, .026, .26)), hips=1)))
    return ms, {"arms": 20, "hide": [sleeve(0.05, 1.55), {"y": [0.30, 1.36], "arm": [-9, 0.05], "back": 1}]}


@garment("bunny-slippers")
def _():
    L = Last(off=0.0130, top=.075, toe=0.014)
    f = lambda p: np.where((p @ L.d) > 0.098, 1, 0.050 - p[:, 1] + 0.25 * np.maximum(p @ L.d - 0.070, 0))
    p, t = cut(L.points(), L.tris(), f)
    ms = [piece("slipper", p, t, "velvet", 0), piece("sole", *L.sole(lambda u: 0.012, wide=0.002, ytop=.010), "knit", 1)]
    P = L.points().reshape(L.n, L.m, 3); k = int(np.argmin(np.abs(L.S - .150))); c = toe_at(L, .150, .062)
    X, U, Z = L.x, np.array([0, 1.0, 0]), L.d
    F = lambda x, y, z: c + X * x + U * y + Z * z
    head = [sphere(F(0, .004, .004), .030, 20, 14, (1.10, .86, 1.0))]
    ear, inn = [], []
    for s in (1, -1):
        s_ = np.linspace(0, 1, 12); q = np.array([F(s * (.014 + .012 * u), .022 + .058 * u - .010 * u ** 3, -.012 - .030 * u ** 1.5) for u in s_])
        r = .0125 * np.sin(np.clip(.12 + .86 * s_, 0, 1) * np.pi) ** .55
        ear.append(tube(q, r, 12, flat=.45, up=np.tile(Z, (12, 1)))[:2]); inn.append(tube(q[1:-1] + Z * .0040, r[1:-1] * .55, 8, flat=.4, up=np.tile(Z, (10, 1)))[:2])
    inn.append(sphere(F(0, .000, .0345), .0050, 10, 7, (1.3, .9, .8)))
    eye = [sphere(F(s * .0125, .010, .0300), .0046, 10, 8) for s in (1, -1)]
    pom = [sphere(L.d * (L.s0 - .010) + L.x * L.C[2, 0] + [0, .034, 0], .017, 16, 11)]
    ft = lambda a: np.repeat(bone_mix(1, toesL=1), len(a), 0)
    m = merge(head + ear); ms.append(piece("head", *m, "velvet", 0, w=ft(m[0]))); m = merge(inn); ms.append(piece("inner", *m, "satin", 1, w=ft(m[0])))
    m = merge(eye); ms.append(piece("eyes", *m, "vinyl", 2, w=ft(m[0]))); m = pom[0]; ms.append(piece("tail", *m, "velvet", 1, w=bone_mix(len(m[0]), footL=1)))
    return pair(ms), {"heel": 0, "lift": .012, "hide": []}


@garment("cloud-nightdress")
def _():
    on()
    b = Shell(above(1.165), sweetheart(1.292, .018, .02), no_arms(0.0), offset=0.0070, relax=14, bridge=70).drape(0.02, gravity=0.4, frames=14, bend=1.5)
    sk = skirt("skirt", "satin", 1.185, 0.640, 0.085, folds=12, fold=0.020, rows=26, n=168, zone=0, power=0.85, legs=0.5, clear=0.012, sway=0.9, drape={"bend": .5, "extra": .05})
    ov = skirt("veil", "tulle", 1.187, 0.600, 0.105, folds=16, fold=0.022, rows=22, n=168, zone=1, power=0.80, legs=0.5, clear=0.018, sway=1.0, seed=5, extras={"sheer": .5})
    ms = [b.mesh("top", "satin", 0), sk, ov, ruffle("hem", hem_ring(ov), .024, kind="lace", zone=1, flare=.35), piping("ribbon", hem_ring(sk, 1), .0066, "satin", 2)]
    top = [l for l in b.loops() if l["p"][:, 1].mean() > 1.24]
    for l in top:
        ms.append(ruffle("frill", l, .012, down=(0, 1, 0), kind="lace", zone=1, flare=.3, amp=.002))
    ms.append(sewn("straps", [shoulder_strap(s, .082, r=.0034) for s in (1, -1)], "satin", 2)); on(b, sk); ms.append(bow_at("bow", 0, 1.182, .036, .017, .110, out=.012))
    return ms, {"arms": 16, "hide": [torso(0.80, 1.25)]}
