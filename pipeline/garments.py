"""The two launch wardrobes. Each function returns (meshes, extras) for one garment.
extras.hide: boxes of skin (and lower layers) the garment fully covers.
extras.heel / lift: shoe pitch in radians and how far the doll is raised."""
import numpy as np
from scipy.spatial import ConvexHull

from geom import (BODY_N, Shell, relax_open, beads, bone_mix, carry, finish, frames, gem, grid_tris, hem_ring, hull_ring, merge, piping, ray,
                  ruffle, skin_near, skirt, smooth, sphere, tube, _clip)
from gltfio import Mesh, join, write_glb
from shapes import rbox  # noqa: F401
from hair import C as HEAD_C
from hair import direction, scalp, SCALP
from mhbase import BI, BONE_NAMES, EYE_C, HEAD_J, J, SKIN, V, VM, district

G = {}


def garment(name):
    def deco(f):
        G[name] = f
        return f
    return deco


def torso(lo, hi):
    return {"y": [lo, hi], "arm": [-9, 0.02]}


def sleeve(lo, hi):
    return {"y": [-9, 9], "arm": [lo, hi]}


# ---------------------------------------------------------------- cutting patterns
def above(y0, dip=0.0, wid=0.05):
    return lambda x, y, z, a: y - y0 + dip * np.exp(-(x / wid) ** 2) * (z > 0)


def below(y0):
    return lambda x, y, z, a: y0 - y


def no_arms(t=0.04):
    return lambda x, y, z, a: t - a


def arms_to(t):
    return lambda x, y, z, a: t - a


def legs_only(x, y, z, a):
    return 0.12 - a


def scoop(w, front, back, top=1.475):
    def f(x, y, z, a):
        k = smooth(-0.03, 0.05, z)
        d = back + (front - back) * k
        return np.minimum(((x / w) ** 2 + (np.minimum(y - top, 0) / d) ** 2 - 1) * 0.1 + (y > top) * 0, top + 0.02 - y)
    return f


def sweetheart(y0, peak=0.024, back=0.05):
    def f(x, y, z, a):
        k = smooth(-0.04, 0.05, z)
        top = y0 + peak * np.exp(-((np.abs(x) - 0.068) / 0.042) ** 2) * k - back * (1 - k)
        return top - y
    return f


def strap_top(x, y, z, a):
    """Bodice with narrow shoulder straps."""
    k = smooth(-0.04, 0.05, z)
    top = 1.305 + 0.02 * np.exp(-((np.abs(x) - 0.068) / 0.042) ** 2) * k - 0.03 * (1 - k)
    strap = np.minimum(0.0065 - np.abs(np.abs(x) - 0.092), 1.46 - y)
    return np.maximum(top - y, strap)


def side(s):
    return lambda x, y, z, a: s * x


def skirt_waist_trim(m, r=0.004, kind="satin", zone=2):
    return piping("waist", hem_ring(m, 0), r, kind, zone)


# ---------------------------------------------------------------- shared builders
def armhole(s, neck):
    """Signed distance outward from a set-in sleeve seam: over the point of the shoulder, round
    under the arm. Bodice and sleeve share it, so they always meet."""
    def f(x, y, z, a):
        over = np.minimum(np.minimum(s * x - neck - np.maximum(1.47 - y, 0) * 0.46, (y - 1.345) * 0.8), 1.505 - y)
        under = np.where(a > -0.2, (a - 0.17) * 0.26, -0.2)
        k = 0.016
        return k * np.logaddexp(over / k, under / k)
    return f


def puff(lo, hi, vol, kind, zone=0, base=0.006, trim="satin", neck=0.10, cuff=True, under=0.45, rows=22, n=112, gathers=19):
    """Gathered puff sleeve, lofted from the armhole seam to a band round the arm. Every row blends
    the seam's skinning into the band's, so the sleeve stays one smooth closed balloon in any pose."""
    from geom import normals
    out = []
    for s in (1, -1):
        side_ = "L" if s > 0 else "R"
        c0, c1 = J("upperArm" + side_), J("foreArm" + side_)
        ax = (c1 - c0) / np.linalg.norm(c1 - c0)
        up = np.array([0, 1.0, 0]) - ax * ax[1]; up /= np.linalg.norm(up)
        fw = np.cross(ax, up) * s
        sh = Shell(armhole(s, neck), lambda x, y, z, a: hi - a, side(s), offset=base, relax=10)
        lp = sorted((l for l in sh.loops() if len(l["p"]) > 20), key=lambda l: l["arm"].mean())
        ang = np.linspace(-np.pi, np.pi, n, endpoint=False)

        def ring(l):
            q = l["p"] - c0
            c = l["p"].mean(0) - c0
            h = np.arctan2((q - c) @ fw, (q - c) @ up)
            o = np.argsort(h)
            def at(v):
                v = v.reshape(len(h), -1)[o]
                r = np.stack([np.interp(ang, h[o], v[:, k], period=2 * np.pi) for k in range(v.shape[1])], 1)
                for _ in range(4):
                    r = (np.roll(r, 1, 0) + 2 * r + np.roll(r, -1, 0)) / 4
                return r
            return at(l["p"]), at(l["w"]), {k: at(v) for k, v in l["m"].items()}
        (p0, w0, m0), (p1, w1, m1) = ring(lp[0]), ring(lp[-1])
        t = np.linspace(0, 1, rows)[None, :, None]
        e = t * t * (3 - 2 * t)
        mix = lambda a, b, k: a[:, None] * (1 - k) + b[:, None] * k
        P = mix(p0, p1, t)
        rad = np.cos(ang)[:, None] * up + np.sin(ang)[:, None] * fw
        lift = under + (1 - under) * (0.5 + 0.5 * np.cos(ang)) ** 0.7
        T_ = t[0, :, 0]
        prof = np.sin(np.pi * T_ ** 0.86) ** 0.62
        # little pleats pressed in at both seams, melting away over the fullest part
        wob = np.sin(ang * gathers + 0.9 * np.sin(ang * 3 + s)) * 0.6 + np.sin(ang * (gathers // 2) + 1.3) * 0.4
        pl = wob[:, None] * (0.0042 * np.sin(np.pi * T_) ** 0.5 * (1 - 0.72 * np.sin(np.pi * T_)))[None]
        P = P + rad[:, None] * (vol * lift[:, None] * prof[None] + pl)[..., None]
        W = mix(w0, w1, e); W /= W.sum(-1, keepdims=True)
        M = {k: mix(m0[k], m1[k], e).reshape(n * rows, 3) for k in m0}
        idx = np.arange(n * rows).reshape(n, rows)
        a, b = idx[:, :-1], np.roll(idx, -1, 0)[:, :-1]
        c, d = np.roll(idx, -1, 0)[:, 1:], idx[:, 1:]
        T = np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)])
        p = P.reshape(-1, 3)
        nn = normals(p, T)
        if (nn * np.repeat(rad, rows, 0)).sum() < 0:
            T = T[:, ::-1]; nn = -nn
        arm = np.repeat(np.linspace(lp[0]["arm"].mean(), hi, rows)[None], n, 0).ravel()
        uv = np.stack([np.repeat(ang * 0.075, rows), arm * 0.28], 1)
        out.append(finish("puff", p, T, kind, zone, w=W.reshape(n * rows, -1), uv=uv, morphs=M, arm=arm, n=nn))
        for k, r in ((0, 0.0022), (rows - 1, 0.0036)):
            if k and not cuff:
                continue
            q = idx[:, k]
            loop = {"p": p[q], "n": nn[q], "w": W.reshape(n * rows, -1)[q], "m": {x: v[q] for x, v in M.items()}, "sway": np.zeros(n), "arm": arm[q]}
            out.append(piping("cuff", loop, r, trim if k else kind, 2 if k else zone))
    return out


def braid(name, lp, r, kind="gold", zone=2, out=0.002):
    """Metallic cord trim: two strands twisted round each other along a hem."""
    from geom import _from_loop, smooth_loop
    lp = smooth_loop(lp, 3)
    P, N = lp["p"], lp["n"]
    seg = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1)
    s = np.r_[0, np.cumsum(seg)]
    turns = max(int(s[-1] / (r * 5.2)), 4)
    M = turns * 8
    u = np.linspace(0, s[-1], M, endpoint=False)
    k = np.clip(np.searchsorted(s, u, side="right") - 1, 0, len(P) - 1)
    f = ((u - s[k]) / np.maximum(seg[k], 1e-9))[:, None]
    c = P[k] * (1 - f) + P[(k + 1) % len(P)] * f
    n = N[k] * (1 - f) + N[(k + 1) % len(P)] * f
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    b = np.cross(np.roll(c, -1, 0) - np.roll(c, 1, 0), n)
    b /= np.maximum(np.linalg.norm(b, axis=1, keepdims=True), 1e-9)
    ms = []
    for ph in (0, np.pi):
        th = u / s[-1] * turns * 2 * np.pi + ph
        q = c + n * (out + r * 0.55 * np.cos(th))[:, None] + b * (r * 0.8 * np.sin(th))[:, None]
        p, T, _ = tube(q, r * 0.85, 6, closed=True)
        ms.append(_from_loop(name, lp, p, T, np.repeat(k, 6), kind, zone))
    m = join(name, ms)
    m.extras = dict(ms[0].extras)
    return m


def ring_points(y_of, n=72, off=0.004, zc=0.0, torso_only=True):
    """A closed curve resting on the body, height given by angle."""
    P, N = [], []
    from geom import BODY_T, V as VV
    for a in np.linspace(0, 2 * np.pi, n, endpoint=False):
        d = np.array([np.sin(a), 0, np.cos(a)])
        o = np.array([0, y_of(a), zc])
        t = ray(o, d, torso_only)
        P.append(o + d * (t + off)); N.append(d)
    P = np.array(P)
    for _ in range(3):
        P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4
    return P, np.array(N)


