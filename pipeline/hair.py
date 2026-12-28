"""Hairstyles built from overlapping sculpted locks, the way early-2000s CG hair was
modelled. Every style is original and generated here."""
import numpy as np
from scipy.ndimage import gaussian_filter

from geom import (_AX, bone_mix, finish, grid_tris, hull_ring, merge, normals, ray, smooth, sphere, tube)
from gltfio import Mesh, write_glb
from mhbase import BI, BONE_NAMES, HEAD_J, V, VM, district

C = np.array([0, 1.635, 0.035])  # scalp centre
NP, NE = 72, 40
_ph = np.linspace(0, 2 * np.pi, NP, endpoint=False)
_el = np.linspace(-0.9, np.pi / 2, NE)


def direction(ph, el):
    return np.stack([np.sin(ph) * np.cos(el), np.sin(el), np.cos(ph) * np.cos(el)], -1)


def _scalp_table():
    from scipy.spatial import cKDTree
    head = V[VM["body"]]
    head = head[(head[:, 1] > 1.52) & (np.abs(head[:, 0]) < 0.0905)]  # drop the ears
    d = head - C
    r = np.linalg.norm(d, axis=1)
    tr = cKDTree(d / r[:, None])
    g = direction(*np.meshgrid(_ph, _el, indexing="ij"))
    dist, i = tr.query(g.reshape(-1, 3), k=5)
    w = 1 / (dist + 0.01) ** 2
    t = ((r[i] * w).sum(1) / w.sum(1)).reshape(NP, NE)
    return gaussian_filter(t, (1.6, 1.4), mode=("wrap", "nearest"))


SCALP = _scalp_table()


def scalp(ph, el, off=0.0):
    ph, el = np.broadcast_arrays(np.asarray(ph, float), np.asarray(el, float))
    a = (ph % (2 * np.pi)) / (2 * np.pi) * NP
    b = np.clip((el - _el[0]) / (_el[-1] - _el[0]), 0, 1) * (NE - 1)
    i, j = a.astype(int) % NP, np.minimum(b.astype(int), NE - 2)
    fa, fb = a - np.floor(a), b - j
    i2 = (i + 1) % NP
    r = (SCALP[i, j] * (1 - fa) + SCALP[i2, j] * fa) * (1 - fb) + (SCALP[i, j + 1] * (1 - fa) + SCALP[i2, j + 1] * fa) * fb
    return C + direction(ph, el) * (r + off)[..., None]


def hairline(ph):
    """Elevation of the hairline by azimuth (radians)."""
    a = np.abs((np.asarray(ph) + np.pi) % (2 * np.pi) - np.pi)
    return np.interp(np.degrees(a), [0, 25, 50, 68, 85, 100, 120, 150, 180], [0.78, 0.76, 0.66, 0.36, 0.05, -0.10, -0.45, -0.72, -0.78])


def cap(off=0.006, lift=0.0, seed=1):
    """Close-fitting under-layer so no scalp shows between locks."""
    nu, nv = 96, 22
    ph = np.linspace(0, 2 * np.pi, nu, endpoint=False)
    t = np.linspace(0, 1, nv)
    PH, TT = np.meshgrid(ph, t, indexing="ij")
    e0 = hairline(PH) + 0.03
    el = np.pi / 2 - (np.pi / 2 - e0) * TT
    o = off * (1 - smooth(0.9, 1.0, TT)) + lift * np.sin(np.clip(TT * 1.05, 0, 1) * np.pi) - 0.001
    p = scalp(PH, el, o).reshape(-1, 3)
    uv = np.stack([np.abs((PH * 14 / np.pi) % 2 - 1), TT], -1).reshape(-1, 2)
    return p, grid_tris(nu, nv, True)[:, ::-1], uv


def lock(c, w, thick=0.32, taper=0.68, root=0.75, out=None, sides=8):
    """One tapered lock. out: per-point outward direction, so the flat side lies on the head."""
    n = len(c)
    s = np.linspace(0, 1, n)
    if n > 40:
        sides = 6
    r = w * np.minimum(root + (1 - root) * s / 0.2, 1) * (1 - smooth(taper, 1.0, s) * 0.94)
    if out is None:
        out = c - C
        out = out * [1, 0.35, 1]
    return tube(c, r, sides, flat=thick, up=out)


