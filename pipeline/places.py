"""Eight more rooms, built with the toolkit in rooms.py.
   python3 pipeline/places.py <room> [samples]      rooms: see PLACES at the end
Output: assets/sets/<room>.glb, baked like the others."""
import sys

import numpy as np

import glamour_rooms as gr
import rooms
from rooms import (G, GOLD, INK, PINK, PUR, TEAL, WHITE, YEL, add, balustrade, blend, bloom, box, bush, dais, disc, drape, far_box, heart2d, lathe, leaves, lights_on,
                   local, main, neon, plant, rgb, ring, shade, sign, slab, soft, sphere, star2d, swag, tb, words)
from sets import arch_wall
from shapes import grid_tris
import sets

rng = np.random.default_rng(23)
RAINBOW = ("#ff7fb0", "#ffb45c", "#ffe07a", "#8fd98a", "#6fc8f0", "#a48af0")


# ---------------------------------------------------------------- shared pieces
def books(q, x0, x1, y, z, hmin=.22, hmax=.33, cols=RAINBOW, d=.2, seed=0):
    r = np.random.default_rng(abs(seed) * 2 + (seed < 0)); x = x0
    while x < x1 - .07:
        if r.random() < .07:
            x += r.uniform(.05, .12); continue
        w, h = r.uniform(.035, .07), r.uniform(hmin, hmax); c = shade(cols[r.integers(len(cols))], r.uniform(.8, 1.1))
        q(box(w, h, d, (x + w / 2, y + h / 2, z), 0, False), c)
        for f in (.2, .8):
            q(box(w + .002, .010, .004, (x + w / 2, y + h * f, z + d / 2)), GOLD, "gold")
        x += w + .004


def openbook(at, yaw, s=1.0, col="#a05ad0", tilt=0.0):
    q = local(at, yaw); u, v = np.meshgrid(np.linspace(-1, 1, 21), np.linspace(-.5, .5, 5), indexing="ij")
    for dy, c, k in ((0, col, 1.04), (.018, "#fff6e4", 1.0)):
        y = dy + .10 * np.abs(u) ** .5 * (1 - .55 * np.abs(u)) + tilt * v
        q((np.stack([u * .24 * k, y, v * .34 * k], -1).reshape(-1, 3) * s, grid_tris(21, 5)), c, face=(0, 1, .4))


def candle(at, h=.16, r=.022, col="#fff4e2"):
    q = local(at); q(lathe([(0, 0), (r, 0), (r, h), (r * .7, h - .006), (0, h - .01)], 12), col); q(lathe([(0, h), (.012, h + .015), (.008, h + .04), (0, h + .07)], 8), "#ffd078", "glow")


def snow(w, d, at, yaw=0.0, h=.06, tilt=0.0):
    add(soft((0, 0, 0), (w / 2, h, d / 2), .3), "#f8fbff", at=at, yaw=yaw, tilt=tilt)


def frame(q, w, h, at, col=GOLD, r=.03, cls="gold"):
    x, y = w / 2, h / 2; q(tb([[-x, -y, 0], [x, -y, 0], [x, y, 0], [-x, y, 0]], r, 6, True), col, cls, off=at)


# ---------------------------------------------------------------- Enchanted Kingdom: the underwater palace
def scallop(R, ribs=13, open_=1.32, dish=.34, n=150, m=26):
    """A standing scallop shell, hinge at the bottom, hollow side facing +z."""
    a, t = np.meshgrid(np.linspace(-open_, open_, n), np.linspace(.04, 1, m), indexing="ij"); w = np.cos(a / open_ * np.pi * ribs)
    r = R * t * (1 + .035 * w * t) * (1 - .10 * np.abs(a / open_) ** 3); z = dish * R * (np.abs(t * 1.05 - .15) ** 2.2) + .045 * R * w * t
    return (np.stack([np.sin(a) * r, np.cos(a) * r + .02, z], -1).reshape(-1, 3), grid_tris(n, m)), t.ravel(), w.ravel()


def shell(at, R, c0, c1, yaw=0.0, lean=0.0, rim=True):
    (p, tr), t, w = scallop(R); k = np.clip(t * 1.1 - .1 + .12 * w, 0, 1); c, s = np.cos(lean), np.sin(lean)
    turn = lambda q: np.stack([q[:, 0], q[:, 1] * c - q[:, 2] * s, q[:, 1] * s + q[:, 2] * c], 1)
    add((turn(p), tr), blend(c0, c1, k), at=at, yaw=yaw, face=(0, 0, 1)); add((turn(p - [0, 0, .03 * R]), tr), shade(c0, .9), at=at, yaw=yaw, face=(0, 0, -1))
    if rim:
        add(tb(turn(p.reshape(150, 26, 3)[:, -1]), .022 * R + .004, 7), GOLD, "gold", at=at, yaw=yaw)
        for k in range(0, 14):
            i = int(149 * k / 13); add(sphere(turn(p.reshape(150, 26, 3)[i:i + 1, -1])[0], .045 * R, 12, 8), "#fff6fb", at=at, yaw=yaw)


def coral(at, h, col, seed=0, spread=.5, r=.045):
    g = np.random.default_rng(seed); at = np.array(at, float)

    def grow(p, d, L, r, k):
        q = p + d * L; m = (p + q) / 2 + g.normal(0, .06, 3) * L; add(tb([p, m, q], np.array([r, r * .85, r * .72]), 7), blend(shade(col, .8), shade(col, 1.18), np.repeat([(3 - k) / 4, (3.5 - k) / 4, (4 - k) / 4], 7)) if False else shade(col, .82 + .11 * (3 - k)))
        if k == 0:
            add(sphere(q, r * .95, 8, 6), shade(col, 1.3)); return
        for s in range(3 if k > 1 else 2):
            e = d + g.normal(0, spread, 3) * [1, .35, .8]; e[1] = abs(e[1]) + .25; grow(q, e / np.linalg.norm(e), L * g.uniform(.62, .86), r * .72, k - 1)
    for j in range(2):
        d = np.array([g.normal(0, .3), 1, g.normal(0, .3)]); grow(at, d / np.linalg.norm(d), h * .36, r, 3)


def kelp(at, h, col, seed=0, w=.09):
    t = np.linspace(0, 1, 40); x = .16 * np.sin(t * 7 + seed) * t; z = .10 * np.cos(t * 5 + seed * 2) * t; ww = w * np.sin(np.pi * np.clip(t * .93 + .07, 0, 1)) ** .5 * (1 + .25 * np.sin(t * 40)); tw = seed + t * 2.2
    p = np.stack([np.stack([x + s * ww * np.cos(tw), t * h, z + s * ww * np.sin(tw)], 1) for s in (-1, 0, 1)], 1); add((p.reshape(-1, 3), grid_tris(40, 3)), blend(shade(col, .55), shade(col, 1.25), np.repeat(t, 3)), at=at, face=(0, 0, 1))


def jelly(at, r, col):
    q = local(at); a = np.linspace(0, np.pi / 2, 9); q(lathe(np.r_[[(0, .02 * r)], np.c_[np.cos(a) * r, np.sin(a) * r * .85]], 22, 11, .1, -1, r * .5), col, "glow")
    for k in range(8):
        b = k * np.pi / 4; t = np.linspace(0, 1, 9); q(tb(np.stack([np.sin(b) * r * .75 + .12 * r * np.sin(t * 7 + k), -t * r * (2.0 + .7 * (k % 3)), np.cos(b) * r * .75 + 0 * t], 1), .035 * r * (1.2 - t), 5), shade(col, 1.0))


def fish(at, s, col, stripe, yaw=0.0, cls="matte"):
    q = local(at, yaw); p, t = sphere((0, 0, 0), 1, 20, 12, (1, .62, .28)); q((p * s, t), blend(col, stripe, (np.sin(p[:, 0] * 9) > .35).astype(float)), cls)
    q(slab(np.array([[-.85, 0], [-1.6, .55], [-1.42, 0], [-1.6, -.55]]) * s, .06 * s), stripe, cls); q(slab(np.array([[.3, .5], [-.2, 1.0], [-.55, .85], [-.45, .4]]) * s, .05 * s), stripe, cls)
    for z in (1, -1):
        q(sphere((.62 * s, .12 * s, .20 * s * z), .10 * s, 8, 6), INK, cls)


def palace():
    dais(("#fff0f6", "#bfe9ee")); PEARL, LILAC, AQUA = "#fdeef6", "#cdb8f4", "#8fe0e4"
    shell((0, .28, -3.25), 1.95, "#fff2f8", "#ff9cc4", lean=-.12); add(soft((0, .20, -2.95), (.95, .20, .50), .3), "#f7b8d4"); add(soft((0, .43, -2.90), (.80, .10, .42), .4), "#fff4fa")
    for s in (1, -1):
        add(tb([[s * .92, .1, -2.7], [s * 1.02, .55, -2.6], [s * .92, .82, -2.62], [s * .80, .74, -2.62], [s * .86, .64, -2.62]], .06, 9), GOLD, "gold")
    # colonnade: twisted pearl columns under shell-topped arches
    xs = (-4.7, -2.75, 2.75, 4.7); T = np.linspace(0, 1, 60)
    for x in xs + (-1.55, 1.55):
        z = -4.15 if abs(x) < 2 else -3.7 + .28 * (abs(x) - 2.75); q = local((x, G, z)); q(lathe([(0, 0), (.33, 0), (.33, .10), (.25, .16), (.29, .26), (.19, .34), (.19, .4)], 28), PEARL); q(lathe([(.16, .3), (.16, 3.1), (0, 3.1)], 20), LILAC)
        for k in range(4):
            a = T * 9 + k * np.pi / 2; q(tb(np.stack([np.sin(a) * .15, .36 + T * 2.65, np.cos(a) * .15], 1), .062, 7), PEARL if k % 2 else "#ffc8dc")
        q(lathe([(.17, 3.0), (.24, 3.06), (.20, 3.14), (.34, 3.34), (.36, 3.42), (0, 3.42)], 28), PEARL); q(tb(ring(.25, 3.06, 30), .022, 6, True), GOLD, "gold"); q(tb(ring(.21, .36, 30), .022, 6, True), GOLD, "gold")
    zz = lambda x: -4.15 if abs(x) < 2 else -3.7 + .28 * (abs(x) - 2.75)
    for a, b in ((-4.7, -2.75), (-2.75, -1.55), (-1.55, 1.55), (1.55, 2.75), (2.75, 4.7)):
        t = np.linspace(0, np.pi, 26); c = np.stack([(a + b) / 2 - np.cos(t) * (b - a) / 2, G + 3.42 + np.sin(t) * min(.95, (b - a) * .45), zz(a) + (zz(b) - zz(a)) * (1 - np.cos(t)) / 2], 1)
        add(tb(c, .12, 10), PEARL); add(tb(c + [0, .13, .03], .03, 6), GOLD, "gold"); add(tb(c + [0, -.08, .09], .025, 6), "#ff9cc4")
        for p in swag(c[0], c[-1], .22, 0, 18)[1:-1]:
            add(sphere(p + [0, -.1, .1], .036, 9, 7), "#fff6fb")
        shell(c[13] + [0, .05, .12], .36, "#fff2f8", "#b9a0f0" if abs(a + b) > .1 else "#ff9cc4", rim=False)
    # reef gardens at both sides
    for x, z, h, c, k in ((-3.3, -2.5, 1.25, "#ff7f96", 1), (-4.1, -1.7, 1.0, "#ffa45c", 2), (-2.5, -3.2, .8, "#c07af0", 3), (3.4, -2.6, 1.35, "#c07af0", 4), (4.2, -1.7, .95, "#ff7fb8", 5), (2.6, -3.2, .8, "#ff9a5c", 6), (-3.9, -.5, .55, "#ff8fc4", 7), (4.0, -.4, .6, "#ffc45c", 8)):
        for j in range(3):
            add(soft((x + .22 * (j - 1), G + .07, z + .1 * (j % 2)), (.26 - .03 * j, .14, .22), .7), ("#8f9ad8", "#a6b4ea", "#7f86c8")[j])
        coral((x, G + .12, z), h, c, k)
    for k in range(18):
        s = (1, -1)[k % 2]; kelp((s * rng.uniform(2.6, 4.7), G, rng.uniform(-3.4, -1.2)), rng.uniform(.9, 2.5), ("#4fc48a", "#36a89a", "#8fd06a")[k % 3], k * 1.3)
    for k in range(10):  # anemones
        s = (1, -1)[k % 2]; at = np.array([s * rng.uniform(2.3, 4.3), G, rng.uniform(-1.9, -.2)]); col = ("#ff9ac8", "#b48af8", "#ffd06a", "#7fe0d0")[k % 4]; add(lathe([(0, 0), (.10, 0), (.08, .08), (.12, .14), (0, .14)], 14), shade(col, .8), at=at)
        for j in range(16):
            b = j * 2.4; r = .02 + .09 * (j / 16) ** .5; add(tb([at + [np.sin(b) * r, .12, np.cos(b) * r], at + [np.sin(b) * r * 1.5, .22, np.cos(b) * r * 1.5], at + [np.sin(b) * r * 1.9, .29, np.cos(b) * r * 1.7]], np.array([.016, .014, .012]), 5), col)
    # clam with a giant pearl, treasure chest
    shell((2.05, G + .10, -2.35), .62, "#fff0f8", "#a8c8ff", -.35, -.35); q = local((2.05, G, -2.2), -.35); q(soft((0, .10, .12), (.52, .10, .34), .45), "#a8c8ff"); q(soft((0, .19, .12), (.44, .05, .28), .5), "#ffd8ea"); q(sphere((0, .37, .14), .21, 26, 18), "#fffafd")
    q = local((-2.15, G, -2.3), .42); q(box(.92, .40, .52, (0, .20, 0), .015), "#a8623c"); a = np.linspace(0, np.pi, 14)
    lid = np.stack([np.cos(a) * .26, np.sin(a) * .20], 1); P = np.stack([np.stack([np.full(14, x), .62 + lid[:, 0] * .95, -.36 + -lid[:, 1]], 1) for x in (-.46, .46)], 0).reshape(-1, 3); q((P, grid_tris(2, 14)), "#b8703f", face=(0, 0, -1)); q((P + [0, 0, .012], grid_tris(2, 14)), "#8a4a30", face=(0, 0, 1))
    for x in (-.40, 0, .40):
        q(box(.06, .42, .54, (x, .20, 0), .004), GOLD, "gold")
    q(slab(heart2d(.08)[::2], .04), GOLD, "gold", off=(0, .26, .28)); q(soft((0, .40, 0), (.41, .12, .21), .6), GOLD, "gold")
    for k in range(34):
        x, z = rng.uniform(-.36, .36), rng.uniform(-.16, .18); y = .52 - .35 * x * x - z * z; (q(sphere((x, y, z), .04, 9, 7), "#fff6fb") if k % 3 == 0 else q(lathe([(0, 0), (.05, 0), (.05, .014), (0, .014)], 14), GOLD, "gold", off=(x, y, z)) if k % 3 == 1 else q(sphere((x, y, z), .042, 6, 4), RAINBOW[k % 6]))
    q(tb([[-.3, .47, .2], [-.34, .36, .29], [-.30, .2, .30], [-.2, .14, .31], [-.12, .26, .30]], .02, 6), "#fff6fb")
    for x, y, z, r, c in ((-2.0, 2.45, -2.6, .20, "#ffc0e4"), (2.15, 2.75, -2.7, .23, "#d0c0ff"), (-3.5, 2.95, -2.3, .26, "#b0e8ff"), (3.55, 2.15, -2.0, .17, "#ffd0e0"), (-1.05, 3.35, -3.2, .15, "#d8d0ff"), (1.0, 3.6, -3.3, .13, "#ffe0f0")):
        jelly((x, y, z), r, c)
    for k, (x, y, z, s, yaw) in enumerate(((-2.6, 1.75, -1.9, .13, .3), (-2.95, 1.95, -2.1, .10, .3), (-2.35, 2.05, -2.2, .09, .3), (2.75, 1.65, -1.9, .13, np.pi - .3), (3.1, 1.45, -2.1, .10, np.pi - .3), (2.45, 1.95, -2.2, .09, np.pi - .3))):
        fish((x, y, z), s, ("#ffb03c", "#ff7fa8", "#6fd0f8")[k % 3], ("#fff6ea", "#ffe27a", "#8a6af0")[k % 3], yaw)
    # the city beyond
    for k, (x, z, r, h) in enumerate(((0, -21, 1.5, 6.5), (-2.4, -20, .9, 4.6), (2.5, -20, .9, 4.9), (-4.6, -18, .8, 3.3), (4.7, -18, .8, 3.5), (-7.4, -17, .9, 4.2), (7.5, -17, 1.0, 4.0), (-10, -16, .8, 2.6), (10, -16, .8, 2.9), (1.1, -17, .5, 2.7), (-1.2, -17, .5, 2.4))):
        c = ("#e6c8ff", "#a8d8f4", "#ffc8e0")[k % 3]; add(lathe([(r * 1.15, -5), (r, -1), (r * .82, h * .6), (r * .95, h * .8), (r * 1.2, h), (0, h)], 22), c, "far", at=(x, 0, z)); add(lathe([(r * 1.28, h), (r * 1.2, h + .15), (r * .75, h + r * .9), (r * .28, h + r * 1.6), (.02, h + r * 2.7), (0, h + r * 2.7)], 22, 11, .12), ("#8f7ae0", "#ff9cc8", "#5fb8d8")[k % 3], "far", at=(x, 0, z)); add(sphere((x, h + r * 2.75, z), .13, 9, 7), "#fff2dc", "glow")
        for j in range(int(h * 2)):
            b = -.8 + .8 * (j % 3); add(sphere((x + np.sin(b) * r * .9, h * .8 - .42 * j, z + np.cos(b) * r * .9 + .05), .085, 7, 5, (1, 1.7, .5)), "#ffeeb0", "glow")
    for k in range(26):
        r = rng.uniform(.7, 1.9); add(sphere((rng.uniform(-12, 12), rng.uniform(-3, -.6), rng.uniform(-17, -8)), r, 12, 8, (1.5, .8, 1)), ("#5f8ad0", "#7a7ad8", "#4fa0c8")[k % 3], "far")
    for k in range(26):
        x, y, z = rng.uniform(-6, 6), rng.uniform(1.4, 5), rng.uniform(-13, -8); fish((x, y, z), rng.uniform(.07, .14), "#a0c8f8", "#d8e8ff", 0 if k % 2 else np.pi, "far")
    return [("AREA", (-2.4, 4.6, 2.8), -.6, 260, (.92, .96, 1), 2.0), ("AREA", (0, 3.6, -5.6), 0, 60, (.6, .85, 1), 2.4)], [((0, 1.7, -2.4), 26, (1, .8, .92), .4), ((-3.4, 2.3, -1.9), 30, (.75, .85, 1), .5), ((3.4, 2.3, -1.9), 30, (.9, .78, 1), .5)]


