"""Builds the universe sets and bakes their lighting with Cycles.
   python3 pipeline/sets.py enchanted|district [samples]
Output: assets/sets/<id>.glb with the light baked into vertex colours.
Material classes the game understands: matte, gold, glow, far, glass."""
import colorsys
import os
import sys

import bpy
import numpy as np

from shapes import grid_tris, rbox, smooth, sphere, tube

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", "assets", "sets")
PARTS = {"matte": [], "gold": [], "glow": [], "far": [], "glass": []}
rng = np.random.default_rng(5)


def rgb(h):
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def put(pt, color, cls="matte", at=(0, 0, 0), yaw=0.0, scale=1.0, flat=False):
    p, t = np.asarray(pt[0], float) * scale, np.asarray(pt[1])
    c, s = np.cos(yaw), np.sin(yaw)
    p = np.stack([p[:, 0] * c + p[:, 2] * s, p[:, 1], -p[:, 0] * s + p[:, 2] * c], 1) + np.array(at)
    if flat:
        p, t = p[t].reshape(-1, 3), np.arange(len(t) * 3).reshape(-1, 3)
    col = np.tile(rgb(color), (len(p), 1)) if isinstance(color, str) else np.asarray(color)
    PARTS[cls].append((p, t, col))


def box(sx, sy, sz, c=(0, 0, 0), b=0.0):
    """Box with optional chamfer; flat shaded via split vertices."""
    x, y, z = sx / 2, sy / 2, sz / 2
    P, T = [], []
    def quad(a, b_, c_, d):
        n = len(P); P.extend([a, b_, c_, d]); T.extend([(n, n + 1, n + 2), (n, n + 2, n + 3)])
    for ax in range(3):
        for sg in (1, -1):
            u, v = (ax + 1) % 3, (ax + 2) % 3
            h = [x, y, z]
            q = []
            for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = [0, 0, 0]; p[ax] = sg * h[ax]; p[u] = su * (h[u] - b); p[v] = sv * (h[v] - b); q.append(p)
            quad(*(q if sg > 0 else q[::-1]))
    if b:
        h = np.array([x, y, z])
        for ax in range(3):
            u, v = (ax + 1) % 3, (ax + 2) % 3
            for su in (1, -1):
                for sv in (1, -1):
                    a = np.zeros(3); a[u] = su * h[u]; a[v] = sv * (h[v] - b); a2 = a.copy(); a2[u] = su * (h[u] - b); a2[v] = sv * h[v]
                    e = np.zeros(3); e[ax] = h[ax] - b
                    q = [a - e, a + e, a2 + e, a2 - e]
                    quad(*(q if su * sv > 0 else q[::-1]))
    return np.array(P) + np.array(c), np.array(T)


def lathe(prof, n=24, flute=0, depth=0.0, lo=0, hi=9e9):
    prof = np.array(prof, float)
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    r = prof[:, 0][None] * (1 - depth * (np.cos(a * flute) * 0.5 + 0.5)[:, None] * ((prof[:, 1] > lo) & (prof[:, 1] < hi)) if flute else 1)
    r = np.broadcast_to(r, (n, len(prof)))
    p = np.stack([np.sin(a)[:, None] * r, np.tile(prof[:, 1], (n, 1)), np.cos(a)[:, None] * r], -1).reshape(-1, 3)
    return p, grid_tris(n, len(prof), True)


def tb(c, r, sides=8, closed=False, **k):
    return tube(np.asarray(c, float), r, sides, closed=closed, **k)[:2]


def inside_out(m):
    return m[0], np.asarray(m[1])[:, ::-1]


def tint(c, k):
    return "#%02x%02x%02x" % tuple(int(np.clip(int(c[i:i + 2], 16) * k, 0, 255)) for i in (1, 3, 5))


# ---------------------------------------------------------------- props
def arch_wall(w, H, ow, sill, spring, thick, rise=1.25, n=18):
    """Wall panel (centred, facing +z) with a pointed-round arched opening. Returns wall, reveal, outline."""
    a = np.linspace(np.pi, 0, n)
    arc = np.stack([np.cos(a) * ow / 2, spring + np.sin(a) ** 0.9 * ow / 2 * rise], 1)
    ol = np.concatenate([[[-ow / 2, sill]], arc, [[ow / 2, sill]]])
    P, T = [], []
    def quad(q):
        k = len(P); P.extend([[x, y, 0] for x, y in q]); T.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)])
    quad([(-w / 2, 0), (w / 2, 0), (w / 2, sill), (-w / 2, sill)])
    ys = np.linspace(sill, spring, 6)
    for a_, b_ in zip(ys[:-1], ys[1:]):
        quad([(-w / 2, a_), (-ow / 2, a_), (-ow / 2, b_), (-w / 2, b_)]); quad([(ow / 2, a_), (w / 2, a_), (w / 2, b_), (ow / 2, b_)])
    quad([(-w / 2, spring), (-ow / 2, spring), (-ow / 2, H), (-w / 2, H)]); quad([(ow / 2, spring), (w / 2, spring), (w / 2, H), (ow / 2, H)])
    for i in range(n - 1):
        quad([tuple(arc[i]), tuple(arc[i + 1]), (arc[i + 1][0], H), (arc[i][0], H)])
    rp = np.concatenate([np.c_[ol, np.zeros(len(ol))], np.c_[ol, np.full(len(ol), -thick)]])
    m = len(ol); k = np.arange(m - 1)
    rt = np.concatenate([np.stack([k, k + m, k + 1 + m], 1), np.stack([k, k + 1 + m, k + 1], 1)])
    return (np.array(P, float), np.array(T)), (rp, rt), ol


def rose(at, r, col, leaf="#5d8a55"):
    at = np.array(at, float)
    d = at * [1, 0, 1]; d = -d / (np.linalg.norm(d) + 1e-9) * 0.8 + np.array([0, 0.35, 0]); d /= np.linalg.norm(d)
    x = np.cross([0, 1, 0], d); x /= np.linalg.norm(x); y = np.cross(d, x)
    for q in range(7):
        a, rr = q * 2.4, r * (0.25 + 0.11 * q)
        p, t = sphere(np.zeros(3), 1, 7, 5)
        ra = np.cos(a) * x + np.sin(a) * y; tn = np.cross(d, ra)
        put((at + d * r * (0.5 - 0.07 * q) + ra * rr * 0.5 + p[:, :1] * tn * rr * 0.7 + p[:, 1:2] * (d * 0.8 + ra * 0.5) * rr * 0.6 + p[:, 2:] * ra * r * 0.12, t), tint(col, 0.8 + 0.05 * q))
    for s in (1, -1):
        p, t = sphere(np.zeros(3), 1, 6, 4)
        put((at + s * x * r * 1.1 - y * r * 0.3 + p * r * [0.7, 0.35, 0.35], t), leaf)


def swag(a, b, drop, r, n=26):
    s = np.linspace(0, 1, n)[:, None]
    return np.array(a) * (1 - s) + np.array(b) * s - np.array([0, 1, 0]) * drop * 4 * s * (1 - s)


