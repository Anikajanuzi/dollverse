"""The six rooms of Monster Academy, built with the toolkit in rooms.py.
   python3 pipeline/monster_rooms.py <room> [samples]      rooms: see ROOMS at the end
Output: assets/sets/monster-<room>.glb, baked like the others."""
import sys

import numpy as np

import rooms
import sets
from places import books, candle, frame, openbook
from rooms import (G, INK, add, blend, box, bush, dais, disc, drape, far_box, heart2d, lathe, leaves, lights_on, local, main, neon, rgb, ring, shade, sign, soft, sphere, star2d, swag, tb)
from sets import arch_wall
from shapes import grid_tris
from spooky import bat2d, coffin2d, cut, ghost2d, moon2d

rng = np.random.default_rng(31)
SIL, VIO, LIL, MINT, PINK, BLACK, BONE, ORANGE = "#cfc8ea", "#5a3a9a", "#a98ae8", "#7dffb8", "#ff6fc0", "#2a1c44", "#f4ecdc", "#ff9a3c"
SLIME, PLUM, NIGHT, TRIM = "#52d890", "#43286e", "#33205e", "#8f6fd8"


# ---------------------------------------------------------------- shared pieces
def web(q, r, a0, a1, at, spokes=6, turns=5, col="#efe8ff", w=.007, cls="matte", sag=.16):
    """A cobweb hung in a corner: spokes from a point, threads slung between them."""
    A = np.linspace(a0, a1, spokes); L = r * (1 + .10 * np.cos(np.arange(spokes) * 2.3))
    for a, l in zip(A, L):
        q(tb([[0, 0, 0], [np.cos(a) * l, np.sin(a) * l, 0]], w, 5), col, cls, off=at)
    for k in range(1, turns + 1):
        t = (k / (turns + .3)) ** 1.15
        for i in range(spokes - 1):
            u = np.linspace(0, 1, 7); a = A[i] + (A[i + 1] - A[i]) * u; rr = (L[i] * (1 - u) + L[i + 1] * u) * t * (1 - sag * np.sin(u * np.pi)); q(tb(np.c_[np.cos(a) * rr, np.sin(a) * rr, 0 * u], w * .75, 4), col, cls, off=at)


def spider(q, at, s=1.0, col=BLACK, eye=MINT):
    at = np.array(at, float); q(sphere((0, 0, 0), .06 * s, 12, 9, (1, 1.1, .9)), col, off=at); q(sphere((0, -.075 * s, .02 * s), .038 * s, 10, 8), col, off=at)
    for k in (1, -1):
        q(sphere((k * .015 * s, -.082 * s, .055 * s), .011 * s, 7, 5), eye, "glow", off=at)
        for j in range(4):
            y = (j - 1.5) * .045 * s; q(tb([[k * .03 * s, y * .4, 0], [k * .11 * s, y + .03 * s, .03 * s], [k * .15 * s, y * 1.9 - .04 * s, 0]], .007 * s, 5), col, off=at)


def pumpkin(at, r, yaw=0.0, lit=True, col=ORANGE):
    q = local(at, yaw); a = np.linspace(-np.pi / 2, np.pi / 2, 14); q(lathe(np.c_[np.cos(a) ** .8 * r, r * .78 + np.sin(a) * r * .78], 48, 9, .16), col); q(tb([[0, r * 1.45, 0], [.02, r * 1.75, 0], [r * .22, r * 1.95, .02]], r * .10, 7), "#4c8a48")
    if lit:
        z = lambda x, y: np.sqrt(max(1 - (x / r) ** 2 - ((y - .78 * r) / (.82 * r)) ** 2, .05)) * r * .99
        for s in (1, -1):
            o = np.array([[s * .16, 1.02], [s * .52, 1.00], [s * .36, 1.30]]) * r; c = o.mean(0); q(cut(o - c, .03), "#ffe680", "glow", off=(c[0], c[1], z(*c) - .004))
        x = np.linspace(-.55, .55, 9); up = np.c_[x, .62 + .22 * x ** 2 / .3 + .06 * (np.arange(9) % 2)]; dn = np.c_[x[::-1] * .9, .42 + .34 * x[::-1] ** 2 / .3 + .05 * (np.arange(9) % 2)]; m = np.r_[up, dn] * r
        p, t = cut(m, .02); p[:, 2] += [z(a_, b_) - .002 for a_, b_ in p[:, :2]]; q((p, t), "#ffe680", "glow")


def skull(at, r, yaw=0.0, col=BONE, eye=PINK, bow=None):
    q = local(at, yaw); q(soft((0, r * 1.05, 0), (r, r * .92, r * 1.02), .85), col); q(soft((0, r * .34, r * .26), (r * .58, r * .34, r * .62), .6), col)
    for s in (1, -1):
        q(sphere((s * r * .40, r * .98, r * .84), r * .27, 12, 9, (1, 1.12, .5)), BLACK); p = heart2d(r * .13)[::2]; q(cut(p, .012), eye, "glow", off=(s * r * .40, r * .98, r * .99))
    q(cut(np.array([[0, .12], [.09, -.05], [-.09, -.05]]) * r, .01), BLACK, off=(0, r * .66, r * .97))
    for k in range(5):
        q(box(r * .14, r * .16, r * .10, ((k - 2) * r * .17, r * .30, r * .84), .004), "#fffaf0")
    if bow:
        for s in (1, -1):
            q(soft((s * r * .30, r * 1.88, r * .1), (r * .28, r * .22, r * .12), .7), bow)
        q(sphere((0, r * 1.88, r * .16), r * .12, 9, 7), bow)


def gothic(w, h, at, yaw=0.0, pane=None, col=SIL, bars=2, rose=True, r=.05, cls="matte"):
    """A pointed window: pane behind, tracery in front."""
    q = local(at, yaw); s = h - w * .866; a = np.linspace(0, np.pi / 3, 10); right = np.c_[-w / 2 + np.cos(a) * w, s + np.sin(a) * w]; o = np.r_[[[w / 2, 0]], right, (right * [-1, 1])[::-1][1:], [[-w / 2, 0]]]
    if pane:
        q(cut(o, .02), pane, "glow", off=(0, 0, -.03))
    q(tb(np.c_[o, 0 * o[:, 0]], r, 8, True), col, cls)
    for k in range(1, bars + 1):
        x = -w / 2 + w * k / (bars + 1); q(tb([[x, 0, 0], [x, s + .10 * w, 0]], r * .5, 6), col, cls)
    for y in np.arange(.45, s, .45):
        q(tb([[-w / 2, y, 0], [w / 2, y, 0]], r * .32, 5), col, cls)
    if rose:
        c = s + w * .30; q(tb(np.c_[np.cos(np.linspace(0, 2 * np.pi, 28, endpoint=False)) * w * .22, c + np.sin(np.linspace(0, 2 * np.pi, 28, endpoint=False)) * w * .22, np.zeros(28)], r * .45, 6, True), col, cls); q(cut(bat2d(w * .17), .03), col, cls, off=(0, c - .02, .01))
    return o


def moon(at, r, col="#fff4c8", spots="#f0dca0"):
    q = local(at); p, t = disc(np.c_[np.cos(np.linspace(0, 2 * np.pi, 56, endpoint=False)) * r, np.sin(np.linspace(0, 2 * np.pi, 56, endpoint=False)) * r, np.zeros(56)]); q((p, t), col, "far", face=(0, 0, 1))
    for x, y, k in ((-.35, .3, .20), (.30, .45, .11), (.42, -.12, .17), (-.12, -.42, .14), (-.60, -.18, .09), (.08, .08, .08)):
        a = np.linspace(0, 2 * np.pi, 20, endpoint=False); q(disc(np.c_[x * r + np.cos(a) * r * k, y * r + np.sin(a) * r * k, np.full(20, .04)]), spots, "far", face=(0, 0, 1))


def bats(n, x, y, z, size, col="#2a1a50", cls="far", seed=0):
    g = np.random.default_rng(seed)
    for _ in range(n):
        add(cut(bat2d(g.uniform(*size)), .02), col, cls, at=(g.uniform(-x, x), g.uniform(*y), g.uniform(*z)), tilt=g.uniform(-.4, .4), yaw=g.uniform(-.4, .4))


def candelabra(at, h, n=5, col=SIL, flame="#ffe08a", w=.34, wax="#f0e2ff"):
    q = local(at); q(lathe([(0, 0), (.17, 0), (.17, .03), (.06, .07), (.03, .14), (.025, h * .4), (.05, h * .45), (.025, h * .5), (.022, h), (0, h)], 20), col, "gold")
    for k in range(n):
        u = (k - (n - 1) / 2) / max((n - 1) / 2, 1); x, y = u * w, h + .16 - .14 * abs(u) ** 1.5
        if k != (n - 1) / 2: q(tb([[0, h * .78, 0], [x * .7, h * .74, 0], [x, h * .88, 0], [x, y, 0]], .013, 7), col, "gold")
        q(lathe([(0, 0), (.045, .01), (.05, .03), (0, .03)], 14), col, "gold", off=(x, y, 0)); q(lathe([(0, 0), (.024, 0), (.022, .15), (0, .15)], 12), wax, off=(x, y + .03, 0)); q(lathe([(0, .16), (.016, .185), (.009, .22), (0, .25)], 8), flame, "glow", off=(x, y + .03, 0))


