"""Hairstyles built from overlapping sculpted locks, the way early-2000s CG hair was
modelled. Every style is original and generated here."""
import numpy as np
from scipy.ndimage import gaussian_filter

from geom import (_AX, bone_mix, finish, grid_tris, hull_ring, merge, normals, ray, smooth, sphere, tube)
from gltfio import Mesh, write_glb
from mhbase import BI, BONE_NAMES, COV, HEAD_J, V, VM, district

C = np.array([0, HEAD_J[1] + 0.054, 0.035])  # scalp centre
NP, NE = 72, 40
_ph = np.linspace(0, 2 * np.pi, NP, endpoint=False)
_el = np.linspace(-0.9, np.pi / 2, NE)


def direction(ph, el):
    return np.stack([np.sin(ph) * np.cos(el), np.sin(el), np.cos(ph) * np.cos(el)], -1)


def _scalp_table():
    from scipy.spatial import cKDTree
    head = V[VM["body"]]
    head = head[(head[:, 1] > HEAD_J[1] - 0.06) & (np.abs(head[:, 0]) < 0.0905)]  # drop the ears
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


HAIR_Y = 1.704  # where the hairline crosses the middle of the forehead
_front = 0.45
_part = 0.425  # the parting starts at the peak of the hairline


_HL = [(0, _front), (18, 0.445), (36, 0.40), (50, 0.30), (60, 0.16), (68, -0.02), (75, -0.20), (84, -0.30), (100, -0.30), (118, -0.45), (145, -0.68), (180, -0.74)]
_HL_AZ = np.linspace(0, 180, 181)
_HL_EL = np.interp(_HL_AZ, *np.array(_HL).T)
_HL_EL = np.convolve(np.pad(_HL_EL, 9, mode="edge"), np.hanning(21)[1:-1] / np.hanning(21).sum(), mode="valid")


def hairline(ph):
    """Elevation of the hairline by azimuth (radians)."""
    a = np.abs((np.asarray(ph) + np.pi) % (2 * np.pi) - np.pi)
    d = np.degrees(a)
    s = np.degrees((np.asarray(ph) + np.pi) % (2 * np.pi) - np.pi)
    grow = 0.010 * np.sin(s * 0.31 + 1) + 0.007 * np.sin(s * 0.73) + 0.005 * np.sin(s * 1.37 + 2)  # it never grows in a ruled line
    return np.interp(d, _HL_AZ, _HL_EL) - 0.030 * np.exp(-(d / 9) ** 2) - 0.035 * np.exp(-((d - 57) / 9) ** 2) + grow * smooth(78, 60, d)


def cap(off=0.0006):
    """Close-fitting under-layer so no scalp shows."""
    nu, nv = 72, 18
    ph = np.linspace(0, 2 * np.pi, nu, endpoint=False)
    t = np.linspace(0, 1, nv)
    PH, TT = np.meshgrid(ph, t, indexing="ij")
    el = np.pi / 2 - (np.pi / 2 - hairline(PH) - 0.022) * TT
    p = scalp(PH, el, off * (1 - smooth(0.85, 1.0, TT))).reshape(-1, 3)
    uv = np.stack([PH * 9, np.minimum((1 - TT) * 1.2, 0.30)], -1).reshape(-1, 2)
    return p, grid_tris(nu, nv, True)[:, ::-1], uv


def noise1(x, seed=0):
    """Smooth 1-D value noise in -1..1."""
    x = np.asarray(x, float)
    i = np.floor(x).astype(int)
    r = np.random.default_rng(seed).uniform(-1, 1, 512)
    f = x - i
    f = f * f * (3 - 2 * f)
    return r[i % 512] * (1 - f) + r[(i + 1) % 512] * f


def arcs(a, b, t):
    """Great-circle paths between two sets of directions -> (lines, samples, 3)."""
    a = a / np.linalg.norm(a, axis=1, keepdims=True)
    b = b / np.linalg.norm(b, axis=1, keepdims=True)
    om = np.arccos(np.clip((a * b).sum(1), -0.9999, 0.9999))[:, None, None]
    t = t[None, :, None]
    return (np.sin((1 - t) * om) * a[:, None] + np.sin(t * om) * b[:, None]) / np.sin(om)


def on_scalp(d, off):
    return scalp(np.arctan2(d[..., 0], d[..., 2]), np.arcsin(np.clip(d[..., 1], -1, 1)), off)


X0, Y0, Y1, NX, NY = 0.25, 0.80, 1.56, 50, 44


def _drape():
    """How far the bare torso reaches backwards and forwards at each (x, y): hair falls
    straight down and rests on that surface. The game repeats this live with clothes on."""
    p = V[VM["body"]]
    p = p[(p[:, 1] > Y0 - 0.03) & (p[:, 1] < Y1 + 0.02) & (COV[VM["body"], 1] < 0.62)]
    T = np.zeros((2, NY, NX))
    u, v = (p[:, 0] + X0) / (2 * X0) * NX - 0.5, (p[:, 1] - Y0) / (Y1 - Y0) * NY - 0.5
    for a in (0, 1):
        for b in (0, 1):
            i, j = np.floor(u).astype(int) + a, np.floor(v).astype(int) + b
            ok = (i >= 0) & (i < NX) & (j >= 0) & (j < NY)
            np.maximum.at(T[0], (j[ok], i[ok]), p[ok, 2])
            np.maximum.at(T[1], (j[ok], i[ok]), -p[ok, 2])
    dy, dx = (Y1 - Y0) / NY, 2 * X0 / NX
    for j in range(NY - 2, -1, -1):
        T[:, j] = np.maximum(T[:, j], T[:, j + 1] - 0.7 * dy)
    for j in range(1, NY):
        T[:, j] = np.maximum(T[:, j], T[:, j - 1] - 0.9 * dy)
    for i in range(1, NX):
        T[..., i] = np.maximum(T[..., i], T[..., i - 1] - 0.9 * dx)
    for i in range(NX - 2, -1, -1):
        T[..., i] = np.maximum(T[..., i], T[..., i + 1] - 0.9 * dx)
    return T


DRAPE = _drape()


def drape(x, y, back=True):
    """Distance the torso reaches at (x, y), backwards or forwards (always positive-out)."""
    from scipy.ndimage import map_coordinates
    x, y = np.broadcast_arrays(x, y)
    g = [np.clip((y - Y0) / (Y1 - Y0) * NY - 0.5, 0, NY - 1), np.clip((x + X0) / (2 * X0) * NX - 0.5, 0, NX - 1)]
    return map_coordinates(DRAPE[int(back)], g, order=1) * (1 - smooth(Y1 - 0.05, Y1, y))


def sheet(L, v0=0.0, v1=1.0, flip=False, wrap=False, shade=1.0):
    """Surface through neighbouring strand lines (lines, samples, 3). u counts centimetres
    across the strands, v runs root to tip, so the shader can draw fine hair along it."""
    n, m = L.shape[:2]
    k = int(np.argmax(np.linalg.norm(np.diff(L, axis=0), axis=2).sum(0)))
    u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L[:, k], axis=0), axis=1))] * 100
    # v0 may differ per line: a parting is crisp, a forehead fades out in fine hairs
    vv = np.broadcast_to(np.asarray(v0, float), n)[:, None]
    uv = np.stack([np.repeat(u, m), (vv + (v1 - vv) * np.linspace(0, 1, m)).reshape(-1)], 1)
    t = grid_tris(n, m, wrap)
    return L.reshape(-1, 3), t[:, ::-1] if flip else t, uv, shade