# ================================================================ ENCHANTED KINGDOM
@garment("moonrise-ballgown")
def _():
    def neckline(x, y, z, a):  # a sweetheart front that climbs to the shoulder, so there is cloth for the sleeves to be sewn to
        return np.maximum(sweetheart(1.305, back=-0.03)(x, y, z, a), np.minimum(np.abs(x) - 0.092, 1.47 - y))
    b = Shell(above(1.085, 0.045), neckline, lambda *q: 0.022 - armhole(1, 0.106)(*q), lambda *q: 0.022 - armhole(-1, 0.106)(*q), offset=0.0060, relax=12, bridge=60).drape(-0.03, gravity=0.2, frames=14, bend=2.0)
    sk = skirt("skirt", "satin", 1.10, 0.03, 0.40, folds=11, fold=0.034, power=0.8, legs=0.35, rows=34, zone=0, clear=0.009, drape={"bend": 0.8})
    over = skirt("overskirt", "tulle", 1.105, 0.22, 0.375, folds=15, fold=0.03, power=0.74, legs=0.35, rows=24, zone=1, clear=0.020, seed=4, drape={"over": sk, "bend": 0.3, "extra": 0.05},
                 lift=lambda a, t: 0.16 * t * np.cos(a) ** 8 * (np.cos(a) > 0))
    top = min([l for l in b.loops() if l["p"][:, 1].mean() > 1.27], key=lambda l: np.abs(l["p"][:, 0]).mean())
    ms = [b.mesh("bodice", "brocade", 1), sk, over, piping("neck", top, 0.003, "gold", 2), beads("pearls", top, 0.0036, 0.013, "pearl", 2, out=0.004),
          piping("hem", hem_ring(sk), 0.006, "gold", 2), piping("overhem", hem_ring(over), 0.004, "gold", 2)]
    ms += puff(-0.22, 0.50, 0.056, "satin", 0, trim="gold", neck=0.106, base=0.0095)
    P, T = [], []
    for i, y in enumerate((1.262, 1.225, 1.19, 1.155, 1.12)):
        t = ray(np.array([0, y, 0]), np.array([0, 0, 1.0]))
        P.append(gem(np.array([0, y, t + 0.008]), 0.0075 - 0.0007 * i, 8))
    ms.append(finish("stones", *merge(P), "gem", 2))
    return ms, {"arms": 30, "hide": [torso(0.12, 1.25)]}


@garment("swan-tutu")
def _():
    b = Shell(above(1.02), strap_top, no_arms(0.0), offset=0.0045, relax=10)
    ms = [b.mesh("bodice", "satin", 0)]
    tops = sorted(b.loops(), key=lambda l: l["p"][:, 1].mean())
    ms.append(piping("trim", tops[-1], 0.0022, "silver", 2))
    for i in range(5):
        ms.append(skirt(f"tulle{i}", "tulle", 1.035 - 0.012 * i, 1.012 - 0.026 * i, 0.235 - 0.02 * i, folds=26 + 3 * i, fold=0.004, hem=0.011, rows=9, n=180,
                        zone=1 if i else 0, power=0.9, legs=0.10, seed=i, clear=0.006, sway=0.45, extras={"sheer": 0.62}))
    ms.append(Shell(below(1.05), lambda x, y, z, a: y - 0.875 - 0.55 * np.maximum(np.abs(x) - 0.012, 0), no_arms(0.02), offset=0.0045, relax=12).mesh("panty", "satin", 0))
    # embroidered plate over the tutu
    pl = skirt("plate", "brocade", 1.055, 1.030, 0.10, folds=8, fold=0.0, rows=8, n=144, zone=0, legs=0.05, clear=0.007, sway=0.25, scallop=12)
    ms += [pl, beads("platebeads", hem_ring(pl), 0.003, 0.012, "pearl", 2)]
    P = []
    for s in (1, -1):  # feather motif on the bodice
        for i in range(6):
            y, x = 1.27 - 0.03 * i, s * (0.055 - 0.007 * i)
            t = ray(np.array([x, y, 0]), np.array([0, 0, 1.0]))
            P.append(gem(np.array([x, y, t + 0.006]), 0.0052 - 0.0004 * i, 4, 0.5))
    ms.append(finish("stones", *merge(P), "gem", 2))
    return ms, {"arms": 36, "hide": [torso(0.93, 1.24)]}


@garment("rosewood-gown")
def _():
    def square(x, y, z, a):
        k = smooth(-0.03, 0.04, z)
        top = 1.315 - 0.01 * np.cos(x * 30) + 0.05 * (1 - k)
        return np.maximum(top - y, np.minimum(np.abs(x) - 0.082, 1.47 - y))
    b = Shell(above(1.155), square, lambda *q: 0.022 - armhole(1, 0.094)(*q), lambda *q: 0.022 - armhole(-1, 0.094)(*q), offset=0.0065, relax=12, bridge=70).drape(-0.03, gravity=0.2, frames=14, bend=2.0)
    sk = skirt("skirt", "velvet", 1.175, 0.02, 0.30, folds=13, fold=0.046, power=0.80, legs=0.45, rows=36, zone=0, clear=0.009, drape={"bend": 0.7})
    ms = [b.mesh("bodice", "velvet", 0), sk]
    lp = sorted(b.loops(), key=lambda l: -l["p"][:, 1].mean())
    neck = min([l for l in lp if l["arm"].mean() < 0 and l["p"][:, 1].mean() > 1.25] or lp, key=lambda l: np.abs(l["p"][:, 0]).mean())
    ms += [braid("neck", neck, 0.0038), ruffle("chemise", neck, 0.009, down=(0, 1, 0), kind="lace", zone=1, flare=-0.25, amp=0.0012, freq=1.2)]
    ms += [braid("belt", hem_ring(sk, 0), 0.0052), piping("hem", hem_ring(sk), 0.006, "gold", 2)]
    ms += puff(-0.22, 0.78, 0.060, "satin", 0, trim="gold", neck=0.094, base=0.0095)
    for s in (1, -1):
        sl = Shell(lambda x, y, z, a: a - 0.70, lambda x, y, z, a: 1.93 - a, side(s), offset=0.006, relax=8).drape(0.07, gravity=0.5, frames=18, bend=1.5)
        ms.append(sl.mesh("sleeve", "velvet", 0))
        ms.append(ruffle("cuff", min(sl.loops(), key=lambda l: -l["arm"].mean()), 0.028, down=lambda b_, n_: np.tile((J("handL" if s > 0 else "handR") - J("foreArmL" if s > 0 else "foreArmR")) / 0.21, (len(b_), 1)), kind="lace", zone=1, flare=0.5))
    # front panel
    ring = sk.grid
    n, r = ring
    P = sk.p.reshape(n, r, 3); NR = sk.n.reshape(n, r, 3); W = sk.w.reshape(n, r, -1); S = sk.attrs["sway"].reshape(n, r)
    half = lambda j: 4 + 11 * j / (r - 1)
    M = 25
    pp, ww, ss, uu = [], [], [], []
    for j in range(r):
        for i in range(M):
            f = (i / (M - 1) * 2 - 1) * half(j)
            a, b_ = int(np.floor(f)), f - np.floor(f)
            g = lambda A: A[a % (n - 1), j] * (1 - b_) + A[(a + 1) % (n - 1), j] * b_
            q = g(P); o = g(NR); o = o / np.linalg.norm(o)
            pp.append(q + o * 0.0085); ww.append(g(W)); ss.append(g(S)); uu.append([q[0], q[1]])
    for i in (0, M - 1):  # gold cord finishes both edges
        e = np.array(pp)[i::M]
        q, t_, _u = tube(e, 0.0038, 7)
        ms.append(finish("panelcord", q, t_, "gold", 2, w=np.repeat(np.array(ww)[i::M], 7, 0), sway=np.repeat(np.array(ss)[i::M], 7)))
    mo = carry(np.array(pp), k=24, torso=True, soft=0.05)
    ms.append(Mesh("panel", np.array(pp), grid_tris(r, M), np.array(ww), uv=np.array(uu), material="brocade",
                   attrs={"sway": np.array(ss), "cov": np.stack([np.array(pp)[:, 1], np.full(len(pp), -0.25)], 1)}, morphs=mo, extras={"zone": 1}))
    return ms, {"arms": 10, "hide": [torso(0.12, 1.24), sleeve(0.05, 1.85)]}


@garment("lace-corset")
def _():
    b = Shell(above(1.03, 0.05, 0.06), sweetheart(1.30), no_arms(0.0), offset=0.006, relax=14, bridge=70).drape(-0.03, gravity=0.2, frames=14, bend=3.0)
    ms = [b.mesh("corset", "brocade", 0)]
    for l in b.loops():
        up = l["p"][:, 1].mean() > 1.2
        ms += [piping("edge", l, 0.0028, "satin", 2)]
        if up:
            ms.append(ruffle("lace", l, 0.013, down=(0, 1, 0), zone=1, flare=0.1, amp=0.0025, freq=1.3))
    P = []
    for i in range(7):  # criss-cross front lacing
        y = 1.255 - i * 0.03
        for s in (1, -1):
            z = lambda x, yy: ray(np.array([x, yy, 0]), np.array([0, 0, 1.0])) + 0.0095
            a, c = np.array([s * 0.017, y, z(s * 0.017, y)]), np.array([-s * 0.017, y - 0.024, z(-s * 0.017, y - 0.024)])
            P.append(tube(np.linspace(a, c, 6) + np.array([0, 0, 0.0018]) * np.sin(np.linspace(0, np.pi, 6))[:, None], 0.0016, 5)[:2])
            P.append(sphere(a, 0.0028, 6, 5))
    ms.append(finish("lacing", *merge(P), "satin", 2))
    return ms, {"hide": [torso(1.07, 1.24)]}


@garment("rehearsal-wrap")
def _():
    def wrap(x, y, z, a):
        k = z > 0.0
        v = 0.115 - np.abs(x) * 0.62
        return np.where(k, np.minimum(1.462 - v * 1.55 - y + np.maximum(np.abs(x) * 1.55 - 0.02, 0), 1.468 - y), 1.435 - y)
    b = Shell(above(1.045), wrap, arms_to(1.9), offset=0.006, relax=8).drape(0.06, gravity=0.6, frames=20, bend=1.5)
    ms = [b.mesh("wrap", "knit", 0)]
    ms += [piping("edge", l, 0.0026, "satin", 2) for l in b.loops()]
    p, n = ring_points(lambda a: 1.075 + 0.006 * np.cos(a), off=0.0075)
    q, t, _u = tube(p, 0.0085, 8, closed=True, flat=0.35, up=n)
    ms.append(finish("sash", q, t, "satin", 2))
    c = p[8]
    P = []
    for s in (1, -1):
        s_ = np.linspace(0, 1, 16)
        loop = c + np.stack([0.010 + 0.028 * np.sin(s_ * np.pi) * s, 0.018 * np.sin(s_ * 2 * np.pi), 0.006 + 0.004 * np.sin(s_ * np.pi)], 1)
        P.append(tube(loop, 0.006, 6, flat=0.4)[:2])
        P.append(tube(c + np.stack([0.010 + s * 0.012 * s_, -0.10 * s_, 0.007 + 0 * s_], 1), 0.006, 6, flat=0.35)[:2])
    ms.append(finish("bow", *merge(P), "satin", 2))
    return ms, {"hide": [torso(1.06, 1.27), sleeve(0.0, 1.84)]}