# ---------------------------------------------------------------- Enchanted Kingdom: the winter village
def cottage(at, yaw, w, h, d, wall, roof, seed=0, shop=None):
    q = local(at, yaw); TIM = "#7a4a3c"; rh = w * .62
    q(box(w, h, d, (0, h / 2, 0)), wall); q(slab([[-w / 2, 0], [w / 2, 0], [0, rh]], d), wall, off=(0, h, 0)); L = np.hypot(w / 2, rh) + .28; ang = np.arctan2(rh, w / 2)
    for s in (1, -1):
        m = np.array([s * (w / 4 + .09), h + rh / 2 - .10, 0]); q(box(L, .09, d + .36), roof, off=m + [0, .02, 0], tilt=-s * ang); q(soft((0, 0, 0), (L / 2 + .02, .10, d / 2 + .21), .28), "#f8fbff", off=m + [s * .05, .13, 0], tilt=-s * ang)
        for k in range(9):  # icicles
            q(lathe([(0, -rng.uniform(.07, .2)), (.016, 0), (0, 0)], 6), "#dff0ff", off=(s * (w / 2 + .20), h - .24, -d / 2 + d * k / 8))
    q(soft((0, h + rh + .10, 0), (.16, .08, d / 2 + .22), .4), "#f8fbff"); z = d / 2 + .012
    for x in (-w / 2 + .04, w / 2 - .04):
        q(box(.08, h, .03, (x, h / 2, z)), TIM)
    q(box(w, .08, .04, (0, h, z)), TIM); q(box(.06, rh * .8, .03, (0, h + rh * .4, z)), TIM)
    dx = (-.24 if seed % 2 else .24) * w; q(box(.40, .80, .05, (dx, .40, z)), ("#c84a5a", "#3f8a7a", "#5a6ac8", "#b0528a")[seed % 4]); a = np.linspace(0, np.pi, 12); q(slab(np.c_[np.cos(a) * .2, .8 + np.sin(a) * .2], .05), ("#c84a5a", "#3f8a7a", "#5a6ac8", "#b0528a")[seed % 4], off=(0, 0, z) if False else (dx, 0, z)); q(sphere((dx + .13, .42, z + .04), .022, 7, 5), GOLD, "gold")
    q(tb(np.c_[ring(.12, 0, 22)[:, [0, 2]], np.zeros(22)], .035, 7, True), "#3f8450", off=(dx, .76, z + .05)); q(slab(heart2d(.04)[::2], .02), "#e8405a", off=(dx, .66, z + .09)); q(box(.56, .06, .30, (dx, .03, z + .13), .01), "#dfe8f8")
    wins = [(-dx, .62 * h / 1.3, .44, .46), (0 if w < 1.5 else -.0, h + rh * .36, .30, .32)] + ([(-w * .27, h * .80, .30, .34), (w * .27, h * .80, .30, .34)] if h > 1.7 else [])
    for x, y, ww, hh in wins:
        q(box(ww, hh, .02, (x, y, z)), "#ffcf7a", "glow"); frame(lambda m, c, k, off: q(m, c, off=off), ww, hh, (x, y, z + .02), WHITE, .026, None); q(box(.02, hh, .03, (x, y, z + .01)), WHITE); q(box(ww, .02, .03, (x, y, z + .01)), WHITE); q(soft((x, y - hh / 2 - .02, z + .05), (ww / 2 + .06, .04, .07), .4), "#f8fbff")
    q(box(.22, .62, .22, (w * .27, h + rh * .82, -d * .2), .01), "#b8685a"); q(soft((w * .27, h + rh * .82 + .34, -d * .2), (.15, .06, .15), .4), "#f8fbff")
    for k, p in enumerate(swag((-w / 2 - .18, h - .12, z + .22), (0, h + rh - .02, z + .22), .0, 0, 9)[1:]):
        for s in (1, -1):
            q(sphere((p[0] * s, p[1], p[2]), .03, 7, 5), ("#ff7a8a", "#ffe08a", "#8fe0a8", "#8fc8ff")[(k + (s > 0)) % 4], "glow")


def fir(at, h, trim=False, seed=0, cls="matte"):
    at = np.array(at, float); g = np.random.default_rng(seed); add(lathe([(.07, 0), (.05, h * .3), (0, h * .3)], 8), "#7a5040", cls, at)
    for k in range(6):
        y = h * (.14 + .14 * k); r = h * .31 * (1 - k / 6.6); a = np.linspace(0, 2 * np.pi, 40, endpoint=False); lob = 1 + .13 * np.cos(a * 9 + k)
        t = np.array([0, .35, .7, 1.0]); P = np.stack([np.stack([np.sin(a) * r * q * (lob if q > .5 else 1), y + h * .24 * (1 - q) ** 1.1 - .03 * h * (q > .9) * lob, np.cos(a) * r * q * (lob if q > .5 else 1)], 1) for q in t], 1).reshape(-1, 3)
        c = blend("#2f7a62", "#4fa07a", np.tile([.2, .5, .8, 1], 40)); add((P, grid_tris(40, 4, True)), c, cls, at, face=(0, 1, 0)); add((P * [.90, 1, .90] + [0, .035, 0], grid_tris(40, 4, True)), "#f4f9ff", cls, at, face=(0, 1, 0)) if k % 2 or not trim else None
        if trim:
            for j in range(9):
                b = j * 2 * np.pi / 9 + k * .4; add(sphere(at + [np.sin(b) * r * .98, y - .03 * h, np.cos(b) * r * .98], .045, 10, 7), ("#ff6a88", "#ffd36b", "#a8c8ff", "#ffb8dc")[(j + k) % 4], "glow" if j % 3 == 0 else "matte")
    if trim:
        add(slab(star2d(.20)[::2], .05), "#ffe08a", "glow", at=at + [0, h * 1.12, 0])


def lamppost(at, h=2.1):
    q = local(at); q(lathe([(0, 0), (.13, 0), (.13, .06), (.06, .14), (.035, .3), (.03, h), (0, h)], 14), "#3a4668"); q(lathe([(.07, h), (.12, h + .30), (0, h + .30)], 6), "#ffd890", "glow"); q(lathe([(.16, h + .30), (.05, h + .42), (.02, h + .5), (0, h + .5)], 6), "#3a4668"); q(soft((0, h + .37, 0), (.15, .07, .15), .6), "#f8fbff")
    q(tb([[-.05, h - .25, .06], [0, h - .20, .08], [.05, h - .25, .06]], .03, 6), "#e8405a"); q(sphere((0, h - .21, .09), .04, 8, 6), "#ffd36b")