def body_clear(y, ph, extra=0.02):
    if y > 1.47:
        return 0.0
    r = _RINGS[int(np.clip((y - 0.9) / 0.57 * 23, 0, 23))]
    return r[int((ph % (2 * np.pi)) / (2 * np.pi) * 72) % 72] + extra


def _rings():
    out = []
    for y in np.linspace(0.9, 1.47, 24):
        out.append(hull_ring(y, 72, 0.0))
    return np.array(out)


_RINGS = _rings()


def hanging(ph0, part, length, w, off, wave=0.0, curl=0.0, turns=5, spread=0.03, phase=0.0, end_in=0.0, n=34, top=1.38, drape=66, puff=0.0, face_len=None):
    """A lock that leaves the parting, slides over the scalp and falls."""
    sg = 1 if (ph0 % (2 * np.pi)) < np.pi else -1
    a0 = np.abs((ph0 + np.pi) % (2 * np.pi) - np.pi)
    a_end = max(a0, np.radians(drape))
    k = 15
    t = np.linspace(0, 1, k)
    el_leave = np.interp(np.degrees(a_end), [60, 90, 130, 180], [0.12, 0.05, -0.1, -0.2])
    el = top + (el_leave - top) * t ** 1.05
    a = a0 + (a_end - a0) * smooth(0.12, 1.0, t)
    ph = sg * a
    # start on the parting line rather than at the crown
    p = scalp(ph, el, off + puff * np.sin(t * np.pi) + 0.004 * t)
    p[:, 0] += part * (1 - smooth(0, 0.6, t))
    end = p[-1]
    m = n - k
    s = np.linspace(0, 1, m + 1)[1:]
    y = end[1] - s * length
    rad = np.hypot(end[0], end[2])
    ang = np.arctan2(end[0], end[2])
    q = np.zeros((m, 3))
    r_prev = rad
    for i in range(m):
        r = rad + spread * smooth(0, 0.6, s[i]) + off * 0.6
        # tuck around the neck, then rest on shoulders and back
        r = max(r - 0.018 * np.sin(min(s[i] * length / 0.12, 1) * np.pi), body_clear(y[i], ang, 0.012 + off))
        r = min(r, r_prev + 0.012)
        r_prev = r
        if end_in:
            r -= end_in * smooth(0.55, 1, s[i])
        q[i] = [np.sin(ang) * r, y[i], np.cos(ang) * r]
    if curl:  # ringlets need finer sampling than straight locks
        f = np.linspace(0, m - 1, 64)
        q = np.stack([np.interp(f, np.arange(m), q[:, i]) for i in range(3)], 1)
        s = np.interp(f, np.arange(m), s)
        m, n = 64, 64 + k
    c = np.concatenate([p, q])
    c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4
    c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4
    g = np.r_[np.zeros(k), smooth(0, 0.35, s)]
    th = np.r_[np.zeros(k), s * length] / 0.105 * 2 * np.pi / 2
    tan = np.stack([np.cos(ang), 0, -np.sin(ang)])
    rd = np.stack([np.sin(ang), 0, np.cos(ang)])
    c += (np.sin(th + phase) * wave * g)[:, None] * tan + (np.cos(th + phase) * wave * 0.6 * g)[:, None] * rd
    if curl:
        th = np.r_[np.zeros(k), s] * turns * 2 * np.pi + phase
        c += (np.sin(th) * curl * g)[:, None] * tan + ((np.cos(th) + 0.6) * curl * g)[:, None] * rd
    return lock(c, w, out=np.stack([np.sin(ang) * np.ones(n), np.r_[np.linspace(1, 0.1, k), np.zeros(m)], np.cos(ang) * np.ones(n)], 1), thick=0.34 if not curl else 0.42)


