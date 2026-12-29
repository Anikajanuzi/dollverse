"""The story collections' cutting room: bodies, sleeves, skirts and trimmings that the collection files
(story_*.py) combine into garments. Each part returns meshes that already carry skinning, sway and body morphs."""
import numpy as np
from scipy.ndimage import gaussian_filter1d

from couture import FRONT, on, on_front, pillow_at, rosette, shoulder_strap, tops, tuft_ring, tufts, turned_collar  # noqa: F401
from garments import (BAG_AT, HEAD_C, Last, above, arms_to, armhole, bag, below, belt, braid, cape, collar, crown_ring, cut, earrings, foot_w, garment, handle,  # noqa: F401
                      heel_post, held, jacket_open, legs_only, lift_of, lobe, necklace, no_arms, pair, pants, piece, puff, rbox, ring_points, scoop, side, sleeve,
                      sweetheart, torso)
from geom import (Shell, _from_loop, beads, bone_mix, carry, finish, gem, grid_tris, hem_ring, merge, piping, ray, ruffle, skin_near, skirt, smooth,  # noqa: F401
                  smooth_loop, sphere, tube)
from glamour import (ARM, ankle, bind, bow_at, buttons, dressed, edge_line, fringe, on_shin, open_front, over_foot, pump, sewn, shin, sleeves_of, toe_at, wide_straps)  # noqa: F401
from gltfio import Mesh, join, normals
from mhbase import J, district
from trinkets import (A, B, FACE, FWD, H, HAT_C, HOLD, NO, R, SIDE, UPR, W, band, bow, butterfly, chain, dangle, dense, facet, grip, hat_axes, heart2, loft,  # noqa: F401
                      long_loop, on_hair, pillow, put, spun, star2, strap, waist_ring, wrist)

PI2 = 2 * np.pi
wrap = lambda a: (np.asarray(a) + np.pi) % PI2 - np.pi
bump = lambda a, c, w: np.exp(-(wrap(np.asarray(a) - c) / w) ** 2)


# ---------------------------------------------------------------- necklines
def climb(front, neck=0.106, back=1.40):
    """Any front neckline that rises to the shoulder, so a sleeve can be set in."""
    return lambda x, y, z, a: np.where(z > 0.0, np.maximum(front(x, y, z, a), np.minimum(np.abs(x) - (neck - .014), 1.472 - y)), np.minimum(np.maximum(back - y, np.abs(x) - (neck - .014)), 1.472 - y))


def vee(y0, w=0.36, w0=0.008, back=1.44):
    return lambda x, y, z, a: np.where(z > 0, np.maximum(np.abs(x) - w0 - np.maximum(y - y0, 0) * w, y0 - y), back + .035 * np.minimum(np.abs(x) / .06, 1) - y)


def square(top=1.315, x=0.082, back=1.36):
    return lambda x_, y, z, a: np.maximum(np.where(z > 0, top, back) - y, np.minimum(np.abs(x_) - x, 1.472 - y))


def halter(w=0.120, dip=0.16, nar=0.27, back=1.215, y=1.474, dw=0.034):
    return lambda x, y_, z, a: np.where(z > 0.0, np.minimum(w - np.maximum(y_ - 1.28, 0) * nar - np.abs(x), y - y_ - dip * np.exp(-(x / dw) ** 2)), np.maximum(back - y_, np.minimum(y_ - 1.445, 1.468 - y_)))


def one_shoulder(top=1.318, back=0.030):
    return (lambda x, y, z, a: top + 0.95 * np.maximum(x - 0.015, 0) - back * smooth(0.02, -0.03, z) * (x < .05) - y, below(1.478),
            lambda x, y, z, a: np.where(x > 0, 0.020 - armhole(1, 0.112)(x, y, z, a), 0.0 - a))


def body(neck, waist=1.095, arms=0.0, off=0.0062, dip=0.0, fit=-0.02, relax=12, bridge=60, sleeve_at=None, loose=False, fall=True, **k):
    """The upper half of a garment. arms: how far down the arm it is cut; sleeve_at: leave a seam for puff()."""
    fs = [above(waist, dip, .05) if dip else above(waist)] + (list(neck) if isinstance(neck, tuple) else [neck])
    if sleeve_at:
        fs += [lambda *q: 0.022 - armhole(1, sleeve_at)(*q), lambda *q: 0.022 - armhole(-1, sleeve_at)(*q)]
    elif not isinstance(neck, tuple):
        fs.append(arms_to(arms))
    b = Shell(*fs, offset=off, relax=relax, bridge=bridge, **k)
    if fall:
        b.drape(fit, gravity=0.7 if loose else 0.25, frames=18 if loose else 14, bend=1.5 if loose else 2.0)
    on(b)
    return b


def neckline(b, y=1.2):
    """The loop round the neck (or along the top of a strapless bodice)."""
    ls = [l for l in b.loops() if l["p"][:, 1].mean() > y and l["arm"].mean() < 0.3 and len(l["p"]) > 20]
    return min(ls, key=lambda l: np.abs(l["p"][:, 0].mean()))