def village():
    dais(("#f4f8ff", "#dfe9fb"), "#cfe0ff", "matte")
    cottage((-3.25, G, -3.3), .55, 1.9, 1.45, 1.6, "#ffd9c8", "#c8586a", 1); cottage((3.3, G, -3.25), -.55, 1.8, 1.9, 1.6, "#cfe0ff", "#5a72c0", 2); cottage((-1.75, G, -5.6), .18, 1.6, 1.9, 1.5, "#ffe9b8", "#6a8ad0", 3); cottage((1.75, G, -5.8), -.2, 1.7, 1.5, 1.5, "#f8c8dc", "#a0587a", 0)
    # clock tower down the street
    q = local((0, G, -8.2)); q(box(1.15, 4.0, 1.15, (0, 2.0, 0)), "#f4dcd0"); q(box(1.35, .14, 1.35, (0, 3.3, 0), .02), WHITE); q(box(1.35, .14, 1.35, (0, 4.0, 0), .02), WHITE); q(lathe([(1.02, 4.05), (.5, 5.0), (.06, 6.4), (0, 6.4)], 4), "#5a72c0", turn=np.pi / 4); q(lathe([(1.0, 4.12), (.62, 4.82), (.60, 4.86), (0, 4.86)], 4), "#f8fbff", turn=np.pi / 4); q(slab(star2d(.22)[::2], .05), "#ffe08a", "glow", off=(0, 6.6, 0))
    q((lathe([(0, 0), (.40, 0), (.40, .04), (0, .04)], 36)[0][:, [0, 2, 1]], lathe([(0, 0)] * 4, 36)[1]), "#ffeab8", "glow", off=(0, 3.66 - .0, .59)); q(tb(np.c_[ring(.42, 0, 40)[:, [0, 2]], np.zeros(40)], .035, 7, True), GOLD, "gold", off=(0, 3.66, .64))
    for a, L in ((.5, .30), (-1.0, .22)):
        q(tb([[0, 3.66, .66], [np.sin(a) * L, 3.66 + np.cos(a) * L, .66]], .02, 5), INK)
    for y in (1.2, 2.3):
        q(box(.34, .6, .03, (0, y, .585)), "#ffcf7a", "glow")
    fir((2.05, G, -3.15), 2.5, True, 4)
    for x, z, h, k in ((-4.7, -1.5, 1.9, 1), (4.75, -1.4, 1.7, 2), (-4.9, -4.4, 2.9, 3), (5.0, -4.6, 2.9, 5), (-2.1, -3.7, 1.2, 6)):
        fir((x, G, z), h, seed=k)
    for x, z in ((-2.05, -2.45), (2.75, -1.75), (-.95, -4.4), (.95, -4.4)):
        lamppost((x, G, z), 2.0)
    for a, b in (((-2.05, 2.25, -2.45), (.95, 2.3, -4.4)), ((2.75, 2.25, -1.75), (-.95, 2.3, -4.4)), ((-3.0, 2.6, -2.4), (3.0, 2.8, -2.4))):
        lights_on(np.array(a), np.array(b), .30, 15, ("#ffe08a", "#ff9ab0", "#a8d8ff", "#b8f0b0"), .032, "#3a4668")
    # snowlady in a scarf and a flowered hat
    q = local((-1.95, G, -1.55), .35)
    for y, r in ((.27, .30), (.68, .215), (.99, .155)):
        q(sphere((0, y, 0), r, 24, 16, (1, .93, 1)), "#fbfdff")
    q(tb(ring(.155, .845, 26), .045, 8, True), "#ff6a98"); q(soft((.10, .70, .17), (.045, .15, .02), .4), "#ff6a98", tilt=.15); q(tb([[0, .99, .14], [0, .98, .27]], np.array([.028, .004]), 7), "#ff9040")
    for s in (1, -1):
        q(sphere((s * .055, 1.035, .138), .017, 7, 5), INK); q(tb([[s * .19, .74, 0], [s * .36, .88, .05], [s * .47, 1.02, .06]], np.array([.016, .012, .007]), 5), "#7a5040"); q(tb([[s * .43, .97, .055], [s * .50, .96, .06]], .007, 4), "#7a5040")
    for k in range(5):
        a = -.5 + .25 * k; q(sphere((np.sin(a) * .09, .925 + .02 * abs(k - 2), .135), .010, 6, 4), INK)
    for y in (.72, .60, .36):
        q(sphere((0, y, .215 if y > .5 else .285), .022, 7, 5), "#8a5ad0")
    q(lathe([(0, 1.10), (.25, 1.09), (.26, 1.11), (.13, 1.13), (.125, 1.27), (0, 1.29)], 26), "#8a5ad0"); q(tb(ring(.132, 1.145, 26), .02, 6, True), "#ffd36b")
    # cocoa stall
    q = local((-3.95, G, -1.45 + .1), .85)
    # sleigh full of presents
    q = local((3.1, G, -1.05), -.75)
    for s in (1, -1):
        q(tb([[-.62, .28, s * .24], [-.66, .10, s * .24], [-.5, .03, s * .24], [.45, .03, s * .24], [.74, .12, s * .24], [.78, .30, s * .24], [.66, .36, s * .24]], .022, 7), GOLD, "gold")
        q(slab([[-.62, .16], [.42, .16], [.60, .34], [.62, .56], [.40, .42], [.0, .40], [-.30, .52], [-.48, .80], [-.66, .84]], .04), "#d8405e", off=(0, 0, s * .24)); q(tb([[.62, .56, s * .24], [.40, .42, s * .24], [0, .40, s * .24], [-.30, .52, s * .24], [-.48, .80, s * .24], [-.66, .84, s * .24]], .02, 6), GOLD, "gold")
    q(box(1.05, .05, .48, (-.08, .18, 0)), "#a83048"); q(box(.05, .66, .48, (-.62, .50, 0)), "#a83048")
    for x, y, z, s, c, r in ((-.36, .34, .06, .30, "#ffb8d8", "#ffffff"), (.02, .33, -.05, .28, "#8fd0e8", GOLD), (.30, .30, .05, .24, "#ffe08a", "#d8405e"), (-.18, .60, .0, .24, "#b898f0", "#fff"), (.10, .56, .04, .19, "#ff8fa8", "#fff6d8")):
        r = "#ffffff" if r == "#fff" else r; q(box(s, s, s, (x, y, z), .008), c); q(box(s + .006, s + .006, s * .18, (x, y, z)), r); q(box(s * .18, s + .006, s + .006, (x, y, z)), r)
        for e in (1, -1):
            q(tb([[x, y + s / 2, z], [x + e * .07, y + s / 2 + .07, z], [x + e * .09, y + s / 2 + .015, z], [x, y + s / 2, z]], .014, 5), r)
    # drifts and far hills
    for k in range(26):
        s = (1, -1)[k % 2]; x, z = s * rng.uniform(2.2, 6), rng.uniform(-6.5, -.6); w = rng.uniform(.35, .9); add(sphere((x, G - .02, z), 1, 16, 9, (w, .13 + .08 * w, w * .7)), "#f4f8ff")
    for k in range(14):
        x = -21 + 3.2 * k; r = rng.uniform(2.6, 4.2); h = rng.uniform(3.2, 6.8); z = rng.uniform(-30, -24); add(lathe([(r * 1.3, -4), (r, 0), (r * .42, h * .62), (0, h)], 9), "#a8b8ec", "far", at=(x, 0, z), yaw=k); add(lathe([(r * .56, h * .53), (r * .43, h * .63), (0, h + .06)], 9), "#ffffff", "far", at=(x, 0, z), yaw=k)
    for k in range(38):
        x, z = rng.uniform(-13, 13), rng.uniform(-17, -10); fir((x, -.6, z), rng.uniform(1.6, 3.2), seed=k, cls="far") if abs(x) > 1.2 else None
    return [("AREA", (-3, 5.0, 3.2), -.6, 260, (.88, .92, 1), 2.4)], [((-2.05, 1.95, -2.1), 26, (1, .74, .42), .1), ((2.75, 1.95, -1.4), 26, (1, .74, .42), .1), ((-.95, 1.9, -4.0), 18, (1, .74, .42), .1), ((.95, 1.9, -4.0), 18, (1, .74, .42), .1), ((-2.6, .7, -2.0), 9, (1, .72, .4), .2), ((2.6, .8, -2.1), 9, (1, .72, .4), .2)]


# ---------------------------------------------------------------- Enchanted Kingdom: the magical library
def library():
    dais(("#e8c8ff", "#c8a0ec")); WOOD, DARK, TRIM = "#a8623f", "#7f4434", "#d89058"; JEWEL = ("#c8486a", "#4a8ac0", "#e0a040", "#5aa078", "#8a5ac8", "#e88ab0", "#3f6ab0", "#b86a3a")
    R, step = 4.7, np.radians(30); w = 2 * R * np.tan(step / 2) + .02
    for i in range(-3, 4):
        th = i * step; q = local((np.sin(th) * R, G, -np.cos(th) * R), -th)
        if i == 0:  # the great window
            wall, rev, ol = arch_wall(w, 5.2, 1.75, .75, 3.1, .4, 1.15); q(wall, "#6a4a8a", face=(0, 0, 1)); sets.put(rev, "#d8b0e8", at=(0, G, -R)); o = np.c_[ol, np.full(len(ol), .03)]; q(tb(o, .07, 9), TRIM); q(tb(o * [1.09, 1.02, 1], .02, 6), GOLD, "gold"); q(box(2.0, .10, .5, (0, .72, .08), .012), TRIM); q(soft((0, .82, .08), (.84, .08, .2), .3), "#c8486a")
            for k in range(7):  # tracery with a rose of coloured glass
                a = k * np.pi / 3; q(tb([[0, 3.05, -.2], [np.sin(a) * .74, 3.05 + np.cos(a) * .74, -.2]], .018, 5), DARK); q(sphere((np.sin(a + .52) * .5, 3.05 + np.cos(a + .52) * .5, -.2), .17, 14, 8, (1, 1, .12)), RAINBOW[k % 6], "glow") if k < 6 else None
            q(tb(np.c_[ring(.76, 0, 40)[:, [0, 2]] + [0, 3.05], np.full(40, -.2)], .03, 6, True), DARK); q(slab(star2d(.2)[::2], .04), "#ffe08a", "glow", off=(0, 3.05, -.17))
            for x in (-.44, 0, .44):
                q(tb([[x, .75, -.2], [x, 2.4, -.2]], .02, 5), DARK)
            for y in (1.3, 1.85):
                q(tb([[-.86, y, -.2], [.86, y, -.2]], .015, 5), DARK)
            for s in (1, -1):
                d = drape(s * 1.24, s * .72, .05, 4.3, .20, 4, .42, .06, .42); q(d, blend("#8a2f6a", "#c8508a", (d[0][:, 2] - .14) / .12), face=(0, 0, 1)); q(tb([[s * (1.24 - .3 * t), 1.85, .29] for t in np.linspace(0, 1, 5)], .03, 7), GOLD, "gold")
            q(tb([[-1.24, 4.35, .24], [1.24, 4.35, .24]], .04, 8), GOLD, "gold"); continue
        q(box(w, 5.2, .05, (0, 2.6, -.36)), DARK)
        for x in (-w / 2 + .04, w / 2 - .04):
            for y0, y1 in ((0, 2.35), (2.55, 5.1)):
                q(box(.12, y1 - y0, .42, (x, (y0 + y1) / 2, -.12), .01), WOOD); q(box(.07, y1 - y0 - .3, .02, (x, (y0 + y1) / 2, .10), .004), TRIM)
        for lv, y0 in enumerate((0, 2.55)):
            for j, y in enumerate((.10, .56, .98, 1.40, 1.82)):
                q(box(w - .15, .045, .36, (0, y0 + y, -.14), .006), WOOD); q(box(w - .15, .012, .01, (0, y0 + y, .045)), GOLD, "gold")
                gap = (i * 3 + j + lv) % 5
                if gap == 2 and y < 1.5:  # a curiosity among the books
                    books(q, -w / 2 + .12, -.22, y0 + y + .02, -.12, .24, .35, JEWEL, seed=i * 50 + j + lv * 10); books(q, .22, w / 2 - .12, y0 + y + .02, -.12, .24, .35, JEWEL, seed=i * 70 + j + lv * 10); c = RAINBOW[(i + j) % 6]; kind = (i + j) % 3
                    if kind == 0:
                        q(lathe([(0, 0), (.09, 0), (.12, .08), (.09, .16), (.03, .2), (.03, .27), (.045, .28), (0, .28)], 18), c, "glow", off=(0, y0 + y + .02, -.08)); q(sphere((0, y0 + y + .32, -.08), .035, 8, 6), "#c89058")
                    elif kind == 1:
                        q(sphere((0, y0 + y + .19, -.08), .12, 18, 12), "#c8b8ff", "glow"); q(lathe([(0, 0), (.10, 0), (.05, .05), (.08, .09), (0, .09)], 16), GOLD, "gold", off=(0, y0 + y + .02, -.08))
                    else:
                        q(lathe([(0, 0), (.06, 0), (.09, .09), (.07, .14), (0, .14)], 16), "#ffb8d8", off=(0, y0 + y + .02, -.08)); at = np.array([np.sin(th) * R, G, -np.cos(th) * R]); [bloom(at + [np.sin(e * 2.4) * .05, y0 + y + .2 + .03 * (e % 2), .0], .05, c, (0, .6, 1)) for e in range(5)]
                else:
                    books(q, -w / 2 + .12, w / 2 - .12, y0 + y + .02, -.12, .24, .36 if y < 1.5 else .42, JEWEL, seed=i * 50 + j + lv * 10)
        q(box(w + .06, .20, .55, (0, 2.45, 0), .02), TRIM); q(box(w + .06, .14, .5, (0, 5.15, 0), .02), TRIM)
        q(box(w * .93, .05, .06, (0, 3.02, .30), .01), TRIM)  # gallery rail
        for x in np.linspace(-w * .43, w * .43, 9):
            q(lathe([(0, 0), (.022, 0), (.014, .08), (.03, .2), (.014, .34), (.022, .42), (0, .42)], 8), GOLD, "gold", off=(x, 2.56, .30))
    # rolling ladder
    b = local((-2.55, G, -3.15), .62)
    for x in (-.2, .2):
        b(tb([[x, 0, .55], [x, 2.9, -.10]], .03, 7), "#e0a868")
    for k in range(9):
        t = (k + .7) / 9.6; b(tb([[-.2, 2.9 * t, .55 - .65 * t], [.2, 2.9 * t, .55 - .65 * t]], .02, 6), "#e0a868")
    # reading chair, lamp, stacks
    b = local((2.55, G, -2.0), -.62); b(soft((0, .30, 0), (.44, .17, .40), .25), "#4a6ac0"); b(soft((0, .49, .03), (.36, .08, .36), .35), "#6f90e0"); b(soft((0, .86, -.32), (.42, .52, .13), .4), "#4a6ac0")
    for s in (1, -1):
        b(soft((s * .42, .48, 0), (.11, .26, .38), .45), "#4a6ac0"); b(sphere((s * .42, .66, .34), .10, 14, 10), "#6f90e0"); b(lathe([(0, 0), (.03, 0), (.045, .14), (0, .14)], 10), TRIM, off=(s * .34, 0, .3))
    for x in (-.2, 0, .2):
        for y in (.78, 1.02):
            b(sphere((x + (.1 if y > 1 else 0), y, -.19), .022, 8, 6), GOLD, "gold")
    b(soft((-.05, .66, -.10), (.19, .16, .07), .5), "#ff9cc8"); openbook((2.42, G + .60, -1.78), -.5, .8, "#c8486a")
    b = local((3.6, G, -2.35)); b(lathe([(0, 0), (.17, 0), (.05, .05), (.022, .1), (.022, 1.45), (0, 1.45)], 18), GOLD, "gold"); b(lathe([(.30, 1.32), (.17, 1.62), (0, 1.62)], 26), "#ffd8a0", "glow"); b(tb(ring(.30, 1.32, 30), .016, 6, True), GOLD, "gold")
    for x, z, n, k in ((1.75, -2.95, 6, 1), (-1.75, -2.8, 7, 2), (3.35, -1.15, 5, 3), (-3.55, -1.3, 5, 4), (-2.0, -2.45, 3, 5)):
        g = np.random.default_rng(k); y = G
        for j in range(n):
            h = g.uniform(.06, .10); c = JEWEL[(j * 3 + k) % 8]; b = local((x, y, z), g.uniform(-.5, .5)); b(box(.42, h, .32, (0, h / 2, 0), .008), c); b(box(.40, h - .025, .325, (.012, h / 2, .004)), "#fff2dc"); b(box(.03, h + .003, .325, (-.14, h / 2, 0)), GOLD, "gold"); y += h
        candle((x, y, z), .14, .03)
    # celestial globe
    b = local((-2.95, G, -1.75), .5); b(lathe([(0, 0), (.26, 0), (.08, .06), (.05, .14), (.08, .3), (.04, .42), (0, .42)], 22), TRIM); p, t = sphere((0, .84, 0), .34, 40, 26); n = rooms.lumps(p, 5.0, 2.0); b((p, t), blend("#3f5ac0", "#8fd0a8", (n > .12).astype(float) * .9 + .05))
    for y in (0, 1):
        a = np.linspace(0, 2 * np.pi, 50, endpoint=False); b(tb(np.stack([np.sin(a) * .41, .84 + np.cos(a) * .41 * (1 if y else .3), np.cos(a) * .41 * (0 if y else .95)], 1), .018, 6, True), GOLD, "gold")
    # books and candles that float by themselves
    for k in range(12):
        s = (1, -1)[k % 2]; x, y, z = s * rng.uniform(1.0, 3.2), rng.uniform(1.9, 3.7), rng.uniform(-3.1, -1.5)
        openbook((x, y, z), rng.uniform(-.7, .7), rng.uniform(.65, 1.0), JEWEL[k % 8], .5)
    for k in range(20):
        s = (1, -1)[k % 2]; candle((s * rng.uniform(.5, 3.7), rng.uniform(2.3, 4.2), rng.uniform(-3.5, -1.3)), rng.uniform(.12, .24), .024)
    for k in range(18):
        x, z = rng.uniform(-9, 9), rng.uniform(-22, -11); r = rng.uniform(.9, 2); add(sphere((x, rng.uniform(-2.5, -.6), z), r, 14, 9, (1.6, .6, 1)), ("#a890f0", "#8aa8f0")[k % 2], "far")
    for x, h in ((-.5, 2.2), (.55, 2.9)):
        add(lathe([(.45, -4), (.4, h), (.55, h + .15), (.55, h + .4), (0, h + 1.9)], 16), "#c0a8f0", "far", at=(x, 0, -17))
    return [("AREA", (-2.4, 3.6, 3.2), -.6, 190, (1, .88, .78), 1.8), ("AREA", (0, 2.6, -4.0), 0, 45, (.75, .72, 1), 1.5)], [((3.6, 1.4, -2.0), 22, (1, .75, .45), .12), ((-2.2, 2.7, -2.0), 34, (1, .78, .5), .35), ((2.1, 3.3, -2.1), 34, (1, .78, .5), .35), ((0, 4.4, -1.9), 40, (1, .8, .6), .6)]