def comb(side, length, n=60, off=0.012, layer=0, seed=1, az=(118, 181), q0=0.0, q1=1.0, wave=0.0, wl=0.17, lift=0.010, lvar=0.03, end_in=0.0,
         spread=0.35, clump=0.0022, leave=(-0.10, -0.42), taper_out=0.0, crown=2.55, back=True, depth=0.010, forward=0.0, fan=None):
    """Loose hair on one side: combed from the centre parting over the crown, then falling
    straight down and resting on the back (or the chest) as one soft mass.
    q0..q1: which stretch of the parting, 0 forehead .. 1 back of the crown."""
    k, m = 22, 40
    q = np.linspace(0, 1, n)
    e = _part - 0.01 * layer + (crown - _part) * (q0 + (q1 - q0) * q)
    a = np.stack([np.full(n, 0.012 * side), np.sin(e), np.cos(e)], 1)
    A = np.radians(az[0] + (az[1] - az[0]) * q ** 0.9) * side
    t = np.linspace(0, 1, k)
    d = arcs(a, direction(A, leave[0] + (leave[1] - leave[0]) * smooth(0, 1, q)), t)
    grooves = noise1(q * n * 0.21, seed) + 0.6 * noise1(q * n * 0.55, seed + 1)
    rise = lift * np.sin(t * np.pi) ** 0.7 * smooth(0.0, 0.14, q)[:, None] + min(lift, 0.006) * np.sin(np.clip(t * 1.6, 0, 1) * np.pi)
    edge = smooth(-0.01, 0.05, q)[:, None]  # the front edge rolls down on to the skin
    c = on_scalp(d, 0.0015 + (off * smooth(0, 0.12, t) + rise) * (0.35 + 0.65 * edge) + clump * grooves[:, None] * smooth(0.05, 0.5, t))
    end = c[:, -1]
    s = np.linspace(0, 1, m + 1)[1:]
    ln = length * (1 - lvar * (0.5 + 0.5 * noise1(q * n * 0.4, seed + 2)) - 0.035 * layer) * (1 - taper_out * (1 - q) ** 1.5)
    fall = s[None] * ln[:, None]
    y = end[:, 1:2] - fall
    g = smooth(0.0, 0.16, fall)
    ph = 2 * np.pi * fall / wl + 2.4 * noise1(q * 4.3, seed + 3)[:, None] + 0.6 * layer
    x = end[:, :1] * (1 + spread * smooth(0.04, 0.34, fall)) + side * (0.004 * layer) + wave * g * np.sin(ph)
    if fan:  # spread across the chest as one wide sweep instead of a rope
        k2 = smooth(0.0, 0.15, fall)
        x = x * (1 - k2) + (side * (fan[0] + (fan[1] - fan[0]) * q[:, None]) + wave * g * np.sin(ph) + side * 0.004 * layer) * k2
    if back:
        x = x + side * 0.010 * smooth(0.10, 0.3, fall) * (1 - q)[:, None]
    sg = -1 if back else 1
    out = sg * end[:, 2:] - 0.010 * smooth(0, 0.12, fall) * back + forward * smooth(0, 0.14, fall)
    rest = depth + 0.0045 * (2 - layer) + (clump * 1.5 * grooves)[:, None] + wave * 0.8 * g * (np.cos(ph) + 0.7)
    body = drape(x, y, back)
    z = np.where(y < Y1, np.maximum(out + clump * grooves[:, None], body + rest), out + clump * grooves[:, None])
    for i in range(m - 2, -1, -1):
        z[:, i] = np.maximum(z[:, i], z[:, i + 1] - 1.0 * (fall[:, i + 1] - fall[:, i]))
    z = gaussian_filter(z, (0.8, 1.2), mode="nearest")
    if end_in:
        x = x - side * end_in * smooth(0.45, 1, s)
        z = z - end_in * smooth(0.45, 1, s) * np.abs(np.cos(A))[:, None]
    L = np.concatenate([c, np.stack([x, y, sg * z], -1)], 1)
    for _ in range(4):
        L[:, k - 6:k + 6] = (L[:, k - 7:k + 5] + 2 * L[:, k - 6:k + 6] + L[:, k - 5:k + 7]) / 4
    return sheet(L, v0=0.060, flip=side > 0, shade=1 - 0.28 * layer)


def loose(st, length, layers=2, top=0.012, seed=1, **kw):
    st.add(cap())
    for side in (1, -1):
        for j in range(layers):
            st.add(comb(side, length, layer=j, off=top * (1 - 0.45 * j), seed=seed + 10 * j + (side > 0), **kw))


def swept_back(st, side, tgt, off=0.019, n=72, clump=0.0042, seed=5, e1=2.2, lift=0.017, v1=0.62):
    """Front hair combed from the parting, over the ear, and round to a clasp behind."""
    n0 = int(n * 0.55)  # strands rooted along the hairline from the ear up, then along the parting
    az = np.radians(np.linspace(80, 1.5, n0)) * side
    e = _part + (e1 - _part) * np.linspace(0, 1, n - n0 + 1)[1:]
    a = np.r_[direction(az, hairline(az)), np.stack([np.full(len(e), 0.004 * side), np.sin(e), np.cos(e)], 1)]
    q = np.linspace(0, 1, n)
    w = direction(np.radians(104 + 58 * q ** 0.9) * side, -0.02 + 0.62 * q)
    k = 18
    t = np.linspace(0, 1, k)
    d = np.concatenate([arcs(a, w, t), arcs(w, np.tile(tgt / np.linalg.norm(tgt), (n, 1)), t)[:, 1:]], 1)
    for _ in range(12):
        d[:, 1:-1] = (d[:, :-2] + 2 * d[:, 1:-1] + d[:, 2:]) / 4
    d /= np.linalg.norm(d, axis=2, keepdims=True)
    T = np.linspace(0, 1, d.shape[1])
    g = noise1(q * n * 0.23, seed) + 0.5 * noise1(q * n * 0.6, seed + 1)
    edge = smooth(-0.02, 0.07, q)[:, None]
    o = 0.0012 + (off * smooth(0, 0.10, T) + lift * np.sin(T * np.pi)) * (0.25 + 0.75 * edge) * (1 - 0.75 * smooth(0.62, 1, T)) + clump * g[:, None] * smooth(0.04, 0.3, T) * (1 - smooth(0.9, 1, T))
    L = on_scalp(d, o)
    st.add(sheet(L, v0=np.r_[np.full(n0, 0.036), np.full(n - n0, 0.060)], v1=v1, flip=side > 0))


def gathered(st, tgt, off=0.012, lift=0.009, n=128, clump=0.0028, seed=2):
    """All hair combed smoothly from the hairline to one point."""
    st.add(cap())
    ph = np.linspace(0, 2 * np.pi, n, endpoint=False)
    t = np.linspace(0, 1, 26)
    d = arcs(direction(ph, hairline(ph)), np.tile(tgt / np.linalg.norm(tgt), (n, 1)), t)
    g = noise1(np.arange(n) * 0.31, seed) + 0.5 * noise1(np.arange(n) * 0.8, seed + 1)
    g *= np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / 6)
    o = 0.0012 + off * smooth(0, 0.22, t) + lift * np.sin(t * np.pi) + clump * g[:, None] * smooth(0.04, 0.4, t)
    L = on_scalp(d, o)
    st.add(sheet(np.concatenate([L, L[:1]]), v1=0.7, flip=True))