def edges(b, r, kind="satin", zone=1, y=1.2):
    return [piping("edge", l, r, kind, zone) for l in b.loops() if l["p"][:, 1].mean() > y]


# ---------------------------------------------------------------- sleeves
_UP, _LOW, _HND = J("upperArmL"), J("foreArmL"), J("handL")


def arm_at(t):
    """Point on the left arm's axis; t uses the same scale as the skin's arm coordinate (0 shoulder, 1 elbow, 2 wrist)."""
    t = np.asarray(t, float)[..., None]
    return np.where(t < 1, _UP + (_LOW - _UP) * t, _LOW + (_HND - _LOW) * (t - 1))


def hanging(t0, t1, r0, r1, kind, zone=0, folds=7, fold=0.006, sag=0.05, rows=16, n=72, power=1.4, sway=0.5, hem=None, name="sleeve", clear=0.007):
    """A bell sleeve: a cone round the arm whose lower edge falls away. hem: (radius, kind, zone) of a trim."""
    ax0 = (_LOW - _UP) / np.linalg.norm(_LOW - _UP); ang = np.linspace(0, PI2, n, endpoint=False)
    P, WW, S = [], [], []
    for s in np.linspace(0, 1, rows):
        t = t0 + (t1 - t0) * s; c = arm_at(t)
        ax = ax0 if t < .85 else ARM; up = np.array([0, 1.0, 0]) - ax * ax[1]; up /= np.linalg.norm(up); fw = np.cross(ax, up)
        dn = -np.cos(ang)
        rad = np.array([np.nanmin([ray(c, np.cos(a) * up + np.sin(a) * fw, False, False), .06]) for a in ang[::6]]); rad = np.interp(ang, ang[::6], rad, period=PI2)
        r = np.maximum(rad + clear, r0 + (r1 - r0) * s ** power) + fold * s * np.cos(folds * ang)
        q = c + np.cos(ang)[:, None] * up * r[:, None] + np.sin(ang)[:, None] * fw * r[:, None]
        q[:, 1] -= sag * s ** 2 * np.clip(dn, 0, 1); P.append(q)
        k = smooth(.8, 1.2, t); WW.append(bone_mix(n, upperArmL=1 - k, foreArmL=k)); S.append(np.full(n, s ** 1.5 * sway) * (.35 + .65 * np.clip(dn, 0, 1)))
    P = np.array(P).transpose(1, 0, 2).reshape(-1, 3); w = np.array(WW).transpose(1, 0, 2).reshape(n * rows, -1); sw = np.array(S).T.reshape(-1)
    T = grid_tris(n, rows, True); m = normals(P, T); ctr = np.repeat(P.reshape(n, rows, 3).mean(0)[None], n, 0).reshape(-1, 3)
    if (m * (P - ctr)).sum() < 0: T = T[:, ::-1]
    arm = np.tile(np.linspace(t0, t1, rows), n)
    uv = np.stack([np.repeat(ang * .06, rows), arm * .28], 1)
    m = finish(name, P, T, kind, zone, w=w, uv=uv, sway=sw, torso=False, arm=arm)
    out = [m]
    if hem:
        i = np.arange(n) * rows + rows - 1
        lp = {"p": P[i], "n": normals(P, T)[i], "w": w[i], "m": {k: v[i] for k, v in m.morphs.items() if k != "district"}, "sway": sw[i], "arm": arm[i]}
        out.append(piping("sleevehem", lp, *hem))
    return pair(out)


def bishop(vol=0.034, end=1.74, base=0.0065):
    """Offset for a shell whose sleeves are full and gathered into a cuff."""
    return lambda x, y, z, a: base + vol * smooth(0.10, 0.6, a) * (0.55 + 0.45 * smooth(0.5, 1.5, a)) * smooth(end + .02, end - .18, a)


def cuffs(t0, t1, kind, zone, off=0.0072, trim=None):
    ms = []
    for s in (1, -1):
        c = Shell(lambda x, y, z, a: a - t0, lambda x, y, z, a: t1 - a, side(s), offset=off, relax=6); ms.append(c.mesh("cuff", kind, zone))
        if trim: ms += [piping("cufftrim", l, *trim) for l in c.loops()]
    return ms


def bardot(y=1.352, width=0.075, kind="satin", zone=0, frill=True, amp=0.007, out=0.010, freq=.8, front=0.012):
    """A band worn off both shoulders: frilled, or as folded cloth."""
    p, n = ring_points(lambda a: y - front * np.cos(a), 160, off=out, torso_only=False)
    p = gaussian_filter1d(p, 3, axis=0, mode="wrap")
    lp = {"p": p, "n": n, "w": skin_near(p, k=30, soft=.05), "m": {k: v for k, v in carry(p, k=30, soft=.05).items() if k != "district"}, "sway": np.zeros(160), "arm": np.full(160, -.25)}
    if frill:
        return [piping("bardotband", lp, .0045, kind, zone), ruffle("bardot", lp, width, kind=kind, zone=zone, flare=.22, amp=amp, freq=freq)], lp
    ms = []
    for q, (d, e, r) in enumerate(((.012, .002, .015), (-.010, .006, .017), (-.033, .003, .015))):
        l2 = {**lp, "p": p + [0, d - .004 * np.cos(q), 0] + n * e}
        a = np.linspace(0, PI2, 160, endpoint=False); rr = r * (1 + .09 * np.sin(a * 6 + q * 2) + .05 * np.sin(a * 13 + q))
        pp, T, _ = tube(l2["p"], rr, 12, closed=True, flat=.45, up=n); ms.append(_from_loop("fold", l2, pp, T, np.repeat(np.arange(160), 12), kind, zone))
    return ms, lp