# ---------------------------------------------------------------- Enchanted Kingdom: the ballet studio
def tutu(q, x, y, z, col, r=.30):
    for k in range(4):
        a = np.linspace(0, 2 * np.pi, 72, endpoint=False); t = np.linspace(.14, 1, 7); rr = r * (1 - .06 * k); P = np.stack([np.stack([np.sin(a) * rr * v, y - .03 * k - .05 * v * v * k + .022 * np.sin(a * 18 + k * 2) * v, np.cos(a) * rr * v * .5], 1) for v in t], 1).reshape(-1, 3) + [x, 0, z]; q((P, grid_tris(72, 7, True)), blend(shade(col, .85), shade(col, 1.15), np.tile(t, 72)), face=(0, 1, 0)); q((P - [0, .006, 0], grid_tris(72, 7, True)), shade(col, .95), face=(0, -1, 0))
    q(lathe([(.055, 0), (.065, .12), (.095, .24), (.08, .27), (0, .25)], 18), shade(col, .85), off=(x, y - .01, z)); [q(tb([[x + s * .05, y + .25, z], [x + s * .045, y + .36, z]], .008, 4), shade(col, .8)) for s in (1, -1)]


def ballet():
    dais(("#ffe9e4", "#ffd3da")); WALL, TRIM = "#f0b4c6", "#fff8f4"; Z, H = -4.3, 4.6
    add(box(10.4, H, .1, (0, G + H / 2, Z - .06)), WALL); [add(box(.1, H, 7, (s * 5.1, G + H / 2, Z + 3.4)), WALL) for s in (1, -1)]
    add(box(10.4, .22, .08, (0, G + .11, Z + .03), .012), TRIM); add(box(10.4, .18, .2, (0, G + H, Z + .08), .03), TRIM); add(box(10.4, .05, .06, (0, G + 3.95, Z + .02), .008), GOLD, "gold")
    # three gilded mirrors; painted reflections of the windows, not real ones
    for x, w in ((-2.05, 1.55), (0, 2.1), (2.05, 1.55)):
        h = 3.0 if x == 0 else 2.55; a = np.linspace(np.pi, 0, 22); ol = np.r_[[[-w / 2, 0]], np.c_[np.cos(a) * w / 2, h - w * .32 + np.sin(a) * w * .32], [[w / 2, 0]]]; at = (x, G + .42, Z + .03); m = slab(ol, .02); p = m[0]
        add(m, blend("#dc9db4", "#f4ccd8", np.clip(p[:, 1] / h, 0, 1)), at=at)
        add(box(w - .06, .42, .02, (0, .23, .006)), "#dba98a", at=at); add(box(w - .06, .05, .02, (0, .46, .008)), "#fff8f4", at=at)
        for wx in ((-.52, .52) if x == 0 else (0,)):  # the far windows, seen in the glass
            add(box(.62, 1.62, .02, (wx, 1.45, .007)), "#f2f8ff", at=at); [add(box(.022, 1.62, .02, (wx + e, 1.45, .012)), "#ffe9ee", at=at) for e in (-.31, -.10, .10, .31)]; [add(box(.62, .022, .02, (wx, y, .012)), "#ffe9ee", at=at) for y in (.64, 1.05, 1.45, 1.85, 2.26)]
        add(slab(np.array([[-.42, .5], [-.12, .5], [.30, h - .5], [.12, h - .5]]) * [w / 2, 1], .02), "#ffeef2", at=np.array(at) + [0, 0, .002]) if x else None; o = np.c_[ol, np.full(len(ol), .03)]; add(tb(o, .055, 9, True), GOLD, "gold", at=at); add(tb(o * [1.05, 1.01, 1], .016, 5, True), GOLD, "gold", at=at)
        q = local((x, G + .42 + h, Z + .09)); q(slab(heart2d(.10)[::2], .05), GOLD, "gold", off=(0, .10, 0)); [q(tb([[0, .02, 0], [s * .16, .09, 0], [s * .3, .0, 0], [s * .36, -.08, 0], [s * .30, -.11, 0]], np.array([.03, .028, .022, .016, .01]), 7), GOLD, "gold") for s in (1, -1)]
    for y in (.86, 1.12):  # the barre
        add(tb([[-3.4, G + y, Z + .42], [3.4, G + y, Z + .42]], .028, 10), "#d89868")
    for x in (-3.2, -1.05, 1.05, 3.2):
        q = local((x, G, Z + .42)); q(lathe([(0, 0), (.12, 0), (.03, .05), (.022, .1), (.022, 1.10), (0, 1.1)], 14), GOLD, "gold")
    for x, c in ((-1.5, "#ff9cbc"), (.55, "#c8a8f4"), (2.55, "#ffd0a0")):  # shawls and ribbons left over the barre
        d = drape(x - .16, x + .16, G + .62, G + 1.15, Z + .455, 2, 0, .012); add(d, c, face=(0, 0, 1)); add(tb([[x - .16, G + 1.15, Z + .45], [x + .16, G + 1.15, Z + .45]], .034, 8), c)
    # tall windows on both side walls
    for s in (1, -1):
        for z in (-2.7, -.5):
            q = local((s * 5.03, G, z), -s * np.pi / 2); q(box(1.45, 3.1, .02, (0, 2.25, 0)), "#d8ecff", "glow"); frame(lambda m, c, k, off: q(m, c, off=off), 1.5, 3.15, (0, 2.25, .03), TRIM, .06, None)
            for x in (-.36, 0, .36):
                q(box(.035, 3.1, .04, (x, 2.25, .02)), TRIM)
            for y in (1.4, 2.1, 2.8, 3.4):
                q(box(1.45, .035, .04, (0, y, .02)), TRIM)
            for e in (1, -1):
                d = drape(e * 1.02, e * .60, .02, 3.95, .14, 4, .35, .05, .4); q(d, blend("#ff9cb8", "#ffd6e0", (d[0][:, 2] - .09) / .1), face=(0, 0, 1))
            q(tb([[-1.05, 3.98, .16], [1.05, 3.98, .16]], .03, 7), GOLD, "gold")
    # the piano
    b = local((-3.55, G, -2.35), .62); PI = "#fff4f0"
    b(box(1.5, 1.02, .42, (0, .62, -.12), .02), PI); b(box(1.5, .10, .34, (0, .60, .22), .015), PI); b(box(1.56, .05, .50, (0, 1.15, -.12), .012), TRIM); b(box(1.34, .035, .20, (0, .665, .28), .003), "#ffffff")
    for k in range(27):
        if k % 7 not in (2, 6):
            b(box(.022, .03, .12, (-.64 + .0497 * k, .69, .25)), INK)
    for x in (-.68, .68):
        b(lathe([(0, 0), (.05, 0), (.035, .1), (.055, .4), (.045, .56), (0, .56)], 14), GOLD, "gold", off=(x, 0, .30))
    b(tb([[-.55, .98, .10], [-.35, .84, .10], [0, .92, .10], [.35, .84, .10], [.55, .98, .10]], .014, 6), GOLD, "gold"); b(slab(heart2d(.08)[::2], .02), "#ff8fb0", off=(0, 1.02, .10)); [b(box(.20, .26, .008, (x, .90, .13)), "#fffaf0") for x in (-.12, .11)]
    b(lathe([(0, 0), (.09, 0), (.13, .16), (.10, .24), (0, .22)], 18), "#c8d8ff", off=(.45, 1.175, -.12)); [bloom(np.array([-3.55, G, -2.35]) + [.45 * np.cos(.62) - .12 * np.sin(.62) + np.sin(k * 2.4) * .10, 1.46 + .05 * (k % 3), -.45 * np.sin(.62) - .12 * np.cos(.62) + np.cos(k * 2.4) * .10], .085, ("#ff7fa8", "#ffd0dc", "#fff4ea")[k % 3], (np.sin(k * 2.4), .8, 1)) for k in range(11)]
    b(soft((0, .50, .85), (.36, .07, .19), .3), "#ff9cb8"); [b(lathe([(0, 0), (.025, 0), (.04, .43), (0, .43)], 10), GOLD, "gold", off=(x, 0, z)) for x in (-.28, .28) for z in (.73, .97)]
    # tutu rail
    b = local((3.45, G, -2.45), -.55); b(tb([[-.95, 0, 0], [-.95, 1.72, 0], [-.85, 1.85, 0], [.85, 1.85, 0], [.95, 1.72, 0], [.95, 0, 0]], .025, 8), GOLD, "gold"); [b(tb([[x, .04, -.28], [x, .04, .28]], .025, 8), GOLD, "gold") for x in (-.95, .95)]
    for k, c in enumerate(("#ffb0cc", "#c8b4ff", "#a8dcf8", "#fff0f4", "#ffd8a8")):
        x = -.68 + .34 * k; tutu(b, x, 1.28 - .05 * (k % 2), .02 + .12 * (k % 2), c); b(tb([[x, 1.85, 0], [x, 1.66, .02 + .12 * (k % 2)]], .008, 4), GOLD, "gold")
    # pointe shoes on their ribbons
    for x in (-3.55, 3.55):
        for s in (1, -1):
            at = np.array([x + s * .09, G + 2.62 - .12 * (s > 0), Z + .12]); add(tb([[x, G + 3.35, Z + .05], [x + s * .06, G + 3.0, Z + .10], at + [0, .16, 0]], .012, 5), "#ff9cbc"); p, t = sphere((0, 0, 0), 1, 18, 14, (.065, .21, .06)); add((p, t), "#ffb8c8", at=at, tilt=-s * .12); add(sphere(at + [0, .13, .045], .045, 12, 8, (1, 1.3, .5)), "#d87a94")
        for s in (1, -1):
            add(tb([[x, G + 3.36, Z + .06], [x + s * .13, G + 3.46, Z + .07], [x + s * .17, G + 3.34, Z + .07], [x, G + 3.36, Z + .06]], .028, 6), "#ff7fa8")
    # chandelier, basket of roses, floor cushions
    b = local((0, 3.35, -2.0)); b(tb([[0, .3, 0], [0, 2, 0]], .012, 5), GOLD, "gold"); b(lathe([(0, -.2), (.05, -.14), (.03, 0), (.09, .1), (.03, .3), (0, .3)], 16), GOLD, "gold")
    for k in range(8):
        a = k * np.pi / 4; e = np.array([np.sin(a), 0, np.cos(a)]); b(tb([e * .04, e * .28 + [0, -.12, 0], e * .5 + [0, .02, 0]], .014, 6), GOLD, "gold"); candle(np.array([0, 3.35, -2.0]) + e * .5 + [0, .02, 0], .12, .018); [b(sphere(e * r + [0, y, 0], .02, 7, 5), "#fff4ff", "glow") for r, y in ((.5, -.05), (.38, -.12), (.28, -.18))]
    b = local((2.0, G, -3.05)); b(lathe([(0, 0), (.20, 0), (.27, .26), (.25, .28), (0, .2)], 24), "#e0b080"); [bloom(np.array([2.0, G, -3.05]) + [np.sin(k * 2.4) * .22 * (k / 20) ** .5, .42 - .12 * (k / 20), np.cos(k * 2.4) * .22 * (k / 20) ** .5], .085, ("#ff6f98", "#ffc4d4", "#fff4ea")[k % 3], (np.sin(k * 2.4) * .6, 1, .7 + np.cos(k * 2.4) * .5)) for k in range(20)]
    for x, z, c in ((-2.1, -2.75, "#c8b4ff"), (-2.45, -2.9, "#ffb0cc")):
        add(soft((x, G + (.13 if c[1] == "c" else .13), z), (.27, .13, .27), .5), c)
    sign("En Pointe", .52, GOLD, (0, G + 4.22, Z + .10), cls="gold", font="vibes")
    return [("AREA", (-3.4, 3.2, 1.6), -1.1, 190, (1, .93, .9), 1.8), ("AREA", (3.2, 3.2, 1.8), 1.0, 120, (.95, .92, 1), 1.8)], [((0, 3.3, -1.7), 45, (1, .85, .75), .5), ((-3.6, 2.4, -.9), 20, (1, .9, .9), .5), ((3.6, 2.4, -.9), 20, (1, .9, .9), .5)]


