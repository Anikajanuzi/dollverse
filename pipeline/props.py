"""Things in the room that move and answer when touched. Everything is modelled here.
   python3 pipeline/props.py [enchanted|district]
Output: assets/sets/<world>-things.glb. Each thing is a node, each moving part a child node
with its own pivot, each material class (soft, shiny, gold, glow, glass) a mesh below that."""
import json
import os
import struct
import sys

import bpy
import numpy as np

from geom import grid_tris, merge, smooth, sphere, tube
from gltfio import normals
from sets import OUT, box, heart2d, inside_out, lathe, rgb, star2d

THINGS = {}
_part = None


def part(thing, name="base", pivot=(0, 0, 0)):
    """Following put() calls go into this part. Coordinates are the thing's own; pivot is where the part turns."""
    global _part
    _part = THINGS.setdefault(thing, {}).setdefault(name, {"pivot": np.array(pivot, float), "geo": {}})


def put(pt, col, cls="shiny", at=(0, 0, 0), flat=False):
    p, t = np.asarray(pt[0], float) + np.array(at, float), np.asarray(pt[1])
    c = np.tile(rgb(col), (len(p), 1)) if isinstance(col, str) else np.asarray(col)
    if flat:
        c, p, t = c[t].reshape(-1, 3), p[t].reshape(-1, 3), np.arange(len(t) * 3).reshape(-1, 3)
    _part["geo"].setdefault(cls, []).append((p, t, c))


def tb(c, r, sides=9, closed=False, **k):
    q = tube(np.asarray(c, float), r, sides, closed, **k)
    return q[0], q[1]


def soft(blobs, voxel=0.0065, rounds=5):
    """Melts overlapping blobs into one smooth, even skin."""
    P, T = merge(blobs)
    me = bpy.data.meshes.new("b"); me.from_pydata(P.tolist(), [], np.asarray(T).tolist()); me.validate()
    ob = bpy.data.objects.new("b", me); bpy.context.collection.objects.link(ob)
    a = ob.modifiers.new("r", "REMESH"); a.mode = "VOXEL"; a.voxel_size = voxel
    b = ob.modifiers.new("s", "SMOOTH"); b.factor, b.iterations = 0.5, rounds
    ob.modifiers.new("t", "TRIANGULATE")
    m = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    p, t = np.empty(len(m.vertices) * 3), np.empty(len(m.polygons) * 3, int)
    m.vertices.foreach_get("co", p); m.polygons.foreach_get("vertices", t)
    p, t = p.reshape(-1, 3), t.reshape(-1, 3)
    n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    if (n * (p[t].mean(1) - p.mean(0))).sum() < 0:
        t = t[:, ::-1]
    bpy.data.objects.remove(ob)
    return p, t


def limb(a, b, ra, rb, n=8):
    s = np.linspace(0, 1, n)[:, None]
    c = np.array(a) * (1 - s) + np.array(b) * s
    return merge([tb(c, ra + (rb - ra) * s[:, 0], 12), sphere(c[0], ra, 12, 8), sphere(c[-1], rb, 12, 8)])


def tint(p, base, *spots):
    """Vertex colours: a base coat with soft-edged patches (centre, radius, colour)."""
    c = np.tile(rgb(base), (len(p), 1))
    for o, r, col in spots:
        r = np.broadcast_to(r, 3)
        d = np.linalg.norm((p - np.array(o)) / r, axis=1)
        k = smooth(1.12, 0.88, d)[:, None]
        c = c * (1 - k) + rgb(col) * k
    return c


def fan(o, z=0.0):
    """Filled flat outline, both sides."""
    o = np.c_[np.asarray(o)[:, :2], np.full(len(o), z)]; k = np.arange(len(o))
    return np.r_[[o.mean(0)], o], np.stack([0 * k, k + 1, (k + 1) % len(o) + 1], 1)


def solid(o, depth):
    """Puffy extruded outline."""
    o = np.asarray(o)[:, :2]; c = o.mean(0); L = [(1.0, 0), (0.97, .35), (0.86, .75), (0.55, 1.0), (0.001, 1.08)]
    R = [np.c_[(o - c) * k + c, np.full(len(o), z * depth)] for k, z in L[::-1]] + [np.c_[(o - c) * k + c, np.full(len(o), -z * depth)] for k, z in L[1:]]
    p = np.stack(R, 1).reshape(-1, 3); t = grid_tris(len(o), len(R), True)
    n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    return p, t if (n * (p[t].mean(1) - p.mean(0))).sum() > 0 else t[:, ::-1]


def ringy(r, y, th, n=48, sides=8):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return tb(np.stack([np.sin(a) * r, 0 * a + y, np.cos(a) * r], 1), th, sides, True)