class _NeckOnly:
    """A shell that only admits to its neckline, for collars on closed bodices."""

    def __init__(self, b): self.p, self.T, self._l = b.p, b.T, [self.front_first(neckline(b))]

    @staticmethod
    def front_first(l):
        k = int(np.argmin(np.abs(l["p"][:, 0]) + (l["p"][:, 2] < 0))); r = lambda v: np.roll(v, -k, 0)
        return {q: ({m: r(w) for m, w in v.items()} if q == "m" else r(v)) for q, v in l.items()}

    def loops(self): return self._l


def peter_pan(b, kind="cotton", zone=1, w=0.034, y=1.36, trim=None):
    """A flat round collar."""
    p, t, ids, e, lp = turned_collar(_NeckOnly(b), y, .008, w, .004)
    ms = [Mesh("collar", p, t, lp["w"][ids], material=kind, attrs={"sway": np.zeros(len(p)), "cov": np.stack([p[:, 1], lp["arm"][ids]], 1)}, morphs={"district": district(p), **{k: v[ids] for k, v in lp["m"].items()}}, extras={"zone": zone, "tri": 1})]
    if trim: ms.append(finish("collartrim", *tube(e + [0, .0015, .001], trim[0], 6)[:2], trim[1], trim[2]))
    return ms


def lapels(b, kind, zone=0, y=1.36, stand=.018, fall=.044, point=.03):
    p, t, ids, e, lp = turned_collar(b, y, stand, fall, point)
    return [Mesh("collar", p, t, lp["w"][ids], material=kind, attrs={"sway": np.zeros(len(p)), "cov": np.stack([p[:, 1], lp["arm"][ids]], 1)}, morphs={"district": district(p), **{k: v[ids] for k, v in lp["m"].items()}}, extras={"zone": zone, "tri": 1})], e


# ---------------------------------------------------------------- working on a skirt
class Cloth:
    """A skirt's surface as a map: (angle in degrees, 0 front, 90 her left; v from 0 waist to 1 hem)."""

    def __init__(self, sk):
        self.sk = sk; self.n, self.r = sk.grid
        self.G = sk.p.reshape(self.n, self.r, 3); self.N = sk.n.reshape(self.n, self.r, 3)

    def ij(self, deg, v):
        return (np.asarray(deg, float) % 360) / 360 * (self.n - 1), np.clip(np.asarray(v, float), 0, 1) * (self.r - 1)

    def at(self, deg, v):
        i, j = self.ij(deg, v); a, b = np.floor(i).astype(int), np.minimum(np.floor(j).astype(int), self.r - 2)
        f, g = (i - a)[..., None], (j - b)[..., None]; a2 = (a + 1) % (self.n - 1); a = a % (self.n - 1)
        L = lambda A_: (A_[a, b] * (1 - f) + A_[a2, b] * f) * (1 - g) + (A_[a, b + 1] * (1 - f) + A_[a2, b + 1] * f) * g
        m = L(self.N); k = a * self.r + np.round(j).astype(int)
        return L(self.G), m / np.linalg.norm(m, axis=-1, keepdims=True), k

    def tie(self, name, parts, at, kind, zone):
        p, t = merge(parts); k = np.concatenate([np.full(len(q[0]), i) if np.isscalar(i) or np.ndim(i) == 0 else i for q, i in zip(parts, at)])
        s = self.sk
        return finish(name, p, t, kind, zone, w=s.w[k], sway=s.attrs["sway"][k], morphs={a: m[k] for a, m in s.morphs.items()})

    def lines(self, name, paths, r, kind, zone, out=0.002, flat=None):
        """Embroidery and seams: each path is (degrees[], v[])."""
        P, A_ = [], []
        for d, v in paths:
            p, m, k = self.at(d, v); sides = 5 if r < .003 else 7
            P.append(tube(p + m * out, r, sides, **({} if flat is None else {"flat": flat, "up": m}))[:2]); A_.append(np.repeat(k, sides))
        return self.tie(name, P, A_, kind, zone)

    def sew(self, name, spots, build, kind, zone, out=0.003):
        """Ornaments: build(centre, normal, index) at each (degrees, v)."""
        P, A_ = [], []
        for q, (d, v) in enumerate(spots):
            p, m, k = self.at(d, v)
            for g in build(p + m * out, m, q):
                P.append(g); A_.append(int(k))
        return self.tie(name, P, A_, kind, zone)