def swept(ph0, tgt, w, off, el0=None, n=18, bulge=0.006, start=None):
    """A lock combed from the hairline to a gathering point (ponytail, bun)."""
    a = scalp(ph0, hairline(ph0) if el0 is None else el0) - C if start is None else np.asarray(start, float)
    a /= np.linalg.norm(a)
    b = tgt / np.linalg.norm(tgt)
    om = np.arccos(np.clip(a @ b, -1, 1))
    t = np.linspace(0, 1, n)[:, None]
    d = (np.sin((1 - t) * om) * a + np.sin(t * om) * b) / np.sin(om)
    ph, el = np.arctan2(d[:, 0], d[:, 2]), np.arcsin(np.clip(d[:, 1], -1, 1))
    c = scalp(ph, el, off * smooth(-0.15, 0.2, t[:, 0]) + bulge * np.sin(t[:, 0] * np.pi) + 0.004 * t[:, 0])
    s = t[:, 0]
    r = w * (0.8 + 0.2 * smooth(0, 0.25, s)) * (1 - 0.45 * smooth(0.6, 1, s))
    return tube(c, r, 8, flat=0.36, up=c - C)


def flow(p, t, uv):
    """Per-vertex strand direction (growth of v along the surface), for hair highlights."""
    e1, e2 = p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]
    d1, d2 = uv[t[:, 1]] - uv[t[:, 0]], uv[t[:, 2]] - uv[t[:, 0]]
    g = (e2 * d1[:, :1] - e1 * d2[:, :1]) * np.sign(d1[:, :1] * d2[:, 1:] - d2[:, :1] * d1[:, 1:])
    out = np.zeros_like(p)
    for k in range(3):
        np.add.at(out, t[:, k], g)
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)


class Style:
    def __init__(self):
        self.parts = []

    def add(self, part, sway=None, w=None):
        self.parts.append((part, sway, w))

    def write(self, path, name, extras=None, acc=()):
        P, T, U, S, W, R, G, o = [], [], [], [], [], [], [], 0
        for i, (q, sw, w) in enumerate(self.parts):
            p, t = q[0], q[1]
            P.append(p); T.append(t + o); o += len(p)
            U.append(q[2] if len(q) > 2 else np.zeros((len(p), 2)))
            hang = smooth(1.56, 1.2, p[:, 1])
            S.append(hang * 0.9 if sw is None else np.broadcast_to(sw, len(p)))
            if w is None:
                c = 0.8 * smooth(1.50, 1.30, p[:, 1])
                w = bone_mix(len(p), head=1 - c, chest=c)
            W.append(w)
            R.append(np.full(len(p), (i * 0.618) % 1))
            G.append(flow(p, t, U[-1]))
        p = np.concatenate(P)
        t = np.concatenate(T)
        cat = np.concatenate
        m = Mesh("hair", p, t, cat(W), uv=cat(U), material="hair", morphs={"district": district(p)},
                 attrs={"sway": cat(S), "lock": cat(R), "flow": cat(G), "cov": np.stack([p[:, 1], np.full(len(p), -0.25)], 1)}, extras={"zone": 0})
        return write_glb(path, [m, *acc], {"id": name, **(extras or {})})


def curtain(st, length, w=0.017, part=0.012, layers=2, count=30, seed=1, lvar=0.12, **kw):
    rng = np.random.default_rng(seed)
    st.add(cap(0.008))
    for L in range(layers):
        N = count
        for i in range(N):
            ph = (i + 0.5 * (L % 2) + rng.uniform(-0.15, 0.15)) / N * 2 * np.pi
            a = abs((ph + np.pi) % (2 * np.pi) - np.pi)
            sg = 1 if ph < np.pi else -1
            ln = length * (1 - rng.uniform(0, lvar) - 0.10 * L)
            st.add(hanging(ph, part * sg, ln, w * rng.uniform(0.85, 1.2) * (1.15 if a < 1.2 else 1), 0.006 + 0.007 * L + rng.uniform(0, 0.004), phase=rng.uniform(0, 1.2) + a, **kw))


def pulled(st, tgt, count=34, w=0.0165, seed=2, off=0.007, bulge=0.005):
    rng = np.random.default_rng(seed)
    st.add(cap(0.007))
    for i in range(count):
        st.add(swept((i + rng.uniform(-0.2, 0.2)) / count * 2 * np.pi, tgt, w * rng.uniform(0.9, 1.15), off + rng.uniform(0, 0.0025), bulge=bulge))


