"""The second season: whole outfits for both worlds, cut and draped with the same tools as the first."""
import numpy as np
from scipy.ndimage import gaussian_filter1d

from garments import (Last, above, arms_to, armhole, below, belt, braid, cape, foot_w, garment, heel_post, jacket_open, legs_only, lift_of, no_arms, pair, pants,
                      piece, puff, rbox, scoop, side, sleeve, strap_top, sweetheart, torso, cut)
from geom import Shell, beads, bone_mix, finish, gem, grid_tris, hem_ring, merge, piping, ray, ruffle, skin_near, skirt, smooth, sphere, tube
from gltfio import Mesh, normals
from mhbase import J, district
from trinkets import bow, collar, heart2, pillow, put

FRONT = np.array([0, 0, 1.0])


_cloth = []


def on(*shells):
    """Trimmings that follow are sewn on to these pieces rather than measured from the skin."""
    _cloth[:] = [(q.p, q.T if hasattr(q, "T") else q.t) for q in shells]


def on_front(x, y, out=0.0):
    z = [-9]
    for P, T in _cloth:
        t = P[T]
        a, b, c = t[:, 0], t[:, 1], t[:, 2]
        d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
        d = np.where(np.abs(d) < 1e-12, 1e-12, d)
        u = ((b[:, 1] - c[:, 1]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (y - c[:, 1])) / d
        v = ((c[:, 1] - a[:, 1]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (y - c[:, 1])) / d
        k = (u >= 0) & (v >= 0) & (u + v <= 1)
        if k.any():
            z.append((u * a[:, 2] + v * b[:, 2] + (1 - u - v) * c[:, 2])[k].max() + 0.0012 + min(out, 0.012) * 0.12)
    if max(z) > 0:
        return np.array([x, y, max(z)])
    return np.array([x, y, ray(np.array([x, y, 0]), FRONT) + out])


def turned_collar(b, ylo, stand, fall, point):
    """A folded collar that grows out of the jacket's own neckline: up, over, and down again."""
    lp = max(b.loops(), key=lambda l: len(l["p"]))
    P, N = lp["p"], len(lp["p"])
    k = P[:, 1] > ylo
    # longest run of neckline points
    best, i = [], 0
    for st in np.where(k & ~np.roll(k, 1))[0]:
        run = [st]
        while k[(run[-1] + 1) % N] and len(run) < N:
            run.append((run[-1] + 1) % N)
        best = max(best, run, key=len)
    if not best and k.all():  # a closed neckline: the collar opens at the loop's first point
        best = list(range(N))
    n = 70
    f = np.linspace(0, len(best) - 1, n)
    ids = np.array(best)[np.round(f).astype(int)]
    q = gaussian_filter1d(np.stack([np.interp(f, np.arange(len(best)), P[best][:, j]) for j in range(3)], 1), 2.0, axis=0, mode="nearest")
    o = q - [0, 0, -0.015]; o[:, 1] = 0; o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9)
    o = gaussian_filter1d(o, 3, axis=0, mode="nearest"); o /= np.linalg.norm(o, axis=1, keepdims=True)
    u = np.abs(np.linspace(-1, 1, n))[:, None]
    st_, fl = stand * (1 - 0.6 * u ** 3), fall + point * smooth(0.72, 1.0, u)
    up = np.array([0, 1.0, 0])
    rows = [q, q + up * st_ - o * 0.002, q + up * (st_ + 0.003) + o * 0.006, q + up * (st_ - fl * 0.35) + o * (0.012 + fl * 0.45), q + up * (st_ - fl * 0.95) + o * (0.012 + fl * 0.72)]
    # lie on the jacket, never in it
    from scipy.spatial import cKDTree
    from gltfio import normals as nm
    tr, bn = cKDTree(b.p), nm(b.p, b.T)
    for j in (3, 4):
        for _ in range(3):
            d, i = tr.query(rows[j])
            h = ((rows[j] - b.p[i]) * bn[i]).sum(1)
            rows[j] = rows[j] + bn[i] * np.maximum(0.006 - h, 0)[:, None]
        rows[j] = gaussian_filter1d(rows[j], 1.2, axis=0, mode="nearest")
    p = np.stack(rows, 1).reshape(-1, 3)
    inner = p - np.tile([[0, 0, 0]], (len(p), 1))
    t = grid_tris(n, 5)
    m = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); c = p[t].mean(1) * [1, 0, 1]
    if (m * c).sum() < 0:
        t = t[:, ::-1]
    e = rows[4]
    return inner, t, np.repeat(ids, 5), e, lp


def shoulder_strap(s, x=0.080, lo=-14, hi=228, r=0.0024, out=0.004):
    """A thin strap laid over the shoulder, front neckline to back."""
    q = []
    for a in np.radians(np.linspace(lo, hi, 40)):
        o = np.array([s * x, 1.36, 0.0])
        d = np.array([0, np.sin(a), np.cos(a)])
        q.append(o + d * (ray(o, d, True, far=False) + out))
    return tube(gaussian_filter1d(np.array(q), 1.5, axis=0, mode="nearest"), r, 7, flat=0.6)[:2]


def tufts(sh, count, length=0.032, width=0.006, seed=2, stand=0.75, zone=0, name="fur", where=None):
    """Soft fur: tapered tufts growing out of a cloth shell."""
    rng = np.random.default_rng(seed)
    n = normals(sh.p, sh.T)
    a = np.linalg.norm(np.cross(sh.p[sh.T[:, 1]] - sh.p[sh.T[:, 0]], sh.p[sh.T[:, 2]] - sh.p[sh.T[:, 0]]), axis=1)
    if where is not None:
        a = a * where(sh.p[sh.T].mean(1))
    f = rng.choice(len(a), count, p=a / a.sum())
    P, T, idx, NN = [], [], [], []
    for k, tri in enumerate(sh.T[f]):
        b = rng.dirichlet((1, 1, 1))
        i = tri[np.argmax(b)]
        c0, m = b @ sh.p[tri], n[i]
        d = m * stand + np.array([0, -0.75, 0]) + rng.normal(0, 0.28, 3); d /= np.linalg.norm(d)
        x = np.cross(d, m); x /= np.linalg.norm(x) + 1e-9
        L, w = length * rng.uniform(0.75, 1.25), width * rng.uniform(0.8, 1.2)
        s = np.array([0, 0.35, 0.7, 1.0])
        c = c0 + d * (s * L)[:, None] + np.array([0, -1.0, 0]) * (0.25 * L * s ** 2)[:, None]
        ww = (w * np.array([0.8, 1, 0.7, 0.04]))[:, None]
        P.append(np.stack([c - x * ww, c + m * 0.002, c + x * ww], 1).reshape(-1, 3)); T.append(grid_tris(4, 3) + 12 * k); idx += [i] * 12
        NN.append(np.repeat(m * 0.8 + x * np.array([[-0.5], [0], [0.5]]), 1, 0)[np.tile([0, 1, 2], 4)])
    P, NN = np.concatenate(P), np.concatenate(NN); NN /= np.linalg.norm(NN, axis=1, keepdims=True)
    return Mesh(name, P, np.concatenate(T), sh.w[idx], n=NN, material="feather", attrs={"sway": np.full(len(P), 0.10) + sh.sway[idx], "cov": np.stack([P[:, 1], sh.arm[idx]], 1)},
                morphs={"district": district(P), **{k: v[idx] for k, v in sh.m.items()}}, extras={"zone": zone, "tri": 1})