def scatter(count, v0, v1, seed=0, lean=1.0, gap=None):
    """Evenly spread spots; lean > 1 gathers them at the hem."""
    k = np.arange(count) + .5
    return [((i * 222.492 + seed * 37) % 360, v0 + (v1 - v0) * (i / count) ** (1 / lean)) for i in k]


def bloom(r, n=5, cup=0.25, wide=0.62, seed=0):
    """An open flower in its local frame."""
    P = []
    for k in np.arange(n) * PI2 / n + seed:
        s = np.linspace(0, 1, 6); q = np.stack([np.cos(k) * r * s, np.sin(k) * r * s, r * cup * np.sin(s * 2.0) - r * .05 * s], 1)
        P.append(tube(q, r * wide * np.sin(np.pi * np.clip(.10 + .82 * s ** .8, 0, 1)) ** .7, 6, flat=.18, up=np.tile([0, 0, 1.0], (6, 1)))[:2])
    return P


def leaf(L, w=0.32, bend=0.2):
    s = np.linspace(0, 1, 6)
    return tube(np.stack([L * s, 0 * s, L * bend * np.sin(s * np.pi)], 1), L * w * np.sin(np.pi * np.clip(.06 + .92 * s, 0, 1)) ** .8, 5, flat=.16, up=np.tile([0, 0, 1.0], (6, 1)))[:2]


def turn(parts, a):
    c, s = np.cos(a), np.sin(a); M = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
    return [(p @ M, t) for p, t in parts]


blooms = lambda r, n=5, cup=.25: lambda c, m, q: put(bloom(r * (.8 + .4 * ((q * .618) % 1)), n, cup, seed=q * 1.3), c, m)
eyes = lambda r: lambda c, m, q: put([sphere((0, 0, r * .30), r * .26, 8, 6, (1, 1, .7))], c, m)
leaves = lambda L: lambda c, m, q: put(turn([leaf(L)], q * 2.4) + turn([leaf(L * .8)], q * 2.4 + 2.6), c, m)
roses = lambda r: lambda c, m, q: rosette(c + m * r * .12, r * (.8 + .4 * ((q * .618) % 1)), m, 9, q)
stones = lambda r, n=8: lambda c, m, q: [gem(c, r * (.7 + .6 * ((q * .618) % 1)), n, .6, m)]
stars = lambda r: lambda c, m, q: put([facet(star2(r * (.7 + .6 * ((q * .618) % 1))), r * .3)], c, m, roll=q)


def vine(d0, d1, v, amp=0.03, waves=3, n=80):
    u = np.linspace(0, 1, n); return d0 + (d1 - d0) * u, v + amp * np.sin(u * waves * PI2)


def embroidered(c, v=0.88, amp=0.035, waves=9, r=0.0019, kind="gold", zone=2, leafkind="satin", leafzone=1, bloomkind="satin", bloomzone=1, size=0.016):
    """A wandering vine worked all the way round near the hem, with leaves and small flowers."""
    d, w = vine(0, 360, v, amp, waves, 60 * waves // 2)
    u = np.linspace(0, 1, waves * 4, endpoint=False); s = v + amp * np.sin(u * waves * PI2)
    return [c.lines("vine", [(d, w), (d + 180 / waves, 2 * v - w)], r, kind, zone), c.sew("vineleaves", list(zip(u * 360 + 6, s)), leaves(size * .9), leafkind, leafzone),
            c.sew("vineblooms", list(zip(u[::2] * 360, s[::2])), blooms(size), bloomkind, bloomzone), c.sew("vineeyes", list(zip(u[::2] * 360, s[::2])), eyes(size), "gem", zone)]


def swags(n, depth, r=0.0, up=1.6):
    """lift() for an overskirt caught up at n points."""
    return lambda a, t: depth * t * np.abs(np.cos(a * n / 2)) ** up


def pleats(name, kind, y0, y1, flare, zone=0, count=24, depth=0.012, rows=14, clear=0.009, legs=0.7, sway=0.45, power=.9, extras=None, sharp=.8):
    """Knife pleats: a saw-tooth section, pressed flat at the waist."""
    n = count * 10
    sk = skirt(name, kind, y0, y1, flare, zone, rows=rows, n=n, folds=1, fold=0.0, clear=clear, legs=legs, sway=sway, power=power, extras=extras)
    G = sk.p.reshape(n + 1, rows, 3); a = np.linspace(0, PI2, n + 1); f = (a / PI2 * count) % 1; t = np.linspace(0, 1, rows)
    saw = np.where(f < sharp, f / sharp, (1 - f) / (1 - sharp)); d = depth * saw[:, None] * (.25 + .75 * smooth(0, .4, t))[None]
    G[..., 0] += np.sin(a)[:, None] * d; G[..., 2] += np.cos(a)[:, None] * d
    sk.p = G.reshape(-1, 3); weld(sk); return sk


def weld(sk):
    """Normals again after a skirt has been reshaped, seam included."""
    n, r = sk.grid; N = normals(sk.p, sk.t).reshape(n, r, 3); N[0] = N[-1] = N[0] + N[-1]
    sk.n = (N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)).reshape(-1, 3)
    return sk