def split_gather(st, tgt, off=0.012, lift=0.009, clump=0.0026, seed=2):
    """One side of a centre parting combed to a point (pigtails, space buns)."""
    side = np.sign(tgt[0])
    e = np.linspace(_part, np.pi + 0.68, 46)
    A = np.stack([np.full(46, 0.006 * side), np.sin(e), np.cos(e)], 1)
    az = np.radians(np.linspace(178, 1, 46)) * side
    B = direction(az, hairline(az))
    a = np.concatenate([A, B])
    n = len(a)
    t = np.linspace(0, 1, 22)
    d = arcs(a, np.tile(tgt / np.linalg.norm(tgt), (n, 1)), t)
    g = noise1(np.arange(n) * 0.31, seed) + 0.5 * noise1(np.arange(n) * 0.8, seed + 1)
    o = 0.0012 + off * smooth(0, 0.22, t) + lift * np.sin(t * np.pi) + clump * g[:, None] * smooth(0.04, 0.4, t)
    st.add(sheet(on_scalp(d, o), v0=np.r_[np.full(len(A), 0.055), np.full(len(B), 0.0)], v1=0.7, flip=side > 0))


def mass(c, r0, r1, n=44, clump=0.10, seed=4, tip=0.25, up=(0, 0, 1.0), flat=1.0, lvar=0.12, wave=0.0, wl=0.13, curl_phase=0.0):
    """A free-hanging bundle (ponytail, pigtail): strands around a centre curve."""
    from geom import frames
    m = len(c)
    t, N, B = frames(c)
    s = np.linspace(0, 1, m)
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    g = 1 + clump * (noise1(np.arange(n) * 0.36, seed) + 0.6 * noise1(np.arange(n) * 0.9, seed + 1))
    rad = (r0 + (r1 - r0) * smooth(0, 0.35, s)) * (1 - (1 - tip) * smooth(0.55, 1, s) ** 1.2)
    k = 1 - lvar * (0.5 + 0.5 * noise1(np.arange(n) * 0.5, seed + 2))
    L = np.zeros((n, m, 3))
    ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    w = wave * np.sin(2 * np.pi * ln / wl + curl_phase) * smooth(0.05, 0.3, s)
    for i in range(n):
        f = s * k[i] * (m - 1)
        cc = np.stack([np.interp(f, np.arange(m), (c + N * w[:, None])[:, j]) for j in range(3)], 1)
        L[i] = cc + (np.cos(a[i]) * N * flat + np.sin(a[i]) * B) * (rad * (g[i] ** smooth(0, 0.3, s)))[:, None]
    L = np.concatenate([L, L[:1]])
    return sheet(L, v0=0.05)


def ringlet(c, R, pitch, w, phase=0.0, per=14, shade=1.0, dirn=1):
    """A classic barrel curl: one flat ribbon of hair wound round its own axis."""
    from geom import frames
    ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    n = int(max(ln[-1] / pitch * per, 24))
    f = np.linspace(0, ln[-1], n)
    q = np.stack([np.interp(f, ln, c[:, j]) for j in range(3)], 1)
    t, N, B = frames(q)
    s = f / ln[-1]
    th = 2 * np.pi * f / pitch * dirn + phase
    rad = R * smooth(0.0, 0.22, s) * (1 - 0.45 * smooth(0.6, 1, s))
    o = np.cos(th)[:, None] * N + np.sin(th)[:, None] * B
    hw = w * (0.08 + 0.92 * smooth(0, 0.22, s)) * (1 - 0.75 * smooth(0.8, 1, s))
    K = np.linspace(-1, 1, 5)
    L = np.stack([q + o * (rad * (1 + 0.10 * (1 - k * k)))[:, None] + t * (hw * k)[:, None] for k in K])
    return sheet(L, v0=0.2, flip=dirn > 0, shade=shade)


def fall_line(x0, x1, y0, length, extra=0.018, n=40, z0=0.075):
    """Centre line for one ringlet: leaves the head and rests on the back."""
    s = np.linspace(0, 1, n)
    y = y0 - s * length
    x = x0 + (x1 - x0) * smooth(0, 0.7, s)
    z = np.maximum(z0 - 0.012 * s, drape(x, y) + extra)
    for i in range(n - 2, -1, -1):
        z[i] = max(z[i], z[i + 1] - 0.9 * (y[i] - y[i + 1]))
    return np.stack([x, y, -gaussian_filter(z, 1.5, mode="nearest")], 1)


def lock(c, w, thick=0.32, taper=0.68, root=0.75, out=None, sides=8):
    """One tapered lock. out: per-point outward direction, so the flat side lies on the head."""
    n = len(c)
    s = np.linspace(0, 1, n)
    r = w * np.minimum(root + (1 - root) * s / 0.2, 1) * (1 - smooth(taper, 1.0, s) * 0.94)
    if out is None:
        out = (c - C) * [1, 0.35, 1]
    return strands(tube(c, r, sides, flat=thick, up=out), w)


def strands(q, w):
    """Give a tube the centimetre-based strand coordinates used by the shader."""
    uv = np.array(q[2], float)
    uv[:, 0] = np.abs(uv[:, 0] * 2 - 1) * np.pi * w * 100
    uv[:, 1] = uv[:, 1] * 0.8
    return q[0], q[1], uv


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

    def add(self, part, sway=None, w=None, depth=None):
        """depth: centreline z per vertex, for hair that crosses the shoulder in one piece."""
        self.parts.append((part, sway, w, depth))

    def write(self, path, name, extras=None, acc=()):
        P, T, U, S, W, R, G, Z, o = [], [], [], [], [], [], [], [], 0
        for i, (q, sw, w, depth) in enumerate(self.parts):
            p, t = q[0], q[1]
            P.append(p); T.append(t + o); o += len(p)
            U.append(q[2] if len(q) > 2 else np.zeros((len(p), 2)))
            hang = smooth(1.56, 1.2, p[:, 1])
            S.append(hang * 0.9 if sw is None else np.broadcast_to(sw, len(p)))
            if w is None:
                c = 0.8 * smooth(1.50, 1.30, p[:, 1])
                w = bone_mix(len(p), head=1 - c, chest=c)
            W.append(w)
            R.append(np.full(len(p), q[3] if len(q) > 3 else 1.0))
            G.append(flow(p, t, U[-1]))
            Z.append(np.full(len(p), np.nan) if depth is None else depth)
        p = np.concatenate(P)
        t = np.concatenate(T)
        cat = np.concatenate
        # signed depth each strand keeps from the torso when clothes push it: + front, - back
        bk = p[:, 2] < 0.02
        z = np.where(bk, -p[:, 2] - drape(p[:, 0], p[:, 1], True), p[:, 2] - drape(p[:, 0], p[:, 1], False))
        rest = np.clip(z, 0.004, 0.045) * np.where(bk, -1, 1)
        # A braid must not be torn between front and back: it takes its side from its centreline, and
        # the push fades out (below 4 mm, see collider.ts) while it lies over the shoulder.
        zc = cat(Z); one = ~np.isnan(zc); zc = np.nan_to_num(zc)
        mag = np.clip(np.where(zc < 0.02, -p[:, 2] - drape(p[:, 0], p[:, 1], True), p[:, 2] - drape(p[:, 0], p[:, 1], False)), 0.004, 0.045)
        fade = np.where(zc < 0.02, smooth(-0.015, -0.055, zc), smooth(0.080, 0.135, zc))
        rest = np.where(one, np.where(zc < 0.02, -1, 1) * np.where(fade < 0.5, 0.008 * fade, 0.004 + (mag - 0.004) * (2 * fade - 1)), rest)
        m = Mesh("hair", p, t, cat(W), uv=cat(U), material="hair", morphs={"district": district(p)},
                 attrs={"sway": cat(S), "lock": cat(R), "flow": cat(G), "rest": rest, "cov": np.stack([p[:, 1], np.full(len(p), -0.25)], 1)}, extras={"zone": 0})
        return write_glb(path, [m, *acc], {"id": name, **(extras or {})})


