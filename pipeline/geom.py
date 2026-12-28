"""Modelling toolkit for garments, hair and jewellery: clipped body shells, lofts, tubes,
and automatic transfer of skin weights and body-shape morphs."""
import numpy as np
from scipy.spatial import cKDTree

from gltfio import Mesh, normals
from mhbase import BI, BONE_NAMES, COV, SKIN, V, VM, district, shape_morphs, smooth, triangles

BODY_T = triangles("body")[0]
BODY_N = normals(V, BODY_T)
SM = shape_morphs()
_ids = VM["body"]
_tree = cKDTree(V[_ids])
_off_arm = _ids[COV[_ids, 1] < 0.1]
_tree_torso = cKDTree(V[_off_arm])


def carry(p, k=12, torso=False, soft=0.03):
    """Body-shape morphs for free-standing geometry: smoothly weighted from nearby skin."""
    ids, tree = (_off_arm, _tree_torso) if torso else (_ids, _tree)
    d, i = tree.query(p, k=k)
    w = np.exp(-((d - d[:, :1]) / soft) ** 2)
    w = (w / w.sum(1, keepdims=True))[..., None]
    out = {"district": district(p)}
    for n, m in SM.items():
        out[n] = (m[ids][i] * w).sum(1)
    return out


def skin_near(p, k=8, torso=False, soft=0.02):
    ids, tree = (_off_arm, _tree_torso) if torso else (_ids, _tree)
    d, i = tree.query(p, k=k)
    w = np.exp(-((d - d[:, :1]) / soft) ** 2)
    return (SKIN[ids][i] * (w / w.sum(1, keepdims=True))[..., None]).sum(1)


def bone_mix(n, **parts):
    w = np.zeros((n, len(BONE_NAMES)))
    for b, x in parts.items():
        w[:, BI[b]] += x
    return w / w.sum(1, keepdims=True)


# ---------------------------------------------------------------- shells cut from the body
def _clip(A, T, f):
    """Keep the part of the mesh where f >= 0, cutting triangles along f = 0."""
    A, f = A.copy(), f.copy()
    f[np.abs(f) < 1e-6] = 1e-6
    new, cache, out, n = [], {}, [], len(A)

    def cut(a, b):
        key = (min(a, b), max(a, b))
        if key not in cache:
            t = f[a] / (f[a] - f[b])
            new.append(A[a] * (1 - t) + A[b] * t)
            cache[key] = n + len(new) - 1
        return cache[key]
    s = f[T] > 0
    k = s.sum(1)
    out.append(T[k == 3])
    for tri, si in zip(T[(k == 1) | (k == 2)], s[(k == 1) | (k == 2)]):
        while not (si[0] and not si[2]):
            tri, si = np.roll(tri, -1), np.roll(si, -1)
        a, b, c = tri
        if si[1]:
            q, r = cut(b, c), cut(a, c)
            out.append(np.array([[a, b, q], [a, q, r]]))
        else:
            out.append(np.array([[a, cut(a, b), cut(a, c)]]))
    A = np.concatenate([A, new]) if new else A
    T = np.concatenate(out)
    ids, inv = np.unique(T, return_inverse=True)
    return A[ids], inv.reshape(-1, 3), ids


def edges_of(T):
    e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1)
    u, c = np.unique(e, axis=0, return_counts=True)
    return u[c >= 2], u[c == 1]


def loops_of(T):
    """Ordered boundary loops."""
    _, b = edges_of(T)
    adj = {}
    for x, y in b:
        adj.setdefault(x, []).append(y)
        adj.setdefault(y, []).append(x)
    seen, out = set(), []
    for s in adj:
        if s in seen:
            continue
        lp, cur, prev = [s], s, None
        seen.add(s)
        while True:
            nx = [q for q in adj[cur] if q != prev and q not in seen]
            if not nx:
                break
            prev, cur = cur, nx[0]
            seen.add(cur); lp.append(cur)
        if len(lp) > 5:
            out.append(np.array(lp))
    return out