def pet_eyes(thing, x, y, z, r, iris):
    for s, nm in ((1, "eyeL"), (-1, "eyeR")):
        part(thing, nm, (s * x, y, z)); c = np.array([s * x, y, z])
        put(sphere(c, r, 18, 12, (1, 1.12, .75)), "#1a1018")
        put(sphere(c + [0, -.12 * r, .22 * r], r * .80, 18, 12, (1, 1.05, .72)), iris)
        put(sphere(c + [-.02 * r * s, -.02 * r, .42 * r], r * .56, 16, 10, (1, 1.12, .72)), "#0c080c")
        put(sphere(c + [-.30 * r, .42 * r, .66 * r], r * .25, 10, 7), "#ffffff", "glow")
        put(sphere(c + [.32 * r, -.40 * r, .62 * r], r * .12, 8, 6), "#ffffff", "glow")


# ---------------------------------------------------------------- Enchanted Kingdom
def kitten():
    T, FUR, LILAC, PINK = "kitten", "#fff4f0", "#c9a8e0", "#ff9dbd"
    part(T)
    body = [sphere((0, .105, -.015), .085, 20, 14, (1, 1.05, 1)), sphere((0, .160, .012), .062, 18, 12), sphere((0, .150, .045), .045, 16, 10)]
    for s in (1, -1):
        body += [sphere((s * .058, .055, -.012), .056, 16, 12, (.8, 1, 1.15)), limb((s * .032, .13, .040), (s * .030, .022, .070), .027, .020), sphere((s * .031, .016, .080), .024, 14, 10, (1, .75, 1.25)), sphere((s * .068, .015, .045), .024, 14, 10, (1, .75, 1.35))]
    p, t = soft(body); put((p, t), tint(p, FUR, ((.031, .010, .088), (.030, .018, .034), LILAC), ((-.031, .010, .088), (.030, .018, .034), LILAC)), "soft")
    put(ringy(.047, 0, .0075, 36), "#ff6fae", "shiny", at=(0, .196, .020)); put(sphere((0, .182, .074), .013, 14, 10), "#e8b64c", "gold")
    part(T, "tail", (0, .035, -.085))
    s = np.linspace(0, 1, 26)
    c = np.stack([.12 * np.sin(s * 2.6), .035 + .185 * s ** 1.25, -.085 - .075 * np.sin(s * 2.4)], 1)
    q = tb(c, .021 + .010 * np.sin(s * np.pi) - .010 * s ** 6, 14); e = sphere(c[-1], .021, 14, 10); q = soft([q, e, sphere(c[0], .021, 12, 8)], .0070, 3)
    put(q, tint(q[0], FUR, (c[-1], (.055, .055, .055), LILAC)), "soft")
    part(T, "head", (0, .205, .022))
    h = np.array([0, .268, .030])
    blobs = [sphere(h, .083, 24, 16, (1.12, .93, .96)), sphere(h + [0, -.028, .060], .034, 16, 10, (1.25, .85, 1)), sphere(h + [.045, -.026, .030], .046, 14, 10), sphere(h + [-.045, -.026, .030], .046, 14, 10)]
    for s_ in (1, -1):
        k = np.linspace(0, 1, 8); ax = np.array([s_ * .058, .052, -.006]); tip = np.array([s_ * .092, .128, -.004])
        blobs.append(tb(h + ax * (1 - k)[:, None] + tip * k[:, None], .034 * (1 - k) ** .7 + .005, 14, flat=.62))
    p, t = soft(blobs, .0060, 4)
    put((p, t), tint(p, FUR, (h + [.092, .125, 0], (.030, .042, .04), LILAC), (h + [-.092, .125, 0], (.030, .042, .04), LILAC), (h + [.062, -.022, .066], (.018, .011, .04), "#ffc6d4"), (h + [-.062, -.022, .066], (.018, .011, .04), "#ffc6d4")), "soft")
    for s_ in (1, -1):
        o = np.array([[-.013, 0], [.013, 0], [.010, .022], [.002, .044], [-.009, .022]]); o[:, 0] += s_ * .010 * o[:, 1] / .044 * 1.4
        put(solid(o, .005), PINK, "soft", at=h + [s_ * .074, .062, .012])
        for k, dy in enumerate((.0, -.010)):
            put(tb([h + [s_ * .040, -.024 + dy, .082], h + [s_ * .080, -.018 + dy * 1.8, .076], h + [s_ * .118, -.022 + dy * 2.6, .058]], np.array([.0014, .0011, .0004]), 5), "#ffffff")
    put(sphere(h + [0, -.013, .098], .0088, 14, 9, (1.35, .85, .8)), "#ff7fa6")
    for s_ in (1, -1):
        a = np.linspace(0, np.pi, 9); put(tb(np.stack([s_ * .0095 - .0095 * np.cos(a), -.0305 - .0065 * np.sin(a), .0945 - .0030 * np.sin(a) * 0 + 0 * a], 1) + h, .0017, 6), "#a8506a")
    cr = h + [0, .088, .004]  # a tiny crown
    a = np.linspace(0, 2 * np.pi, 41)[:-1]; put(tb(np.stack([np.sin(a) * .030, 0 * a - .004, np.cos(a) * .027], 1) + cr, .0036, 7, True), "#e8b64c", "gold")
    for k in range(7):
        b = k * 2 * np.pi / 7; q = cr + [np.sin(b) * .030, 0, np.cos(b) * .027]
        put(tb([q, q + [np.sin(b) * .003, .012, np.cos(b) * .003], q + [np.sin(b) * .006, .021, np.cos(b) * .006]], np.array([.0036, .0024, .0008]), 6), "#e8b64c", "gold"); put(sphere(q + [np.sin(b) * .006, .023, np.cos(b) * .006], .0034, 8, 6), ["#ff8fc4", "#a9d8ff"][k % 2])
    pet_eyes(T, .039, .274, .101, .0200, "#7fc4ff")