def knot(st, c, R, axis, seed=3, squash=0.8, turns=1.35, n=64, clump=0.05):
    """Wound bun: strands spiral from the base to the centre."""
    z = axis / np.linalg.norm(axis)
    x = np.cross([0, 1.0, 0.01], z); x /= np.linalg.norm(x)
    y = np.cross(z, x)
    s = np.linspace(0, 1, 30)
    lat = -0.75 + (np.pi / 2 + 0.72) * s
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)[:, None] + turns * 2 * np.pi * s ** 1.3
    g = 1 + clump * (noise1(np.arange(n) * 0.25, seed) + 0.5 * noise1(np.arange(n) * 0.7, seed + 1))
    g = g * np.minimum(1, 0.94 + np.minimum(np.arange(n), n - np.arange(n)) / 40)
    r = R * (1 + (g[:, None] - 1) * np.cos(lat)) * (1 - 0.10 * np.exp(-((s - 0.62) / 0.05) ** 2))
    L = c + (np.cos(lat) * r * np.cos(a))[..., None] * x + (np.cos(lat) * r * np.sin(a))[..., None] * y + (np.sin(lat) * r * squash)[..., None] * z
    st.add(sheet(np.concatenate([L, L[:1]]), v0=0.1, v1=0.75), 0.0)


def tail(st, c, d, length, R=0.030, wave=0.010, wl=0.15, seed=4, rest=0.03, lean=0.0, tips=5):
    """Ponytail: arcs up out of the tie, then falls and rests on the back."""
    s = np.linspace(0, 1, 46)
    q = c + d * (0.062 * np.sin(np.clip(s / 0.30, 0, 1) * np.pi / 2))[:, None]
    q[:, 1] += 0.012 * np.sin(np.clip(s / 0.2, 0, 1) * np.pi) - length * np.maximum(s - 0.07, 0) ** 1.35 / 0.93 ** 1.35
    bk = d[2] < -0.2
    o = np.maximum(-q[:, 2] if bk else q[:, 2], np.where(q[:, 1] < Y1, drape(q[:, 0], q[:, 1], bk) + rest, -9))
    q[:, 2] = gaussian_filter(o, 2.0, mode="nearest") * (-1 if bk else 1)
    parts = [mass(q, 0.013, R, seed=seed, wave=wave, wl=wl, flat=1.0)]
    rng = np.random.default_rng(seed)
    for i in range(tips):  # a few loose strands break the outline
        a = i * 2.4
        w = np.array([np.cos(a), 0, np.sin(a)]) * R * 0.85
        parts.append(mass(q + w * smooth(0.02, 0.4, s)[:, None] * (1 - 0.3 * s[:, None]), 0.005, 0.0085, n=14, seed=seed + 7 + i, wave=wave * 1.5, wl=wl * rng.uniform(0.8, 1.1), curl_phase=a))
    for p in parts:
        y = p[0][:, 1]
        c2 = 0.55 * smooth(1.45, 1.2, y)
        st.add(p, smooth(0.0, 1.0, p[2][:, 1]) * 1.3, bone_mix(len(y), head=1 - c2, chest=c2))


def tie(c, d, r, R=0.019, kind="satin", zone=1):
    """Scrunchie / band around a gathering point."""
    d = d / np.linalg.norm(d)
    x = np.cross([0, 0, 1.0], d) if abs(d[2]) < 0.9 else np.cross([1.0, 0, 0], d)
    x /= np.linalg.norm(x); y = np.cross(d, x)
    a = np.linspace(0, 2 * np.pi, 36, endpoint=False)
    rr = R + 0.0015 * np.sin(a * 12)
    q = c + np.cos(a)[:, None] * rr[:, None] * x + np.sin(a)[:, None] * rr[:, None] * y
    p, t, uv = tube(q, r * (1 + 0.15 * np.sin(a * 12)), 8, closed=True)
    low = float(smooth(1.50, 1.30, c[1])); w = bone_mix(len(p), head=1 - .8 * low, chest=.8 * low)  # a tie at the end of a plait swings with the plait
    return Mesh("tie", p, t, w, material=kind, morphs={"district": district(p)}, attrs={"sway": np.full(len(p), .82 * low), "cov": np.stack([p[:, 1], np.full(len(p), -0.25)], 1)}, extras={"zone": zone, "tri": 1})


def fringe(st, y_end=1.655, seed=5, span=54, sweep=0.16):
    """Soft side-swept bangs, one feathered sheet."""
    n = 46
    u = np.linspace(-1, 1, n)
    t = np.linspace(0, 1, 18)
    y1 = y_end - 0.010 * np.abs(u) ** 2 + 0.003 * noise1(np.arange(n) * 0.4, seed)
    el1 = np.arcsin(np.clip((y1 - C[1]) / 0.115, -1, 1))[:, None]
    ph = np.radians(u * span)[:, None] * (0.45 + 0.55 * t) + sweep * t ** 2
    g = noise1(np.arange(n) * 0.33, seed + 1)[:, None]
    L = scalp(ph, 1.05 + (el1 - 1.05) * t, 0.014 + 0.010 * np.sin(t * np.pi) - 0.006 * t + 0.0016 * g * t)
    st.add(sheet(L, flip=True), 0.0)


def wisps(st, seed=3, long=0.085, only=None):
    """Loose fine locks at the temples that curl in front of the ear, and short ones along the forehead."""
    rng = np.random.default_rng(seed)
    s = np.linspace(0, 1, 26)
    for sd in (1, -1):
        for az, ln, r, out in ((66, long, 0.0042, 0.010), (71, long * 0.72, 0.0032, 0.006), (60, long * 0.50, 0.0026, 0.007)):
            az = az + rng.uniform(-2, 2); ln = ln * rng.uniform(0.85, 1.15)
            a = scalp(np.radians(az) * sd, hairline(np.radians(az)) + 0.10, 0.007)
            c = a + np.stack([sd * (out * np.sin(s * np.pi * 0.9) - 0.004 * s), -ln * s, 0.010 * np.sin(s * np.pi) - 0.006 * s + 0.0045 * np.sin(s * 7 + az)], 1)
            c[:, 0] += sd * 0.0035 * np.sin(s * 8 + az) * s
            skin = scalp(np.arctan2(c[:, 0] - C[0], c[:, 2] - C[2]), np.arcsin(np.clip((c[:, 1] - C[1]) / np.linalg.norm(c - C, axis=1), -1, 1)), 0.0045)
            far = np.linalg.norm(c - C, axis=1) < np.linalg.norm(skin - C, axis=1)
            c[far] = skin[far]
            for i in range(3):
                c[:, i] = gaussian_filter(c[:, i], 1.2, mode="nearest")
            st.add(lock(c, r, thick=0.55), 0.55 * s.repeat(1).mean() * 0.6)