def tuft_ring(lp, count, length, width, zone=1, seed=3, r=0.012, name="fur"):
    """A rolled fur edge along a hem."""
    rng = np.random.default_rng(seed)
    N = len(lp["p"])
    P, T, idx, NN = [], [], [], []
    tg = np.roll(lp["p"], -1, 0) - np.roll(lp["p"], 1, 0); tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-9)
    count = int(count * 1.7)
    for k in range(count):
        i = int(k / count * N) % N
        th = rng.uniform(-2.3, 2.3)
        u = np.cross(tg[i], lp["n"][i])
        o = lp["n"][i] * np.cos(th) + u * np.sin(th)
        c0 = lp["p"][i] + tg[i] * rng.uniform(-0.006, 0.006) + o * r * 0.8
        d = o + np.array([0, -0.35, 0]) + tg[i] * rng.normal(0, 0.35); d /= np.linalg.norm(d)
        x = np.cross(d, o + tg[i] * 0.2); x /= np.linalg.norm(x) + 1e-9
        L = length * rng.uniform(0.6, 0.95)
        s = np.array([0, 0.35, 0.7, 1.0])
        c = c0 + d * (s * L)[:, None]
        ww = (width * np.array([0.9, 1, 0.7, 0.04]))[:, None]
        P.append(np.stack([c - x * ww, c + o * 0.002, c + x * ww], 1).reshape(-1, 3)); T.append(grid_tris(4, 3) + 12 * k); idx += [i] * 12
        NN.append((o * 0.8 + x * np.array([[-0.5], [0], [0.5]]))[np.tile([0, 1, 2], 4)])
    P, NN = np.concatenate(P), np.concatenate(NN); NN /= np.linalg.norm(NN, axis=1, keepdims=True)
    core = piping("furcore", lp, r, "velvet", zone)
    return [core, Mesh(name, P, np.concatenate(T), lp["w"][idx], n=NN, material="feather", attrs={"sway": lp["sway"][idx], "cov": np.stack([P[:, 1], lp["arm"][idx]], 1)},
                       morphs={"district": district(P), **{k: v[idx] for k, v in lp["m"].items()}}, extras={"zone": zone, "tri": 1})]


def rosette(c, r, z=(0, 0, 1.0), n=9, seed=0):
    """A ribbon rose seen along z."""
    z = np.asarray(z, float); z /= np.linalg.norm(z)
    x = np.cross([0, 1.0, 0.05], z); x /= np.linalg.norm(x); y = np.cross(z, x)
    out = []
    for q in range(n):
        a, rr = q * 2.4 + seed, r * (0.12 + 0.72 * (q / n) ** 0.7)
        p, t = sphere(np.zeros(3), 1, 9, 6)
        ra, tn = np.cos(a) * x + np.sin(a) * y, -np.sin(a) * x + np.cos(a) * y
        c1 = np.asarray(c) + ra * rr * 0.6 + z * r * 0.42 * (1 - q / n)
        out.append((c1 + p[:, :1] * tn * r * 0.52 + p[:, 1:2] * (ra * 0.55 + z * 0.75) * r * 0.42 + p[:, 2:] * (z * 0.4 - ra) * r * 0.10, t))
    return out


def tops(sh, y):
    lp = [l for l in sh.loops() if l["p"][:, 1].mean() > y]
    return [l for l in lp if l["arm"].mean() < 0] or lp


# ================================================================ ENCHANTED: ROSE GARDEN
@garment("rosebud-dress")
def _():
    on()
    b = Shell(above(1.115, 0.03), lambda x, y, z, a: np.where(z > 0, 1.325 + 0.02 * np.cos(x * 24) - y, 1.40 - y), lambda *q: 0.022 - armhole(1, 0.104)(*q), lambda *q: 0.022 - armhole(-1, 0.104)(*q),
              offset=0.0065, relax=12, bridge=60).drape(-0.02, gravity=0.2, frames=14, bend=2.0)
    under = skirt("petticoat", "tulle", 1.12, 0.49, 0.245, folds=17, fold=0.022, power=0.72, legs=0.5, rows=20, n=144, zone=1, clear=0.007, seed=3, sway=0.8, drape={"bend": 0.3, "extra": 0.05})
    sk = skirt("skirt", "cotton", 1.13, 0.535, 0.235, folds=12, fold=0.026, power=0.70, legs=0.5, rows=26, n=168, zone=0, clear=0.013, sway=0.8, drape={"over": under, "bend": 0.7, "extra": 0.05})
    ms = [b.mesh("bodice", "cotton", 0), under, sk, ruffle("hemlace", hem_ring(sk), 0.022, kind="lace", zone=1, flare=0.35), ruffle("underlace", hem_ring(under), 0.020, kind="lace", zone=1, flare=0.3)]
    lp = min(tops(b, 1.27), key=lambda l: abs(l["p"][:, 0]).mean())
    ms += [ruffle("neck", lp, 0.013, down=(0, 1, 0), kind="lace", zone=1, flare=0.15, amp=0.0018, freq=1.2), piping("necktrim", lp, 0.0024, "satin", 2)]
    ms += puff(-0.2, 0.34, 0.040, "cotton", 0, trim="satin", neck=0.104, base=0.0085)
    ring = hem_ring(sk, 1)
    ms.append(piping("sash", ring, 0.0085, "satin", 2))
    on(b, sk)
    P = []
    for x, y, r in ((-0.028, 1.128, 0.019), (0.010, 1.120, 0.024), (0.050, 1.130, 0.017)):
        P += rosette(on_front(x, y) + [0, 0, 0.008], r, (x * 4, 0.1, 1), seed=x * 40)
    for y in (1.285, 1.245, 1.205):
        P += rosette(on_front(0, y) + [0, 0, 0.002], 0.0075, seed=y * 9, n=7)
    ms.append(finish("roses", *merge(P), "satin", 2))
    return ms, {"arms": 20, "hide": [torso(0.80, 1.27)]}