# ---------------------------------------------------------------- Glamour World: the Paris street
def facade(q, w, h, wall, trim, roof, cols, floors=3, shop=1.35, seed=0, cls="matte", lit="#ffdf9a"):
    g = np.random.default_rng(seed); q(box(w, h, .5, (0, h / 2, -.25)), wall, cls); fh = (h - shop) / floors; n = len(cols)
    q(box(w + .12, .12, .66, (0, shop, -.2), .02), trim, cls); q(box(w + .16, .16, .72, (0, h, -.2), .03), trim, cls)
    q(slab([[-w / 2 - .02, 0], [w / 2 + .02, 0], [w / 2 - .22, .92], [-w / 2 + .22, .92]], .5), roof, cls, off=(0, h + .08, -.25))
    for i in range(n):
        x = -w / 2 + w * (i + .5) / n
        for f in range(floors):
            y = shop + fh * (f + .47); ww, hh = min(.42, w / n * .5), fh * .62; q(box(ww + .10, hh + .10, .03, (x, y, .01), .006), trim, cls); q(box(ww, hh, .02, (x, y, .03)), lit if g.random() < .6 else "#bcdcf4", "glow" if g.random() < .5 else cls)
            for e in (0,):
                q(box(.02, hh, .03, (x, y, .04)), trim, cls); q(box(ww, .02, .03, (x, y + .1, .04)), trim, cls)
            for s in (1, -1):  # shutters
                q(box(.13, hh, .03, (x + s * (ww / 2 + .10), y, .03), .004), cols[i], cls)
            if cls == "matte":  # iron balcony with geraniums
                yb = y - hh / 2 - .02; q(box(ww + .34, .035, .20, (x, yb, .11)), trim)
                for k in range(9):
                    q(tb([[x - ww / 2 - .14 + (ww + .28) * k / 8, yb, .20], [x - ww / 2 - .14 + (ww + .28) * k / 8, yb + .20, .20]], .007, 4), INK)
                q(tb([[x - ww / 2 - .16, yb + .20, .20], [x + ww / 2 + .16, yb + .20, .20]], .011, 5), INK); 
                for k in range(7):
                    q(sphere((x - ww / 2 - .08 + (ww + .16) * k / 6, yb + .16 + .03 * (k % 2), .22), .055, 8, 6), ("#ff5f8a", "#5fa858", "#ff9cbc")[k % 3])
        q(box(.34, .42, .16, (x, h + .42, .04), .01), trim, cls); q(box(.22, .28, .02, (x, h + .42, .13)), lit, "glow"); q(slab([[-.24, 0], [.24, 0], [0, .20]], .2), trim, cls, off=(x, h + .62, .03))


def awning(q, w, y, z, d, a, b, n=10):
    for i in range(n):
        x0, x1 = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n; t = np.linspace(0, 1, 6); P = np.array([[x, y - .30 * v ** 1.4, z + d * v] for x in (x0, (x0 + x1) / 2, x1) for v in t]); q((P, grid_tris(3, 6)), (a, b)[i % 2], face=(0, 1, .4)); k = np.linspace(0, np.pi, 9); q(slab(np.r_[[[x1, .0], [x0, .0]], np.c_[(x0 + x1) / 2 - np.cos(k) * w / n / 2, -.06 - np.sin(k) * .07]], .012), (a, b)[i % 2], off=(0, y - .30, z + d))


def bistro(at, yaw=0.0, cloth="#ff9cc0"):
    q = local(at, yaw); q(lathe([(0, 0), (.20, 0), (.04, .05), (.025, .1), (.025, .66), (0, .66)], 18), INK); q(lathe([(0, .66), (.36, .66), (.37, .68), (.36, .70), (0, .70)], 32), "#fffaf4"); q(tb(ring(.365, .68, 36), .014, 5, True), GOLD, "gold")
    q(lathe([(0, .70), (.10, .70), (.12, .72), (0, .715)], 20), "#ffffff", off=(.13, 0, .10)); q(lathe([(0, .72), (.035, .72), (.055, .79), (.045, .785), (0, .775)], 16), "#ffb8d4", off=(.13, 0, .10)); q(lathe([(0, .70), (.045, .70), (.06, .80), (.04, .88), (0, .86)], 14), "#c8dcff", off=(-.12, 0, -.08)); p = np.array(at) + [-.12 * np.cos(yaw) - .08 * np.sin(yaw), 0, .12 * np.sin(yaw) - .08 * np.cos(yaw)]
    for k in range(6):
        bloom(p + [np.sin(k * 2.4) * .055, .95 + .03 * (k % 2), np.cos(k * 2.4) * .055], .055, ("#ff7fa8", "#fff0f4", "#ffd06a")[k % 3], (np.sin(k * 2.4) * .7, 1, .6))
    q(sphere((.02, .735, .20), .055, 12, 8, (1.4, .55, .6)), "#e0a050")
    for s in (1, -1):
        c = local(np.array(at) + [np.cos(yaw) * s * .62, 0, -np.sin(yaw) * s * .62], yaw - s * np.pi / 2); c(lathe([(0, .42), (.20, .42), (.21, .45), (.19, .48), (0, .48)], 24), cloth); [c(tb([[x, 0, z], [x * .8, .43, z * .8]], .014, 6), "#c98a50") for x in (-.16, .16) for z in (-.16, .16)]
        a = np.linspace(0, np.pi, 18); c(tb(np.stack([-np.cos(a) * .19, .44 + np.sin(a) ** .6 * .52, -.17 - .05 * np.sin(a)], 1), .018, 7), "#c98a50"); c(tb(np.stack([-np.cos(a) * .11, .46 + np.sin(a) ** .6 * .38, -.18 - .03 * np.sin(a)], 1), .012, 6), "#c98a50")


def paris():
    dais(("#ffe8ec", "#ffd0dc")); CREAM, W = "#ffeed8", "#fffaf2"
    b = local((-3.35, G, -3.35), .62); facade(b, 3.0, 4.6, "#ffe0d0", W, "#7a86b8", ("#8ab0e0",) * 3, 2, 1.65, 1)
    b(box(2.7, 1.25, .06, (0, .66, .01), .01), "#c8385a"); b(box(1.35, .92, .03, (-.52, .74, .05)), "#ffe2a0", "glow"); b(box(.62, 1.15, .04, (.86, .62, .05), .01), "#a02848"); b(box(.44, .72, .02, (.86, .78, .08)), "#ffe2a0", "glow"); [b(box(.035, .92, .04, (x, .74, .07)), "#c8385a") for x in (-.98, -.52, -.06)]; awning(b, 2.8, 1.50, .06, .62, "#ff6f94", W, 12); b(box(2.6, .30, .08, (0, 1.67, .16), .01), "#c8385a"); sign("CAFE ROSETTE", .21, "#ffe6a8", np.array([-3.35, G + 1.67, -3.35]) + [.22 * np.sin(.62), 0, .22 * np.cos(.62)], .62, "matte")
    b = local((3.35, G, -3.35), -.62); facade(b, 3.0, 4.9, "#ffd0de", W, "#8a86c0", ("#7fc8b8",) * 3, 2, 1.65, 2)
    b(box(2.7, 1.25, .06, (0, .66, .01), .01), "#6fc4b4"); b(box(1.7, .95, .03, (.36, .76, .05)), "#fff0c4", "glow"); b(box(.56, 1.15, .04, (-.92, .62, .05), .01), "#4a9c90"); b(box(.38, .72, .02, (-.92, .78, .08)), "#fff0c4", "glow"); awning(b, 2.8, 1.50, .06, .58, "#8fdccc", W, 12); b(box(2.6, .30, .08, (0, 1.67, .16), .01), "#4a9c90"); sign("PATISSERIE", .22, "#fff4d8", np.array([3.35, G + 1.67, -3.35]) + [-.22 * np.sin(.62), 0, .22 * np.cos(.62)], -.62, "matte")
    for k in range(7):  # cakes in the window
        x = -.34 + .235 * k; c = RAINBOW[k % 6]; h = .10 + .06 * (k % 3); b(lathe([(0, 0), (.09, 0), (.09, .012), (.015, .02), (.015, .06), (0, .06)], 16), W, off=(x, .32, .15)); b(lathe([(0, .06), (.075, .06), (.075, .06 + h), (0, .06 + h)], 18), c, off=(x, .32, .15)); b(lathe([(.08, .04 + h), (.07, .075 + h), (0, .08 + h)], 18, 8, .2), W, off=(x, .32, .15)); b(sphere((x, .32 + .10 + h, .15), .022, 8, 6), "#ff3f6a")
    # macaron tower
    for k in range(5):
        for j in range(10 - 2 * k):
            a = j * 2 * np.pi / (10 - 2 * k) + k; r = .20 - .04 * k; b(lathe([(0, 0), (.036, 0), (.042, .014), (.034, .024), (.042, .034), (.036, .048), (0, .05)], 12), RAINBOW[(k + j) % 6], off=(-.36 + np.sin(a) * r, .80 + .058 * k, .16 + np.cos(a) * r * .5)) if False else None
    # houses closing the street and the tower beyond
    for x, z, yaw, w, h, c, r, s in ((-2.35, -6.6, .30, 2.0, 4.2, CREAM, "#8f9ac8", 5), (2.45, -6.8, -.30, 2.1, 4.0, "#ffd8c8", "#8f9ac8", 6), (-2.5, -9.6, .15, 2.2, 4.4, "#f8d8e4", "#9aa0d0", 7), (2.6, -9.9, -.15, 2.2, 4.6, "#ffeccc", "#9aa0d0", 8)):
        facade(local((x, G, z), yaw), w, h, c, W, r, (("#8ab0e0", "#e88aa8", "#7fc8b8")[s % 3],) * 3, 3, .9, s, "far")
    T = local((0, G - .3, -19)); IR = "#c8948c"
    leg = lambda y: .32 + 2.1 * np.exp(-y * .42)
    for sx in (1, -1):
        for sz in (1, -1):
            y = np.linspace(0, 8.4, 26); T(tb(np.stack([sx * leg(y), y, sz * leg(y)], 1), np.linspace(.17, .07, 26), 5), IR, "far")
        for y0 in np.arange(0, 8.2, .55):
            y1 = y0 + .55
            for u, v in ((-1, 1), (1, -1)):
                T(tb([[u * leg(y0), y0, leg(y0)], [v * leg(y1), y1, leg(y1)]], .035, 4), IR, "far") if y0 > 2.2 else None
            T(tb([[sx * leg(y0), y0, leg(y0)], [sx * leg(y0) * .72, y1, leg(y1)]], .035, 4), IR, "far")
    a = np.linspace(0, np.pi, 24); T(tb(np.stack([np.cos(a) * 1.55, np.sin(a) * 1.75, 0 * a + 2.0], 1), .09, 6), IR, "far")
    for y, s in ((2.2, 1.3), (4.4, .72), (8.4, .55)):
        T(far_box(2 * leg(y) * 1.12, .20, 2 * leg(y) * 1.12, (0, y, 0)), IR, "far")
    T(lathe([(.30, 8.4), (.24, 8.9), (.06, 9.1), (.03, 10.4), (0, 10.4)], 10), IR, "far"); T(sphere((0, 10.5, 0), .10, 8, 6), "#ffe9a8", "glow")
    for k in range(70):
        y = rng.uniform(.3, 8.6); s = rng.choice([-1, 1]); T(sphere((s * leg(y) * rng.uniform(.75, 1), y, leg(y) + .12), .04, 6, 4), "#ffe9a8", "glow")
    for k in range(30):
        bush((rng.uniform(-9, 9), -.4, rng.uniform(-18, -13)), rng.uniform(.8, 1.4), cols=("#8fc48a", "#a8d89a", "#7ab488", "#bce0a0"), dense=6, leaf=.3, cls="far")
    # flower cart
    q = local((3.0, G, -1.55), -.72); q(box(1.25, .40, .62, (0, .62, 0), .01), "#8fc8f0"); q(box(1.31, .05, .68, (0, .82, 0), .01), W); [q(tb([[x, .8, z], [x, 1.75, z]], .02, 6), W) for x in (-.6, .6) for z in (-.29, .29)]; awning(q, 1.4, 1.95, -.36, .74, "#ffb0c8", W, 8); q(tb([[.62, .55, 0], [.95, .62, 0]], .022, 6), "#c98a50")
    for x in (-.36, .36):
        for z in (.35,):
            q(tb(np.stack([x + np.sin(np.linspace(0, 2 * np.pi, 28)) * .28, .28 + np.cos(np.linspace(0, 2 * np.pi, 28)) * .28, 0 * np.linspace(0, 1, 28) + z], 1), .022, 7, True), GOLD, "gold"); [q(tb([[x, .28, z], [x + np.sin(a) * .28, .28 + np.cos(a) * .28, z]], .010, 5), GOLD, "gold") for a in np.arange(8) * np.pi / 4]
    base = np.array([3.0, G, -1.55]); cy, sy = np.cos(-.72), np.sin(-.72)
    for i, x in enumerate((-.45, -.15, .15, .45)):
        for z in (-.13, .15):
            q(lathe([(0, 0), (.10, 0), (.13, .20), (0, .20)], 16), "#d8dcea", off=(x, .84, z)); at = base + [x * cy + z * sy, 0, -x * sy + z * cy]; c = ("#ff6f98", "#ffd06a", "#fff4f8", "#b898f0", "#ff9cc4")[(i + (z > 0) * 2) % 5]
            for k in range(9):
                bloom(at + [np.sin(k * 2.4) * .12 * (k / 9) ** .5, 1.13 + .07 * (1 - k / 9) + (.0 if z > 0 else .10), np.cos(k * 2.4) * .12 * (k / 9) ** .5], .06, c, (np.sin(k * 2.4) * .6, 1, .8))
    # advertising column, lamp posts, tables
    q = local((-2.0, G, -4.6)); q(lathe([(0, 0), (.36, 0), (.36, .25), (.30, .30), (.30, 2.0), (.40, 2.05), (.40, 2.16), (.30, 2.24), (.20, 2.5), (.04, 2.66), (.03, 2.8), (0, 2.8)], 28), "#3f8a6a"); q(lathe([(.305, .4), (.305, 1.9)], 28), "#fff0d8"); 
    for k, c in enumerate(("#ff7fa8", "#ffc45c", "#8ab0f0")):
        a = -.7 + .8 * k; q(box(.30, .8, .012, (0, 1.15, .32), .003), c, turn=a); q(slab(star2d(.09)[::2], .012), W, turn=a, off=(np.sin(a) * .33, 1.3, np.cos(a) * .33))
    for x, z in ((-2.35, -1.7), (1.75, -4.1)):
        q = local((x, G, z)); q(lathe([(0, 0), (.15, 0), (.15, .08), (.07, .18), (.04, .35), (.03, 2.25), (0, 2.25)], 16), "#3a5a5a"); [q(tb([[0, 2.0, 0], [s * .22, 2.10, 0], [s * .30, 2.24, 0]], .018, 6), "#3a5a5a") for s in (1, -1)]; [q(sphere((s * .30, 2.36, 0), .12, 16, 11), "#ffe9b8", "glow") for s in (1, -1)]; q(sphere((0, 2.44, 0), .14, 16, 11), "#ffe9b8", "glow")
    bistro((-3.35, G, -1.25), .3); bistro((-1.75, G, -2.95), -.2, "#8fd0c4")
    lights_on((-2.9, 3.2, -2.6), (2.9, 3.3, -2.6), .5, 22, ("#fff0c0",), .035); lights_on((-2.6, 3.7, -4.2), (2.6, 3.8, -4.2), .5, 20, ("#fff0c0", "#ffd0dc"), .035)
    return [("AREA", (-2.8, 5.0, 3.4), -.6, 250, (1, .92, .86), 2.2)], [((-2.35, 2.2, -1.4), 24, (1, .78, .5), .12), ((1.75, 2.2, -3.7), 24, (1, .78, .5), .12), ((-2.6, 1.0, -2.3), 14, (1, .78, .5), .2), ((2.6, 1.0, -2.4), 14, (1, .82, .6), .2)]