def chandelier(at, r, n=8, col=SIL, top=6.0, flame="#ffe08a"):
    q = local(at); q(tb(ring(r, 0, 40), .032, 8, True), col, "gold"); q(tb(ring(r * .55, .30, 30), .022, 7, True), col, "gold"); q(tb([[0, .3, 0], [0, top, 0]], .014, 5), col, "gold"); q(lathe([(0, -.34), (.05, -.26), (.03, -.18), (.09, -.05), (.04, .10), (.05, .30), (0, .32)], 16), col, "gold"); q(cut(bat2d(.26), .03), BLACK, off=(0, -.02, .10))
    for k in range(n):
        a = 2 * np.pi * k / n + .2; d = np.array([np.sin(a), 0, np.cos(a)]); q(tb([d * r, d * r * .8 + [0, .2, 0], d * r * .55 + [0, .30, 0], [0, .62, 0]], .010, 5), col, "gold"); q(lathe([(0, .02), (.026, .02), (.024, .16), (0, .16)], 10), "#f0e2ff", off=d * r); q(lathe([(0, .17), (.017, .20), (.010, .235), (0, .27)], 8), flame, "glow", off=d * r); q(sphere(d * r - [0, .09, 0], .026, 8, 6, (1, 1.6, 1)), "#c8a8ff", "gold")


def brickwork(x0, x1, y0, y1, z, cols, w=.42, h=.2, seed=0, keep=None):
    g = np.random.default_rng(seed); r = 0; y = y0
    while y < y1 - .02:
        x = x0 - (r % 2) * w / 2
        while x < x1:
            a, b = max(x, x0), min(x + w, x1)
            if b - a > .05 and (keep is None or keep((a + b) / 2, y + h / 2)):
                add(box(b - a - .014, h - .014, .05 + g.uniform(0, .02), ((a + b) / 2, y + h / 2, z), .006, False), shade(cols[g.integers(len(cols))], g.uniform(.92, 1.08)))
            x += w
        y += h; r += 1


def tomb(at, w, h, kind=0, col="#a79fc8", yaw=0.0, tilt=0.0, mark="bat"):
    q = local(at, yaw); a = np.linspace(0, np.pi, 16)
    o = np.r_[[[w / 2, 0]], np.c_[np.cos(a) * w / 2, h - w / 2 + np.sin(a) * w / 2], [[-w / 2, 0]]] if kind == 0 else coffin2d(w * 1.15, h) if kind == 1 else np.array([[w / 2, 0], [w / 2, h * .62], [w * .32, h * .74], [w * .32, h * .84], [0, h], [-w * .32, h * .84], [-w * .32, h * .74], [-w / 2, h * .62], [-w / 2, 0]])
    q(cut(o, .16), col, tilt=tilt); q(cut(o * [.82, .88] + [0, h * .05], .17), shade(col, .84), tilt=tilt); q(box(w * 1.3, .10, .34, (0, .05, 0), .015), shade(col, .8))
    m = {"bat": bat2d(w * .26), "heart": heart2d(w * .15)[::2, :2], "star": star2d(w * .17)[::2, :2], "moon": moon2d(w * .16)}[mark]; q(cut(m, .03), MINT if mark != "heart" else PINK, "glow", off=(0, h * .62, .095), tilt=tilt)
    for k in range(2):
        q(box(w * (.5 - .14 * k), .022, .01, (0, h * (.36 - .10 * k), .09)), shade(col, .62), tilt=tilt)


def deadtree(at, h, col="#3a2a58", seed=0, cls="matte", r=.12, lean=0.0):
    g = np.random.default_rng(seed)

    def grow(p, d, L, r, k):
        n = 5; c = [p]
        for i in range(n):
            d = d + g.normal(0, .20, 3) * [1, .3, .6]; d /= np.linalg.norm(d); c.append(c[-1] + d * L / n)
        add(tb(np.array(c), np.linspace(r, r * .62, n + 1), 7), col, cls)
        if k:
            for s in range(3 if k > 1 else 2):
                e = d + g.normal(0, .55, 3) * [1.2, .4, .7]; e[1] = max(e[1], -.05) + .12; grow(c[-1 - (s % 2)], e / np.linalg.norm(e), L * g.uniform(.55, .8), r * .58, k - 1)
    grow(np.array(at, float), np.array([lean, 1.0, 0]), h * .42, r, 3)
    for k in range(5):
        a = k * 1.3; add(tb([np.array(at) + [np.sin(a) * r * 3, 0, np.cos(a) * r * 3], np.array(at) + [np.sin(a) * r * 1.4, .06, np.cos(a) * r * 1.4], np.array(at) + [0, .3, 0]], np.array([r * .2, r * .45, r * .6]), 6), col, cls)


def castle(at, s, col="#4a3384", win="#ffe08a", cls="far", seed=0, roof="#2e1f60"):
    """A crooked school of towers with lit windows, for the distance."""
    g = np.random.default_rng(seed); x0, y0, z0 = at
    for dx, w, h in ((0, 1.5, 4.6), (-1.7, 1.0, 3.6), (1.8, 1.1, 4.0), (-3.0, .8, 2.5), (3.1, .75, 2.9), (-.9, .6, 5.8), (1.0, .5, 5.2)):
        X = x0 + dx * s; H = h * s; R = w * s * .5; lean = g.uniform(-.05, .05); add(lathe([(R, -4), (R * .92, H * .9), (R * 1.18, H * .96), (R * 1.18, H), (0, H)], 14), col, cls, at=(X, y0, z0), tilt=lean); add(lathe([(R * 1.32, H), (R * .75, H + R * 1.4), (R * .30, H + R * 3.0), (0, H + R * 4.4)], 14), roof, cls, at=(X, y0, z0), tilt=lean)
        for k in range(int(h * 1.5)):
            y = H * (.25 + .6 * k / (h * 1.5)); xx = g.uniform(-.45, .45) * R; add(cut(np.array([[-.5, 0], [.5, 0], [.5, 1], [0, 1.7], [-.5, 1]]) * .13 * s, .02), win, "glow", at=(X + xx, y0 + y, z0 + R * 1.02))


def crest(at, s, yaw=0.0):
    q = local(at, yaw); o = np.array([[-.42, .5], [-.2, .43], [0, .52], [.2, .43], [.42, .5], [.44, .05], [.26, -.36], [0, -.58], [-.26, -.36], [-.44, .05]]) * s; q(cut(o * 1.10, .05 * s), SIL, "gold"); q(cut(o, .09 * s), PLUM); q(cut(o * [.48, .86] + [-.21 * s, 0], .10 * s) if False else cut(moon2d(.24 * s), .06 * s), "#fff0b0", "glow", off=(.03 * s, .08 * s, .05 * s)); q(cut(bat2d(.30 * s), .05 * s), PINK, off=(0, -.20 * s, .06 * s))


def banner(at, w, h, col, mark=None, yaw=0.0):
    q = local(at, yaw); u, v = np.meshgrid(np.linspace(-1, 1, 21), np.linspace(0, 1, 14), indexing="ij"); y = -v * h * (1 - .16 * (1 - np.abs(u)) * (v > .98)); p = np.stack([u * w / 2, y, .05 * np.cos(u * 5) + .03], -1).reshape(-1, 3); q((p, grid_tris(21, 14)), col, face=(0, 0, 1)); q((p - [0, 0, .01], grid_tris(21, 14)), shade(col, .7), face=(0, 0, -1)); q(tb([[-w * .58, 0, .05], [w * .58, 0, .05]], .022, 7), SIL, "gold")
    for s in (1, -1): q(sphere((s * w * .58, 0, .05), .04, 9, 7), SIL, "gold")
    if mark is not None: q(cut(mark, .03), SIL, off=(0, -h * .45, .10))


def stairs_dais(a=LIL, b=PLUM):
    dais((a, b), SIL)
    for k in range(20):  # little bats run round the edge
        t = 2 * np.pi * k / 20; add(cut(bat2d(.085), .012), MINT if k % 2 else PINK, "glow", at=(np.sin(t) * 1.858, G + .038, np.cos(t) * 1.858), yaw=t)


# ---------------------------------------------------------------- coffin locker hall
def locker(at, yaw, col, k=0, w=.70, h=2.05):
    q = local(at, yaw); o = coffin2d(w, h); q(cut(o, .34), BLACK, off=(0, 0, -.02)); q(cut(o * [.90, .95] + [0, h * .022], .05), col, off=(0, 0, .17)); r = o * [.93, .965] + [0, h * .016]; q(tb(np.c_[r, 0 * r[:, 0]], .018, 6, True), SIL, "gold", off=(0, 0, .20))
    for j in range(4):
        q(box(.24, .020, .02, (0, h * .85 - .055 * j, .20), .004), shade(col, .55))
    m = (heart2d(.075)[::2, :2], bat2d(.14), star2d(.09)[::2, :2], moon2d(.085))[k % 4]; q(cut(m, .03), (PINK, BLACK, "#ffe08a", MINT)[k % 4], "glow" if k % 4 != 1 else "matte", off=(0, h * .56, .205)); q(sphere((w * .27, h * .50, .22), .032, 10, 8), SIL, "gold"); q(tb(np.c_[np.sin(np.linspace(0, 6.28, 12, endpoint=False)) * .035, h * .46 + np.cos(np.linspace(0, 6.28, 12, endpoint=False)) * .035, np.full(12, .23)], .008, 5, True), SIL, "gold")
    if k % 3 == 0: q(box(.17, .13, .008, (-.09, h * .36, .20)), "#fff0f8", tilt=.0); q(cut(heart2d(.035)[::2], .012), PINK, off=(-.09, h * .36, .21))
    if k % 3 == 1: q(cut(star2d(.05)[::2], .014), "#ffe08a", off=(.05, h * .33, .20)); q(cut(ghost2d(.045), .014), "#ffffff", off=(-.08, h * .30, .20))
    if k % 3 == 2: web(q, .30, .1, 1.45, (-w * .22, .06, .205), 5, 4, w=.004)