def from_parting(st, tgt, count=13, w=0.0175, off=0.008):
    """Locks combed from the centre parting (front hairline over the crown to the nape)."""
    for e in np.linspace(0.52, np.pi + 0.7, count):
        st.add(swept(0, tgt, w, off, start=[0.004 * np.sign(tgt[0]), np.sin(e), np.cos(e)]))


def knot(st, c, R, axis, count=13, w=0.013, seed=3, squash=0.8):
    """Coiled bun of wrapped locks."""
    rng = np.random.default_rng(seed)
    z = axis / np.linalg.norm(axis)
    x = np.cross([0, 1.0, 0.01], z); x /= np.linalg.norm(x)
    y = np.cross(z, x)
    p, t = sphere(np.zeros(3), R * 0.86, 20, 12)
    p = p @ np.stack([x, y, z * squash]) + c
    st.add((p, t, np.stack([np.zeros(len(p)), np.linspace(0, 1, len(p))], 1)), 0.0)
    for i in range(count):
        s = np.linspace(0, 1, 26)
        lat = -0.5 + 1.75 * (i / count) + 0.2 * np.sin(s * 3)
        a = i * 2.4 + s * (3.4 + rng.uniform(-0.4, 0.4))
        lat = np.clip(lat, -0.5, 1.42)
        q = np.stack([np.cos(lat) * np.cos(a), np.cos(lat) * np.sin(a), np.sin(lat) * squash], 1) * R
        q = q @ np.stack([x, y, z])
        r = w * np.sin(np.clip(s * 1.0, 0.02, 0.98) * np.pi) ** 0.5
        st.add(tube(q + c, r, 8, flat=0.45, up=q), 0.0)


def tail(st, c, d, length, count=20, w=0.016, wave=0.01, R=0.03, seed=4, curl=0.0, turns=5, rest=0.02):
    """Ponytail: a fountain of locks from a point."""
    rng = np.random.default_rng(seed)
    for i in range(count):
        a = i * 2.399
        rr = R * np.sqrt((i + 0.5) / count)
        o = np.array([np.cos(a), 0.0, np.sin(a)])
        n = 30
        s = np.linspace(0, 1, n)
        ln = length * rng.uniform(0.86, 1)
        up = smooth(0, 0.22, s) * 1.0
        q = c + d * (0.055 * np.sin(np.clip(s / 0.36, 0, 1) * np.pi / 2))[:, None] + o * (rr * (0.25 + 1.5 * smooth(0, 0.35, s)) * (1 - 0.45 * smooth(0.6, 1, s)))[:, None]
        q[:, 1] -= ln * np.maximum(s - 0.1, 0) ** 1.25 / 0.9 ** 1.25
        for j in range(n):  # rest on the back / shoulders
            ang = np.arctan2(q[j, 0], q[j, 2])
            need = body_clear(q[j, 1], ang, rest + 0.012 * (i % 3))
            r = np.hypot(q[j, 0], q[j, 2])
            if r < need:
                q[j, [0, 2]] *= need / r
        q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
        th = s * ln / 0.11 * np.pi + rng.uniform(0, 1.0)
        q[:, 0] += np.sin(th) * wave * up
        q[:, 2] += np.cos(th) * wave * 0.5 * up
        if curl:
            th = s * turns * 2 * np.pi + rng.uniform(0, 6)
            q[:, 0] += np.sin(th) * curl * up
            q[:, 2] += np.cos(th) * curl * up
        out = o * 1.0 + d * 0.3
        p = lock(q, w * rng.uniform(0.85, 1.2), out=np.tile(out, (n, 1)), root=0.5, thick=0.45)
        pp = p[0]
        c2 = 0.55 * smooth(1.45, 1.2, pp[:, 1])
        st.add(p, smooth(0.0, 1.0, np.repeat(s, 8)) * 1.3, bone_mix(len(pp), head=1 - c2, chest=c2))