@garment("lace-blouse")
def _():
    on()
    vol = lambda x, y, z, a: 0.0065 + 0.036 * smooth(0.10, 0.45, a) * (0.62 + 0.38 * np.sin(np.pi * np.clip((a - 0.2) / 1.5, 0, 1))) * smooth(1.76, 1.55, a)
    b = Shell(above(1.075), below(1.488), arms_to(1.74), offset=vol, relax=10, bridge=30).drape(0.07, gravity=0.8, frames=22, bend=1.5)
    on(b)
    ms = [b.mesh("blouse", "cotton", 0)]
    n = min(tops(b, 1.38), key=lambda l: abs(l["p"][:, 0]).mean())
    ms += [ruffle("collar", n, 0.024, down=(0, 1, 0), kind="lace", zone=1, flare=0.45, amp=0.004, freq=1.1)]
    s = np.linspace(0, 1, 40)
    for w, sg in ((0.034, 1), (0.034, -1)):  # jabot falling down the front
        q = np.array([on_front(sg * (0.010 + 0.004 * np.sin(k * 30)), 1.462 - 0.235 * k, 0.03) for k in s])
        out = np.array([on_front(sg * (0.010 + w * (0.55 + 0.45 * np.sin(np.pi * k))), 1.456 - 0.242 * k) + [0, 0, 0.007 + 0.006 * np.sin(k * 34)] for k in s])
        mid = (q + out) / 2 + np.stack([0 * s, 0 * s, 0.006 + 0.004 * np.cos(s * 34)], 1)
        p = np.stack([q, mid, out], 1).reshape(-1, 3)
        t = grid_tris(40, 3)
        ms.append(finish("jabot", p, t if sg > 0 else t[:, ::-1], "lace", 1, uv=np.stack([np.repeat(s * 0.22, 3), np.tile([0, 0.017, 0.034], 40)], 1)))
    ms.append(finish("brooch", *merge([gem(on_front(0, 1.460) + [0, 0, 0.004], 0.0105, 8, 0.5)]), "gem", 2))
    ms.append(finish("buttons", *merge([sphere(on_front(0, 1.41 - 0.036 * i, 0.0145), 0.0042, 10, 7, (1, 1, 0.6)) for i in range(6)]), "pearl", 2))
    from geom import relax_open  # noqa: F401
    for sg in (1, -1):
        cf = Shell(lambda x, y, z, a: a - 1.70, lambda x, y, z, a: 1.90 - a, side(sg), offset=0.0065, relax=6)
        ms.append(cf.mesh("cuff", "satin", 1))
        ms.append(ruffle("frill", min(cf.loops(), key=lambda l: -l["arm"].mean()), 0.022, down=lambda b_, n_: np.tile((J("handL" if sg > 0 else "handR") - J("foreArmL" if sg > 0 else "foreArmR")) / 0.21, (len(b_), 1)), kind="lace", zone=1, flare=0.45))
    return ms, {"hide": [torso(1.10, 1.45), sleeve(0.05, 1.86)]}


@garment("tiered-skirt")
def _():
    on()
    sk = skirt("skirt", "cotton", 1.09, 0.33, 0.20, folds=11, fold=0.020, power=0.85, rows=30, n=168, zone=0, clear=0.009, legs=0.5, drape={"bend": 0.8})
    ms = [sk, piping("waist", hem_ring(sk, 0), 0.0095, "satin", 2)]
    for j, z in ((9, 1), (19, 0), (29, 1)):
        r = hem_ring(sk, j)
        ms.append(ruffle(f"tier{j}", r, 0.115, kind="cotton", zone=z, flare=0.30, amp=0.012, freq=0.55))
        ms.append(ruffle(f"lace{j}", r, 0.018, kind="lace", zone=2, flare=0.6, amp=0.003, out=0.004))
    on(sk)
    P = put(bow(0.052, 0.024, 0.09), on_front(0, 1.080) + [0, 0, 0.012], (0, 0, 1))
    ms.append(finish("bow", *merge(P), "satin", 2))
    return ms, {"arms": 18, "hide": [torso(0.42, 1.05)]}


@garment("rose-flats")
def _():
    on()
    L = Last(off=0.0030, point=0.002)
    f = lambda p: np.where((p @ L.d) > 0.112, 1, 0.042 - p[:, 1] + 0.22 * np.maximum(p @ L.d - 0.080, 0))
    p, t = cut(L.points(), L.tris(), f)
    ms = [piece("shoe", p, t, "satin", 0), piece("sole", *L.sole(lambda u: 0.006 + 0.008 * smooth(0.32, 0.24, u), wide=0.0), "leather", 1)]
    c = L.d * 0.122 + L.x * L.C[24, 0]; c[1] = 0.055
    ms.append(piece("rose", *merge(rosette(c, 0.017, L.d * 0.5 + [0, 0.86, 0], 11)), "satin", 1))
    lf = []
    for s in (1, -1):
        q = c + L.x * s * np.linspace(0.008, 0.030, 6)[:, None] + np.array([0, -0.006, 0]) * np.linspace(0, 1, 6)[:, None]
        lf.append(tube(q, 0.0075 * np.sin(np.linspace(0.3, 3.0, 6)), 7, flat=0.25, up=np.tile([0, 1.0, 0], (6, 1)))[:2])
    ms.append(piece("leaves", *merge(lf), "satin", 2))
    y = 0.068
    o = J("footL").copy(); o[1] = y
    a = np.linspace(0, 2 * np.pi, 36, endpoint=False)
    q = np.array([o + np.array([np.sin(k), 0, np.cos(k)]) * (ray(o, np.array([np.sin(k), 0, np.cos(k)]), False, far=False) + 0.003) + [0, 0.018 * (1 + np.cos(k)) / 2 + 0.012, 0] for k in a])
    ms.append(piece("strap", *tube(q, 0.0036, 7, closed=True, flat=0.4)[:2], "satin", 1))
    return pair(ms), {"heel": 0, "lift": 0.010, "hide": []}


# ================================================================ ENCHANTED: WINTER COURT
@garment("frost-gown")
def _():
    on()
    b = Shell(above(1.06, 0.07, 0.07), lambda x, y, z, a: np.where(z > -0.01, 1.335 - 0.012 * np.cos(x * 22) - y + 0.0 * a, 1.36 - y), lambda x, y, z, a: 1.88 - a, lambda x, y, z, a: np.minimum(1.0, 1.385 - y),
              offset=0.0062, relax=12, bridge=40).drape(-0.01, gravity=0.3, frames=16, bend=2.0)
    sk = skirt("skirt", "velvet", 1.09, 0.02, 0.33, folds=9, fold=0.040, power=0.95, legs=0.42, rows=36, zone=0, clear=0.009, drape={"bend": 0.8})
    ms = [b.mesh("bodice", "velvet", 0), sk]
    neck = max(b.loops(), key=lambda l: l["p"][:, 1].mean())
    ms += tuft_ring(neck, 480, 0.022, 0.0038, 1, r=0.011)
    ms += tuft_ring(hem_ring(sk), 620, 0.024, 0.0075, 1, seed=5, r=0.017)
    on(b)
    for l in b.loops():
        if l["arm"].mean() > 1.5:
            ms += tuft_ring(l, 130, 0.017, 0.0045, 1, seed=7, r=0.009)
    P, S = [], []
    for i in range(6):  # silver frogging down the bodice
        y = 1.29 - i * 0.037
        w = 0.052 - i * 0.0055
        u = np.linspace(-1, 1, 25)
        P.append(tube(np.array([on_front(w * k, y + 0.010 * k * k, 0.0105) for k in u]), 0.0021, 6)[:2])
        for s in (1, -1):
            P.append(sphere(on_front(s * w, y + 0.010, 0.0105), 0.0042, 9, 6))
        S.append(gem(on_front(0, y, 0.0125), 0.0065, 8, 0.6))
    ms += [finish("frogging", *merge(P), "silver", 2), finish("stones", *merge(S), "gem", 1)]
    ms.append(braid("waist", hem_ring(sk, 1), 0.0046, "silver", 2))
    # snowflakes embroidered round the hem
    F = []
    n, r = sk.grid
    G, N = sk.p.reshape(n, r, 3), sk.n.reshape(n, r, 3)
    for i in range(4, n - 1, 13):
        for j, sz in ((31, 0.026), (27, 0.015)):
            k = (i + (6 if j == 27 else 0)) % (n - 1)
            c, nn = G[k, j] + N[k, j] * 0.003, N[k, j]
            x = np.cross([0, 1.0, 0], nn); x /= np.linalg.norm(x); y = np.cross(nn, x)
            for q in range(6):
                d = np.cos(q * np.pi / 3) * y + np.sin(q * np.pi / 3) * x
                e = np.cos(q * np.pi / 3 + 1.0) * y + np.sin(q * np.pi / 3 + 1.0) * x; g = np.cos(q * np.pi / 3 - 1.0) * y + np.sin(q * np.pi / 3 - 1.0) * x
                F.append((tube(np.array([c, c + d * sz]), 0.0011, 4)[:2], (k, j)))
                for v in (e, g):
                    F.append((tube(np.array([c + d * sz * 0.6, c + d * sz * 0.6 + v * sz * 0.32]), 0.0009, 4)[:2], (k, j)))
    p, t = merge([f[0] for f in F])
    at = np.concatenate([np.full(len(f[0][0]), f[1][0] * r + f[1][1]) for f in F])
    ms.append(finish("snow", p, t, "silver", 2, w=sk.w[at], sway=sk.attrs["sway"][at], morphs={a: m[at] for a, m in sk.morphs.items()}))
    return ms, {"arms": 14, "hide": [torso(0.12, 1.27), sleeve(0.0, 1.82)]}