def relax_open(P, T, n, w=1.0):
    """Laplacian smoothing; hems only slide along themselves so they stay crisp."""
    inner, rim = edges_of(T)
    isrim = np.zeros(len(P), bool)
    isrim[rim.ravel()] = True
    P = P.copy()
    for _ in range(n):
        s, d = np.zeros_like(P), np.zeros(len(P))
        for e, ok in ((np.concatenate([inner, rim]), ~isrim), (rim, isrim)):
            for a, b in (e.T, e.T[::-1]):
                m = ok[a]
                np.add.at(s, a[m], P[b[m]]); np.add.at(d, a[m], 1)
        P += (s / np.maximum(d, 1)[:, None] - P) * 0.5 * w
    return P


class Shell:
    """Cloth cut directly from the skin: fits every body shape because it inherits the
    skin's weights and morphs."""

    def __init__(self, *fs, offset=0.004, relax=8, src=None, thick=0.003, bridge=0):
        A = np.concatenate([V, BODY_N, SKIN, COV] + [SM[k] for k in SM], 1)
        T = BODY_T
        for f in fs:
            val = f(A[:, 0], A[:, 1], A[:, 2], A[:, 6 + len(BONE_NAMES) + 1])
            A, T, _ = _clip(A, T, np.broadcast_to(val, len(A)).astype(float))
        self.A, self.T = A, T
        nb = len(BONE_NAMES)
        self.w = A[:, 6:6 + nb]
        self.arm = A[:, 6 + nb + 1]
        self.m = {k: A[:, 8 + nb + 3 * i:11 + nb + 3 * i] for i, k in enumerate(SM)}
        base = A[:, :3]
        p = relax_open(base, T, relax)
        for _ in range(bridge):  # tailored cloth spans hollows instead of following them
            n = normals(p, T)
            p = p + n * np.maximum(((relax_open(p, T, 1) - p) * n).sum(1), 0)[:, None]
        if bridge:
            p = relax_open(p, T, 6)
        n = normals(p, T)
        # smoothing may sink cloth into the skin: push it back out along the skin normal
        sink = np.minimum(((p - base) * A[:, 3:6]).sum(1), 0)
        p = p - A[:, 3:6] * sink[:, None]
        off = offset(base[:, 0], base[:, 1], base[:, 2], self.arm) if callable(offset) else offset
        self.p = p + n * np.broadcast_to(off, len(p))[:, None]
        self.base, self.thick = base, thick
        self.sway = np.zeros(len(p))

    def drape(self, extra=0.0, refine=1, hold=1.0, solids=None, soft=3, **kw):
        """Let the cut cloth fall on the doll. extra > 0 is gathered or loose, < 0 is taut."""
        import cloth
        k = self.A.shape[1]
        A, self.T = cloth.subdivide(np.c_[self.A, self.p, self.sway], self.T, refine)
        self.A, self.p, self.sway = A[:, :k], A[:, k:k + 3], A[:, k + 3]
        nb = len(BONE_NAMES)
        self.w, self.arm = A[:, 6:6 + nb], A[:, 6 + nb + 1]
        self.m = {q: A[:, 8 + nb + 3 * i:11 + nb + 3 * i] for i, q in enumerate(SM)}
        self.base = A[:, :3]
        rim = np.zeros(len(A))
        rim[edges_of(self.T)[1].ravel()] = hold
        q = cloth.simulate(self.p, self.T, rim, solids or [(V, BODY_T)], extra=extra, **kw)
        self.p = cloth.soften(q, self.T, soft, rim > 0)
        return self

    def patch(self, longest=0.16):
        """Close the pin-holes a ragged cut can leave behind."""
        for lp in loops_of(self.T):
            q = self.p[lp]
            if np.linalg.norm(np.roll(q, -1, 0) - q, axis=1).sum() < longest:
                k = len(self.A)
                self.A = np.vstack([self.A, self.A[lp].mean(0)]); self.p = np.vstack([self.p, q.mean(0)]); self.sway = np.append(self.sway, 0)
                have = {(a, b) for t in self.T for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}
                a, b = lp, np.roll(lp, -1)
                f = [(y, x, k) if (x, y) in have else (x, y, k) for x, y in zip(a, b)]
                self.T = np.concatenate([self.T, np.array(f)])
        nb = len(BONE_NAMES)
        self.w, self.arm, self.base = self.A[:, 6:6 + nb], self.A[:, 6 + nb + 1], self.A[:, :3]
        self.m = {q: self.A[:, 8 + nb + 3 * i:11 + nb + 3 * i] for i, q in enumerate(SM)}
        return self

    def true_hems(self, sigma=3.0):
        """Iron out the stair-steps a cut leaves along the hems."""
        from scipy.ndimage import gaussian_filter1d
        for lp in loops_of(self.T):
            self.p[lp] = gaussian_filter1d(self.p[lp], min(sigma, len(lp) / 8), axis=0, mode="wrap")
        return self

    def mesh(self, name, kind, zone=0, hem=True, extras=None):
        p, T, w, arm, sw = self.p, self.T, self.w, self.arm, self.sway
        n = normals(p, T)
        mo = {k: v for k, v in self.m.items()}
        if hem and self.thick:  # turned-in hem gives cloth visible thickness
            P, W, S, Ar, TT, off = [p], [w], [sw], [arm], [T], len(p)
            M = {k: [v] for k, v in mo.items()}
            N = [n]
            for lp in loops_of(T):
                L = len(lp)
                cen = p[lp].mean(0)
                inw = -n[lp] * self.thick
                P.append(p[lp]); P.append(p[lp] + inw)
                N += [(n[lp] * 0.3 + 0)] * 2
                for _ in range(2):
                    W.append(w[lp]); S.append(sw[lp]); Ar.append(arm[lp])
                    for k in M:
                        M[k].append(mo[k][lp])
                a = np.arange(L); b = (a + 1) % L
                TT.append(np.concatenate([np.stack([a, b, b + L], 1), np.stack([a, b + L, a + L], 1)]) + off)
                off += 2 * L
            c = np.concatenate
            p, w, sw, arm, T, n = c(P), c(W), c(S), c(Ar), c(TT), None
            mo = {k: c(v) for k, v in M.items()}
            n0 = normals(p, T)
            n = n0
        return Mesh(name, p, T, w, n=n, material=kind, attrs={"sway": sw, "cov": np.stack([p[:, 1], arm], 1)},
                    morphs={"district": district(p), **mo}, extras={"zone": zone, "tri": 1, **(extras or {})})

    def loops(self):
        """Hem curves as dicts with points, normals, weights and morphs."""
        n = normals(self.p, self.T)
        return [{"p": self.p[l], "n": n[l], "w": self.w[l], "m": {k: v[l] for k, v in self.m.items()}, "sway": self.sway[l], "arm": self.arm[l]}
                for l in loops_of(self.T)]