def tie(c, d, r, R=0.019, kind="satin", zone=1):
    """Scrunchie / band around a gathering point."""
    d = d / np.linalg.norm(d)
    x = np.cross([0, 0, 1.0], d) if abs(d[2]) < 0.9 else np.cross([1.0, 0, 0], d)
    x /= np.linalg.norm(x); y = np.cross(d, x)
    a = np.linspace(0, 2 * np.pi, 36, endpoint=False)
    rr = R + 0.0015 * np.sin(a * 12)
    q = c + np.cos(a)[:, None] * rr[:, None] * x + np.sin(a)[:, None] * rr[:, None] * y
    p, t, uv = tube(q, r * (1 + 0.15 * np.sin(a * 12)), 8, closed=True)
    return Mesh("tie", p, t, "head", material=kind, morphs={"district": district(p)}, attrs={"sway": np.zeros(len(p)), "cov": np.stack([p[:, 1], np.full(len(p), -0.25)], 1)}, extras={"zone": zone, "tri": 1})


def fringe(st, count=11, w=0.0135, y_end=1.652, seed=5, span=52):
    """Soft bangs."""
    rng = np.random.default_rng(seed)
    for i in range(count):
        u = (i + 0.5) / count * 2 - 1
        ph = np.radians(u * span)
        t = np.linspace(0, 1, 14)
        el0, el1 = 1.0, np.arcsin((y_end - C[1] - 0.012 * abs(u) ** 2) / 0.115)
        c = scalp(ph * (0.55 + 0.45 * t) + 0.12 * t, el0 + (el1 - el0) * t, 0.012 + 0.008 * np.sin(t * np.pi) + 0.003 * (i % 2))
        st.add(lock(c, w * rng.uniform(0.9, 1.15), taper=0.7, thick=0.3), 0.0)