def music_box():
    T, W, P = "musicbox", "#fff2f8", "#f29cc4"
    part(T)
    put(lathe([(0, 0), (.19, 0), (.19, .03), (.15, .05), (.16, .08), (.10, .13), (.055, .22), (.048, .40), (.055, .52), (.09, .60), (.17, .65), (.19, .66), (.19, .69), (0, .69)], 40, 12, .10, .22, .53), W)
    for r, y in ((.192, .015), (.162, .08), (.060, .22), (.060, .525), (.194, .675)):
        put(ringy(r, y, .008), "#e8b64c", "gold")
    put(lathe([(0, .69), (.150, .69), (.158, .705), (.150, .72), (.140, .73), (.140, .815), (.150, .825), (.156, .84), (.150, .85), (.115, .852), (0, .852)], 48), P)
    for y in (.722, .848):
        put(ringy(.150, y, .006), "#e8b64c", "gold")
    for k in range(10):
        a = k * 2 * np.pi / 10; q = solid(heart2d(.020), .006); c, s = np.cos(a), np.sin(a); p = q[0]
        put((np.stack([p[:, 0] * c + (p[:, 2] + .141) * s, p[:, 1] + .772, -p[:, 0] * s + (p[:, 2] + .141) * c], 1), q[1]), "#e8b64c", "gold")
    put(lathe([(0, .853), (.112, .853), (.112, .856), (0, .857)], 40), "#dfeaff", "glass")
    # a scalloped shell stands behind the dancer
    for k in range(9):
        b = np.radians(-72 + 18 * k); s = np.linspace(0, 1, 10); L = .30 - .05 * abs(np.sin(b)) ** 2
        put(tb(np.stack([np.sin(b) * L * s * .72, .86 + np.cos(b) * L * s, -.118 - .02 * np.sin(s * np.pi)], 1), .007 + .024 * s ** .8 * np.sqrt(np.clip(1.06 - s ** 6, 0, 1)), 10, flat=.5, up=np.tile([0, 0, 1.], (10, 1))), "#ffe0ee" if k % 2 else "#ffc6de")
        put(sphere((np.sin(b) * L * .745, .86 + np.cos(b) * L * 1.035, -.118), .009, 10, 7), "#fffaf4")
    put(sphere((0, .885, -.095), .020, 14, 10), "#fffaf4")
    part(T, "key", (.17, .77, 0))
    put(tb([[.135, .77, 0], [.185, .77, 0]], .007, 8), "#e8b64c", "gold")
    for s in (1, -1):
        a = np.linspace(0, 2 * np.pi, 18, endpoint=False); put(tb(np.stack([0 * a + .192, .77 + s * .020 + .015 * np.cos(a), .012 * np.sin(a)], 1), .0052, 7, True), "#e8b64c", "gold")
    part(T, "dancer", (0, .857, 0))
    y = .857; SK, HR, TU = "#f6cfb4", "#6a3a24", "#ffb3d4"
    put(limb((0, y + .008, 0), (0, y + .118, 0), .0046, .0085), "#ffd9e8"); put(sphere((0, y + .010, .003), .007, 8, 6, (1, 1.3, 1.2)), "#ff8fc0")
    put(limb((0, y + .118, 0), (.022, y + .085, -.020), .0085, .006), "#ffd9e8"); put(limb((.022, y + .085, -.020), (.004, y + .070, .002), .006, .004), "#ffd9e8")
    for j, (r, yy, col) in enumerate(((.066, .118, "#ffe3ef"), (.060, .123, TU), (.050, .128, "#ffe3ef"))):
        a = np.linspace(0, 2 * np.pi, 72, endpoint=False); v = np.linspace(0, 1, 7); R = .012 + (r - .012) * v
        p = np.stack([np.sin(a)[:, None] * R, y + yy + .010 * (1 - v) + (.0050 * np.sin(a * 12 + j)[:, None]) * v ** 2, np.cos(a)[:, None] * R], -1).reshape(-1, 3)
        g = grid_tris(72, 7, True); put((np.r_[p, p - [0, .0012, 0]], np.r_[g, g[:, ::-1] + len(p)]), col, "soft")
    put(lathe([(.012, y + .125), (.0105, y + .142), (.015, y + .166), (.013, y + .176), (0, y + .178)], 16), "#ff7fb6")
    put(tb([[0, y + .172, 0], [0, y + .196, 0]], .0045, 8), SK); hd = np.array([0, y + .211, .001])
    put(sphere(hd, .0175, 18, 12, (.92, 1.08, .98)), SK); put(sphere(hd + [0, .004, -.0035], .0180, 16, 11, (.97, 1.05, .95)), HR); put(sphere(hd + [0, .022, -.006], .0095, 12, 8), HR); put(ringy(.0075, 0, .0022, 20, 6), "#e8b64c", "gold", at=hd + [0, .0175, -.005])
    for s in (1, -1):
        put(sphere(hd + [s * .0062, .000, .0160], .0021, 8, 6), "#2a1a1a"); q = np.linspace(0, 1, 14)
        put(tb(np.stack([s * (.012 + .044 * np.sin(q * np.pi * .80)), y + .168 + .092 * q ** 1.15, .006 + 0 * q], 1), .0046 - .0018 * q, 8), SK)
    put(tb([hd + [-.004, -.008, .0165], hd + [0, -.0095, .0168], hd + [.004, -.008, .0165]], .0010, 5), "#d8486a")