@garment("petal-skirt")
def _():
    ms = []
    for i, (L, fl) in enumerate(((0.44, 0.19), (0.50, 0.175), (0.56, 0.155))):
        ms.append(skirt(f"petal{i}", "tulle", 1.075 - 0.004 * i, L, fl, folds=15 + 2 * i, fold=0.016, rows=22, n=144, zone=0 if i < 2 else 1, power=0.75, seed=i, clear=0.013 - 0.003 * i, legs=0.5, extras={"sheer": 0.7}, drape={"bend": 0.2, "extra": 0.06, "under": 0.8}))
    ms.append(skirt("lining", "satin", 1.07, 0.66, 0.085, folds=9, fold=0.006, rows=12, zone=0, clear=0.006, legs=0.6))
    ms.append(piping("waist", hem_ring(ms[0], 0), 0.008, "satin", 2))
    return ms, {"arms": 16, "hide": [torso(0.72, 1.04)]}


@garment("starfall-skirt")
def _():
    sk = skirt("skirt", "satin", 1.085, 0.02, 0.30, folds=10, fold=0.032, power=0.82, rows=34, zone=0, clear=0.009, legs=0.4, drape={"bend": 0.8})
    sh = skirt("veil", "tulle", 1.09, 0.05, 0.315, folds=13, fold=0.03, power=0.82, rows=26, zone=1, clear=0.018, legs=0.4, extras={"stars": 1}, drape={"over": sk, "bend": 0.2, "extra": 0.05})
    return [sk, sh, piping("waist", hem_ring(sk, 0), 0.009, "satin", 2), piping("hem", hem_ring(sk), 0.005, "gold", 2)], {"arms": 16, "hide": [torso(0.12, 1.05)]}


def cape(y1, flare, kind, zone, open_deg, trim, lining=True):
    nu, nv = 80, 30
    a0 = np.radians(open_deg)
    A = np.linspace(a0, 2 * np.pi - a0, nu)
    P, W, S, UV = [], [], [], []
    def body_clear(y, a, gap):
        d = np.array([np.sin(a), 0, np.cos(a)])
        return float(ray(np.array([0, y, 0]), d)) + gap

    for i, a in enumerate(A):
        r_prev = 0
        for j in range(nv):
            t = j / (nv - 1)
            y = 1.452 - (1.452 - y1) * t
            sh = 0.075 + 0.142 * np.sqrt(np.clip((1.452 - y) / 0.115, 0, 1)) * (0.42 + 0.58 * np.abs(np.sin(a)) ** 1.0) if y > 1.2 else 0
            r = max(sh, body_clear(y, a, 0.03) if y > 0.9 else 0, r_prev)
            r_prev = r
            r += flare * smooth(0.15, 1, t) + 0.012 * t * np.cos(a * 11)
            P.append([np.sin(a) * r * (1 + 0.12 * smooth(0.1, 0.3, t)), y, np.cos(a) * r - 0.005]); S.append(t ** 1.3 * 1.1); UV.append([a * 0.25, y])
            W.append(smooth(0.0, 0.35, t))
    P, W = np.array(P), np.array(W)
    w = bone_mix(len(P), chest=1 - 0.35 * W, spine=0.35 * W)
    m = finish("cape", P, grid_tris(nu, nv)[:, ::-1], kind, zone, w=w, uv=np.array(UV), sway=S)
    m.p, m.grid = P, (nu, nv)
    out = [m]
    edge = np.concatenate([np.arange(nv), np.arange(nu) * nv + nv - 1, np.arange(nv)[::-1] + (nu - 1) * nv])
    q, t, _u = tube(P[edge], trim[1], 7)
    k = np.repeat(edge, 7)
    out.append(finish("trim", q, t, trim[0], 2, w=w[k], sway=np.array(S)[k]))
    c = np.array([[np.sin(a0) * .08, 1.448, np.cos(a0) * .08], [0, 1.436, 0.1], [-np.sin(a0) * .08, 1.448, np.cos(a0) * .08]])
    return out, c


@garment("twilight-cape")
def _():
    ms, _c = cape(0.10, 0.16, "velvet", 0, 62, ("gold", 0.0045))
    P = [ms[0].p.reshape(80, 30, 3)[0, 1], ms[0].p.reshape(80, 30, 3)[-1, 1]]
    s = np.linspace(0, 1, 20)[:, None]
    ch = P[0] * (1 - s) + P[1] * s + np.array([0, -0.022, 0.028]) * np.sin(s * np.pi)
    ms.append(finish("clasp", *merge([tube(ch, 0.0025, 6)[:2], sphere(P[0], 0.012, 12, 8, (1, 1, .6)), sphere(P[1], 0.012, 12, 8, (1, 1, .6))]), "gold", 2, w="chest"))
    return ms, {"hide": []}


@garment("feather-shrug")
def _():
    rng = np.random.default_rng(2)
    sh = Shell(lambda x, y, z, a: a + 0.24, lambda x, y, z, a: 0.62 - a, lambda x, y, z, a: np.where(z > 0.02, np.abs(x) - 0.115, 1), lambda x, y, z, a: y - 1.2, lambda x, y, z, a: 1.445 - y,
               offset=0.012, relax=10)
    ms = [sh.mesh("shrug", "velvet", 0)]
    from gltfio import normals
    n = normals(sh.p, sh.T)
    pick = rng.permutation(len(sh.p))[:420]
    P, T, idx, o = [], [], [], 0
    for i in pick:
        d = n[i] * 0.45 + np.array([0, -0.8, 0]) + rng.normal(0, 0.15, 3); d /= np.linalg.norm(d)
        x = np.cross(d, n[i]); x /= np.linalg.norm(x) + 1e-9
        L, w = rng.uniform(0.03, 0.05), rng.uniform(0.006, 0.009)
        s = np.array([0, 0.3, 0.7, 1.0])
        c = sh.p[i] + d * (s * L)[:, None] + n[i] * (0.004 + 0.007 * np.sin(s * np.pi))[:, None]
        ww = (w * np.array([0.35, 1, 0.85, 0.05]))[:, None]
        q = np.stack([c - x * ww, c + n[i] * 0.002, c + x * ww], 1).reshape(-1, 3)
        P.append(q); T.append(grid_tris(4, 3) + o); o += 12; idx += [i] * 12
    P = np.concatenate(P)
    ms.append(Mesh("feathers", P, np.concatenate(T), sh.w[idx], material="feather", attrs={"sway": np.full(len(P), 0.12), "cov": np.stack([P[:, 1], sh.arm[idx]], 1)},
                   morphs={"district": district(P), **{k: v[idx] for k, v in sh.m.items()}}, extras={"zone": 0, "tri": 1}))
    return ms, {"hide": [sleeve(0.05, 0.55)]}


# ---------------------------------------------------------------- shoes
class Last:
    """Shoe last: smooth hull sections along the left foot."""

    def __init__(self, off=0.0035, top=0.088, toe=0.010, point=0.0, n=30, m=30):
        f = V[VM["body"]]
        f = f[(f[:, 0] > 0) & (f[:, 1] < top)]
        d = J("toesL") - J("footL"); d[1] = 0; self.d = d / np.linalg.norm(d)
        self.x = np.array([self.d[2], 0, -self.d[0]])
        s = f @ self.d
        self.s0, self.s1 = s.min(), s.max()
        S = np.linspace(self.s0 + 0.004, self.s1 - 0.004, n)
        ang = np.linspace(0, 2 * np.pi, m, endpoint=False)
        R, Cn = [], []
        for u in S:
            q = f[np.abs(s - u) < 0.011]
            q = np.stack([q @ self.x, q[:, 1]], 1)
            c = np.array([(q[:, 0].min() + q[:, 0].max()) / 2, q[:, 1].max() / 2])
            h = q[ConvexHull(q).vertices] - c
            dd = np.stack([np.cos(ang), np.sin(ang)], 1)
            p0, e = h, np.roll(h, -1, 0) - h
            den = dd[:, None, 0] * e[None, :, 1] - dd[:, None, 1] * e[None, :, 0]
            den = np.where(np.abs(den) < 1e-12, 1e-12, den)
            t = (p0[:, 0] * e[:, 1] - p0[:, 1] * e[:, 0])[None] / den
            k = (p0[None, :, 0] * dd[:, None, 1] - p0[None, :, 1] * dd[:, None, 0]) / den
            t = np.where((t > 0) & (k > -1e-6) & (k < 1 + 1e-6), t, -1)
            R.append(t.max(1)); Cn.append(c)
        from scipy.ndimage import gaussian_filter1d
        R = gaussian_filter1d(gaussian_filter1d(np.array(R), 1.5, axis=0), 0.7, axis=1, mode="wrap") + off
        Cn = gaussian_filter1d(np.array(Cn), 1.5, axis=0)
        k = 6
        e = np.linspace(0, 1, k + 1)[1:]
        cap = np.sqrt(1 - (e * 0.999) ** 2)[:, None]
        front, back = R[-1] * cap, R[0] * cap
        cf = Cn[-1] * [1, 0] + [0, 1] * (Cn[-1][1] * (1 - 0.35 * e[:, None])) + np.array([-point * 0.25, 0]) * e[:, None]
        self.R = np.concatenate([back[::-1], R, front])
        self.C = np.concatenate([np.tile(Cn[0], (k, 1)), Cn, cf])
        self.S = np.concatenate([S[0] - e[::-1] * 0.007, S, S[-1] + e * (toe + point)])
        self.n, self.m, self.ang = len(self.S), m, ang

    def points(self, extra=0.0, ymin=0.0):
        r = self.R + extra
        a = self.C[:, None, 0] + r * np.cos(self.ang)
        y = np.maximum(self.C[:, None, 1] + r * np.sin(self.ang), ymin)
        return (self.x * a[..., None] + self.d * self.S[:, None, None] + np.array([0, 1.0, 0]) * y[..., None]).reshape(-1, 3)

    def tris(self):
        i, j = np.meshgrid(np.arange(self.n - 1), np.arange(self.m), indexing="ij")
        a, b = i * self.m + j, i * self.m + (j + 1) % self.m
        c, d = a + self.m, b + self.m
        return np.concatenate([np.stack([a, b, d], -1).reshape(-1, 3), np.stack([a, d, c], -1).reshape(-1, 3)])

    def sole(self, T, wide=0.003, ytop=0.006):
        """T: thickness as a function of normalised length 0 heel .. 1 toe."""
        y = self.C[:, None, 1] + self.R * np.sin(self.ang)
        a = self.C[:, None, 0] + self.R * np.cos(self.ang)
        low = y < 0.03
        lo = np.where(low, a, 9).min(1) - wide; hi = np.where(low, a, -9).max(1) + wide
        bad = lo > 5
        c = self.C[:, 0]
        lo, hi = np.where(bad, c - 0.004, lo), np.where(bad, c + 0.004, hi)
        ss = self.S.copy(); ss[0] -= wide; ss[-1] += wide
        u = (ss - ss[0]) / np.ptp(ss)
        th = np.array([T(x) for x in u])
        out = []
        prof = [(0.0, 0.0), (1.0, 0.0), (1.06, 0.15), (1.06, 0.85), (1.0, 1.0), (0.0, 1.0)]
        for (h, l, s, t) in zip(hi, lo, ss, th):
            m, w = (h + l) / 2, (h - l) / 2
            for k, v in prof:
                out.append([m + w * k, ytop - (ytop + t) * v, s])
            for k, v in prof[::-1]:
                out.append([m - w * k, ytop - (ytop + t) * v, s])
        q = np.array(out)
        p = self.x * q[:, :1] + self.d * q[:, 2:] + np.array([0, 1.0, 0]) * q[:, 1:2]
        M = 12
        i, j = np.meshgrid(np.arange(len(ss) - 1), np.arange(M), indexing="ij")
        a, b = i * M + j, i * M + (j + 1) % M
        t = np.concatenate([np.stack([a, b, b + M], -1).reshape(-1, 3), np.stack([a, b + M, a + M], -1).reshape(-1, 3)])
        N = len(p)
        p = np.concatenate([p, [p[:M].mean(0), p[-M:].mean(0)]])
        k = np.arange(M)
        t = np.concatenate([t, np.stack([k, np.full(M, N), (k + 1) % M], 1), np.stack([k + N - M, (k + 1) % M + N - M, np.full(M, N + 1)], 1)])
        return p, t[:, ::-1]