def reshape(sk, f):
    """f(angle, height, radius) -> new (height, radius) factors, for mermaid, bubble and peg shapes."""
    G = sk.p; a = np.arctan2(G[:, 0], G[:, 2]); y, k = f(a, G[:, 1].copy()); G[:, 0] *= k; G[:, 2] *= k; G[:, 1] = y
    return weld(sk)


def tiers(kind, spec, zone=0, seed=0, **k):
    """Overlapping flounces, longest underneath: spec = [(top, bottom, flare, folds, fold, zone), ...]"""
    return [skirt(f"tier{i}", kind, a, b, f, folds=fo, fold=fd, zone=z, seed=seed + i, clear=.008 + .0035 * (len(spec) - 1 - i), **{"rows": 16, "n": 168, "power": .8, "legs": .45, "sway": .8, **k}) for i, (a, b, f, fo, fd, z) in enumerate(spec)]


def train(length=0.30, w=.7):
    """lift() that lets the back of a floor-length hem run on behind."""
    return None


def fronts(xs, ys, build, kind, zone, name="trim", out=0.010):
    """Ornaments down the front of whatever is being sewn on."""
    P = []
    for q, (x, y) in enumerate(zip(np.broadcast_to(xs, np.shape(ys)), ys)): P += put(build(q), on_front(x, y, out), (x * 4, .05, 1))
    return sewn(name, P, kind, zone)


def seam(pts, r=0.0022, kind="satin", zone=1, out=0.009, name="seam", smoothing=1.2, **k):
    q = np.array([on_front(x, y, out) for x, y in pts]); q = q[np.isfinite(q).all(1)]; q = gaussian_filter1d(q, smoothing, axis=0, mode="nearest")
    return sewn(name, [tube(q, r, 6, **k)[:2]], kind, zone)


def lacing(y0, y1, n, w=0.018, kind="satin", zone=2, out=0.0095, knot=True):
    P = []; h = (y0 - y1) / n
    for i in range(n):
        for s in (1, -1): P.append(tube(np.linspace(on_front(s * w, y0 - h * i, out), on_front(-s * w, y0 - h * (i + 1), out), 6) + np.outer(np.sin(np.linspace(0, np.pi, 6)), [0, 0, .002]), .0016, 5)[:2]); P.append(sphere(on_front(s * w, y0 - h * i, out), .0027, 7, 5))
    ms = [sewn("lacing", P, kind, zone)]
    if knot: ms.append(bow_at("lacebow", 0, y0 + .004, .026, .012, .045, zone, kind, .012))
    return ms


# ---------------------------------------------------------------- shoes
def flat(kind="satin", zone=0, open_=0.0, point=0.004, sole=("leather", 1), off=.0030):
    L = Last(off=off, point=point); f = lambda p: 0.050 - p[:, 1] - 0.052 * smooth(.03, .09, p @ L.d) + .085 * smooth(.112 + open_, .140 + open_, p @ L.d)
    p, t = cut(L.points(), L.tris(), f)
    return L, [piece("shoe", p, t, kind, zone), piece("sole", *L.sole(lambda u: .003, wide=-.002), *sole)], {"heel": 0, "lift": .003, "hide": []}


def boot(kind="leather", zone=0, top=0.30, th=0.28, T=0.008, heel=(0.024, 0.019), sole=("leather", 1), point=0.008, flarey=0.004, off=0.0075, square=True, cuff=None):
    on(); L = Last(off=0.0050, top=0.12, point=point)
    sh = Shell(below(top), above(0.060), side(1), legs_only, offset=lambda x, y, z, a: off + flarey * smooth(top - .15, top, y), relax=18, bridge=16)
    ms = [piece("foot", L.points(), L.tris(), kind, zone), sh.mesh("shaft", kind, zone)]
    rim = max(sh.loops(), key=lambda l: l["p"][:, 1].mean())
    if cuff: ms.append(piping("top", rim, *cuff))
    ms.append(piece("sole", *L.sole(lambda u: .005 + (T - .005) * smooth(.45, .6, u), wide=.002), *sole))
    if th:
        h = heel_post(th, T, *heel, L, square=square); ms.append(piece("heel", *h, *sole, w=bone_mix(len(h[0]), footL=1)))
    return L, ms, {"heel": th, "lift": lift_of(th, T), "hide": [torso(-1, top - .022)]}, rim


def on_toe(L, parts, s=0.114, y=0.058):
    return merge(put(parts, toe_at(L, s, y), L.d * .55 + [0, .83, 0], up=(0, .6, -.8)))