# ---------------------------------------------------------------- free geometry
def finish(name, p, T, kind, zone=0, w=None, uv=None, sway=None, torso=True, morphs=None, extras=None, arm=-0.25, n=None):
    p = np.asarray(p, float)
    w = skin_near(p, torso=torso) if w is None else w
    mo = carry(p, torso=torso) if morphs is None else morphs
    a = {"sway": np.zeros(len(p)) if sway is None else np.array(np.broadcast_to(sway, len(p)), float),
         "cov": np.stack([p[:, 1], np.broadcast_to(arm, len(p))], 1)}
    e = {"zone": zone, **(extras or {})}
    if uv is None:
        e["tri"] = 1
    return Mesh(name, p, T, w, uv=uv, n=n, material=kind, attrs=a, morphs=mo, extras=e)


def grid_tris(nu, nv, wrap_u=False):
    i, j = np.meshgrid(np.arange(nu if wrap_u else nu - 1), np.arange(nv - 1), indexing="ij")
    a, b = i * nv + j, ((i + 1) % nu) * nv + j
    return np.concatenate([np.stack([a, b, b + 1], -1).reshape(-1, 3), np.stack([a, b + 1, a + 1], -1).reshape(-1, 3)])


def frames(c, closed=False):
    """Tangent, normal, binormal by parallel transport."""
    t = (np.roll(c, -1, 0) - np.roll(c, 1, 0)) if closed else np.gradient(c, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    n = np.zeros_like(c)
    v = np.array([0, 0, 1.0]) if abs(t[0, 2]) < 0.8 else np.array([1.0, 0, 0])
    for i in range(len(c)):
        v = v - t[i] * (v @ t[i])
        v /= np.linalg.norm(v)
        n[i] = v
    return t, n, np.cross(t, n)


def tube(c, r, sides=8, closed=False, flat=1.0, up=None):
    """(points, triangles, uv). r scalar or per-point; flat squashes along the normal.
    up: per-point preferred normal direction."""
    c = np.asarray(c, float)
    t, n, b = frames(c, closed)
    if up is not None:
        n = up - t * (up * t).sum(1, keepdims=True)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        b = np.cross(t, n)
    r = np.broadcast_to(r, len(c))
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    p = (c[:, None] + (np.sin(a)[None, :, None] * b[:, None] + np.cos(a)[None, :, None] * n[:, None] * np.reshape(flat, (-1, 1, 1))) * r[:, None, None])
    L = len(c)
    T = []
    for i in range(L if closed else L - 1):
        for j in range(sides):
            q = (i * sides + j, i * sides + (j + 1) % sides, ((i + 1) % L) * sides + (j + 1) % sides, ((i + 1) % L) * sides + j)
            T += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    uv = np.stack([np.tile(np.abs(a / np.pi - 1), L), np.repeat(np.linspace(0, 1, L), sides)], 1)
    return p.reshape(-1, 3), np.array(T), uv


def sphere(c, r, nu=10, nv=7, sc=(1, 1, 1)):
    a, b = np.meshgrid(np.linspace(0, 2 * np.pi, nu, endpoint=False), np.linspace(0, np.pi, nv), indexing="ij")
    p = np.stack([np.sin(b) * np.sin(a), np.cos(b), np.sin(b) * np.cos(a)], -1).reshape(-1, 3) * r * np.array(sc) + c
    return p, grid_tris(nu, nv, True)[:, ::-1]


def gem(c, r, n=6, depth=0.6, normal=(0, 0, 1)):
    """Faceted stone (flat shaded: vertices are split)."""
    z = np.asarray(normal, float); z /= np.linalg.norm(z)
    x = np.cross([0, 1, 0], z) if abs(z[1]) < 0.9 else np.array([1.0, 0, 0]); x /= np.linalg.norm(x)
    y = np.cross(z, x)
    a = np.arange(n) * 2 * np.pi / n
    rim = [c + (np.cos(t) * x + np.sin(t) * y) * r for t in a]
    top = [c + (np.cos(t) * x + np.sin(t) * y) * r * 0.55 + z * r * depth for t in a]
    tip = c + z * r * depth
    P = []
    for i in range(n):
        j = (i + 1) % n
        P += [rim[i], rim[j], top[j], rim[i], top[j], top[i], top[i], top[j], tip]
    P = np.array(P)
    return P, np.arange(len(P)).reshape(-1, 3)


def merge(parts):
    """Combine (points, triangles) tuples."""
    P, T, o = [], [], 0
    for q in parts:
        P.append(q[0]); T.append(np.asarray(q[1]) + o); o += len(q[0])
    return np.concatenate(P), np.concatenate(T)


# ---------------------------------------------------------------- body probes
_AX = V[BODY_T]
_tri_arm = COV[BODY_T, 1].max(1)


def ray(o, d, torso=True, far=True):
    """Distance from o along d to the outermost (or first) skin triangle."""
    tri = _AX[_tri_arm < 0.35] if torso else _AX
    e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    h = np.cross(d, e2)
    a = (e1 * h).sum(1)
    a = np.where(np.abs(a) < 1e-12, 1e-12, a)
    s = o - tri[:, 0]
    u = (s * h).sum(1) / a
    q = np.cross(s, e1)
    v = (q @ d) / a
    t = (e2 * q).sum(1) / a
    ok = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 0)
    if not ok.any():
        return np.nan
    return t[ok].max() if far else t[ok].min()