# ---------------------------------------------------------------- Glamour World: the beach
def parasol(at, h, r, a, b, tilt=.18):
    q = local(at); n, m = 48, 9; u, v = np.meshgrid(np.linspace(0, 2 * np.pi, n), np.linspace(0, 1, m), indexing="ij"); rr = r * np.sin(v * np.pi / 2); y = h - r * .62 * (1 - np.cos(v * np.pi / 2)) - .02 * np.cos(u * 8) * v; P = np.stack([np.sin(u) * rr, y, np.cos(u) * rr], -1).reshape(-1, 3); k = (np.floor(u.ravel() / (2 * np.pi) * 8 + 1e-6) % 2)
    q(tb([[0, 0, 0], [0, h + .05, 0]], .022, 8), W2 if False else "#fffaf4", tilt=tilt); q((P, grid_tris(n, m)), blend(a, b, k), face=(0, 1, 0), tilt=tilt); q((P - [0, .008, 0], grid_tris(n, m)), blend(shade(a, .85), shade(b, .85), k), face=(0, -1, 0), tilt=tilt); q(sphere((0, h + .05, 0), .04, 10, 7), GOLD, "gold", tilt=tilt)


def lounger(at, yaw, col, stripe):
    q = local(at, yaw)
    for k in range(12):
        z = -.05 + .11 * k; q(box(.60, .06, .108, (0, .30, z)), (col, stripe)[k % 2])
    for k in range(7):
        t = k / 6; q(box(.60, .06, .13, (0, .32 + .50 * t, -.10 - .28 * t)), (stripe, col)[k % 2])
    [q(tb([[x, .27, -.1], [x, .27, 1.22]], .025, 7), "#fffaf4") for x in (-.32, .32)]; [q(tb([[x, .27, z], [x, 0, z]], .025, 7), "#fffaf4") for x in (-.32, .32) for z in (0, 1.1)]; [q(tb([[x, .27, -.08], [x, .85, -.40]], .025, 7), "#fffaf4") for x in (-.32, .32)]; q(soft((0, .80, -.28), (.22, .10, .07), .5), "#ffffff")


def beach():
    dais(("#fff0dc", "#ffdcc0"), "#ffffff", "matte"); W = "#fffaf4"
    # the sea, shading out to the horizon, with foam along the shore
    x, t = np.meshgrid(np.linspace(-26, 26, 150), np.linspace(0, 1, 70) ** 2.2, indexing="ij"); shore = -4.3 + .35 * np.sin(x * .8) + .18 * np.sin(x * 2.1 + 1); z = shore - t * 34; f = np.sin(x * 3.1 + 2 * np.sin(z * 1.7)) + np.sin(z * 4.3 + 1.7 * np.sin(x * 1.7)); foam = np.exp(-((z - shore) / .16) ** 2) + .8 * np.exp(-((z - shore + .7 + .1 * np.sin(x * 3)) / .10) ** 2) + .55 * np.exp(-(f / .22) ** 2) * np.exp(-t * 3)
    c = blend("#8fe8e0", "#2f9ce0", (t ** .5).ravel()); k = np.clip(foam, 0, 1).ravel()[:, None]; add((np.stack([x, G + .012 + .01 * np.sin(z * 3), z], -1).reshape(-1, 3), grid_tris(150, 70)), c * (1 - k) + rgb("#ffffff") * k, "far", face=(0, 1, 0))
    # striped changing huts
    for x, z, yaw, c in ((-4.3, -3.1, .55, "#ff8fb4"), (-3.15, -3.9, .35, "#6fc8f0"), (3.3, -3.9, -.35, "#ffc85c"), (4.4, -3.1, -.55, "#8fd8b0")):
        q = local((x, G, z), yaw); w, h = 1.0, 1.7
        for k in range(8):
            q(box(w / 8, h, .9, (-w / 2 + w / 8 * (k + .5), h / 2 + .08, 0)), (c, W)[k % 2])
        q(slab([[-w / 2, 0], [w / 2, 0], [0, .46]], .9), W, off=(0, h + .08, 0)); L = np.hypot(.5, .46) + .14; [q(box(L, .06, 1.08, (0, 0, 0), .01), shade(c, .92), off=(s * .29, h + .31, 0), tilt=-s * np.arctan2(.46, .5)) for s in (1, -1)]
        q(box(.50, 1.2, .04, (0, .70, .46), .008), shade(c, .85)); q(slab(heart2d(.08)[::2], .03), W, off=(0, 1.02, .49)); q(sphere((.17, .68, .49), .025, 8, 6), GOLD, "gold"); q(slab(star2d(.10)[::2], .03), W, off=(0, h + .26, .46)); q(box(.7, .08, .3, (0, .04, .58), .01), "#e0b080")
    parasol((-2.55, G, -2.45), 2.05, 1.0, "#ff7fa8", W, .14); parasol((2.75, G, -2.2), 2.15, 1.05, "#6fc8f0", W, -.14); lounger((-3.25, G, -2.2), .75, "#ffb4cc", W); lounger((3.4, G, -2.05), -.75, "#a8dcf4", W)
    for x, z, h, l, s in ((-5.2, -3.6, 4.4, .9, 1), (5.3, -3.8, 4.6, -.9, 2), (-5.9, -2.2, 3.4, .6, 3), (5.9, -2.2, 3.5, -.6, 4)):
        gr.palm((x, G, z), h, l, "matte", 1.25, 12, s)
    # surfboards in the sand
    for x, z, c, d, t in ((-1.95, -3.65, "#ff9ac0", "#ffe07a", .10), (-1.55, -3.8, "#7fd0f0", "#fff6ea", -.03), (1.9, -3.7, "#ffb85c", "#ff7fa0", -.10)):
        y = np.linspace(-1, 1, 30); o = np.r_[np.c_[.23 * np.sqrt(np.clip(1 - y ** 2, 0, 1)) ** .8, y * .98], np.c_[-.23 * np.sqrt(np.clip(1 - y[::-1] ** 2, 0, 1)) ** .8, y[::-1] * .98][1:-1]]; add(slab(o, .05), c, at=(x, .82, z), tilt=t); add(box(.05, 1.8, .06, (0, 0, 0)), d, at=(x, .82, z), tilt=t); [add(sphere((0, .45 - .22 * k, .02), .07 - .01 * k, 12, 7, (1, 1, .25)), d, at=(x, .82, z + .015), tilt=t) for k in range(4)]
    # sandcastle
    q = local((-2.05, G, -1.35), .2); S = "#f0c890"; q(soft((0, .05, 0), (.52, .09, .42), .5), S); q(box(.48, .24, .36, (0, .22, 0), .01), S)
    for x, z, h in ((-.28, .2, .36), (.28, .2, .36), (-.28, -.2, .42), (.28, -.2, .42), (0, 0, .62)):
        q(lathe([(0, .08), (.11, .08), (.095, h), (0, h)], 18), S, off=(x, 0, z)); [q(box(.035, .05, .035, (x + np.sin(a) * .08, h + .02, z + np.cos(a) * .08)), S) for a in np.arange(6) * np.pi / 3]
    q(tb([[0, .6, 0], [0, .92, 0]], .008, 5), "#c98a50"); q(slab([[0, 0], [.2, .06], [0, .12]], .01), "#ff5f8a", off=(0, .80, 0)); q(slab(np.c_[np.cos(np.linspace(0, np.pi, 10)) * .06, np.sin(np.linspace(0, np.pi, 10)) * .10], .02), shade(S, .55), off=(0, .10, .185))
    q(lathe([(0, 0), (.10, 0), (.14, .22), (.12, .21), (0, .18)], 18), "#ff5f8a", off=(.70, 0, .22)); q(tb([[.57, .2, .22], [.60, .33, .22], [.70, .38, .22], [.80, .33, .22], [.83, .2, .22]], .010, 5), W)
    # beach ball, cooler basket, shells and starfish
    p, t = sphere((0, 0, 0), .27, 36, 20); a = np.arctan2(p[:, 0], p[:, 2]); cc = np.array([rgb(c) for c in ("#ff6f98", W, "#ffd35c", W, "#6fc8f0", W)])[(np.floor((a + np.pi) / (2 * np.pi) * 6 + 1e-6).astype(int)) % 6]; add((p, t), cc, at=(2.15, G + .27, -1.35), tilt=.5)
    q = local((3.75, G, -.9), -.4); q(box(.58, .30, .38, (0, .16, 0), .02), "#e0b070"); q(soft((0, .33, 0), (.30, .04, .20), .3), "#ff8fb0"); q(tb([[-.27, .3, 0], [-.22, .56, 0], [.22, .56, 0], [.27, .3, 0]], .02, 7), "#c98a50")
    for k in range(22):
        s = (1, -1)[k % 2]; at = (s * rng.uniform(1.9, 4.6), G + .02, rng.uniform(-3.6, .3)); c = ("#ff9a8a", "#ffc0d8", "#fff0e0", "#ffb85c")[k % 4]
        if k % 3 == 0:
            pt, tr = slab(star2d(.10, .45)[::2], .035); add((pt[:, [0, 2, 1]], tr), c, at=at, yaw=k)
        else:
            shell((at[0], G, at[2]), rng.uniform(.07, .12), "#fff4ea", c, rng.uniform(-.5, .5), -.7, False)
    # picnic blanket corner, ice-cream stand
    q = local((1.75, G, -5.6 + 2.6), 0)
    # lighthouse, islands, sails, clouds
    q = local((-7.5, -.3, -17)); q(sphere((0, -.3, 0), 2.4, 18, 10, (1.6, .5, 1)), "#8fb878", "far")
    for k in range(5):
        r0, r1 = .62 - .06 * k, .56 - .06 * k; q(lathe([(r0, .6 + .75 * k), (r1, 1.35 + .75 * k)], 20), ("#ff6f88", W)[k % 2], "far")
    q(lathe([(.45, 4.35), (.45, 4.45), (0, 4.45)], 20), W, "far"); q(lathe([(.24, 4.45), (.24, 4.95), (0, 4.95)], 14), "#ffe9a0", "glow"); q(lathe([(.36, 4.95), (0, 5.4)], 16), "#ff6f88", "far")
    for x, z, r in ((8, -24, 3.2), (12, -26, 4.2), (4.6, -28, 2.4)):
        add(sphere((x, -.5, z), r, 18, 10, (1.7, .55, 1)), "#8fb8a8", "far")
    for x, z, s, c in ((-2.6, -15, 1.0, "#ff8fb4"), (3.6, -13, .85, "#ffd35c"), (1.2, -22, .9, W)):
        q = local((x, G, z)); q(slab(np.array([[-.75, .35], [.8, .35], [.5, 0], [-.55, 0]]) * s, .3 * s), W, "far"); q(tb([[0, .3 * s, 0], [0, 2.3 * s, 0]], .03, 5), "#c98a50", "far"); q(slab(np.array([[.05, .5], [.85, .5], [.05, 2.25]]) * s, .03), c, "far"); q(slab(np.array([[-.05, .5], [-.62, .5], [-.05, 1.9]]) * s, .03), W, "far")
    for k, (x, y, z, s) in enumerate(((-8, 6.0, -26, 1.6), (1, 7.4, -28, 1.9), (9, 5.4, -25, 1.5), (-2.5, 4.3, -27, 1.0))):
        gr.cloud((x, y, z), s, "#ffffff", k)
    # bunting between the huts
    for a, b in (((-2.9, 2.35, -3.2), (2.9, 2.35, -3.2)),):
        c = swag(np.array(a), np.array(b), .16, 0, 24); add(tb(c, .008, 4), W)
        for k in range(1, 23):
            add(slab([[-.10, 0], [.10, 0], [0, -.20]], .01), RAINBOW[k % 6], at=c[k])
    return [("AREA", (-3.0, 6.0, 3.6), -.6, 330, (1, .95, .86), 2.0)], [((-3.2, 1.6, -1.6), 10, (1, .9, .85), .5), ((3.2, 1.6, -1.6), 10, (1, .92, .9), .5)]