def hall():
    stairs_dais(); Z, H = -4.7, 5.2; WALL, WALL2 = "#6a4ab0", "#54389a"; COL = ("#8a5ae0", "#48c89a", "#ff7ac4", "#5a78e0")
    # the end wall, with one great window on the moon
    for s in (1, -1):
        add(box(3.4, H, .3, (s * 3.35, G + H / 2, Z)), WALL); add(box(3.4, .9, .34, (s * 3.35, G + .45, Z + .02)), WALL2)
    add(box(3.4, .95, .3, (0, G + .475, Z)), WALL2); o = gothic(3.0, 3.75, (0, G + .95, Z + .12), bars=3, r=.075, col="#d8c8ff", rose=False)
    a = np.array([[-1.72, 0], [-1.72, 5.0], [1.72, 5.0], [1.72, 0]]); left = o[len(o) // 2:]; add(cut(np.r_[[[-1.72, 0], [-1.72, H - .95], [0, H - .95]], left[:]], .3), WALL, at=(0, G + .95, Z)); add(cut(np.r_[[[1.72, 0], [1.72, H - .95], [0, H - .95]], left * [-1, 1]], .3), WALL, at=(0, G + .95, Z))
    q = local((0, G + .95, Z + .12)); c = 2.12; a = np.linspace(0, 2 * np.pi, 40, endpoint=False); q(tb(np.c_[np.cos(a) * .74, c + np.sin(a) * .74, 0 * a], .04, 7, True), "#d8c8ff"); q(cut(bat2d(.70), .05), "#d8c8ff", off=(0, c - .02, .01)); add(box(3.5, .12, .5, (0, G + .93, Z + .12), .015), "#d8c8ff")
    moon((.9, 4.6, -16), 2.1); castle((0, -3.2, -14), .75, "#5a40a0"); bats(9, 4.5, (1.8, 5.2), (-12, -9), (.2, .45), "#2a1858")
    for k in range(14): add(sphere((rng.uniform(-9, 9), rng.uniform(-2.4, -.9), rng.uniform(-13, -8)), rng.uniform(.8, 1.7), 11, 8, (1.6, .8, 1)), ("#4a3490", "#5a48a8", "#3a2878")[k % 3], "far")
    # lockers stand along the end wall and down both sides
    for s in (1, -1):
        for j in range(3): locker((s * (2.02 + .74 * j), G + .06, Z + .36), 0, COL[(j + (s > 0) * 2) % 4], j + (s > 0) * 3)
        for j in range(4): locker((s * 4.72, G + .06, -3.72 + .80 * j), -s * np.pi / 2, COL[(j + 1 + (s > 0)) % 4], j + 5 + (s > 0) * 3)
        add(box(2.4, .10, .55, (s * 2.86, G + .03, Z + .36), .01), BLACK); add(box(.3, H, 6, (s * 5.1, G + H / 2, -2.0)), WALL); add(box(.55, .10, 3.4, (s * 4.72, G + .03, -2.5), .01), BLACK)
        add(box(2.5, .10, .5, (s * 2.92, G + 2.24, Z + .34), .012), "#d8c8ff")
        for k in range(12): add(cut(np.array([[-.10, 0], [.10, 0], [0, -.17]]), .02), PINK if k % 2 else MINT, "matte", at=(s * (1.80 + .205 * k), G + 2.19, Z + .60))
        # things left on top of the lockers
        pumpkin((s * 2.15, G + 2.29, Z + .36), .20, s * -.2); skull((s * 2.85, G + 2.29, Z + .36), .15, -s * .3, bow=PINK if s > 0 else MINT); q = local((s * 3.45, G + 2.29, Z + .34)); [q(box(.36 - .03 * j, .06, .26, (0, .03 + .065 * j, 0), .004), (PINK, "#4860c8", SLIME, "#ffc050")[j], ) for j in range(4)]
        banner((s * 2.90, 4.45, Z + .20), .95, 1.55, ("#d83a98", "#2e9a78")[s > 0], bat2d(.34) if s > 0 else moon2d(.24)); w = local((s * 4.92, 5.0, Z + .24)); web(w, 1.35, np.pi if s > 0 else -np.pi / 2, 1.5 * np.pi if s > 0 else 0, (0, 0, 0), 6, 6, w=.009)
        for x in (1.62,):  # columns either side of the window
            p = local((s * x, G, Z + .30)); p(lathe([(0, 0), (.20, 0), (.20, .16), (.13, .24), (.11, .30), (.11, 3.4), (.15, 3.48), (.22, 3.66), (.22, 3.76), (0, 3.76)], 18), "#d8c8ff"); T = np.linspace(0, 1, 40); p(tb(np.stack([np.sin(T * 16) * .115, .32 + T * 3.05, np.cos(T * 16) * .115], 1), .028, 6), PINK)
        t = local((s * 3.9, G, -1.9), -s * .8)
    crest((0, 4.55, Z + .42), 1.05)
    for x, y, z, sc in ((-1.9, 3.9, -3.2, 1.1), (2.1, 3.55, -2.7, .8)): add(tb([[x, y, z], [x, 6, z]], .004, 4), "#ffffff"); spider(local((x, y, z)), (0, 0, 0), sc)
    chandelier((0, 3.85, -2.7), .72, 8)
    # a coffin bench, a trophy stand and a notice board
    q = local((-3.45, G, -2.35), .75); b = coffin2d(.62, 1.5); P, t = cut(b, .16); P = np.stack([P[:, 1] - .75, P[:, 2] + .42, P[:, 0]], 1); q((P, t), "#8a3ac0"); P2, t = cut(b * [.86, .94] + [0, .045], .10); q((np.stack([P2[:, 1] - .75, P2[:, 2] + .50, P2[:, 0]], 1), t), PINK); [q(lathe([(0, 0), (.05, 0), (.03, .08), (.04, .34), (0, .34)], 12), SIL, "gold", off=(x, 0, z)) for x in (-.5, .5) for z in (-.14, .14)]; skull((-3.65, G + .55, -2.2), .11, .9, bow=MINT)
    q = local((3.5, G, -2.45), -.7); q(box(1.05, .78, .48, (0, .39, 0), .02), "#4a2f8a"); q(box(1.13, .06, .54, (0, .80, 0), .01), SIL, "gold"); q(cut(bat2d(.30), .03), PINK, off=(0, .42, .25))
    for x, h_, c in ((-.33, .42, "#ffd060"), (0, .56, SIL), (.33, .38, "#e89a6a")): q(lathe([(0, 0), (.09, 0), (.09, .05), (.03, .09), (.025, h_ * .4), (.06, h_ * .55), (.12, h_ * .8), (.13, h_), (.10, h_), (0, h_ * .7)], 20), c, "gold", off=(x, .83, 0)); [q(tb([[x + s * .11, .83 + h_ * .85, 0], [x + s * .19, .83 + h_ * .8, 0], [x + s * .17, .83 + h_ * .62, 0], [x + s * .07, .83 + h_ * .56, 0]], .012, 6), c, "gold") for s in (1, -1)]
    return [("AREA", (-2.4, 4.4, 2.8), -.6, 230, (.90, .86, 1), 2.0), ("AREA", (0, 3.4, -5.6), 0, 60, (.8, .85, 1), 2.4)], [((0, 3.2, -2.5), 42, (1, .80, .95), .5), ((-3.4, 2.6, -2.6), 34, (1, .62, .92), .5), ((3.4, 2.6, -2.6), 34, (.62, 1, .85), .5)]


# ---------------------------------------------------------------- potions lab
def flask(q, at, r, h, col, kind=0):
    """0 round, 1 cone, 2 tall jar: glowing brew inside, glass-white lip and cork."""
    at = np.array(at, float)
    if kind == 0: q(sphere((0, r * .95, 0), r, 16, 11), col, "glow", off=at); q(lathe([(r * .30, r * 1.8), (r * .30, h), (r * .42, h), (r * .42, h + .012), (0, h + .012)], 14), "#e4f4ff", off=at)
    if kind == 1: q(lathe([(0, 0), (r, .004), (r, .02), (r * .34, h * .62), (0, h * .62)], 18), col, "glow", off=at); q(lathe([(r * .34, h * .62), (r * .28, h), (r * .42, h), (r * .42, h + .012), (0, h + .012)], 14), "#e4f4ff", off=at)
    if kind == 2: q(lathe([(0, 0), (r, 0), (r, h * .74), (0, h * .74)], 18), col, "glow", off=at); q(lathe([(r * 1.03, h * .74), (r * 1.03, h * .84), (r * .7, h * .9), (0, h * .9)], 18), "#e4f4ff", off=at); q(lathe([(r * .55, h * .88), (r * .6, h), (0, h)], 12), "#a8744c", off=at)


BREWS = ("#7dffb8", "#ff7ac8", "#b890ff", "#ffd060", "#70d8ff", "#ff9a5c")


def lab():
    stairs_dais("#8fdcc0", "#33507a"); Z, H = -4.6, 5.0; WALL, WALL2, WOOD = "#3f7f8c", "#2c5670", "#6a4a8c"
    for s in (1, -1): add(box(3.55, H, .3, (s * 3.32, G + H / 2, Z)), WALL); add(box(3.55, 1.0, .34, (s * 3.32, G + .5, Z + .02)), WALL2); add(box(3.55, .07, .40, (s * 3.32, G + 1.02, Z + .02), .01), MINT)
    add(box(3.1, 1.0, .34, (0, G + .5, Z + .02)), WALL2); add(box(3.1, .10, .42, (0, G + 1.03, Z + .02), .01), MINT)
    # a round porthole window with a storm outside
    a = np.linspace(0, 2 * np.pi, 57); R = 1.40; cy = 2.65 + G
    for lo, hi in ((0, 28), (28, 56)):
        arc = np.c_[np.cos(a[lo:hi + 1]) * R, np.sin(a[lo:hi + 1]) * R]; top = lo == 0; yy = H - 2.65 if top else 1.0 - 2.65; add(cut(np.r_[arc, [[-1.56 if top else 1.56, 0], [-1.56 if top else 1.56, yy], [1.56 if top else -1.56, yy], [1.56 if top else -1.56, 0]]], .3), WALL, at=(0, cy, Z))
    q = local((0, cy, Z + .16)); c = np.c_[np.cos(a[:-1]) * R, np.sin(a[:-1]) * R, 0 * a[:-1]]; q(tb(c, .11, 10, True), "#b8a0e8"); q(tb(c * .90, .03, 6, True), SIL, "gold"); [q(sphere((np.cos(k * np.pi / 6) * R, np.sin(k * np.pi / 6) * R, .10), .045, 9, 7), SIL, "gold") for k in range(12)]
    for k in range(4): t = k * np.pi / 4 + .39; q(tb([[-np.cos(t) * R, -np.sin(t) * R, 0], [np.cos(t) * R, np.sin(t) * R, 0]], .026, 6), "#b8a0e8")
    q(tb(c * .42, .032, 7, True), "#b8a0e8"); q(cut(moon2d(.40), .05), "#fff0b0", "glow")
    castle((1.6, -3.0, -15), .62, "#4a4a9c", seed=3)
    for k in range(16): add(sphere((rng.uniform(-9, 9), rng.uniform(4.2, 7), rng.uniform(-17, -13)), rng.uniform(1.0, 2.0), 12, 8, (1.7, .6, 1)), ("#4a5aa8", "#5c6cc0", "#6a58b0")[k % 3], "far"); add(sphere((rng.uniform(-9, 9), rng.uniform(-2.6, -1), rng.uniform(-13, -8)), rng.uniform(.8, 1.6), 11, 8, (1.6, .8, 1)), ("#2c6a78", "#35787c", "#284f70")[k % 3], "far")
    for x, y0 in ((-2.6, 6), (-.9, 6.6)): add(tb([[x, y0, -12.5], [x + .35, y0 - 1.3, -12.5], [x - .1, y0 - 1.5, -12.5], [x + .30, y0 - 3.4, -12.5]], np.array([.05, .04, .04, .008]), 5), "#e8e0ff", "glow")
    # shelves crammed with brews, books and jars
    for s in (1, -1):
        for j, y in enumerate((1.55, 2.25, 2.95)):
            add(box(2.5, .07, .36, (s * 3.0, G + y, Z + .34), .01), WOOD); [add(cut(np.array([[0, 0], [0, -.26], [.24, 0]]), .05), WOOD, at=(s * 3.0 + e, G + y - .035, Z + .18), yaw=-np.pi / 2) for e in (-1.05, 1.05)]
            q = local((s * 3.0, G + y + .035, Z + .36)); x = -1.15; k = 0
            while x < 1.10:
                r = rng.uniform(.065, .115); x += r
                if (k + j) % 5 == 4: skull((s * 3.0 + x, G + y + .035, Z + .36), r * .95, rng.uniform(-.4, .4), eye=MINT); x += r + .05
                elif (k + j) % 5 == 2: books(q, x - r, x + r + .16, 0, 0, .22, .34, ("#ff7ac4", "#8a5ae0", "#48c89a", "#ffc050"), .2, seed=j * 7 + k + (s > 0) * 40); x += r + .20
                else: flask(q, (x, 0, 0), r, rng.uniform(.28, .44), BREWS[rng.integers(6)], int(rng.integers(3))); x += r + .035
                k += 1
        web(local((s * 4.85, 4.85, Z + .20)), 1.2, np.pi if s > 0 else -np.pi / 2, 1.5 * np.pi if s > 0 else 0, (0, 0, 0), 6, 6, w=.009)
        add(box(.3, H, 6, (s * 5.1, G + H / 2, -2.0)), WALL)
        # glowing specimen tanks: something with too many eyes naps inside
        q = local((s * 4.25, G, -2.95), -s * .5); q(lathe([(0, 0), (.50, 0), (.50, .20), (.42, .30), (0, .30)], 30), "#4a3a86"); q(lathe([(0, 2.02), (.42, 2.02), (.50, 2.12), (.50, 2.26), (.30, 2.40), (0, 2.42)], 30), "#4a3a86"); q(tb(ring(.46, .30, 34), .03, 7, True), SIL, "gold"); q(tb(ring(.46, 2.04, 34), .03, 7, True), SIL, "gold"); q(lathe([(.40, .30), (.40, 2.04)], 30), "#bff8e4", "glass"); q(lathe([(0, .32), (.37, .32), (.37, .34), (0, .36)], 26), MINT, "glow")
        col = ("#ff8ad0", "#a890ff")[s > 0]; q(soft((0, 1.05, 0), (.22, .26, .20), .9), col)
        for k in range(6): b = k * 1.05; t = np.linspace(0, 1, 9); q(tb(np.stack([np.sin(b) * (.12 + .10 * t) + .03 * np.sin(t * 9 + k), .86 - .42 * t, np.cos(b) * (.12 + .10 * t)], 1), .045 * (1.1 - t), 7), col)
        for x, y, r in ((0, 1.16, .075), (-.12, 1.05, .05), (.12, 1.03, .055)): q(sphere((x, y, .175), r, 14, 10), "#fffdf4"); q(sphere((x, y, .175 + r * .75), r * .5, 10, 8), "#2a1a44")
        [q(sphere((rng.uniform(-.28, .28), rng.uniform(.4, 1.95), rng.uniform(-.2, .28)), rng.uniform(.012, .035), 8, 6), "#e8fff4", "glow") for _ in range(16)]
        for k in range(3): b = .5 + .32 * k; q(tb([[s * .1 * k, 2.36, 0], [s * .1 * k, 2.6 + .2 * k, -.1], [s * (.4 + .1 * k), 2.75 + .2 * k, -.3], [s * .8, 2.75 + .2 * k, -.6]], .045, 9), ("#8a5ae0", MINT, PINK)[k])
    # long bench with apparatus at the left, chalkboard and coil at the right
    q = local((-2.55, G, -3.35), .22); q(box(1.9, .09, .62, (0, .84, 0), .015), WOOD); [q(lathe([(0, 0), (.05, 0), (.035, .1), (.055, .5), (.03, .8), (0, .8)], 12), WOOD, off=(x, 0, z)) for x in (-.85, .85) for z in (-.22, .22)]; q(box(1.7, .05, .5, (0, .30, 0), .01), WOOD)
    y = .885; flask(q, (-.65, y, .05), .15, .42, MINT, 0); flask(q, (.62, y, .08), .15, .40, PINK, 1); flask(q, (.30, y, -.12), .07, .36, "#ffd060", 2); T = np.linspace(0, 1, 60); q(tb(np.r_[[[-.65, y + .43, .05], [-.60, y + .62, .05]], np.stack([-.45 + .75 * T, y + .60 + .05 * np.sin(T * 30), .05 + .07 * np.cos(T * 30)], 1), [[.50, y + .62, .08], [.62, y + .42, .08]]], .012, 6), "#bff8e4", "glow")
    openbook((-2.62, G + y + .02, -3.15), .3, .75, "#8a3ac0"); candle((-1.95, G + y, -3.12), .17); skull((-3.10, G + .33, -3.10), .13, .3, bow=PINK); [flask(q, (x, .325, .05), .08, .3, BREWS[k], k % 3) for k, x in enumerate((.0, .22, .44, .66))]
    q = local((2.35, G, -3.40), -.22); q(box(1.55, 1.05, .05, (0, 1.30, 0), .01), "#24403c"); frame(q, 1.58, 1.08, (0, 1.30, .03), WOOD, .04, "matte"); [q(tb([[x, 0, .1], [x * .9, 1.9, -.04]], .03, 6), WOOD) for x in (-.7, .7)]
    ch = "#eafff4"; q(tb(np.c_[heart2d(.15)[::2, :2] + [-.48, 1.52], np.full(24, .04)], .008, 4, True), PINK); q(tb([[-.26, 1.52, .04], [-.14, 1.52, .04]], .008, 4), ch); q(tb([[-.20, 1.58, .04], [-.20, 1.46, .04]], .008, 4), ch); q(tb(np.c_[bat2d(.17) + [.05, 1.52], np.full(33, .04)], .007, 4, True), ch); [q(tb([[.29, y_, .04], [.40, y_, .04]], .008, 4), ch) for y_ in (1.50, 1.55)]; q(tb(np.c_[star2d(.13)[::2, :2] + [.57, 1.53], np.full(25, .04)], .008, 4, True), "#ffe08a")
    [q(tb(np.stack([np.linspace(-.6, .6 - .2 * k, 40), 1.22 - .13 * k + .022 * np.sin(np.linspace(0, 30, 40) * (1 + .2 * k)), np.full(40, .04)], 1), .006, 4), ch) for k in range(3)]
    for s in (1, -1):  # crackling coils up on pillars
        q = local((s * 1.72, G, -4.05)); q(lathe([(0, 0), (.20, 0), (.20, .12), (.13, .18), (.13, .85), (.18, .92), (.18, .98), (0, .98)], 20), "#4a3a86"); [q(tb(ring(.13 - .010 * k, 1.03 + .062 * k, 24), .026, 7, True), "#ff9a5c" if k % 2 else "#ffc98a", "gold") for k in range(8)]; q(sphere((0, 1.62, 0), .13, 18, 12), SIL, "gold"); g = np.random.default_rng(5 + s)
        for k in range(4): b = k * 1.6; pts = [np.array([np.sin(b) * .13, 1.62 + np.cos(b) * .13, .06])]; [pts.append(pts[-1] + [np.sin(b) * .06 + g.normal(0, .035), np.cos(b) * .06 + g.normal(0, .035), .01]) for _ in range(4)]; q(tb(np.array(pts), np.linspace(.010, .003, 5), 5), "#d8c8ff", "glow")
    lights_on((-4.6, 4.3, -3.4), (4.6, 4.3, -3.4), .45, 22, (MINT, PINK, "#b890ff"), .035, "#23303c")
    return [("AREA", (-2.4, 4.4, 2.8), -.6, 220, (.88, .98, .96), 2.0), ("AREA", (0, 3.4, -5.6), 0, 40, (.7, .75, 1), 2.4)], [((-3.4, 2.0, -2.2), 34, (.55, 1, .78), .5), ((3.4, 2.0, -2.2), 34, (.80, .66, 1), .5), ((0, 3.4, -2.6), 30, (.8, 1, .92), .5)]


# ---------------------------------------------------------------- crypt dorm
def crypt():
    stairs_dais("#ff9ccf", "#5a2a86"); Z, H = -4.5, 4.9; WALL, WALL2, TR = "#74469c", "#5a3284", "#f0b8e4"
    add(box(10.4, H, .3, (0, G + H / 2, Z)), WALL); add(box(10.4, 1.05, .36, (0, G + .52, Z + .02)), WALL2); add(box(10.4, .08, .44, (0, G + 1.07, Z + .02), .012), TR)
    for i in range(27):  # damask of bats and hearts
        for j in range(8):
            x, y = -4.8 + .37 * i, G + 1.38 + .44 * j; o = bat2d(.085) if (i + j) % 2 else heart2d(.042)[::3, :2]; add(cut(o, .008), "#8a5cb4" if (i + j) % 2 else "#a05cae", at=(x, y, Z + .155))
    # the bed: an open coffin, quilted in pink satin, under a canopy
    C = np.array([0, G, -3.10]); q = local(C); o = coffin2d(1.75, 2.5) - [0, 1.25]; lay = lambda m, y: (np.stack([m[0][:, 0], m[0][:, 2] + y, -m[0][:, 1]], 1), m[1]); q(lay(cut(o, .50), .32), "#3a1a5c"); r = o * 1.03; q(tb(np.stack([r[:, 0], 0 * r[:, 0] + .57, -r[:, 1]], 1), .045, 8, True), SIL, "gold"); q(lay(cut(o * .93, .16), .55), PINK)
    for k in range(8): q(soft((-.5 + (k % 4) * .333, .64, .15 + .55 * (k // 4) - .1), (.17, .06, .28), .55), ("#ff9ad4", "#ffb8e0")[(k + k // 4) % 2])
    for s in (1, -1): q(soft((s * .33, .74, -.88), (.30, .15, .20), .55), "#fff0fa" if s > 0 else MINT, tilt=0)
    P, t = cut(bat2d(.36), .12); q((P, t), "#3a1a5c", off=(0, .80, -.62)); q(soft((0, .69, .62), (.62, .035, .40), .4), "#8a5ae0")
    [q(sphere((x, .02, z), .09, 12, 9), SIL, "gold") for x in (-.42, .42) for z in (-1.1, 1.1)]
    hb = local((0, G + .52, Z + .34)); o = coffin2d(2.1, 2.35); hb(cut(o, .18), "#3a1a5c"); hb(tb(np.c_[o, np.full(6, .10)], .05, 8, True), SIL, "gold"); hb(cut(o * [.84, .90] + [0, .11], .10), "#e85ab0", off=(0, 0, .06))
    for i in range(5):
        for j in range(7):
            x, y = -.66 + .33 * i + .165 * (j % 2), .38 + .28 * j
            if abs(x) < .84 * np.interp(y, [0, 1.65, 2.35], [.567, 1.05, .63]) - .10: hb(sphere((x, y, .115), .030, 9, 7), "#ffd0ec")
    hb(cut(bat2d(.55), .07), SIL, "gold", off=(0, 2.52, .02)); hb(cut(heart2d(.14)[::2], .06), "#ff4fa8", "glow", off=(0, 2.52, .07))
    for s in (1, -1):  # canopy curtains
        D, t = drape(s * 1.12, s * 1.95, G + .25, 4.35, Z + .40, 5, .55, .06, tie=.35); add((D, t), "#5a2a90", face=(0, 0, 1)); D, t = drape(s * 1.02, s * 1.55, G + .25, 4.35, Z + .52, 4, .60, .04, tie=.35); add((D, t), "#e070c0", face=(0, 0, 1)); add(soft((s * 1.30, 1.55, Z + .55), (.17, .06, .10), .6), SIL, "gold")
    c = np.stack([np.linspace(-1.9, 1.9, 40), 4.25 + .10 * np.abs(np.sin(np.linspace(0, 5 * np.pi, 40))), np.full(40, Z + .55)], 1); p = np.stack([c, c - [0, .40, -.02]], 1); p[:, 1, 1] -= .16 * np.abs(np.sin(np.linspace(0, 5 * np.pi, 40))); add((p.reshape(-1, 3), grid_tris(40, 2)), "#5a2a90", face=(0, 0, 1)); add(tb(p[:, 1], .02, 6), PINK)
    # rose window each side
    for s in (1, -1):
        gothic(1.15, 2.35, (s * 3.0, G + 1.45, Z + .20), pane="#c8a0f0", col="#f0d8ff", bars=1, r=.05); add(cut(moon2d(.24), .03), "#fff0b0", "glow", at=(s * 3.27, G + 2.55, Z + .17)); add(box(1.4, .09, .4, (s * 3.0, G + 1.42, Z + .28), .012), "#f0d8ff"); [candle((s * 3.0 + x, G + 1.47, Z + .36), h_, .03, "#ffd8f0") for x, h_ in ((-.45, .20), (-.32, .13), (.42, .17))]; skull((s * 3.05, G + 1.47, Z + .36), .11, 0, bow=PINK if s < 0 else MINT)
        add(box(.3, H, 6, (s * 5.1, G + H / 2, -2.0)), WALL); web(local((s * 4.85, 4.7, Z + .20)), 1.3, np.pi if s > 0 else -np.pi / 2, 1.5 * np.pi if s > 0 else 0, (0, 0, 0), 6, 6, w=.009)
    # vanity at the right with a web mirror
    q = local((2.75, G, -3.35), -.38); q(box(1.35, .10, .55, (0, .78, 0), .02), "#8a4ac0"); q(box(1.25, .22, .48, (0, .64, 0), .015), "#a868d8"); [q(tb([[x, .55, z], [x * 1.1, .3, z * 1.2], [x * .95, 0, z]], np.array([.045, .035, .025]), 8), "#8a4ac0") for x in (-.55, .55) for z in (-.18, .18)]; [q(sphere((x, .64, .26), .028, 9, 7), SIL, "gold") for x in (-.32, .32)]
    a = np.linspace(0, 2 * np.pi, 41)[:-1]; m = np.c_[np.sin(a) * .42, 1.40 + np.cos(a) * .50, 0 * a - .14]; q(disc(m), "#cfe0ff", face=(0, 0, 1)); q(tb(m, .045, 8, True), SIL, "gold"); w_ = lambda *k, **g: q(*k, **g); web(w_, .44, 0, 2 * np.pi, (0, 1.40, -.12), 9, 3, "#a890d8", .004); q(cut(bat2d(.26), .05), "#3a1a5c", off=(0, 1.98, -.12)); [flask(q, (x, .83, z), .05, h_, c, k) for k, (x, z, h_, c) in enumerate(((-.52, 0, .22, PINK), (-.38, -.08, .26, MINT), (.44, -.04, .24, "#b890ff")))]; q(lathe([(0, 0), (.20, 0), (.20, .05), (.17, .07), (0, .08)], 20), "#ff8ad0", off=(.05, .42, .55)); [q(tb([[x, 0, .55 + z], [x * .8, .42, .55 + z * .8]], .02, 6), SIL, "gold") for x in (-.12, .22) for z in (-.12, .12)]
    # wardrobe shaped like a leaning crypt, poster and tiny coffins of books at the left
    q = local((-3.0, G, -3.30), .38); q(box(1.25, 1.85, .55, (0, .98, 0), .02), "#4a2480"); q(cut(np.array([[-.72, 0], [.72, 0], [0, .55]]), .62), "#4a2480", off=(0, 1.90, 0)); q(tb([[-.72, 1.90, .32], [0, 2.45, .32], [.72, 1.90, .32]], .04, 7), SIL, "gold"); q(cut(bat2d(.24), .04), PINK, off=(0, 2.06, .32))
    for s in (1, -1): d = np.array([[0, 0], [.52, 0], [.52, 1.20], [0, 1.60]]) * [s, 1]; q(cut(d, .04), "#7a4ac4", off=(s * .02, .16, .285)); q(sphere((s * .08, .90, .33), .032, 9, 7), SIL, "gold"); q(cut(heart2d(.07)[::2], .02), PINK, "glow", off=(s * .32, 1.05, .315))
    frock(local((-4.25, G, -2.4), .8))
    for s, x, z in ((1, 1.62, -2.35), (-1, -1.62, -2.35)):  # tombstone night tables
        q = local((x, G, z)); tomb((x, G, z), .52, .62, 0, "#b8a8e0", mark="heart" if s > 0 else "moon"); pumpkin((x, G + .60, z - .02), .14, -s * .2) if s > 0 else candelabra((x, G + .60, z - .02), .30, 3, w=.16)
    lights_on((-4.7, 4.3, -3.2), (0, 4.5, -3.5), .5, 12, (PINK, "#ffd060"), .035, "#2a1438"); lights_on((0, 4.5, -3.5), (4.7, 4.3, -3.2), .5, 12, (PINK, "#ffd060"), .035, "#2a1438"); chandelier((0, 3.75, -2.2), .5, 6)
    return [("AREA", (-2.4, 4.3, 2.8), -.6, 225, (1, .88, .97), 2.0)], [((0, 3.0, -2.2), 34, (1, .78, .92), .5), ((-3.3, 2.5, -2.4), 30, (.88, .72, 1), .5), ((3.3, 2.5, -2.4), 30, (.88, .72, 1), .5)]


def frock(q):
    """A gown on a wrought iron stand."""
    q(lathe([(0, 0), (.22, 0), (.22, .03), (.03, .07), (.02, .6), (0, .6)], 18), SIL, "gold"); a = np.linspace(0, 2 * np.pi, 44, endpoint=False); v = np.linspace(0, 1, 16); r = np.interp(v, [0, .06, .18, .30, .36, 1], [.03, .11, .125, .085, .11, .42]); R = r[None] * (1 + .10 * np.cos(a * 9)[:, None] * np.clip((v - .4) * 2, 0, 1)); y = 1.55 - 1.30 * v; p = np.stack([np.sin(a)[:, None] * R, np.tile(y, (44, 1)), np.cos(a)[:, None] * R * .85], -1).reshape(-1, 3); q((p, grid_tris(44, 16, True)), np.where((np.tile(v, 44) > .33)[:, None], rgb("#2c1850"), rgb("#ff6fc0"))); q(tb(ring(.42, .25, 44) * [1, 1, .85], .018, 6, True), MINT); q(soft((0, 1.09, .08), (.09, .035, .04), .7), MINT); q(sphere((0, 1.60, 0), .035, 9, 7), SIL, "gold")


# ---------------------------------------------------------------- graveyard courtyard
def yard():
    stairs_dais("#c0b4e8", "#6a5aa8"); STONE = ("#a89ed0", "#9890c4", "#b8aee0")
    moon((-.9, 5.2, -24), 3.6); castle((2.4, -1.6, -17), 1.05, "#5a46a8", seed=5); bats(14, 7, (3.2, 7.2), (-15, -11), (.22, .6), "#241250", seed=4)
    for k in range(34): z = rng.uniform(-15, -7.5); r = rng.uniform(1.0, 2.2); add(sphere((rng.uniform(-13, 13), G - r * .35, z), r, 14, 9, (1.6, .62, 1)), ("#3a7a70", "#35686c", "#468a74", "#4a5a90")[k % 4], "far")
    for x, z, h, k in ((-5.2, -7.5, 5.2, 1), (5.4, -8, 5.6, 2), (-7.6, -9, 5.4, 3), (7.6, -9.4, 5.6, 4), (-3.0, -9.5, 4.0, 6)): deadtree((x, G, z), h, "#33246a", k, "far", .22)
    # iron gate between two pillars, railings running out on both sides
    IR = "#3a2a66"; Z = -4.3
    for s in (1, -1):
        q = local((s * 1.35, G, Z)); q(box(.52, .24, .52, (0, .12, 0), .02), STONE[1]); q(box(.40, 2.1, .40, (0, 1.2, 0), .02), STONE[0]); q(box(.56, .12, .56, (0, 2.3, 0), .02), STONE[2]); pumpkin((s * 1.35, G + 2.36, Z), .27, -s * .15); q(cut(bat2d(.17), .03), MINT, "glow", off=(0, 1.55, .21))
        for k in range(9): x = s * (1.95 + .36 * k); z = Z + .04 * k * k * .5; add(tb([[x, G, z], [x, G + 1.35, z]], .026, 6), IR); add(lathe([(0, 1.33), (.055, 1.38), (.02, 1.46), (0, 1.58)], 8), SIL, "gold", at=(x, G, z))
        for y in (.22, 1.12): add(tb([[s * (1.62 + .36 * k), G + y, Z + .02 * k * k] for k in range(10)], .026, 6), IR)
        for k in range(8): add(tb(np.c_[np.sin(np.linspace(0, 2 * np.pi, 14, endpoint=False)) * .13 + s * (2.13 + .36 * k), G + .88 + np.cos(np.linspace(0, 2 * np.pi, 14, endpoint=False)) * .13, np.full(14, Z + .02 * (k + .5) ** 2)], .012, 5, True), IR)
        for k in range(4): x = s * (.28 + .26 * k); add(tb([[x, G + .1, Z], [x, G + 1.9 + .45 * np.cos(x * 1.25), Z]], .022, 6), IR)
        for y in (.15, .95): add(tb([[0, G + y, Z], [s * 1.14, G + y, Z]], .024, 6), IR)
        web(local((s * .66, G + 1.45, Z + .02)), .36, 0, 2 * np.pi, (0, 0, 0), 9, 4, "#c8baf0", .006)
    x = np.linspace(-1.2, 1.2, 30); add(tb(np.c_[x, G + 2.0 + .62 * np.cos(x * 1.25), np.full(30, Z)], .045, 7), IR); add(tb(np.c_[x, G + 1.80 + .62 * np.cos(x * 1.25), np.full(30, Z)], .026, 7), IR); add(cut(bat2d(.62), .06), IR, at=(0, G + 2.92, Z)); add(cut(moon2d(.20), .05), "#fff0b0", "glow", at=(0, G + 2.50, Z + .03))
    # graves, leaning every which way
    for k, (x, z, w, h, kd, t, m) in enumerate(((-2.35, -3.0, .72, 1.05, 0, .07, "bat"), (-3.35, -2.35, .62, .85, 1, -.10, "moon"), (-3.75, -3.4, .70, 1.25, 2, .05, "star"), (2.45, -3.1, .75, 1.20, 2, -.06, "heart"), (3.40, -2.4, .65, .90, 0, .10, "star"), (3.95, -3.5, .70, 1.10, 1, -.05, "bat"), (-4.45, -1.6, .55, .75, 0, .12, "heart"), (4.45, -1.5, .55, .78, 0, -.12, "moon"))):
        tomb((x, G, z), w, h, kd, STONE[k % 3], -.12 * x / 2, t, m); add(soft((x, G + .03, z + .45), (w * .62, .10, .52), .7), "#4f8a72"); leaves(np.c_[x + rng.uniform(-w, w, 26) * .6, np.full(26, G + .10), z + .1 + rng.uniform(0, .8, 26)], np.tile([0, 1.0, .3], (26, 1)), .06, ("#5fb088", "#7ccf9a", "#4a9078"))
        if k % 2 == 0: [candle((x + dx, G, z + .32 + .1 * abs(dx)), h_, .032, "#f0e2ff") for dx, h_ in ((-.24, .16), (.22, .22), (.30, .11))]
    deadtree((-4.0, G, -4.0), 4.8, "#4a3472", 8, "matte", .20, .25); deadtree((4.2, G, -4.2), 5.0, "#4a3472", 11, "matte", .20, -.3)
    for x, y, z, c in ((-3.2, 2.7, -3.6, MINT), (-2.6, 3.2, -3.9, PINK), (3.2, 2.8, -3.7, "#ffd060"), (2.6, 3.4, -4.0, MINT), (-4.4, 2.3, -3.2, "#ffd060")):  # lanterns in the branches
        add(tb([[x, y, z], [x, y + 1.0, z]], .008, 4), INK); add(sphere((x, y - .10, z), .12, 14, 10, (1, 1.15, 1)), c, "glow"); [add(tb(ring(.125, y - .10 + e, 18) * [1, 1, 1] + [x, 0, z], .010, 5, True), INK) for e in (-.06, .06)]
    for x, z, r, y in ((-1.95, -2.35, .24, .2), (-2.25, -2.1, .15, .5), (2.05, -2.3, .20, -.3), (2.32, -2.05, .27, -.2), (3.0, -1.4, .16, -.4), (-3.1, -1.2, .19, .4)): pumpkin((x, G, z), r, y)
    for k in range(26):  # glowing mushrooms
        s = (1, -1)[k % 2]; x, z, r = s * rng.uniform(2.1, 4.8), rng.uniform(-3.8, -.6), rng.uniform(.05, .13); add(lathe([(r * .35, 0), (r * .28, r * 1.6), (0, r * 1.6)], 9), BONE, at=(x, G, z)); add(lathe([(r * .3, r * 1.45), (r, r * 1.5), (r * .85, r * 2.1), (r * .4, r * 2.5), (0, r * 2.6)], 14), (MINT, PINK, "#b890ff")[k % 3], "glow", at=(x, G, z))
    n = 700; a = rng.uniform(0, 2 * np.pi, n); d = rng.uniform(1.95, 5.2, n); P = np.c_[np.sin(a) * d, np.full(n, G + .02), -np.abs(np.cos(a) * d) + .8]; leaves(P, np.c_[rng.normal(0, .3, n), np.ones(n), rng.normal(.4, .3, n)], .07, ("#5fb088", "#7ccf9a", "#4a9078", "#8a6ac0"))
    q = local((0, G, -3.6))
    for k in range(6): add(soft((.15 * np.sin(k * 2.2), G + .015, -2.25 - .36 * k), (.38 - .01 * k, .03, .15), .5), STONE[k % 3], yaw=.2 * np.sin(k * 3))
    return [("AREA", (-2.4, 4.8, 2.8), -.6, 250, (.90, .92, 1), 2.0), ("AREA", (0, 4.6, -6.4), 0, 120, (.80, .86, 1), 2.6)], [((0, 2.0, -2.9), 20, (1, .82, .60), .4), ((-3.2, 1.6, -1.9), 26, (.62, 1, .80), .5), ((3.2, 1.6, -1.9), 26, (1, .72, .92), .5)]


# ---------------------------------------------------------------- creepy cafe
def cake(q, at, r, col, ice, top=0):
    at = np.array(at, float); q(lathe([(0, 0), (r, 0), (r, r * .62), (0, r * .62)], 24), col, off=at); a = np.linspace(0, 2 * np.pi, 24, endpoint=False); q(lathe([(r * 1.04, r * .50), (r * 1.05, r * .66), (r * .9, r * .74), (0, r * .74)], 24), ice, off=at); [q(sphere((np.sin(t) * r * 1.02, r * (.48 - .12 * (k % 3)), np.cos(t) * r * 1.02), r * .11, 7, 5, (1, 1.5, 1)), ice, off=at) for k, t in enumerate(a[::2])]
    if top == 0: q(sphere((0, r * .92, 0), r * .24, 12, 9), "#fffdf4", off=at); q(sphere((0, r * .94, r * .19), r * .11, 9, 7), "#3a1a5c", off=at)
    if top == 1: q(cut(bat2d(r * .75), .015), BLACK, off=at + [0, r * 1.05, 0])
    if top == 2: q(sphere((0, r * .88, 0), r * .19, 10, 8), "#ff4f7a", off=at)


def doughnut(q, at, r, ice, eye=True):
    at = np.array(at, float); q(tb(ring(r * .66, 0, 24), r * .36, 10, True), "#d89a60", off=at); q(tb(ring(r * .66, r * .06, 24), r * .345, 10, True), ice, off=at)
    if eye: [q(sphere((s * r * .30, r * .40, r * .62), r * .17, 9, 7), "#ffffff", off=at) for s in (1, -1)]; [q(sphere((s * r * .30, r * .42, r * .77), r * .08, 7, 5), INK, off=at) for s in (1, -1)]


def cafe():
    stairs_dais("#9af0cc", PINK); Z, H = -4.7, 4.9; WALL = "#5c3aa0"
    add(box(10.4, H, .3, (0, G + H / 2, Z)), WALL)
    for i in range(35):  # checked tiles to the shelf line
        for j in range(4): add(box(.285, .285, .04, (-4.95 + .291 * i, G + .15 + .291 * j, Z + .16), .008, False), ("#ff9ad4", "#2c1a50")[(i + j) % 2])
    add(box(10.4, .08, .10, (0, G + 1.20, Z + .18), .01), MINT); add(box(10.4, .05, .08, (0, G + 1.27, Z + .18), .01), SIL, "gold")
    for s in (1, -1): add(box(.3, H, 6, (s * 5.1, G + H / 2, -2.0)), WALL)
    # the sign
    sign("SCREAM", .60, "#ff8ad0", (0, 3.88, Z + .32), back="#3a1a6c", font="chewy"); sign("& SUGAR", .42, MINT, (.12, 3.38, Z + .32), back="#1c4a4c", font="chewy"); o = bat2d(1.95) * [1, .92]; neon(np.c_[o, 0 * o[:, 0]], "#b48aff", (0, 3.60, Z + .24), .026); neon(np.c_[moon2d(.34), np.zeros(len(moon2d(.34)))], "#ffe08a", (-2.35, 4.15, Z + .24), .020); neon(np.c_[ghost2d(.27), np.zeros(54)], "#c8f8ff", (2.35, 4.05, Z + .24), .018); [add(sphere((2.35 + s * .09, 4.08, Z + .25), .035, 9, 7), "#c8f8ff", "glow") for s in (1, -1)]
    # counter shaped like a long coffin
    q = local((0, G, -3.75)); q(box(3.9, .95, .62, (0, .48, 0), .02), "#8a4ad0"); q(box(4.1, .10, .78, (0, 1.0, 0), .03), "#ffc0e6"); q(tb([[-2.05, 1.0, .40], [2.05, 1.0, .40]], .024, 7), SIL, "gold"); [q(cut(coffin2d(.52, .74), .05), "#5a2aa0", off=(-1.6 + .64 * k, .12, .31)) for k in range(6)]; [q(cut((heart2d(.09)[::2, :2], bat2d(.17), star2d(.11)[::2, :2])[k % 3], .03), (PINK, "#ffe08a", MINT)[k % 3], "glow", off=(-1.6 + .64 * k, .56, .345)) for k in range(6)]
    for k in range(5):  # stools
        x = -1.6 + .8 * k; b = local((x, G, -2.98)); b(lathe([(0, 0), (.17, 0), (.17, .025), (.035, .06), (.03, .56), (.10, .60), (0, .60)], 20), SIL, "gold"); b(lathe([(0, .60), (.19, .60), (.215, .65), (.19, .71), (0, .73)], 24), (PINK, "#6fe0b0")[k % 2]) if k != 2 else b(lathe([(0, .60), (.19, .60), (.215, .65), (.19, .71), (0, .73)], 24), "#ffd060")
    # treats on the counter
    y = 1.05
    for k, x in enumerate((-1.62, 1.55)): q(lathe([(0, 0), (.13, 0), (.03, .04), (.025, .16), (.24, .19), (.25, .21), (0, .21)], 24), "#fff0fa", off=(x, y, 0)); cake(q, (x, y + .21, 0), .17, ("#7a4a9c", "#ffb0d8")[k], (MINT, "#fff4fb")[k], k)
    for k in range(7): b = k * 2 * np.pi / 7; doughnut(q, (-.92 + .13 * np.sin(b) * (k > 0), y + .05 + .10 * (k == 0), .13 * np.cos(b) * (k > 0)), .085, (PINK, MINT, "#b890ff", "#ffd060")[k % 4], k in (0, 1, 3, 5))
    for k in range(3): b = local((.45 + .30 * k, G + y, -3.70)); c = (PINK, MINT, "#b890ff")[k]; b(lathe([(0, 0), (.055, 0), (.05, .02), (.02, .04), (.045, .08), (.075, .26), (0, .26)], 18), c); b(sphere((0, .29, 0), .078, 14, 9, (1, .8, 1)), "#fff8fc"); b(sphere((0, .36, 0), .05, 12, 8), "#fff8fc"); b(sphere((0, .42, 0), .026, 9, 7), "#ff3f6c"); b(tb([[.03, .28, 0], [.075, .50, 0]], .010, 6), "#ff6fc0")
    # shelves behind the counter, menu boards and arched windows
    for y_ in (1.65, 2.15):
        for s in (1, -1):
            add(box(1.7, .06, .28, (s * 1.12, G + y_, Z + .30), .01), "#ffc0e6"); b = local((s * 1.12, G + y_ + .03, Z + .32))
            for k in range(6): x = -.70 + .28 * k; (flask(b, (x, 0, 0), .085, .32, BREWS[(k + int(y_ * 9)) % 6], 2) if (k + s) % 3 else cake(b, (x, 0, 0), .10, "#7a4a9c", BREWS[k % 6], k % 3))
    for s in (1, -1):
        b = local((s * 3.35, G + 1.55, Z + .18)); b(box(1.75, 1.55, .06, (0, .85, 0), .01), "#2a1a4a"); frame(b, 1.80, 1.60, (0, .85, .04), SIL, .035)
        sign("MENU" if s < 0 else "TODAY", .24, "#ffe08a", (s * 3.35, G + 2.98, Z + .25), font="chewy")
        for k in range(4): yy = 1.12 - .27 * k; b(cut((bat2d(.10), heart2d(.05)[::2, :2], ghost2d(.05), star2d(.07)[::2, :2])[k], .015), (PINK, "#ff6f8a", "#e8f8ff", "#ffe08a")[k], "glow", off=(-.62, yy, .045)); b(tb(np.stack([np.linspace(-.42, .35 - .12 * (k % 2), 30), yy + .02 * np.sin(np.linspace(0, 26 + 4 * k, 30)), np.full(30, .045)], 1), .010, 4), "#f0e8ff"); b(cut(star2d(.035)[::2], .01), MINT, "glow", off=(.62, yy, .045))
    # booths left and right: scalloped bat-wing backs, coffin tables
    for s in (1, -1):
        q = local((s * 3.75, G, -2.55), -s * .85); q(box(1.5, .42, .55, (0, .21, -.35), .03), "#3a2260"); q(soft((0, .46, -.32), (.76, .09, .31), .3), PINK if s < 0 else "#6fe0b0"); a = np.linspace(0, np.pi, 40); o = np.r_[[[.78, 0]], np.c_[np.cos(a) * .78, .62 + .16 * np.abs(np.sin(a * 5)) + .25 * np.sin(a)], [[-.78, 0]]]; q(cut(o, .16), PINK if s < 0 else "#6fe0b0", off=(0, .42, -.62)); q(tb(np.c_[o[1:-1], np.full(40, .08)], .024, 6), SIL, "gold", off=(0, .42, -.62)); [q(sphere((x, 1.0 + .15 * (1 - abs(x)), -.53), .026, 8, 6), SIL, "gold") for x in (-.5, -.25, 0, .25, .5)]
        q(lathe([(0, 0), (.22, 0), (.22, .03), (.05, .07), (.04, .66), (.10, .70), (0, .70)], 20), SIL, "gold", off=(0, 0, .28)); P, t = cut(coffin2d(.72, 1.1) - [0, .55], .05); q((np.stack([P[:, 1], P[:, 2] + .73, P[:, 0]], 1), t), "#fff0fa"); q((np.stack([P[:, 1], P[:, 2] + .72, P[:, 0]], 1) * [1.03, .98, 1.04], t), "#3a2260"); q.__call__(sphere((-.25, .81, .28), .055, 12, 9), "#fffdf4", off=(0, 0, 0)); doughnut(q, (.18, .80, .22), .085, MINT if s < 0 else PINK)
        b = (s * 3.55, G + .76, -2.25); add(tb([[s * 3.7, 4.9, -2.3], [s * 3.7, 3.2, -2.3]], .010, 5), SIL, "gold"); add(lathe([(.30, 2.98), (.24, 3.10), (.08, 3.22), (0, 3.24)], 24), "#8a4ad0", at=(s * 3.7, 0, -2.3)); add(tb(ring(.30, 2.98, 24) + [s * 3.7, 0, -2.3], .016, 6, True), SIL, "gold"); add(sphere((s * 3.7, 2.97, -2.3), .12, 14, 9), "#ffe6b0", "glow")
        web(local((s * 4.85, 4.7, Z + .20)), 1.1, np.pi if s > 0 else -np.pi / 2, 1.5 * np.pi if s > 0 else 0, (0, 0, 0), 6, 6, w=.009)
    for x in (-1.15, 0, 1.15): add(tb([[x, 5, -3.2], [x, 3.05, -3.2]], .010, 5), SIL, "gold"); pumpkin((x, 2.72, -3.2), .19, 0)
    return [("AREA", (-2.4, 4.3, 2.8), -.6, 225, (1, .92, .98), 2.0)], [((0, 3.1, -2.6), 36, (1, .74, .92), .5), ((-3.5, 2.6, -1.9), 28, (1, .84, .72), .4), ((3.5, 2.6, -1.9), 28, (.74, 1, .88), .4)]


# ---------------------------------------------------------------- full moon ball
def ball():
    stairs_dais("#d8ccff", "#4a3aa0"); Z = -5.0; ST, ST2, DK = "#8a7ad8", "#6a5abc", "#4a3a98"
    # curved wall of pointed arches open to the night
    xs = (-4.9, -3.1, -1.55, 1.55, 3.1, 4.9); zz = lambda x: Z + .055 * max(abs(x) - 1.5, 0) ** 2
    for x in xs:
        q = local((x, G, zz(x))); q(lathe([(0, 0), (.36, 0), (.36, .14), (.26, .22), (.30, .32), (.20, .42)], 24), "#c8bcff"); [q(tb([[np.sin(b) * .13, .4, np.cos(b) * .13], [np.sin(b) * .13, 3.0, np.cos(b) * .13]], .075, 8), "#a898ec") for b in np.arange(6) * np.pi / 3]; q(lathe([(.20, 2.95), (.28, 3.0), (.22, 3.08), (.36, 3.28), (.36, 3.36), (0, 3.36)], 24), "#c8bcff"); q(tb(ring(.27, 3.0, 26), .022, 6, True), SIL, "gold"); skull((x, G + 3.38, zz(x) + .10), .20, 0, eye=MINT)
    for a_, b_ in zip(xs[:-1], xs[1:]):
        w = b_ - a_; m = (a_ + b_) / 2; t = np.linspace(0, np.pi / 3, 12); big = abs(m) < .1; ww = w - .1
        r = np.c_[-ww / 2 + np.cos(t) * ww, np.sin(t) * ww] * [1, .62 if big else .9]; arc = np.r_[r, (r * [-1, 1])[::-1][1:]]; base = 3.05; yaw = np.arctan2(-(zz(b_) - zz(a_)), w); q = local((m, G + base, (zz(a_) + zz(b_)) / 2), yaw); q(tb(np.c_[arc, 0 * arc[:, 0]], .085, 9), "#c8bcff"); q(tb(np.c_[arc * .93, 0 * arc[:, 0] + .07], .024, 6), SIL, "gold"); top = 6.2 - base
        n = len(arc) // 2; q(cut(np.r_[arc[:n + 1], [[0, top], [ww / 2 + .1, top], [ww / 2 + .1, 0]]], .2), ST2, off=(0, 0, -.08)); q(cut(np.r_[arc[n:][::-1] , [[0, top], [-ww / 2 - .1, top], [-ww / 2 - .1, 0]]], .2), ST2, off=(0, 0, -.08))
        if not big: [q(tb([[x, -base + .05, -.1], [x, .75, -.1]], .022, 6), "#c8bcff") for x in (-ww * .17, ww * .17)]; q(cut(bat2d(.30), .04), "#c8bcff", off=(0, .62, -.08)); D, tt = drape(-ww / 2 + .05, -ww / 2 + .50, -base + .1, 1.0, .10, 3, .55, .05, tie=.35); q((D, tt), "#c0308a", face=(0, 0, 1)); q((D * [-1, 1, 1], np.asarray(tt)[:, ::-1]), "#c0308a", face=(0, 0, 1))
    moon((0, 3.9, -26), 4.6, "#fff6d8", "#eedcb0"); castle((-5.8, -2.6, -18), .8, "#5a4cb4", seed=9); castle((6.2, -2.6, -19), .85, "#5a4cb4", seed=12); bats(12, 5, (2.6, 6.4), (-17, -12), (.22, .5), "#2c1a68", seed=8)
    for k in range(22): r = rng.uniform(1.0, 2.2); add(sphere((rng.uniform(-12, 12), G - 1.4, rng.uniform(-15, -8)), r, 13, 9, (1.6, .8, 1)), ("#4a48a8", "#3c3c94", "#5a50b8")[k % 3], "far")
    # the organ: ranks of pipes like a bat with its wings open
    q = local((0, G, Z + .62)); q(box(2.2, .42, .8, (0, .21, 0), .03), DK); q(box(1.7, .72, .60, (0, .76, 0), .03), "#5c3a9c"); q(box(1.9, .10, .46, (0, .92, .34), .02), "#3a2470"); [q(box(.058, .03, .20, (-.80 + .064 * k, .985, .42), .003, False), "#fff8f0" if k % 7 not in (2, 5) else INK) for k in range(26)]; [q(box(.058, .03, .15, (-.62 + .064 * k, 1.07, .30), .003, False), "#fff8f0" if k % 5 != 2 else INK) for k in range(20)]; q(box(1.4, .06, .26, (0, 1.02, .24), .01), "#3a2470")
    for k in range(-9, 10):
        x = k * .105; h = 1.10 + .85 * abs(np.cos(k * .42)) * (1 - .035 * abs(k)) + (.40 if k == 0 else 0); r = .045; p = local((x, G + 1.12, Z + .62 - .05 + .02 * abs(k % 2))); p(lathe([(.012, 0), (r, .16), (r, h), (r * .82, h), (0, h - .03)], 14), "#e0d4ff" if k % 2 else "#ffc4ea", "gold"); p(cut(np.array([[-.022, 0], [.022, 0], [0, .06]]), .012), INK, off=(0, .20, r))
    q(cut(bat2d(1.15) * [1, .75], .10), "#5c3a9c", off=(0, 1.42, .06)); q(cut(heart2d(.12)[::2], .05), PINK, "glow", off=(0, 1.44, .14)); candelabra((-1.0, G + 1.12, Z + .80), .22, 3, w=.13); candelabra((1.0, G + 1.12, Z + .80), .22, 3, w=.13); q(lathe([(0, 0), (.05, 0), (.04, .4), (0, .4)], 10), DK, off=(-.38, 0, .95)); q(lathe([(0, 0), (.05, 0), (.04, .4), (0, .4)], 10), DK, off=(.38, 0, .95)); q(soft((0, .46, .95), (.55, .08, .20), .35), "#c0308a")
    # great candle stands, black roses, buffet, armchairs
    for s in (1, -1):
        candelabra((s * 2.25, G, -3.65), 1.65, 7, w=.52); candelabra((s * 4.3, G, -2.5), 1.45, 5, w=.40)
        q = local((s * 3.3, G, -3.35), -s * .3); q(lathe([(0, 0), (.24, 0), (.24, .08), (.10, .16), (.08, .42), (.22, .60), (.30, .84), (.26, .86), (0, .80)], 24), "#a898ec"); q(tb(ring(.285, .84, 26), .02, 6, True), SIL, "gold")
        for k in range(20): b = k * 2.4; rr = .30 * (k / 20) ** .5; c = np.array([s * 3.3 + np.sin(b) * rr, G + 1.05 + .22 * (1 - (k / 20)) + .04 * np.sin(k * 5), -3.35 + np.cos(b) * rr]); add(tb([[s * 3.3, G + .8, -3.35], c], .008, 5), "#3a7a58"); rooms.bloom(c, .095, ("#3a1a5c", "#d83a98", "#5a2a90")[k % 3], (np.sin(b) * .5, .6, np.cos(b) * .5 + .4))
        web(local((s * 4.6, 4.7, -4.2)), 1.2, np.pi if s > 0 else -np.pi / 2, 1.5 * np.pi if s > 0 else 0, (0, 0, 0), 6, 6, w=.009)
        for k in range(3): c = swag((s * (.4 + 1.4 * k), 5.05, -4.2 + .3 * k), (s * (1.8 + 1.4 * k), 5.05, -4.0 + .3 * k), .55, 0, 20); add(tb(c, .05, 7), "#c0308a"); [add(rooms and cut(bat2d(.10), .02), MINT, "glow", at=c[j] - [0, .14, 0]) for j in (5, 10, 15)]
    chandelier((0, 4.15, -2.6), .95, 12); chandelier((-3.1, 3.95, -2.4), .5, 6); chandelier((3.1, 3.95, -2.4), .5, 6)
    return [("AREA", (-2.4, 4.6, 2.8), -.6, 240, (.92, .90, 1), 2.0), ("AREA", (0, 4.0, -7.4), 0, 160, (.88, .90, 1), 2.8)], [((0, 3.2, -2.7), 40, (1, .84, .72), .5), ((-3.3, 2.3, -2.3), 30, (1, .72, .86), .5), ((3.3, 2.3, -2.3), 30, (1, .72, .86), .5)]


MOONRISE = {"toward": (-.3, .7, .6), "shade": (.55, .48, .86), "light": (.60, .62, .80), "haze": (.42, .30, .80), "amount": .6, "below": 2.6}
ROOMS = {"hall": (hall, dict(floor="#8a6ac8", world=((.52, .42, .86), .85), far=MOONRISE)),
    "lab": (lab, dict(floor="#4a7a88", world=((.38, .60, .72), .8), far=MOONRISE)),
    "crypt": (crypt, dict(floor="#6a4a96", world=((.60, .42, .78), .8), far=MOONRISE)),
    "yard": (yard, dict(floor="#4f8a78", world=((.42, .46, .88), .95), far=MOONRISE)),
    "cafe": (cafe, dict(floor="#b078c0", world=((.60, .44, .82), .85), far=MOONRISE)),
    "ball": (ball, dict(floor="#6a5cb8", world=((.46, .42, .90), .9), far=MOONRISE))}

if __name__ == "__main__":
    name = sys.argv[1]; fn, opts = ROOMS[name]
    main(f"monster-{name}", *(int(x) for x in sys.argv[2:]), build={f"monster-{name}": fn}, **opts)