def harp():
    T = "harp"; part(T)
    from scipy.interpolate import CubicSpline
    curve = lambda P, n: CubicSpline(np.linspace(0, 1, len(P)), np.array(P, float))(np.linspace(0, 1, n))
    put(lathe([(0, 0), (.20, 0), (.20, .035), (.17, .05), (.16, .085), (.12, .10), (0, .10)], 40), "#fff2f8"); put(ringy(.202, .018, .009), "#e8b64c", "gold"); put(ringy(.162, .085, .007), "#e8b64c", "gold")
    col = curve([(-.30, .11, 0), (-.335, .45, 0), (-.335, .90, 0), (-.325, 1.32, 0)], 40)
    foot = curve([(.08, .09, 0), (-.08, .115, 0), (-.22, .11, 0), (-.30, .12, 0)], 14)
    put(tb(foot, .036, 12), "#e8b64c", "gold"); put(tb(col, .026 + .005 * np.cos(np.linspace(0, 40, 40)) ** 8, 14), "#e8b64c", "gold")
    neck = curve([(-.325, 1.32, 0), (-.27, 1.43, 0), (-.13, 1.37, 0), (.02, 1.24, 0), (.17, 1.23, 0), (.30, 1.18, 0)], 50); put(tb(neck, .030, 12, flat=.75), "#e8b64c", "gold")
    snd = curve([(.02, .09, 0), (.12, .45, 0), (.22, .82, 0), (.31, 1.19, 0)], 40); put(tb(snd, np.linspace(.092, .040, 40), 18, flat=.8), "#ffe3f0"); put(tb(snd + [-.0, 0, 0] + np.linspace(.090, .040, 40)[:, None] * np.array([-.93, .28, 0]), .009, 8), "#e8b64c", "gold")
    a = np.linspace(0, 1, 30); sc = np.stack([-.325 - .055 * np.sin(a * 5.2) * (1 - a * .6), 1.36 + .075 * a + .045 * np.cos(a * 5.2), 0 * a], 1); put(tb(sc, .020 * (1 - .6 * a), 10), "#e8b64c", "gold")
    from sets import rng
    for i in range(16):  # roses winding up the pillar
        s = i / 15; q = col[int(4 + s * 33)] + np.array([np.sin(i * 1.9) * .034, 0, np.cos(i * 1.9) * .034]); c = ["#ff9cc4", "#fff0f5", "#e8609a"][i % 3]; r = .024 + .010 * ((i * 7) % 5) / 4
        put(sphere(q, r * .55, 10, 7), c)
        for k in range(5):
            b = k * 1.2566 + i; put(sphere(q + np.array([np.cos(b) * r * .55, np.sin(b) * r * .55, 0]) + [0, 0, .2 * r * np.cos(i * 1.9)], r * .52, 10, 7, (1, 1, .75)), c)
        put(sphere(q + [np.sin(i) * r * 1.3, -r, 0], r * .55, 8, 6, (1.4, .5, .8)), "#6fae72")
    for k in range(13):  # strings
        u = .10 + .80 * k / 12; lo, hi = snd[int(3 + (1 - u) * 0 + u * 34)], None
        lo = snd[int(2 + 33 * u)] + np.array([-.075, .02, 0]) * (1 - .4 * u); j = np.argmin(np.abs(neck[:, 0] - (lo[0] - .20 * (1 - u) - .02))); hi = neck[j]
        part(T, f"s{k}", tuple((lo + hi) / 2)); put(tb([lo, (lo + hi) / 2, hi], .0028, 6), ["#fff6e0", "#ffb3d4", "#fff6e0", "#b8d4ff"][k % 4], "glow")