def plait(st, path, turns=5.5, size=1.0, taper=0.45, side_depth=True, end=0.07, sway=0.8):
    """Three strands woven along a path; returns where to tie it."""
    from scipy.interpolate import CubicSpline
    from geom import frames
    n_ = max(int(turns * 16), 60)
    k = np.linspace(0, 1, n_)
    cs = CubicSpline(np.linspace(0, 1, len(path)), path)(k)
    t, n, b = frames(cs)
    dp = np.repeat(cs[:, 2], 9) if side_depth else None
    for j in range(3):
        th = k * 2 * np.pi * turns + j * 2 * np.pi / 3
        e = (1 - taper * k) * size
        q = cs + n * (np.sin(2 * th) * 0.0062 * e)[:, None] + b * (np.sin(th) * 0.0155 * e)[:, None]
        st.add(strands(tube(q, 0.0135 * e * (0.6 + 0.4 * smooth(0, 0.1, k)), 9, flat=0.8), 0.0135 * size), np.repeat(k, 9) ** 2 * sway, depth=dp)
    if end:
        q = cs[-1] + np.stack([0 * k[:20], -np.linspace(0, end, 20), 0 * k[:20]], 1)
        for j in range(5):
            st.add(lock(q + np.array([np.cos(j * 1.25), 0, np.sin(j * 1.25)]) * np.linspace(0.002, 0.007, 20)[:, None] * size, 0.007 * size, thick=0.6), 0.9)
    return cs[-1]


def coil(st, c, o, rng, r0=0.0125, thick=0.0072, sway=0.12):
    """One springy curl standing on the point c, facing o."""
    th = np.linspace(0, 2 * np.pi * 1.9, 18)
    x = np.cross(o, rng.normal(size=3)); x /= np.linalg.norm(x); y = np.cross(o, x)
    r = r0 * (1 - 0.25 * th / th[-1])
    q = c + np.cos(th)[:, None] * x * r[:, None] + np.sin(th)[:, None] * y * r[:, None] + o * np.linspace(-0.012, 0.012, 18)[:, None]
    st.add(strands(tube(q, thick * np.sin(np.linspace(0.25, np.pi - 0.2, 18)) ** 0.5, 6), 0.007), sway)


def second_season(save):
    clasp = np.array([0, 0.42, -0.90])

    s = Style()  # hip-length waves, heavy in front of both shoulders
    loose(s, 0.74, seed=71, lvar=0.10, q0=0.18, az=(100, 181), spread=0.55, lift=0.015, wave=0.022, wl=0.20, layers=3, taper_out=0.10)
    for sd in (1, -1):
        for j in (0, 1, 2):
            s.add(comb(sd, 0.60 - 0.05 * j, n=52, seed=80 + sd + 4 * j, layer=j, q0=0.0, q1=0.46, az=(64, 118), leave=(0.02, -0.14), back=False, forward=0.034, fan=(0.066, 0.158), clump=0.0026, lift=0.013,
                       wave=0.020, wl=0.19, lvar=0.12, depth=0.013))
    wisps(s, 13, 0.11); save(s, "mermaid-waves")

    s = Style()  # shoulder length, ends flicked out
    loose(s, 0.235, seed=72, lvar=0.03, az=(70, 181), leave=(0.0, -0.32), end_in=-0.045, spread=0.12, lift=0.020, layers=2, forward=0.004); fringe(s, seed=9, sweep=0.55, y_end=1.650)
    save(s, "flick-bob")

    s = Style()  # half tied up high, the rest poker straight
    loose(s, 0.56, seed=73, lvar=0.03, q0=0.24, az=(88, 181), spread=0.30, lift=0.010, clump=0.0014)
    for sd in (1, -1):
        swept_back(s, sd, np.array([0.03 * sd, 0.86, -0.50]), off=0.022, lift=0.018, seed=94 + sd)
    d = np.array([0, 0.86, -0.51]); c = scalp(np.pi, np.arcsin(0.86), 0.018)
    tail(s, c, d, 0.42, R=0.036, wave=0.010, seed=14); wisps(s, 14, 0.09)
    save(s, "half-up", [tie(c + d * 0.010, d, 0.0065, 0.016)])

    s = Style(); s.add(cap()); acc = []  # two plaits over the shoulders
    for sg in (1, -1):
        dd = np.array([0.86 * sg, -0.36, -0.36]); dd /= np.linalg.norm(dd)
        split_gather(s, dd, seed=28 + sg)
        a0 = scalp(np.arctan2(dd[0], dd[2]), np.arcsin(dd[1]), 0.008)
        e = plait(s, np.array([a0, a0 + [0.018 * sg, -0.045, 0.012], [0.112 * sg, 1.488, 0.030], [0.114 * sg, 1.420, 0.098], [0.104 * sg, 1.33, 0.148], [0.094 * sg, 1.24, 0.163], [0.090 * sg, 1.15, 0.150]]), turns=5.0, size=0.92)
        acc.append(tie(e, np.array([0, -1.0, 0]), 0.0045, 0.0080))
    fringe(s, seed=11, span=46, sweep=0.10); save(s, "twin-plaits", acc)

    s = Style()  # a plait worn like a crown over a low chignon
    d = np.array([0, -0.20, -0.98]); gathered(s, d, off=0.013, lift=0.012, seed=6)
    c = scalp(np.pi, np.arcsin(-0.20), 0.026); knot(s, c, 0.043, d, seed=12)
    a = np.linspace(-np.pi * 1.05, np.pi * 1.05, 36)
    ring = np.array([scalp(p, 0.26 + 0.48 * (0.5 + 0.5 * np.cos(p)), 0.024) for p in a])
    plait(s, ring, turns=13, size=0.95, taper=0.0, side_depth=False, end=0, sway=0.0)
    wisps(s, 15, 0.075); save(s, "plaited-crown", [tie(c - d * 0.022, d, 0.0055, 0.036)])

    s = Style(); s.add(cap(0.004))  # many fine braids, some brought forward
    for sd in (1, -1):
        for kw, cnt, sz in ((dict(length=0.60, layer=0, seed=101, az=(104, 181), q0=0.16, spread=0.24, lift=0.012, lvar=0.06, clump=0.0), 15, 0.0080), (dict(length=0.57, layer=1, seed=104, az=(100, 181), q0=0.10, spread=0.18, lift=0.006, lvar=0.06, clump=0.0), 13, 0.0078),
                            (dict(length=0.44, layer=0, seed=108, q0=0.12, q1=0.44, az=(72, 114), leave=(-0.02, -0.14), back=False, forward=0.03, fan=(0.070, 0.150), lift=0.010, lvar=0.08, clump=0.0), 7, 0.0076)):
            ln = kw.pop("length")
            P = comb(sd, ln, n=cnt, **kw)[0].reshape(cnt, -1, 3)
            for i, line in enumerate(P):
                L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
                m = int(L[-1] / 0.0072)
                q = np.stack([np.interp(np.linspace(0, L[-1], m), L, line[:, j]) for j in range(3)], 1)
                w = np.arange(m)
                r = sz * (0.66 + 0.46 * (w % 2)) * np.minimum(1, 0.5 + w / 12) * (1 - 0.35 * smooth(0.85, 1, w / m))
                s.add(strands(tube(q, r, 5), sz), smooth(0.35, 1.0, np.repeat(w / m, 5)) * 0.9)
    save(s, "box-braids")

    s = Style(); s.add(cap()); acc = []; rng = np.random.default_rng(16)  # two cloud puffs
    d1 = np.array([0.66, 0.74, -0.14]); d1 /= np.linalg.norm(d1)
    for sg in (1, -1):
        dd = d1 * [sg, 1, 1]
        split_gather(s, dd, seed=38 + sg, clump=0.0036)
        c = scalp(np.arctan2(dd[0], dd[2]), np.arcsin(dd[1]), 0.050)
        s.add((*__import__("geom").sphere(c, 0.040, 18, 12), np.zeros((216, 2)), 0.6), 0.1)
        for i in range(120):
            y = 1 - 2 * (i + 0.5) / 120; r = np.sqrt(1 - y * y); o = np.array([np.cos(i * 2.39996) * r, y, np.sin(i * 2.39996) * r])
            if o @ dd < -0.72:
                continue
            coil(s, c + o * (0.050 + rng.uniform(-0.003, 0.007)), o, rng, 0.0118, 0.0068, 0.2)
        acc.append(tie(c - dd * 0.040, dd, 0.0065, 0.024))
    wisps(s, 17, 0.05); save(s, "cloud-puffs", acc)