def drape(x0, x1, y0, y1, z, folds, pinch=0.0, amp=0.05, tie=None, n=60, m=24):
    u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing="ij")
    k = np.ones_like(v)
    if tie is not None:
        k = 1 - pinch * np.exp(-((v - tie) / 0.2) ** 2)
    x = x0 + (x1 - x0) * u * k
    zz = z + amp * np.cos(u * folds * 2 * np.pi) * (0.5 + 0.5 * k)
    return np.stack([x, y0 + (y1 - y0) * v, zz], -1).reshape(-1, 3), grid_tris(n, m)


def star2d(r, inner=0.42, n=5):
    a = np.arange(2 * n + 1) * np.pi / n
    q = np.where(np.arange(2 * n + 1) % 2 == 0, r, r * inner)
    p = np.stack([np.sin(a) * q, np.cos(a) * q, 0 * a], 1)
    return np.concatenate([np.linspace(p[i], p[i + 1], 6)[:-1] for i in range(2 * n)])


def heart2d(r, n=48):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.stack([16 * np.sin(a) ** 3, 13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a), 0 * a], 1) * r / 16


# ---------------------------------------------------------------- Enchanted Kingdom: the Starlit Ballroom
def enchanted():
    R, H = 5.4, 4.6
    bays, step = 7, np.radians(30)
    w = 2 * R * np.tan(step / 2) + 0.02
    WALL, TRIM = "#e9cfe6", "#f7ecf4"
    for i in range(bays):
        th = (i - 3) * step
        at, yaw = (np.sin(th) * R, -0.14, -np.cos(th) * R), -th
        wall, rev, ol = arch_wall(w, H, 1.55, 0.42, 2.35, 0.32)
        put(wall, WALL, at=at, yaw=yaw); put(rev, TRIM, at=at, yaw=yaw)
        o = np.c_[ol, np.full(len(ol), 0.02)]
        put(tb(o, 0.045), TRIM, at=at, yaw=yaw); put(tb(o * [1.12, 1.03, 1] + [0, 0, 0.0], 0.018, 6), "#e8b64c", "gold", at=at, yaw=yaw)
        put(box(1.72, 0.09, 0.22, (0, 0.40, 0.0), 0.012), TRIM, at=at, yaw=yaw)
        # tracery: fine gold mullions and a rosette
        for x in (-0.26, 0.26):
            put(tb([[x, y, -0.2] for y in np.linspace(0.44, 2.75, 8)], 0.014, 6), "#e8b64c", "gold", at=at, yaw=yaw)
        for y in (1.05, 1.7, 2.35):
            put(tb([[x, y, -0.2] for x in np.linspace(-0.77, 0.77, 6)], 0.012, 6), "#e8b64c", "gold", at=at, yaw=yaw)
        a = np.linspace(0, 2 * np.pi, 28, endpoint=False)
        put(tb(np.c_[np.cos(a) * 0.24, 2.80 + np.sin(a) * 0.24, 0 * a - 0.2], 0.014, 6, True), "#e8b64c", "gold", at=at, yaw=yaw)
        # wainscot panels
        for x in (-0.62, 0, 0.62):
            q = np.array([[-.24, .08], [.24, .08], [.24, .30], [-.24, .30]]); q = np.concatenate([np.linspace(q[k], q[(k + 1) % 4], 5)[:-1] for k in range(4)])
            put(tb(np.c_[q[:, 0] + x, q[:, 1], 0 * q[:, 0] + 0.012], 0.011, 6, True), TRIM, at=at, yaw=yaw)
        # curtains gathered to each side
        for s in (1, -1):
            d = drape(s * 1.18, s * 0.56, 3.42, 0.02, 0.17, 5, 0.46, 0.045, 0.60)
            if s < 0:
                d = (d[0], np.asarray(d[1])[:, ::-1])
            put(d, "#c9538f" if i % 2 else "#b7478a", at=at, yaw=yaw)
            put(tb([[s * (1.18 - 0.37 * u), 1.38 + 0.03 * np.sin(u * 3.1), 0.25 + 0.015] for u in np.linspace(0, 1, 8)], 0.028), "#e8b64c", "gold", at=at, yaw=yaw)
        v = drape(-1.22, 1.22, 3.50, 3.02, 0.22, 9, 0, 0.05, n=90, m=8)
        v[0][:, 1] -= 0.16 * np.abs(np.sin(v[0][:, 0] / 1.22 * np.pi * 1.5)) * (3.50 - v[0][:, 1]) / 0.48
        put(inside_out(v), "#a63c7e", at=at, yaw=yaw)
        put(tb([[x, 3.51, 0.20] for x in np.linspace(-1.28, 1.28, 6)], 0.032), "#e8b64c", "gold", at=at, yaw=yaw)
    # columns between bays
    prof = [(0, 0), (.27, 0), (.27, .10), (.23, .13), (.24, .19), (.19, .24), (.165, .30), (.155, 3.35), (.17, 3.38), (.19, 3.42), (.16, 3.46), (.24, 3.66), (.29, 3.70), (.29, 3.80), (0, 3.80)]
    for i in range(bays + 1):
        th = (i - 3.5) * step
        r = R / np.cos(step / 2) - 0.20
        at = (np.sin(th) * r, -0.14, -np.cos(th) * r)
        put(lathe(prof, 48, 16, 0.10, 0.31, 3.3), "#f3e2ee", at=at)
        put(lathe([(.175, .235), (.205, .25), (.175, .275)], 28), "#e8b64c", "gold", at=at); put(lathe([(.17, 3.40), (.205, 3.42), (.17, 3.45)], 28), "#e8b64c", "gold", at=at)
        for k in range(8):  # leaf capital
            a = k * np.pi / 4; s = np.linspace(0, 1, 8)
            rr = .165 + .11 * s ** 2
            put(tb(np.stack([np.sin(a) * rr, 3.46 + .19 * np.sin(s * 1.9), np.cos(a) * rr], 1), .038 * (1 - .7 * s), 6, flat=0.4), "#e8b64c", "gold", at=at)
        # rose vine climbing the column
        s = np.linspace(0, 1, 60)
        vine = np.stack([np.sin(s * 11 + i) * .185, .2 + 2.5 * s, np.cos(s * 11 + i) * .185], 1)
        put(tb(vine, .012, 5), "#5d8a55", at=at)
        for k in range(3, 60, 6):
            rose(np.array(at) + vine[k] * [1.12, 1, 1.12], rng.uniform(.045, .07), ["#f3a9c9", "#fbe0ea", "#e56aa0"][k % 3])
    # entablature
    a = np.linspace(-3.6 * step, 3.6 * step, 60)
    r = R + 0.0
    for y, dr, rr, col, cl in ((3.72, -.05, .05, TRIM, "matte"), (3.86, -.09, .07, TRIM, "matte"), (4.02, -.16, .06, "#e8b64c", "gold"), (4.12, -.20, .05, TRIM, "matte")):
        put(tb(np.stack([np.sin(a) * (r + dr), 0 * a + y - .14, -np.cos(a) * (r + dr)], 1), rr, 8), col, cl)
    # open glass dome: gold ribs rising from the columns to a rosette
    s = np.linspace(0, 1, 26)
    for i in range(12):
        th = (i - 3.5) * step
        rr, yy = (R - .1) * np.cos(s * np.pi / 2 * .93), 3.98 + 2.5 * np.sin(s * np.pi / 2 * .93)
        put(tb(np.stack([np.sin(th) * rr, yy, -np.cos(th) * rr], 1), .038, 7), "#e8b64c", "gold")
    a = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    for f, w_ in ((.30, .020), (.55, .020), (.78, .024), (1.0, .045)):
        rr, y = (R - .1) * np.cos(f * np.pi / 2 * .93), 3.98 + 2.5 * np.sin(f * np.pi / 2 * .93)
        put(tb(np.stack([np.sin(a) * rr, 0 * a + y, -np.cos(a) * rr], 1), w_, 6, True), "#e8b64c", "gold")
    # garlands between capitals
    for i in range(bays):
        p = [np.array([np.sin(t) * (R - .35), 3.48, -np.cos(t) * (R - .35)]) for t in ((i - 3.5) * step, (i - 2.5) * step)]
        c = swag(p[0], p[1], .30, 0, 22)
        put(tb(c, .03, 6), "#5d8a55")
        for k in range(1, 21, 2):
            rose(c[k], rng.uniform(.055, .085), ["#f3a9c9", "#fbe0ea", "#e56aa0", "#d9b3f0"][k // 2 % 4])
    # dais with two steps (doll stands at y = 0)
    for r0, y1, y0, col in ((1.55, 0, -.07, "#f6e6f1"), (1.85, -.07, -.14, "#eed5e8")):
        put(lathe([(r0 - .02, y1), (r0, y1 - .012), (r0, y0)], 72), col)
        a = np.linspace(0, 2 * np.pi, 90, endpoint=False)
        put(tb(np.stack([np.sin(a) * (r0 + .002), 0 * a + y1 - .02, np.cos(a) * (r0 + .002)], 1), .010, 6, True), "#e8b64c", "gold")
    # vanity with swan mirror, left
    V_ = (-2.35, -.14, -2.55); yv = .70
    put(box(1.15, .07, .48, (0, .78, 0), .015), "#fdf3f8", at=V_, yaw=yv); put(box(1.05, .17, .42, (0, .66, 0), .012), "#f4cfe2", at=V_, yaw=yv)
    for x in (-.32, 0, .32):
        put(sphere((x, .66, .225), .018, 8, 6), "#e8b64c", "gold", at=V_, yaw=yv)
        q = np.array([[-.13, .6], [.13, .6], [.13, .72], [-.13, .72]]); q = np.concatenate([np.linspace(q[k], q[(k + 1) % 4], 4)[:-1] for k in range(4)])
        put(tb(np.c_[q[:, 0] + x, q[:, 1], 0 * q[:, 0] + .212], .006, 5, True), "#e8b64c", "gold", at=V_, yaw=yv)
    for x in (-.48, .48):
        for z in (-.17, .17):
            s = np.linspace(0, 1, 12)
            put(tb(np.stack([x + np.sign(x) * .05 * np.sin(s * np.pi), .58 * (1 - s), z + 0 * s], 1), .032 - .016 * s, 8), "#fdf3f8", at=V_, yaw=yv)
    a = np.linspace(0, 2 * np.pi, 60, endpoint=False)
    fr = np.c_[np.sin(a) * .36, 1.38 + np.cos(a) * .47, 0 * a - .12]
    put(tb(fr, .042, 8, True), "#e8b64c", "gold", at=V_, yaw=yv)
    k = np.arange(60); put((np.concatenate([[[0, 1.38, -.12]], fr]), np.stack([0 * k, k + 1, (k + 1) % 60 + 1], 1)[:, ::-1]), "#cfe2ff", "glass", at=V_, yaw=yv)
    for s in (1, -1):  # two swans whose necks meet in a heart
        from scipy.interpolate import CubicSpline
        t = np.linspace(0, 1, 30)
        neck = CubicSpline(np.linspace(0, 1, 6), np.array([[.215, 1.875], [.262, 1.965], [.222, 2.075], [.125, 2.115], [.052, 2.062], [.040, 1.995]]))(t)
        neck = np.c_[s * neck[:, 0], neck[:, 1], 0 * t - .10]
        put(tb(neck, .036 * (1 - .48 * t), 10), "#fff6fb", at=V_, yaw=yv)
        h = neck[-1]; put(sphere(h, .027, 12, 8, (.95, 1.25, .95)), "#fff6fb", at=V_, yaw=yv)
        put(tb([h + [-s * .004, -.020, 0], h + [-s * .022, -.058, 0]], np.array([.013, .002]), 7), "#e8b64c", "gold", at=V_, yaw=yv)
        put(sphere((s * .285, 1.862, -.10), .078, 16, 10, (1.5, .80, .85)), "#fff6fb", at=V_, yaw=yv)
        for j in range(5):  # raised wing feathers
            q = np.linspace(0, 1, 12); L = .25 - .024 * j
            f = np.stack([s * (.245 + L * np.sin(q * 1.15) * (1 - .05 * j)), 1.885 + (.150 - .034 * j) * np.sin(q * 2.3) + .06 * q, -.075 + 0 * q - .006 * j], 1)
            put(tb(f, .021 * np.sin(np.clip(q * .9 + .16, 0, 1) * np.pi) + .003, 7, flat=.45), "#fbe3f0" if j % 2 else "#fff6fb", at=V_, yaw=yv)
    put(sphere((0, 1.905, -.09), .026, 8, 6, (1, 1.3, .7)), "#ff7db8", "glass", at=V_, yaw=yv, flat=True)
    for s in (1, -1):
        put(lathe([(0, .82), (.05, .82), (.05, .835), (.014, .85), (.014, .98), (.035, .99), (.0, .99)], 12), "#e8b64c", "gold", at=V_ + np.array([np.cos(-yv) * s * .45, 0, np.sin(-yv) * s * .45]))
        put(lathe([(.018, .99), (.018, 1.12), (0, 1.125)], 10), "#fffaf0", at=V_ + np.array([np.cos(-yv) * s * .45, 0, np.sin(-yv) * s * .45]))
        put(sphere((0, 1.155, 0), .018, 8, 6, (1, 1.9, 1)), "#ffcf7a", "glow", at=V_ + np.array([np.cos(-yv) * s * .45, 0, np.sin(-yv) * s * .45]))
    for x, h, c in ((-.2, .12, "#d9a6f0"), (-.08, .17, "#f7a8cf"), (.16, .10, "#a9d8ff")):
        put(lathe([(0, .815), (.035, .815), (.045, .815 + h * .3), (.012, .815 + h * .7), (.012, .815 + h * .85), (0, .815 + h * .85)], 14), c, at=V_, yaw=yv); put(sphere((x * 0, .825 + h, 0), .017, 8, 6), "#e8b64c", "gold", at=np.array(V_) + [x * .7, 0, x * .5 + .08])
    put(lathe([(0, .40), (.23, .40), (.25, .44), (.24, .50), (.12, .53), (0, .54)], 24), "#e56aa0", at=np.array(V_) + [.42, 0, .55])
    for k in range(4):
        a_ = k * np.pi / 2 + .5; s = np.linspace(0, 1, 8)
        put(tb(np.stack([np.sin(a_) * (.17 + .05 * np.sin(s * np.pi)), .40 * (1 - s), np.cos(a_) * (.17 + .05 * np.sin(s * np.pi))], 1), .02, 7), "#e8b64c", "gold", at=np.array(V_) + [.42, 0, .55])
    # chaise longue, right
    C_ = (2.45, -.14, -2.5); yc = -.62
    put(inside_out(rbox(np.array([0, .36, 0]), (.80, .11, .33), exp=.35)), "#c76aa8", at=C_, yaw=yc)
    s = np.linspace(0, 1, 24)
    back = np.stack([.78 - .55 * s ** 1.4 * 1.1, .50 + .50 * np.sin(np.clip(1 - s, 0, 1) * np.pi / 2) ** 1.3, 0 * s - .28], 1)
    put(tb(back, .085, 10), "#b7558f", at=C_, yaw=yc); put(tb(back + [0, .075, .02], .018, 6), "#e8b64c", "gold", at=C_, yaw=yc)
    put(inside_out(rbox(np.array([.55, .62, -.20]), (.22, .20, .07), exp=.5)), "#c76aa8", at=C_, yaw=yc)
    put(tb([[.80, .42 + .28 * np.sin(q), .30 * np.cos(q)] for q in np.linspace(.0, np.pi, 14)], .06, 9), "#b7558f", at=C_, yaw=yc)
    put(inside_out(rbox(np.array([-.45, .53, .02]), (.17, .09, .17), exp=.55)), "#fbe0ea", at=C_, yaw=yc)
    for x in (-.66, .66):
        for z in (-.24, .24):
            put(tb([[x + np.sign(x) * .03 * np.sin(q * 3), .27 * (1 - q), z] for q in np.linspace(0, 1, 8)], .028, 8), "#e8b64c", "gold", at=C_, yaw=yc)
    # tall candelabra pair
    for s_ in (1, -1):
        at = np.array([s_ * 3.15, -.14, -1.2 if s_ > 0 else -1.0])
        put(lathe([(0, 0), (.17, 0), (.17, .03), (.06, .07), (.03, .14), (.022, .7), (.045, .74), (.022, .78), (.022, 1.35), (.05, 1.38), (.02, 1.42), (.02, 1.5)], 18), "#e8b64c", "gold", at=at)
        for k in range(5):
            a_ = k * 2 * np.pi / 5; q = np.linspace(0, 1, 14)
            c = np.stack([np.sin(a_) * .26 * q, 1.42 - .10 * np.sin(q * np.pi) + .16 * q ** 2, np.cos(a_) * .26 * q], 1)
            put(tb(c, .012, 6), "#e8b64c", "gold", at=at); e = c[-1]
            put(lathe([(0, 0), (.035, .0), (.04, .02), (0, .02)], 10), "#e8b64c", "gold", at=at + e); put(lathe([(.016, .02), (.016, .17), (0, .175)], 9), "#fffaf0", at=at + e); put(sphere((0, .205, 0), .017, 8, 6, (1, 2, 1)), "#ffcf7a", "glow", at=at + e)
    # chandelier
    at = np.array([0, 2.72, -2.6])
    put(tb([[0, y, 0] for y in np.linspace(.3, 2.0, 5)], .015, 6), "#e8b64c", "gold", at=at); put(lathe([(0, -.18), (.03, -.15), (.09, -.05), (.05, .05), (.10, .14), (.03, .3), (0, .32)], 18), "#e8b64c", "gold", at=at)
    for ring, (rr, yy, nn) in enumerate(((.62, 0, 10), (.36, .22, 6))):
        a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
        put(tb(np.stack([np.sin(a) * rr, 0 * a + yy, np.cos(a) * rr], 1), .014, 6, True), "#e8b64c", "gold", at=at)
        for k in range(nn):
            a_ = k * 2 * np.pi / nn; d = np.array([np.sin(a_), 0, np.cos(a_)]); q = np.linspace(0, 1, 12)[:, None]
            put(tb(d * rr * q + np.array([0, 1, 0]) * (yy - .13 * np.sin(q * np.pi)), .010, 5), "#e8b64c", "gold", at=at)
            put(lathe([(.014, .0), (.014, .11), (0, .115)], 8), "#fffaf0", at=at + d * rr + [0, yy, 0]); put(sphere((0, .145, 0), .016, 8, 6, (1, 2, 1)), "#ffcf7a", "glow", at=at + d * rr + [0, yy, 0])
            for j in range(5):
                put(sphere((0, 0, 0), .011 + .004 * (j == 4), 6, 4, (1, 1.5, 1)), "#dff0ff", "glass", at=at + d * rr + [0, yy - .04 - .035 * j, 0], flat=True)
            c = swag(d * rr + [0, yy, 0], np.array([np.sin(a_ + 2 * np.pi / nn), 0, np.cos(a_ + 2 * np.pi / nn)]) * rr + [0, yy, 0], .08, 0, 9)
            for q_ in c[1:-1]:
                put(sphere(q_, .009, 6, 4), "#dff0ff", "glass", at=at, flat=True)
    # the castle on its hill, seen through the windows
    STONE, STONE2, ROOF, ROOF2 = "#b9a6e6", "#9f8cd8", "#e0609f", "#8f5bd0"

    def window(x, y, z, k, a=0.0):
        """Round-topped lit window facing the ballroom."""
        q = np.linspace(0, np.pi, 9)
        ol = np.concatenate([[[-k, -1.5 * k], [k, -1.5 * k]], np.stack([np.cos(q) * k, np.sin(q) * k * 1.2 + k * .4], 1)])
        c = np.r_[[[0, 0]], ol]; i = np.arange(1, len(c))
        put((np.c_[c, 0 * c[:, 0]], np.stack([0 * i, i, np.roll(i, -1)], 1)), "#c79c74", "glow", at=(x + np.sin(a) * .02, y, z), yaw=a)

    def tower(x, z, r, h, y0=-4.0, roof=ROOF, col=STONE, rows=2, flag=True):
        put(lathe([(r * 1.12, y0), (r * 1.04, y0 + .6), (r, h - r * .6), (r * 1.10, h - r * .35), (r * 1.34, h), (r * 1.34, h + r * .42), (r * 1.20, h + r * .42), (r * 1.20, h + r * .30), (0, h + r * .30)], 22), col, "far", at=(x, 0, z))
        for k in range(11):  # battlements
            t = k * 2 * np.pi / 11
            put(box(r * .30, r * .30, r * .18, (0, h + r * .55, r * 1.27), 0.0), col, "far", at=(x, 0, z), yaw=t)
        s = np.linspace(0, 1, 9)  # witch-hat roof with a gentle flare
        put(lathe([(r * (1.22 * (1 - q) ** 1.25 + .0), h + r * (.30 + 4.6 * q)) for q in s], 22), roof, "far", at=(x, 0, z))
        top = h + r * 4.85
        put(sphere((0, top, 0), r * .13, 8, 6), "#ffd36b", "far", at=(x, 0, z)); put(tb([[0, top, 0], [0, top + r * 1.3, 0]], r * .035, 5), "#ffd36b", "far", at=(x, 0, z))
        if flag:
            u, v = np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 3), indexing="ij")
            P = np.stack([u * r * 1.1, top + r * 1.25 - v * r * .55 * (1 - u * .85) - u * r * .2, .06 * np.sin(u * 7)], -1).reshape(-1, 3); T = grid_tris(9, 3)
            put((np.r_[P, P], np.r_[T, T[:, ::-1] + len(P)]), "#ff8fc4", "far", at=(x, 0, z))
        for j in range(rows):
            for a in (-.55, .12, .75) if r > .6 else (-.2, .5):
                window(x + np.sin(a) * r * 1.03, h - r * (1.5 + 2.1 * j) - .25 * (a > .3), z + np.cos(a) * r * 1.03, r * .17, a)

    def curtain_wall(x0, x1, z, h):
        put(box(abs(x1 - x0), h + 4, .5, ((x0 + x1) / 2, (h - 4) / 2, z), 0.0), STONE2, "far")
        n = int(abs(x1 - x0) / .42)
        for k in range(n):
            put(box(.22, .26, .55, (x0 + (k + .5) * (x1 - x0) / n, h + .12, z), 0.0), STONE2, "far")

    Z = -21.0
    put(box(4.6, 9.0, 2.0, (0, 0.6, Z), 0.0), STONE, "far")  # the keep and its gable
    for sx in (1, -1):
        put(tb([[sx * 2.35, 5.05, Z + 1.0], [0, 7.1, Z + 1.0]], .13, 6), "#ffd36b", "far")
    put((np.array([[-2.35, 5.05, Z + .98], [2.35, 5.05, Z + .98], [0, 7.1, Z + .98]]), np.array([[0, 1, 2]])), STONE, "far")
    a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    disc = np.c_[np.cos(a) * .55, 5.65 + np.sin(a) * .55, 0 * a + Z + 1.04]
    put((np.r_[[[0, 5.65, Z + 1.04]], disc], np.stack([0 * np.arange(40), np.arange(40) + 1, (np.arange(40) + 1) % 40 + 1], 1)), "#b06a86", "glow"); put(tb(disc, .07, 6, True), "#ffd36b", "far")
    for k in range(6):
        t = k * np.pi / 6; put(tb([[np.cos(t) * .55, 5.65 + np.sin(t) * .55, Z + 1.06], [-np.cos(t) * .55, 5.65 - np.sin(t) * .55, Z + 1.06]], .025, 5), "#ffd36b", "far")
    for x in (-1.5, -.5, .5, 1.5):
        for y in (3.9, 2.4):
            window(x, y, Z + 1.03, .24)
    for x, dz, r, h, rf in ((-2.6, .6, .85, 6.6, ROOF), (2.6, .6, .85, 6.0, ROOF), (-1.1, -1.6, .75, 8.6, ROOF2), (1.25, -1.8, .62, 7.8, ROOF), (-5.2, .3, .72, 4.7, ROOF2), (5.4, .2, .78, 5.1, ROOF2), (-8.2, 0, .62, 3.4, ROOF), (8.6, 0, .66, 3.8, ROOF), (-3.9, -1.8, .5, 6.2, ROOF), (4.0, -1.6, .46, 6.7, ROOF2)):
        tower(x, Z + dz, r, h, roof=rf)
    curtain_wall(-8.2, -2.6, Z + .4, 2.3); curtain_wall(2.6, 8.6, Z + .4, 2.5)
    u, v = np.meshgrid(np.linspace(-1, 1, 70), np.linspace(0, 1, 26), indexing="ij")  # rolling hills down to the terrace
    zz = -7.5 - 26 * v
    yy = -2.4 + 1.9 * np.exp(-((zz - Z) / 5.0) ** 2) * np.exp(-(u * 26 / 13) ** 2) + .55 * np.sin(u * 9 + v * 5) * np.sin(v * 7 + 1) + 1.0 * smooth(.75, 1, v) + 2.2 * np.abs(u) ** 3
    put(inside_out((np.stack([u * 26, yy, zz], -1).reshape(-1, 3), grid_tris(70, 26))), "#5a5aa6", "far")
    for k in range(110):  # round storybook trees
        x, z = rng.uniform(-20, 20), rng.uniform(-18.5, -9.5); f = (-z - 7.5) / 26
        y = -2.4 + 1.9 * np.exp(-((z - Z) / 5.0) ** 2) * np.exp(-(x / 13) ** 2) + .55 * np.sin(x / 26 * 9 + f * 5) * np.sin(f * 7 + 1)
        r = rng.uniform(.28, .62); put(sphere((x, y + r * .7, z), r, 9, 6, (1, 1.15, 1)), tint(["#4f6fae", "#6a62b8", "#8a5fb4", "#4b5f9e"][k % 4], rng.uniform(.85, 1.15)), "far")
    lights = [("AREA", (np.sin(t) * 6.6, 2.0, -np.cos(t) * 6.6), t, 260, (.62, .70, 1.0), 2.4) for t in np.radians([-90, -60, -30, 0, 30, 60, 90])]
    pts = [((0, 2.75, -2.6), 95, (1, .74, .48), .5), ((3.15, 1.55, -1.2), 34, (1, .70, .42), .2), ((-3.15, 1.55, -1.0), 34, (1, .70, .42), .2), ((-2.0, 1.1, -2.2), 12, (1, .7, .45), .1), ((0, 3.6, 2.5), 150, (1, .80, .92), 1.2)]
    return lights, pts


