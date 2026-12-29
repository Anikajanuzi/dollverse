"""More rooms for the first two worlds: Enchanted Kingdom and Fashion District.
   python3 pipeline/rooms.py <room> [samples]      rooms: see ROOMS at the end
Output: assets/sets/<room>.glb, baked like the first sets (see sets.py)."""
import os
import sys

import bpy
import numpy as np

import sets
from sets import PARTS, drape, heart2d, lathe, main, rgb, rose, star2d, swag, tb
from sets import tint as shade
from shapes import grid_tris, rbox, smooth, sphere

G = -.14  # the ground; the doll stands on a dais whose top is y = 0
GOLD = "#e8b64c"
rng = np.random.default_rng(11)


# ---------------------------------------------------------------- toolkit
def add(m, col, cls="matte", at=(0, 0, 0), yaw=0.0, face=None, flat=False, scale=1.0, tilt=0.0):
    """Adds a shape with its outside facing out. face: for open sheets, the direction their front should look."""
    p, t = np.asarray(m[0], float) * scale, np.asarray(m[1])
    n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    s = (n @ np.asarray(face, float)).sum() if face is not None else (n * (p[t].mean(1) - p.mean(0))).sum()
    if s < 0:
        t = t[:, ::-1]
    if tilt:
        c, d = np.cos(tilt), np.sin(tilt); p = np.stack([p[:, 0] * c - p[:, 1] * d, p[:, 0] * d + p[:, 1] * c, p[:, 2]], 1)
    sets.put((p, t), col, cls, at, yaw, 1.0, flat)


def box(sx, sy, sz, c=(0, 0, 0), b=0.0, even=True):
    """sets.box with every face, chamfers too, turned outwards. Walls come in even squares, so baked light lies smoothly on them."""
    if even and sorted((sx, sy, sz))[1] > .6:
        P, T, k, h = [], [], 0, np.array([sx, sy, sz]) / 2
        for ax in range(3):
            u, v = [i for i in range(3) if i != ax]; nu, nv = (max(2, int(np.ceil(2 * h[i] / .14)) + 1) for i in (u, v))
            for s in (-1, 1):
                q = np.zeros((nu * nv, 3)); q[:, u] = np.repeat(np.linspace(-h[u], h[u], nu), nv); q[:, v] = np.tile(np.linspace(-h[v], h[v], nv), nu); q[:, ax] = s * h[ax]
                g = grid_tris(nu, nv); n = np.cross(q[g[0, 1]] - q[g[0, 0]], q[g[0, 2]] - q[g[0, 0]])[ax]
                P.append(q); T.append((g if n * s > 0 else g[:, ::-1]) + k); k += len(q)
        return np.concatenate(P) + np.array(c, float), np.concatenate(T)
    p, t = sets.box(sx, sy, sz, c, b); n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); bad = (n * (p[t].mean(1) - np.array(c))).sum(1) < 0
    t = np.array(t); t[bad] = t[bad][:, ::-1]; return p, t


def far_box(*a):
    """Distant buildings carry no baked light, so eight corners are enough."""
    return box(*a, even=False)


def local(at, yaw=0.0):
    """Placing several shapes together: returns add() bound to one spot."""
    at = np.array(at, float); c, s = np.cos(yaw), np.sin(yaw)

    def put(m, col, cls="matte", off=(0, 0, 0), turn=0.0, **k):
        o = np.array([off[0] * c + off[2] * s, off[1], -off[0] * s + off[2] * c])
        add(m, col, cls, at + o, yaw + turn, **k)
    return put


def soft(c, h, exp=.35, taper=0.0, n=28, m=14):
    return rbox(np.array(c, float), h, exp=exp, taper=taper, n=n, m=m)


def ring(r, y=0.0, n=60, sx=1.0):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.stack([np.sin(a) * r * sx, 0 * a + y, np.cos(a) * r], 1)


def disc(o):
    """Filled outline."""
    o = np.asarray(o, float); k = np.arange(len(o))
    return np.r_[[o.mean(0)], o], np.stack([0 * k, k + 1, (k + 1) % len(o) + 1], 1)


def slab(o, depth):
    """A flat cut-out with thickness, from an outline in x and y."""
    o = np.asarray(o, float)[:, :2]; n = len(o); k = np.arange(n); q = (k + 1) % n
    from scipy.spatial import Delaunay
    c = o.mean(0); f, b = np.c_[o, np.full(n, depth / 2)], np.c_[o, np.full(n, -depth / 2)]
    P = np.r_[f, b, f, b, [[*c, depth / 2], [*c, -depth / 2]]]
    T = np.r_[np.stack([0 * k + 4 * n, k, q], 1), np.stack([0 * k + 4 * n + 1, q + n, k + n], 1), np.stack([k + 2 * n, k + 3 * n, q + 3 * n], 1), np.stack([k + 2 * n, q + 3 * n, q + 2 * n], 1)]
    return P, T


def blend(a, b, k):
    k = np.clip(np.asarray(k, float), 0, 1)[:, None]
    return rgb(a) * (1 - k) + rgb(b) * k


def lumps(p, f=3.0, seed=0.0):
    x, y, z = (p * f).T
    return (np.sin(x * 1.7 + seed) * np.cos(y * 1.3 - z * .7 + seed) + .6 * np.sin(z * 2.3 + x * .9 + seed * 2) * np.cos(y * 2.9) + .4 * np.sin(x * 4.1 + y * 3.7 + z * 3.3)) / 2


def leaves(p, n, size, cols, cls="matte"):
    """Little pointed leaves at points p with normals n."""
    k = len(p)
    if not k:
        return
    n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    v = rng.normal(size=(k, 3)); u = np.cross(n, v); u /= np.linalg.norm(u, axis=1, keepdims=True); w = np.cross(n, u)
    s = size * rng.uniform(.65, 1.25, (k, 1)); lift = n * rng.uniform(.25, .8, (k, 1))
    P = np.stack([p - u * s, p + w * s * .48 + n * s * .12, p + (u + lift) * s, p - w * s * .48 + n * s * .12], 1).reshape(-1, 3)
    i = np.arange(k)[:, None] * 4
    C = np.array([rgb(c) for c in cols])[rng.integers(len(cols), size=k)] * rng.uniform(.78, 1.22, (k, 1))
    # facing out, so the baked light falls on the visible side
    T = np.concatenate([i + [0, 1, 2], i + [0, 2, 3]])
    nn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); bad = (nn * np.tile(n, (2, 1))).sum(1) < 0; T[bad] = T[bad][:, ::-1]
    sets.put((P, T), np.repeat(C, 4, 0), cls)


GREENS = ("#4f9a4c", "#6fb85a", "#3f8450", "#8ccb68")


def bush(at, r, sc=(1, 1, 1), cols=GREENS, dense=150, leaf=.055, cls="matte", rough=.10, flowers=(), many=0, size=.05):
    at, sc = np.array(at, float), np.array(sc, float)
    p, t = sphere((0, 0, 0), 1, 20, 14); n = p.copy()
    p = p * (1 + rough * lumps(p, 2.4, at[0] * 3))[:, None] * r * sc
    add((p, t), blend(shade(cols[2], .62), cols[0], (n[:, 1] + 1) / 2), cls, at)
    q = rng.normal(size=(int(dense * r * r * 16), 3)); q /= np.linalg.norm(q, axis=1, keepdims=True); q = q[q[:, 1] > -.75]
    leaves(at + q * (1 + rough * lumps(q, 2.4, at[0] * 3))[:, None] * r * sc, q / sc, leaf, cols, cls)
    for k in range(many):
        q = rng.normal(size=3); q /= np.linalg.norm(q); q[1] = abs(q[1]) * .8; q[2] = abs(q[2]); q /= np.linalg.norm(q)
        bloom(at + q * r * sc * 1.02, rng.uniform(.8, 1.25) * size, flowers[k % len(flowers)], q, cls)


def bloom(at, r, col, n=(0, 0, 1), cls="matte"):
    """A light rose: three turns of overlapping petals round a tight heart."""
    n = np.array(n, float); n /= np.linalg.norm(n); u = np.cross(n, [0.13, 1, .21]); u /= np.linalg.norm(u); w = np.cross(n, u)
    a = np.linspace(0, 2 * np.pi, 20, endpoint=False); P, C = [], []
    for j, (rr, h) in enumerate(((.0, .50), (.26, .66), (.34, .30), (.60, .50), (.66, .12), (1.0, .16))):
        wob = 1 + (.10 if j < 2 else .20) * np.cos(a * (3 if j < 2 else 5) + j * 1.9); P.append(np.array(at) + r * ((np.cos(a) * rr * wob)[:, None] * u + (np.sin(a) * rr * wob)[:, None] * w + h * n)); C.append(np.tile(rgb(col) * (.45, 1.0, .50, 1.05, .52, 1.12)[j], (20, 1)))
    p = np.stack(P, 1).reshape(-1, 3); add((p, grid_tris(20, 6, True)), np.clip(np.stack(C, 1).reshape(-1, 3), 0, 1), cls, face=n)


def hedge(x0, x1, z0, z1, h, cols=GREENS, leaf=.055, many=0, flowers=(), y=G):
    sx, sz = x1 - x0, z1 - z0; c = np.array([(x0 + x1) / 2, y + h / 2, (z0 + z1) / 2])
    add(soft((0, 0, 0), (sx / 2, h / 2, sz / 2), exp=.16, n=36, m=16), shade(cols[2], .72), at=c)
    for nrm, area in (((0, 0, 1), sx * h), ((0, 1, 0), sx * sz), ((1, 0, 0), sz * h), ((-1, 0, 0), sz * h)):
        k = int(area * 260); q = rng.uniform(-.5, .5, (k, 3)); a = int(np.argmax(np.abs(nrm))); q[:, a] = nrm[a] * .505
        leaves(c + q * [sx, h, sz], np.tile(np.array(nrm, float), (k, 1)) + rng.normal(0, .25, (k, 3)), leaf, cols)
    for k in range(many):
        top = rng.random() < .3; q = [rng.uniform(-.48, .48), .52 if top else rng.uniform(-.35, .5), rng.uniform(-.4, .4) if top else .53]
        bloom(c + np.array(q) * [sx, h, sz], rng.uniform(.05, .085), flowers[k % len(flowers)], (0, 1, .4) if top else (rng.normal(0, .3), .3, 1))


def dais(cols, edge=GOLD, rim="gold"):
    for r0, y1, y0, col in ((1.55, 0, -.07, cols[0]), (1.85, -.07, -.14, cols[1])):
        add(lathe([(r0 - .30, y1 - .001), (r0 - .02, y1 - .001), (r0, y1 - .012), (r0, y0)], 72), col)
        if edge:
            add(tb(ring(r0 + .002, y1 - .02, 90), .010, 6, True), edge, rim)


_font = {}


def words(text, size, depth=.03, font="bungee", bevel=.004):
    """Solid lettering, centred, facing +z."""
    if font not in _font:
        f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "node_modules", "@fontsource")
        path = {"bungee": "bungee/files/bungee-latin-400-normal", "chewy": "chewy/files/chewy-latin-400-normal", "vibes": "great-vibes/files/great-vibes-latin-400-normal"}[font]
        from fontTools.ttLib import TTFont
        tt = TTFont(f"{f}/{path}.woff2"); tt.flavor = None; tmp = f"/tmp/dollverse-{font}.ttf"; tt.save(tmp); _font[font] = tmp
    c = bpy.data.curves.new("w", "FONT"); c.body = text; c.size = size; c.extrude = depth / 2; c.bevel_depth = bevel; c.bevel_resolution = 1; c.resolution_u = 3; c.align_x, c.align_y = "CENTER", "CENTER"
    c.font = bpy.data.fonts.load(_font[font], check_existing=True)
    o = bpy.data.objects.new("w", c); bpy.context.collection.objects.link(o)
    m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); m.calc_loop_triangles()
    p = np.empty(len(m.vertices) * 3); m.vertices.foreach_get("co", p); t = np.empty(len(m.loop_triangles) * 3, int); m.loop_triangles.foreach_get("vertices", t)
    bpy.data.objects.remove(o); return p.reshape(-1, 3), t.reshape(-1, 3)


def sign(text, size, col, at, yaw=0.0, cls="glow", back=None, font="bungee", tilt=0.0):
    p, t = words(text, size, font=font); n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    c, s = np.cos(tilt), np.sin(tilt); p = np.stack([p[:, 0] * c - p[:, 1] * s, p[:, 0] * s + p[:, 1] * c, p[:, 2]], 1)
    sets.put((p, t), col, cls, at, yaw, flat=True)
    if back:
        q = p * [1.0, 1.0, 1] - [.012 * size / .3, .014 * size / .3, .03]; sets.put((q, t), back, "matte", at, yaw, flat=True)


def lights_on(a, b, drop, n, cols, r=.026, wire="#5a4a3a", z=None):
    """A string of bulbs."""
    c = swag(a, b, drop, 0, max(n * 2, 12)); add(tb(c, .006, 4), wire)
    for i, q in enumerate(swag(a, b, drop, 0, n + 2)[1:-1]):
        add(sphere(q - [0, r * 1.5, 0], r, 9, 7, (1, 1.25, 1)), cols[i % len(cols)], "glow")
        add(lathe([(0, 0), (.010, 0), (.010, .02), (0, .02)], 6), wire, at=q - [0, .012, 0])


def neon(c, col, at, r=.02, closed=True, yaw=0.0):
    add(tb(c, r, 8, closed), col, "glow", at, yaw)
    add(tb(np.asarray(c) - [0, 0, .035], r * .55, 5, closed), "#23202b", at=at, yaw=yaw)


def butterfly_sign(at, size, cols):
    for s in (1, -1):
        for cx, cy, r, c in ((.5, .35, .5, cols[0]), (.38, -.35, .36, cols[1])):
            a = np.linspace(0, 2 * np.pi, 24, endpoint=False); neon(np.stack([s * (cx + np.cos(a) * r * .9), cy + np.sin(a) * r * .8, 0 * a], 1) * size, c, at, .016)


def balustrade(x0, x1, z, h=.62, col="#fff3ea", step=.24, y=G, yaw=0.0, at=None):
    prof = [(0, 0), (.055, 0), (.055, .03), (.03, .06), (.055, .17), (.05, .24), (.024, .33), (.045, .38), (.045, .41), (0, .41)]
    L = abs(x1 - x0); q = local(((x0 + x1) / 2, y, z) if at is None else at, yaw)
    q(box(L, .09, .17, (0, .045, 0), .01), col); q(box(L, .075, .19, (0, h, 0), .015), col)
    for x in np.arange(-L / 2 + step / 2, L / 2, step):
        q(lathe(np.array(prof) * [1, (h - .12) / .41], 10), col, off=(x, .09, 0))