@garment("snow-cloak")
def _():
    on()
    ms, _c = cape(0.055, 0.33, "velvet", 0, 58, ("silver", 0.0040))
    G = ms[0].p.reshape(80, 30, 3)
    # fur collar lying on the shoulders
    ring = np.concatenate([G[:, 3], G[::-1, 0]])
    a = np.linspace(0, 1, 60)
    k = np.interp(a, np.linspace(0, 1, 80), np.arange(80)).astype(int)
    c = G[k, 0] + np.array([0, 0.004, 0])
    c = gaussian_filter1d(c, 2, axis=0, mode="nearest")
    n = c - np.array([0, 1.40, -0.01]); n /= np.linalg.norm(n, axis=1, keepdims=True)
    lp = {"p": c, "n": n, "w": skin_near(c, torso=True, k=20, soft=0.05), "m": {}, "sway": np.zeros(60), "arm": np.full(60, -0.25)}
    from geom import carry
    lp["m"] = {q: v for q, v in carry(c, torso=True).items() if q != "district"}
    rr = 0.026 * np.sin(np.linspace(0.02, np.pi - 0.02, 60)) ** 0.35
    ms.append(finish("collar", *tube(c, rr, 9)[:2], "velvet", 1, w=np.repeat(lp["w"], 9, 0)))
    fur = tuft_ring(lp, 860, 0.034, 0.0050, 1, seed=9, r=0.024)
    ms.append(fur[1])
    P = [c[1] + [0, -0.022, 0.018], c[-2] + [0, -0.022, 0.018]]
    s = np.linspace(0, 1, 20)[:, None]
    ch = P[0] * (1 - s) + P[1] * s + np.array([0, -0.026, 0.020]) * np.sin(s * np.pi)
    ms.append(finish("clasp", *merge([tube(ch, 0.0022, 6)[:2]] + [gem(q, 0.014, 8, 0.6) for q in P]), "silver", 2, w="chest"))
    return ms, {"hide": []}


@garment("ice-boots")
def _():
    on()
    L = Last(off=0.0045, top=0.12, point=0.012)
    ms = [piece("foot", L.points(), L.tris(), "satin", 0)]
    sh = Shell(below(0.30), above(0.060), side(1), legs_only, offset=lambda x, y, z, a: 0.0062 + 0.004 * smooth(0.2, 0.30, y), relax=14)
    ms.append(sh.mesh("shaft", "satin", 0))
    top = max(sh.loops(), key=lambda l: l["p"][:, 1].mean())
    ms += tuft_ring(top, 200, 0.022, 0.0060, 1, r=0.013)
    th, T = 0.44, 0.006
    ms.append(piece("sole", *L.sole(lambda u: 0.004 if u < 0.6 else T, wide=0.0), "leather", 2))
    h = heel_post(th, T, 0.019, 0.0085, L)
    ms.append(piece("heel", *h, "silver", 2, w=bone_mix(len(h[0]), footL=1)))
    P, K = [], []
    ax = lambda y: J("footL") * (1 - (y - .066) / .447) + J("lowerLegL") * ((y - .066) / .447)
    def at(y, x):
        o = ax(y).copy(); o[1] = y
        d = np.array([x, 0, 1.0]); d /= np.linalg.norm(d)
        return o + d * (ray(o, d, False, far=False) + 0.0095)
    ys = np.linspace(0.115, 0.265, 7)
    for a, b in zip(ys[:-1], ys[1:]):
        P += [tube(np.linspace(at(a, -0.34), at(b, 0.34), 7) + FRONT * 0.003 * np.sin(np.linspace(0, np.pi, 7))[:, None], 0.0017, 5)[:2], tube(np.linspace(at(a, 0.34), at(b, -0.34), 7) + FRONT * 0.003 * np.sin(np.linspace(0, np.pi, 7))[:, None], 0.0017, 5)[:2]]
    for y in ys:
        K += [sphere(at(y, s * 0.34), 0.0032, 8, 6) for s in (1, -1)]
    ms += [piece("laces", *merge(P), "satin", 1), piece("eyelets", *merge(K), "silver", 2)]
    return pair(ms), {"heel": th, "lift": lift_of(th, T), "hide": [torso(-1, 0.28)]}


# ================================================================ ENCHANTED: ballet and fairies
@garment("moonlit-tutu")
def _():
    on()
    b = Shell(above(1.075, 0.05), sweetheart(1.30), no_arms(0.02), offset=0.0052, relax=12).drape(-0.03, gravity=0.2, frames=14, bend=2.0)
    ms = [b.mesh("bodice", "satin", 0)]
    for i, (L, fl) in enumerate(((0.30, 0.255), (0.335, 0.275), (0.375, 0.290))):
        ms.append(skirt(f"net{i}", "tulle", 1.095 - 0.004 * i, L, fl, folds=16 + 3 * i, fold=0.024, rows=22, n=144, zone=1 if i else 0, power=0.72, seed=i + 2, clear=0.007 + 0.005 * i, legs=0.5, sway=1.1,
                        extras={"sheer": 0.62, **({"stars": 1} if i == 2 else {})}, drape={"bend": 0.2, "extra": 0.06}))
    ms.append(skirt("lining", "satin", 1.09, 0.70, 0.085, folds=9, fold=0.005, rows=12, zone=0, clear=0.004, legs=0.6))
    top = max(b.loops(), key=lambda l: l["p"][:, 1].mean())
    ms += [ruffle("neck", top, 0.012, down=(0, 1, 0), kind="lace", zone=1, flare=0.1, amp=0.0015), piping("waist", hem_ring(ms[1], 1), 0.0060, "satin", 2)]
    for s in (1, -1):  # little gathered straps that rest on the upper arm
        sh = Shell(lambda x, y, z, a: a - 0.06, lambda x, y, z, a: 0.20 - a, side(s), offset=0.007, relax=8)
        ms.append(sh.mesh("strap", "tulle", 1))
        for l in sh.loops():
            ms.append(ruffle("strapfrill", l, 0.014, kind="lace", zone=1, flare=0.6, amp=0.003))
    on(b)
    P = []
    for s in (1, -1):
        for i in range(5):
            P.append(gem(on_front(s * (0.012 + 0.011 * i), 1.255 + 0.006 * i - 0.016 * (i % 2), 0.0095), 0.0046, 6, 0.6))
    ms.append(finish("stones", *merge(P), "gem", 2))
    return ms, {"arms": 22, "hide": [torso(0.72, 1.25)]}