def butterflies():
    pal = [("#ff8fc4", "#fff0b8"), ("#8fb8ff", "#f0e0ff"), ("#c79bff", "#ffd0ea"), ("#ffd36b", "#fff6d8"), ("#7fe0d0", "#e0fff4"), ("#ff9f8a", "#ffe6c8")]
    for i, (c1, c2) in enumerate(pal):
        T = f"butterfly{i}"; part(T); put(tb([[0, 0, .022], [0, .002, .008], [0, 0, -.026]], np.array([.0035, .0045, .0018]), 7), "#4a2f4a"); put(sphere((0, .002, .025), .0048, 8, 6), "#4a2f4a")
        for s in (1, -1):
            put(tb([[s * .001, .004, .027], [s * .010, .012, .044], [s * .015, .013, .049]], .0008, 5), "#4a2f4a")
            part(T, "wingL" if s > 0 else "wingR", (0, .002, 0))
            for cx, cz, L, W, ang in ((.004, .008, .066, .030, .52), (.004, -.006, .044, .024, -.62)):
                a = np.linspace(0, 1, 26); w = W * np.sin(np.pi * a ** .70) ** .8 * (1 + .05 * np.sin(a * 26)); o = np.r_[np.c_[a * L, w], np.c_[a * L, -w * .85][::-1][1:-1]]
                x, z = cx + o[:, 0] * np.cos(ang) - o[:, 1] * np.sin(ang), cz + o[:, 0] * np.sin(ang) + o[:, 1] * np.cos(ang)
                R = np.array([.0, .45, .78, .80, 1.0]); m = np.array([cx + L * .45 * np.cos(ang), cz + L * .45 * np.sin(ang)])
                P = np.concatenate([np.stack([s * (m[0] + (x - m[0]) * k), 0 * x + .0004, m[1] + (z - m[1]) * k], 1) for k in R]); n = len(x); g = []
                for j in range(4):
                    k = np.arange(n); kk = (k + 1) % n; g += [np.stack([j * n + k, j * n + kk, (j + 1) * n + kk], 1), np.stack([j * n + k, (j + 1) * n + kk, (j + 1) * n + k], 1)]
                C = np.concatenate([np.tile(rgb(q), (n, 1)) for q in (c2, c1, c1, "#5a3a6a", "#5a3a6a")]); put((P, np.concatenate(g)), C, "wing")