# ---------------------------------------------------------------- Enchanted Kingdom: the rose garden
def garden():
    STONE, ROSES = "#fff1e6", ("#ff8fb8", "#ffd9e6", "#f0588f", "#fff4ee")
    dais(("#fff4ea", "#f6e0d4"))
    # a domed rotunda at the end of the path
    c = np.array([0, G, -5.1]); R = 1.75
    for r, y0, y1 in ((2.25, 0, .10), (2.05, .10, .20), (1.88, .20, .30)):
        add(lathe([(0, y1), (r - .02, y1), (r, y1 - .02), (r, y0)], 60), STONE, at=c)
    col = [(0, 0), (.15, 0), (.15, .06), (.12, .09), (.105, .14), (.095, 1.95), (.11, 1.98), (.10, 2.02), (.17, 2.14), (.17, 2.20), (0, 2.20)]
    for k in range(8):
        a = (k + .5) * np.pi / 4; at = c + [np.sin(a) * R, .30, np.cos(a) * R]
        add(lathe(col, 24, 12, .10, .15, 1.9), STONE, at=at); add(lathe([(.10, 1.955), (.128, 1.98), (.10, 2.005)], 20), GOLD, "gold", at=at)
        s = np.linspace(0, 1, 34); v = np.stack([np.sin(s * 10 + k) * .13, .05 + 1.9 * s, np.cos(s * 10 + k) * .13], 1); add(tb(v, .012, 5), "#5f9a55", at=at)
        leaves(at + np.repeat(v, 6, 0) + rng.normal(0, .035, (len(v) * 6, 3)), np.repeat(v * [1, 0, 1], 6, 0), .045, GREENS)
        for j in range(2, 34, 4):
            bloom(at + v[j] * [1.25, 1, 1.25], rng.uniform(.045, .07), ROSES[(j // 4 + k) % 4], v[j] * [1, 0, 1] + [0, .03, .02])
    for y, rr, r, cl, cc in ((2.52, R + .02, .10, "matte", STONE), (2.66, R + .10, .06, "matte", STONE), (2.60, R + .13, .022, "gold", GOLD)):
        add(tb(ring(rr, y, 72), r, 8, True), cc, cl, at=c)
    s = np.linspace(0, 1, 18); dome = [((R + .06) * np.cos(q * np.pi / 2) + .001, 2.70 + 1.15 * np.sin(q * np.pi / 2)) for q in s]
    p, t = lathe(dome, 64); a = np.arctan2(p[:, 0], p[:, 2]); k = np.cos(a * 8) > 0
    add((p, t), np.where(k[:, None], rgb("#ffb3cf"), rgb("#ffe6ee")), at=c)
    add(lathe([(0, 3.84), (.16, 3.84), (.12, 3.92), (.05, 4.0), (.09, 4.1), (.0, 4.35)], 20), GOLD, "gold", at=c)
    for i in range(8):  # rose swags between the columns
        q = [c + [np.sin(b) * (R + .06), 2.42, np.cos(b) * (R + .06)] for b in ((i + .5) * np.pi / 4, (i + 1.5) * np.pi / 4)]
        g = swag(q[0], q[1], .22, 0, 18); leaves(np.repeat(g, 7, 0) + rng.normal(0, .035, (126, 3)), rng.normal(size=(126, 3)) + [0, .3, .5], .05, GREENS)
        for j in range(1, 17, 2):
            bloom(g[j], rng.uniform(.05, .08), ROSES[(j + i) % 4], (g[j] - c) * [1, 0, 1] + [0, .3, 0])
    # paved path, edged with box hedges and lavender
    for x, y in ((-1, 0), (1, 0)):
        hedge(x * 2.55 - 1.05, x * 2.55 + 1.05, -4.15, -3.75, .55, many=34, flowers=ROSES)
        hedge(x * 3.45 - .2, x * 3.45 + .2, -3.7, -1.5, .55, many=6, flowers=ROSES)
        hedge(x * 4.9 - 1.6, x * 4.9 + 1.6, -6.1, -5.6, 1.75)
    for s in (1, -1):
        # topiary spirals in stone urns
        at = np.array([s * 2.35, G, -2.75])
        add(lathe([(0, 0), (.20, 0), (.20, .05), (.09, .10), (.09, .16), (.24, .30), (.29, .46), (.32, .48), (.30, .52), (.24, .50), (0, .48)], 32), STONE, at=at); add(tb(ring(.30, .49, 36), .012, 6, True), GOLD, "gold", at=at)
        u = np.linspace(0, 1, 70); sp = np.stack([np.sin(u * 19) * .19 * (1 - u) ** .8, .58 + 1.15 * u, np.cos(u * 19) * .19 * (1 - u) ** .8], 1); rr = .115 * (1 - u) ** .6 + .02
        add(tb(sp, rr, 10), "#3f7a48", at=at); add(sphere((0, 1.76, 0), .06, 10, 8), "#6fb85a", at=at)
        i = rng.integers(70, size=900); d = rng.normal(size=(900, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); leaves(at + sp[i] + d * rr[i][:, None], d, .045, GREENS)
        # standard rose trees
        for x, z, h in ((s * 3.15, -4.75, 1.45), (s * 3.85, -2.3, 1.3)):
            add(tb([[x, G, z], [x + .02, G + h * .5, z], [x, G + h, z]], .035, 8), "#9a6a4c"); bush((x, G + h + .32, z), .44, cols=GREENS, dense=130, flowers=ROSES, many=34, size=.07)
        # flower beds in front of the hedges
        for k in range(46):
            x, z = s * rng.uniform(1.95, 3.15), rng.uniform(-3.68, -3.42); h = rng.uniform(.10, .26); y = G + h
            add(tb([[x, G, z], [x, y, z]], .006, 4), "#5f9a55"); bloom((x, y, z), rng.uniform(.035, .06), ("#c9a0ff", "#fff0a8", "#ff9fc8", "#ffffff")[k % 4], (rng.normal(0, .3), 1, .8))
        n = 260; leaves(np.c_[s * rng.uniform(1.9, 3.2, n), np.full(n, G + .03), rng.uniform(-3.72, -3.36, n)], np.tile([0, 1., .4], (n, 1)), .07, GREENS)
        # garden bench
        b = local((s * 2.95, G, -1.35), -s * .95); W = "#ffffff"
        for q in range(4):
            b(box(1.0, .025, .075, (0, .42, -.13 + .09 * q), .006), W)
        for q in (-.44, .44):
            b(tb([[q, 0, .16], [q, .2, .12], [q, .41, .14]], .018, 7), W); b(tb([[q, 0, -.18], [q, .4, -.17], [q, .9, -.24]], .018, 7), W); b(tb([[q, .60, -.2], [q, .62, 0], [q, .60, .12], [q, .52, .15], [q, .42, .13]], .016, 7), W)
        h = heart2d(.16)
        for q in (-.26, .0, .26):
            b(tb(h * [1, 1, 1] + [q, .70, -.215], .010, 6, True), W)
        b(tb([[x_, .90 + .10 * np.cos(x_ / .44 * np.pi / 2), -.24] for x_ in np.linspace(-.46, .46, 14)], .018, 7), W); b(soft((-.2, .50, -.02), (.15, .11, .06), .55), "#ff9fc4", tilt=.1)
    # a rose arch frames the view
    a = np.linspace(0, np.pi, 40)
    for z in (-2.95, -3.25):
        arch = np.r_[[[1.42, y, z] for y in np.linspace(G, 1.75, 12)], np.stack([np.cos(a) * 1.42, 1.75 + np.sin(a) * 1.25, 0 * a + z], 1), [[-1.42, y, z] for y in np.linspace(1.75, G, 12)]]
        add(tb(arch, .024, 7), "#ffffff")
    for k in range(0, len(arch), 3):
        add(tb([arch[k], arch[k] + [0, 0, .3]], .014, 5), "#ffffff")
    i = rng.integers(len(arch), size=2100); d = rng.normal(size=(2100, 3)); P = arch[i] + [0, 0, .15] + d * [.08, .08, .12]; leaves(P, d + [0, .2, .6], .055, GREENS)
    for k in range(120):
        q = arch[rng.integers(len(arch))] + [0, 0, .15] + rng.normal(0, 1, 3) * [.07, .07, .05]; bloom(q + [0, 0, .14], rng.uniform(.05, .095), ROSES[k % 4], (rng.normal(0, .4), rng.normal(.1, .4), 1))
    # hills, woods and the castle far away
    u, v = np.meshgrid(np.linspace(-1, 1, 60), np.linspace(0, 1, 24), indexing="ij"); z = -6.8 - 24 * v
    hill = lambda x, f: -.5 + 2.1 * smooth(.1, .75, f) + .7 * np.sin(x * .35 + 1) * f + .4 * np.sin(x * .8 + f * 5) * f
    x = u * 24; P = np.stack([x, hill(x, v), z], -1).reshape(-1, 3); add((P, grid_tris(60, 24)), blend("#8fd07a", "#b8e09a", lumps(P, .5) * .5 + .5), "far", face=(0, 1, 0))
    for k in range(120):
        f = rng.uniform(.06, .9); x = rng.uniform(-15, 15); x += np.sign(x) * 1.6 * (f < .4); r = rng.uniform(.45, .95); add(sphere((x, hill(x, f) + r * .7, -6.8 - 24 * f), r, 10, 7, (1, 1.15, 1)), shade(("#6fb86a", "#8cc977", "#5da86e", "#f3a9c4")[k % 4 if k % 3 == 0 else k % 3], rng.uniform(.9, 1.1)), "far")
    Z = -25.0; y = 1.0
    for x, r, h, roof in ((-1.9, .55, 3.0, "#ff8fb8"), (1.9, .55, 3.0, "#ff8fb8"), (0, .75, 4.6, "#c78be8"), (-3.4, .45, 2.0, "#c78be8"), (3.4, .45, 2.2, "#ff8fb8"), (-.95, .4, 4.0, "#ff8fb8"), (1.0, .38, 5.6, "#c78be8")):
        add(lathe([(r, 0), (r, h), (r * 1.25, h + .2), (r * 1.25, h + .5), (0, h + .5)], 16), "#fff0f4", "far", at=(x * 1.5 + 9.5, y, Z)); add(lathe([(r * 1.35, h + .45), (r * .5, h + 1.5), (0, h + 2.7)], 16), roof, "far", at=(x * 1.5 + 9.5, y, Z))
        for q in (.35, .7):
            add(sphere((0, h * q, r), .12, 8, 6, (1, 1.7, .3)), "#c79ad8", "far", at=(x * 1.5 + 9.5, y, Z))
    add(far_box(10, 1.9, .8, (0, .9, 0)), "#fbe4ee", "far", at=(9.5, y, Z))
    sun = [("AREA", (-4.5, 6.0, 4.0), -.7, 700, (1, .90, .74), 1.6), ("AREA", (0, 3.0, -9.0), 0, 60, (1, .8, .9), 4)]
    return sun, [((0, 2.4, -5.1), 14, (1, .85, .8), .5)]


# ---------------------------------------------------------------- Enchanted Kingdom: the fairy forest
def forest():
    MOSS = ("#4aa070", "#6cc07a", "#2f7a62", "#9ad878")
    dais(("#7fb868", "#6a4a3c"), None)
    n = 520; a = rng.uniform(0, 2 * np.pi, n); leaves(np.c_[np.sin(a) * 1.55, rng.uniform(-.09, .0, n), np.cos(a) * 1.55], np.c_[np.sin(a), 0 * a + .7, np.cos(a)], .06, MOSS)
    for k in range(30):
        a = k * .21 + rng.uniform(0, .1); r = 1.86; add(sphere((np.sin(a * 1.0) * r, -.11, np.cos(a) * r), rng.uniform(.06, .12), 9, 6, (1.2, .6, 1)), ("#a9a0c0", "#8f88ac", "#c3bad2")[k % 3])

    def shroom(at, h, r, cap, lit=True, lean=0.0, windows=0, yaw=0.0):
        q = local(at, yaw); s = np.linspace(0, 1, 12)
        st = np.stack([lean * s ** 2, h * s, 0 * s], 1); add(tb(st, r * (.34 - .10 * np.sin(s * 2.6) + .10 * (1 - s) ** 3), 18), blend("#fff2dc", "#e6cdb8", np.tile(s, (18, 1)).T.ravel()), at=at, yaw=yaw)
        prof = [(0, .62), (.30, .60), (.62, .50), (.88, .30), (1.0, .06), (.98, -.02), (.90, -.03), (.60, .06), (.22, .10)]
        p, t = lathe(np.array(prof) * r, 36); q((p, t), cap, off=(lean, h - .02, 0))
        gl = [(.24 * r, .085 * r), (.60 * r, .045 * r), (.88 * r, -.035 * r)]
        for k in range(28):
            b = k * 2 * np.pi / 28; q(tb([[np.sin(b) * x, y, np.cos(b) * x] for x, y in gl], .010 * r / .5, 4), "#ffe0c0" if lit else "#e8c8b8", "glow" if lit else "matte", off=(lean, h - .02, 0))
        for k in range(14):  # spots
            b, e = k * 2.4, .25 + .62 * ((k * .618) % 1); x = np.interp(e, [0, .3, .62, .88, 1], [.62, .60, .50, .30, .06]) * r; sz = r * rng.uniform(.06, .13)
            q(sphere((np.sin(b) * e * r, x, np.cos(b) * e * r), sz, 10, 6, (1, .45, 1)), "#fff6ea", off=(lean, h - .02, 0))
        for k in range(windows):
            w = local(np.array(at) + [np.sin(yaw) * r * .27, .30 * h + k * .30 * h, np.cos(yaw) * r * .27], yaw)
            o = np.stack([np.cos(np.linspace(0, 2 * np.pi, 20)[:-1]) * .075, np.sin(np.linspace(0, 2 * np.pi, 20)[:-1]) * .09, 0 * np.arange(19)], 1)
            w(disc(o), "#ffd98a", "glow", off=(0, 0, .02), face=(0, 0, 1)); w(tb(o + [0, 0, .02], .014, 6, True), "#8a5a3c"); w(tb([[0, -.09, .025], [0, .09, .025]], .007, 5), "#8a5a3c"); w(tb([[-.075, 0, .025], [.075, 0, .025]], .007, 5), "#8a5a3c")

    # the hollow tree that somebody lives in
    c = np.array([.0, G, -4.6]); a = np.linspace(0, 2 * np.pi, 64, endpoint=False); s = np.linspace(0, 1, 40)
    A, S = np.meshgrid(a, s, indexing="ij"); R = .86 + .75 * (1 - S) ** 5 + .35 * smooth(.72, 1, S); root = np.maximum(np.cos(A * 5 + 2.9), 0) ** 2 * (1 - S) ** 6 * 1.1
    R = R + root + .045 * np.sin(A * 17 + 3 * np.sin(S * 7)) + .05 * np.sin(A * 6 + S * 9)
    P = np.stack([np.sin(A) * R + .22 * np.sin(S * 3), S * 4.6, np.cos(A) * R], -1).reshape(-1, 3); k = (.5 + .5 * np.sin(A * 17 + 3 * np.sin(S * 7))).ravel()
    add((P, grid_tris(64, 40, True)), blend("#6a4468", "#b07f86", k * .7 + .3 * S.ravel()), at=c)
    for b, y0, L, up in ((1.25, 2.7, 2.6, .9), (-1.2, 2.4, 2.8, 1.1), (.5, 3.3, 2.0, 1.2), (-.6, 3.5, 2.0, 1.1), (2.3, 3.0, 2.0, 1.0)):
        s = np.linspace(0, 1, 16); br = np.stack([np.sin(b) * (.7 + L * s), y0 + up * s ** 1.4 + .15 * np.sin(s * 7), np.cos(b) * (.7 + L * s) * .5], 1); add(tb(br, .27 * (1 - s) ** .8 + .05, 12), "#8a5c74", at=c)
        for j in (9, 12, 15):
            bush(c + br[j] + [0, .25, .1], rng.uniform(.55, .8), (1.25, .75, 1), ("#5a8fc0", "#8a7ae0", "#3f6aa8", "#c79af0"), 110, .10)
    door = local(c + [.12, .0, 1.10]); o = np.r_[[[-.27, 0, 0], [.27, 0, 0]], np.stack([np.cos(np.linspace(0, np.pi, 16)) * .27, .62 + np.sin(np.linspace(0, np.pi, 16)) * .30, 0 * np.arange(16)], 1)]
    door(slab(o * 1.0, .5), "#d8587a", off=(0, .10, 0)); fr = np.r_[o[2:][::-1], o[:1]]; door(tb(np.r_[[[.30, 0, .27]], o[2:] * [1.12, 1.03, 1] + [0, 0, .27], [[-.30, 0, .27]]], .045, 8), "#e8c098", off=(0, .10, 0))
    for x in (-.13, 0, .13):
        door(tb([[x, .02, .255], [x, .84, .255]], .006, 4), "#a83a5c", off=(0, .10, 0))
    door(sphere((.18, .46, .28), .028, 12, 8), GOLD, "gold", off=(0, .1, 0)); door(tb(heart2d(.075) + [0, .68, .26], .011, 6, True), GOLD, "gold", off=(0, .1, 0))
    for j in range(3):
        add(soft((0, 0, 0), (.42 + .12 * j, .055, .20), .6), "#c9bcd8", at=c + [.12, .06 - .02 * j, 1.45 + .26 * j])
    for x, y, r in ((-.42, 1.55, .17), (.52, 1.95, .15), (.05, 2.55, .13)):  # lit windows in the bark
        o = np.stack([np.cos(a) * r, np.sin(a) * r * 1.15, 0 * a], 1)[::3]; z = np.sqrt(max(.95 ** 2 - x * x, 0)) + .14; w = local(c + [x + .14, y, z], x * .9)
        w(disc(o), "#ffd080", "glow", face=(0, 0, 1)); w(tb(o + [0, 0, .01], .034, 8, True), "#e8c098"); w(tb([[0, -r, .02], [0, r, .02]], .012, 5), "#8a5a3c"); w(tb([[-r, 0, .02], [r, 0, .02]], .012, 5), "#8a5a3c")
        w(soft((0, -r * 1.25, .08), (r * .95, .035, .06), .5), "#a06a5c")
        for q in range(5):
            w(sphere((-r * .7 + r * .35 * q, -r * 1.05, .10), .035, 8, 6), ("#ff9fc4", "#ffe08a", "#d0a8ff")[q % 3])
    # mushroom houses and their little neighbours
    shroom((-2.35, G, -3.3), 1.05, .86, "#e8507a", True, .08, 2, .45); shroom((2.45, G, -3.5), 1.35, .95, "#8a6ae0", True, -.10, 2, -.45)
    for x, z, h, r, c_ in ((-3.25, -2.3, .62, .42, "#ff9a5c"), (3.25, -2.3, .55, .44, "#ff6f9f"), (-1.55, -3.9, .5, .32, "#ffb84c"), (3.45, -4.6, 1.9, .7, "#e8507a"), (-3.6, -4.8, 1.8, .75, "#5fb0d8"), (1.72, -2.75, .30, .19, "#ff9a5c"), (-1.72, -2.35, .26, .17, "#8a6ae0"), (-2.95, -1.5, .30, .2, "#ff6f9f"), (2.78, -1.45, .34, .22, "#ffb84c")):
        shroom((x, G, z), h, r, c_, True, rng.uniform(-.06, .06))
    # ferns, flowers and glowing bell-lilies
    for k in range(34):
        s_ = 1 if k % 2 else -1; x, z = s_ * rng.uniform(1.95, 3.9), rng.uniform(-4.2, -1.1); n = 7
        for j in range(n):
            b = j * 2 * np.pi / n + k; L = rng.uniform(.30, .52); q = np.linspace(0, 1, 9); f = np.stack([x + np.sin(b) * L * q, G + L * 1.15 * np.sin(q * 2.0), z + np.cos(b) * L * q], 1)
            add(tb(f, .006, 4), "#3f8a5c"); m = np.repeat(f[1:], 4, 0); leaves(m, np.tile([0, 1., .3], (len(m), 1)) + rng.normal(0, .3, (len(m), 3)), .05, MOSS)
    for k in range(18):
        s_ = 1 if k % 2 else -1; x, z = s_ * rng.uniform(1.9, 3.5), rng.uniform(-3.6, -1.6); h = rng.uniform(.35, .7); q = np.linspace(0, 1, 9); st = np.stack([x + s_ * -.12 * np.sin(q * 2.4), G + h * np.sin(q * 1.9), 0 * q + z], 1)
        add(tb(st, .009, 5), "#4aa070"); add(lathe([(.012, 0), (.045, -.03), (.055, -.08), (.075, -.12)], 12), ("#ffd0f0", "#a8e8ff", "#fff0a0")[k % 3], "glow", at=st[-1])
    # vines with lanterns across the clearing
    for a_, b_, d, m in (((-4.2, 3.3, -3.4), (.0, 3.35, -3.6), .55, 7), ((.0, 3.35, -3.6), (4.2, 3.3, -3.4), .55, 7)):
        g = swag(a_, b_, d, 0, 50); add(tb(g, .022, 6), "#4a7a5c"); leaves(np.repeat(g, 9, 0) + rng.normal(0, .05, (450, 3)), rng.normal(size=(450, 3)) + [0, 0, .6], .065, MOSS)
        for i, q in enumerate(g[4:-3:7]):
            L = .22 + .16 * (i % 3); add(tb([q, q - [0, L, 0]], .005, 4), "#4a7a5c"); e = q - [0, L + .10, 0]; add(sphere(e, .062, 12, 9, (1, 1.2, 1)), ("#ffd98a", "#ffb0d0", "#a8f0e0")[i % 3], "glow"); add(lathe([(0, .10), (.03, .09), (.055, .055), (.03, .06)], 10), GOLD, "gold", at=e); add(tb(ring(.05, -.05, 14), .008, 5, True), GOLD, "gold", at=e)
    # the wood behind, fading into mist
    for k in range(46):
        x = rng.uniform(-13, 13); z = rng.uniform(-15, -7); r = rng.uniform(.25, .6); s = np.linspace(0, 1, 9); add(tb(np.stack([x + .25 * np.sin(s * 4 + k), -1 + 9 * s, 0 * s + z], 1), r * (1 + 1.1 * (1 - s) ** 6), 9), ("#4a5fa0", "#5a6ab0", "#3f5490", "#6a70c0")[k % 4], "far")
    for k in range(60):
        r = rng.uniform(.8, 1.8); add(sphere((rng.uniform(-13, 13), rng.uniform(3.4, 7.0), rng.uniform(-14, -7.5)), r, 11, 8, (1.3, .7, 1)), ("#5a8ac0", "#7a8ae0", "#4a78b0", "#9a8ae8")[k % 4], "far")
    for k in range(50):
        r = rng.uniform(.4, 1.0); add(sphere((rng.uniform(-12, 12), G - .1, rng.uniform(-13, -6.2)), r, 10, 7, (1.5, .7, 1)), ("#4a90a0", "#5aa0a8", "#3f7a98")[k % 3], "far")
    add(disc(np.c_[np.cos(np.linspace(0, 2 * np.pi, 40)[:-1]) * 16, np.full(39, -.3), -9 + np.sin(np.linspace(0, 2 * np.pi, 40)[:-1]) * 8]), "#4a8a98", "far", face=(0, 1, 0))
    L = [("AREA", (-3.5, 6.0, 1.0), -.5, 330, (.66, .72, 1.0), 3)]
    pts = [((-2.1, 1.0, -2.6), 26, (1, .74, .5), .25), ((2.2, 1.1, -2.7), 26, (.95, .7, 1), .25), ((0, 1.2, -3.0), 26, (1, .78, .5), .2), ((0, 3.0, -2.8), 34, (1, .8, .6), .5), ((0, 3.4, 2.4), 90, (.8, .85, 1), 1.0), ((-3, .5, -1.2), 9, (1, .6, .8), .2), ((3, .5, -1.2), 9, (.6, 1, .9), .2)]
    return L, pts


# ---------------------------------------------------------------- Enchanted Kingdom: the swan theatre
def theatre():
    WOOD, VEL, VEL2 = "#d9a47e", "#c93a6e", "#a82a5e"
    dais(("#e6b48c", "#c98a66"))
    # painted cloth at the very back: dusk sky and a lake
    u, v = np.meshgrid(np.linspace(-1, 1, 70), np.linspace(0, 1, 50), indexing="ij"); x, y = u.ravel() * 5.4, G + v.ravel() * 5.2
    c = blend("#ffc9b8", "#f08ac0", smooth(.28, .48, v.ravel())); k = smooth(.45, .72, v.ravel())[:, None]; c = c * (1 - k) + rgb("#6a5ad0") * k; k = smooth(.7, 1, v.ravel())[:, None]; c = c * (1 - k) + rgb("#2f2f8c") * k
    cl = smooth(.35, .75, np.sin(x * 1.3 + 2 * np.sin(y * 1.7)) * np.sin(y * 4.2 + x * .5))[:, None] * .45; c = c * (1 - cl) + rgb("#ffe3ea") * cl
    add((np.stack([x, y, 0 * x - 5.9], 1), grid_tris(70, 50)), c, face=(0, 0, 1))
    a = np.linspace(0, 2 * np.pi, 60, endpoint=False); M = np.array([1.35, 2.75, -5.7])
    add(disc(np.stack([np.cos(a) * .62, np.sin(a) * .62, 0 * a], 1)), "#ffe9b8", "glow", at=M, face=(0, 0, 1)); add(tb(np.stack([np.cos(a) * .66, np.sin(a) * .66, 0 * a], 1), .035, 8, True), GOLD, "gold", at=M)
    for q in range(16):
        b = q * np.pi / 8; add(slab([[np.cos(b - .07) * .76, np.sin(b - .07) * .76], [np.cos(b) * (1.02 if q % 2 else .92), np.sin(b) * (1.02 if q % 2 else .92)], [np.cos(b + .07) * .76, np.sin(b + .07) * .76]], .02), GOLD, "gold", at=M)

    def edge(o, z, col, depth=.05, rim=True):
        add(slab(o, depth), col, at=(0, G, z))
        if rim:
            q = np.array([p for p in o if p[1] > .02]); add(tb(np.c_[q, np.full(len(q), z + depth / 2)] + [0, G, 0], .013, 5), GOLD, "gold")

    def wide(top, x0, x1, n):
        """A cut-out standing on the boards, with its upper edge given by top(x)."""
        x = np.linspace(x0, x1, n); y = top(x); P, T = [], []
        P = np.r_[np.c_[x, 0 * x, 0 * x + .025], np.c_[x, y, 0 * x + .025]]; k = np.arange(n - 1); T = np.r_[np.stack([k, k + 1, k + n + 1], 1), np.stack([k, k + n + 1, k + n], 1)]
        return P, T, np.c_[x, y, 0 * x + .025]
    # far hills with a castle, then three rows of rolling waves
    P, T, e = wide(lambda x: 1.05 + .30 * np.sin(x * 1.1 + 1) + .12 * np.sin(x * 2.7), -5.2, 5.2, 90); add((P, T), "#8a72cc", at=(0, G, -5.5), face=(0, 0, 1))
    for x, w, h, r in ((-1.9, .34, 1.35, "#f07ab0"), (-1.45, .46, 1.75, "#f07ab0"), (-.95, .34, 1.45, "#f07ab0"), (-2.3, .24, 1.0, "#f07ab0"), (-.6, .22, 1.05, "#f07ab0")):
        at = (x, G + .75, -5.38); add(slab([[-w / 2, 0], [w / 2, 0], [w / 2, h], [-w / 2, h]], .04), "#e9ddff", at=at); add(slab([[-w * .66, h], [w * .66, h], [0, h + w * 2.1]], .05), r, at=at); add(tb([[-w * .66, h, .03], [w * .66, h, .03], [0, h + w * 2.1, .03]], .010, 5, True), GOLD, "gold", at=at)
        for j in range(2):
            add(sphere((0, h * (.75 - .32 * j), .025), .045, 10, 8, (1, 1.6, .3)), "#ffd98a", "glow", at=at)
    P, T, e = wide(lambda x: .86 + .16 * np.sin(x * 1.5 + 2.2) + .06 * np.sin(x * 3.1), -5.2, 5.2, 90); add((P, T), "#7460be", at=(0, G, -5.28), face=(0, 0, 1))
    scal = lambda f, ph, h, am: lambda x: h + am * np.abs(np.sin(x * f + ph)) ** .75 + .05 * np.sin(x * .9 + ph)
    for z, h, am, f, ph, col in ((-5.0, .52, .16, 2.6, .4, "#5a78d8"), (-4.55, .38, .15, 2.9, 1.3, "#6f9cec"), (-3.75, .20, .14, 3.2, .1, "#9cc8ff")):
        P, T, e = wide(scal(f, ph, h, am), -4.7, 4.7, 200); add((P, T), blend(shade(col, .75), col, smooth(0, .5, P[:, 1])), at=(0, G, z), face=(0, 0, 1)); add(tb(e, .016, 5), "#fff6ea", at=(0, G, z + .01))
        for j in range(9):  # painted curls
            s = np.linspace(0, 1, 14); cx = -4.2 + j * 1.05 + ph * .3; add(tb(np.stack([cx + .10 * (1 - s) * np.cos(s * 8), h * .62 + .10 * (1 - s) * np.sin(s * 8), 0 * s + .035], 1), .009, 5), "#fff6ea", at=(0, G, z))
    # clouds and stars on ropes
    def cloud(x, y, z, k, col="#fff0f6"):
        for dx, dy, r in ((-.5, 0, .27), (-.18, .14, .36), (.22, .10, .31), (.55, -.02, .23), (0, -.06, .33)):
            add(sphere((x + dx * k, y + dy * k, z), r * k, 18, 12, (1.15, .9, .22)), col)
        for dx in (-.4, .4):
            add(tb([[x + dx * k, y + .1, z], [x + dx * k, 5.2, z]], .008, 4), "#e8c890")
    cloud(-2.5, 2.75, -4.9, .95); cloud(2.75, 3.25, -4.7, .85, "#ffe0ee"); cloud(-.6, 3.55, -5.1, .7, "#ffe0ee"); cloud(3.4, 2.1, -4.9, .7)
    for k in range(17):
        x, y, z = -3.6 + 7.2 * ((k * .618) % 1), 2.2 + 1.7 * ((k * .367) % 1), -4.4 + .7 * ((k * .53) % 1)
        if abs(x - 1.35) < .9 and abs(y - 2.75) < .9:
            continue
        r = .07 + .05 * (k % 3) / 2; add(slab(star2d(r)[::2], .02), GOLD, "gold", at=(x, y, z)); add(tb([[x, y + r, z], [x, 5.2, z]], .004, 4), "#e8c890")
    # velvet: two pairs of curtains, a swagged pelmet and gold fringe
    for s in (1, -1):
        for j, (x0, x1, z, col) in enumerate(((2.75, 4.7, -2.55, VEL), (3.3, 5.2, -3.4, VEL2))):
            d = drape(s * x1, s * x0, 4.5, G + .01, z, 9 - j, .30 - .1 * j, .085, .62, 130, 40); add(d, blend(shade(col, .78), col, (d[0][:, 2] - z) / .17 + .5), face=(0, 0, 1))
            f = d[0].reshape(130, 40, 3)[:, -1] + [0, .05, .012]; add(tb(f, .030, 6), GOLD, "gold")
        t = np.linspace(0, 1, 14); add(tb(np.stack([s * (4.6 - 1.35 * t), 1.45 - .12 * np.sin(t * np.pi), 0 * t - 2.42 + .05 * np.sin(t * np.pi)], 1), .045, 8), GOLD, "gold")
        add(sphere((s * 3.28, 1.40, -2.38), .08, 12, 8), GOLD, "gold"); add(lathe([(0, 0), (.055, -.03), (.075, -.26), (0, -.26)], 16, 12, .2, -9, 9), GOLD, "gold", at=(s * 3.28, 1.36, -2.36))
    for i in range(5):
        x0 = -4.5 + 1.8 * i; u, v = np.meshgrid(np.linspace(0, 1, 40), np.linspace(0, 1, 16), indexing="ij"); dip = np.sin(u * np.pi)
        P = np.stack([x0 + 1.8 * u, 3.95 - v * (.42 + .52 * dip), -2.30 + .10 * np.sin(v * 15 * (1 - .3 * dip) + 1) * dip + .05 * dip], -1).reshape(-1, 3); add((P, grid_tris(40, 16)), blend(VEL2, VEL, .5 + .5 * np.sin(v.ravel() * 15 + 1)), face=(0, 0, 1))
        e = P.reshape(40, 16, 3)[:, -1]; add(tb(e, .022, 6), GOLD, "gold")
        for q in e[1:-1:1]:
            add(tb([q, q - [0, .10, 0]], .011, 4), GOLD, "gold")
        for q in (x0, x0 + 1.8):
            add(sphere((q, 3.55, -2.22), .09, 12, 8), GOLD, "gold"); add(lathe([(0, 0), (.05, -.03), (.07, -.24), (0, -.24)], 14), GOLD, "gold", at=(q, 3.49, -2.22))
    # shell footlights along the wings
    for k in range(8):
        s = 1 if k % 2 else -1; x = s * (2.05 + .42 * (k // 2)); q = local((x, G, -2.95 + .24 * (k // 2)), -s * .25)
        for j in range(7):
            b = np.radians(-66 + 22 * j); t = np.linspace(0, 1, 7); q(tb(np.stack([np.sin(b) * .15 * t, .02 + np.cos(b) * .17 * t, .02 * np.sin(t * 3)], 1), .006 + .026 * t, 7, flat=.5), GOLD, "gold")
        q(sphere((0, .05, .05), .036, 10, 8), "#ffe0a0", "glow")
    # barre with satin slippers, costume trunk with a tutu
    b = local((2.75, G, -1.55), -.75)
    for x in (-.65, .65):
        b(lathe([(0, 0), (.13, 0), (.13, .02), (.03, .05), (.022, 1.0), (0, 1.0)], 16), "#ffffff", off=(x, 0, 0)); b(sphere((x, 1.02, 0), .04, 12, 8), GOLD, "gold")
    b(tb([[x, .95, 0] for x in np.linspace(-.85, .85, 5)], .024, 10), "#e6b48c"); b(tb([[x, .62, 0] for x in np.linspace(-.85, .85, 5)], .020, 10), "#e6b48c")
    for s in (0, 1):
        x = -.18 + .16 * s; b(tb([[x, .97, .02], [x - .02, .78, .04], [x + .01, .60 - .05 * s, .05]], .010, 5, flat=.3), "#ffa8c8"); b(sphere((x + .01, .50 - .05 * s, .05), .05, 14, 10, (.62, 1.9, .55)), "#ffb3cf")
    t = local((-2.75, G, -1.55), .75)
    t(soft((0, .24, 0), (.46, .23, .28), .15), "#7a5ad0"); t(soft((0, .55, -.27), (.46, .27, .06), .18), "#8a6ae0", tilt=0)
    for x in (-.36, .36):
        t(box(.05, .48, .585, (x, .24, 0), .005), GOLD, "gold")
    t(box(.94, .035, .59, (0, .45, 0), .005), GOLD, "gold"); t(box(.10, .12, .02, (0, .36, .29), .004), GOLD, "gold")
    for j, col in enumerate(("#ffd6e8", "#ffffff", "#ffb3d4")):
        u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 90, endpoint=False), np.linspace(0, 1, 6), indexing="ij"); R = .08 + (.40 - .04 * j) * v
        t((np.stack([np.sin(u) * R, .52 + .05 * j + .03 * np.sin(u * 14 + j) * v - .05 * v, np.cos(u) * R * .72], -1).reshape(-1, 3), grid_tris(90, 6, True)), col, face=(0, 1, 0))
    t(lathe([(0, .62), (.07, .62), (.06, .72), (.10, .84), (0, .85)], 18), "#ff8fbc")
    for k in range(9):
        bloom((-2.1 + .07 * np.cos(k * 2.4) * (k ** .5), G + .13 + .02 * (k % 3), -1.05 + .07 * np.sin(k * 2.4) * (k ** .5)), .055, ("#ff6f9f", "#fff0f4", "#ff9fc4")[k % 3], (np.cos(k * 2.4) * .5, 1, .6 + np.sin(k * 2.4) * .5))
    L = [("AREA", (-3.5, 4.6, 3.0), -.8, 260, (1, .86, .74), 1.2), ("AREA", (3.5, 4.6, 3.0), .8, 200, (1, .74, .88), 1.2)]
    pts = [((0, 3.4, -3.4), 95, (.80, .74, 1), .5), ((-2.6, .5, -3.1), 16, (1, .8, .5), .15), ((2.6, .5, -3.1), 16, (1, .8, .5), .15), ((1.35, 2.7, -5.0), 26, (1, .86, .6), .4), ((-1.6, 2.4, -4.7), 26, (1, .75, .9), .4)]
    return L, pts


# ---------------------------------------------------------------- Enchanted Kingdom: the tower bedroom
def tower():
    R, H, step = 4.5, 3.5, np.radians(30); w = 2 * R * np.tan(step / 2) + .02; WALL, WALL2, TRIM = "#b9a0ea", "#c9b4f4", "#fff2fa"
    dais(("#ffc4de", "#ffe6f2"), None); 
    for r, y in ((1.56, -.035), (1.86, -.10)):
        for a in np.arange(0, 2 * np.pi, .075):  # fluffy rug edge
            add(sphere((np.sin(a) * r, y, np.cos(a) * r), .052, 7, 5, (1, .75, 1)), "#fff2f8" if r > 1.7 else "#ffb0d2")
    from sets import arch_wall
    for i in range(-3, 4):
        th = i * step; at, yaw = (np.sin(th) * R, G, -np.cos(th) * R), -th; q = local(at, yaw)
        if i == 0:
            wall, rev, ol = arch_wall(w, H, 1.66, .50, 1.95, .45, 1.15); q(wall, WALL, face=(0, 0, 1)); sets.put(rev, TRIM, at=at, yaw=yaw)
            o = np.c_[ol, np.full(len(ol), .02)]; q(tb(o, .06, 9), TRIM); q(tb(o * [1.10, 1.03, 1], .018, 6), GOLD, "gold")
            for x in (-.28, .28):
                q(tb([[x, y, -.30] for y in np.linspace(.5, 2.78, 6)], .016, 6), TRIM)
            for y in (1.05, 1.6, 2.15):
                q(tb([[x, y, -.30] for x in np.linspace(-.83, .83, 5)], .014, 6), TRIM)
            q(box(1.9, .10, .60, (0, .47, .10), .012), TRIM); q(soft((0, .57, .10), (.86, .07, .24), .3), "#ff9cc8")
            for x, c, t in ((-.62, "#fff0a8", .25), (-.32, "#a8d8ff", -.2), (.62, "#d0a8ff", -.25)):
                q(soft((x, .78, -.02), (.17, .17, .07), .55), c, tilt=0)
            for s in (1, -1):
                d = drape(s * 1.16, s * .62, 2.98, .06, .16, 5, .46, .05, .55); q(d, blend("#e878b0", "#ffa8d0", (d[0][:, 2] - .16) / .1 + .5), face=(0, 0, 1)); q(tb([[s * (1.16 - .32 * t), 1.40, .24] for t in np.linspace(0, 1, 5)], .026, 7), GOLD, "gold")
            q(tb([[x, 3.0, .20] for x in np.linspace(-1.22, 1.22, 5)], .03, 8), GOLD, "gold")
            for x in (-1.22, 1.22):
                q(slab(star2d(.09)[::2], .04), GOLD, "gold", off=(x, 3.0, .22))
        else:
            x = np.linspace(-w / 2, w / 2, 9)
            for k in range(8):
                q(box(w / 8 + .001, H, .05, ((x[k] + x[k + 1]) / 2, H / 2, -.025)), WALL if k % 2 else WALL2)
            for k in range(14):  # gold stars on the wallpaper
                q(slab(star2d(.035)[::2], .008), GOLD, "gold", off=(-w / 2 + .15 + (w - .3) * ((k * .618) % 1), 1.1 + 2.2 * ((k * .381 + .07 * i) % 1), .006))
        q(box(w, .30, .05, (0, .15, .02), .01) if i else box(w, .16, .05, (0, .08, .02), .01), TRIM); q(tb([[x_, .315 if i else .165, .03] for x_ in np.linspace(-w / 2, w / 2, 3)], .016, 6), GOLD, "gold"); q(box(w, .12, .10, (0, H, .03), .02), TRIM)
    # pointed roof with beams, moons and stars hanging from it
    for i in range(-4, 4):
        th = (i + .5) * step; r0 = R / np.cos(step / 2) + .02; q = np.linspace(0, 1, 9); add(tb(np.stack([np.sin(th) * r0 * (1 - q), G + H + 3.4 * q, -np.cos(th) * r0 * (1 - q)], 1), .07, 7), TRIM)
    u, v = np.meshgrid(np.linspace(-np.pi * .62, np.pi * .62, 60), np.linspace(0, 1, 20), indexing="ij"); r0 = R / np.cos(step / 2) + .1
    add((np.stack([np.sin(u) * r0 * (1 - v), G + H + 3.45 * v, -np.cos(u) * r0 * (1 - v)], -1).reshape(-1, 3), grid_tris(60, 20)), blend("#8a78d8", "#5a4ab0", v.ravel()), face=(0, -1, .3))
    for k in range(15):
        a, r = -1.35 + 2.7 * ((k * .618) % 1), 2.3 + 1.7 * ((k * .37) % 1); x, z, y = np.sin(a) * r, -np.cos(a) * r, 2.35 + .75 * ((k * .53) % 1)
        if k % 5 == 2:
            t = np.linspace(-2.1, 2.1, 22); o = np.r_[np.c_[np.sin(t), -np.cos(t)] * .16, (np.c_[np.sin(t[::-1]) * .82, -np.cos(t[::-1])] * .13 + [0, .055])]; o = o[:, [1, 0]]; add(slab(o, .02), "#ffe6a8", at=(x, y, z))
        else:
            add(slab(star2d(.10 + .03 * (k % 2))[::2], .025), GOLD, "gold", at=(x, y, z), yaw=k)
        add(tb([[x, y + .1, z], [x, 5, z]], .004, 4), "#fff2fa")
    for i in range(-3, 3):
        p = [np.array([np.sin(t) * (R - .12), 3.12, -np.cos(t) * (R - .12)]) for t in (i * step, (i + 1) * step)]; lights_on(p[0], p[1], .20, 9, ("#ffe0a0", "#ffb8d8", "#c8d8ff"), .024, "#fff2fa")
    # bookcase
    b = local((-2.35, G, -3.05), .66); W = "#fff4fb"
    b(box(1.5, 2.35, .04, (0, 1.17, -.15), .005), "#f0c8e4")
    for x in (-.75, .75):
        b(box(.06, 2.35, .34, (x, 1.17, 0), .01), W)
    for y in (.06, .55, 1.0, 1.45, 1.9, 2.36):
        b(box(1.52, .05, .36, (0, y, 0), .01), W)
    b(tb(np.stack([.76 * np.cos(np.linspace(0, np.pi, 20)), 2.40 + .30 * np.sin(np.linspace(0, np.pi, 20)), 0 * np.arange(20)], 1), .035, 8), W); b(slab(heart2d(.13)[::2], .05), "#ff8fc0", off=(0, 2.52, .02))
    COL = ("#ff7fb0", "#8a6ae0", "#5fb8e0", "#ffd36b", "#f29cc4", "#7ad0b0", "#fff0f6", "#c04a8a")
    for j, y in enumerate((.085, .575, 1.025, 1.475, 1.925)):
        x = -.70; k = 0
        while x < .62:
            if (j * 5 + k) % 11 == 6 or (j == 2 and -.1 < x < .22):  # keepsakes between the books
                kind = (j + k) % 3
                if kind == 0:
                    b(sphere((x + .10, y + .17, .03), .085, 16, 11), "#6fc0f0"); b(tb(ring(.10, 0, 24)[:, [0, 2, 1]] + [x + .10, y + .17, .03], .008, 6, True), GOLD, "gold"); b(lathe([(0, 0), (.06, 0), (.02, .04), (.015, .08), (0, .08)], 14), GOLD, "gold", off=(x + .10, y, .03))
                elif kind == 1:
                    b(lathe([(0, 0), (.05, 0), (.075, .08), (.05, .15), (.055, .18), (0, .16)], 18), "#ffb8d8", off=(x + .10, y, .03))
                    for q in range(5):
                        bloom(np.array([-2.35, G, -3.05]) + [(x + .10) * np.cos(.66) + .03 * np.sin(.66) + .035 * np.cos(q * 1.3), y + .22 + .02 * (q % 2), -(x + .10) * np.sin(.66) + .03 * np.cos(.66) + .035 * np.sin(q * 1.3)], .042, COL[q], (.3, .6, 1))
                else:
                    b(soft((x + .10, y + .07, .03), (.09, .07, .08), .3), COL[(j + k) % 8]); b(box(.03, .145, .165, (x + .10, y + .07, .03)), "#fff0f6")
                x += .23
            else:
                tw, h = rng.uniform(.035, .06), rng.uniform(.24, .37); c = COL[(k * 3 + j) % 8]; b(box(tw, h, .22, (x + tw / 2, y + h / 2, .03), .004), c)
                b(box(tw + .002, .012, .222, (x + tw / 2, y + h * .8, .03)), GOLD, "gold"); x += tw + .004
            k += 1
    # canopy bed under a crown
    b = local((2.55, G, -2.55), -.62)
    for x in (-.66, .66):
        for z, h in ((-.95, 1.3), (.85, .78)):
            b(lathe([(0, 0), (.055, 0), (.06, .08), (.04, .12), (.05, .4), (.04, h - .1), (.065, h - .05), (.03, h), (0, h)], 16), W, off=(x, 0, z)); b(sphere((x, h + .04, z), .05, 12, 8), GOLD, "gold")
    o = np.r_[[[-.64, 0], [.64, 0]], np.c_[np.cos(np.linspace(0, np.pi, 20)) * .64, 1.05 + .42 * np.sin(np.linspace(0, np.pi, 20))]]; b(slab(o, .07), "#f0c0e4", off=(0, .2, -.95)); b(slab(heart2d(.22)[::2] + [0, .95, 0], .10), "#ff9cc8", off=(0, .2, -.95))
    b(soft((0, .34, -.03), (.64, .14, .90), .2), W); b(soft((0, .52, .08), (.69, .13, .84), .28), "#ff9ccb")
    for i in range(4):  # quilting
        for j in range(5):
            b(soft((-.48 + .32 * i, .635, -.38 + .27 * j), (.155, .035, .13), .5, n=14, m=8), "#ffb4d8" if (i + j) % 2 else "#e8c0ff")
    for x, z, c, s in ((-.32, -.68, W, .25), (.32, -.68, W, .25), (-.0, -.50, "#ffe08a", .19), (.28, -.44, "#a8d8ff", .15)):
        b(soft((x, .80, z), (s, .17, .085), .55), c)
    crown = np.array([0, 2.72, -.72])
    b(tb(ring(.30, 0, 40), .035, 8, True), GOLD, "gold", off=crown)
    for k in range(9):
        a = k * 2 * np.pi / 9; b(tb([[np.sin(a) * .30, 0, np.cos(a) * .30], [np.sin(a) * .34, .13, np.cos(a) * .34], [np.sin(a) * .36, .24, np.cos(a) * .36]], np.array([.03, .02, .006]), 7), GOLD, "gold", off=crown); b(sphere((np.sin(a) * .36, .26, np.cos(a) * .36), .022, 8, 6), "#ff8fc0", off=crown)
    for s in (1, -1):  # veils falling from the crown to both sides of the headboard
        u, v = np.meshgrid(np.linspace(0, 1, 34), np.linspace(0, 1, 26), indexing="ij"); a = s * (.35 + 2.1 * u); sp = v ** .7
        x = np.sin(a) * (.30 + .10 * v) + s * .52 * sp; z = np.cos(a) * (.30 + .06 * v) - .12 * sp + .045 * np.sin(u * 32) * v; P = np.stack([x, -2.62 * v, z], -1).reshape(-1, 3); b((P, grid_tris(34, 26)), blend("#fff4fb", "#ffc8e4", .5 + .5 * np.sin(u.ravel() * 32)), off=crown, face=(s, 0, .6))
    # dolls' house and toy chest
    b = local((-3.05, G, -1.15), 1.05)
    b(soft((0, .22, 0), (.45, .21, .26), .18), "#ffd36b"); b(soft((0, .47, 0), (.47, .06, .28), .25), "#ff9cc8"); b(slab(star2d(.10)[::2], .03), W, off=(0, .22, .265))
    h = np.array([0, .53, 0]); b(box(.56, .44, .32, (0, .22, 0), .004), "#fff0f8", off=h); b(slab([[-.36, 0], [.36, 0], [0, .34]], .40), "#a07ae8", off=h + [0, .44, 0])
    for x, y in ((-.16, .30), (.16, .30), (-.16, .11), (.16, .11)):
        b(box(.11, .11, .01, (x, y, .165)), "#ffe0a0", "glow", off=h); b(tb([[x - .055, y - .055, .17], [x + .055, y - .055, .17], [x + .055, y + .055, .17], [x - .055, y + .055, .17]], .008, 5, True), "#ff8fc0", off=h)
    b(box(.10, .17, .02, (0, .085, .16), .004), "#ff7fb0", off=h); b(slab(heart2d(.06)[::2], .02), "#ff7fb0", off=h + [0, .58, .205])
    # bedside table and a lamp
    b = local((1.35, G, -3.55), -.3); b(lathe([(0, 0), (.16, 0), (.04, .06), (.035, .48), (.22, .52), (.22, .56), (0, .56)], 28), W); b(lathe([(0, .56), (.06, .56), (.03, .62), (.05, .70), (.015, .76), (0, .76)], 18), "#ffb8d8"); b(lathe([(.14, .74), (.08, .92), (.0, .92)], 24), "#ffe6b8", "glow")
    # clouds and towers beyond the window
    for k in range(40):
        r = rng.uniform(.8, 2.0); add(sphere((rng.uniform(-9, 9), rng.uniform(-2.6, -.3), rng.uniform(-20, -9)), r, 14, 9, (1.6, .6, 1)), ("#ffd0e8", "#e8c8ff", "#fff0f8")[k % 3], "far")
    for x, z, r, h in ((-2.0, -16, .6, 2.1), (2.2, -18, .7, 2.6), (.6, -21, .55, 3.4), (-3.6, -20, .6, 3.0)):
        add(lathe([(r, -4), (r, h), (r * 1.25, h + .2), (r * 1.25, h + .5), (0, h + .5)], 18), "#e6d4ff", "far", at=(x, 0, z)); add(lathe([(r * 1.35, h + .45), (r * .5, h + 1.4), (0, h + 2.6)], 18), "#ff8fc0", "far", at=(x, 0, z)); add(sphere((x, h - .5, z + r), .13, 8, 6, (1, 1.6, .4)), "#ffe0a0", "glow")
    L = [("AREA", (-2.6, 3.1, 3.4), -.7, 230, (1, .88, .84), 1.6), ("AREA", (0, 1.9, -3.9), 0, 26, (.86, .8, 1), 1.4)]
    pts = [((1.35, .85, -3.3), 14, (1, .75, .5), .12), ((0, 2.9, -2.4), 60, (1, .82, .9), .6), ((-2.6, 2.4, -1.2), 26, (1, .8, .75), .4), ((2.9, 2.2, -1.0), 26, (1, .8, .95), .4)]
    return L, pts


# ---------------------------------------------------------------- Fashion District, shared pieces
INK, PINK, YEL, PUR, TEAL, WHITE = "#23202b", "#ff5fa8", "#ffc93c", "#8d5be0", "#27c4c9", "#fff6fc"


def stage_block(top, side):
    """The square runway block of the first district room, with bulbs round it."""
    for r, y, h, c in ((1.90, -.045, .045, top), (2.18, -.115, .025, side)):
        p, t = rbox(np.array([0, y, 0]), (r, h, r), exp=.18, n=64, m=8); add((p, t), c)
    f = lambda v: np.sign(v) * np.abs(v) ** .18
    for q in np.linspace(0, 2 * np.pi, 44, endpoint=False):
        add(sphere((f(np.cos(q)) * 2.05, -.075, f(np.sin(q)) * 2.05), .028, 8, 6), "#fff0b8", "glow")


def frock(put, off, col, col2, L=.75, w=.24, hanger=True):
    v = np.linspace(0, 1, 14); prof = np.interp(v * L, [0, .03, .09, .24, .34, L], [.10, .138, .146, .108, .15, w]); a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    p = np.stack([np.cos(a)[:, None] * prof * (1 + .10 * np.cos(a * 8)[:, None] * smooth(.4, 1, v)), np.tile(-L * v, (40, 1)), np.sin(a)[:, None] * prof * (.62 if hanger else 1)], -1).reshape(-1, 3)
    c = np.where((np.tile(v, 40) * L > .24)[:, None], rgb(col2), rgb(col)); put((p, grid_tris(40, 14, True)), c, off=off)
    if hanger:
        put(tb([[-.16, -.04, 0], [0, .03, 0], [.16, -.04, 0]], .008, 5), "#d9d6e6", "gold", off=off)


def dummy(at, yaw, col, col2, L=.8, w=.36, skin="#fff0f4", h=1.45):
    """A dress form wearing something half finished or fully fabulous."""
    q = local(at, yaw); q(lathe([(0, 0), (.20, 0), (.20, .03), (.03, .06), (.02, h - .75), (0, h - .75)], 24), "#d9d6e6", "gold")
    q(lathe([(0, h - .55), (.10, h - .52), (.135, h - .42), (.095, h - .27), (.13, h - .12), (.125, h - .05), (.05, h + .02), (.045, h + .08), (0, h + .085)], 28), skin); q(sphere((0, h + .11, 0), .035, 12, 8), GOLD, "gold")
    frock(q, (0, h - .03, 0), col, col2, L, w, False)


def plant(at, h, kind="palm", pot=PINK):
    q = local(at); q(lathe([(0, 0), (.17, 0), (.22, .30), (.24, .32), (.24, .36), (.20, .36), (0, .33)], 28), pot)
    if kind == "palm":
        q(tb([[0, .3, 0], [.03, .3 + h * .5, 0], [0, .3 + h, 0]], .035, 9), "#a8744c")
    for k in range(13):
        b = k * 2.4; s = np.linspace(0, 1, 14); L = rng.uniform(.5, .72); up = rng.uniform(.2, .5) + (.15 if kind != "palm" else 0); y0 = .3 + (h if kind == "palm" else 0)
        c = np.stack([np.sin(b) * L * s, y0 + up * np.sin(s * 2.3) - .12 * s ** 2, np.cos(b) * L * s], 1); wd = np.array([np.cos(b), 0, -np.sin(b)]); W = .085 * np.sin(np.pi * np.clip(s * .93 + .05, 0, 1)) ** .7
        P = np.stack([c - wd * W[:, None] - [0, .02, 0], c, c + wd * W[:, None] - [0, .02, 0]], 1).reshape(-1, 3); q((P, grid_tris(14, 3)), shade(("#3fae6a", "#5cc77a", "#2f9460")[k % 3], 1), face=(0, 1, .2))


def city(n, x, z, hmax, cols, seed, wins=("#ffe08a", "#ff9ad0", "#9adfff", "#fff3c8"), base=-6.0):
    r = np.random.default_rng(seed)
    for k in range(n):
        X, Z = r.uniform(-x, x), r.uniform(*z); w, h = r.uniform(1.0, 2.2), r.uniform(.3, 1) * hmax * (.65 + .5 * np.exp(-(X / 7) ** 2)); c = cols[k % len(cols)]
        add(far_box(w, h - base, w, (X, (h + base) / 2, Z)), c, "far")
        if k % 3 == 0:
            add(far_box(w * .6, .5, w * .6, (X, h + .25, Z)), c, "far")
        for _ in range(int((h + 2) * 6)):
            add(box(.12, .17, .02, (X + r.integers(-3, 4) * w / 8, h - .3 - r.integers(0, int((h + 3) / .34)) * .34, Z + w / 2 + .012)), wins[r.integers(len(wins))], "glow")
        if k % 6 == 0:
            add(tb([[X, h, Z], [X, h + 1.3, Z]], .03, 5), c, "far"); add(sphere((X, h + 1.35, Z), .07, 6, 5), "#ff4f7a", "glow")


# ---------------------------------------------------------------- Fashion District: the mall
def mall():
    stage_block("#fff0f8", PINK); H2 = 2.05
    # mezzanine with a glass rail, shops above and below
    add(box(11, .26, 3.0, (0, H2, -6.7)), WHITE); add(box(11, .07, .05, (0, H2 - .03, -5.18)), PINK); add(tb([[x, H2 + .10, -5.17] for x in np.linspace(-5.5, 5.5, 4)], .022, 8), "#7ef0ff", "glow")
    add(box(11, 5.4, .2, (0, 2.5, -8.0)), "#ffc4e0")
    for s in (1, -1):
        add(box(4.7, .62, .025, (s * 3.15, H2 + .45, -5.22)), "#d0f0ff", "glass"); add(tb([[s * .78, H2 + .80, -5.22], [s * 5.5, H2 + .80, -5.22]], .035, 9), PINK)
        for x in np.arange(.8, 5.5, 1.15):
            add(tb([[s * x, H2 + .1, -5.22], [s * x, H2 + .8, -5.22]], .018, 7), "#d9d6e6", "gold")
    for x, name, c in ((-3.3, "BOWS", TEAL), (0, "GLOSS", PUR), (3.3, "KICKS", "#ff8a4c")):
        add(box(2.7, 1.5, .1, (x, H2 + .95, -7.85)), c); add(box(2.4, 1.2, .04, (x, H2 + .82, -7.78)), "#fff0dc"); add(box(2.3, .05, .06, (x, H2 + 1.38, -7.73)), "#ffe0b8", "glow"); add(box(2.8, .44, .14, (x, H2 + 1.72, -7.78), .02), c); sign(name, .46, WHITE, (x, H2 + 1.72, -7.66), cls="matte", back=INK)
        for k in range(4):
            add(sphere((x - .9 + .6 * k, H2 + .42, -7.70), .17, 12, 9, (1, 1.5, .4)), (PINK, YEL, TEAL, PUR)[k])
    # escalator up the middle
    n = 13
    for k in range(n):
        u = k / (n - 1); z, y = -3.05 - 2.25 * u, G + .06 + (H2 + .10 - G) * u; add(box(.92, .19, .22, (0, y, z), .006), "#7a7494" if k % 2 else "#8e88aa"); add(box(.92, .018, .02, (0, y + .097, z + .105)), YEL)
    for s in (1, -1):
        lo, hi = np.array([s * .56, G + .10, -2.80]), np.array([s * .56, H2 + .15, -5.35]); q = np.array([lo, hi, hi + [0, .60, 0], lo + [0, .60, 0]])
        add((np.r_[q, q], np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6]])), "#d0f0ff", "glass", face=(-s, .01, 0)); add(tb([lo + [0, .05, .12], lo + [0, .45, .18], lo + [0, .66, 0], hi + [0, .66, 0], hi + [0, .60, -.3]], .042, 10), PINK)
        add(tb([lo + [0, -.02, 0], hi + [0, -.02, 0]], .075, 8), WHITE); add(tb([lo + [s * .07, .07, 0], hi + [s * .07, .07, 0]], .016, 7), "#ff9ad8", "glow")
    # two big shopfronts, turned towards the runway
    for s, name, c, c2, font in ((-1, "STARLET", PINK, YEL, "bungee"), (1, "Pop Candy", TEAL, PINK, "chewy")):
        q = local((s * 2.95, G, -4.25), -s * .32); W = 2.9
        q(box(W, 2.12, .1, (0, 1.06, -.85)), "#ffd9ec" if s < 0 else "#d8f6f4"); q(box(W, .06, .95, (0, .06, -.42), .005), WHITE)
        for x in (-W / 2, -.42 * s, W / 2):
            q(box(.13, 2.12, .13, (x, 1.06, 0), .012), WHITE)
        q(box(W + .2, .52, .22, (0, 2.10, .04), .03), c); q(box(W + .2, .045, .24, (0, 1.84, .045), .005), "#fff0b8", "glow")
        at = np.array([s * 2.95, G, -4.25]); yw = -s * .32; f = lambda x, y, z: at + [x * np.cos(yw) + z * np.sin(yw), y, -x * np.sin(yw) + z * np.cos(yw)]
        sign(name, .60 if s < 0 else .62, "#fff6d8", f(0, 2.10, .20), yw, back=INK, font=font)
        for k in range(12):  # striped awning
            x = -W / 2 + W * (k + .5) / 12; a = np.linspace(0, 1, 7); w_ = W / 24
            P = np.concatenate([[[x + d, 1.80 - .30 * t ** 1.4, .06 + .52 * t], ] for t in a for d in (-w_, w_)]); q((P, grid_tris(7, 2)), WHITE if k % 2 else c, face=(0, 1, 1)); o = np.linspace(0, np.pi, 9); q(disc(np.stack([x + np.cos(o) * w_, 1.505 - np.sin(o) * .09, 0 * o + .58], 1)), WHITE if k % 2 else c, face=(0, 0, 1))
        for x, wd in ((W / 4 - .1 * s, 1.5), (-W / 4 - .1 * s, .9)):
            q(tb([[x - wd * .42, .1, .05], [x - wd * .42, 1.75, .05]], .010, 5), "#d9d6e6", "gold")
        if s < 0:
            for x, a_, b_ in ((-.95, PINK, "#ffb0d8"), (-.30, YEL, "#ff8a4c"), (.82, "#ffffff", PUR)):
                dummy(f(x, .09, -.38), yw, a_, b_, .72, .30, h=1.32)
            for k in range(5):
                q(slab(star2d(.09)[::2], .02), "#fff0a8", "glow", off=(-1.2 + .6 * k, 1.62 - .05 * (k % 2), -.6))
        else:
            for k in range(4):  # jars of sweets
                x = -.95 + .55 * k + .28 * (k > 2); jar = (YEL, PINK, "#8be08a", PUR)[k]; q(lathe([(0, .10), (.19, .10), (.20, .50), (.12, .60), (.12, .64), (0, .64)], 24), "#e8fbff", "glass", off=(x, 0, -.35)); q(lathe([(0, .64), (.14, .64), (.14, .70), (.03, .74), (0, .78)], 20), jar, off=(x, 0, -.35))
                for j in range(26):
                    b = j * 2.4; r = .18 * np.sqrt((j % 9) / 8); q(sphere((x + np.cos(b) * r, .15 + .045 * (j // 4), -.35 + np.sin(b) * r), .042, 8, 6), (jar, WHITE, "#ff8a4c")[j % 3])
            for k in range(5):  # giant lollies
                x = -1.05 + .52 * k; q(tb([[x, .1, -.6], [x, 1.2, -.6]], .016, 6), WHITE); t = np.linspace(0, 1, 60); q(sphere((x, 1.32, -.6), .19, 20, 12, (1, 1, .28)), (PINK, YEL, PUR, TEAL, "#ff8a4c")[k]); q(tb(np.stack([x + .165 * t * np.cos(t * 15), 1.32 + .165 * t * np.sin(t * 15), -.545 + .012 * (1 - t)], 1), .014, 5), WHITE)
    # skylight, banners, balloons, palms, benches
    for z in (-3.2, -4.6, -6.0, -7.4):
        t = np.linspace(0, np.pi, 30); add(tb(np.stack([np.cos(t) * 5.4, 3.75 + 1.3 * np.sin(t), 0 * t + z], 1), .05, 7), WHITE)
    for b in np.linspace(.25, np.pi - .25, 9):
        add(tb([[np.cos(b) * 5.4, 3.75 + 1.3 * np.sin(b), z] for z in (-3.0, -5.5, -8)], .03, 6), WHITE)
    for x, c, sh in ((-1.55, PUR, "heart"), (1.55, PINK, "star")):
        add(slab([[-.34, 0], [0, -.16], [.34, 0], [.34, 1.25], [-.34, 1.25]], .025), c, at=(x, 2.62, -4.3)); o = (heart2d(.2) if sh == "heart" else star2d(.22)) + [0, .68, .03]; add(slab(o[::2] - [0, 0, 0], .02), WHITE, at=(x, 2.62, -4.28)); add(tb([[x - .4, 3.88, -4.3], [x + .4, 3.88, -4.3]], .022, 7), GOLD, "gold")
        for d in (-.36, .36):
            add(tb([[x + d, 3.88, -4.3], [x + d, 5.0, -4.3]], .006, 4), INK)
    for s in (1, -1):
        plant((s * 1.45, G, -2.95), .95, "palm", (PUR, YEL)[s > 0]); q = local((s * 3.55, G, -1.75), -s * .9); q(soft((0, .36, 0), (.62, .075, .24), .25), (PINK, TEAL)[s > 0])
        for x in (-.42, .42):
            q(tb([[x, 0, -.18], [x, .30, 0], [x, 0, .18]], .022, 7), "#d9d6e6", "gold")
    for k in range(9):
        b = k * 2.4; r = .24 * np.sqrt(k / 9 + .1); p = np.array([-2.75 + np.cos(b) * r * 1.3, 1.38 + .30 * np.sin(b) + .07 * (k % 3), -2.35 + np.sin(b) * r * .7]); add(sphere(p, .155, 18, 13, (1, 1.18, 1)), (PINK, YEL, TEAL, PUR, "#ff8a4c")[k % 5]); add(tb([p - [0, .17, 0], [-2.75, .55, -2.35], [-2.75, G + .1, -2.35]], .004, 4), WHITE)
    add(soft((-2.75, G + .1, -2.35), (.11, .10, .11), .4), PINK)
    q = local((2.95, G, -2.45), -.5)  # someone's shopping, resting for a moment
    for x, z, h, c, k in ((-.2, 0, .46, PINK, 0), (.14, .08, .36, YEL, 1), (.40, -.06, .52, PUR, 2)):
        q(box(.30, h, .16, (x, h / 2, z), .004), c); q(slab((star2d(.075) if k % 2 else heart2d(.08))[::2], .012), WHITE, off=(x, h * .55, z + .085)); t = np.linspace(0, np.pi, 12); q(tb(np.stack([x + np.cos(t) * .07, h + .10 * np.sin(t), 0 * t + z], 1), .008, 5), INK)
    L = [("AREA", (0, 5.0, -3.2), 0, 90, (1, .95, 1), 3)]
    pts = [((-2.7, 1.5, -4.2), 11, (1, .85, .8), .3), ((2.7, 1.5, -4.2), 11, (.9, 1, 1), .3), ((0, 4.2, -5.0), 26, (1, .8, .92), .6), ((0, 3.5, 1.5), 170, (1, .92, .95), .9), ((-3, 2.6, -2.2), 45, (1, .7, .9), .4), ((3, 2.6, -2.2), 45, (.75, .9, 1), .4)]
    return L, pts


# ---------------------------------------------------------------- Fashion District: the rooftop
def rooftop():
    stage_block("#ffe2ee", TEAL); BR = "#c0586a"
    # parapet with coping, laid in brick
    def brick(w, h, at, yaw=0.0, col=BR):
        q = local(at, yaw); q(box(w, h, .16, (0, h / 2, -.03)), shade(col, .62)); n = int(h / .115)
        for j in range(n):
            x = -w / 2 + (.13 if j % 2 else 0)
            while x < w / 2 - .02:
                L = min(.25, w / 2 - x); q(box(L - .018, .095, .05, (x + L / 2, .058 + j * h / n, .055)), shade(col, rng.uniform(.82, 1.16))); x += .26
        q(box(w + .1, .09, .32, (0, h + .04, 0), .015), "#ffe6d8")
    brick(9.6, .92, (0, G, -4.3))
    for s in (1, -1):
        brick(5.0, .92, (s * 4.8, G, -1.9), -s * np.pi / 2)
    # little stair house with a pink door
    q = local((3.35, G, -3.35), -.42); brick(1.9, 2.25, (3.35, G, -3.35), -.42, "#a85a9a"); q(box(1.9, 2.25, 1.0, (0, 1.12, -.60)), "#8a4a80"); q(box(2.15, .10, 1.4, (0, 2.38, -.42), .02), WHITE)
    q(box(.86, 1.72, .06, (-.18, .86, .10), .01), PINK); q(box(.50, .46, .02, (-.18, 1.30, .14)), "#ffe6a8", "glow"); q(sphere((.12, .84, .16), .035, 10, 7), GOLD, "gold"); q(box(1.0, .06, .5, (-.18, .03, .30), .01), WHITE)
    for d, a_, b_ in ((-.18, [-.64, 0], [-.64, 1.76]), (0, [-.64, 1.76], [.28, 1.76]), (0, [.28, 1.76], [.28, 0])):
        q(tb([[*a_, .12], [*b_, .12]], .026, 7), WHITE)
    yw = -.42; f = lambda x, y, z: np.array([3.35 + x * np.cos(yw) + z * np.sin(yw), G + y, -3.35 - x * np.sin(yw) + z * np.cos(yw)])
    neon(star2d(.20), YEL, f(.62, 1.55, .16), .016, yaw=yw); sign("PARTY", .40, "#7ef0ff", f(-.1, 2.03, .15), yw, back=INK)
    # water tower
    q = local((-3.3, G, -3.75))
    for x in (-.55, .55):
        for z in (-.5, .5):
            q(tb([[x * 1.15, 0, z * 1.15], [x * .9, 1.75, z * .9]], .045, 7), INK)
    for z in (-.52, .52):
        q(tb([[-.62, .1, z], [.52, 1.6, z]], .02, 5), INK); q(tb([[.62, .1, z], [-.52, 1.6, z]], .02, 5), INK)
    q(lathe([(0, 1.72), (.86, 1.72), (.86, 1.80), (0, 1.80)], 30), INK)
    for k in range(28):
        b = k * 2 * np.pi / 28; q(box(.17, 1.25, .05, (0, 2.42, .76), .008), shade("#e88a5c", .86 + .22 * (k % 3) / 2), turn=b)
    for y in (1.95, 2.4, 2.86):
        q(tb(ring(.795, y, 40), .017, 6, True), "#d9d6e6", "gold")
    q(lathe([(.93, 3.04), (.0, 3.62)], 30), TEAL); q(sphere((0, 3.64, 0), .06, 10, 7), GOLD, "gold"); neon(heart2d(.30), PINK, (-3.3, G + 2.42, -2.92), .022)
    # billboard on the roof behind
    add(box(3.3, 1.35, .10, (0, 2.62, -6.6), .01), "#3a1f7a"); sign("DOLL FM", .92, "#ffe45c", (0, 2.80, -6.5), back=PINK); s = np.linspace(-1.35, 1.35, 60); add(tb(np.stack([s, 2.28 + .12 * np.sin(s * 22) * np.exp(-(s * 1.1) ** 2), 0 * s - 6.52], 1), .020, 6), "#7ef0ff", "glow")
    for x in (-1.3, 0, 1.3):
        add(tb([[x, -1, -6.7], [x, 2.0, -6.7]], .05, 6), INK)
    for x in np.linspace(-1.65, 1.65, 15):
        for y in (1.93, 3.31):
            add(sphere((x, y, -6.53), .035, 8, 6), "#fff0b8", "glow")
    # poles and strings of bulbs
    P = [np.array(p) for p in ((-4.4, 2.95, -4.1), (0, 3.2, -4.15), (4.4, 2.95, -4.1), (-4.5, 3.1, -.6), (4.5, 3.1, -.6))]
    P[1] = np.array([0, 3.42, -6.45])
    for p in P[:1] + P[2:]:
        add(tb([[p[0], G, p[2]], p], .03, 7), WHITE)
    C = ("#ffe08a", "#ff9ad0", "#9adfff", "#ffb06a", "#c8a0ff")
    for a_, b_, d, n in ((P[0], P[1], .42, 11), (P[1], P[2], .42, 11), (P[3], P[1], .55, 13), (P[4], P[1], .55, 13), (P[0], P[3], .3, 8), (P[2], P[4], .3, 8)):
        lights_on(a_, b_, d, n, C, .036, INK)
    # pallet sofa with cushions, a paddling pool with a flamingo, planters
    q = local((-2.95, G, -2.0), .72)
    for y in (.05, .20):
        for z in (-.34, -.12, .10, .32):
            q(box(1.7, .035, .17, (0, y + .05, z), .004), "#e8b080")
        for x in (-.7, 0, .7):
            q(box(.10, .10, .80, (x, y, 0), .004), "#d09468")
    q(soft((0, .38, .02), (.86, .10, .42), .25), PUR); q(soft((0, .66, -.36), (.86, .24, .10), .3), "#a07af0")
    for x, c, t in ((-.60, YEL, .2), (-.24, PINK, -.15), (.36, TEAL, .1), (.66, "#ff8a4c", -.25)):
        q(soft((x, .62, -.18), (.19, .19, .085), .5), c)
    q = local((2.75, G, -1.55)); q(tb(ring(.70, .10, 60), .11, 12, True), PINK); q(tb(ring(.70, .27, 60), .10, 12, True), YEL); q(lathe([(0, .26), (.66, .26)], 48), "#7fe4ff", "glass", face=(0, 1, 0)); q(lathe([(0, .12), (.66, .12)], 48), "#3fb8e8", face=(0, 1, 0))
    fl = local((2.72, G + .30, -1.55), -.5); fl(tb(ring(.27, 0, 40), .10, 12, True), "#ff7fb8"); s = np.linspace(0, 1, 26); nk = np.stack([.0 * s, .02 + .56 * s + .10 * np.sin(s * np.pi), .30 + .10 * np.sin(s * 4.4) + .12 * smooth(.75, 1, s)], 1); fl(tb(nk, .062 - .018 * s, 12), "#ff7fb8"); fl(sphere(nk[-1] + [0, .0, .02], .075, 14, 10, (.9, .95, 1.15)), "#ff7fb8"); fl(tb([nk[-1] + [0, -.01, .08], nk[-1] + [0, -.05, .15], nk[-1] + [0, -.11, .165]], np.array([.034, .026, .008]), 8), INK)
    for x in (-.045, .045):
        fl(sphere(nk[-1] + [x * 1.35, .025, .045], .014, 8, 6), INK)
    for k in range(5):
        b = -.5 + .25 * k; fl(sphere((np.sin(b) * .1, .10 + .02 * k, -.30 - .02 * k), .07, 10, 7, (.5, 1, 1.2)), "#ff9fcc")
    for k in range(4):
        q(sphere((-.35 + .22 * k, .29, .32 - .12 * (k % 2)), .055, 10, 7), (YEL, TEAL, WHITE, PUR)[k])
    for x, z, h, kind, c in ((-1.72, -3.75, .1, "bush", YEL), (1.75, -3.75, .1, "bush", PUR), (-4.1, -1.2, .75, "palm", TEAL), (4.15, -2.35, .75, "palm", PINK)):
        plant((x, G, z), h, kind, c)
    q = local((-1.95, G, -1.55), .5); q(lathe([(0, 0), (.22, 0), (.03, .04), (.03, .38), (.28, .40), (.28, .43), (0, .43)], 30), WHITE)  # drinks
    for x, z, c in ((-.10, .02, "#ff9a5c"), (.09, -.05, "#8be08a"), (.04, .13, PINK)):
        q(lathe([(0, .43), (.035, .43), (.045, .58), (0, .57)], 14), c, off=(x, 0, z)); q(tb([[x, .55, z], [x + .035, .70, z]], .006, 5), WHITE); q(sphere((x + .045, .585, z), .022, 8, 6), YEL)
    city(60, 16, (-27, -11), 5.6, ("#4a2f8c", "#5b3aa0", "#6a3a98", "#3c2a78"), 21)
    L = [("AREA", (-4, 4.5, 3), -.8, 200, (1, .72, .62), 2.5)]
    pts = [((0, 2.7, -3.6), 55, (1, .82, .55), .5), ((-3, 2.6, -1.8), 42, (1, .7, .75), .5), ((3, 2.6, -1.6), 42, (1, .78, .6), .5), ((3.0, 1.4, -2.7), 10, (1, .8, .5), .15), ((-3.3, 2.3, -2.6), 14, (1, .3, .6), .2), ((0, 3.4, 1.5), 110, (1, .85, .85), .9)]
    return L, pts


# ---------------------------------------------------------------- Fashion District: the design studio
def studio():
    stage_block("#fff4e6", YEL); Z, H = -4.5, 4.7; RB = ("#ff5f7a", "#ff8a4c", "#ffc93c", "#8fd46a", "#36c4b8", "#4a9cf0", "#8d6be0", "#ff6fb8")
    for x0, x1, y0, y1 in ((-5, .75, 0, H), (4.05, 5, 0, H), (.75, 4.05, 0, .85), (.75, 4.05, 3.05, H)):
        add(box(x1 - x0, y1 - y0, .2, ((x0 + x1) / 2, G + (y0 + y1) / 2, Z - .1)), "#ffd2c4")
    for s in (1, -1):
        add(box(.2, H, 6, (s * 5.0, G + H / 2, Z + 3)), "#8fdcd4")
    add(box(10, .16, .06, (0, G + .08, Z + .03), .008), WHITE); add(box(10, .10, .10, (0, G + H, Z + .05), .02), WHITE)
    # the great factory window
    for x in np.linspace(.75, 4.05, 6):
        add(box(.06, 2.2, .12, (x, G + 1.95, Z)), INK)
    for y in (.85, 1.4, 1.95, 2.5, 3.05):
        add(box(3.36, .055, .12, (2.4, G + y, Z)), INK)
    add(box(3.6, .07, .38, (2.4, G + .82, Z + .14), .012), WHITE)
    for k, c in enumerate((PINK, TEAL, YEL)):
        q = local((1.35 + .95 * k, G + .855, Z + .16)); q(lathe([(0, 0), (.07, 0), (.095, .13), (0, .13)], 18), c); bush((1.35 + .95 * k, G + 1.07, Z + .16), .13, dense=500, leaf=.05)
    # pinboard full of sketches
    add(box(2.5, 1.55, .05, (-.95, G + 2.12, Z + .03), .006), "#e8b98a"); add(tb(np.array([[-2.2, 1.345, 0], [.3, 1.345, 0], [.3, 2.895, 0], [-2.2, 2.895, 0]]) + [0, G, Z + .06], .035, 6, True), WHITE)
    for k in range(13):
        x, y = -1.93 + .49 * (k % 5) + .05 * np.sin(k * 5), G + 2.55 - .47 * (k // 5) + .03 * np.cos(k * 3); t = .10 * np.sin(k * 2.7); c = RB[(k * 3) % 8]; q = lambda m, cc, cl="matte", z=0.0: add(m, cc, cl, at=(x, y, Z + .062 + z), tilt=t)
        q(box(.36, .42, .008), ("#ffffff", "#fff4d8", "#ffeaf4")[k % 3])
        if k % 4 == 3:
            for i in range(6):
                q(box(.095, .12, .006, (-.11 + .11 * (i % 3), .07 - .15 * (i // 3), .006)), RB[(k + i) % 8])
        else:  # croquis: a little figure in a big skirt
            q(slab([[-.03, .05], [-.05, .12], [.05, .12], [.03, .05], [.10 + .03 * (k % 3), -.15], [-.10 - .03 * (k % 3), -.15]], .008), c, z=.008); q(sphere((0, .155, .006), .024, 9, 6, (1, 1.1, .3)), "#c98a62"); q(tb([[-.03, -.15, .006], [-.035, -.19, .006]], .006, 4), INK); q(tb([[.03, -.15, .006], [.035, -.19, .006]], .006, 4), INK)
        q(sphere((0, .19, .012), .014, 8, 6), RB[(k + 2) % 8])
    sign("MAKE IT FABULOUS", .36, PINK, (-.95, G + 3.18, Z + .09), back=INK)
    # wall of fabric rolls
    q = local((-3.5, G, -3.95), .30); q(box(1.95, 2.6, .06, (0, 1.3, -.22)), "#fff0e6")
    for x in (-.98, 0, .98):
        q(box(.06, 2.6, .46, (x, 1.3, 0), .008), WHITE)
    for y in (.05, .72, 1.36, 2.0, 2.6):
        q(box(2.0, .05, .48, (0, y, 0), .008), WHITE)
    roll = lambda put, r, L, c, off: (put((lathe([(0, -L / 2), (r, -L / 2), (r, L / 2), (0, L / 2)], 18)[0][:, [0, 2, 1]], lathe([(0, 0)] * 4, 18)[1]), c, off=off), put((lathe([(0, 0), (.022, 0), (.022, .012), (0, .012)], 10)[0][:, [0, 2, 1]], lathe([(0, 0)] * 4, 10)[1]), "#c98f60", off=np.array(off) + [0, 0, L / 2]))
    i = 0
    for j, y in enumerate((.075, .745, 1.385, 2.025)):
        for sx in (-.49, .49):
            for row in range(3):
                for k in range(4 - row % 2):
                    r = .098; roll(q, r, .42 + .04 * ((i * 7) % 3), shade(RB[(j * 2 + (sx > 0) + row) % 8], .85 + .1 * (k % 3)), (sx - .33 + .215 * k + .107 * (row % 2), y + r + .178 * row, 0)); i += 1
    # thread wall over the window's right side and pendant lamps
    for k in range(4):
        x = (-2.95, .62, 1.95, 3.4)[k]; z = -2.7 - .5 * (k % 2); c = RB[(k * 2 + 1) % 8]; add(tb([[x, 2.85 + .1 * (k % 2), z], [x, 5, z]], .008, 5), INK); add(lathe([(.05, .20), (.07, .17), (.20, .03), (.27, -.05), (.26, -.055), (.18, .02), (.05, .15)], 32), c, at=(x, 2.70 + .1 * (k % 2), z)); add(sphere((x, 2.68 + .1 * (k % 2), z), .075, 12, 8), "#fff0c0", "glow")
    # dress forms, one finished and one still in pins
    dummy((-1.75, G, -3.0), .3, PINK, "#ffb8dc", .98, .46, h=1.62); dummy((2.05, G, -3.05), -.3, TEAL, YEL, .80, .38, h=1.56); dummy((3.35, G, -3.25), -.45, PUR, "#c8a8ff", 1.05, .42, h=1.66)
    for k in range(9):
        b = k * .7; add(sphere((-1.75 + .13 * np.sin(b), G + 1.36 - .05 * k, -3.0 + .13 * np.cos(b) + .02), .014, 7, 5), YEL)
    # cutting table: cloth spilling over the edge, scissors, chalk, tape
    q = local((-3.0, G, -1.75), .82); q(box(1.75, .07, .85, (0, .80, 0), .012), WHITE)
    for x in (-.78, .78):
        for z in (-.34, .34):
            q(tb([[x * .9, .78, z * .9], [x, 0, z]], .032, 8), "#e8b080")
    q(box(1.5, .04, .6, (0, .28, 0), .008), "#ffe0c8")
    for k in range(5):
        q(soft((-.55 + .28 * k, .36 + .03 * (k % 2), 0), (.13, .06 + .02 * (k % 2), .22), .25), RB[(k * 3 + 1) % 8])
    u, v = np.meshgrid(np.linspace(0, 1, 40), np.linspace(0, 1, 34), indexing="ij"); d = np.maximum(v - .62, 0); P = np.stack([-.1 + .75 * u + .03 * np.sin(v * 9), .845 + .012 * np.sin(u * 20 + v * 8) - np.maximum(d * 1.65 - .03, 0), -.33 + 1.22 * np.minimum(v, .62) + np.minimum(d, .03) + .035 * np.sin(u * 24) * (d > .03)], -1).reshape(-1, 3)
    k_ = ((np.floor(u * 8) + np.floor(v * 12)) % 2).ravel(); q((P, grid_tris(40, 34)), blend("#ff8fc4", "#ffe0f0", k_), face=(0, 1, .6))
    for s in (1, -1):
        a = np.linspace(0, 2 * np.pi, 18, endpoint=False); q(tb(np.stack([-.52 + s * .045 + .035 * np.cos(a), 0 * a + .85, .18 + .045 * np.sin(a)], 1), .011, 6, True), PINK); q(tb([[-.52 + s * .03, .852, .14], [-.52 - s * .035, .852, -.10]], np.array([.014, .004]), 6), "#d9d6e6", "gold")
    t = np.linspace(0, 1, 60); q(tb(np.stack([-.75 + .5 * t, .845 + 0 * t, -.18 + .07 * np.sin(t * 14)], 1), .016, 5, flat=.25), YEL)
    for k in range(6):
        q(lathe([(0, 0), (.035, 0), (.035, .012), (.022, .014), (.026, .035), (.022, .062), (.035, .064), (.035, .076), (0, .076)], 14), RB[k], off=(.62 + .09 * (k % 3) - .08, .835, -.32 + .09 * (k // 3)))
    # button jars, magazines and a stool on the right
    q = local((3.55, G, -1.75), -.85); q(box(1.3, .06, .5, (0, .72, 0), .012), YEL)
    for x in (-.56, .56):
        q(box(.06, .72, .44, (x, .36, 0), .01), WHITE)
    for k in range(3):
        c = RB[(k * 3) % 8]; q(lathe([(0, .75), (.10, .75), (.11, .98), (.09, 1.02), (0, 1.02)], 20), "#e8fbff", "glass", off=(-.4 + .28 * k, 0, 0)); q(lathe([(0, 1.02), (.10, 1.02), (.10, 1.06), (0, 1.07)], 20), c, off=(-.4 + .28 * k, 0, 0))
        for j in range(20):
            b = j * 2.4; r = .075 * np.sqrt((j % 7) / 7); q(sphere((-.4 + .28 * k + np.cos(b) * r, .785 + .028 * (j // 4), np.sin(b) * r), .026, 8, 5, (1, .5, 1)), RB[(j + k) % 8])
    for k in range(5):
        q(box(.26, .022, .34, (.43, .765 + .024 * k, 0), .002), RB[(k * 3 + 2) % 8], turn=.08 * np.sin(k * 3))
    city(34, 13, (-24, -11), 5.0, ("#7ab8e8", "#8fc8f0", "#a0b4ec", "#b8c4f4"), 8, ("#ffffff", "#fff3c8", "#e0f4ff"))
    L = [("AREA", (2.4, 2.0, -3.6), 0, 40, (1, .95, .86), 2.2), ("AREA", (-2, 3.4, 3.2), -.5, 170, (1, .92, .86), 2.0)]
    pts = [((-2.7, 2.5, -2.7), 26, (1, .86, .66), .3), ((-.9, 2.6, -3.2), 26, (1, .86, .66), .3), ((.9, 2.5, -2.7), 22, (1, .86, .66), .3), ((2.7, 2.6, -3.0), 22, (1, .86, .66), .3)]
    return L, pts


# ---------------------------------------------------------------- Fashion District: the roller arcade
def arcade():
    stage_block("#e6d8ff", PINK); Z, H = -4.9, 4.9; NAVY = "#3a2a86"
    add(box(11, H, .2, (0, G + H / 2, Z - .1)), NAVY)
    for s in (1, -1):
        add(box(.2, H, 7, (s * 5.2, G + H / 2, Z + 3.4)), "#4a2f96")
    # a rainbow races along the wall
    x = np.linspace(-5.1, 5.1, 160); base = 1.40 + .95 * smooth(-3.2, -1.2, x) - .95 * smooth(1.2, 3.2, x)
    for k, c in enumerate(("#ff4f8a", "#ff8a3c", "#ffd23c", "#37d0b8", "#5a8cff")):
        lo = base - .135 * k; add((np.stack([np.r_[x, x], np.r_[lo - .125, lo], np.r_[0 * x, 0 * x] + Z + .012], 1), grid_tris(2, 160)), c, face=(0, 0, 1))
    sign("ROLLERAMA", 1.05, "#ff7ad0", (0, 2.98, Z + .12), back=INK)
    for s in (1, -1):
        neon(star2d(.27), YEL, (s * 2.75, 2.95, Z + .1), .020); neon(star2d(.16), "#7ef0ff", (s * 2.75, 2.95, Z + .1), .014)
    # a neon skate under the sign
    sk = np.array([[-.30, .52], [-.30, .10], [.34, .10], [.36, .22], [.10, .30], [.04, .52]]); neon(np.concatenate([np.linspace(sk[k], sk[(k + 1) % 6], 8)[:-1] for k in range(6)]) @ np.eye(2, 3), "#7ef0ff", (0, 1.62, Z + .1), .022)
    a = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    for dx in (-.18, .22):
        neon(np.stack([dx + .085 * np.cos(a), .085 * np.sin(a), 0 * a], 1), YEL, (0, 1.62, Z + .1), .018)
    for k in range(3):
        neon(np.array([[-.48 - .05 * k, .40 - .13 * k, 0], [-.75 - .08 * k, .40 - .13 * k, 0]]), PINK, (0, 1.62, Z + .1), .014, False)
    # row of arcade cabinets on the right
    COL = (PINK, TEAL, YEL, PUR)
    for k in range(4):
        q = local((1.75 + .82 * k, G, -3.95 + .26 * k), -.30 - .12 * k); c = COL[k]; side = [[-.36, 0], [.36, 0], [.36, .78], [.46, .86], [.40, .98], [.14, 1.08], [.02, 1.56], [.26, 1.66], [.26, 1.92], [-.36, 1.92]]
        for x in (-.33, .33):
            p, t = slab(side, .045); q((p[:, [2, 1, 0]] * [1, 1, 1] + [x, 0, 0], t), c)
        q(box(.62, .78, .04, (0, .39, .32)), shade(c, .55)); q(box(.62, 1.9, .04, (0, .95, -.33)), INK); q(box(.62, .05, .52, (0, 1.90, -.06)), INK)
        for y, z, h, cl, cc in ((1.32, .075, .46, "matte", INK),):
            q((np.array([[-.31, 1.08, .15], [.31, 1.08, .15], [.31, 1.57, .03], [-.31, 1.57, .03]]), np.array([[0, 1, 2], [0, 2, 3]])), INK, face=(0, 0, 1))
        s_ = lambda u, v, d=.012: np.array([u, 1.13 + .38 * v, .138 - .093 * v + d])
        g = rng.integers(0, 2, (7, 9)); g[:, 5:] = g[:, 3::-1]  # a little sprite, mirrored
        q((np.array([s_(-.26, 0, .005), s_(.26, 0, .005), s_(.26, 1, .005), s_(-.26, 1, .005)]), np.array([[0, 1, 2], [0, 2, 3]])), ("#3a5ad8", "#8a2f9c", "#1f6a8c", "#a83a6a")[k], "glow", face=(0, 0, 1))
        for i in range(7):
            for j in range(9):
                if g[i, j]:
                    u, v = -.18 + .045 * j, .14 + .115 * i; w = .021; q((np.array([s_(u - w, v - .05), s_(u + w, v - .05), s_(u + w, v + .05), s_(u - w, v + .05)]), np.array([[0, 1, 2], [0, 2, 3]])), ("#ffe45c", "#7ef0ff", "#ff9ad0", "#a8ff9a")[k], "glow", face=(0, 0, 1))
        q((np.array([[-.31, .87, .45], [.31, .87, .45], [.31, 1.07, .15], [-.31, 1.07, .15]]), np.array([[0, 1, 2], [0, 2, 3]])), shade(c, .8), face=(0, 1, .5))
        q(tb([[-.17, .95, .33], [-.17, 1.05, .36]], .012, 6), "#d9d6e6", "gold"); q(sphere((-.17, 1.07, .365), .034, 12, 8), "#ff4f5a")
        for j in range(4):
            q(sphere((.02 + .075 * j, .955 + .02 * (j % 2), .335 - .03 * (j % 2)), .025, 10, 6, (1, .5, 1)), ("#ffe45c", "#7ef0ff", "#ff9ad0", "#ffffff")[j], "glow")
        q(box(.60, .24, .02, (0, 1.79, .255)), ("#ffb0dc", "#a8f4ff", "#fff0a8", "#d8b8ff")[k], "glow"); at = np.array([1.75 + .82 * k, G, -3.95 + .26 * k]); yw = -.30 - .12 * k; sign(("STAR", "ZAP!", "GLAM", "POW!")[k], .29, INK, at + [np.sin(yw) * .28, 1.79, np.cos(yw) * .28], yw, "matte")
        for x in (-.12, .12):
            q(box(.13, .17, .02, (x, .45, .345), .004), INK); q(box(.03, .05, .02, (x, .47, .358)), "#ff6a5a", "glow")
    # milkshake bar on the left
    q = local((-2.95, G, -3.3), .50); W = 2.7
    q(box(W, .98, .5, (0, .49, -.1), .01), "#ff8fc4")
    for k in range(22):
        q(tb([[-W / 2 + W * (k + .5) / 22, .06, .155], [-W / 2 + W * (k + .5) / 22, .92, .155]], .035, 6), WHITE if k % 2 else "#ff8fc4")
    q(box(W + .16, .07, .70, (0, 1.01, -.05), .02), WHITE)
    for y in (.985, 1.02):
        q(tb([[-W / 2 - .08, y, .305], [W / 2 + .08, y, .305]], .012, 6), "#d9d6e6", "gold")
    q(tb([[-W / 2, .06, .20], [W / 2, .06, .20]], .018, 6), "#7ef0ff", "glow")
    for k in range(4):
        x = -1.0 + .67 * k; q(lathe([(0, 0), (.17, 0), (.17, .02), (.03, .05), (.028, .62), (.17, .64), (.19, .67), (.19, .73), (.16, .76), (0, .76)], 28), "#d9d6e6", "gold", off=(x, 0, .62)); q(lathe([(0, .66), (.185, .67), (.20, .71), (.17, .765), (0, .775)], 28), COL[k], off=(x, 0, .62))
    for k, c in enumerate(("#ffb0d0", "#fff0d0", "#b88a6a", "#a8e8c8")):
        x = -.95 + .62 * k; q(lathe([(0, 1.045), (.06, 1.045), (.02, 1.08), (.05, 1.14), (.075, 1.30), (0, 1.30)], 18), c, off=(x, 0, .06))
        for j in range(3):
            q(sphere((x, 1.315 + .035 * j, .06), .066 - .017 * j, 12, 8, (1, .7, 1)), WHITE)
        q(sphere((x, 1.435, .06), .022, 10, 7), "#ff2f5a"); q(tb([[x + .03, 1.25, .06], [x + .075, 1.48, .06]], .008, 6), PINK)
    q(box(W, 1.5, .08, (0, 1.75, -1.0)), "#6a3fb8")
    for y in (1.45, 1.95):
        q(box(W - .2, .04, .24, (0, y, -.86), .006), WHITE)
        for k in range(12):
            x = -W / 2 + .22 + (W - .44) * k / 11; h = .16 + .08 * ((k * 5 + int(y * 10)) % 3) / 2; q(lathe([(0, 0), (.045, 0), (.05, h * .6), (.018, h * .8), (.018, h), (0, h)], 12), ("#ff7fb0", "#7ef0e0", "#ffe08a", "#c8a0ff", "#ff9a6a")[k % 5], off=(x, y + .02, -.86))
    at = np.array([-2.95, G, -3.3]); yw = .5; sign("Shakes", .62, "#ffe45c", at + [np.sin(yw) * -.92, 2.42, np.cos(yw) * -.92], yw, back=PINK, font="chewy")
    # booth, skate rack and a rail round the rink
    q = local((3.55, G, -1.55), -1.0); q(soft((0, .28, 0), (.72, .28, .30), .2), PINK); q(soft((0, .74, -.24), (.74, .42, .10), .25), "#ff8fc4")
    for x in np.linspace(-.55, .55, 5):
        q(tb([[x, .50, -.13], [x, 1.10, -.13]], .024, 6), WHITE)
    q = local((-3.45, G, -1.45), 1.0); q(box(1.2, .06, .4, (0, .45, 0), .01), WHITE); q(box(1.2, .06, .4, (0, .06, 0), .01), WHITE); [q(box(.06, .95, .4, (x, .47, 0), .01), YEL) for x in (-.6, .6)]; q(box(1.2, .06, .4, (0, .92, 0), .01), WHITE)
    for y in (.09, .48):
        for k in range(4):
            c = COL[(k + int(y > .3)) % 4]
            o = np.array([-.42 + .28 * k, y, .0])
            q(soft((0, .10, .04), (.05, .035, .12), .4), c, off=o); q(lathe([(.048, .10), (.050, .26), (.040, .26)], 14), c, off=o + [0, 0, -.03]); q(box(.07, .02, .22, (0, .062, .03)), INK, off=o)
            for dz in (-.05, .11):
                for dx in (-.04, .04):
                    q(sphere((dx, .032, dz), .032, 10, 7, (.55, 1, 1)), YEL, off=o)
    for x in np.linspace(-4.6, 4.6, 24):  # chasing ceiling bulbs
        add(sphere((x, 3.52, Z + .25), .042, 9, 7), ("#ffe45c", "#ff7ad0", "#7ef0ff")[int(round((x + 4.6) / .4)) % 3], "glow")
    for k in range(26):  # painted planets and stars on the walls
        x, y = -4.9 + 9.8 * ((k * .618) % 1), .35 + .45 * ((k * .37) % 1); add(slab(star2d(.05 + .04 * (k % 3))[::2], .01), ("#ff7ad0", "#7ef0ff", "#ffe45c")[k % 3], at=(x, G + y, Z + .02))
    pts = [((0, 2.7, Z + .7), 44, (1, .45, .85), .3), ((-3.0, 2.3, -3.2), 34, (1, .82, .6), .3), ((-2.6, 1.7, -2.1), 18, (1, .7, .85), .3), ((2.7, 1.5, -2.9), 26, (.55, .85, 1), .3), ((0, 3.5, .8), 170, (1, .82, .98), .8), ((-3.6, 2.8, -.8), 36, (1, .5, .8), .4), ((3.6, 2.8, -.8), 36, (.5, .7, 1), .4)]
    return [("AREA", (0, 3.6, -2.0), 0, 50, (.8, .6, 1), 3)], pts


DAY = {"toward": (-.55, .6, .58), "shade": (.62, .66, .86), "light": (.62, .56, .42), "haze": (.80, .86, 1.0), "amount": .5, "below": 6.0}
DUSK = {"toward": (-.4, .7, .6), "shade": (.72, .56, .82), "light": (.5, .44, .42), "haze": (1.0, .72, .84), "amount": .5, "below": 3.0}
NIGHT = {"toward": (-.62, .38, .69), "shade": (.55, .42, .72), "light": (.9, .62, .60), "haze": (1.0, .50, .62), "amount": .55, "below": 2.6}
CITYDAY = {"toward": (-.5, .5, .7), "shade": (.72, .76, .92), "light": (.4, .36, .3), "haze": (.92, .95, 1.0), "amount": .6, "below": 4.0}
MIST = {"toward": (-.3, .7, .6), "shade": (.40, .52, .78), "light": (.55, .55, .55), "haze": (.42, .62, .86), "amount": .75, "below": 5.0}
ROOMS = {
    "garden": (garden, dict(floor="#9ac07a", world=((.62, .74, 1.0), 1.1), far=DAY)),
    "forest": (forest, dict(floor="#4a8a6a", world=((.26, .34, .62), .8), far=MIST)),
    "theatre": (theatre, dict(floor="#c08a64", world=((.42, .30, .52), .9))),
    "tower": (tower, dict(floor="#c89a90", world=((.56, .44, .80), .9), far=DUSK)),
    "mall": (mall, dict(floor="#ffd8ea", world=((.80, .74, .92), .9))),
    "rooftop": (rooftop, dict(floor="#b87a8a", world=((.46, .30, .56), .9), far=NIGHT)),
    "studio": (studio, dict(floor="#e8b890", world=((.74, .72, .84), .9), far=CITYDAY)),
    "arcade": (arcade, dict(floor="#7a4aa8", world=((.30, .18, .48), .9))),
}

if __name__ == "__main__":
    name = sys.argv[1]; fn, opts = ROOMS[name]
    main(name, *(int(x) for x in sys.argv[2:]), build={name: fn}, **opts)