@garment("petal-dress")
def _():
    on()
    b = Shell(above(1.08, 0.03), sweetheart(1.30, 0.030), no_arms(0.02), offset=0.0055, relax=12).drape(-0.03, gravity=0.2, frames=14, bend=2.0)
    ms = [b.mesh("bodice", "satin", 0)]
    ms.append(skirt("under", "tulle", 1.085, 0.66, 0.16, folds=15, fold=0.014, rows=16, n=144, zone=1, power=0.8, clear=0.006, legs=0.6, drape={"bend": 0.3, "extra": 0.05}))
    from geom import hull_ring, carry
    # three rounds of leaf-shaped petals, each one a curved, veined blade
    for lay, (n, L, wd, out, z) in enumerate(((9, 0.40, 0.078, 0.150, 1), (9, 0.33, 0.074, 0.150, 0), (9, 0.24, 0.064, 0.125, 0))):
        P, T, U, S, W = [], [], [], [], []
        y0 = 1.092 + 0.004 * lay
        R0, R1 = hull_ring(1.085, 96, 0, 0.008 + 0.004 * lay), hull_ring(0.90, 96, 0, 0.012 + 0.006 * lay)
        for i in range(n):
            a0 = (i + 0.5 * (lay % 2)) * 2 * np.pi / n
            s, v = np.linspace(0, 1, 18), np.linspace(-1, 1, 9)
            sv, vv = np.meshgrid(s, v, indexing="ij")
            half = wd * np.minimum(0.55 + 0.9 * sv, 1.0) * np.clip(1 - smooth(0.45, 1.02, sv) ** 1.3, 0.0, 1) * (1 + 0.03 * np.sin(sv * 40))
            r0 = np.interp(a0 % (2 * np.pi), np.linspace(0, 2 * np.pi, 97), np.append(R0, R0[0])); r1 = np.interp(a0 % (2 * np.pi), np.linspace(0, 2 * np.pi, 97), np.append(R1, R1[0]))
            rad = r0 + (r1 - r0) * smooth(0, 0.45, sv) + out * sv ** 0.9 + 0.018 * smooth(0.75, 1, sv) - 0.012 * vv ** 2 * smooth(0, 0.3, sv) + 0.003 * np.cos(vv * 9)
            aa = a0 + vv * half / np.maximum(rad, 0.06)
            p = np.stack([np.sin(aa) * rad, y0 - L * sv, np.cos(aa) * rad], -1).reshape(-1, 3)
            P.append(p); T.append(grid_tris(18, 9) + 162 * i); U.append(np.stack([vv * wd, sv * L], -1).reshape(-1, 2)); S.append((sv ** 1.4).reshape(-1))
            sd, dn = smooth(-0.06, 0.06, p[:, 0]), 0.5 * smooth(1.0, 0.62, p[:, 1])
            W.append(bone_mix(162, hips=1 - dn, upperLegL=dn * sd, upperLegR=dn * (1 - sd)))
        p = np.concatenate(P); q = p.copy(); q[:, 1] = np.maximum(q[:, 1], 0.9)
        ms.append(finish(f"petals{lay}", p, np.concatenate(T)[:, ::-1], "satin", z, w=np.concatenate(W), sway=np.concatenate(S), morphs=carry(q, k=24, torso=True, soft=0.05)))
    V_ = []
    for k in range(46):  # a vine of tiny leaves and berries round the waist
        a = k * 2 * np.pi / 46
        r = np.interp(a, np.linspace(0, 2 * np.pi, 97), np.append(hull_ring(1.09, 96, 0, 0.020), 0)) if k else hull_ring(1.09, 96, 0, 0.020)[0]
        c = np.array([np.sin(a) * r, 1.095 + 0.006 * np.sin(k * 1.7), np.cos(a) * r])
        d = np.array([np.cos(a), 0.7 * (1 if k % 2 else -1), -np.sin(a)])
        V_.append(tube(c + d * np.linspace(0, 0.024, 6)[:, None], 0.0062 * np.sin(np.linspace(0.3, 3.0, 6)), 6, flat=0.3, up=np.tile(c * [1, 0, 1], (6, 1)))[:2])
    ms.append(finish("vine", *merge(V_), "satin", 2))
    P = []
    for i, x in enumerate((-0.05, -0.02, 0.012, 0.045)):
        P += rosette(on_front(x, 1.098 + 0.008 * (i % 2), 0.034), 0.016, (x * 5, 0.1, 1), 7, i)
    ms.append(finish("blossom", *merge(P), "satin", 1))
    top = max(b.loops(), key=lambda l: l["p"][:, 1].mean())
    ms.append(piping("neck", top, 0.0026, "satin", 2))
    return ms, {"arms": 14, "hide": [torso(0.90, 1.25)]}