# ---------------------------------------------------------------- Glamour World: the Hollywood dressing room
def trophy(at, s=1.0):
    q = local(at); q(lathe([(0, 0), (.09, 0), (.09, .06), (.05, .08), (0, .08)], 18), INK, scale=s); q(lathe([(.02, .08), (.03, .16), (.018, .22), (0, .22)], 14), GOLD, "gold", scale=s); q(slab(star2d(.10)[::2] * s, .035 * s), GOLD, "gold", off=(0, .30 * s, 0))


def dressing():
    dais(("#e84a6a", "#b82848")); Z, H = -4.2, 4.7; WALL, TRIM, RED = "#f4c8c0", "#fff2e2", "#b01f3f"
    add(box(10.2, H, .1, (0, G + H / 2, Z - .06)), WALL); [add(box(.1, H, 7, (s * 4.9, G + H / 2, Z + 3.4)), WALL) for s in (1, -1)]
    add(box(10.2, .9, .05, (0, G + .45, Z)), "#8a3050"); add(box(10.2, .06, .09, (0, G + .92, Z + .02), .01), GOLD, "gold"); add(box(10.2, .22, .2, (0, G + H, Z + .08), .03), TRIM)
    for x in np.arange(-4.6, 4.7, .92):  # deco fans on the paper
        for y in (1.45, 2.35, 3.25, 4.15):
            for r in (.20, .30, .40):
                a = np.linspace(0, np.pi, 14); add(tb(np.stack([x + np.cos(a) * r, G + y + np.sin(a) * r, 0 * a + Z + .004], 1), .010, 4), GOLD, "gold")
    # vanity with a mirror full of bulbs
    q = local((0, G, Z + .42)); q(box(2.5, .09, .72, (0, .80, 0), .02), TRIM)
    for s in (1, -1):
        q(box(.62, .74, .60, (s * .90, .40, 0), .02), TRIM); [q(box(.52, .19, .02, (s * .90, .20 + .225 * k, .31), .006), "#ffd4cc") for k in range(3)]; [q(sphere((s * .90, .20 + .225 * k, .34), .028, 9, 7), GOLD, "gold") for k in range(3)]; [q(lathe([(0, 0), (.04, 0), (.05, .05), (0, .05)], 10), GOLD, "gold", off=(s * .90 + e, 0, .2)) for e in (-.24, .24)]
    a = np.linspace(np.pi, 0, 24); ol = np.r_[[[-1.12, 0]], np.c_[np.cos(a) * 1.12, 1.55 + np.sin(a) * .72], [[1.12, 0]]]; m = slab(ol, .03); p = m[0]; q(m, blend("#e8a8a0", "#f4c0bc", np.clip(p[:, 1] / 2.2, 0, 1)), off=(0, .86, -.30)); q(tb(np.c_[ol, 0 * ol[:, :1]], .085, 10, True), GOLD, "gold", off=(0, .86, -.27))
    [q(slab(np.array(o_), .008), "#fcd8d0", off=(0, .86, -.282)) for o_ in ([[-.80, .55], [-.60, .55], [-.10, 1.85], [-.30, 1.85]], [[-.48, .55], [-.40, .55], [.10, 1.85], [.02, 1.85]])]
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ol, axis=0), axis=1))]; [q(sphere((np.interp(e, d, ol[:, 0]), .86 + np.interp(e, d, ol[:, 1]), -.17), .072, 14, 10), "#fff0cc", "glow") for e in np.linspace(.18, d[-1] - .18, 19)]
    q(slab(star2d(.26)[::2], .07), GOLD, "gold", off=(0, 3.28, -.22)); sign("STAR", .20, "#ffffff", (0, G + 3.0, Z + .26), cls="matte") if False else None
    for k in range(9):
        gr.perfume((-1.02 + .13 * k if k < 4 else .45 + .13 * (k - 4), G + .845, Z + .30 + .10 * (k % 2)), RAINBOW[k % 6], 1.5, k)
    for k in range(5):
        q(lathe([(0, 0), (.018, 0), (.018, .05), (.014, .05), (.014, .08), (.004, .10), (0, .10)], 10), ("#ff2f5a", "#c82850", "#ff7fa0")[k % 3], off=(-.40 + .07 * k, .845, .22))
    q(sphere((.18, .90, .18), .085, 14, 9, (1, .75, 1)), "#ffd0dc"); q(lathe([(0, .845), (.10, .845), (.11, .89), (0, .885)], 18), GOLD, "gold", off=(.18, 0, .18)); gr.bouquet((-1.0, G + .845, Z + .30), .85, ("#e8304f", "#ff7f98", "#fff0ea"), 15, "#ffffff", 3) if False else None
    q(soft((0, .50, .72), (.34, .09, .24), .35), "#ff8fa8"); q(lathe([(0, 0), (.24, 0), (.06, .06), (.05, .34), (.22, .42), (0, .42)], 22), GOLD, "gold", off=(0, 0, .72))
    # velvet curtains at both sides
    for s in (1, -1):
        for x0, x1, zz in ((4.8, 3.35, .20), (1.62, 2.35, .22)):
            dd = drape(s * x0, s * x1, G, G + 4.4, Z + zz, 7 if x0 > 3 else 4, .30, .08, .40); add(dd, blend(shade(RED, .62), "#e0405e", (dd[0][:, 2] - (Z + zz - .08)) / .16), face=(0, 0, 1))
        sw = np.linspace(0, 1, 40); 
        for k in range(3):
            u, v = np.meshgrid(np.linspace(0, 1, 30), np.linspace(0, 1, 8), indexing="ij"); x = s * (1.55 + 3.3 * u); y = G + 4.45 - .16 * k - (.55 - .1 * k) * 4 * u * (1 - u) * (.35 + .65 * v) - .12 * v; add((np.stack([x, y, Z + .34 + .03 * k + .03 * np.sin(v * 9)], -1).reshape(-1, 3), grid_tris(30, 8)), blend("#e0405e", shade(RED, .7), v.ravel()), face=(0, 0, 1)); add(tb(np.stack([x[:, -1], y[:, -1], 0 * x[:, -1] + Z + .37 + .03 * k], 1), .022, 5), GOLD, "gold")
    # costume rail
    b = local((-3.3, G, -2.35), .62); b(tb([[-1.0, .06, 0], [-1.0, 1.75, 0], [-.9, 1.86, 0], [.9, 1.86, 0], [1.0, 1.75, 0], [1.0, .06, 0]], .026, 8), GOLD, "gold"); [b(tb([[x, .06, -.3], [x, .06, .3]], .024, 8), GOLD, "gold") for x in (-1, 1)]; [b(sphere((x, .035, z), .04, 9, 7), INK) for x in (-1, 1) for z in (-.3, .3)]
    cx, sx = np.cos(.62), np.sin(.62)
    for k, (c1, c2) in enumerate((("#e8304f", "#ff6f88"), ("#f0d8a0", "#fff0cc"), ("#2f2a48", "#4a4478"), ("#8fd0e8", "#d0f0ff"), ("#ff9cc0", "#ffd4e4"), ("#6a3aa0", "#a878e0"))):
        x = -.78 + .31 * k; gr.gown(np.array([-3.3, G + 1.80, -2.35]) + [x * cx, 0, -x * sx], c1, c2, .62 + 1.25, 1.42, .27)
    # painted screen with a feather boa
    for k in range(3):
        b = local((2.35 + .60 * k, G, -3.25 + .20 * (k % 2) + .28 * k), -.75 + (.5 if k % 2 else -.1)); o = np.r_[[[-.34, 0], [.34, 0]], np.c_[np.cos(np.linspace(0, np.pi, 16)) * .34, 1.75 + .24 * np.sin(np.linspace(0, np.pi, 16))]]; b(slab(o, .04), "#ffe2c8", off=(0, .06, 0)); b(tb(np.c_[o, np.full(len(o), .02)], .025, 6, True), GOLD, "gold", off=(0, .06, 0)); [b(slab(star2d(.10 - .02 * (e % 2))[::2], .015), ("#e8405f", GOLD)[e % 2], off=(.12 * np.sin(e * 2.1), .45 + .30 * e, .03)) for e in range(5)]
    c = np.array([[2.2, 1.78, -3.05], [2.35, 1.95, -3.1], [2.6, 1.86, -2.95], [2.75, 1.4, -2.85], [2.82, .95, -2.8], [2.78, .55, -2.75]]); t = np.linspace(0, 5, 60); P = np.stack([np.interp(t, np.arange(6), c[:, i]) for i in range(3)], 1); add(tb(P, .07, 8), "#ff6f98"); leaves(np.repeat(P, 9, 0) + rng.normal(0, .05, (540, 3)), rng.normal(size=(540, 3)) + [0, 0, .6], .09, ("#ff6f98", "#ff9cb8", "#ffb8cc"))
    # director's chair with a star, trunk, hatboxes, trophies, roses
    b = local((3.15, G, -1.35), -.65); WD = "#c98a50"
    for z in (-.22, .22):
        b(tb([[-.27, 0, z], [.27, .52, z]], .02, 6), WD); b(tb([[.27, 0, z], [-.27, .52, z]], .02, 6), WD)
    for x in (-.29, .29):
        b(tb([[x, .52, -.24], [x, 1.18, -.27]], .022, 6), WD); b(box(.06, .035, .52, (x, .78, 0), .008), WD); b(tb([[x, .52, .22], [x, .78, .22]], .02, 6), WD)
    b(soft((0, .53, 0), (.29, .025, .25), .3), "#e8405f"); b(box(.58, .24, .025, (0, 1.03, -.26), .004), "#e8405f"); b(slab(star2d(.085)[::2], .012), "#fff6e0", off=(0, 1.03, -.24))
    b = local((-2.05, G, -2.95), .25); b(box(.80, .42, .46, (0, .21, 0), .015), "#a8623c"); [b(box(.05, .44, .48, (x, .21, 0), .004), GOLD, "gold") for x in (-.36, 0, .36)]; gr.hatbox((-2.12, G + .42, -2.95), .22, .22, "#ffb8c8", "#ffffff"); gr.hatbox((-2.10, G + .67, -2.95), .17, .18, "#ffffff", "#ff8fa8")
    b = local((2.0, G, -3.0)); b(lathe([(0, 0), (.20, 0), (.05, .07), (.04, .62), (.26, .68), (.26, .72), (0, .72)], 26), TRIM); [trophy((2.0 + dx, G + .72, -3.0 + dz), 1.1) for dx, dz in ((-.12, 0), (.12, .05))]
    for x, z, s in ((1.55, -3.05, .9), (-1.5, -3.15, .9), (-4.1, -1.15, 1.1), (4.15, -1.9, 1.1)):
        q = local((x, G, z)); q(lathe([(0, 0), (.10 * s, 0), (.16 * s, .26 * s), (.13 * s, .36 * s), (.17 * s, .42 * s), (0, .38 * s)], 20), TRIM); [bloom(np.array([x, G, z]) + s * np.array([np.sin(k * 2.4) * .24 * (k / 24) ** .5, .66 - .20 * (k / 24), np.cos(k * 2.4) * .24 * (k / 24) ** .5]), .085 * s, ("#e8304f", "#ff7f98", "#fff0ea")[k % 3 if z < -2 else 0], (np.sin(k * 2.4) * .8 * (k / 24), 1, .5 + .6 * np.cos(k * 2.4))) for k in range(24)]; leaves(np.array([[x + np.sin(k) * .24 * s, G + .46 * s + .05 * (k % 3), z + np.cos(k) * .24 * s] for k in range(24)]), np.array([[np.sin(k), .3, np.cos(k)] for k in range(24)]), .10 * s, rooms.GREENS)
    gr.chandelier((0, 3.55, -1.9), .62, 2, 1.6)
    for s in (1, -1):  # framed portraits of old films: a rose, a moon
        add(box(.62, .80, .04, (s * 4.0 if False else s * 2.95, G + 2.7, Z + .03)), "#5a2440") if False else None
    return [("AREA", (-2.4, 3.6, 3.2), -.6, 190, (1, .9, .82), 1.8)], [((0, 2.0, -3.2), 60, (1, .80, .58), .6), ((0, 3.4, -1.6), 40, (1, .82, .62), .4), ((-3.2, 2.6, -1.6), 22, (1, .82, .7), .4), ((3.2, 2.6, -1.6), 22, (1, .82, .7), .4)]


