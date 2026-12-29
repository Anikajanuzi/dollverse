"""Plain shapes shared by every modelling script. Needs nothing but numpy."""
import numpy as np


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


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


def merge(parts):
    """Combine (points, triangles) tuples."""
    P, T, o = [], [], 0
    for q in parts:
        P.append(q[0]); T.append(np.asarray(q[1]) + o); o += len(q[0])
    return np.concatenate(P), np.concatenate(T)


def rbox(c, h, r=0.35, n=28, m=16, taper=0.0, exp=0.45):
    a, b = np.meshgrid(np.linspace(0, 2 * np.pi, n, endpoint=False), np.linspace(-np.pi / 2, np.pi / 2, m), indexing="ij")
    f = lambda v: np.sign(v) * np.abs(v) ** exp
    p = np.stack([f(np.cos(b)) * f(np.cos(a)), f(np.sin(b)), f(np.cos(b)) * f(np.sin(a))], -1).reshape(-1, 3)
    p[:, [0, 2]] *= (1 - taper * p[:, 1:2])
    return p * np.array(h) + c, grid_tris(n, m, True)


def normals(p, t):
    n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    out = np.zeros_like(p)
    for k in range(3):
        np.add.at(out, t[:, k], n)
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)