# ---------------------------------------------------------------- wings
def wings(outlines, kind="wing", zone=0, vein=("gold", 1, .0026), spots=None, root=(0.018, 1.285), back=0.38, scale=.92, veins=8, beat=.35, rim=True):
    """Wings from drawn outlines (out, up). spots: [(wing, x, y, r)] eye-marks, with material and zone 2."""
    from scipy.interpolate import CubicSpline
    r0 = np.array([root[0], root[1], -ray(np.array([root[0], root[1], 0]), np.array([0, 0, -1.0])) - .012]); V_, E_, S_ = [], [], []
    z = lambda x, w: -.05 - back * x + .05 * np.sin(x * 9) - .012 * w + .05
    for s in (1, -1):
        for w, o in enumerate(outlines):
            o = np.asarray(o, float); c = CubicSpline(np.linspace(0, 1, len(o) + 1), np.vstack([o, o[:1]]), bc_type="periodic")(np.linspace(0, 1, 73)[:-1]); hub = o.mean(0) * .12; rr = np.linspace(0, 1, 11)
            q = hub + (c[:, None] - hub) * rr[None, :, None]; to = lambda v, lift=0: np.stack([s * (r0[0] + v[..., 0] * scale), r0[1] + v[..., 1], r0[2] + z(v[..., 0], w) + lift], -1)
            V_.append(finish("wing", to(q).reshape(-1, 3), grid_tris(72, 11, True), kind, zone, w="chest", uv=np.stack([np.repeat(np.linspace(0, 1, 72), 11), np.tile(rr, 72)], 1), sway=np.clip(q[..., 0].ravel() * 1.2, 0, 1) * beat, extras={"wing": 1}))
            P, sw = [], []
            if rim: P.append(tube(to(c), vein[2], 6, closed=True)[:2]); sw.append(np.repeat(np.clip(c[:, 0] * 1.2, 0, 1) * beat, 6))
            for k in np.linspace(6, 66, veins).astype(int):
                t = np.linspace(0, 1, 12)[:, None]; v = hub + (c[k] - hub) * t + np.array([0, .02]) * np.sin(t * np.pi); P.append(tube(to(v), vein[2] * .6 * (1.2 - t[:, 0]), 5)[:2]); sw.append(np.repeat(np.clip(v[:, 0] * 1.2, 0, 1) * beat, 5))
            E_.append(finish("veins", *merge(P), vein[0], vein[1], w="chest", sway=np.concatenate(sw), extras={"wing": 1}))
        for w, x, y, r, *k in spots or []:
            for g in (1, -1):
                p, t = facet(star2(r), .002) if k and k[0] == "star" else pillow(np.stack([r * np.cos(np.linspace(0, PI2, 20, endpoint=False)), r * 1.2 * np.sin(np.linspace(0, PI2, 20, endpoint=False))], 1), .002, 3)
                v = p[:, :2] + [x, y]; S_.append(finish("spots", np.stack([s * (r0[0] + v[:, 0] * scale), r0[1] + v[:, 1], r0[2] + z(v[:, 0], w) + g * (.0022 + np.abs(p[:, 2]))], 1), t, "gem", 2, w="chest", sway=np.clip(v[:, 0] * 1.2, 0, 1) * beat, extras={"wing": 1}))
    out = []
    for n_, L_, e in (("wings", V_, {"zone": zone, "wing": 1}), ("veins", E_, {"zone": vein[1], "wing": 1, "tri": 1}), ("spots", S_, {"zone": 2, "wing": 1, "tri": 1})):
        if L_: m = join(n_, L_); m.extras = e; out.append(m)
    return out, {"hide": []}


# ---------------------------------------------------------------- small things
def ring_of(parts_at, n, r, z=0.0, start=0.0):
    return [g for i, a in enumerate(np.arange(n) * PI2 / n + start) for g in parts_at(np.array([np.cos(a) * r, np.sin(a) * r, z]), a, i)]


shift = lambda parts, d: [(p + np.asarray(d), t) for p, t in parts]
circle = lambda r, n=40, z=0.0: np.stack([r * np.cos(np.linspace(0, PI2, n, endpoint=False)), r * np.sin(np.linspace(0, PI2, n, endpoint=False)), np.full(n, z)], 1)
hoop = lambda r, w, z=0.0, n=40: tube(circle(r, n, z), w, 6, closed=True)[:2]


def pendant(drop=.10, half=.058, wire=.0009, step=.0052, kind="gold", zone=0):
    p, n = long_loop(drop, half, .0050, 160)
    return [finish("chain", *merge(chain(p, n, wire, step)), kind, zone)], p[0] + [0, 0, .004]


def ear(parts, at=(0.004, 0.001, 0.004), z=(.75, 0, .66)):
    """parts: [(name, local parts, kind, zone)] hung from the lobe, facing out and forward."""
    l = lobe() + np.asarray(at); return earrings([(n, *merge(put(p, l, z)), k, o) for n, p, k, o in parts])


# ---------------------------------------------------------------- more small things
def jumper(kind="knit", neck=None, waist=1.06, arms=1.84, off=.0085, zone=0, rib=(.0052, 1), hide=(1.10, 1.36), vol=None, **k):
    """A knitted top with ribbed edges."""
    b = body(neck or scoop(.084, .046, .024), waist, arms, off if vol is None else (lambda x, y, z, a: off + vol * smooth(.2, 1.3, a)), loose=True, fit=.05, bridge=50, **k)
    ms = [b.mesh("knit", kind, zone)] + ([piping("rib", l, rib[0], kind, rib[1]) for l in b.loops()] if rib else [])
    return b, ms, {"hide": [torso(*hide), sleeve(0.0 if arms > .3 else -.1, arms - .07)]}


