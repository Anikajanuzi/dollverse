"""Puts two professionally sculpted CC0 heads into correspondence and blends them.

The MakeHuman topology (which owns our expressions, lashes and make-up regions) is
registered onto Blender Studio's stylised head, so every vertex knows its place on both.
A doll face is then a mix of two clean, symmetric sculpts. Decimetres, neutral head space.
"""
import os

import numpy as np
from scipy.spatial import cKDTree

SRC = np.load(os.path.join(os.path.dirname(__file__), "source", "stylized_head.npz"))
SCALE = 7.35  # stylised head metres -> neutral-head decimetres (equal chin-to-crown height)
ORIGIN = np.array([0, 1.337, 0.030])
PLACE = np.array([0, 5.74, 0.46])

# matching features: (x, y) seen from the front, neutral dm -> stylised m
FRONT = [
    ((0, 5.745), (0, 1.3385)), ((0, 5.85), (0, 1.350)), ((0, 5.975), (0, 1.3585)), ((0, 6.02), (0, 1.365)), ((0, 6.215), (0, 1.396)),
    ((0.10, 6.19), (0.016, 1.3945)), ((0.10, 6.03), (0.016, 1.3665)), ((0, 6.30), (0, 1.4035)), ((0, 6.425), (0, 1.420)), ((0.165, 6.37), (0.0262, 1.413)),
    ((0.08, 6.33), (0.0125, 1.4055)), ((0, 6.56), (0, 1.437)), ((0, 6.69), (0, 1.456)), ((0, 6.92), (0, 1.495)), ((0.30, 6.92), (0.050, 1.4935)), ((0.50, 6.86), (0.080, 1.487)),
    ((0, 7.25), (0, 1.542)), ((0.35, 7.25), (0.050, 1.542)), ((0.33, 6.40), (0.055, 1.413)), ((0.52, 6.30), (0.078, 1.405)), ((0.33, 6.05), (0.050, 1.372)), ((0.18, 5.80), (0.026, 1.345)),
    ((0.55, 6.62), (0.0895, 1.452)),
]
# (x, y, z) pairs for places the front view cannot see
SOLID = [
    ((0, 7.77, 0.45), (0, 1.613, 0.02)), ((0, 7.0, -0.46), (0, 1.50, -0.0929)), ((0, 6.2, -0.08), (0, 1.392, -0.022)), ((0.68, 7.0, 0.30), (0.0985, 1.52, 0.0)),
    ((0.68, 6.72, 0.30), (0.0985, 1.482, 0.004)), ((0.80, 6.70, 0.40), (0.135, 1.482, -0.004)), ((0.80, 6.45, 0.33), (0.128, 1.43, -0.004)), ((0.69, 6.30, 0.52), (0.105, 1.412, 0.018)),
    ((0.66, 6.50, 0.60), (0.101, 1.445, 0.036)), ((0.50, 6.02, 0.45), (0.074, 1.375, 0.030)), ((0.44, 5.72, 0.10), (0.040, 1.33, 0.010)), ((0, 5.72, 0.75), (0, 1.336, 0.085)),
]


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def tps(a, b, lam=0.0):
    """Thin-plate (|r|) interpolant carrying points a to b."""
    n = len(a)
    K = np.linalg.norm(a[:, None] - a[None], axis=2)
    P = np.c_[np.ones(n), a]
    c = np.linalg.solve(np.block([[-K - lam * np.eye(n), P], [P.T, np.zeros((4, 4))]]), np.r_[b - a, np.zeros((4, b.shape[1]))])

    def f(p):
        out = np.empty((len(p), b.shape[1]))
        for i in range(0, len(p), 20000):
            q = p[i:i + 20000]
            out[i:i + 20000] = -np.linalg.norm(q[:, None] - a[None], axis=2) @ c[:n] + np.c_[np.ones(len(q)), q] @ c[n:]
        return out  # displacement
    return f


def _tris(f):
    return np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])


def _cloud(v, t, n=5):
    """Dense surface samples with normals."""
    b = np.array([(i, j, n - i - j) for i in range(n + 1) for j in range(n + 1 - i)]) / n
    c = v[t]
    nr = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0])
    nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-12)
    return np.einsum("bk,tkd->tbd", b, c).reshape(-1, 3), np.repeat(nr, len(b), 0)


def _front(cloud, x, y, r=0.012):
    d = np.hypot(cloud[:, 0] - x, cloud[:, 1] - y)
    k = np.where(d < max(r, d.min() + 1e-6))[0]
    k = k[cloud[k, 2] > cloud[k, 2].max() - 0.03]
    return np.array([x, y, cloud[k, 2].mean()])


def eye_outline(cloud, c, rad, n=20):
    """The rim of the eye opening seen from the front: n points on the upper lid from the
    inner to the outer corner, then n on the lower."""
    q = cloud[(np.abs(cloud[:, 0] - c[0]) < 1.3 * rad) & (np.abs(cloud[:, 1] - c[1]) < 1.3 * rad) & (cloud[:, 2] > c[2])]
    lim = np.maximum(rad ** 2 - (q[:, 0] - c[0]) ** 2 - (q[:, 1] - c[1]) ** 2, 0) ** 0.5
    q = q[q[:, 2] > c[2] + lim - 0.02 * rad]  # in front of the eyeball
    o = np.array([c[0], c[1]])
    for _ in range(4):
        a = np.arctan2(q[:, 1] - o[1], q[:, 0] - o[0])
        r = np.hypot(q[:, 0] - o[0], q[:, 1] - o[1])
        ring = []
        for t in np.linspace(-np.pi, np.pi, 121)[:-1]:
            k = np.where(np.abs((a - t + np.pi) % (2 * np.pi) - np.pi) < 0.05)[0]
            ring.append(q[k[np.argmin(r[k])]])
        ring = np.array(ring)
        o = (ring[:, :2].min(0) + ring[:, :2].max(0)) / 2
    i, j = np.argmin(ring[:, 0]), np.argmax(ring[:, 0])
    lo = ring[i:j + 1] if i < j else np.r_[ring[i:], ring[:j + 1]]
    up = ring[j:i + 1][::-1] if j < i else np.r_[ring[j:], ring[:i + 1]][::-1]
    if up[:, 1].mean() < lo[:, 1].mean():
        up, lo = lo, up

    def even(p):
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1))]
        return np.stack([np.interp(np.linspace(0, s[-1], n), s, p[:, k]) for k in range(3)], 1)
    return np.r_[even(up), even(lo)]