def third_season(save):
    """Glamour World: big, brushed and never flat."""
    clasp = np.array([0, 0.46, -0.88])

    s = Style()  # the doll-box blowout: lifted crown, heavy lengths with ends flicked outwards
    loose(s, 0.50, seed=121, top=0.010, lvar=0.06, az=(92, 181), spread=0.62, lift=0.030, layers=3, wave=0.012, wl=0.24, end_in=-0.050, taper_out=0.05)
    for sd in (1, -1):
        swept_back(s, sd, clasp + [0.10 * sd, 0, 0], off=0.020, lift=0.034, seed=124 + sd)
        for j in (0, 1, 2):
            s.add(comb(sd, 0.40 - 0.04 * j, n=54, seed=130 + sd + 4 * j, layer=j, q0=0.04, q1=0.62, az=(72, 134), leave=(0.0, -0.20), back=False, forward=0.034, fan=(0.078, 0.172), lift=0.024,
                       off=0.006, wave=0.014, wl=0.20, lvar=0.10, depth=0.015, end_in=-0.040, clump=0.0026))
    fringe(s, seed=19, sweep=0.62, span=50, y_end=1.660); save(s, "big-blowout")

    d = np.array([0, 0.88, -0.47])
    s = Style(); gathered(s, d, off=0.013, lift=0.014, seed=22)  # high ponytail in barrel curls, tied with a satin bow
    c = scalp(np.pi, np.arcsin(0.88), 0.014)
    tail(s, c, d, 0.44, R=0.046, wave=0.022, wl=0.13, seed=23)
    rng = np.random.default_rng(24)
    for i, u in enumerate(np.linspace(-1, 1, 9)):
        k = np.linspace(0, 1, 40)[:, None]
        a = c + d * 0.030; out = np.array([0.105 * u, 0.045, -0.075 - 0.035 * (1 - abs(u))]); L = 0.40 * rng.uniform(0.85, 1.05)
        q = a + out * np.sin(np.clip(k * 2.4, 0, np.pi / 2)) + np.array([0.012 * u, -L, -0.015]) * smooth(0.12, 1.0, k) ** 1.1
        s.add(ringlet(q, rng.uniform(0.014, 0.018), 0.050, 0.0175, rng.uniform(0, 6), shade=rng.uniform(0.85, 1), dirn=1 if u > 0 else -1))
    wisps(s, 25, 0.10); fringe(s, seed=26, span=40, sweep=0.22, y_end=1.664)
    save(s, "ribbon-ponytail", [tie(c + d * 0.012, d, 0.0075, 0.021), *ribbon_bow(c + d * 0.020 + [0, 0.012, 0.020])])

    s = Style()  # deep side parting, brushed into sculpted waves at the shoulder
    for sd, q0 in ((1, 0.0), (-1, 0.0)):
        for j in range(3):
            s.add(comb(sd, 0.27 - 0.02 * j, n=70, seed=140 + sd + 4 * j, layer=j, q0=q0, q1=1.0, az=(64, 181), leave=(0.02, -0.34), lift=0.020, off=0.005, wave=0.021, wl=0.105, clump=0.0012, lvar=0.02,
                       spread=0.24, depth=0.012, end_in=0.026, taper_out=0.0))
    s.add(cap(0.004)); fringe(s, seed=29, span=60, sweep=0.95, y_end=1.652); save(s, "starlet-waves")