def jacket(kind, zone=0, waist=1.06, arms=1.7, gap=(.004, .008), neck=(.074, .050, .022), off=.0145, vol=.004, thick=.005, bridge=70, fit=.02, y0=1.08, y1=1.46):
    b = Shell(above(waist), jacket_open(*gap, y0, y1), scoop(*neck), arms_to(arms), offset=lambda x, y, z, a: off + vol * smooth(0, 1.5, a), relax=18, thick=thick, bridge=bridge).drape(fit, gravity=.7, frames=16, bend=5.0, stiff=18, gap=off - .003)
    on(b)
    return b, [b.mesh("jacket", kind, zone)], {"hide": [sleeve(.05, arms - .07), {"y": [waist + .04, 1.34], "arm": [-9, .05], "back": 1 if gap[1] > .02 else 0}]}


def gloves(t0, t1=9, kind="satin", zone=0, off=.0022, trim=("satin", 1, .0025), extra=None):
    sh = Shell(lambda x, y, z, a: a - t0, *([lambda x, y, z, a: t1 - a] if t1 < 9 else []), offset=off, relax=2, thick=.0015)
    return sh, [sh.mesh("gloves", kind, zone)] + [piping("edge", l, trim[2], trim[0], trim[1]) for l in sh.loops() if len(l["p"]) > 12], {"hide": [sleeve(t0 + .08, t1 - .06 if t1 < 9 else 9)]}


def on_arm(t, ang, out=.004):
    """Point on the left arm's skin; ang 0 is the top of the arm, 90 the front."""
    c = arm_at(t); ax = (_LOW - _UP) if t < 1 else (_HND - _LOW); ax = ax / np.linalg.norm(ax); up = np.array([0, 1.0, 0]) - ax * ax[1]; up /= np.linalg.norm(up); fw = np.cross(ax, up)
    d = np.cos(np.radians(ang)) * up + np.sin(np.radians(ang)) * fw * (1 if fw[2] > 0 else -1)
    return c + d * (np.nan_to_num(ray(c, d, False, False), nan=.03) + out), d


def socks(top, kind="knit", zone=0, band=("knit", 1, .004), stripes=(), off=.0028):
    sh = Shell(below(top), legs_only, offset=off, relax=3, thick=.002)
    ms = [sh.mesh("socks", kind, zone)] + ([piping("band", l, band[2], band[0], band[1]) for l in sh.loops() if len(l["p"]) > 14] if band else [])
    for y0, y1 in stripes: ms.append(Shell(below(y1), above(y0), legs_only, offset=off + .0012, relax=3, thick=.001).mesh("stripe", kind, 1))
    return sh, ms, {"hide": [torso(-1, top - .03)]}


def crown_of(height, base=(.80, .021), n=96, arc=None, kind="gold", zone=0, wire=.0030, tilt=.12, bars=0, lean=.25):
    """A metal band with a drawn silhouette: height(angle) in metres. Returns parts and a frame for setting stones."""
    a, p = crown_ring(base[0], n, base[1], *((-arc, arc) if arc else ()), tilt=tilt); ax = np.array([0, .97, .06]) if arc else np.array([0, .97, -.08])
    out = p - (HEAD_C + [0, .02, 0]); out[:, 1] = 0; out /= np.linalg.norm(out, axis=1, keepdims=True); h = height(wrap(a)); top = p + ax * h[:, None] + out * (h * lean)[:, None]; c = not arc
    P = [tube(p, wire, 8, closed=c)[:2], tube(top, wire * .72, 7, closed=c)[:2]]
    if bars: P += [tube(np.linspace(p[i], top[i], 5), wire * .45, 5)[:2] for i in range(0, n, bars) if h[i] > .008]
    return P, a, p, top, out, ax


def brimmed(crown, brim, tilt=(0, -.10), kind="wool", zone=0, wave=None, hat=1.714, c=None, f=None, sq=(1.0, 1.10)):
    """Crown and brim profiles as (radius, height) keys. Returns meshes, the axes, and both surfaces for trimming."""
    M = hat_axes(tilt); c = HAT_C if c is None else c; k = dense(crown, 26); k[0, 0] = .0005; cr, t1, g0 = spun(c, M, k[:, 0], k[:, 1], f=f, sq=sq); b = dense(brim, 20); br, t2, g = spun(c, M, b[:, 0], b[:, 1], n=120, f=wave, sq=sq)
    return [H("crown", [(cr, t1), (br, t2)], kind, zone)], g0, g, c, {"hide": [], "hat": hat}


def hatband(g0, c, rows, kind="satin", zone=1, r=.0085):
    return H("ribbon", [tube(g0[:, j] + (g0[:, j] - c) * .012, r, 8, closed=True, flat=.3, up=(g0[:, j] - c))[:2] for j in rows], kind, zone)