# ---------------------------------------------------------------- the collection
def build(out):
    sizes = {}

    def save(st, name, acc=(), **ex):
        sizes[name] = st.write(f"{out}/{name}.glb", name, ex, acc)
    s = Style(); curtain(s, 0.50, w=0.0185, wave=0.013, count=30, spread=0.035, seed=11); save(s, "storybook-waves")
    s = Style(); curtain(s, 0.62, w=0.0175, count=34, spread=0.012, seed=12, part=0.0, lvar=0.05); save(s, "sleek-long")
    s = Style(); curtain(s, 0.13, w=0.018, count=30, spread=0.02, end_in=0.035, seed=13, lvar=0.08); fringe(s); save(s, "city-bob")

    s = Style()  # royal ringlets: crown pulled back, ringlets behind
    curtain(s, 0.40, w=0.0175, count=30, curl=0.0125, turns=5.5, spread=0.035, seed=14, drape=100, lvar=0.2)
    back = np.array([0, 0.55, -0.85])
    for i, a in enumerate(np.linspace(-1.75, 1.75, 17)):
        s.add(swept(a, back, 0.0165, 0.016, bulge=0.008))
    save(s, "royal-ringlets")

    d = np.array([0, 0.62, -0.78])
    s = Style(); pulled(s, d); c = scalp(np.pi, np.arcsin(0.62), 0.028); knot(s, c, 0.042, d); save(s, "prima-bun", [tie(c - d * 0.02, d, 0.0055, 0.036)])

    d = np.array([0, 0.86, -0.51])
    s = Style(); pulled(s, d); c = scalp(np.pi, np.arcsin(0.86), 0.012); tail(s, c, d, 0.62, wave=0.012, count=24, R=0.036); save(s, "star-ponytail", [tie(c + d * 0.012, d, 0.007, 0.021)])

    s = Style()  # braid over the shoulder
    d = np.array([0.35, -0.35, -0.87]); pulled(s, d, off=0.008, bulge=0.012)
    for i in range(16):
        s.add(swept((i + 0.5) / 16 * 2 * np.pi, d, 0.02, 0.010, el0=1.0, bulge=0.01))
    k = np.linspace(0, 1, 90)
    a0 = scalp(np.arctan2(d[0], d[2]), np.arcsin(d[1] / np.linalg.norm(d)), 0.01)
    path = np.array([a0, a0 + [0.03, -0.05, 0.0], [0.108, 1.475, -0.005], [0.122, 1.41, 0.085], [0.108, 1.32, 0.150], [0.095, 1.22, 0.165], [0.090, 1.10, 0.140]])
    from scipy.interpolate import CubicSpline
    cs = CubicSpline(np.linspace(0, 1, len(path)), path)(k)
    from geom import frames
    t, n, b = frames(cs)
    for j in range(3):
        th = k * 2 * np.pi * 5.5 + j * 2 * np.pi / 3
        e = 1 - 0.45 * k
        q = cs + n * (np.sin(2 * th) * 0.0062 * e)[:, None] + b * (np.sin(th) * 0.0155 * e)[:, None]
        r = 0.0135 * e * (0.6 + 0.4 * smooth(0, 0.1, k))
        s.add(tube(q, r, 9, flat=0.8), np.repeat(k, 9) ** 2 * 0.8)
    q = cs[-1] + np.stack([0 * k[:20], -np.linspace(0, 0.07, 20), 0 * k[:20]], 1)
    for j in range(5):
        s.add(lock(q + np.array([np.cos(j * 1.25), 0, np.sin(j * 1.25)]) * np.linspace(0.002, 0.007, 20)[:, None], 0.007, thick=0.6), 0.9)
    save(s, "woodland-braid", [tie(cs[-1], np.array([0, -1.0, 0]), 0.0045, 0.0085)])

    s = Style()  # rounded coils
    s.add(cap(0.026))
    rng = np.random.default_rng(6)
    N = 330
    for i in range(N):
        el = np.arcsin(1 - 1.75 * (i + 0.5) / N); ph = i * 2.39996
        if el < hairline(ph) - 0.02:
            continue
        front = smooth(0.3, 1.0, np.cos(ph)) * smooth(0.75, 0.45, el)
        c = scalp(ph, el, (0.043 + rng.uniform(-0.006, 0.010)) * (1 - 0.55 * front))
        o = c - C; o /= np.linalg.norm(o)
        th = np.linspace(0, 2 * np.pi * 1.9, 18)
        x = np.cross(o, rng.normal(size=3)); x /= np.linalg.norm(x); y = np.cross(o, x)
        r = 0.0125 * (1 - 0.25 * th / th[-1])
        q = c + np.cos(th)[:, None] * x * r[:, None] + np.sin(th)[:, None] * y * r[:, None] + o * np.linspace(-0.012, 0.012, 18)[:, None]
        s.add(tube(q, 0.0072 * np.sin(np.linspace(0.25, np.pi - 0.2, 18)) ** 0.5, 6), 0.12)
    save(s, "cloud-coils")

    s = Style()  # space buns
    d1 = np.array([0.72, 0.68, -0.12]); d1 /= np.linalg.norm(d1)
    s.add(cap(0.007))
    rng = np.random.default_rng(8)
    acc = []
    for sg in (1, -1):
        dd = d1 * [sg, 1, 1]
        for i in range(15):
            a = (i + 0.5) / 15 * np.pi
            s.add(swept(sg * a, dd, 0.0175, 0.007 + rng.uniform(0, 0.002)))
        from_parting(s, dd)
        c = scalp(np.arctan2(dd[0], dd[2]), np.arcsin(dd[1]), 0.026)
        knot(s, c, 0.037, dd, seed=9)
        acc.append(tie(c - dd * 0.02, dd, 0.005, 0.031))
    save(s, "space-buns", acc)

    s = Style()  # wavy pigtails
    d1 = np.array([0.93, 0.12, -0.34]); d1 /= np.linalg.norm(d1)
    s.add(cap(0.007)); acc = []
    for sg in (1, -1):
        dd = d1 * [sg, 1, 1]
        for i in range(15):
            s.add(swept(sg * (i + 0.5) / 15 * np.pi, dd, 0.0175, 0.007))
        from_parting(s, dd)
        c = scalp(np.arctan2(dd[0], dd[2]), np.arcsin(dd[1]), 0.012)
        tail(s, c, dd, 0.40, count=14, wave=0.013, R=0.028, seed=10, rest=0.03)
        acc.append(tie(c + dd * 0.01, dd, 0.006, 0.018))
    fringe(s, count=9, span=44)
    save(s, "pop-pigtails", acc)
    return sizes