def foot_w(p):
    t = J("toesL")
    k = smooth(-0.012, 0.012, (p - t) @ np.array([0.1, 0, 0.995]))
    up = smooth(0.075, 0.125, p[:, 1])
    return bone_mix(len(p), footL=(1 - k) * (1 - up), toesL=k * (1 - up), lowerLegL=up)


def heel_post(theta, T, r_top, r_bot, last, zc=0.028, n=20, square=False):
    """Heel modelled in the raised pose, then rotated back into the bind pose."""
    A = J("footL")
    c, s = np.cos(theta), np.sin(theta)
    ball = J("toesL") - A
    floor = -(0.066 * c + ball[2] * s) - T
    top = last.x * last.C[8, 0] + last.d * (last.s0 + zc) - A
    top[1] = -A[1] + 0.004
    rot = lambda v, sg: np.stack([v[..., 0], v[..., 1] * c - sg * v[..., 2] * s, sg * v[..., 1] * s + v[..., 2] * c], -1)
    tp = rot(top, 1)
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    ca, sa = np.cos(a), np.sin(a)
    if square:
        k = 1 / np.maximum(np.abs(ca), np.abs(sa)) ** 0.8
        ca, sa = ca * k, sa * k
    P = []
    for t in np.linspace(0, 1, 9):
        r = r_top + (r_bot - r_top) * smooth(0, 0.75, t)
        P.append(np.stack([tp[0] + ca * r, np.full(n, tp[1] + (floor - tp[1]) * t) + (sa * r * 0.5 * s * (1 - t)), tp[2] + sa * r * 1.1 + 0.006 * (1 - t)], 1))
    P.append(np.tile([tp[0], floor, tp[2]], (n, 1)))
    p = rot(np.concatenate(P), -1) + A
    i, j = np.meshgrid(np.arange(9), np.arange(n), indexing="ij")
    q, b = i * n + j, i * n + (j + 1) % n
    return p, np.concatenate([np.stack([q, b, b + n], -1).reshape(-1, 3), np.stack([q, b + n, q + n], -1).reshape(-1, 3)])


def lift_of(theta, T):
    b = J("toesL") - J("footL")
    return float(0.066 * np.cos(theta) + b[2] * np.sin(theta) - 0.066 + T)


SWAP = [BI[b[:-1] + ("R" if b.endswith("L") else "L")] if b[-1] in "LR" else BI[b] for b in BONE_NAMES]


def pair(meshes):
    """Mirror left-foot pieces to the right and join."""
    out = []
    for m in meshes:
        f = np.array([-1, 1, 1])
        r = Mesh(m.name, m.p * f, m.t[:, ::-1], m.w[:, SWAP], uv=m.uv, n=m.n * f, material=m.material, attrs=m.attrs, morphs={k: v * f for k, v in m.morphs.items()}, extras=m.extras)
        j = join(m.name, [m, r]); j.extras = m.extras
        out.append(j)
    return out


def piece(name, p, t, kind, zone, w=None, extras=None):
    return finish(name, p, t, kind, zone, w=foot_w(p) if w is None else w, torso=False, extras=extras)


def cut(p, t, f):
    a, t, _i = _clip(p, t, f(p))
    return a, t


@garment("pointe-slippers")
def _():
    L = Last(off=0.0026, point=0.004)
    f = lambda p: np.where((p @ L.d) > 0.115, 1, 0.050 - p[:, 1] + 0.18 * np.maximum(p @ L.d - 0.085, 0))
    p, t = cut(L.points(), L.tris(), f)
    ms = [piece("slipper", p, t, "satin", 0), piece("sole", *L.sole(lambda u: 0.002, wide=-0.004), "leather", 2)]
    P = []
    for ph, tw in ((0.0, 1), (np.pi, -1)):  # crossed ankle ribbons
        s = np.linspace(0, 1, 60)
        q = []
        for u in s:
            y = 0.055 + 0.165 * u
            a = ph + tw * u * 2 * np.pi * 1.5 + np.pi / 2
            c = J("footL") * (1 - (y - 0.066) / 0.447) + J("lowerLegL") * ((y - 0.066) / 0.447)
            d = np.array([np.sin(a), 0, np.cos(a)])
            o = np.array([c[0], y, c[2]])
            q.append(o + d * (ray(o, d, False, far=False) + 0.0032))
        P.append(tube(np.array(q), 0.0055, 6, flat=0.25, up=np.array(q) - (J("footL") + [0, 0.05, 0]) * [1, 0, 1])[:2])
    q, t = merge(P)
    ms.append(piece("ribbons", q, t, "satin", 1, w=skin_near(q)))
    return pair(ms), {"heel": 0, "lift": 0.002, "hide": []}


@garment("crystal-heels")
def _():
    L = Last(off=0.0030, point=0.016)
    f = lambda p: 0.055 - p[:, 1] - 0.062 * smooth(0.03, 0.10, p @ L.d) + 0.09 * smooth(0.125, 0.150, p @ L.d)
    p, t = cut(L.points(), L.tris(), f)
    th, T = 0.52, 0.006
    ms = [piece("shoe", p, t, "crystal", 0), piece("sole", *L.sole(lambda u: 0.004 if u < 0.6 else T, wide=-0.001), "silver", 2)]
    h = heel_post(th, T, 0.017, 0.0055, L)
    ms.append(piece("heel", *h, "crystal", 0, w=bone_mix(len(h[0]), footL=1)))
    c = L.d * 0.128 + L.x * L.C[24, 0]; c[1] = 0.052
    ms.append(piece("jewel", *merge([gem(c, 0.009, 8, .6, (0, .8, .6))] + [gem(c + np.array([np.cos(a), .25 * np.sin(a), np.sin(a) * .6]) * 0.013, 0.004, 6, .6, (0, .8, .6)) for a in np.arange(6)]), "gem", 1))
    return pair(ms), {"heel": th, "lift": lift_of(th, T), "hide": []}


# ---------------------------------------------------------------- jewellery & accessories
def necklace(drop, r, kind, n=90, off=0.003, back=1.462):
    y = lambda a: back - drop * np.clip((np.cos(a) + 1) / 2, 0, 1) ** 2.2
    p, nn = ring_points(y, n, off=off, zc=-0.004)
    return p, nn


def collar(y, off, tilt=0.012, n=90):
    """A band round the neck itself: higher at the back, following the slope of the throat."""
    c = J("neck") + (J("head") - J("neck")) * ((y - J("neck")[1]) / (J("head")[1] - J("neck")[1]))
    P, N = [], []
    for a in np.linspace(0, 2 * np.pi, n, endpoint=False):
        d = np.array([np.sin(a), 0, np.cos(a)])
        o = np.array([0, y - tilt * np.cos(a), c[2] + 0.012])
        P.append(o + d * (ray(o, d) + off)); N.append(d)
    P = np.array(P)
    for _ in range(4):
        P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4
    return P, np.array(N)


@garment("moon-pendant")
def _():
    p, n = necklace(0.10, 0.0012, "gold")
    c = p[0] + np.array([0, -0.016, 0.003])
    a = np.linspace(-2.3, 2.3, 24)
    moon = c + np.stack([np.cos(a) * -0.012, np.sin(a) * 0.012, 0 * a], 1)
    w = "chest"
    return [finish("chain", *tube(p, 0.0014, 6, closed=True)[:2], "gold", 0), finish("moon", *tube(moon, 0.0045 * np.cos(a / 2.42 * np.pi / 2) + 0.0006, 8, flat=0.6)[:2], "gold", 0, w=w),
            finish("stone", *gem(c + [0.002, 0, 0.001], 0.005, 8, .7), "gem", 1, w=w)], {"hide": []}


@garment("pearl-collar")
def _():
    P = []
    for k, (d, r) in enumerate(((0.018, 0.0052), (0.052, 0.0045))):
        p, n = necklace(d, r, "pearl", off=r)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(p, -1, 0) - p, axis=1))]
        for u in np.linspace(0, L[-1], int(L[-1] / (r * 2.02)), endpoint=False):
            i = np.searchsorted(L, u, side="right") - 1
            P.append(sphere(p[i % 90] + (p[(i + 1) % 90] - p[i % 90]) * (u - L[i]) / (L[(i + 1) % 91] - L[i] + 1e-9), r, 8, 6))
    return [finish("pearls", *merge(P), "pearl", 0)], {"hide": []}


def lobe():
    h = V[VM["body"]]
    e = h[(h[:, 0] > 0.088) & (h[:, 1] > 1.54) & (h[:, 1] < 1.66)]
    return e[np.argsort(e[:, 1])[:4]].mean(0)


def earrings(parts, extras=None):
    ms = [finish(n, p, t, k, z, w="head", torso=False) for n, p, t, k, z in parts]
    for m in ms:
        m.attrs["sway"] = smooth(0, 0.05, lobe()[1] - m.p[:, 1]) * 0.18
    return pair(ms), {"hide": []}