def mask(top, bot, kind="velvet", w=.078, extra=None, rim=("gold", 1, .0018)):
    """A half-mask that follows the face. top/bot: outline heights about the eye line, as functions of |x|."""
    from geom import _clip
    from jewels import worn_morphs
    nx, ny = 97, 41; xs, ys = np.linspace(-w, w, nx), np.linspace(0, 1, ny)
    zf = lambda x, y: .1606 - 2.6 * np.asarray(x) ** 2 + .010 * np.exp(-(np.asarray(x) / .012) ** 2) * smooth(1.655, 1.625, y)
    X = np.repeat(xs, ny); Yt, Yb = np.repeat(1.6335 + top(np.abs(xs)), ny), np.repeat(1.6335 + bot(np.abs(xs)), ny); Y = Yb + (Yt - Yb) * np.tile(ys, nx)
    q = np.stack([X, Y, zf(X, Y)], 1); f = np.full(len(q), 1.0)
    for s in (1, -1):
        u, v = (q[:, 0] * s - .0395) / .0275, (q[:, 1] - 1.6325 - .1455 * (q[:, 0] * s - .0395)) / .0170; f = np.minimum(f, np.abs(u) ** 1.9 + np.abs(v) ** 2.2 - 1)
    p, t, _ = _clip(q, grid_tris(nx, ny), f); G = q.reshape(nx, ny, 3)
    mk = lambda n, parts, k, z: (lambda m: finish(n, m[0], m[1], k, z, w="head", morphs=worn_morphs(m[0])))(merge(parts))
    a = np.linspace(0, PI2, 60, endpoint=False); T = []
    for s in (1, -1):
        x = .0395 + .0275 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** (2 / 1.9); y = 1.6325 + .0040 * np.cos(a) + .0170 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** (2 / 2.2); T.append(tube(np.stack([s * x, y, zf(x, y)], 1), .0015, 6, closed=True)[:2])
    T.append(tube(np.concatenate([G[:, -1], G[::-1, 0]]) + [0, 0, .0004], rim[2], 6, closed=True)[:2])
    return [mk("mask", [(p, t[:, ::-1])], kind, 0), mk("trim", T, rim[0], rim[1])], mk, zf


def plume(b, L, an, curl=.03, w=.0135, back=.05, n=16):
    k = np.linspace(0, 1, n); c = np.asarray(b) + np.stack([np.cos(an) * L * k + curl * k ** 2, np.sin(an) * L * k - abs(curl) * k ** 2, -back * k ** 1.5], 1)
    return tube(c, w * np.sin(np.clip(.06 + .92 * k, 0, .98) * np.pi) ** .7, 9, flat=.16, up=np.tile([0, 0, 1.0], (n, 1)))[:2]


def in_hand(parts, r=.006, kind="rod", at=None):
    """parts: [(name, local parts, kind, zone)], local y runs up out of the hand, z faces the viewer."""
    return held([R(n, put(p, HOLD, FWD, UPR), k, z) for n, p, k, z in parts], "handR", palm(r), HOLD), grip(kind)


def boxy(size, at=(0, 0, 0), exp=.25, n=36, m=20, **k):
    return rbox(np.asarray(at, float), size, exp=exp, n=n, m=m, **k)


def slung(build, drop=.16, r=.0022, w=.040, strap_=("gold", 2), face=SIDE, dip=.018):
    """A bag on a strap. build: [(name, local parts, kind, zone)], origin at the top of the bag."""
    c = BAG_AT + [0, -drop, 0]
    return bag(BAG_AT, [B(n, put(p, c, face), k, z) for n, p, k, z in build] + [B("strap", [strap(BAG_AT, w, drop + dip, r)], *strap_)])


def disc(r, d, n=36): return pillow(circle(r, n)[:, :2], d, 4)


from holds import palm  # noqa: E402


def wide_legs(name, kind, waist, hem, off, spread=.06, start=.95, zone=0, relax=18, **k):
    """Trousers that fall wide from the hip: each leg opens around its own line from hip to ankle."""
    b = Shell(below(waist), above(hem), legs_only, offset=off, relax=relax).drape(.030, gravity=.7, frames=18, bend=3.0, stiff=18); s = np.sign(b.base[:, 0]); s[s == 0] = 1; y = b.base[:, 1]; hip, kn, an = J("upperLegL"), J("lowerLegL"), J("footL")
    ys = [an[1], kn[1], hip[1]]; ax = np.interp(y, ys, [an[0], kn[0], hip[0]]) * s; az = np.interp(y, ys, [an[2], kn[2], hip[2]]) + .012; d = np.stack([b.p[:, 0] - ax, b.p[:, 2] - az], 1); r = np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); a = np.arctan2(d[:, 0], d[:, 1])
    h = np.clip((start - y) / (start - hem), 0, 1) ** .85; R = r[:, 0] + (np.maximum(.052 + spread * h, r[:, 0]) - r[:, 0]) * smooth(0, .22, h) + .006 * h * np.cos(a * 7); lim = np.where(d[:, 0] * s < 0, np.abs(ax) - .003, 9); x = np.clip(d[:, 0] / r[:, 0] * R * s, -lim, 9) * s
    b.p[:, 0] = ax + x; b.p[:, 2] = az + d[:, 1] / r[:, 0] * R; b.sway = h * .14; return b