# ---------------------------------------------------------------- Fashion District
def puppy():
    T, FUR, CREAM, EAR = "puppy", "#e0a468", "#fff0dc", "#a8683c"
    part(T)
    body = [sphere((0, .110, -.020), .088, 20, 14, (1, 1.05, 1.05)), sphere((0, .165, .015), .068, 18, 12), sphere((0, .150, .050), .048, 16, 10)]
    for s in (1, -1):
        body += [sphere((s * .064, .058, -.015), .060, 16, 12, (.8, 1, 1.15)), limb((s * .036, .14, .045), (s * .036, .024, .078), .031, .025), sphere((s * .037, .018, .090), .029, 14, 10, (1, .75, 1.25)), sphere((s * .078, .017, .050), .029, 14, 10, (1, .75, 1.35))]
    p, t = soft(body); put((p, t), tint(p, FUR, ((0, .135, .095), (.045, .070, .05), CREAM), *[((s * x, .008, z), (.036, .024, .044), CREAM) for s in (1, -1) for x, z in ((.037, .096), (.078, .058))]), "soft")
    put(ringy(.053, 0, .010, 36), "#ff4fa3", at=(0, .205, .024))
    for k in range(9):
        a = k * 2 * np.pi / 9; put(sphere((np.sin(a) * .061, .205, .024 + np.cos(a) * .061), .0045, 8, 6), "#fff6e0", "gold")
    put(solid(star2d(.024), .005), "#e8b64c", "gold", at=(0, .176, .090))
    part(T, "tail", (0, .10, -.10)); s = np.linspace(0, 1, 16); c = np.stack([0 * s, .10 + .10 * s, -.10 - .065 * np.sin(s * 2.2)], 1)
    q = soft([tb(c, .020 - .006 * s, 12), sphere(c[0], .020, 12, 8), sphere(c[-1], .015, 12, 8)], .0070, 3); put(q, tint(q[0], FUR, (c[-1], (.04, .04, .04), CREAM)), "soft")
    part(T, "head", (0, .215, .026)); h = np.array([0, .285, .034])
    blobs = [sphere(h, .088, 24, 16, (1.06, .98, .98)), sphere(h + [0, -.030, .072], .042, 18, 12, (1.15, .85, 1.1)), sphere(h + [.040, -.034, .038], .045, 14, 10), sphere(h + [-.040, -.034, .038], .045, 14, 10)]
    p, t = soft(blobs, .0060, 4); put((p, t), tint(p, FUR, (h + [0, -.038, .085], (.058, .046, .07), CREAM), (h + [0, .050, .070], (.013, .060, .05), CREAM), (h + [.042, .020, .072], (.034, .036, .04), EAR)), "soft")
    put(sphere(h + [0, -.012, .119], .0135, 16, 10, (1.3, .9, .8)), "#2a1a1c")
    for s_ in (1, -1):
        a = np.linspace(0, np.pi, 9); put(tb(np.stack([s_ * .014 - .014 * np.cos(a), -.041 - .009 * np.sin(a), .1165 - .006 * np.sin(a)], 1) + h, .0021, 6), "#7a4030")
    put(solid(np.c_[.013 * np.sin(np.linspace(0, 2 * np.pi, 20)[:-1]), .019 * np.cos(np.linspace(0, 2 * np.pi, 20)[:-1])], .004), "#ff7f9c", at=h + [0, -.064, .104])
    pet_eyes(T, .037, .296, .112, .0185, "#8a4a24")
    for s_, nm in ((1, "earL"), (-1, "earR")):
        r0 = h + [s_ * .070, .060, -.004]; part(T, nm, tuple(r0)); k = np.linspace(0, 1, 14)
        c = np.stack([r0[0] + s_ * (.040 * np.sin(k * 2.0)), r0[1] - .120 * k ** 1.3 + .016 * np.sin(k * np.pi), r0[2] + .022 * np.sin(k * 2)], 1)
        q = tb(c, .018 + .024 * np.sin(np.clip(k * .86 + .06, 0, 1) * np.pi) ** .8, 14, flat=.42, up=np.tile([s_ * 1., .25, 0], (14, 1))); q = soft([q, sphere(c[0], .017, 12, 8), sphere(c[-1], .017, 12, 8, (.6, 1, 1.1))], .0065, 3); put(q, EAR, "soft")


def boombox():
    from garments import rbox
    T, PK, TQ, W = "boombox", "#ff5fa8", "#36d0d6", "#fff6fb"; part(T)
    put(lathe([(0, 0), (.20, 0), (.20, .03), (.05, .05), (.035, .10), (.035, .34), (.06, .37), (.21, .385), (.225, .41), (.225, .45), (.20, .475), (0, .48)], 40), W); put(ringy(.227, .43, .012), PK); put(ringy(.202, .015, .008), "#d9d6e6", "gold")
    Y = .48 + .135; P = rbox(np.array([0, Y, 0]), (.255, .130, .075), exp=.22); put(inside_out(P), PK)
    F = rbox(np.array([0, Y, .070]), (.238, .112, .010), exp=.2); put(inside_out(F), W)
    for s in (1, -1):
        c = np.array([s * .150, Y - .012, .082]); a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
        put(tb(np.stack([np.cos(a) * .073, np.sin(a) * .073, 0 * a], 1) + c, .009, 9, True), "#d9d6e6", "gold"); put(sphere(c - [0, 0, .004], .070, 24, 10, (1, 1, .12)), "#2a2436")
        part(T, "coneL" if s > 0 else "coneR", tuple(c)); put(sphere(c + [0, 0, .004], .052, 24, 10, (1, 1, .22)), TQ); put(sphere(c + [0, 0, .012], .022, 16, 10, (1, 1, .55)), "#ffe45c"); part(T)
    put(inside_out(rbox(np.array([0, Y - .035, .082]), (.062, .034, .006), exp=.25)), "#2a2436")
    for s in (1, -1):
        put(tb([[s * .025 + .013 * np.cos(q), Y - .035 + .013 * np.sin(q), .089] for q in np.linspace(0, 2 * np.pi, 16)[:-1]], .003, 6, True), "#fff6fb")
    for k in range(5):
        put(inside_out(rbox(np.array([-.052 + .026 * k, Y + .136, .02]), (.010, .010, .012), exp=.3)), ["#ffe45c", TQ, W, TQ, "#ff8a4c"][k])
    for s in (1, -1):
        put(sphere((s * .205, Y + .085, .083), .013, 14, 9, (1, 1, .8)), "#ffe45c")
    put(tb([[-.20, Y + .11, 0], [-.195, Y + .20, 0], [-.17, Y + .225, 0], [0, Y + .23, 0], [.17, Y + .225, 0], [.195, Y + .20, 0], [.20, Y + .11, 0]], .012, 10), "#d9d6e6", "gold"); put(tb([[.20, Y + .12, -.04], [.26, Y + .34, -.07]], .003, 6), "#d9d6e6", "gold"); put(sphere((.26, Y + .345, -.07), .008, 10, 7), PK)
    for k in range(7):
        part(T, f"bar{k}", (-.054 + .018 * k, Y + .026, .084)); put(box(.012, .050, .004, (-.054 + .018 * k, Y + .051, .084)), ["#7ef0ff", "#8be0ff", "#c08bff", "#ff7ad0", "#ff9ad0", "#ffc070", "#ffe45c"][k], "glow")