def _mirror(p):
    return np.r_[p, p * [-1, 1, 1]]


class Heads:
    """ref: neutral vertices (dm); ids: head skin vertices; tri: their triangles;
    edges: skin edges; eye: (left centre, radius)."""

    def __init__(self, ref, ids, tri, edges, eye):
        to = lambda p: (np.asarray(p, float) - ORIGIN) * SCALE + PLACE
        sv, sf = to(SRC["v"]), _tris(SRC["f"])
        self.eye_a, self.rad_a = np.asarray(eye[0], float), float(eye[1])
        self.eye_b, self.rad_b = to(SRC["eye"][:3]), float(SRC["eye"][3] * SCALE)
        ca, _ = _cloud(ref, tri, 6)
        cb, nb = _cloud(sv, sf, 6)
        A, B = [], []
        for (x, y), (u, v) in FRONT:
            A.append(_front(ca, x, y))
            t = to([u, v, 0])
            B.append(_front(cb, t[0], t[1]))
        for a, b in SOLID:
            A.append(ca[np.argmin(((ca - a) ** 2).sum(1))])
            B.append(cb[np.argmin(((cb - to(b)) ** 2).sum(1))])
        # the closed mouth line: deepest point between the lips, out to the corners
        for s in (0, 0.35, 0.7, 1.0):
            A.append(_front(ca, 0.215 * s, 6.115 - 0.004 * s))
            t = to([0.0315 * s, 1.379 + 0.0012 * s, 0])
            B.append(_front(cb, t[0], t[1]))
        self.lid_a, self.lid_b = eye_outline(ca, self.eye_a, self.rad_a), eye_outline(cb, self.eye_b, self.rad_b)
        A, B = np.r_[np.array(A), self.lid_a], np.r_[np.array(B), self.lid_b]
        side = A[:, 0] > 1e-3
        A, B = np.r_[A, A[side] * [-1, 1, 1]], np.r_[B, B[side] * [-1, 1, 1]]
        q = ref + tps(A, B, 0.002)(ref)
        # settle onto the stylised surface, away from holes and folds
        tree = cKDTree(cb)
        ear = smooth(0.60, 0.68, np.abs(ref[:, 0])) * smooth(6.1, 6.25, ref[:, 1]) * (1 - smooth(6.85, 7.0, ref[:, 1]))
        lidd = cKDTree(_mirror(self.lid_a)).query(ref)[0]
        mouth = np.hypot(ref[:, 0] / 0.27, (ref[:, 1] - 6.11) / 0.05)
        nostril = np.hypot((np.abs(ref[:, 0]) - 0.07) / 0.09, (ref[:, 1] - 6.335) / 0.05)
        m = np.zeros(len(ref))
        m[ids] = 1
        m *= (1 - ear) * smooth(0.012, 0.05, lidd) * smooth(0.8, 1.6, mouth) * smooth(0.8, 1.5, nostril)
        a, b = edges.T
        deg = np.maximum(np.bincount(np.r_[a, b], minlength=len(ref)), 1)[:, None]
        for it in range(24):
            n = np.zeros_like(q)
            fn = np.cross(q[tri[:, 1]] - q[tri[:, 0]], q[tri[:, 2]] - q[tri[:, 0]])
            for k in range(3):
                np.add.at(n, tri[:, k], fn)
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
            d, k = tree.query(q)
            ok = m * ((nb[k] * n).sum(1) > 0.35) * (d < 0.22)
            off = ((cb[k] - q) * nb[k]).sum(1, keepdims=True) * nb[k] * ok[:, None]
            for _ in range(max(2, 14 - it)):
                s = np.zeros_like(off)
                np.add.at(s, a, off[b])
                np.add.at(s, b, off[a])
                off = 0.5 * off + 0.5 * s / deg
            q = q + off
        # ears keep their own fine shape and simply travel with the side of the head, lying closer
        root = ids[(np.abs(np.abs(ref[ids, 0]) - 0.665) < 0.03) & (ref[ids, 1] > 6.3) & (ref[ids, 1] < 6.75) & (ref[ids, 2] > 0.3) & (ref[ids, 2] < 0.75) & (ref[ids, 0] > 0)]
        move = (q - ref)[root].mean(0)
        for s in (1, -1):
            d = ref - ref[root].mean(0) * [s, 1, 1]
            d[:, 0] *= 0.62
            r = ref[root].mean(0) * [s, 1, 1] + d * [1, 0.95, 1] + move * [s, 1, 1]
            w = (ear * (ref[:, 0] * s > 0))[:, None]
            q = q * (1 - w) + r * w
        self.a, self.b = ref, q
        self.err = np.median(tree.query(q[ids])[0])