# ---------------------------------------------------------------- Fashion District: the after-hours boutique
def district():
    W, Z, H = 9.2, -4.4, 3.9
    BL, PK, YL, PU, TQ = "#23202b", "#ff5fa8", "#ffc93c", "#8d5be0", "#27c4c9"
    # back wall with a wide loft window
    x0, x1, y0, y1 = -1.75, 1.75, .62, 3.0
    for q in ((-W / 2, x0, 0, H), (x1, W / 2, 0, H), (x0, x1, 0, y0), (x0, x1, y1, H)):
        put(box(q[1] - q[0], q[3] - q[2], .2, ((q[0] + q[1]) / 2, (q[2] + q[3]) / 2 - .14, Z - .1)), "#6b3f9c")
    for s in (1, -1):
        put(box(.2, H, 7.5, (s * W / 2, H / 2 - .14, Z + 3.7)), "#5a3490")
    for y in (.30, .36):
        put(box(W, .035, .03, (0, y, Z + .015)), PK)
    for x in np.linspace(x0, x1, 6):
        put(box(.05, y1 - y0, .10, (x, (y0 + y1) / 2 - .14, Z)), BL)
    for y in (y0, 1.4, 2.2, y1):
        put(box(x1 - x0 + .1, .05, .10, (0, y - .14, Z)), BL)
    put(box(x1 - x0 + .3, .06, .34, (0, y0 - .16, Z + .12), .01), "#f6eefc")
    # neon signs
    def neon(c, col, at, r=.02, closed=True):
        put(tb(c, r, 8, closed), col, "glow", at=at)
        put(tb(c - [0, 0, .035], r * .55, 5, closed), BL, at=at)
    neon(star2d(.36), "#ffe45c", (-2.75, 2.55, Z + .08), .022); neon(star2d(.24), PK, (-2.75, 2.55, Z + .08), .016)
    neon(heart2d(.33), "#ff4f9a", (2.75, 2.55, Z + .08), .022); neon(heart2d(.21) + [0, .01, 0], "#7ef0ff", (2.75, 2.55, Z + .08), .014)
    s = np.linspace(0, 1, 60)
    neon(np.stack([-1.5 + 3.0 * s, 3.36 + .07 * np.sin(s * 6 * np.pi), 0 * s], 1), "#c08bff", (0, 0, Z + .08), .02, False)
    neon(np.stack([-1.5 + 3.0 * s, 3.36 - .07 * np.sin(s * 6 * np.pi), 0 * s], 1), "#7ef0ff", (0, 0, Z + .08), .02, False)
    # clothes rails with hanging outfits
    def hanging(col, col2, at, yaw, L, kind):
        put(tb([[-.17, -.06, 0], [-.08, -.01, 0], [0, .02, 0], [.08, -.01, 0], [.17, -.06, 0]], .008, 5), "#e8b64c", "gold", at=at, yaw=yaw)
        n = 20; v = np.linspace(0, 1, 12)
        prof = np.interp(v, [0, .12, .4, 1], [.05, .16, .12 if kind else .15, .24 if kind else .16])
        a = np.linspace(0, 2 * np.pi, n, endpoint=False)
        p = np.stack([np.cos(a)[:, None] * prof, np.tile(-.03 - L * v, (n, 1)), np.sin(a)[:, None] * (.035 + .035 * v) * (1 + .5 * np.cos(a * 5)[:, None] * v)], -1).reshape(-1, 3)
        c = np.where((np.tile(v, n) > .42)[:, None], rgb(col2), rgb(col)); put((p, grid_tris(n, 12, True)), c, at=at, yaw=yaw)
    for sx, cols in ((-1, [(PK, "#ffffff"), (TQ, TQ), (YL, BL), ("#ffffff", PK), (PU, YL), ("#ff8a4c", "#ff8a4c")]), (1, [(PU, PU), ("#ffffff", "#4a6fa8"), (PK, PK), (BL, YL), ("#8be0c0", "#ffffff"), ("#4a6fa8", "#4a6fa8")])):
        x, z = sx * 3.15, -2.9; yaw = -sx * .55
        P = [[-.75, 0, 0], [-.75, 1.62, 0], [.75, 1.62, 0], [.75, 0, 0]]
        for a, b in zip(P[:-1], P[1:]):
            put(tb(np.linspace(a, b, 4), .022, 8), "#d9d6e6", "gold", at=(x, -.14, z), yaw=yaw)
        for q in (-.75, .75):
            put(tb([[q, .02, -.25], [q, .02, .25]], .022, 8), "#d9d6e6", "gold", at=(x, -.14, z), yaw=yaw)
        for k, (a, b) in enumerate(cols):
            q = -.6 + k * .24
            put(tb([[q, 1.55, 0], [q, 1.60, .0], [q, 1.63, .02]], .006, 5), "#d9d6e6", "gold", at=(x, -.14, z), yaw=yaw)
            c, s_ = np.cos(yaw), np.sin(yaw); hanging(a, b, (x + q * c, 1.40, z - q * s_), yaw + 1.05, rng.uniform(.62, .98), k % 2)
    # shoe and bag shelves on the back wall
    for sx in (-1, 1):
        for j, y in enumerate((.72, 1.22, 1.72)):
            put(box(1.35, .045, .30, (sx * 2.78, y, Z + .16), .008), "#f6eefc")
            for k in range(3):
                at = np.array([sx * 2.78 - .42 + .42 * k, y + .022, Z + .17]); col = [PK, YL, TQ, PU, "#ffffff", BL, "#ff8a4c"][(k + j * 2 + (sx > 0)) % 7]
                if (j + k) % 3 == 0:  # platform boot
                    for d in (-.055, .055):
                        put(inside_out(rbox(np.array([d, .055, .03]), (.042, .035, .09), exp=.5)), col, at=at); put(box(.08, .04, .17, (d, .02, .03), .008), BL, at=at); put(lathe([(.036, .06), (.04, .30), (.03, .30)], 14), col, at=at + [d, 0, -.02])
                elif (j + k) % 3 == 1:  # handbag
                    put(inside_out(rbox(np.array([0, .10, 0]), (.13, .09, .05), exp=.4, taper=.1)), col, at=at); put(tb([[.09 * np.cos(q), .17 + .10 * np.sin(q), 0] for q in np.linspace(0, np.pi, 12)], .010, 6), BL if col != BL else PK, at=at); put(sphere((0, .10, .055), .016, 8, 6), "#e8b64c", "gold", at=at)
                else:  # stacked boxes
                    put(box(.26, .11, .19, (0, .055, 0), .006), col, at=at); put(box(.22, .09, .17, (.01, .158, 0), .006), "#ffffff", at=at); put(box(.27, .025, .20, (0, .108, 0)), tint(col, .85), at=at)
    # runway platform edged with bulbs
    for sx, sz, yy, hh, col in ((1.9, 1.9, -.045, .09, "#f3e9ff"), (2.2, 2.2, -.115, .05, PK)):
        p, t = rbox(np.array([0, yy, 0]), (sx, hh / 2, sz), exp=.18, n=64, m=8); put((p, t), col) if yy < -.05 else put((p[(p[:, 1] < 0.1)], t), col)
    a = np.linspace(0, 2 * np.pi, 44, endpoint=False)
    f = lambda v: np.sign(v) * np.abs(v) ** .18
    for q in a:
        put(sphere((f(np.cos(q)) * 2.05, -.075, f(np.sin(q)) * 2.05), .028, 8, 6), "#fff0b8", "glow")
    # bulb mirror, left front
    M_ = (-2.55, -.14, -1.75); ym = .85
    q = np.array([[-.42, .35], [.42, .35], [.42, 1.95], [-.42, 1.95]]); fr = np.concatenate([np.linspace(q[k], q[(k + 1) % 4], 9)[:-1] for k in range(4)])
    put(tb(np.c_[fr, 0 * fr[:, :1]], .055, 8, True), PK, at=M_, yaw=ym); put((np.c_[q, [0.01] * 4], np.array([[0, 1, 2], [0, 2, 3]])), "#d8ecff", "glass", at=M_, yaw=ym)
    for b in fr[::2]:
        put(sphere((b[0], b[1], .055), .032, 10, 7), "#fff0b8", "glow", at=M_, yaw=ym)
    for x in (-.4, .4):
        put(tb([[x, .35, 0], [x * 1.1, 0, .16]], .03, 8), BL, at=M_, yaw=ym); put(tb([[x, .35, 0], [x * 1.1, 0, -.16]], .03, 8), BL, at=M_, yaw=ym)
    # giant lipstick and beanbag, right front
    L_ = (2.75, -.14, -1.55)
    put(lathe([(0, 0), (.21, 0), (.21, .50), (.19, .52), (.19, .56), (0, .56)], 28), BL, at=L_); put(lathe([(.17, .56), (.17, .84), (.155, .86), (0, .86)], 28), "#e8b64c", "gold", at=L_)
    p, t = lathe([(.14, .86), (.14, 1.18), (.135, 1.24), (.11, 1.30), (.05, 1.335), (0, 1.34)], 28); p[:, 1] += np.where(p[:, 1] > 1.1, p[:, 0] * .75 * (p[:, 1] - 1.1) * 4, 0); put((p, t), "#ff2f7d", at=L_)
    put(inside_out(rbox(np.array([0, .24, 0]), (.42, .26, .40), exp=.75, taper=.35)), TQ, at=(3.45, -.14, -.9))
    # speakers and a boombox
    put(box(.46, .30, .20, (0, .15, 0), .02), "#ffffff", at=(-3.35, -.14, -1.0), yaw=.7)
    for x in (-.13, .13):
        put(tb([[x + .075 * np.cos(q), .14 + .075 * np.sin(q), .105] for q in np.linspace(0, 2 * np.pi, 20, endpoint=False)], .012, 6, True), PK, at=(-3.35, -.14, -1.0), yaw=.7); put(sphere((x, .14, .10), .055, 10, 6, (1, 1, .25)), BL, at=(-3.35, -.14, -1.0), yaw=.7)
    put(tb([[-.17, .3, 0], [-.15, .40, 0], [.15, .40, 0], [.17, .3, 0]], .013, 6), "#d9d6e6", "gold", at=(-3.35, -.14, -1.0), yaw=.7)
    # ceiling truss with spots, disco ball
    for z in (-1.6, -1.9):
        put(tb([[-W / 2, 3.42, z], [W / 2, 3.42, z]], .025, 6), BL); 
    for x in np.linspace(-4, 4, 17):
        put(tb([[x, 3.42, -1.6], [x + .25, 3.42, -1.9]], .014, 5), BL)
    for x, c in ((-2.4, "#ff9ad0"), (-.8, "#fff0b8"), (.8, "#fff0b8"), (2.4, "#9adfff")):
        put(tb([[x, 3.38, -1.7], [x * .92, 3.18, -1.55]], np.array([.07, .10]), 12), BL); put(sphere((x * .915, 3.165, -1.54), .08, 12, 6, (1, .3, 1)), c, "glow")
    p, t = sphere((0, 0, 0), .24, 24, 14); put((p, t), "#eef0ff", "gold", at=(0, 2.80, -2.7), flat=True); put(tb([[0, 3.04, -2.7], [0, 3.8, -2.7]], .008, 5), BL)
    # posters
    for x, c1, c2, sh in ((-4.45, PK, YL, "star"), (4.45, TQ, PK, "heart")):
        s_ = 1 if x < 0 else -1
        for z, y in ((-3.1, 1.75), (-1.6, 1.75)):
            put(box(.03, 1.1, .8, (x, y, z)), "#ffffff"); put(box(.035, 1.0, .7, (x + s_ * .003, y, z)), c1 if z < -2 else c2)
            o = star2d(.24) if sh == "star" else heart2d(.24); put(tb(o[:, [2, 1, 0]] + [s_ * .03, 0, 0], .028, 6, True), "#ffffff", at=(x, y, z))
    # skyline
    for k in range(64):
        x, z = rng.uniform(-15, 15), rng.uniform(-26, -12); w, h = rng.uniform(.9, 2.0), rng.uniform(1.5, 7.0) * (.7 + .5 * np.exp(-(x / 7) ** 2))
        c = ["#3c2a78", "#4a2f8c", "#5b3aa0", "#2f2766"][k % 4]; put(box(w, h + 6, w, (x, h / 2 - 4.5, z)), c, "far")
        top = h / 2 - 4.5 + (h + 6) / 2
        for _ in range(int(h * 4)):
            put(box(.11, .15, .02, (x + rng.integers(-3, 4) * w / 8, top - .25 - rng.integers(0, int(h / .3) + 3) * .3, z + w / 2 + .01)), ["#ffe08a", "#ff9ad0", "#9adfff", "#fff3c8"][rng.integers(4)], "glow")
        if k % 9 == 0:
            put(tb([[x, top, z], [x, top + 1.2, z]], .03, 5), c, "far"); put(sphere((x, top + 1.25, z), .07, 6, 5), "#ff4f7a", "glow")
    lights = [("AREA", (0, 1.7, Z - .8), 0, 150, (.62, .45, 1), 2.6)]
    pts = [((-2.75, 2.45, Z + .45), 38, (1, .78, .30), .2), ((2.75, 2.45, Z + .45), 42, (1, .25, .55), .2), ((0, 3.2, Z + .5), 30, (.7, .6, 1), .4), ((-2.2, 1.3, -1.4), 36, (1, .85, .6), .3),
           ((-2.4, 3.0, -1.2), 60, (1, .5, .75), .15), ((2.4, 3.0, -1.2), 60, (.5, .8, 1), .15), ((0, 3.3, .8), 190, (1, .88, .92), .7), ((0, .0, 2.4), 18, (1, .85, .6), .8)]
    return lights, pts