@garment("teardrop-earrings")
def _():
    l = lobe() + [0.004, 0.002, 0.004]
    s = np.linspace(0, 1, 12)
    drop = tube(l + np.stack([0 * s, -0.012 - 0.022 * s, 0 * s], 1), 0.0062 * np.sin(np.clip(s, 0.01, 0.99) ** 1.6 * np.pi) ** 0.7 + 0.0004, 10)[:2]
    return earrings([("stud", *sphere(l, 0.0042, 10, 7), "gold", 0), ("drop", *drop, "gem", 1), ("cap", *tube(l + np.stack([0 * s, -0.013 * s, 0 * s], 1), 0.0012, 6)[:2], "gold", 0)])


def crown_ring(el, n=96, off=0.02, a0=0.0, a1=2 * np.pi, tilt=0.18):
    a = np.linspace(a0, a1, n, endpoint=a1 < 6.2)
    return a, scalp(a, el - tilt * np.cos(a) * -1 * 1.0 * 0 + tilt * np.cos(a), off)


@garment("swan-tiara")
def _():
    a, base = crown_ring(0.74, 80, 0.018, -1.35, 1.35, 0.10)
    up = base - (HEAD_C - [0, 0.03, 0]); up /= np.linalg.norm(up, axis=1, keepdims=True)
    h = 0.012 + 0.042 * np.exp(-(a / 0.42) ** 2) + 0.010 * np.cos(a * 11) ** 2 * (np.abs(a) < 1.3)
    lift = up * 0.35 + [0, 0.94, 0]
    top = base + lift * h[:, None]
    P = [tube(base, 0.0032, 7)[:2], tube(top, 0.0020, 6)[:2]]
    S = []
    for i in range(4, 77, 6):
        P.append(tube(np.linspace(base[i], top[i], 5), 0.0014, 5)[:2])
        S.append(gem((base[i] + top[i]) / 2 + up[i] * [1, 0.1, 1] * 0.002, 0.0030 + h[i] * 0.075, 8, .6, up[i] * [1, 0.1, 1]))
        S.append(sphere(top[i] + [0, 0.002, 0], 0.0030, 8, 6))
    c = (base[39] + base[40]) / 2 + [0, 0.028, 0.003]
    for s in (1, -1):  # swan-wing scrolls
        for k in range(4):
            u = np.linspace(0, 1, 14)
            r0 = 0.012 + 0.010 * k
            P.append(tube(c + np.stack([s * r0 * np.sin(u * 2.2), -0.012 + 0.020 * u + r0 * 0.7 * (1 - np.cos(u * 2.0)) * .7, -0.0025 * k * u], 1), 0.0019 * (1 - 0.7 * u), 6)[:2])
    S.append(gem(c + [0, 0.004, 0.002], 0.0085, 10, .6))
    return [finish("tiara", *merge(P), "gold", 0, w="head"), finish("stones", *merge(S), "gem", 1, w="head")], {"hide": []}


@garment("rose-wreath")
def _():
    a, base = crown_ring(0.66, 72, 0.024, tilt=0.10)
    P, Lf, rng = [tube(base, 0.004, 7, closed=True)[:2]], [], np.random.default_rng(3)
    R = []
    for i, k in enumerate(range(0, 72, 5)):
        o = base[k] - HEAD_C; o /= np.linalg.norm(o)
        x = np.cross(o, [0, 1, 0]); x /= np.linalg.norm(x); y = np.cross(x, o)
        sz = rng.uniform(0.013, 0.019)
        for q in range(9):  # rose petals spiral
            an, rr = q * 2.4, sz * (0.18 + 0.092 * q)
            pc = base[k] + o * (0.010 - 0.0009 * q) + (np.cos(an) * x + np.sin(an) * y) * rr * 0.55
            pp, tt = sphere(np.zeros(3), 1, 8, 6)
            ra = np.cos(an) * x + np.sin(an) * y; tn = np.cross(o, ra)
            pp = pc + pp[:, :1] * tn * rr * 0.62 + pp[:, 1:2] * (o * 0.8 + ra * 0.5) * rr * 0.60 + pp[:, 2:] * ra * 0.0022
            R.append((pp, tt))
        for s in (1, -1):
            t = np.linspace(0, 1, 6)
            c = base[k] + o * 0.004 + x * s * (sz * 0.8 + 0.022 * t)[:, None] + y * (rng.uniform(-.01, .01) * t)[:, None]
            Lf.append(tube(c, 0.007 * np.sin(np.clip(t, .05, .97) * np.pi) ** .8, 6, flat=0.2, up=np.tile(o, (6, 1)))[:2])
    return [finish("roses", *merge(R), "velvet", 0, w="head"), finish("leaves", *merge(P + Lf), "satin", 1, w="head")], {"hide": []}


@garment("opera-gloves")
def _():
    sh = Shell(lambda x, y, z, a: a - 0.52, offset=0.0022, relax=2, thick=0.0015)
    return [sh.mesh("gloves", "satin", 0)] + [piping("edge", l, 0.0025, "satin", 1) for l in sh.loops() if len(l["p"]) > 12], {"hide": [sleeve(0.6, 9)]}


@garment("silk-tights")
def _():
    sh = Shell(below(1.03), no_arms(0.1), offset=0.0018, relax=1, thick=0)
    return [sh.mesh("tights", "stocking", 0, hem=False)], {"hide": []}


@garment("fairy-wings")
def _():
    ms, V_, E_ = [], [], []
    outlines = [  # upper and lower wing outlines in wing space (out, up)
        np.array([[0, 0], [0.06, 0.13], [0.20, 0.30], [0.38, 0.385], [0.47, 0.33], [0.44, 0.18], [0.30, 0.04], [0.12, -0.025]]),
        np.array([[0, -0.02], [0.13, -0.035], [0.27, -0.07], [0.33, -0.17], [0.27, -0.31], [0.17, -0.36], [0.10, -0.25], [0.04, -0.11]])]
    from scipy.interpolate import CubicSpline
    root = np.array([0.018, 1.285, 0])
    root[2] = -ray(np.array([0.018, 1.285, 0]), np.array([0, 0, -1.0])) - 0.012
    for s in (1, -1):
        for w, o in enumerate(outlines):
            c = CubicSpline(np.linspace(0, 1, len(o) + 1), np.vstack([o, o[:1]]), bc_type="periodic")(np.linspace(0, 1, 61)[:-1])
            hub = o.mean(0) * 0.12
            rr = np.linspace(0, 1, 12)
            q = hub + (c[:, None] - hub) * rr[None, :, None]
            z = lambda q: -0.05 - 0.38 * q[..., 0] + 0.05 * np.sin(q[..., 0] * 9) - 0.012 * w
            p = np.stack([s * (root[0] + q[..., 0] * 0.92), root[1] + q[..., 1], root[2] + z(q) + 0.05], -1).reshape(-1, 3)
            uv = np.stack([np.repeat(np.linspace(0, 1, 60), 12), np.tile(rr, 60)], 1)
            m = finish("wing", p, grid_tris(60, 12, True), "wing", 0, w="chest", uv=uv, sway=np.clip(q[..., 0].ravel() * 1.2, 0, 1) * 0.35, extras={"wing": 1})
            V_.append(m)
            e = np.stack([s * (root[0] + c[:, 0] * 0.92), root[1] + c[:, 1], root[2] + z(c) + 0.05], 1)
            P = [tube(e, 0.0028, 6, closed=True)[:2]]
            sw = [np.repeat(np.clip(c[:, 0] * 1.2, 0, 1) * 0.35, 6)]
            for k in range(6, 56, 8):
                t = np.linspace(0, 1, 12)[:, None]
                v = hub + (c[k] - hub) * t + np.array([0.0, 0.02]) * np.sin(t * np.pi)
                P.append(tube(np.stack([s * (root[0] + v[:, 0] * .92), root[1] + v[:, 1], root[2] + z(v) + 0.05], 1), 0.0016 * (1.2 - t[:, 0]), 5)[:2])
                sw.append(np.repeat(np.clip(v[:, 0] * 1.2, 0, 1) * 0.35, 5))
            E_.append(finish("veins", *merge(P), "gold", 1, w="chest", sway=np.concatenate(sw), extras={"wing": 1}))
    a, b = join("wings", V_), join("veins", E_)
    a.extras, b.extras = {"zone": 0, "wing": 1}, {"zone": 1, "wing": 1, "tri": 1}
    return [a, b], {"hide": []}


def held(meshes, bone, point, axis=None):
    """Hangs upright from a bone. point: where, in the bind pose; axis: which point of the thing goes there."""
    for m in meshes:
        m.extras["attach"] = {"bone": bone, "at": [float(q) for q in point], **({} if axis is None else {"from": [float(q) for q in axis]})}
    return meshes


@garment("starlight-wand")
def _():
    g = J("middle1R") * 0.6 + J("handR") * 0.4 + np.array([0.0, -0.018, 0.012])
    d = np.array([-0.22, 0.86, 0.46]); d /= np.linalg.norm(d)
    s = np.linspace(-0.10, 0.26, 40)
    rod = tube(g + d * s[:, None], 0.0042 + 0.0012 * np.sin(s * 70), 8)[:2]
    c = g + d * 0.30
    x = np.array([1.0, 0, 0]); x -= d * (x @ d); x /= np.linalg.norm(x); y = np.cross(d, x)
    a = np.arange(10) * np.pi / 5
    r = np.where(np.arange(10) % 2 == 0, 0.046, 0.019)
    rim = c + (np.cos(a) * r)[:, None] * d + (np.sin(a) * r)[:, None] * x
    P = []
    for i in range(10):
        for z in (y, -y):
            P += [c + z * 0.012, rim[i], rim[(i + 1) % 10]]
    star = (np.array(P), np.arange(len(P)).reshape(-1, 3))
    rib = [tube(g + d * 0.255 + np.stack([np.sin(q * 5 + k) * 0.008 + k * 0.012 * q, -0.16 * q, 0.01 * np.cos(q * 6)], 1), 0.0045, 6, flat=0.25)[:2] for k in (-1, 1) for q in [np.linspace(0, 1, 18)]]
    ms = [finish("rod", *rod, "gold", 0, w="handR"), finish("star", *star, "glow", 1, w="handR"), finish("ribbon", *merge(rib), "satin", 1, w="handR", sway=np.tile(np.repeat(np.linspace(0, .4, 18), 6), 2))]
    from holds import palm
    return held(ms, "handR", palm(0.005), g), {"hide": [], "grip": "rod"}