# ================================================================ DISTRICT: ROLLER DISCO
@garment("velour-jacket")
def _():
    on()
    b = Shell(above(1.085), jacket_open(0.004, 0.034, 1.10, 1.43), below(1.462), arms_to(1.86), offset=lambda x, y, z, a: 0.0135 + 0.004 * smooth(0.3, 1.6, a), relax=14, thick=0.005, bridge=40).drape(0.03, gravity=0.7, frames=20, bend=3.0, gap=0.011)
    on(b)
    ms = [b.mesh("jacket", "velvet", 0)]
    for l in b.loops():
        ms.append(piping("rib", l, 0.0050 if l["arm"].mean() > 1 else 0.0036, "knit", 1))
    # hood lying on the back
    u, v = np.meshgrid(np.linspace(-1, 1, 34), np.linspace(0, 1, 18), indexing="ij")
    c = np.cos(u * np.pi / 2)
    x = 0.098 * np.sin(u * np.pi / 2) * (1 - 0.30 * v)
    y = 1.476 - 0.185 * v * c ** 0.55
    back = np.array([[ray(np.array([a_, min(b_, 1.45), 0]), np.array([0, 0, -1.0])) for a_, b_ in zip(r1, r2)] for r1, r2 in zip(x, y)])
    z = -np.clip(back, 0.02, 0.2) - 0.016 - 0.048 * np.sin(np.pi * np.clip(v * 0.90 + 0.10, 0, 1)) ** 0.7 * c ** 0.6
    z = gaussian_filter1d(gaussian_filter1d(z, 1.5, axis=0, mode="nearest"), 1.5, axis=1, mode="nearest")
    hood = np.stack([x, y, z], -1).reshape(-1, 3)
    ht = grid_tris(34, 18)
    if (np.cross(hood[ht[:, 1]] - hood[ht[:, 0]], hood[ht[:, 2]] - hood[ht[:, 0]])[:, 2]).sum() > 0:
        ht = ht[:, ::-1]
    ms.append(finish("hood", hood, ht, "velvet", 0, w="chest"))
    rim = np.concatenate([np.array([on_front(0.040, 1.40, 0.018), on_front(0.050, 1.43, 0.018)]), np.array([[0.078, 1.462, 0.005], [0.074, 1.474, -0.030], [0.040, 1.480, -0.062], [0, 1.482, -0.070], [-0.040, 1.480, -0.062], [-0.074, 1.474, -0.030], [-0.078, 1.462, 0.005]]), np.array([on_front(-0.050, 1.43, 0.018), on_front(-0.040, 1.40, 0.018)])])
    from scipy.interpolate import make_interp_spline
    rim = make_interp_spline(np.linspace(0, 1, len(rim)), rim, 3)(np.linspace(0, 1, 60))
    ms.append(finish("hoodroll", *tube(rim, 0.015 * np.sin(np.linspace(0.03, np.pi - 0.03, 60)) ** 0.75, 10)[:2], "velvet", 0, w=bone_mix(600, chest=0.85, neck=0.15)))
    P = [tube(np.array([on_front(s * 0.036, 1.405 - 0.012 * k, 0.026 - 0.0005 * k) for k in range(9)]), 0.0018, 6)[:2] for s in (1, -1)] + [sphere(on_front(s * 0.036, 1.303, 0.022), 0.0042, 8, 6) for s in (1, -1)]
    ms.append(finish("cords", *merge(P), "satin", 1))
    ms.append(finish("zip", *merge([rbox(on_front(0.012, 1.30, 0.022), (0.0032, 0.0095, 0.0018), exp=0.3)] + [pillow_at(heart2(0.0065), on_front(0.012, 1.283, 0.023), 0.003)]), "gold", 2))
    return ms, {"hide": [sleeve(0.05, 1.80), {"y": [1.12, 1.36], "arm": [-9, 0.05], "back": 1}]}


def pillow_at(shape, c, d):
    p, t = pillow(shape, d, 5, 0.4)
    return p + c, t


@garment("velour-flares")
def _():
    on()
    b = pants("velour", "velvet", 1.03, 0.012, 0.0080, flare=0.060, knee=0.50, baggy=0.004)
    ms = [b.mesh("velour", "velvet", 0)] + belt(1.022, 0.0125, "knit", 0, 0.0125, False)
    for s in (1, -1):  # stripe down the outside of the leg
        q = []
        for y in np.linspace(1.0, 0.03, 60):
            i = np.argmax(b.p[:, 0] * s - np.abs(b.p[:, 1] - y) * 6)
            q.append(b.p[i] + [s * 0.0015, 0, 0])
        q = gaussian_filter1d(np.array(q), 3, axis=0, mode="nearest")
        ms.append(finish("stripe", *tube(q, 0.0085, 6, flat=0.22, up=np.tile([s, 0, 0.001], (60, 1)).astype(float))[:2], "satin", 1, torso=False, sway=np.repeat(0.12 * smooth(0.5, 0.06, np.linspace(1.0, 0.03, 60)), 6)))
    on(b)
    P = [tube(np.array([on_front(s * (0.006 + 0.012 * k), 1.018 - 0.085 * k ** 1.2) + [0, 0, 0.004] for k in np.linspace(0, 1, 10)]), 0.0020, 6)[:2] for s in (1, -1)]
    ms.append(finish("cords", *merge(P), "satin", 1))
    return ms, {"hide": [torso(0.05, 1.0)]}


@garment("butterfly-top")
def _():
    on()
    from trinkets import butterfly
    def shape(x, y, z, a):
        k = smooth(-0.02, 0.03, z)
        front = 1.345 - 1.05 * np.maximum(np.abs(x) - 0.092, 0) - 0.055 * np.exp(-(x / 0.03) ** 2) - y
        return np.where(k > 0.5, front, 1.215 - y)
    b = Shell(above(1.105, -0.05, 0.03), shape, no_arms(0.01), offset=0.0062, relax=12, bridge=50).drape(-0.01, gravity=0.2, frames=12, bend=3.0)
    ms = [b.mesh("top", "satin", 0)] + [piping("edge", l, 0.0026, "sequin", 1) for l in b.loops()]
    on(b)
    P = []
    for s in (1, -1):  # wing veins picked out in rhinestones
        for k in range(4):
            a = np.radians(18 + 34 * k)
            for r in np.linspace(0.020, 0.088 - 0.010 * abs(k - 1), 8):
                x, y = s * np.cos(a) * r, 1.215 + np.sin(a) * r * 1.15
                P.append(gem(on_front(x, y, 0.0100), 0.0026, 6, 0.6))
    ms.append(finish("stones", *merge(P), "gem", 2))
    q = [tube(np.array([on_front(s * 0.084, 1.325, 0.006), on_front(s * 0.078, 1.38, 0.004), on_front(s * 0.062, 1.44, 0.004), [s * 0.060, 1.476, -0.002], [s * 0.040, 1.478, -0.045], [0, 1.474, -0.060 if s else 0]]), 0.0022, 6)[:2] for s in (1, -1)]
    ms.append(finish("strings", *merge(q), "satin", 1))
    return ms, {"hide": [torso(1.14, 1.19)]}


@garment("rara-skirt")
def _():
    on()
    sk = skirt("skirt", "cotton", 1.055, 0.775, 0.075, folds=12, fold=0.008, rows=16, n=168, zone=0, power=0.9, legs=0.72, clear=0.008, sway=0.6)
    ms = [sk, piping("waist", hem_ring(sk, 0), 0.0085, "satin", 2)]
    for j, z in ((3, 0), (8, 1), (13, 0)):
        ms.append(ruffle(f"tier{j}", hem_ring(sk, j), 0.092, kind="satin", zone=z, flare=0.42, amp=0.013, freq=0.5))
    return ms, {"hide": [torso(0.80, 1.03)]}