def fourth_season(save):
    """Monster Academy: hair with opinions."""
    from geom import sphere
    from shapes import merge
    s = Style(); s.add(cap(0.004)); H_, E_ = [], []  # every lock is a small sleepy snake
    for sd in (1, -1):
        for cnt, kw in ((7, dict(length=0.50, layer=0, seed=201, az=(100, 181), q0=0.10, spread=0.5, lift=0.024, lvar=0.24, clump=0.0)), (5, dict(length=0.34, layer=1, seed=204, az=(96, 181), q0=0.05, spread=0.4, lift=0.034, lvar=0.24, clump=0.0)),
                        (3, dict(length=0.30, layer=0, seed=208, q0=0.10, q1=0.44, az=(70, 112), leave=(-0.02, -0.14), back=False, forward=0.034, fan=(0.080, 0.165), lift=0.022, lvar=0.24, clump=0.0))):
            ln = kw.pop("length"); P = comb(sd, ln, n=cnt, **kw)[0].reshape(cnt, -1, 3)
            for i, line in enumerate(P):
                L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]; m = 70; k = np.linspace(0, 1, m); q = np.stack([np.interp(k * L[-1], L, line[:, j]) for j in range(3)], 1); g = smooth(0.30, 0.60, k)
                q[:, 0] += 0.016 * np.sin(k * 15 + i * 1.7) * g; q[:, 2] += 0.010 * np.cos(k * 15 + i * 1.7) * g * (1 if kw["back"] is False else -1) if "back" in kw else -0.012 * (1 + np.cos(k * 15 + i * 1.7)) * g
                r = 0.0165 * (0.75 + 0.35 * np.sin(np.pi * np.clip(k * 0.9 + 0.1, 0, 1))) * (1 - 0.30 * smooth(0.82, 1, k)); s.add(strands(tube(q, r, 9), 0.0165), np.repeat(smooth(0.35, 1.0, k), 9) * 0.55)
                d = q[-1] - q[-5]; d /= np.linalg.norm(d); o = np.array([q[-1][0] * 0.4, 0, q[-1][2]]); o /= np.linalg.norm(o) + 1e-9; x = np.cross(d, o); x /= np.linalg.norm(x); p, t = sphere((0, 0, 0), 1, 14, 10); hd = q[-1] + d * 0.012; s.add((hd + p[:, :1] * x * 0.0225 + p[:, 1:2] * d * 0.0290 + p[:, 2:] * o * 0.0150, t, np.zeros((len(p), 2)), 0.6), 0.55)
                for e in (1, -1): p, t = sphere((0, 0, 0), 0.0056, 8, 6); E_.append((hd + x * e * 0.0125 + d * 0.006 + o * 0.0125 + p, t))
    p, t = merge(E_); eyes = finish_acc("eyes", p, t, "glow", 1); save(s, "snake-locks", [eyes])

    s = Style()  # a towering beehive with two long curls
    s.add(cap()); up = np.array([0, 0.90, -0.42]); gathered(s, up, off=0.018, lift=0.020, seed=61)
    c0 = scalp(np.pi, np.arcsin(0.90), -0.030); n = 46; a = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    for j in range(15):  # wound rolls, one on top of the other
        k = j / 14; R = 0.078 * np.sin(np.pi * np.clip(0.30 + 0.66 * k, 0, 1)) ** 0.75; c = c0 + np.array([0, 0.158, -0.028]) * k; ring = np.stack([np.sin(a) * R, 0.010 * np.sin(a + j * 1.1) + 0 * a, np.cos(a) * R * 1.05], 1) + c; s.add(strands(tube(ring, 0.0118 * (0.9 + 0.12 * np.sin(a * 2 + j)), 9, closed=True), 0.0118), 0.05)
    p, t = sphere(c0 + [0, 0.078, -0.014], 1, 24, 16); s.add(((p - (c0 + [0, 0.078, -0.014])) * [0.074, 0.098, 0.078] + c0 + [0, 0.078, -0.014], t, np.zeros((len(p), 2)), 0.6), 0.05)
    for sd in (1, -1):
        c = np.array([[0.086 * sd, 1.655, 0.040], [0.098 * sd, 1.600, 0.052], [0.098 * sd, 1.540, 0.058], [0.100 * sd, 1.470, 0.075], [0.102 * sd, 1.400, 0.100]]); from scipy.interpolate import CubicSpline
        s.add(ringlet(CubicSpline(np.linspace(0, 1, 5), c)(np.linspace(0, 1, 60)), 0.0125, 0.040, 0.0150, sd, dirn=sd))
    wisps(s, 21, 0.06); d = np.array([0, 1.0, -0.15]); save(s, "midnight-beehive", [tie(c0 + [0, 0.018, -0.004], d, 0.0085, 0.072)])

    s = Style(); s.add(cap()); acc = []  # two buns with little bat wings of hair
    d1 = np.array([0.70, 0.70, -0.10]); d1 /= np.linalg.norm(d1)
    for sg in (1, -1):
        dd = d1 * [sg, 1, 1]; split_gather(s, dd, seed=48 + sg); c = scalp(np.arctan2(dd[0], dd[2]), np.arcsin(dd[1]), 0.024); knot(s, c, 0.034, dd, seed=19)
        th = np.radians(np.linspace(78, -24, 46)); f = np.linspace(0, 3, 46); scal = 1 - 0.30 * np.abs(np.sin(np.pi * f)) ** 0.7; reach = (0.150 - 0.018 * f) * scal  # wing outline: four points, three scallops
        k = np.linspace(0.12, 1, 20); out = np.stack([np.cos(th) * sg, np.sin(th), np.full(46, -0.18)], 1)
        for dz in (0.0045, -0.0045):
            line = c + dd * 0.008 + k[None, :, None] * reach[:, None, None] * out[:, None, :] + np.array([0, 0, 1.0]) * (dz * (1 - 0.8 * k) + 0.010 * np.sin(k * np.pi))[None, :, None]
            s.add(sheet(line, flip=(sg > 0) == (dz > 0)), 0.12)
        for i in (0, 15, 30, 45):
            q = c + dd * 0.008 + np.outer(k * reach[i], out[i]) + np.outer(0.010 * np.sin(k * np.pi), [0, 0, 1.0]); s.add(strands(tube(q, 0.0062 * (1 - 0.8 * k), 7), 0.006), 0.12)
        acc.append(tie(c - dd * 0.018, dd, 0.0052, 0.030))
    loose_back(s); fringe(s, seed=23, span=50, sweep=0.06); save(s, "batwing-buns", acc)

    s = Style()  # poker straight, with blunt cheek-length sides and a blunt fringe
    loose(s, 0.62, seed=74, lvar=0.004, az=(96, 181), spread=0.16, lift=0.010, clump=0.0010, layers=3)
    for sd in (1, -1):
        for j in (0, 1, 2): s.add(comb(sd, 0.165 - 0.004 * j, n=44, seed=121 + sd + 4 * j, layer=j, q0=0.0, q1=0.44, az=(66, 104), leave=(0.0, -0.10), back=False, forward=0.012, fan=(0.078, 0.112), clump=0.0008, lift=0.013, lvar=0.004, taper_out=0.0))
    fringe(s, seed=25, y_end=1.662, sweep=0.0, span=58); save(s, "moonlit-straight")

    s = Style()  # a shaggy cut that has been out all night
    for ln, sd_, li, en in ((0.30, 75, 0.012, -0.030), (0.22, 78, 0.026, -0.036), (0.145, 81, 0.036, -0.036)):
        loose(s, ln, seed=sd_, lvar=0.26, az=(74, 181), leave=(0.02, -0.28), end_in=en, spread=0.34, lift=li, layers=2, clump=0.0052, wave=0.009, wl=0.12, taper_out=0.3)
    fringe(s, seed=27, y_end=1.652, sweep=0.30); wisps(s, 29, 0.10); save(s, "wild-shag")


def finish_acc(name, p, t, kind, zone):
    """Small ornaments that ride along with a hairstyle."""
    from geom import finish
    return finish(name, p, t, kind, zone, w="head", torso=False)


def loose_back(s):
    for sd in (1, -1):
        s.add(comb(sd, 0.44, n=50, seed=131 + sd, layer=1, az=(112, 181), q0=0.30, spread=0.30, wave=0.010, wl=0.16, lift=0.004, lvar=0.06))


def ribbon_bow(at, size=0.058):
    """Two full loops, a knot and two short tails, facing forward."""
    parts = []
    def piece(q, w, t=0.0022):
        p, tr, _ = tube(q, w, 10, flat=t / w.max())
        parts.append((p, tr))
    k = np.linspace(0, 1, 40)
    for sd in (1, -1):
        a = np.pi * 2 * k
        q = np.stack([sd * size * (0.5 - 0.5 * np.cos(a)), 0.30 * size * (0.5 - 0.5 * np.cos(a)) + 0.18 * size * np.sin(a), 0.010 + 0.22 * size * np.sin(a)], 1)
        piece(q, 0.006 + 0.017 * np.sin(np.pi * k) ** 0.7)
        q = np.stack([sd * (0.004 + 0.045 * k), -0.085 * k, 0.012 - 0.010 * k + 0.006 * np.sin(k * 7)], 1)
        piece(q, 0.005 + 0.009 * k)
    q = np.stack([0 * k, 0.012 * np.cos(np.pi * k), 0.014 + 0.006 * np.sin(np.pi * k)], 1); piece(q, 0.009 + 0 * k, 0.006)
    out = []
    for p, tr in parts:
        p = p + at
        out.append(Mesh("tie", p, tr, "head", material="satin", morphs={"district": district(p)}, attrs={"sway": np.zeros(len(p)), "cov": np.stack([p[:, 1], np.full(len(p), -0.25)], 1)}, extras={"zone": 1, "tri": 1}))
    return out