# ---------------------------------------------------------------- bake + export
def to_blender(p):
    return np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1)


def mesh_object(name, parts):
    P, T, C, o = [], [], [], 0
    for p, t, c in parts:
        P.append(p); T.append(np.asarray(t) + o); C.append(c); o += len(p)
    P, T, C = to_blender(np.concatenate(P)), np.concatenate(T), np.concatenate(C)
    e = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) > 1e-9
    T = T[e]
    me = bpy.data.meshes.new(name)
    me.from_pydata(P.tolist(), [], T.tolist())
    ca = me.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
    ca.data.foreach_set("color", np.c_[C, np.ones(len(C))].ravel().astype(np.float32))
    me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    m = bpy.data.materials.new(name)
    if hasattr(m, "use_nodes"):
        m.use_nodes = True
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Color"
    nt.links.new(vc.outputs[0], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.6
    if name == "gold":
        bs.inputs["Metallic"].default_value = 0.4
    if name in ("glow", "far"):
        nt.links.new(vc.outputs[0], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = 3.0 if name == "glow" else 0.25
    me.materials.append(m)
    return ob


def refine(p, t, c, longest=0.15):
    """Split long edges so light baked into vertices has somewhere to live."""
    p, t, c = np.asarray(p, float), np.asarray(t), np.asarray(c, float)
    for _ in range(9):
        e = np.linalg.norm(p[t] - p[np.roll(t, -1, 1)], axis=2)
        big = e.max(1) > longest
        if not big.any():
            break
        f, k = t[big], np.argmax(e[big], 1)
        r = np.arange(len(f)); a, b, d = f[r, k], f[r, (k + 1) % 3], f[r, (k + 2) % 3]
        key = np.sort(np.stack([a, b], 1), 1)
        u, inv = np.unique(key, axis=0, return_inverse=True)
        m = len(p) + inv.ravel()
        p, c = np.concatenate([p, (p[u[:, 0]] + p[u[:, 1]]) / 2]), np.concatenate([c, (c[u[:, 0]] + c[u[:, 1]]) / 2])
        t = np.concatenate([t[~big], np.stack([a, m, d], 1), np.stack([m, b, d], 1)])
    return p, t, c


MOONLIT = {"toward": (-.62, .38, .69), "shade": (.42, .38, .66), "light": (1.05, .92, .80), "haze": (.36, .26, .62), "amount": .55, "below": 1.6}


def main(which, samples=64, build=None, floor=None, world=None, far=MOONLIT):
    """build() fills PARTS and returns (area lights, point lights). floor is the colour that bounces up from the
    ground, world is ((r, g, b), strength) of the surrounding light, far shades the distant scenery (see MOONLIT)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for v in PARTS.values():
        v.clear()
    lights, pts = (build or {"enchanted": enchanted, "district": district})[which]()
    PARTS["matte"] = [refine(*q) for q in PARTS["matte"]]
    obs = {k: mesh_object(k, v) for k, v in PARTS.items() if v}
    print({k: len(o.data.polygons) for k, o in obs.items()})
    # the floor takes part in the bounce but the game draws its own
    fl = mesh_object("floor", [(np.array([[-12, -.14, 12], [12, -.14, 12], [12, -.14, -7], [-12, -.14, -7]], float), np.array([[0, 1, 2], [0, 2, 3]]), np.tile(rgb(floor or ("#e7cfe4" if which == "enchanted" else "#8a5aa8")), (4, 1)))])
    sc = bpy.context.scene
    for kind, loc, yaw, power, col, sz in lights:
        d = bpy.data.lights.new("a", "AREA"); d.energy, d.color, d.size = power, col, sz
        o = bpy.data.objects.new("a", d); bpy.context.collection.objects.link(o)
        o.location = to_blender(np.array([loc]))[0]
        o.rotation_euler = (np.pi / 2 * .93, 0, -yaw)
    for loc, power, col, r in pts:
        d = bpy.data.lights.new("p", "POINT"); d.energy, d.color, d.shadow_soft_size = power, col, r
        o = bpy.data.objects.new("p", d); bpy.context.collection.objects.link(o); o.location = to_blender(np.array([loc]))[0]
    w = bpy.data.worlds.new("w"); sc.world = w
    if hasattr(w, "use_nodes"):
        w.use_nodes = True
    bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg:
        col, k = world or (((.35, .28, .55) if which == "enchanted" else (.28, .16, .42)), .8)
        bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = k
    sc.render.engine = "CYCLES"; sc.cycles.samples = samples; sc.cycles.device = "CPU"; sc.cycles.max_bounces = 5
    ob = obs["matte"]
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    me = ob.data
    me.color_attributes.new("Baked", "FLOAT_COLOR", "POINT")
    me.color_attributes.active_color_index = [c.name for c in me.color_attributes].index("Baked")
    sc.render.bake.target = "VERTEX_COLORS"
    sc.render.bake.use_pass_direct = sc.render.bake.use_pass_indirect = sc.render.bake.use_pass_color = True
    bpy.ops.object.bake(type="DIFFUSE", target="VERTEX_COLORS")
    lit = np.empty(len(me.vertices) * 4, np.float32)
    me.color_attributes["Baked"].data.foreach_get("color", lit)
    lit = lit.reshape(-1, 4)[:, :3]
    # one light pass of neighbour averaging hides sampling noise without losing form
    e = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2)
    # panels that meet flush share their light too, or the seams between them show
    pos, nor, own = (np.empty(len(me.vertices) * k, np.float32) for k in (3, 3, 4))
    me.vertices.foreach_get("co", pos); me.vertex_normals.foreach_get("vector", nor); me.color_attributes["Color"].data.foreach_get("color", own)
    key = np.round(np.concatenate([pos.reshape(-1, 3) * 1000, nor.reshape(-1, 3) * 5, own.reshape(-1, 4)[:, :3] * 50], 1)).astype(np.int32)
    seam = np.unique(key, axis=0, return_inverse=True)[1].ravel(); many = np.bincount(seam)
    for _ in range(4):
        acc, n = lit.copy(), np.ones(len(lit))
        for x, y in ((0, 1), (1, 0)):
            np.add.at(acc, e[:, x], lit[e[:, y]]); np.add.at(n, e[:, x], 1)
        lit = acc / n[:, None]
        lit = np.stack([np.bincount(seam, lit[:, i])[seam] / many[seam] for i in range(3)], 1)
    k = float(np.percentile(lit.max(1), 99)); print("range", k)
    export(which, obs, {"matte": np.clip(lit / k, 0, 1)}, k, far)


def export(which, obs, colors, scale, far=MOONLIT):
    """Lean GLB: float positions, byte normals, 16-bit linear colours."""
    import json
    import struct
    buf, views, acc, meshes = bytearray(), [], [], []

    def add(a, ctype, kind, target, norm=False, mm=False):
        while len(buf) % 4:
            buf.append(0)
        views.append({"buffer": 0, "byteOffset": len(buf), "byteLength": a.nbytes, "target": target, **({"byteStride": a.nbytes // len(a)} if target == 34962 else {})})
        buf.extend(a.tobytes())
        acc.append({"bufferView": len(views) - 1, "componentType": ctype, "count": len(a), "type": kind, **({"normalized": True} if norm else {}), **({"min": a.min(0).tolist(), "max": a.max(0).tolist()} if mm else {})})
        return len(acc) - 1
    names = list(obs)
    for name in names:
        me = obs[name].data
        nv, nf = len(me.vertices), len(me.polygons)
        p, n, c, t = np.empty(nv * 3, np.float32), np.empty(nv * 3, np.float32), np.empty(nv * 4, np.float32), np.empty(nf * 3, np.int32)
        me.vertices.foreach_get("co", p); me.vertex_normals.foreach_get("vector", n); me.polygons.foreach_get("vertices", t)
        me.color_attributes["Color"].data.foreach_get("color", c)
        yup = lambda q: np.stack([q[:, 0], q[:, 2], -q[:, 1]], 1)
        p, n, c = yup(p.reshape(-1, 3)), yup(n.reshape(-1, 3)), c.reshape(-1, 4)[:, :3]
        c = colors.get(name, c)
        if name == "far":  # lit from one side, sinking into haze
            y = p[:, 1:2]
            lit = np.clip(n @ np.array(far["toward"]), 0, 1)[:, None]
            c = c * (np.array(far["shade"]) + lit * np.array(far["light"]))
            fog = np.clip((far["below"] - y) / 5.0, 0, 1) * far["amount"] * np.clip((-p[:, 2:3] - 9) / 9, 0, 1)
            c = c * (1 - fog) + np.array(far["haze"]) * fog
        n8 = np.c_[np.round(n * 127), np.zeros(nv)].astype(np.int8)
        c16 = np.c_[np.round(np.clip(c, 0, 1) * 65535), np.full(nv, 65535)].astype(np.uint16)
        at = {"POSITION": add(p.astype("<f4"), 5126, "VEC3", 34962, mm=True), "NORMAL": add(n8, 5120, "VEC4", 34962, True), "COLOR_0": add(c16, 5123, "VEC4", 34962, True)}
        acc[at["NORMAL"]]["type"] = "VEC3"
        small = nv < 65536
        ix = add(t.reshape(-1, 1).astype("<u2" if small else "<u4"), 5123 if small else 5125, "SCALAR", 34963)
        meshes.append({"name": name, "primitives": [{"attributes": at, "indices": ix, "material": len(meshes)}]})
    j = {"asset": {"version": "2.0", "generator": "dollverse sets"}, "extensionsUsed": ["KHR_mesh_quantization"], "extensionsRequired": ["KHR_mesh_quantization"], "scene": 0,
         "scenes": [{"nodes": list(range(len(meshes))), "extras": {"range": scale}}], "nodes": [{"mesh": i, "name": m["name"]} for i, m in enumerate(meshes)], "meshes": meshes,
         "materials": [{"name": n} for n in names], "accessors": acc, "bufferViews": views, "buffers": [{"byteLength": len(buf)}]}
    js = json.dumps(j).encode(); js += b" " * (-len(js) % 4)
    buf.extend(b"\0" * (-len(buf) % 4))
    os.makedirs(OUT, exist_ok=True)
    with open(f"{OUT}/{which}.glb", "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(buf)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(buf), b"BIN\0") + bytes(buf))
    print("done", os.path.getsize(f"{OUT}/{which}.glb"))


if __name__ == "__main__":
    main(sys.argv[1], *(int(x) for x in sys.argv[2:]))