def fill(r):
    r = np.asarray(r, float)
    bad = np.isnan(r)
    if bad.any():
        i = np.arange(len(r))
        r[bad] = np.interp(i[bad], i[~bad], r[~bad], period=len(r))
    return r


def hull_ring(y, n=96, zc=0.0, clear=0.0):
    """Convex cross-section of torso / both legs at height y, sampled by angle
    (0 = front, +90 deg = doll's left). Returns radii about (0, y, zc)."""
    from scipy.spatial import ConvexHull
    t = _AX[_tri_arm < 0.12]
    lo, hi = t[:, :, 1].min(1), t[:, :, 1].max(1)
    t = t[(lo <= y) & (hi >= y)]
    pts = []
    for a, b in ((0, 1), (1, 2), (2, 0)):
        ya, yb = t[:, a, 1], t[:, b, 1]
        m = (ya - y) * (yb - y) <= 0
        k = ((y - ya[m]) / np.where(np.abs(yb[m] - ya[m]) < 1e-9, 1e-9, yb[m] - ya[m]))[:, None]
        pts.append(t[m, a] * (1 - k) + t[m, b] * k)
    q = np.concatenate(pts)[:, [0, 2]] - [0, zc]
    h = q[ConvexHull(q).vertices]
    out = np.zeros(n)
    for i, a in enumerate(np.linspace(0, 2 * np.pi, n, endpoint=False)):
        d = np.array([np.sin(a), np.cos(a)])
        p0, p1 = h, np.roll(h, -1, 0)
        e = p1 - p0
        den = d[0] * e[:, 1] - d[1] * e[:, 0]
        den = np.where(np.abs(den) < 1e-12, 1e-12, den)
        tt = (p0[:, 0] * e[:, 1] - p0[:, 1] * e[:, 0]) / den
        ss = (p0[:, 0] * d[1] - p0[:, 1] * d[0]) / den
        good = (tt > 0) & (ss >= -1e-6) & (ss <= 1 + 1e-6)
        out[i] = tt[good].max()
    return out + clear