def bag(point, build):
    return held(build, "foreArmL", point), {"hide": [], "carry": "L"}


BAG_AT = J("foreArmL") * 0.62 + J("handL") * 0.38


def handle(at, w, drop, r, kind, zone, flat=1.0):
    t = np.linspace(0, np.pi, 28)
    c = at + np.stack([0 * t, -drop + (drop + 0.03) * np.sin(t) ** 0.6, -np.cos(t) * w], 1)
    return finish("handle", *tube(c, r, 7, flat=flat)[:2], kind, zone, w="foreArmL", torso=False)


@garment("satin-pouch")
def _():
    at = BAG_AT
    s = np.linspace(0, 1, 26)
    prof = 0.052 * np.sin(np.clip(s * 0.86 + 0.02, 0, 1) * np.pi) ** 0.55 + 0.020 * smooth(0.86, 1, s)
    a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    y = at[1] - 0.20 + 0.125 * s
    P = np.stack([np.outer(np.cos(a), prof) * (1 + 0.05 * np.cos(a * 12))[:, None] * 0.7, np.tile(y, (48, 1)), np.outer(np.sin(a), prof) * (1 + 0.05 * np.cos(a * 12))[:, None]], -1).reshape(-1, 3) + at * [1, 0, 1]
    ms = [finish("pouch", P, grid_tris(48, 26, True), "satin", 0, w="foreArmL", torso=False), handle(at, 0.03, 0.095, 0.0028, "gold", 1)]
    c = at + [0, -0.115, 0]
    q, t, _u = tube(c + np.stack([np.cos(a) * 0.031, 0 * a, np.sin(a) * 0.043], 1), 0.0042, 7, closed=True)
    ms.append(finish("cord", q, t, "gold", 1, w="foreArmL", torso=False))
    ms.append(finish("tassel", *merge([sphere(c + [0.036, -0.012, 0], 0.007, 8, 6), tube(c + [0.036, -0.015, 0] + np.outer(np.linspace(0, 1, 6), [0.004, -0.035, 0]), np.linspace(0.003, 0.007, 6), 8)[:2]]), "gold", 1, w="foreArmL", torso=False))
    return bag(at, ms)


# ================================================================ FASHION DISTRICT
@garment("baby-tee")
def _():
    b = Shell(above(1.105), scoop(0.085, 0.075, 0.035), arms_to(0.34), offset=0.008, relax=12, bridge=60).drape(0.05, gravity=0.8, frames=20, bend=1.5)
    ms = [b.mesh("tee", "cotton", 0)]
    ms += [piping("rib", l, 0.0026, "cotton", 1) for l in b.loops()]
    # rhinestone star on the chest
    P = []
    for i in range(10):
        a, a2 = i * np.pi / 5, (i + 1) * np.pi / 5
        r, r2 = (0.036, 0.015) if i % 2 == 0 else (0.015, 0.036)
        for u in np.linspace(0, 1, 5)[:-1]:
            x = np.sin(a) * r * (1 - u) + np.sin(a2) * r2 * u; y = 1.262 + np.cos(a) * r * (1 - u) + np.cos(a2) * r2 * u
            z = b.p[np.argmin(np.hypot(b.p[:, 0] - x, b.p[:, 1] - y) + (b.p[:, 2] < 0.03)), 2]
            P.append(gem(np.array([x, y, z + 0.0025]), 0.0030, 6, .6))
    ms.append(finish("rhinestones", *merge(P), "gem", 2))
    return ms, {"hide": [torso(1.14, 1.34), sleeve(0.0, 0.25)]}


@garment("ribbed-turtleneck")
def _():
    b = Shell(above(1.04), below(1.505), lambda x, y, z, a: 1.9 - a, offset=0.006, relax=8, bridge=45).drape(0.035, gravity=0.6, frames=16, bend=2.0)
    ms = [b.mesh("knit", "knit", 0)]
    c = Shell(above(1.452), below(1.50), no_arms(0.0), offset=0.0085, relax=8)
    ms.append(c.mesh("collar", "knit", 0))
    return ms, {"hide": [torso(1.06, 1.49), sleeve(0.0, 1.84)]}


@garment("halter-top")
def _():
    def h(x, y, z, a):
        k = z > 0.0
        w = 0.125 - np.maximum(y - 1.28, 0) * 0.62
        return np.where(k, np.minimum((w - np.abs(x)) * 1.0, 1.462 - y), np.maximum(1.235 - y, np.minimum(y - 1.445, 1.468 - y)))
    b = Shell(above(1.115), h, no_arms(0.0), offset=0.007, relax=10, bridge=60).drape(0.01, gravity=0.4, frames=14, bend=2.0)
    ms = [b.mesh("halter", "sequin", 0)] + [piping("edge", l, 0.0024, "satin", 2) for l in b.loops()]
    return ms, {"hide": [torso(1.15, 1.21)]}


def pants(name, kind, waist, hem, off, flare=0.0, fit=0.0, knee=0.50, relax=10, zone=0, baggy=0.0):
    def o(x, y, z, a):
        return off + fit * smooth(0.9, 0.7, y) + baggy * smooth(0.88, 0.7, y)
    b = Shell(below(waist), above(hem), legs_only, offset=o, relax=relax).drape(0.035 + baggy * 3, gravity=0.8, frames=20, bend=2.5, stiff=16)
    s = np.sign(b.base[:, 0])
    hip, kn, an = J("upperLegL"), J("lowerLegL"), J("footL")
    y = b.base[:, 1]
    t = np.clip((kn[1] - y) / (kn[1] - an[1]), 0, 1.2)
    ax = np.where(y > kn[1], 0, kn[0] + (an[0] - kn[0]) * t) * s
    az = kn[2] + (an[2] - kn[2]) * t + 0.01
    k = smooth(knee, knee - 0.44, y)
    d = np.stack([b.p[:, 0] - ax, b.p[:, 2] - az], 1)
    r = np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
    ang = np.arctan2(d[:, 0], d[:, 1])
    grow = flare * k * (1 + 0.10 * np.cos(ang * 6))
    b.p[:, 0] += d[:, 0] / r[:, 0] * grow * 0.75
    b.p[:, 2] += d[:, 1] / r[:, 0] * grow
    b.sway = k * 0.12 * (flare > 0.02)
    return b


def belt(y, r, kind, zone, off, buckle=True, tilt=0.0):
    p, n = ring_points(lambda a: y + tilt * np.cos(a), off=off)
    q, t, _u = tube(p, r, 8, closed=True, flat=0.25, up=n)
    ms = [finish("belt", q, t, kind, zone)]
    if buckle:
        c = p[0] + [0, 0, 0.004]
        a = np.linspace(0, 2 * np.pi, 5)[:-1] + np.pi / 4
        fr = c + np.stack([np.cos(a) * r * 1.9, np.sin(a) * r * 1.7, 0 * a], 1)
        fr = np.concatenate([np.linspace(fr[i], fr[(i + 1) % 4], 6)[:-1] for i in range(4)])
        ms.append(finish("buckle", *tube(fr, 0.0028, 6, closed=True)[:2], "gold", 2))
    return ms


@garment("flare-jeans")
def _():
    b = pants("jeans", "denim", 1.035, 0.012, 0.0075, flare=0.082, knee=0.52)
    ms = [b.mesh("jeans", "denim", 0)] + belt(1.025, 0.012, "leather", 1, 0.0125)
    P = []
    from geom import BODY_T
    for s in (1, -1):  # pockets stitched on the back
        for sgn in (-1,):
            o = []
            for u in np.linspace(0, 1, 30):
                k = u * 5
                pts = np.array([[-.032, .04], [.032, .04], [.032, -.02], [0, -.042], [-.032, -.02], [-.032, .04]])
                i = min(int(k), 4); q = pts[i] * (1 - (k - i)) + pts[i + 1] * (k - i)
                x, y = s * 0.075 + q[0], 0.93 + q[1]
                o.append([x, y, -ray(np.array([x, y, 0]), np.array([0, 0, -1.0])) - 0.0105])
            P.append(tube(np.array(o), 0.0015, 5)[:2])
    ms.append(finish("stitch", *merge(P), "satin", 2))
    return ms, {"hide": [torso(0.05, 1.005)]}


@garment("cargo-pants")
def _():
    b = pants("cargo", "cotton", 1.02, 0.045, 0.009, flare=0.040, knee=0.62, baggy=0.016, relax=18)
    ms = [b.mesh("cargo", "cotton", 0)] + belt(1.012, 0.009, "satin", 1, 0.014, False)
    n = None
    P, Q = [], []
    for s in (1, -1):
        for y in (0.60,):
            o = np.array([s * 0.13, y, 0.03]); t = ray(o, np.array([s * 1.0, 0, 0]), False)
            c = o + [s * (t + 0.022), 0, 0]
            P.append(rbox(c, (0.013, 0.058, 0.045), exp=0.35)); Q.append(rbox(c + [s * 0.004, 0.052, 0], (0.0135, 0.016, 0.048), exp=0.35))
            Q.append(sphere(c + [s * 0.018, 0.045, 0], 0.005, 8, 6))
    p, t = merge(P); ms.append(finish("pockets", p, t, "cotton", 0, torso=False, w=skin_near(p, 30, soft=.06)))
    p, t = merge(Q); ms.append(finish("flaps", p, t, "cotton", 1, torso=False, w=skin_near(p, 30, soft=.06)))
    P = []
    for lp in [l for l in b.loops() if l["p"][:, 1].mean() < 0.2]:
        ms.append(piping("cuff", lp, 0.006, "cotton", 1))
    return ms, {"hide": [torso(0.09, 0.995)]}


@garment("plaid-mini")
def _():
    sk = skirt("mini", "wool", 1.055, 0.735, 0.085, folds=18, fold=0.013, rows=18, n=198, drape={"bend": 1.5, "under": 0.75, "frames": 18}, power=0.9, legs=0.72, clear=0.008, sway=0.5, extras={"pattern": "plaid"})
    return [sk] + belt(1.05, 0.011, "leather", 1, 0.0135), {"hide": [torso(0.80, 1.03)]}