# ---------------------------------------------------------------- Fashion District: the 2004 bedroom
def teen():
    dais(("#ff9cd0", "#ffc0e4"), None); Z, H = -4.2, 4.6; WALL, WALL2, TRIM = "#b8a0f0", "#ff9ccc", "#fff6fc"; ICE = ("#ff6fb8", "#ffb84a", "#6fd8f0", "#b0e05a", "#a878f0", "#ff7f7f")
    for r0, y in ((1.56, -.035), (1.86, -.10)):  # shag rug
        for a in np.arange(0, 2 * np.pi, .07):
            add(sphere((np.sin(a) * r0, y, np.cos(a) * r0), .055, 7, 5, (1, .8, 1)), ("#ff8ac8", "#ffb8e0")[int(a / .07) % 2])
    [add(box(x1 - x0, y1 - y0, .1, ((x0 + x1) / 2, G + (y0 + y1) / 2, Z - .06)), WALL) for x0, x1, y0, y1 in ((-5.1, -.96, 0, H), (.96, 5.1, 0, H), (-.96, .96, 0, 1.58), (-.96, .96, 3.32, H))]; [add(box(.1, H, 7, (s * 4.9, G + H / 2, Z + 3.4)), WALL2) for s in (1, -1)]; add(box(10.2, .20, .06, (0, G + .10, Z + .02), .01), TRIM); add(box(10.2, .16, .14, (0, G + H, Z + .05), .03), TRIM)
    for k in range(30):  # big wall flowers in a painted band
        x = -4.6 + .335 * k; c = ICE[k % 6]; y = G + 1.12 + .05 * (k % 2); [add(sphere((x + np.sin(e * 1.2566) * .07, y + np.cos(e * 1.2566) * .07, Z + .003), .052, 10, 6, (1, 1, .2)), "#ffffff" if k % 2 else c) for e in range(5)]; add(sphere((x, y, Z + .012), .04, 9, 6, (1, 1, .3)), "#ffd84a")
    # window with a view and butterfly bulbs
    q = local((0, G + 2.45, Z + .03)); [q(box(.12, .02 + .0, .01, (0, 0, 0)), TRIM) if False else None]
    g = np.random.default_rng(4)
    for k in range(13):
        x = -.88 + .147 * k; h = g.uniform(.35, .95); q(box(.14, h, .015, (x, -.85 + h / 2, -.12)), ("#3a2c90", "#4a34a8", "#33267c")[k % 3]); [q(box(.022, .03, .01, (x - .035 + .035 * (j % 3), -.80 + .07 * j, -.108)), ("#ffe08a", "#ff9ad0", "#9ae8ff")[j % 3], "glow") for j in range(int(h / .075)) if g.random() < .6]
    q(tb([[-.98, -.88, .03], [.98, -.88, .03], [.98, .88, .03], [-.98, .88, .03]], .06, 8, True), TRIM); q(box(.05, 1.7, .05, (0, 0, .03)), TRIM); q(box(1.9, .05, .05, (0, 0, .03)), TRIM); q(box(2.2, .07, .30, (0, -.96, .12), .012), TRIM)
    for s in (1, -1):
        d = drape(s * 1.42, s * .80, G + 1.35, G + 3.55, Z + .18, 5, .25, .05, .35); add(d, blend("#ff5fb0", "#ffa8dc", (d[0][:, 2] - Z - .13) / .1), face=(0, 0, 1))
    add(tb([[-1.5, G + 3.56, Z + .18], [1.5, G + 3.56, Z + .18]], .035, 8), "#ffd84a"); lights_on((-3.9, 3.95, Z + .15), (0, 3.95, Z + .15), .22, 14, ICE, .034, TRIM); lights_on((0, 3.95, Z + .15), (3.9, 3.95, Z + .15), .22, 14, ICE, .034, TRIM)
    # bed heaped with cushions under a canopy of net
    b = local((-3.15, G, -2.65), .72); [b(tb([[x, 0, z], [x, h, z]], .035, 8), "#e8d8ff") for x in (-.68, .68) for z, h in ((-.95, 1.45), (.95, .75))]; b(tb(np.stack([-np.cos(np.linspace(0, np.pi, 20)) * .68, 1.0 + .55 * np.sin(np.linspace(0, np.pi, 20)), np.full(20, -.95)], 1), .035, 8), "#e8d8ff"); b(slab(heart2d(.27)[::2], .06), "#ff5fb0", off=(0, 1.08, -.95)); [b(tb([[x, .5, -.95], [x, 1.0 + .5 * np.sqrt(max(0, 1 - (x / .68) ** 2)), -.95]], .018, 6), "#e8d8ff") for x in (-.42, .42)]
    b(soft((0, .34, 0), (.66, .13, .94), .2), TRIM); b(soft((0, .52, .12), (.72, .13, .86), .28), "#ff7ac0")
    for i in range(5):
        for j in range(6):
            b(sphere((-.52 + .26 * i, .66, -.48 + .27 * j), .05, 10, 6, (1, .25, 1)), "#fff0fa" if (i + j) % 2 else "#ffd84a")
    for x, z, c, r in ((-.34, -.68, "#a878f0", .22), (.32, -.70, "#6fd8f0", .22), (0, -.52, "#ffe07a", .18), (.30, -.42, "#ffffff", .13), (-.32, -.40, "#ff9ad4", .14)):
        b(soft((x, .82, z), (r, .17, .09), .55), c) if r > .15 else [b(sphere((x + rng.normal(0, .03), .78 + rng.normal(0, .03), z + rng.normal(0, .03)), r * .8, 10, 8), c) for _ in range(6)]
    # desk with the see-through computer
    b = local((2.95, G, -2.85), -.62); b(box(1.75, .07, .72, (0, .74, 0), .02), TRIM); b(box(.46, .68, .62, (.60, .36, 0), .015), "#ffb0dc"); [b(box(.38, .17, .02, (.60, .17 + .21 * k, .32), .006), TRIM) for k in range(3)]; [b(slab(heart2d(.03)[::2], .02), "#ff5fb0", off=(.60, .17 + .21 * k, .34)) for k in range(3)]; b(box(.07, .72, .62, (-.80, .36, 0), .01), TRIM)
    b(soft((-.18, 1.08, -.10), (.30, .27, .25), .38, .12), "#3fc8d8"); b(soft((-.18, 1.10, .09), (.29, .255, .09), .22), "#f4fbff"); b(box(.44, .34, .02, (-.18, 1.11, .175), .004), "#5a8cff", "glow"); b(box(.44, .035, .012, (-.18, 1.265, .188)), "#ff5fb0", "glow"); b(box(.16, .10, .012, (-.25, 1.14, .188)), "#fff6fa", "glow"); b(box(.18, .13, .012, (-.09, 1.06, .190)), "#ffd0ec", "glow"); b(slab(heart2d(.035)[::2], .012), "#ff4fa8", "glow", off=(-.09, 1.06, .20)); b(soft((-.18, .80, -.05), (.18, .03, .16), .5), "#f4fbff")
    b(soft((-.18, .79, .26), (.25, .015, .085), .25), "#f4fbff"); [b(box(.026, .012, .02, (-.38 + .034 * i, .808, .21 + .032 * j)), "#c8e8f4") for i in range(12) for j in range(4)]; b(soft((.17, .795, .26), (.035, .02, .055), .7), "#3fc8d8")
    for k in range(9):
        b(box(.13, .012, .14, (.62, .785 + .014 * k, -.12), .002), ICE[k % 6])
    b(lathe([(0, .775), (.06, .775), (.065, .90), (.055, .90), (0, .86)], 14), "#ffd84a", off=(.42, 0, -.2)); [b(tb([[.42, .82, -.2], [.42 + .05 * np.sin(k * 1.3), 1.02, -.2 + .04 * np.cos(k * 1.3)]], .008, 5), ICE[k]) for k in range(6)]
    # inflatable chair
    b = local((3.45, G, -1.15), -.75)
    for y, r, R in ((.14, .14, .34), (.34, .12, .33)):
        b(tb(ring(R, y, 40), r, 12, True), "#ff8fd0")
    a = np.linspace(-2.2, 2.2, 30) + np.pi; [b(tb(np.stack([np.sin(a) * R, 0 * a + y - .10 * np.cos(a) * 0, np.cos(a) * R], 1), r, 12), "#ff8fd0") for y, r, R in ((.56, .11, .36), (.75, .10, .37))]; b(soft((0, .40, .02), (.28, .06, .28), .7), "#ffb8e4")
    # posters: original pop stars drawn with simple shapes
    for (x, y, w, h, c1, c2, kind) in ((-1.95, 2.75, .82, 1.08, "#ff5fa8", "#ffd84a", 0), (-2.95, 2.95, .66, .86, "#3fc8d8", "#ffffff", 1), (-2.85, 1.95, .7, .5, "#ffd84a", "#ff5fa8", 2), (2.0, 2.85, .80, 1.05, "#8a5ae0", "#ff9ad4", 3), (2.98, 2.85, .70, .90, "#ff8a4a", "#fff0a8", 0), (2.35, 1.86, .62, .46, "#6fd8f0", "#ffffff", 2)):
        q = local((x, G + y, Z + .008)); tl = rng.uniform(-.06, .06); put = lambda m, cc, cl="matte", off=(0, 0, 0): q(m, cc, cl, off=(off[0] * np.cos(tl) - off[1] * np.sin(tl), off[0] * np.sin(tl) + off[1] * np.cos(tl), off[2]), tilt=tl); put(box(w, h, .012), "#ffffff"); put(box(w - .06, h - .06, .012, (0, 0, .004)), c1)
        if kind == 0:
            put(slab(star2d(w * .42)[::2], .008), c2, off=(0, .08, .014)); put(slab(star2d(w * .27)[::2], .008), "#ffffff", off=(0, .08, .022)); put(slab(heart2d(w * .13)[::2], .008), c1, off=(0, .08, .030)); [put(slab(star2d(.05)[::2], .008), "#ffffff", off=(e * w * .36, h * .36, .016)) for e in (-1, 1)]; put(box(w * .7, .09, .008), "#ffffff", off=(0, -h * .38, .016)); put(box(w * .45, .04, .008), c2, off=(0, -h * .30, .016))
        elif kind == 1:
            [put(sphere((0, 0, 0), .085, 14, 8, (1, 1.15, .12)), ("#c98a62", "#f0c0a0", "#8a5a44")[j], off=(-.17 + .17 * j, .10 - .06 * (j % 2), .02)) for j in range(3)]; [put(slab([[-.09, -.26], [.09, -.26], [.05, 0], [-.05, 0]], .008), ICE[j], off=(-.17 + .17 * j, 0, .018)) for j in range(3)]; put(box(w * .7, .08, .008), c2, off=(0, h * .36, .016))
        elif kind == 2:
            [put(slab(heart2d(.08)[::2], .01), c2, off=(-.18 + .18 * j, .03 * (j % 2), .016)) for j in range(3)]
        else:
            [put(sphere((0, 0, 0), .17, 14, 8, (1, .75, .1)), c2, off=(s * .15, .12 * e, .018)) for s in (1, -1) for e in (1, -1)]; put(box(.03, .42, .012), "#ffffff", off=(0, .02, .022)); put(box(w * .7, .07, .008), "#ffffff", off=(0, -h * .38, .016))
        [put(box(.10, .045, .008), "#fff0a8", off=(s * (w / 2 - .05), h / 2 - .02, .016)) for s in (1, -1)]
    # shelf of discs and treasures, telephone, magazines
    b = local((-1.75, G, -3.75)); b(box(.60, 1.1, .36, (0, .55, 0), .012), TRIM); [b(box(.50, .28, .02, (0, .22 + .34 * k, .18)), "#8a6ad0") for k in range(3)]; [b(box(.028, .24, .16, (-.22 + .034 * j, .21 + .34 * k, .12)), shade(ICE[(j * 5 + k) % 6], .9 + .2 * (j % 2))) for k in range(3) for j in range(14)]
    b(soft((0, 1.16, 0), (.15, .05, .12), .4), "#ff5fb0"); b(tb([[-.16, 1.25, 0], [0, 1.28, 0], [.16, 1.25, 0]], .035, 8), "#ff8fcc"); b(lathe([(0, 1.205), (.06, 1.205), (.05, 1.225), (0, 1.225)], 16), "#ffffff", off=(0, 0, .02))
    for k in range(7):
        q = local((2.0 + .05 * np.sin(k * 3), G + .012 + .022 * k, -2.15), .3 * np.sin(k * 5)); q(box(.34, .02, .44, (0, 0, 0)), ICE[k % 6]); q(box(.30, .004, .08, (0, .012, -.15)), "#ffffff")
    # bead curtain at the left, glow stars above
    for k in range(9):
        z = -1.7 + .16 * k; [add(sphere((-4.75, 3.6 - .15 * j, z), .045, 8, 6), ICE[(j // 3 + k) % 6]) for j in range(24)]
    for k in range(22):
        add(slab(star2d(.06 + .03 * (k % 2))[::2], .012), "#e8ffc0", "glow", at=(rng.uniform(-4.4, 4.4), rng.uniform(3.4, 4.1), Z + .02), tilt=k)
    for x, y, r in ((-1.0, 3.5, .20), (1.15, 3.7, .16)):
        add(tb([[x, y, -2.4], [x, 5, -2.4]], .006, 4), TRIM); p, t = sphere((0, 0, 0), r, 16, 10); add((p, t), "#d8d0ff", "gold", at=(x, y, -2.4), flat=True)
    return [("AREA", (-2.4, 3.6, 3.2), -.6, 200, (1, .92, .95), 1.8)], [((0, 2.6, -2.8), 30, (.8, .75, 1), .5), ((-2.8, 2.8, -1.6), 30, (1, .8, .95), .5), ((2.8, 2.8, -1.6), 30, (1, .82, .92), .5), ((2.7, 1.2, -2.2), 8, (.6, .75, 1), .2)]


SEA = {"toward": (-.3, .8, .5), "shade": (.45, .55, .80), "light": (.7, .75, .7), "haze": (.16, .42, .62), "amount": .6, "below": 3.5}
WINTER = {"toward": (-.5, .5, .6), "shade": (.50, .52, .78), "light": (.75, .68, .62), "haze": (.62, .60, .88), "amount": .6, "below": 2.6}
PARIS = {"toward": (-.5, .5, .7), "shade": (.62, .58, .80), "light": (.62, .52, .44), "haze": (.95, .72, .80), "amount": .4, "below": 3.0}
SHORE = {"toward": (-.4, .7, .6), "shade": (.60, .66, .84), "light": (.50, .46, .38), "haze": (.70, .88, 1.0), "amount": .25, "below": 1.5}
PLACES = {
    "palace": (palace, dict(floor="#a8d8e0", world=((.40, .62, .82), .95), far=SEA)),
    "village": (village, dict(floor="#e8f0ff", world=((.48, .52, .82), .9), far=WINTER)),
    "library": (library, dict(floor="#a8684c", world=((.44, .34, .58), .8), far=rooms.DUSK)),
    "ballet": (ballet, dict(floor="#e8b890", world=((.82, .72, .78), .85))),
    "paris": (paris, dict(floor="#e8c8c0", world=((.72, .70, .92), .95), far=PARIS)),
    "beach": (beach, dict(floor="#ffe4b8", world=((.68, .80, 1.0), 1.1), far=SHORE)),
    "dressing": (dressing, dict(floor="#c86a6a", world=((.66, .48, .52), .85))),
    "teen": (teen, dict(floor="#e8b0d8", world=((.66, .56, .86), .9))),
}

if __name__ == "__main__":
    name = sys.argv[1]; fn, opts = PLACES[name]
    main(name, *(int(x) for x in sys.argv[2:]), build={name: fn}, **opts)