@garment("roller-skates")
def _():
    on()
    L = Last(off=0.0065, top=0.12, toe=0.012)
    ms = [piece("foot", L.points(), L.tris(), "leather", 0)]
    sh = Shell(below(0.215), above(0.062), side(1), legs_only, offset=lambda x, y, z, a: 0.009 + 0.004 * smooth(0.15, 0.21, y), relax=14)
    ms.append(sh.mesh("shaft", "leather", 0))
    ms.append(piping("cuff", max(sh.loops(), key=lambda l: l["p"][:, 1].mean()), 0.0068, "leather", 1))
    T = 0.086
    ms.append(piece("sole", *L.sole(lambda u: 0.016 + 0.010 * smooth(0.35, 0.25, u), wide=0.004, ytop=0.010), "leather", 1))
    W_, H, B = [], [], []
    for s in (0.004, 0.112):
        c = L.d * s + L.x * L.C[10, 0]
        B.append(rbox((0, 0, 0), (0.016, 0.014, 0.020), exp=0.4)); B[-1] = (B[-1][0] + c + [0, -0.034, 0], B[-1][1])
        ax = np.array([c + L.x * k + [0, -0.055, 0] for k in (-0.040, 0.040)])
        B.append(tube(ax, 0.0050, 10)[:2])
        for k in (-0.031, 0.031):
            a = np.linspace(-0.0135, 0.0135, 9)
            r = 0.031 * (1 - np.abs(a / 0.0135) ** 5 * 0.20)
            w = tube(c + L.x * k + np.array([0, -0.055, 0]) + np.outer(a, L.x), r, 26)[:2]
            W_.append(w)
            for e in (-1, 1):
                H.append(sphere(c + L.x * (k + e * 0.0125) + np.array([0, -0.055, 0]), 0.0205, 18, 8, (0.30, 1, 1)))
    st = L.d * 0.170 + L.x * L.C[20, 0]
    W_.append(rbox(st + [0, -0.036, 0], (0.014, 0.018, 0.014), exp=0.6))
    ft = bone_mix(1, footL=1)
    ms += [piece("wheels", *merge(W_), "vinyl", 2, w=np.repeat(ft, sum(len(w[0]) for w in W_), 0)), piece("hubs", *merge(H), "vinyl", 1, w=np.repeat(ft, sum(len(w[0]) for w in H), 0)), piece("trucks", *merge(B), "silver", 1, w=np.repeat(ft, sum(len(w[0]) for w in B), 0))]
    P = []
    ax = lambda y: J("footL") * (1 - (y - .066) / .447) + J("lowerLegL") * ((y - .066) / .447)
    def at(y, x):
        o = ax(y).copy(); o[1] = y; d = np.array([x, 0, 1.0]); d /= np.linalg.norm(d)
        return o + d * (ray(o, d, False, far=False) + 0.0125)
    ys = np.linspace(0.115, 0.195, 5)
    for a, b in zip(ys[:-1], ys[1:]):
        P += [tube(np.linspace(at(a, s * -0.4), at(b, s * 0.4), 7) + FRONT * 0.003, 0.0026, 6)[:2] for s in (1, -1)]
    P += [(p + at(0.200, 0) + FRONT * 0.004, t) for p, t in bow(0.034, 0.012, 0.030)]
    ms.append(piece("laces", *merge(P), "cotton", 1))
    return pair(ms), {"heel": 0, "lift": T, "hide": [torso(-1, 0.19)]}


# ================================================================ DISTRICT: SLEEPLESS CITY
@garment("denim-jacket")
def _():
    on()
    b = Shell(above(1.125), jacket_open(0.030, 0.048), scoop(0.062, 0.04, 0.02), arms_to(1.80), offset=lambda x, y, z, a: 0.0145 + 0.004 * smooth(0, 1.6, a), relax=16, thick=0.005, bridge=60).drape(0.025, gravity=0.7, frames=20, bend=5.0, stiff=18, gap=0.012)
    ms = [b.mesh("jacket", "denim", 0)] + [piping("edge", l, 0.0042, "denim", 0) for l in b.loops()]
    on(b)
    p, t, ids, edge, lp = turned_collar(b, 1.405, 0.022, 0.050, 0.022)
    ms.append(Mesh("collar", p, t, lp["w"][ids], material="denim", attrs={"sway": np.zeros(len(p)), "cov": np.stack([p[:, 1], lp["arm"][ids]], 1)},
                   morphs={"district": district(p), **{k: v[ids] for k, v in lp["m"].items()}}, extras={"zone": 0, "tri": 1}))
    ms.append(finish("collarstitch", *tube(edge + [0, 0.003, 0], 0.0016, 5)[:2], "satin", 1))
    P, B = [], []
    for s in (1, -1):
        for (x0, y0, w, h) in ((0.085, 1.335, 0.028, 0.012),):  # chest pocket flaps
            pts = [(-w, h), (w, h), (w, -h), (0, -h * 1.9), (-w, -h), (-w, h)]
            q = []
            for a, c in zip(pts[:-1], pts[1:]):
                q += [on_front(s * (x0 + a[0] * (1 - k) + c[0] * k), y0 + a[1] * (1 - k) + c[1] * k, 0.0215) for k in np.linspace(0, 1, 6)[:-1]]
            P.append(tube(np.array(q), 0.0014, 5, closed=True)[:2])
            B.append(sphere(on_front(s * x0, y0 - 0.012, 0.0215), 0.0045, 10, 7, (1, 1, 0.5)))
        P.append(tube(np.array([on_front(s * (0.060 + 0.02 * k), 1.31 - 0.16 * k, 0.0205) for k in np.linspace(0, 1, 14)]), 0.0013, 5)[:2])
        P.append(tube(np.array([on_front(s * (0.100 - 0.012 * k), 1.31 - 0.16 * k, 0.0205) for k in np.linspace(0, 1, 14)]), 0.0013, 5)[:2])
    for i in range(5):
        B.append(sphere(on_front(0.044, 1.375 - 0.052 * i, 0.0205), 0.0050, 10, 7, (1, 1, 0.5)))
    ms += [finish("stitch", *merge(P), "satin", 1), finish("buttons", *merge(B), "gold", 2)]
    hp = pillow_at(heart2(0.020), on_front(-0.080, 1.255, 0.022), 0.004)
    ms.append(finish("patch", *hp, "sequin", 1))
    return ms, {"hide": [sleeve(0.05, 1.74), {"y": [1.16, 1.33], "arm": [-9, 0.05], "back": 1}]}


@garment("slip-dress")
def _():
    on()
    b = Shell(above(1.03), sweetheart(1.305), no_arms(0.0), offset=0.0062, relax=14, bridge=60).drape(0.02, gravity=0.6, frames=18, bend=1.0)
    sk = skirt("skirt", "satin", 1.055, 0.60, 0.065, folds=9, fold=0.010, rows=24, n=168, zone=0, power=1.1, legs=0.65, clear=0.0075, sway=0.6, drape={"bend": 0.6, "under": 0.6, "extra": 0.03})
    ms = [b.mesh("slip", "satin", 0), sk, ruffle("hem", hem_ring(sk), 0.026, kind="lace", zone=1, flare=0.15, amp=0.002, freq=1.0)]
    for l in b.loops():
        if l["p"][:, 1].mean() > 1.2:
            ms.append(piping("edge", l, 0.0020, "satin", 2))
    on(b)
    ms.append(piping("seam", hem_ring(sk, 0), 0.0034, "satin", 0))
    def band(x, y, z, a):
        top = 1.305 + 0.02 * np.exp(-((np.abs(x) - 0.068) / 0.042) ** 2)
        return np.minimum(top - y, y - top + 0.030)
    lc = Shell(band, lambda x, y, z, a: z - 0.02, no_arms(0.0), offset=0.0088, relax=4)
    ms.append(lc.mesh("lacetrim", "lace", 1))
    ms.append(finish("straps", *merge([shoulder_strap(s) for s in (1, -1)]), "satin", 2))
    ms.append(finish("bow", *merge(put(bow(0.018, 0.009, 0.022), on_front(0, 1.297) + [0, 0, 0.005], (0, 0, 1))), "satin", 2))
    return ms, {"hide": [torso(0.70, 1.24)]}