@garment("pinafore-dress")
def _():
    def top(x, y, z, a):
        k = smooth(-0.02, 0.03, z)
        bib = np.minimum(1.285 - y, 0.088 - np.abs(x) + np.maximum(1.20 - y, 0) * 3)
        strap = np.minimum(0.013 - np.abs(np.abs(x) - 0.074), 1.468 - y)
        return np.maximum(np.where(z > 0.0, bib, 1.17 - y), strap)
    b = Shell(above(1.07), top, no_arms(-0.02), offset=0.0115, relax=14, bridge=70).drape(-0.01, gravity=0.2, frames=12, bend=4.0, gap=0.009)
    sk = skirt("skirt", "wool", 1.085, 0.72, 0.09, folds=16, fold=0.013, rows=18, n=180, drape={"bend": 1.5, "under": 0.75, "frames": 18}, power=0.9, legs=0.72, clear=0.011, sway=0.5, extras={"pattern": "plaid"})
    ms = [b.mesh("bib", "wool", 0, extras={"pattern": "plaid"}), sk] + [piping("edge", l, 0.0026, "satin", 1) for l in b.loops()]
    P = [sphere(np.array([s * 0.074, 1.272, ray(np.array([s * .074, 1.272, 0]), np.array([0, 0, 1.0])) + 0.014]), 0.009, 12, 8, (1, 1, .5)) for s in (1, -1)]
    ms.append(finish("buttons", *merge(P), "gold", 2))
    return ms + belt(1.085, 0.008, "satin", 1, 0.016, False), {"hide": [torso(0.79, 1.06)], "over": 1}


def jacket_open(w0, w1, y0=1.08, y1=1.46):
    return lambda x, y, z, a: np.where(z > 0.0, np.abs(x) - (w0 + (w1 - w0) * np.clip((y - y0) / (y1 - y0), 0, 1)), 1.0)