def skirt(name, kind, y0, y1, flare, zone=0, rows=26, n=144, folds=16, fold=0.012, zc=0.0, clear=0.007, power=1.0, legs=0.5,
          wave=0.0, seed=0, sway=1.0, extras=None, hem=0.0, top=0.0, lift=None, ragged=0.0, scallop=0, drape=None):
    """Gathered skirt lofted from the real waist and hip sections. flare = extra radius at
    the hem; lift(a, t) can raise the hem locally."""
    ang = np.linspace(0, 2 * np.pi, n + 1)
    ts = np.linspace(0, 1, rows)
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 6.28, 4)
    P, UV, W, S = [], [], [], []
    prev = None
    ys = y0 + (y1 - y0) * ts
    lowest = 0.6
    for t, y in zip(ts, ys):
        h = hull_ring(max(y, lowest), n, zc, clear)
        h = np.append(h, h[0])
        if prev is not None:
            h = np.maximum(h, prev)  # cloth hangs from the widest point above
        prev = h
        a = ang
        g = smooth(0.0, 0.35, t) if top == 0 else 1
        f = (np.cos(folds * a + ph[0] + 0.7 * np.sin(3 * a + ph[1])) * 0.65 + np.cos((folds * 1.5 // 1) * a + ph[2]) * 0.35)
        r = h + flare * t ** power + f * fold * (0.15 + t) * g + wave * t * np.sin(3 * a + ph[3])
        yy = y - hem * np.cos(folds * a + ph[0]) * t + (lift(a, t) if lift else 0)
        if scallop:
            yy = yy - 0.006 * np.abs(np.sin(scallop * a / 2)) * smooth(0.9, 1, t)
        P.append(np.stack([np.sin(a) * r, yy, zc + np.cos(a) * r], 1))
        UV.append(np.stack([a / (2 * np.pi) * 2 * np.pi * 0.22, np.full(n + 1, (y0 - y1) * (1 - t))], 1))
        S.append(np.full(n + 1, t ** 1.4 * sway))
        side = smooth(-0.07, 0.07, P[-1][:, 0])
        down = smooth(y0 - 0.02, 0.62, y)
        lg = legs * down * np.ones(n + 1)
        kn = 0.55 * smooth(0.6, 0.25, y)
        W.append(bone_mix(n + 1, hips=1 - lg, upperLegL=lg * side * (1 - kn), upperLegR=lg * (1 - side) * (1 - kn),
                          lowerLegL=lg * side * kn, lowerLegR=lg * (1 - side) * kn, spine=0.6 * smooth(1.0, 1.12, y)))
    p = np.stack(P, 1).reshape(-1, 3)
    uv, w, s = np.stack(UV, 1).reshape(-1, 2), np.stack(W, 1).reshape(-1, len(BONE_NAMES)), np.stack(S, 1).reshape(-1)
    T = grid_tris(n + 1, rows)[:, ::-1]
    if drape is not None:
        p = _fall(p, n, rows, T, y0, y1, flare, power, clear, zc, **drape)
    nr = normals(p, T).reshape(n + 1, rows, 3)
    nr[0] = nr[-1] = (nr[0] + nr[-1])
    nr /= np.maximum(np.linalg.norm(nr, axis=2, keepdims=True), 1e-9)
    e = {"zone": zone, **(extras or {})}
    m = Mesh(name, p, T, w, uv=uv, n=nr.reshape(-1, 3), material=kind, attrs={"sway": s, "cov": np.stack([p[:, 1], np.full(len(p), -0.25)], 1)},
             morphs=_skirt_morphs(p, y0, zc), extras=e)
    m.grid = (n + 1, rows)
    return m


def _fall(p, n, rows, T, y0, y1, flare, power, clear, zc, under=0.86, over=None, extra=0.03, bend=1.0, frames=26, soft=2):
    """Simulate a gathered skirt falling over a petticoat (or over the skirt below it)."""
    import cloth
    idx = np.arange((n + 1) * rows)
    idx[n * rows:] = np.arange(rows)  # weld the back seam
    keep = np.arange(n * rows)
    pin = np.zeros(n * rows)
    pin[np.arange(n) * rows] = pin[np.arange(n) * rows + 1] = 1
    if over is not None:
        solid = (over.p, over.t)
    else:
        q = skirt("petticoat", "", y0 - 0.008, y1, flare * under, rows=16, n=64, folds=1, fold=0.0, power=power, zc=zc, clear=max(clear - 0.004, 0.002))
        solid = (q.p, q.t)
    out = cloth.simulate(p[keep], idx[T], pin, [solid], extra=extra, frames=frames, stiff=10, bend=bend, self_hit=True, quality=5)
    out = cloth.soften(out, idx[T], soft)
    return np.concatenate([out, out[:rows]])


def _skirt_morphs(p, y0, zc):
    """Skirts widen with the hips: sample morphs on the hip ring, keep them down the length."""
    q = p.copy()
    q[:, 1] = np.maximum(q[:, 1], 0.88)
    r = np.hypot(q[:, 0], q[:, 2] - zc)
    a = np.arctan2(q[:, 0], q[:, 2] - zc)
    ring = {}
    for y in np.linspace(0.88, max(y0, 0.9), 6):
        ring[y] = hull_ring(y, 96, zc)
    ys = np.array(list(ring)); tab = np.array(list(ring.values()))
    iy = np.clip(np.searchsorted(ys, q[:, 1]), 0, len(ys) - 1)
    rr = tab[iy, (np.round(a / (2 * np.pi) * 96).astype(int)) % 96]
    q[:, 0], q[:, 2] = np.sin(a) * rr, zc + np.cos(a) * rr
    m = carry(q, k=24, torso=True, soft=0.05)
    m["district"] = np.zeros_like(p)
    return m


def hem_ring(m, row=-1):
    """Points and data along one row of a skirt, for trims."""
    nu, nv = m.grid
    k = np.arange(nu - 1) * nv + (row % nv)
    return {"p": m.p[k], "n": m.n[k], "w": m.w[k], "m": {a: b[k] for a, b in m.morphs.items() if a != "district"}, "sway": m.attrs["sway"][k], "arm": np.full(len(k), -0.25)}


def _from_loop(name, lp, p, T, idx, kind, zone, uv=None, extras=None):
    mo = {k: v[idx] for k, v in lp["m"].items()}
    return Mesh(name, p, T, lp["w"][idx], uv=uv, material=kind, attrs={"sway": lp["sway"][idx], "cov": np.stack([p[:, 1], lp["arm"][idx]], 1)},
                morphs={"district": district(p), **mo}, extras={"zone": zone, **({} if uv is not None else {"tri": 1}), **(extras or {})})


def smooth_loop(lp, n=4):
    lp = dict(lp)
    for _ in range(n):
        lp["p"] = (np.roll(lp["p"], 1, 0) + 2 * lp["p"] + np.roll(lp["p"], -1, 0)) / 4
        lp["n"] = (np.roll(lp["n"], 1, 0) + 2 * lp["n"] + np.roll(lp["n"], -1, 0)) / 4
    return lp


def piping(name, lp, r, kind="satin", zone=2, out=0.001):
    lp = smooth_loop(lp, 2)
    p, T, uv = tube(lp["p"] + lp["n"] * out, r, 6, closed=True)
    return _from_loop(name, lp, p, T, np.repeat(np.arange(len(lp["p"])), 6), kind, zone)


def ruffle(name, lp, width, down=(0, -1, 0), kind="lace", zone=2, freq=1.0, amp=0.006, flare=0.5, out=0.0015):
    """Gathered frill sewn along a hem."""
    lp = smooth_loop(lp, 3)
    P0, N0 = lp["p"], lp["n"]
    L = len(P0)
    seg = np.linalg.norm(np.roll(P0, -1, 0) - P0, axis=1)
    s = np.r_[0, np.cumsum(seg)]
    M = max(int(s[-1] / 0.0032), 24)
    u = np.linspace(0, s[-1], M, endpoint=False)
    k = np.clip(np.searchsorted(s, u, side="right") - 1, 0, L - 1)
    fr = ((u - s[k]) / np.maximum(seg[k], 1e-9))[:, None]
    base = P0[k] * (1 - fr) + P0[(k + 1) % L] * fr
    nn = N0[k] * (1 - fr) + N0[(k + 1) % L] * fr
    nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
    waves = max(int(s[-1] / 0.017 * freq), 6)
    th = u / s[-1] * 2 * np.pi * waves
    rows, P = 5, []
    d = None if callable(down) else np.asarray(down, float)
    dd = down(base, nn) if callable(down) else d
    for j in range(rows):
        t = j / (rows - 1)
        P.append(base + nn * (out + amp * (np.sin(th)[:, None] * t ** 0.7 + 0.6 * t) + width * flare * t * t) + dd * width * t)
    p = np.stack(P, 1).reshape(-1, 3)
    T = grid_tris(M, rows, True)
    uv = np.stack([np.repeat(u, rows), np.tile(np.linspace(0, width, rows), M)], 1)
    return _from_loop(name, lp, p, T, np.repeat(k, rows), kind, zone, uv=uv, extras={"edge": width})


def beads(name, lp, r, gap, kind="pearl", zone=2, out=0.002, sides=(7, 5)):
    lp = smooth_loop(lp, 2)
    P0 = lp["p"]
    seg = np.linalg.norm(np.roll(P0, -1, 0) - P0, axis=1)
    s = np.r_[0, np.cumsum(seg)]
    parts, idx = [], []
    for u in np.linspace(0, s[-1], max(int(s[-1] / gap), 3), endpoint=False):
        k = min(np.searchsorted(s, u, side="right") - 1, len(P0) - 1)
        f = (u - s[k]) / max(seg[k], 1e-9)
        c = P0[k] * (1 - f) + P0[(k + 1) % len(P0)] * f + lp["n"][k] * out
        parts.append(sphere(c, r, *sides)); idx += [k] * len(parts[-1][0])
    p, T = merge(parts)
    return _from_loop(name, lp, p, T, np.array(idx), kind, zone)