@garment("fluffy-coat")
def _():
    on()
    b = Shell(above(0.88), jacket_open(0.020, 0.052, 0.95, 1.44), below(1.464), arms_to(1.84), offset=lambda x, y, z, a: 0.0220 + 0.004 * smooth(1.2, 0.9, y), relax=22, thick=0.006, bridge=40)
    ms = [b.mesh("coat", "velvet", 0), tufts(b, 3000, 0.036, 0.0058, seed=4, stand=0.55)]
    ang = np.radians(np.linspace(42, 318, 50))
    c = np.stack([0.078 * np.sin(ang), 1.470 - 0.014 * np.cos(ang), 0.068 * np.cos(ang) - 0.004], 1)
    n = c - [0, 1.44, 0]; n /= np.linalg.norm(n, axis=1, keepdims=True)
    lp = {"p": c, "n": n, "w": bone_mix(50, chest=0.85, neck=0.15), "m": {}, "sway": np.zeros(50), "arm": np.full(50, -0.25)}
    ms.append(finish("collar", *tube(c, 0.022 * np.sin(np.linspace(0.4, np.pi - 0.4, 50)) ** 0.4, 9)[:2], "velvet", 1, w=np.repeat(lp["w"], 9, 0)))
    ms.append(tuft_ring(lp, 620, 0.036, 0.0056, 1, seed=6, r=0.022)[1])
    ms.append(finish("lining", *merge([tube(l["p"] - l["n"] * 0.004, 0.0046, 6, closed=True)[:2] for l in b.loops() if len(l["p"]) > 60][:1]), "satin", 2))
    return ms, {"hide": [sleeve(0.05, 1.78), {"y": [0.92, 1.33], "arm": [-9, 0.05], "back": 1}]}


@garment("denim-mini")
def _():
    on()
    sk = skirt("mini", "denim", 1.035, 0.775, 0.012, folds=1, fold=0.0, rows=20, n=168, zone=0, power=1.0, legs=0.75, clear=0.0095, sway=0.12)
    ms = [sk] + belt(1.026, 0.0115, "leather", 1, 0.0135)
    on(sk)
    P = []
    ms.append(ruffle("fray", hem_ring(sk), 0.012, kind="cotton", zone=2, flare=0.12, amp=0.0010, freq=2.0))
    for s in (1, -1):  # curved front pockets and back pockets
        P.append(tube(np.array([on_front(s * (0.050 + 0.055 * k), 1.008 - 0.055 * np.sin(k * np.pi / 2), 0.0185) for k in np.linspace(0, 1, 14)]), 0.0013, 5)[:2])
        o = []
        pts = np.array([[-.034, .042], [.034, .042], [.034, -.020], [0, -.044], [-.034, -.020], [-.034, .042]])
        for u in np.linspace(0, 1, 30):
            k = u * 5; i = min(int(k), 4); q = pts[i] * (1 - (k - i)) + pts[i + 1] * (k - i)
            x, y = s * 0.072 + q[0], 0.92 + q[1]
            o.append([x, y, -ray(np.array([x, y, 0]), np.array([0, 0, -1.0])) - 0.0215])
        P.append(tube(np.array(o), 0.0014, 5)[:2])
    P.append(tube(np.array([on_front(0.004, y, 0.0190) for y in np.linspace(1.015, 0.90, 10)]), 0.0013, 5)[:2])
    ms.append(finish("stitch", *merge(P), "satin", 2))
    return ms, {"hide": [torso(0.80, 1.005)]}


@garment("platform-sandals")
def _():
    on()
    L = Last(off=0.0040, toe=0.006)
    th, T = 0.36, 0.034
    ms = [piece("sole", *L.sole(lambda u: T * smooth(0.46, 0.60, u) + 0.007, wide=0.007, ytop=0.004), "vinyl", 1)]
    h = heel_post(th, T, 0.028, 0.025, L, square=True)
    ms.append(piece("heel", *h, "vinyl", 1, w=bone_mix(len(h[0]), footL=1)))
    P = L.points().reshape(L.n, L.m, 3)
    top = [j for j in range(L.m) if np.sin(L.ang[j]) > -0.55]
    top = sorted(top, key=lambda j: L.ang[j] if L.ang[j] < 4 else L.ang[j] - 2 * np.pi)
    S = []
    for s, w in ((0.128, 0.0135), (0.098, 0.0100)):
        k = np.argmin(np.abs(L.S - s))
        q = P[k, top]
        up = q - (L.d * L.S[k] + L.x * L.C[k, 0] + np.array([0, L.C[k, 1], 0]))
        S.append(tube(q + up / np.linalg.norm(up, axis=1, keepdims=True) * 0.0015, w, 8, flat=0.22, up=up)[:2])
    y = 0.088
    o = J("footL").copy(); o[1] = y
    a = np.linspace(0, 2 * np.pi, 36, endpoint=False)
    D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1)
    q = np.array([o + d * (ray(o, d, False, far=False) + 0.0035) for d in D])
    S.append(tube(q, 0.0085, 8, closed=True, flat=0.24, up=D)[:2])
    k = np.argmin(np.abs(L.S - (L.s0 + 0.012)))
    for s in (1, -1):  # heel counter ties the ankle strap to the sole
        S.append(tube(np.linspace(q[int(18 + s * 7) % 36], L.x * (L.C[k, 0] + s * 0.021) + L.d * L.S[k] + [0, 0.008, 0], 8), 0.0075, 8, flat=0.25)[:2])
    ms.append(piece("straps", *merge(S), "vinyl", 0))
    ms.append(piece("buckle", *merge([rbox(q[8] + D[8] * 0.004, (0.0035, 0.0095, 0.0075), exp=0.3)]), "gold", 2))
    return pair(ms), {"heel": th, "lift": lift_of(th, T), "hide": []}


@garment("mary-janes")
def _():
    on()
    L = Last(off=0.0052, toe=0.012)
    f = lambda p: np.where((p @ L.d) > 0.100, 1, 0.050 - p[:, 1] + 0.30 * np.maximum(p @ L.d - 0.070, 0))
    p, t = cut(L.points(), L.tris(), f)
    T = 0.046
    ms = [piece("shoe", p, t, "vinyl", 0), piece("sole", *L.sole(lambda u: T - 0.010 * np.exp(-((u - 0.42) / 0.09) ** 2), wide=0.007, ytop=0.014), "vinyl", 1)]
    P = L.points(0.0018).reshape(L.n, L.m, 3)
    top = sorted([j for j in range(L.m) if np.sin(L.ang[j]) > -0.35], key=lambda j: L.ang[j] if L.ang[j] < 4 else L.ang[j] - 2 * np.pi)
    S = []
    for s in (0.066, 0.092):
        k = np.argmin(np.abs(L.S - s)); q = P[k, top]
        up = q - (L.d * L.S[k] + L.x * L.C[k, 0] + np.array([0, L.C[k, 1], 0]))
        S.append(tube(q, 0.0078, 8, flat=0.25, up=up)[:2])
    ms.append(piece("straps", *merge(S), "vinyl", 0))
    B = []
    for s in (0.066, 0.092):
        k = np.argmin(np.abs(L.S - s)); c = P[k, top[2]]
        B.append(pillow_at(heart2(0.0085), c + np.array([0.004, 0.002, 0.002]), 0.004))
    ms.append(piece("hearts", *merge(B), "gold", 2))
    return pair(ms), {"heel": 0, "lift": T, "hide": []}