@garment("plaid-blazer")
def _():
    b = Shell(above(1.03), jacket_open(0.012, 0.062), scoop(0.066, 0.05, 0.022), arms_to(1.88), offset=lambda x, y, z, a: 0.0145 + 0.004 * smooth(0, 1.8, a), relax=20, thick=0.005, bridge=70).drape(0.03, gravity=0.7, frames=18, bend=6.0, stiff=20, gap=0.012)
    ms = [b.mesh("blazer", "wool", 0, extras={"pattern": "plaid"})]
    lp = max(b.loops(), key=lambda l: len(l["p"]))
    ms.append(piping("edge", lp, 0.0036, "satin", 1))
    # lapels: a folded band following the neckline
    P, idx, T = [], [], []
    sel = [i for i in range(len(lp["p"])) if lp["p"][i, 1] > 1.17]
    order = np.argsort(np.arctan2(lp["p"][sel, 0], lp["p"][sel, 2] + 0.02) % (2 * np.pi) * 0 + np.array(sel))
    brk = np.where(np.diff(sel) > 1)[0]
    if len(brk):
        sel = sel[brk[0] + 1:] + sel[:brk[0] + 1]
    from scipy.ndimage import gaussian_filter1d
    q = gaussian_filter1d(lp["p"][sel], 2, axis=0, mode="nearest"); nn = gaussian_filter1d(lp["n"][sel], 3, axis=0, mode="nearest")
    tg = np.gradient(q, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True)
    side_ = np.cross(tg, nn); side_ /= np.linalg.norm(side_, axis=1, keepdims=True)
    mid = b.p[(b.p[:, 1] > 1.3) & (np.abs(b.p[:, 0]) > 0.1)].mean(0) * 0
    if ((q[len(q) // 4] + side_[len(q) // 4] * 0.01)[0]) ** 2 < q[len(q) // 4][0] ** 2:
        side_ = -side_
    u = np.linspace(0, 1, len(q)); wd = 0.008 + 0.036 * np.sin(np.clip(u, 0, 1) * np.pi) ** 0.5
    notch = np.minimum(np.abs(u - 0.33), np.abs(u - 0.67)); wd *= 0.55 + 0.45 * smooth(0, 0.035, notch)
    rows = [q + side_ * (wd * k)[:, None] + nn * h for k, h in ((0, 0.003), (0.5, 0.0085), (1, 0.005))]
    p = np.stack(rows, 1).reshape(-1, 3); k = np.repeat(np.array(sel), 3)
    ms.append(Mesh("lapel", p, grid_tris(len(q), 3), lp["w"][k], material="wool", attrs={"sway": np.zeros(len(p)), "cov": np.stack([p[:, 1], lp["arm"][k]], 1)},
                   morphs={"district": district(p), **{a: v[k] for a, v in lp["m"].items()}}, extras={"zone": 1, "tri": 1}))
    P = [sphere(np.array([0.035, y, ray(np.array([.035, y, 0]), np.array([0, 0, 1.0])) + 0.019]), 0.0075, 12, 8, (1, 1, .5)) for y in (1.135, 1.095)]
    ms.append(finish("buttons", *merge(P), "gold", 2))
    return ms, {"hide": [sleeve(0.05, 1.80), {"y": [1.06, 1.33], "arm": [-9, 0.05], "back": 1}]}


@garment("cloud-puffer")
def _():
    def o(x, y, z, a):
        t = np.where(a > 0.02, a * 5.2, (1.42 - y) * 17)
        return 0.014 + 0.022 * np.abs(np.sin(t * np.pi)) ** 0.6 * smooth(1.45, 1.40, y)
    b = Shell(above(1.115), jacket_open(0.035, 0.06), below(1.462), arms_to(1.88), offset=o, relax=14, thick=0.006)
    ms = [b.mesh("puffer", "vinyl", 0)]
    ms += [piping("rib", l, 0.0055, "cotton", 1) for l in b.loops()]
    p, n = ring_points(lambda a: 1.462 + 0.012 * -np.cos(a), off=0.022, zc=-0.005)
    k = [i for i in range(72) if abs(((i / 72 * 360) + 180) % 360 - 180) > 38]
    c = p[k[0]:k[-1] + 1]
    ms.append(finish("collar", *tube(c + [0, 0.012, 0], 0.021 * np.sin(np.linspace(0.35, np.pi - 0.35, len(c))) ** 0.4, 10, flat=0.7)[:2], "vinyl", 0, w=bone_mix(len(c) * 10, chest=.8, neck=.2)))
    return ms, {"hide": [sleeve(0.05, 1.80), {"y": [1.15, 1.33], "arm": [-9, 0.05], "back": 1}]}


@garment("skyscraper-boots")
def _():
    L = Last(off=0.0055, top=0.12, toe=0.012)
    ms = [piece("foot", L.points(), L.tris(), "leather", 0)]
    sh = Shell(below(0.44), above(0.062), side(1), legs_only, offset=lambda x, y, z, a: 0.008 + 0.006 * smooth(0.2, 0.42, y), relax=16)
    w = sh.w
    ms.append(sh.mesh("shaft", "leather", 0))
    ms += [piping("top", l, 0.0045, "leather", 1) for l in sh.loops() if l["p"][:, 1].mean() > 0.3]
    th, T = 0.34, 0.038
    ms.append(piece("platform", *L.sole(lambda u: T * smooth(0.46, 0.62, u) + 0.006, wide=0.006, ytop=0.012), "leather", 1))
    h = heel_post(th, T, 0.031, 0.030, L, square=True)
    ms.append(piece("heel", *h, "leather", 1, w=bone_mix(len(h[0]), footL=1)))
    P = []
    for y in (0.13, 0.19, 0.25):
        o = J("footL") * (1 - (y - .066) / .447) + J("lowerLegL") * ((y - .066) / .447); o[1] = y
        a = np.linspace(0, 2 * np.pi, 32, endpoint=False)
        c = np.array([o + np.array([np.sin(t), 0, np.cos(t)]) * (ray(o, np.array([np.sin(t), 0, np.cos(t)]), False, far=False) + 0.0125) for t in a])
        ms.append(piece("strap", *tube(c, 0.009, 6, closed=True, flat=0.22, up=c - o)[:2], "leather", 1, w=None))
        P.append(rbox(c[7] + [0.003, 0, 0], (0.004, 0.011, 0.010), exp=.3))
    ms.append(piece("buckles", *merge(P), "silver", 2))
    out = []
    for z in {m.extras["zone"] for m in ms}:
        g = [m for m in ms if m.extras["zone"] == z]
        j = join(g[0].name, g); j.extras = {"zone": z, "tri": 1}; out.append(j)
    return pair(out), {"heel": th, "lift": lift_of(th, T), "hide": [torso(-1, 0.41)]}


@garment("bubble-sneakers")
def _():
    L = Last(off=0.006, top=0.10, toe=0.012)
    f = lambda p: 0.088 - p[:, 1] - 0.012 * smooth(0.0, 0.06, p @ L.d)
    p, t = cut(L.points(), L.tris(), f)
    T = 0.040
    ms = [piece("upper", p, t, "leather", 0), piece("sole", *L.sole(lambda u: T, wide=0.007, ytop=0.018), "cotton", 1)]
    P = []
    c0 = L.x * L.C[14, 0]
    for i in range(5):
        s = 0.062 + 0.016 * i
        k = np.argmin(np.abs(L.S - s))
        ytop = L.C[k, 1] + L.R[k].max() * 0 + L.R[k][7]
        u = np.linspace(-1, 1, 9)
        q = L.x * (L.C[k, 0] + u * 0.020)[:, None] + L.d * s + np.array([0, 1.0, 0]) * (min(ytop, 0.086) + 0.004 - 0.008 * u ** 2)[:, None]
        P.append(tube(q, 0.0036, 6, flat=0.6)[:2])
    c = L.d * 0.055 + L.x * L.C[14, 0] + [0, 0.093, 0]
    for s in (1, -1):
        u = np.linspace(0, 1, 14)
        P.append(tube(c + L.x * (s * 0.024 * np.sin(u * np.pi))[:, None] + L.d * (0.014 * np.sin(u * 2 * np.pi))[:, None], 0.0032, 6)[:2])
    ms.append(piece("laces", *merge(P), "cotton", 2))
    co = Shell(below(0.115), above(0.07), side(1), legs_only, offset=0.0085, relax=8)
    ms.append(co.mesh("collar", "cotton", 1))
    return pair(ms), {"heel": 0, "lift": T, "hide": []}


@garment("thigh-socks")
def _():
    sh = Shell(below(0.66), legs_only, offset=0.0028, relax=3, thick=0.002)
    ms = [sh.mesh("socks", "knit", 0)]
    ms += [piping("band", l, 0.004, "knit", 1) for l in sh.loops() if len(l["p"]) > 14]
    return ms, {"hide": [torso(-1, 0.63)]}


@garment("mega-hoops")
def _():
    l = lobe() + [0.004, 0.001, 0.0]
    a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    return earrings([("hoop", *tube(l + np.stack([0 * a + 0.002, -0.029 + 0.029 * np.cos(a), 0.029 * np.sin(a)], 1), 0.0028, 8, closed=True)[:2], "gold", 0)])


@garment("star-choker")
def _():
    p, n = collar(1.500, 0.0030)
    q, t, _u = tube(p, 0.0068, 8, closed=True, flat=0.25, up=n)
    c = p[0] + [0, -0.017, 0.004]
    a = np.arange(10) * np.pi / 5
    r = np.where(np.arange(10) % 2 == 0, 0.0135, 0.0056)
    rim = c + np.stack([np.sin(a) * r, np.cos(a) * r, 0 * a], 1)
    P = []
    for i in range(10):
        P += [c + [0, 0, 0.004], rim[(i + 1) % 10], rim[i]]
    return [finish("band", q, t, "velvet", 0, w=skin_near(q)), finish("star", np.array(P), np.arange(30).reshape(-1, 3), "gold", 1, w=skin_near(np.array(P)))], {"hide": []}


@garment("baguette-bag")
def _():
    at = BAG_AT
    c = at + [0, -0.155, 0]
    ms = [finish("body", *rbox(c, (0.024, 0.045, 0.092), exp=.38, taper=.12), "vinyl", 0, w="foreArmL", torso=False),
          finish("flap", *rbox(c + [0.004, 0.018, 0], (0.0245, 0.030, 0.095), exp=.38), "vinyl", 1, w="foreArmL", torso=False),
          handle(at, 0.062, 0.115, 0.0065, "vinyl", 1, 0.5)]
    P = [sphere(c + [0.030, -0.008, 0], 0.010, 12, 8, (.5, 1, 1))]
    u = np.linspace(0, 1, 20)
    P.append(tube(c + np.stack([0.029 + 0 * u, 0.010 - 0.020 * np.sin(u * np.pi), -0.05 + 0.1 * u], 1), 0.0018, 6)[:2])
    ms.append(finish("clasp", *merge(P), "gold", 2, w="foreArmL", torso=False))
    return bag(at, ms)


@garment("plaid-beret")
def _():
    ax = np.array([-0.30, 0.90, -0.12]); ax /= np.linalg.norm(ax)
    c = HEAD_C + ax * 0.066
    x = np.cross([0, 0, 1.0], ax); x /= np.linalg.norm(x); z = np.cross(x, ax)
    M = np.stack([x, ax, z])
    s = np.linspace(0, 1, 26)
    R = np.interp(s, [0, .08, .3, .55, .8, .95, 1], [.092, .096, .128, .140, .112, .05, .001])
    H = np.interp(s, [0, .08, .3, .55, .8, .95, 1], [-.018, -.006, .004, .026, .050, .060, .062])
    from scipy.ndimage import gaussian_filter1d
    R, H = gaussian_filter1d(R, 1.4, mode="nearest"), gaussian_filter1d(H, 1.4, mode="nearest"); R[-1] = .001
    a = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    soft = 1 + 0.02 * np.sin(a * 5 + 1)
    p = np.stack([np.outer(np.cos(a) * soft, R), np.tile(H, (72, 1)) + 0.010 * np.outer(np.cos(a - 2.6), smooth(0, .5, s) * (1 - smooth(.8, 1, s))), np.outer(np.sin(a) * soft, R)], -1).reshape(-1, 3) @ M + c
    b = np.stack([np.cos(a) * .0935, 0 * a - .014, np.sin(a) * .0935], 1) @ M + c
    t = np.linspace(0, 1, 6)
    ms = [finish("beret", p, grid_tris(72, 26, True), "wool", 0, w="head", extras={"pattern": "plaid"}), finish("band", *tube(b, 0.0075, 8, closed=True)[:2], "leather", 1, w="head"),
          finish("stem", *tube(c + ax * (0.060 + 0.018 * t)[:, None], 0.0035, 7)[:2], "wool", 1, w="head")]
    return ms, {"hide": [], "hat": 1}


@garment("tinted-shades")
def _():
    F, Ln = [], []
    zf = V[VM["body"]][:, 2].max()
    for s in (1, -1):
        c = EYE_C["l"] * [s, 1, 1] + [s * 0.002, 0.0, 0]
        a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
        ca, sa = np.cos(a), np.sin(a)
        rx, ry = 0.031 * np.sign(ca) * np.abs(ca) ** 0.8, 0.021 * np.sign(sa) * np.abs(sa) ** 0.8 + 0.003 * ca
        z = lambda x: 0.170 - 0.35 * np.maximum(np.abs(x) - 0.03, 0) - 5 * np.maximum(np.abs(x) - 0.045, 0) ** 2
        r = np.stack([c[0] + s * rx, c[1] + ry, z(c[0] + s * rx)], 1)
        F.append(tube(r, 0.0026, 7, closed=True)[:2])
        q = np.concatenate([[r.mean(0) + [0, 0, .003]], r])
        k = np.arange(40)
        Ln.append((q, np.stack([np.zeros(40, int), k + 1, (k + 1) % 40 + 1], 1)))
        t = np.linspace(0, 1, 14)[:, None]
        e = r[0]; ear = np.array([s * 0.101, c[1] + 0.002, 0.012])
        F.append(tube(e * (1 - t) + ear * t + np.array([s * 0.010, 0, 0]) * np.sin(t * np.pi), 0.0024, 6)[:2])
    t = np.linspace(-1, 1, 10)
    F.append(tube(np.stack([t * 0.008, 1.615 + 0.003 * (1 - t ** 2), 0.171 + 0 * t], 1), 0.0024, 6)[:2])
    return [finish("frame", *merge(F), "gold", 1, w="head"), finish("lens", *merge(Ln), "lens", 0, w="head")], {"hide": []}


@garment("arm-warmers")
def _():
    sh = Shell(lambda x, y, z, a: a - 1.08, lambda x, y, z, a: 2.22 - a, offset=lambda x, y, z, a: 0.006 + 0.004 * np.abs(np.sin(a * 22)) + 0.012 * smooth(1.9, 2.2, a) * 0, relax=6)
    return [sh.mesh("warmers", "knit", 0, extras={"pattern": "stripes"})], {"hide": [sleeve(1.15, 2.1)]}


@garment("neon-halo")
def _():
    a = np.linspace(0, 2 * np.pi, 64, endpoint=False)
    c = HEAD_C + [0, 0.215, -0.02]
    p = c + np.stack([np.cos(a) * 0.088, 0.018 * np.sin(a) * -1, np.sin(a) * 0.088], 1)
    return [finish("halo", *tube(p, 0.0062, 10, closed=True)[:2], "glow", 0, w="head", sway=0.05)], {"hide": []}


@garment("bat-wings")
def _():
    ms = []
    root = np.array([0.02, 1.29, -ray(np.array([0.02, 1.29, 0]), np.array([0, 0, -1.0])) - 0.012])
    tips = np.array([[0.13, 0.21], [0.33, 0.20], [0.36, 0.05], [0.27, -0.06], [0.14, -0.11], [0.0, -0.05]])
    W, B = [], []
    for s in (1, -1):
        wrist = np.array([0.15, 0.17])
        q, uv, T, o = [], [], [], 0
        for i in range(1, len(tips) - 1):
            for u in range(9):
                for v in range(9):
                    f, g = u / 8, v / 8
                    e = tips[i] * (1 - f) + tips[i + 1] * f
                    e = e + (wrist - e) * 0.20 * np.sin(f * np.pi)
                    q.append(wrist * (1 - g) + e * g); uv.append([(i + f) / 5, g])
            T.append(grid_tris(9, 9) + o); o += 81
        q = np.array(q)
        z = lambda q: root[2] - 0.30 * q[:, 0] - 0.02 * np.sin(q[:, 0] * 12)
        to = lambda q: np.stack([s * (root[0] + q[:, 0]), root[1] + q[:, 1], z(q)], 1)
        W.append(finish("membrane", to(q), np.concatenate(T), "vinyl", 0, w="chest", sway=q[:, 0] * 0.6))
        P = []
        t = np.linspace(0, 1, 10)[:, None]
        for e in [np.zeros(2)] + list(tips[1:-1]):
            P.append(tube(to(wrist * (1 - t) + e * t), 0.0052 * (1.1 - 0.75 * t[:, 0]), 7)[:2])
        P.append(tube(to(wrist + (np.array([0.17, 0.225]) - wrist) * t), 0.005 * (1.02 - t[:, 0]), 7)[:2])
        p, tt = merge(P)
        B.append(finish("bones", p, tt, "leather", 1, w="chest", sway=np.maximum(np.abs(p[:, 0]) - 0.02, 0) * 0.6))
    a, b = join("membrane", W), join("bones", B)
    a.extras, b.extras = {"zone": 0, "wing": 1, "tri": 1}, {"zone": 1, "wing": 1, "tri": 1}
    return [a, b], {"hide": []}


def build(out, only=None):
    sizes = {}
    for name, f in G.items():
        if only and name not in only:
            continue
        ms, ex = f()
        # merge same material + zone + flags: fewer draw calls
        groups = {}
        for m in ms:
            groups.setdefault((m.material, str(sorted((k, str(v)) for k, v in m.extras.items()))), []).append(m)
        fin = []
        for g in groups.values():
            j = join(g[0].name, g) if len(g) > 1 else g[0]
            j.extras = g[0].extras
            if j.extras.get("tri"):
                j.uv = None
            fin.append(j)
        sizes[name] = write_glb(f"{out}/{name}.glb", fin, {"id": name, **ex})
    return sizes


import jewels  # noqa: E402,F401  registers eyewear and piercings
import trinkets  # noqa: E402,F401  registers accessories
import couture  # noqa: E402,F401  registers the second season
import glamour  # noqa: E402,F401  registers Glamour World's clothes and shoes
import glitz  # noqa: E402,F401  registers Glamour World's accessories
import story_one  # noqa: E402,F401  registers story collections 1 to 5
import story_two  # noqa: E402,F401  registers story collections 6 to 10
import story_three  # noqa: E402,F401  registers story collections 11 to 15
import story_four  # noqa: E402,F401  registers story collections 16 to 20
import monster  # noqa: E402,F401  registers Monster Academy: features, Fang Club, Patchwork Lab
import monster_two  # noqa: E402,F401  registers Howl Club, Web Couture, Tomb Queen, Phantom Prom
import ocean  # noqa: E402,F401  registers Ocean Kingdom: Sea Folk
import ocean_two  # noqa: E402,F401  registers Pearl Court, Sunken Treasure, Glowing Deep
import ocean_three  # noqa: E402,F401  registers Surf Club, Reef Parade, Moon Tide
import galaxy  # noqa: E402,F401  registers Galaxy World: Star Signals, Cosmic Cadet, Hologram Pop, Orbit Couture
import galaxy_two  # noqa: E402,F401  registers Meteor Rock, Aurora Royals, Little Green Friends