def gumballs():
    T, RD = "gumball", "#ff3f86"; part(T)
    put(lathe([(0, 0), (.17, 0), (.175, .02), (.16, .04), (.06, .06), (.032, .10), (.030, .44), (.05, .47), (.12, .49), (.13, .50), (.13, .52), (.115, .54), (.135, .72), (.150, .74), (.150, .76), (.10, .775), (0, .775)], 44), RD)
    for r, y in ((.176, .02), (.132, .51), (.152, .75)):
        put(ringy(r, y, .008), "#d9d6e6", "gold")
    put(lathe([(0, 1.075), (.08, 1.072), (.095, 1.085), (.085, 1.11), (.03, 1.125), (.012, 1.14), (.02, 1.155), (0, 1.17)], 32), RD); put(ringy(.094, 1.085, .007), "#d9d6e6", "gold")
    c0 = np.array([0, .915, 0]); R = .172; rng = np.random.default_rng(4); balls = []
    for _ in range(6000):
        q = rng.uniform(-1, 1, 3) * (R - .026)
        if np.linalg.norm(q) < R - .026 and q[1] < .035 and all(np.linalg.norm(q - b) > .040 for b in balls):
            balls.append(q)
    PAL = ["#ff5fa8", "#ffe45c", "#36d0d6", "#8d5be0", "#ff8a4c", "#8be08a", "#ffffff"]
    for i, b in enumerate(balls):
        put(sphere(c0 + b, .0215, 12, 8), PAL[i % 7])
    part(T, "globe"); put(sphere(c0, R, 36, 22), "#ffffff", "glass"); part(T)
    put(solid(np.c_[.034 * np.cos(np.linspace(0, 6.283, 25)[:-1]), .026 * np.sin(np.linspace(0, 6.283, 25)[:-1])], .006), "#2a2436", at=(0, .580, .120)); put(sphere((0, .560, .135), .030, 14, 8, (1, .22, .9)), "#d9d6e6", "gold")
    part(T, "knob", (0, .665, .135)); put((lambda q: (q[0][:, [0, 2, 1]] * [1, 1, 1], q[1][:, ::-1]))(lathe([(0, 0), (.026, 0), (.026, .012), (0, .014)], 24)), "#d9d6e6", "gold", at=(0, .665, .124)); put(box(.044, .011, .014, (0, .665, .142), .003), "#d9d6e6", "gold")
    part(T, "ball", (0, .588, .140)); put(sphere((0, .588, .140), .0215, 18, 12), "#ffe45c")


def discoball():
    T = "disco"; part(T); put(tb([[0, .17, 0], [0, 2.2, 0]], .0060, 4), "#d9d6e6", "gold"); put(lathe([(0, .19), (.03, .185), (.036, .165), (.03, .155), (0, .155)], 20), "#d9d6e6", "gold")
    part(T, "ball"); n, m, r = 30, 15, .17
    for j in range(m):
        b0, b1 = np.pi * j / m + .012, np.pi * (j + 1) / m - .012; k_ = max(4, int(n * np.sin((b0 + b1) / 2)))
        for i in range(k_):
            a0, a1 = 2 * np.pi * i / k_, 2 * np.pi * (i + 1) / k_; g = .03 * (a1 - a0) + .004; a0, a1 = a0 + g, a1 - g
            q = np.array([[np.sin(b) * np.sin(a), np.cos(b), np.sin(b) * np.cos(a)] for a, b in ((a0, b0), (a0, b1), (a1, b1), (a1, b0))]) * r
            put((q, np.array([[0, 1, 2], [0, 2, 3]])), ["#ffffff", "#ffe0f2", "#e0f0ff", "#f0e0ff"][(i * 7 + j * 3) % 4], "mirror", flat=True)
    put(sphere((0, 0, 0), r * .975, 24, 14), "#5a4a78")