# ---------------------------------------------------------------- the collection
def build(out):
    sizes = {}

    def save(st, name, acc=(), **ex):
        sizes[name] = st.write(f"{out}/{name}.glb", name, ex, acc)
    clasp = np.array([0, 0.42, -0.90])

    s = Style()  # front swept back from a centre parting, long soft waves behind
    loose(s, 0.54, top=0.003, lift=0.0, wave=0.016, wl=0.17, seed=11, lvar=0.08, layers=3, taper_out=0.18, spread=0.45)
    for sd in (1, -1):
        swept_back(s, sd, clasp + [0.06 * sd, 0, 0], seed=20 + sd)
        for j in (0, 1):  # soft lengths brought forward over the shoulder
            s.add(comb(sd, 0.42 - 0.04 * j - (0.06 if sd < 0 else 0), n=54, layer=j, seed=60 + sd + 4 * j, q0=0.30, q1=0.80, az=(96, 146), leave=(-0.16, -0.30), back=False, forward=0.030,
                       off=0.004, lift=0.0, fan=(0.074, 0.150), wave=0.015, wl=0.18, clump=0.0025, lvar=0.12, depth=0.014))
    wisps(s, 3); save(s, "storybook-waves")

    s = Style()  # poker-straight, part in front of the shoulders
    loose(s, 0.62, seed=12, lvar=0.02, q0=0.22, az=(104, 181), spread=0.15, lift=0.012, clump=0.0012)
    for sd in (1, -1):
        for j in (0, 1):
            s.add(comb(sd, 0.46, n=48, seed=50 + sd + 4 * j, layer=j, q0=0.0, q1=0.42, az=(66, 112), leave=(0.02, -0.12), back=False, forward=0.03, fan=(0.074, 0.142), clump=0.001, lift=0.010, taper_out=0.0))
    save(s, "sleek-long")

    s = Style()
    loose(s, 0.125, seed=13, lvar=0.04, az=(74, 181), leave=(0.0, -0.35), end_in=0.022, spread=0.10, lift=0.014); fringe(s); save(s, "city-bob")

    s = Style()  # royal ringlets: crown swept back, barrel curls behind
    s.add(cap())
    rng = np.random.default_rng(14)
    for sd in (1, -1):
        swept_back(s, sd, clasp + [0.05 * sd, 0, 0], seed=30 + sd)
        s.add(comb(sd, 0.17, off=0.004, lift=0.0, seed=33 + sd, lvar=0.45, spread=0.3, depth=0.022))
        s.add(comb(sd, 0.30, layer=2, off=0.001, lift=0.0, seed=36 + sd, spread=0.3, wave=0.005))
    for row, (cnt, y0, ln, z0, ex) in enumerate(((8, 1.60, 0.33, 0.070, 0.030), (9, 1.58, 0.37, 0.062, 0.020), (8, 1.56, 0.41, 0.050, 0.012))):
        for u in np.linspace(-1, 1, cnt):
            u = u + rng.uniform(-0.05, 0.05)
            c = fall_line(0.072 * u, (0.125 - 0.008 * row) * u, y0, ln * rng.uniform(0.82, 1.05) * (1 - 0.12 * abs(u)), ex, z0=z0)
            s.add(ringlet(c, rng.uniform(0.013, 0.0175), rng.uniform(0.040, 0.050), 0.0165, rng.uniform(0, 6), shade=1 - 0.2 * row, dirn=1 if u > 0 else -1))
    wisps(s, 5, 0.10); save(s, "royal-ringlets")

    d = np.array([0, 0.62, -0.78])
    s = Style(); gathered(s, d); c = scalp(np.pi, np.arcsin(0.62), 0.030); knot(s, c, 0.040, d); wisps(s, 7, 0.06); save(s, "prima-bun", [tie(c - d * 0.022, d, 0.0055, 0.035)])

    d = np.array([0, 0.80, -0.60])
    s = Style(); gathered(s, d); c = scalp(np.pi, np.arcsin(0.80), 0.012); tail(s, c, d, 0.58, R=0.038, wave=0.012); wisps(s, 8, 0.09); save(s, "star-ponytail", [tie(c + d * 0.012, d, 0.007, 0.018)])

    s = Style()  # braid over the shoulder
    d = np.array([0.35, -0.35, -0.87]); gathered(s, d, off=0.012, lift=0.010)
    k = np.linspace(0, 1, 90)
    a0 = scalp(np.arctan2(d[0], d[2]), np.arcsin(d[1] / np.linalg.norm(d)), 0.01)
    path = np.array([a0, a0 + [0.03, -0.05, 0.0], [0.104, 1.488, -0.002], [0.116, 1.425, 0.092], [0.108, 1.32, 0.150], [0.095, 1.22, 0.165], [0.090, 1.10, 0.140]])
    from scipy.interpolate import CubicSpline
    cs = CubicSpline(np.linspace(0, 1, len(path)), path)(k)
    from geom import frames
    t, n, b = frames(cs)
    for j in range(3):
        th = k * 2 * np.pi * 5.5 + j * 2 * np.pi / 3
        e = 1 - 0.45 * k
        q = cs + n * (np.sin(2 * th) * 0.0062 * e)[:, None] + b * (np.sin(th) * 0.0155 * e)[:, None]
        r = 0.0135 * e * (0.6 + 0.4 * smooth(0, 0.1, k))
        s.add(strands(tube(q, r, 9, flat=0.8), 0.0135), np.repeat(k, 9) ** 2 * 0.8, depth=np.repeat(cs[:, 2], 9))
    q = cs[-1] + np.stack([0 * k[:20], -np.linspace(0, 0.07, 20), 0 * k[:20]], 1)
    for j in range(5):
        s.add(lock(q + np.array([np.cos(j * 1.25), 0, np.sin(j * 1.25)]) * np.linspace(0.002, 0.007, 20)[:, None], 0.007, thick=0.6), 0.9)
    wisps(s, 9, 0.095); save(s, "woodland-braid", [tie(cs[-1], np.array([0, -1.0, 0]), 0.0045, 0.0085)])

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
        s.add(strands(tube(q, 0.0072 * np.sin(np.linspace(0.25, np.pi - 0.2, 18)) ** 0.5, 6), 0.007), 0.12)
    save(s, "cloud-coils")

    s = Style()  # space buns
    d1 = np.array([0.72, 0.68, -0.12]); d1 /= np.linalg.norm(d1)
    s.add(cap()); acc = []
    for sg in (1, -1):
        dd = d1 * [sg, 1, 1]
        split_gather(s, dd, seed=8 + sg)
        c = scalp(np.arctan2(dd[0], dd[2]), np.arcsin(dd[1]), 0.026)
        knot(s, c, 0.036, dd, seed=9)
        acc.append(tie(c - dd * 0.02, dd, 0.005, 0.030))
    wisps(s, 10, 0.10); save(s, "space-buns", acc)

    s = Style()  # wavy pigtails
    d1 = np.array([0.93, 0.12, -0.34]); d1 /= np.linalg.norm(d1)
    s.add(cap()); acc = []
    for sg in (1, -1):
        dd = d1 * [sg, 1, 1]
        split_gather(s, dd, seed=18 + sg)
        c = scalp(np.arctan2(dd[0], dd[2]), np.arcsin(dd[1]), 0.012)
        tail(s, c, dd, 0.38, R=0.030, wave=0.012, wl=0.12, seed=10, rest=0.03)
        acc.append(tie(c + dd * 0.01, dd, 0.006, 0.016))
    fringe(s, span=46)
    save(s, "pop-pigtails", acc)
    second_season(save)
    third_season(save)
    fourth_season(save)
    return sizes