def lava():
    T, PU = "lava", "#8d5be0"; part(T)
    put(lathe([(0, 0), (.085, 0), (.085, .02), (.050, .11), (.062, .16), (0, .16)], 32), "#d9d6e6", "gold"); put(lathe([(0, .50), (.036, .50), (.030, .57), (0, .58)], 28), "#d9d6e6", "gold")
    part(T, "glass"); put(lathe([(.060, .16), (.072, .22), (.070, .28), (.036, .50)], 32), "#ffd0f0", "glass")
    put(sphere((0, 0, 0), .001, 4, 3), "#ffffff", "glass")
    for k in range(5):
        part(T, f"blob{k}", (0, .2 + .05 * k, 0)); put(sphere((0, .2 + .05 * k, 0), .020 + .006 * (k % 3), 16, 12), ["#ff5fc8", "#ff8ad8"][k % 2], "glow")


WORLDS = {"enchanted": (kitten, music_box, harp, butterflies), "district": (puppy, boombox, gumballs, discoball, lava)}


def export(which):
    buf, views, acc, meshes, nodes, mats = bytearray(), [], [], [], [], []

    def add(a, ctype, kind, target, norm=False, mm=False):
        while len(buf) % 4:
            buf.append(0)
        views.append({"buffer": 0, "byteOffset": len(buf), "byteLength": a.nbytes, "target": target, **({"byteStride": a.nbytes // len(a)} if target == 34962 else {})})
        buf.extend(a.tobytes())
        acc.append({"bufferView": len(views) - 1, "componentType": ctype, "count": len(a), "type": kind, **({"normalized": True} if norm else {}), **({"min": a.min(0).tolist(), "max": a.max(0).tolist()} if mm else {})})
        return len(acc) - 1
    roots, tris = [], {}
    for thing, parts in THINGS.items():
        kids = []; tris[thing] = 0
        for name, q in parts.items():
            sub = []
            for cls, geo in q["geo"].items():
                P, T, C, o = [], [], [], 0
                for p, t, c in geo:
                    P.append(p); T.append(np.asarray(t) + o); C.append(c); o += len(p)
                P, T, C = np.concatenate(P) - q["pivot"], np.concatenate(T), np.concatenate(C)
                T = T[np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) > 1e-12]
                n = normals(P, T); tris[thing] += len(T)
                if cls not in mats:
                    mats.append(cls)
                at = {"POSITION": add(P.astype("<f4"), 5126, "VEC3", 34962, mm=True), "NORMAL": add(np.c_[np.round(n * 127), np.zeros(len(P))].astype(np.int8), 5120, "VEC4", 34962, True), "COLOR_0": add(np.c_[np.round(np.clip(C, 0, 1) * 65535), np.full(len(P), 65535)].astype(np.uint16), 5123, "VEC4", 34962, True)}
                acc[at["NORMAL"]]["type"] = "VEC3"; small = len(P) < 65536
                meshes.append({"name": cls, "primitives": [{"attributes": at, "indices": add(T.reshape(-1, 1).astype("<u2" if small else "<u4"), 5123 if small else 5125, "SCALAR", 34963), "material": mats.index(cls)}]})
                nodes.append({"name": f"{thing}_{name}_{cls}", "mesh": len(meshes) - 1}); sub.append(len(nodes) - 1)
            nodes.append({"name": f"{thing}_{name}", "translation": q["pivot"].tolist(), "children": sub, "extras": {"part": name}}); kids.append(len(nodes) - 1)
        nodes.append({"name": thing, "children": kids, "extras": {"thing": thing}}); roots.append(len(nodes) - 1)
    j = {"asset": {"version": "2.0", "generator": "dollverse things"}, "extensionsUsed": ["KHR_mesh_quantization"], "extensionsRequired": ["KHR_mesh_quantization"], "scene": 0, "scenes": [{"nodes": roots}], "nodes": nodes, "meshes": meshes,
         "materials": [{"name": n} for n in mats], "accessors": acc, "bufferViews": views, "buffers": [{"byteLength": len(buf)}]}
    js = json.dumps(j).encode(); js += b" " * (-len(js) % 4); buf.extend(b"\0" * (-len(buf) % 4))
    with open(f"{OUT}/{which}-things.glb", "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(buf)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(buf), b"BIN\0") + bytes(buf))
    print(which, tris, os.path.getsize(f"{OUT}/{which}-things.glb"))


if __name__ == "__main__":
    for w in sys.argv[1:] or WORLDS:
        THINGS.clear()
        for f in WORLDS[w]:
            f()
        export(w)
