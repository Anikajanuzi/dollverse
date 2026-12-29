"""The six rooms of Galaxy World, built with the toolkit in rooms.py.
   python3 pipeline/galaxy_rooms.py <room> [samples]      rooms: see ROOMS at the end
Output: assets/sets/galaxy-<room>.glb, baked like the others."""
import os
import sys

import numpy as np

import rooms
from rooms import (G, add, blend, box, dais, disc, drape, heart2d, lathe, lights_on, local, main, neon, rgb, ring, shade, sign, soft, sphere, star2d, tb)
from shapes import grid_tris
from spooky import cut, moon2d

rng = np.random.default_rng(47)
PI2 = 2 * np.pi
PEARL, ICE, LILAC, PEACH, CORAL, LEMON, AQUA, INDIGO, SIL, GOLD = "#f4f0ff", "#bfe6ff", "#cbb8ff", "#ffc9b0", "#ff8fa0", "#ffe98a", "#7df0e8", "#2c2a78", "#dfe4f6", "#f2c870"
CANDY = (CORAL, AQUA, LEMON, LILAC, "#ff9ae0", "#8fb8ff")
star = lambda r, k=.42, n=5: star2d(r, k, n)[::2, :2]
heart = lambda r: heart2d(r)[::2, :2]


# ---------------------------------------------------------------- shared pieces
def lettering():
    """The world's own rounded capitals, for its signs."""
    if "righteous" not in rooms._font:
        from fontTools.ttLib import TTFont
        f = TTFont(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "node_modules", "@fontsource", "righteous", "files", "righteous-latin-400-normal.woff2")); f.flavor = None; f.save("/tmp/dollverse-righteous.ttf"); rooms._font["righteous"] = "/tmp/dollverse-righteous.ttf"


def planet(at, r, cols, bands=5.0, ringed=None, lean=.35, dip=.42, seed=0, cls="far", spin=.0, spots=0):
    """A striped world, with rings if it likes. ringed: (inner, outer, [colours]) in radii."""
    p, t = sphere((0, 0, 0), 1, 64, 40); w = p[:, 1] * bands + .35 * np.sin(p[:, 0] * 3 + seed) + .18 * np.sin(p[:, 2] * 7 + p[:, 1] * 9 + seed * 2); k = (w % len(cols)); i = np.floor(k).astype(int); f = np.clip((k - i - .55) / .45, 0, 1)
    C = np.array([rgb(c) for c in cols]); col = C[i % len(cols)] * (1 - f)[:, None] + C[(i + 1) % len(cols)] * f[:, None]; c, s = np.cos(lean), np.sin(lean); Rz = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]); add((p @ Rz * r, t), col, cls, at=at)
    g = np.random.default_rng(seed)
    for _ in range(spots):
        d = g.normal(size=3); d[2] = abs(d[2]) + .6; d /= np.linalg.norm(d); add(sphere(d * r * .985, r * g.uniform(.05, .15), 14, 9, (1, 1, .25)), shade(cols[0], .86), cls, at=at)
    if ringed:
        a = np.linspace(0, PI2, 97); c2, s2 = np.cos(dip), np.sin(dip); Rx = np.array([[1, 0, 0], [0, c2, s2], [0, -s2, c2]]); lo, hi, cc = ringed; e = np.linspace(lo, hi, len(cc) + 1)
        for j, q in enumerate(cc):
            m = np.stack([np.stack([np.sin(a) * x, 0 * a, np.cos(a) * x], 1) for x in (e[j] + .012, e[j + 1] - .012)], 1).reshape(-1, 3) * r; add((m @ Rx @ Rz, grid_tris(97, 2)), q, cls, at=at, face=(0, .4, 1))


def stardust(n, x, y, z, size=(.02, .05), cols=("#ffffff", LEMON, ICE, "#ffc8f0"), seed=0):
    g = np.random.default_rng(seed)
    for k in range(n):
        q = (g.uniform(*x), g.uniform(*y), g.uniform(*z)); r = g.uniform(*size)
        if k % 5 == 0: add(cut(star(r * 3.2, .22, 4), .02), cols[k % len(cols)], "glow", at=q)
        else: add(sphere(q, r, 6, 4), cols[k % len(cols)], "glow")


def rock(at, r, col, seed=0, cls="matte", sq=(1, 1, 1)):
    p, t = sphere((0, 0, 0), 1, 22, 15); n = 1 + .16 * np.sin(p[:, 0] * 4 + seed) * np.cos(p[:, 1] * 3.3 + seed * 2) + .10 * np.sin(p[:, 2] * 6.1 + p[:, 1] * 4 + seed); add((p * n[:, None] * r * np.array(sq), t), blend(shade(col, .78), shade(col, 1.12), (p[:, 1] + 1) / 2), cls, at=at)


def crystal(at, h, r, col, lean=0.0, yaw=0.0, cls="matte", tip=.28):
    """A six-sided crystal, flat shaded and lighter towards its point."""
    a = np.arange(6) * np.pi / 3 + .3; L = [(r * .72, 0), (r, h * .18), (r * .92, h * (1 - tip)), (.002, h)]; P = np.stack([np.stack([np.sin(a) * x, 0 * a + y, np.cos(a) * x], 1) for x, y in L], 1).reshape(-1, 3); t = grid_tris(6, 4, True)
    p = P[t].reshape(-1, 3); add((p, np.arange(len(p)).reshape(-1, 3)), blend(shade(col, .68), shade(col, 1.25), p[:, 1] / h), cls, at=at, yaw=yaw, tilt=lean)


def cluster(at, h, col, n=6, seed=0, cls="matte"):
    g = np.random.default_rng(seed)
    for k in range(n):
        a = k * 2.4; d = 0 if k == 0 else g.uniform(.10, .26) * h; crystal((at[0] + np.sin(a) * d, at[1] - .02, at[2] + np.cos(a) * d * .7), h * (1 if k == 0 else g.uniform(.38, .72)), h * g.uniform(.09, .13), shade(col, g.uniform(.9, 1.08)), -np.sin(a) * g.uniform(.12, .42) * (k > 0), g.uniform(0, 1), cls)


def rocket(at, s, body=PEARL, fin=CORAL, yaw=0.0, tilt=0.0, cls="matte", fire=False, window=ICE):
    """A plump storybook rocket standing on three fins."""
    q = local(at, yaw); u = np.linspace(0, 1, 26); prof = np.c_[.30 * np.sin(np.pi * np.clip(.16 + .84 * u, 0, 1)) ** .8 * s, (.28 + 1.55 * u) * s]; q(lathe(np.r_[[[0, .28 * s]], prof], 36), body, cls, tilt=tilt)
    k = u > .74; q(lathe(prof[k] * [1.02, 1], 36), fin, cls, tilt=tilt); q(tb(ring(np.interp(.74, u, prof[:, 0]) * 1.03, np.interp(.74, u, prof[:, 1]), 30), .018 * s, 6, True), GOLD, "gold" if cls != "far" else cls, tilt=tilt)
    for j in range(3):
        b = j * PI2 / 3 + .35; o = np.array([[.20, .72], [.46, .30], [.50, 0], [.40, .02], [.17, .34]]) * s; p, t = cut(o, .05 * s); q((np.stack([p[:, 0] * np.cos(b) + p[:, 2] * np.sin(b), p[:, 1], -p[:, 0] * np.sin(b) + p[:, 2] * np.cos(b)], 1), t), fin, cls, tilt=tilt)
    for y, r in ((1.18, .115), (.84, .085)): z = np.interp(y * s, prof[:, 1], prof[:, 0]); q(tb(np.c_[np.cos(np.linspace(0, PI2, 24, endpoint=False)) * r * s, y * s + np.sin(np.linspace(0, PI2, 24, endpoint=False)) * r * s, np.full(24, z)], .022 * s, 7, True), GOLD, "gold" if cls != "far" else cls, tilt=tilt); q(sphere((0, y * s, z - .02 * s), r * .95 * s, 16, 10, (1, 1, .35)), window, "glow", tilt=tilt)
    q(lathe([(0, .30 * s), (.13 * s, .28 * s), (.19 * s, .14 * s), (.14 * s, .14 * s), (0, .2 * s)], 24), SIL, "gold" if cls != "far" else cls, tilt=tilt)
    if fire: q(lathe([(0, .18 * s), (.12 * s, .12 * s), (.07 * s, -.25 * s), (0, -.6 * s)], 16), LEMON, "glow", tilt=tilt)


def saucer(at, r, top=ICE, hull=LILAC, yaw=0.0, tilt=0.0, cls="matte", lights=12, beam=None, pilot=None):
    q = local(at, yaw); q(lathe([(0, -.24 * r), (.34 * r, -.22 * r), (.86 * r, -.06 * r), (r, 0), (.88 * r, .07 * r), (.46 * r, .17 * r), (0, .18 * r)], 44), hull, cls, tilt=tilt); q(tb(ring(r, 0, 44), .028 * r, 7, True), SIL, "gold" if cls != "far" else cls, tilt=tilt); a = np.linspace(0, np.pi / 2, 10)
    if pilot: q(sphere((0, .30 * r, 0), .20 * r, 16, 11, (1, 1.1, 1)), pilot, cls, tilt=tilt); [q(sphere((s * .08 * r, .33 * r, .17 * r), .045 * r, 9, 7, (1, 1.4, .6)), "#1c1440", cls, tilt=tilt) for s in (1, -1)]
    q(lathe(np.r_[np.c_[np.cos(a) * .44 * r, .15 * r + np.sin(a) * .40 * r]], 30), top, "glass" if cls != "far" else cls, tilt=tilt)
    for k in range(lights): b = k * PI2 / lights; q(sphere((np.sin(b) * .74 * r, -.105 * r, np.cos(b) * .74 * r), .042 * r, 8, 6), CANDY[k % 3], "glow", tilt=tilt)
    if beam: q(lathe([(.30 * r, -.22 * r), (.30 * r + beam * .32, -beam)], 30), "#fff4b8", "glass", tilt=tilt)


def roll(c, r, flat=1.0):
    """A bolster: a fat tube with rounded ends."""
    c = np.asarray(c, float); k = np.linspace(0, np.pi / 2, 7)[1:]; e0, e1 = c[0] - c[1], c[-1] - c[-2]; e0, e1 = e0 / np.linalg.norm(e0), e1 / np.linalg.norm(e1); P = np.r_[[c[0] + e0 * r * .55 * np.sin(a) for a in k[::-1]], c, [c[-1] + e1 * r * .55 * np.sin(a) for a in k]]; w = np.r_[np.cos(k[::-1]), np.ones(len(c)), np.cos(k)] * r; return tb(P, np.maximum(w, .002), 16, flat=flat)


def oval(a, b, n=64, z=0.0, cy=0.0):
    t = np.linspace(0, PI2, n, endpoint=False); return np.c_[np.cos(t) * a, cy + np.sin(t) * b, np.full(n, z)]


def oval_wall(Z, a, b, cy, H, half, col, thick=.3):
    """A wall with one large oval window."""
    t = np.linspace(0, np.pi, 40); up = np.c_[np.cos(t) * a, np.sin(t) * b]
    add(cut(np.r_[up, [[-half, 0], [-half, H - cy], [half, H - cy], [half, 0]]], thick), col, at=(0, G + cy, Z)); add(cut(np.r_[up * [1, -1], [[-half, 0], [-half, -cy], [half, -cy], [half, 0]]], thick), col, at=(0, G + cy, Z))


def orbit_dais(a, b, edge=SIL):
    dais((a, b), edge, "gold")
    for k in range(24):  # a ring of small lamps, every sixth a star
        t = PI2 * k / 24; at = (np.sin(t) * 1.858, G + .038, np.cos(t) * 1.858)
        if k % 6 == 0: add(cut(star(.05), .02), LEMON, "glow", at=at, yaw=t)
        else: add(sphere(at, .016, 8, 6), AQUA if k % 2 else CORAL, "glow")


def buttons_on(q, x0, x1, y, z, n, seed=0, tiltz=.0):
    g = np.random.default_rng(seed)
    for k in range(n):
        x = x0 + (x1 - x0) * (k + .5) / n; c = CANDY[g.integers(6)]; j = g.integers(3)
        if j == 0: q(sphere((x, y, z), .035, 12, 8, (1, .7, 1)), c, "glow")
        elif j == 1: q(lathe([(0, 0), (.036, 0), (.034, .03), (0, .034)], 16), c, off=(x, y, z)); q(tb(ring(.040, 0, 18), .006, 5, True), SIL, "gold", off=(x, y, z))
        else: q(tb([[x, y, z], [x + .01, y + .07, z + .015]], .009, 6), SIL, "gold"); q(sphere((x + .01, y + .08, z + .016), .022, 10, 7), c)


def pod_lamp(at, r, col, drop=2.0):
    """A hanging planet lamp with a ring."""
    q = local(at); q(tb([[0, r, 0], [0, drop, 0]], .008, 5), SIL, "gold"); q(sphere((0, 0, 0), r, 24, 16), col, "glow"); t = np.linspace(0, PI2, 40, endpoint=False); q(tb(np.stack([np.sin(t) * r * 1.7, np.sin(t) * r * .35 + np.cos(t) * r * .30, np.cos(t) * r * 1.7], 1), .016, 6, True), GOLD, "gold")


def ribs(Z, H, xs, col, trim=AQUA):
    """Hull ribs that lean in towards the ceiling, each with a line of light."""
    for x in xs:
        s = np.sign(x) or 1; c = np.array([[x, G, Z + .28], [x * 1.01, 2.0, Z + .26], [x * .99, 3.6, Z + .50], [x * .90, H - .25, Z + 1.3]]); add(tb(c, .085, 10), col); add(tb(c + [0, 0, .088], .014, 6), trim, "glow")


# ---------------------------------------------------------------- the star liner's observation deck
def deck():
    orbit_dais("#dcd4ff", "#8f86e8"); Z, H = -4.7, 5.2; WALL, LOW = "#d8d0f8", "#a89cf0"
    oval_wall(Z, 3.55, 1.62, 2.72, H, 5.2, WALL); q = local((0, G + 2.72, Z + .16)); q(tb(oval(3.55, 1.62), .13, 12, True), PEARL); q(tb(oval(3.38, 1.46), .032, 7, True), GOLD, "gold"); q(tb(oval(3.74, 1.80, z=.02), .020, 6, True), AQUA, "glow")
    for k in range(28): b = k * PI2 / 28; q(sphere((np.cos(b) * 3.55, np.sin(b) * 1.62, .125), .035, 9, 7), GOLD, "gold")
    for x in (-1.75, 1.75): h = 1.62 * np.sqrt(1 - (x / 3.55) ** 2); q(tb([[x, -h, 0], [x * 1.05, 0, .03], [x, h, 0]], .055, 8), PEARL)
    planet((1.5, 3.5, -22), 4.3, ("#ff9ec4", "#ffd0b8", "#ff86b8", "#ffe4c0", "#c890f0"), 3.4, (1.32, 2.15, ("#ffe8b0", "#c8a8ff", "#ffb8d8", "#a8e8ff")), .32, .30, 2)
    planet((-6.6, 5.0, -19), 1.15, ("#8fe8e0", "#c8fff0", "#60c0e8"), 3.0, seed=5); planet((-3.0, 1.5, -17), .52, ("#e8dcc8", "#d0c0e0"), 2, seed=8, spots=9); planet((7.2, 1.2, -18), .7, ("#ffd070", "#ff9a78", "#ffe8a0"), 4, (1.4, 1.9, ("#ffffff", "#8fd8ff")), -.4, .3, 3)
    for k in range(26): x = -8 + 16 * k / 25; rock((x, 1.1 + .22 * x * .5 + rng.normal(0, .22), -14.5 + rng.normal(0, .5)), rng.uniform(.06, .24), ("#a088d8", "#c8a0d8", "#7a78c8")[k % 3], k, "far")
    rocket((-4.4, 3.0, -13), .75, "#fff4ff", "#ff80b0", tilt=-1.0, cls="far", fire=True); stardust(50, (-9, 9), (-.6, 7), (-20, -17), (.02, .055), seed=1)
    # the helm under the window: a curved desk of sweets-coloured switches
    a = np.linspace(-.66, .66, 34); R = 4.2; top = np.stack([np.sin(a) * R, 0 * a, -np.cos(a) * R + R + Z + .75], 1)
    for h, w, c in ((.42, .20, PEARL), (.84, .24, LILAC)): add(roll(top + [0, G + h, 0], .215), c)
    add((np.concatenate([np.stack([top + [0, G + .98, -.24], top + [0, G + .90, .30]], 1).reshape(-1, 3)]), grid_tris(34, 2)), "#4a4494", face=(0, 1, .2)); add(tb(top + [0, G + .90, .31], .022, 7), GOLD, "gold"); add(tb(top + [0, G + .20, .20], .018, 6), CORAL, "glow")
    for k in range(9): b = -.58 + .145 * k; q = local((np.sin(b) * R, G + .955, -np.cos(b) * R + R + Z + .80), -b); buttons_on(q, -.24, .24, .0, .06, 4, k); buttons_on(q, -.24, .24, .025, -.08, 4, k + 20)
    for k, b in enumerate((-.42, 0, .42)):  # three screens stand on it
        q = local((np.sin(b) * R, G + 1.02, -np.cos(b) * R + R + Z + .56), -b); q(soft((0, .25, 0), (.36, .23, .035), .35), PEARL); q(box(.60, .34, .01, (0, .25, .034)), "#2a2870")
        if k == 1: q(cut(star(.12), .01), LEMON, "glow", off=(0, .25, .045)); [q(tb(oval(.15 + .05 * j, .08 + .03 * j, 30, .045, .25), .005, 5, True), AQUA, "glow") for j in (0, 1)]
        else: x = np.linspace(-.26, .26, 40); q(tb(np.c_[x, .25 + .09 * np.sin(x * 26 + k) * np.cos(x * 9), np.full(40, .045)], .007, 5), CORAL if k else AQUA, "glow"); q(tb(np.c_[x, .20 + .04 * np.sin(x * 40), np.full(40, .044)], .005, 5), LEMON, "glow")
    ribs(Z, H, (-4.55, 4.55), PEARL)
    for s in (1, -1):
        add(box(.3, H, 6, (s * 5.1, G + H / 2, -2.0)), WALL); add(box(.34, 1.0, 6, (s * 5.08, G + .5, -2.0)), LOW); add(box(.36, .05, 6, (s * 5.07, G + 1.02, -2.0)), AQUA, "glow")
        # a crescent sofa with a glowing foot
        q = local((s * 3.55, G, -2.45), -s * .95); t = np.linspace(-1.15, 1.15, 26); c = np.stack([np.sin(t) * .95, 0 * t, .62 - np.cos(t) * .95], 1); q(tb(c + [0, .07, 0], .05, 7), CORAL if s < 0 else AQUA, "glow"); q(roll(c + [0, .27, 0], .23), PEARL); bk = np.stack([np.sin(t) * 1.16, 0 * t + .62, .62 - np.cos(t) * 1.16], 1); q(roll(bk, .17), CORAL if s < 0 else "#8fd8f0"); q(roll(c + [0, .44, .03], .17), "#ffd8cc" if s < 0 else "#d8f6ff")
        for j in (-.7, .1, .75): q(sphere((np.sin(j) * .92, .70, .66 - np.cos(j) * .92), .15, 16, 11, (1, 1, .7)), (LEMON, LILAC, PEARL)[int(j * 2 + 2) % 3])
        q(lathe([(0, 0), (.20, 0), (.18, .03), (.04, .07), (.035, .40), (.30, .46), (.30, .50), (0, .50)], 30), PEARL, off=(0, 0, .72)); q(sphere((.05, .60, .72), .085, 14, 10), LEMON if s < 0 else CORAL, "glow"); q(tb(oval(.15, .035, 26, .72, .60), .010, 6, True), GOLD, "gold", off=(.05, 0, 0))
        q = local((s * 4.55, G, -3.55)); q(lathe([(0, 0), (.34, 0), (.34, .55), (.28, .62), (0, .62)], 32), LILAC); q(tb(ring(.345, .30, 30), .016, 6, True), CORAL, "glow"); a2 = np.linspace(0, np.pi / 2, 10); q(lathe(np.c_[np.cos(a2) * .30, .62 + np.sin(a2) * .75], 30), ICE, "glass")  # moon garden under glass
        for k in range(5): b = k * 1.26; q(tb([[0, .62, 0], [np.sin(b) * .08, .80 + .06 * k, np.cos(b) * .08], [np.sin(b) * .15, .92 + .07 * k, np.cos(b) * .12]], .012, 6), "#58c8a8"); q(sphere((np.sin(b) * .15, .94 + .07 * k, np.cos(b) * .12), .045, 10, 7), CANDY[k], "glow")
    for y, r in ((4.55, 1.5), (4.75, 1.0)): add(tb(ring(r, y, 60) + [0, 0, -2.3], .045, 8, True), PEARL); add(tb(ring(r, y - .045, 60) + [0, 0, -2.3], .020, 6, True), "#fff4d8", "glow")
    pod_lamp((-2.9, 4.0, -3.1), .16, PEACH, 1.4); pod_lamp((2.9, 4.0, -3.1), .16, "#d8c0ff", 1.4)
    return [("AREA", (-2.4, 4.4, 2.8), -.6, 220, (1, .95, .98), 2.0), ("AREA", (0, 3.4, -5.6), 0, 60, (1, .82, .92), 2.4)], [((0, 3.8, -2.3), 40, (1, .94, .90), .8), ((-3.5, 2.0, -2.0), 22, (1, .74, .76), .5), ((3.5, 2.0, -2.0), 22, (.66, .94, 1), .5)]


# ---------------------------------------------------------------- crystal moon garden
def crater(at, r, h=.14, col="#c4b6ea"):
    prof = [(0, .01), (r * .62, .012), (r * .82, h * .8), (r * .95, h), (r * 1.10, h * .62), (r * 1.35, .004)]; add(lathe(prof, 40), shade(col, .92), at=at); add(lathe([(0, .02), (r * .66, .02)], 40), shade(col, .70), at=at, face=(0, 1, 0))


def starflower(at, h, col, seed=0, r=.13):
    """A stem of light with a five-pointed glass bloom."""
    g = np.random.default_rng(seed); at = np.array(at, float); b = g.uniform(0, PI2); tip = at + [np.sin(b) * .14 * h, h, np.cos(b) * .10 * h]; add(tb([at, (at + tip) / 2 + [np.sin(b) * .08 * h, .06 * h, 0], tip], np.array([.018, .014, .010]), 6), "#6adcc0")
    for s in (.35, .6): m = at * (1 - s) + tip * s; add(sphere((0, 0, 0), .075 * h + .02, 9, 6, (1.4, .22, .5)), "#7ff0cc", at=m + [.07 * h * (1 if s < .5 else -1), 0, 0])
    q = local(tip, g.uniform(-.5, .5))
    for k in range(6): a = k * PI2 / 6; crystalpetal = np.array([[0, 0], [-.30, .45], [0, 1.0], [.30, .45]]) * r; p, t = cut(crystalpetal, .018); c, s = np.cos(a), np.sin(a); p = np.stack([p[:, 0] * c - p[:, 1] * s, p[:, 0] * s + p[:, 1] * c, p[:, 2] + .30 * np.hypot(p[:, 0], p[:, 1])], 1); q((p, t), shade(col, 1.0 if k % 2 else .84))
    q(sphere((0, 0, .03), r * .26, 10, 7), LEMON, "glow")


def dome(at, r, base=PEARL, lit="#ffe2a8", yaw=0.0, cls="matte"):
    q = local(at, yaw); a = np.linspace(0, np.pi / 2, 12); q(lathe([(0, 0), (r * 1.06, 0), (r * 1.06, r * .20), (r, r * .24), (0, r * .24)], 40), base, cls); q(sphere((0, r * .34, 0), r * .17, 14, 10), lit, "glow"); [q(sphere((np.sin(b) * r * .55, r * .36, np.cos(b) * r * .55), r * .13, 10, 7, (1, 1.3, 1)), ("#7fe0b8", "#ff9ad0", "#90c8ff")[k % 3], cls) for k, b in enumerate(np.arange(7) * .9)]; q(lathe(np.c_[np.cos(a) * r * .98, r * .24 + np.sin(a) * r * .9], 40), ICE if cls != "far" else "#a8c8ff", "glass" if cls != "far" else cls)
    for k in range(6): b = k * np.pi / 6; t = np.linspace(0, np.pi, 26); q(tb(np.stack([np.cos(t) * np.sin(b) * r, r * .24 + np.sin(t) * r * .92, np.cos(t) * np.cos(b) * r], 1), .018 * r + .006, 6), base, cls)
    q(tb(ring(r * .80, r * .24 + r * .56, 36), .016 * r + .006, 6, True), base, cls); q(sphere((0, r * 1.22, 0), .055 * r + .02, 10, 7), CORAL, "glow"); q(soft((0, r * .20, r * .98), (r * .24, r * .24, r * .12), .4), base, cls); q(cut(np.array([[-.15, 0], [.15, 0], [.15, .24], [0, .34], [-.15, .24]]) * r, .02), "#fff0c0", "glow", off=(0, r * .02, r * 1.10))


def moon():
    orbit_dais("#d8ccf4", "#9c8cd8"); SOIL = ("#bcaee6", "#a89ad8", "#cabcf0")
    planet((-1.6, 5.4, -30), 7.6, ("#7fd8f0", "#a8f0e0", "#68b8f0", "#d8ffe8", "#90a8ff"), 2.4, (1.28, 1.95, ("#fff0c8", "#ffc0dc", "#c8b8ff")), -.28, .24, 4)
    planet((9.4, 7.6, -24), .95, ("#ffb0a0", "#ffd8b0", "#ff90a8"), 3, seed=2); planet((-10.5, 2.8, -21), .6, ("#ffe8a0", "#ffc080"), 3, seed=6); stardust(60, (-13, 13), (1.5, 9.5), (-27, -20), (.025, .07), seed=3)
    for k in range(34): z = rng.uniform(-16, -7.5); r = rng.uniform(1.1, 2.4); p, t = sphere((0, 0, 0), 1, 22, 13); add((p * [r * 1.7, r * .55, r] * (1 + .10 * np.sin(p * 5 + k).sum(1))[:, None], t), ("#8f80d0", "#7a70c4", "#a292dc", "#6a68b8")[k % 4], "far", at=(rng.uniform(-14, 14), G - r * .22, z))
    for x, z, h in ((-7.4, -12, 3.6), (-9.2, -13, 5.0), (8.0, -12.5, 4.4), (9.8, -13.5, 5.6), (6.4, -14.5, 3.0), (-5.6, -14.8, 2.8)): crystal((x, G - .3, z), h, h * .13, ("#c8a0f0", "#90b8f8", "#f0a8d8")[int(abs(x)) % 3], -.08 * np.sign(x), x, "far")
    dome((-3.9, G, -6.0), 1.45, yaw=.4); dome((3.6, G, -6.6), 1.15, lit="#ffc8e0", yaw=-.35); dome((-1.0, G, -8.8), .9, lit="#c8f0ff", yaw=.1); dome((6.4, G, -9.5), 1.3, "#c0b8f0", cls="far"); dome((-7.4, G, -9.0), 1.2, "#c0b8f0", cls="far")
    for a_, b_ in (((-2.7, -5.4), (2.6, -6.2)),): t = np.linspace(0, 1, 20); add(tb(np.stack([a_[0] + (b_[0] - a_[0]) * t, .28 + 0 * t, a_[1] + (b_[1] - a_[1]) * t - .5 * np.sin(t * np.pi)], 1), .30, 14), PEARL); [add(tb(np.stack([np.zeros(16) + a_[0] + (b_[0] - a_[0]) * u, .28 + .32 * np.sin(np.linspace(0, PI2, 16, endpoint=False)), a_[1] + (b_[1] - a_[1]) * u - .5 * np.sin(u * np.pi) + .32 * np.cos(np.linspace(0, PI2, 16, endpoint=False))], 1), .024, 6, True), CORAL) for u in np.linspace(.1, .9, 6)]
    rocket((1.35, G, -4.7), 1.35, PEARL, CORAL, yaw=.2); add(lathe([(0, .05), (.95, .05), (1.02, 0)], 40), "#8f84cc", at=(1.35, G, -4.7)); [add(sphere((1.35 + np.sin(b) * .92, G + .06, -4.7 + np.cos(b) * .92), .045, 9, 7), LEMON, "glow") for b in np.arange(10) * PI2 / 10]
    # craters, rocks and beds of crystal and star flowers
    for x, z, r in ((-2.6, -3.1, .55), (3.4, -3.4, .62), (-4.6, -2.2, .5), (4.6, -1.7, .45), (-.9, -3.5, .34), (2.6, -2.0, .28), (-3.2, -1.2, .26)): crater((x, G, z), r, .10 + .10 * r, SOIL[0])
    for k in range(46): s = (1, -1)[k % 2]; x, z = s * rng.uniform(2.05, 5.2), rng.uniform(-4.4, -.4); rock((x, G + .01, z), rng.uniform(.04, .15), SOIL[k % 3], k, sq=(1.2, .7, 1))
    for x, z, h, c, n in ((-2.35, -2.35, .95, "#ff9ad0", 7), (-3.95, -3.3, 1.5, "#a890ff", 8), (2.5, -2.9, 1.05, "#78e0f0", 7), (4.1, -2.7, 1.6, "#ff9ec0", 8), (-4.9, -1.2, .8, "#78e0f0", 6), (4.9, -.9, .7, "#c0a0ff", 6), (-1.75, -3.9, .7, "#ffd880", 5)): cluster((x, G, z), h, c, n, int(h * 100))
    for k in range(34): s = (1, -1)[k % 2]; starflower((s * rng.uniform(1.95, 4.7), G, rng.uniform(-3.8, -.7)), rng.uniform(.30, .85), (CORAL, LEMON, "#ffb0e8", AQUA, LILAC, "#ffffff")[k % 6], k, rng.uniform(.08, .14))
    q = local((-1.35, G, -3.0), .3); q(tb([[0, 0, 0], [0, 1.45, 0]], .022, 8), SIL, "gold"); u, v = np.meshgrid(np.linspace(0, 1, 18), np.linspace(0, 1, 8), indexing="ij"); p = np.stack([u * .62, .98 + v * .40 + .02 * np.sin(u * 8), .05 * np.sin(u * 7)], -1).reshape(-1, 3); q((p, grid_tris(18, 8)), CORAL, face=(0, 0, 1)); q((p - [0, 0, .004], grid_tris(18, 8)), CORAL, face=(0, 0, -1)); q(cut(heart(.11), .012), PEARL, off=(.30, 1.17, .055)); q(sphere((0, 1.48, 0), .045, 10, 7), GOLD, "gold")
    for k in range(9): add(soft((.10 * np.sin(k * 1.9), G + .012, -2.15 - .30 * k), (.30 - .008 * k, .025, .11), .5), PEARL if k % 2 else "#d8ccf8", yaw=.2 * np.sin(k * 2.2))
    return [("AREA", (-2.4, 4.8, 2.8), -.6, 250, (.96, .94, 1), 2.0), ("AREA", (0, 4.6, -7.6), 0, 120, (.72, .96, 1), 2.6)], [((-3.2, 1.3, -2.0), 20, (1, .74, .92), .5), ((3.2, 1.3, -2.0), 20, (.62, .92, 1), .5), ((0, 1.6, -4.2), 14, (1, .90, .70), .4)]


# ---------------------------------------------------------------- zero gravity disco
def disco():
    orbit_dais("#ffc4ec", "#5a48d8"); Z, H = -5.4, 5.4; NIGHT, NIGHT2 = "#3a2f9c", "#2c2580"
    for s in (1, -1): add(box(.3, H, 6.4, (s * 5.1, G + H / 2, -2.4)), NIGHT); add(box(1.5, H, .3, (s * 4.5, G + H / 2, Z + .1)), NIGHT2)
    # a tunnel of coloured rings runs off into space
    for k in range(9):
        r = 3.35 - .10 * k; z = Z + .4 - 1.15 * k; a = np.linspace(-.42, np.pi + .42, 60); c = np.stack([np.cos(a) * r, 1.45 + np.sin(a) * r * .92, np.full(60, z)], 1); add(tb(c, .13 - .006 * k, 9), ("#5a4cd0", "#4a40b8")[k % 2], "matte" if k < 2 else "far"); add(tb(c * [.955, 1, 1] - [0, .02, -.11], .036 - .002 * k, 7), ("#ff8fd0", "#7df0e8", "#ffe98a")[k % 3], "glow")
    planet((0, 2.3, -24), 2.6, ("#ff9ad8", "#c890ff", "#ffc8a8", "#8fb8ff"), 3.6, (1.3, 2.0, ("#fff0b8", "#ffa8dc")), .35, .32, 1); stardust(46, (-4, 4), (-.5, 5), (-22, -16), (.03, .07), seed=7)
    # the mirror planet
    q = local((0, 3.18, -3.1)); R = .50; n, m = 34, 17
    for j in range(m):
        th = np.pi * (j + .5) / m; k_ = max(int(n * np.sin(th)), 6)
        for i in range(k_):
            f = PI2 * i / k_; d = np.array([np.sin(th) * np.sin(f), np.cos(th), np.sin(th) * np.cos(f)]); e = np.array([np.cos(f), 0, -np.sin(f)]); u = np.cross(d, e); w_, h_ = np.pi * R * np.sin(th) / k_ * .93, np.pi * R / m * .46; c = d * R; q((np.array([c - e * w_ - u * h_, c + e * w_ - u * h_, c + e * w_ + u * h_, c - e * w_ + u * h_]), np.array([[0, 1, 2], [0, 2, 3]])), ("#ffffff", "#ffd0f0", "#d0e8ff", "#e0d0ff")[(i * 7 + j * 3) % 4], "gold", face=d)
    q(sphere((0, 0, 0), R * .97, 20, 14), "#8078c8"); t = np.linspace(0, PI2, 70, endpoint=False)
    for rr, w, c in ((.82, .034, CORAL), (.94, .022, LEMON), (1.05, .030, AQUA)): q(tb(np.stack([np.sin(t) * rr, np.sin(t) * .20 + np.cos(t) * -.16, np.cos(t) * rr], 1), w, 8, True), c, "glow" if c == LEMON else "gold")
    q(tb([[0, R, 0], [0, 2.4, 0]], .012, 5), SIL, "gold")
    # the DJ's flying saucer
    saucer((0, .92, -4.15), 1.25, "#ffd8f4", "#e8e0ff", lights=20); q = local((0, 1.16, -4.0)); q(box(1.10, .08, .42, (0, .0, .32), .02), "#3a3490"); [q(lathe([(0, .04), (.16, .04), (.16, .06), (0, .06)], 30), "#1c1850", off=(s * .33, 0, .32)) for s in (1, -1)]; [q(lathe([(0, .06), (.055, .06), (.055, .068), (0, .068)], 20), (CORAL, AQUA)[s > 0], "glow", off=(s * .33, 0, .32)) for s in (1, -1)]; buttons_on(q, -.10, .10, .05, .32, 3, 2); buttons_on(q, -.10, .10, .05, .44, 3, 4); add(tb(ring(.62, G + .03, 40) + [0, 0, -4.15], .016, 7, True), "#ff9ae0", "glow"); [add(tb([[np.sin(b) * .36, .62, -4.15 + np.cos(b) * .36], [np.sin(b) * .62, G + .03, -4.15 + np.cos(b) * .62]], .008, 5), CANDY[k % 3], "glow") for k, b in enumerate(np.arange(12) * PI2 / 12)]
    lettering(); sign("ZERO", .46, "#ffa8e0", (-3.95, 3.62, Z + .75), .42, back="#4a2c98", font="righteous"); sign("GRAVITY", .34, "#a8fff4", (3.98, 3.62, Z + .75), -.42, back="#24508c", font="righteous")
    for s in (1, -1):
        # stacks of round speakers
        q = local((s * 3.55, G, -3.75), -s * .45)
        for j, (h, w) in enumerate(((.95, 1.0), (.80, .84), (.62, .66))):
            y = (0, .95, 1.75)[j]; q(soft((0, y + h / 2, 0), (w / 2, h / 2, .30), .22), ("#8f7cf0", "#ff9ad8", "#7de0f0")[(j + (s > 0)) % 3]); q((np.asarray(lathe([(w * .36, 0), (w * .33, .035), (w * .12, -.01), (0, .02)], 30)[0])[:, [0, 2, 1]], lathe([(w * .36, 0), (w * .33, .035), (w * .12, -.01), (0, .02)], 30)[1]), "#241e64", off=(0, y + h / 2, .30)); q(tb(oval(w * .37, w * .37, 34, .315, y + h / 2), .022, 7, True), SIL, "gold"); q(tb(oval(w * .20, w * .20, 30, .325, y + h / 2), .010, 6, True), (LEMON, AQUA, CORAL)[j], "glow"); q(sphere((0, y + h / 2, .31), w * .09, 14, 10, (1, 1, .6)), PEARL)
        # bubble seats that float at different heights
        for x, y, z, r, c in ((2.75, .62, -2.35, .46, CORAL), (4.15, 1.30, -2.1, .42, "#8fb8ff"), (4.35, 2.55, -3.1, .30, LEMON)):
            q = local((s * x, y, z), -s * .7); a = np.linspace(-np.pi / 2, np.pi / 2, 16); p, t2 = sphere((0, 0, 0), r, 30, 20); k = p[:, 2] < r * .30; t3 = np.asarray(t2)[k[t2].all(1)]; q((p, t3), "#f4eeff"); q((p * .97, t3[:, ::-1]), c); q(tb(oval(r * .955, r * .955, 40, r * .30), .026, 8, True), SIL, "gold"); q(sphere((0, -r * .45, 0), r * .72, 20, 12, (1, .42, 1)), c); q(sphere((0, -r * .05, -r * .50), r * .52, 18, 12, (1.2, .9, .4)), shade(c, 1.06)); q(lathe([(0, -r * 1.05), (r * .30, -r * 1.10), (r * .20, -r * 1.22), (0, -r * 1.24)], 20), LEMON, "glow")
        for i in range(3):  # light-up tiles beside the stage
            for j in range(4): add(box(.52, .05, .52, (s * (2.45 + .57 * i), G + .025, -2.9 + .57 * j + .25 * i), .012), shade(CANDY[(i * 2 + j + (s > 0)) % 6], .82))
        for k in range(4): x0 = s * (4.9 - .1 * k); add(tb([[x0, 5.1, -4.2 + .9 * k], [s * (.6 + .9 * k), G + .02, -3.6 + .2 * k]], .010, 5), CANDY[k], "glow")
        for k in range(6): add(sphere((s * rng.uniform(2.0, 4.8), rng.uniform(2.0, 4.8), rng.uniform(-4.4, -1.8)), rng.uniform(.05, .13), 16, 11), CANDY[k], "gold")
    lights_on((-4.8, 4.9, -3.0), (4.8, 4.9, -3.0), .30, 24, (CORAL, AQUA, LEMON, LILAC), .032, "#2c2580")
    return [("AREA", (-2.4, 4.4, 2.8), -.6, 200, (.96, .90, 1), 2.0), ("AREA", (0, 3.0, -6.4), 0, 70, (1, .74, .94), 2.4)], [((0, 3.0, -2.6), 34, (1, .80, .96), .5), ((-3.2, 2.2, -1.9), 40, (1, .50, .84), .4), ((3.2, 2.2, -1.9), 40, (.46, .84, 1), .4), ((0, .4, -4.1), 4, (1, .7, .9), .4)]


# ---------------------------------------------------------------- sleeping pod
def pod():
    orbit_dais("#ffe0d4", "#ffa6b0", GOLD); Z, H = -4.6, 5.0; WALL, PAD, TRIM = "#ffd9cf", "#ffc4c0", PEARL
    oval_wall(Z, 1.95, 1.55, 2.85, H, 5.2, WALL)
    for i in range(24):  # quilted panels, a button in every corner
        for j in range(11):
            x, y = -4.85 + .42 * i, G + .24 + .42 * j
            if (x / 2.3) ** 2 + ((y - 2.71) / 1.9) ** 2 > 1: add(soft((x, y, Z + .16), (.205, .205, .055), .45, n=14, m=8), PAD if (i + j) % 2 else "#ffd2c4")
    q = local((0, G + 2.85, Z + .20)); q(tb(oval(1.95, 1.55), .15, 12, True), TRIM); q(tb(oval(1.78, 1.39, z=.04), .028, 7, True), GOLD, "gold"); q(tb(oval(2.16, 1.75, z=.05), .022, 6, True), LEMON, "glow")
    planet((.9, 4.3, -17), 2.0, ("#b8a0ff", "#ffc0e8", "#90c8ff", "#e8d0ff"), 3.2, (1.35, 2.1, ("#ffe8b0", "#ff9ec8", "#a8f0f0")), .4, .34, 7); planet((-3.4, 2.4, -15), .55, ("#ffd8a0", "#ff9a90"), 3, seed=9); stardust(44, (-5, 5), (0, 6.5), (-16.5, -13), (.02, .05), seed=11)
    for k in range(14): add(sphere((rng.uniform(-6, 6), rng.uniform(-.6, .5), rng.uniform(-13, -9)), rng.uniform(.8, 1.6), 14, 9, (1.8, .7, 1)), ("#e0a8e8", "#c898f0", "#ffb8d8")[k % 3], "far")
    # the bed: half an egg on a swinging ring, with a galaxy quilt
    C = (0, G, -3.15); q = local(C); u = np.linspace(-np.pi / 2, .30, 18); p, t = lathe(np.c_[np.cos(u) * 1.02, .74 + np.sin(u) * .60], 48); q((p * [1.28, 1, .95], t), PEARL); q((p * [1.22, .97, .90] + [0, .02, 0], np.asarray(t)[:, ::-1]), "#ffe8e0"); rim = ring(1.02 * np.cos(.30), .74 + np.sin(.30) * .60, 60) * [1.28, 1, .95]; q(tb(rim, .055, 9, True), GOLD, "gold"); q(tb(ring(.72, .26, 50) * [1.28, 1, .95], .030, 7, True), CORAL, "glow")
    p, t = sphere((0, .82, .02), 1, 44, 24); w = np.sin((p[:, 0] * 4)) * np.cos(p[:, 2] * 5); q(((p - [0, .82, .02]) * [1.16, .20, .86] + [0, .82 + 0, .02], t), PEARL); p, t = sphere((0, 0, 0), 1, 48, 26); k = p[:, 2] > -.30; f = np.clip(.5 + .5 * np.sin(p[:, 0] * 5 + 2.2 * p[:, 2]), 0, 1); q((p * [1.19, .23 + .0, .89] + [0, .85, .12], t), blend("#7a68e0", "#ff9ad0", f)); [q(sphere((x, .85 + .235 * np.sqrt(max(1 - (x / 1.19) ** 2 - ((z - .12) / .89) ** 2, 0)), z), .026, 9, 6), LEMON, "glow") for k, (x, z) in enumerate(((-.7, .3), (-.35, .62), (0, .35), (.3, .66), (.62, .28), (-.15, .05), (.4, .0), (-.6, -.05)))]
    for x, c, r in ((-.52, "#ffffff", .30), (.52, "#ffffff", .30), (0, LEMON, .24)): q(sphere((x, 1.12 + (.06 if c == LEMON else 0), -.52 + (.20 if c == LEMON else 0)), r, 20, 14, (1.25, .85, .5)), c) if c != LEMON else q(cut(star(.27), .13), LEMON, off=(x, 1.17, -.26))
    for s in (1, -1):
        t = np.linspace(0, 1, 24); q(tb(np.stack([s * (1.34 + .22 * np.sin(t * np.pi)), .90 + 2.9 * t, -.35 * np.sin(t * np.pi) - .2], 1), .036, 8), GOLD, "gold"); D, tt = drape(s * .95, s * 1.75, .55, 4.15, -.62, 5, .55, .06, tie=.33); q((D, tt), "#fff4f0", face=(0, 0, 1)); D, tt = drape(s * 1.18, s * 1.85, .55, 4.15, -.52, 4, .60, .05, tie=.33); q((D, tt), "#c8b4ff", face=(0, 0, 1)); q(cut(star(.10), .05), GOLD, "gold", off=(s * 1.36, 1.74, -.40))
    x = np.linspace(-1.95, 1.95, 50); q(tb(np.stack([x, 4.05 + .12 * np.cos(x * 1.6), np.full(50, -.5)], 1), .075, 9), PEARL)
    [q(tb([[x_, 4.0, -.46], [x_, 3.8 - L, -.46]], .005, 4), GOLD, "gold") or q(cut(star(.085) if j % 2 else moon2d(.075), .03), LEMON if j % 2 else CORAL, "glow", off=(x_, 3.74 - L, -.46)) for j, (x_, L) in enumerate(((-1.5, .1), (-1.1, .38), (-.7, .16), (-.28, .42), (.14, .20), (.55, .44), (.98, .14), (1.4, .34)))]
    for s in (1, -1):
        add(box(.3, H, 6, (s * 5.1, G + H / 2, -2.0)), WALL)
        q = local((s * 2.35, G, -3.75)); q(lathe([(0, 0), (.30, 0), (.27, .04), (.05, .10), (.045, .52), (.38, .60), (.38, .66), (0, .66)], 34), PEARL); q(tb(ring(.38, .63, 34), .018, 6, True), GOLD, "gold")
    rocket((-2.35, G + .66, -3.75), .42, "#ffd8a0", CORAL, window="#fff4c0"); q = local((2.35, G + .66, -3.75)); q(sphere((0, .22, 0), .19, 20, 14), "#ffd0a0", "glow"); q(tb(oval(.32, .10, 34, 0, .22), .022, 7, True), GOLD, "gold", tilt=.0); q(lathe([(0, 0), (.10, 0), (.05, .05), (0, .05)], 18), GOLD, "gold")
    # wardrobe capsule on the left, vanity with a halo mirror on the right
    q = local((-3.75, G, -3.05), .55); a = np.linspace(0, np.pi, 28); o = np.r_[[[.62, .12]], np.c_[np.cos(a) * .62, 1.55 + np.sin(a) * .62], [[-.62, .12]]]; q(cut(o, .72), PEARL); q(cut(o * [.84, .90] + [0, .10], .03), "#3c3690", off=(0, 0, .36)); q(tb(np.c_[o * [.84, .90] + [0, .10], np.full(len(o), .38)], .030, 7, True), GOLD, "gold"); q(tb([[-.42, 1.62, .42], [.42, 1.62, .42]], .015, 6), SIL, "gold"); q(tb(oval(.18, .18, 24, .40, 1.92), .012, 6, True), AQUA, "glow")
    for k in range(6): x_ = -.35 + .14 * k; c = (CORAL, AQUA, LEMON, "#ffb0e8", LILAC, "#8fb8ff")[k]; L = (.75, .55, .9, .62, .85, .5)[k]; q(lathe([(0, 0), (.035, -.02), (.05, -L * .3), (.10, -L), (0, -L)], 14), c, off=(x_, 1.55, .44)); q(sphere((x_, 1.54, .44), .035, 8, 6), c)
    [q(sphere((x_, .30, .42), .055, 10, 7, (.8, .6, 1.4)), c) for x_, c in ((-.32, PEARL), (-.18, PEARL), (.06, CORAL), (.20, CORAL))]
    q = local((3.55, G, -3.05), -.55); q(soft((0, .74, 0), (.72, .06, .28), .3), PEARL); [q(tb([[x_, 0, .0], [x_ * .8, .70, 0]], .035, 8), GOLD, "gold") for x_ in (-.55, .55)]; q(sphere((0, 1.42, -.10), .50, 30, 18, (1, 1, .06)), "#cfe4ff", "gold"); q(tb(oval(.52, .52, 40, -.09, 1.42), .040, 8, True), CORAL); q(tb(oval(.60, .60, 40, -.09, 1.42), .018, 7, True), "#fff0c8", "glow"); q(lathe([(0, 0), (.24, 0), (.20, .04), (.05, .10), (.05, .36), (.26, .42), (.28, .50), (0, .54)], 28), "#c8b4ff", off=(0, 0, .72))
    for k in range(6): q(lathe([(0, 0), (.04, 0), (.045, .05 + .02 * (k % 3)), (.02, .08 + .02 * (k % 3)), (.02, .12), (0, .12)], 14), CANDY[k], "gold" if k % 2 else "matte", off=(-.55 + .10 * k + (.5 if k > 2 else 0), .80, .05))
    for k, x_ in enumerate((-3.4, 3.4)):  # shelves of bears, books and small worlds
        b = local((x_, G + 3.05, Z + .36)); b(soft((0, 0, 0), (.95, .035, .19), .3), PEARL); b(tb([[-.95, -.04, .17], [.95, -.04, .17]], .012, 6), LEMON, "glow")
        for j in range(5): xx = -.72 + .36 * j; [b(box(.05, .26 + .03 * m, .2, (xx - .08 + .06 * m, .17, 0), .004), CANDY[(m + j + k) % 6]) for m in range(4)] if (j + k) % 3 == 0 else (b(sphere((xx, .17, 0), .12, 16, 11), CANDY[(j * 2 + k) % 6]), b(tb(ring(.18, .17, 26), .014, 6, True), GOLD, "gold")) if (j + k) % 3 == 1 else (b(sphere((xx, .12, 0), .10, 14, 10), "#a8f0c8"), b(sphere((xx, .27, .01), .085, 14, 10, (1.25, 1, 1)), "#a8f0c8"), [b(sphere((xx + s * .045, .28, .08), .024, 8, 6, (1, 1.4, .6)), "#1c1440") for s in (1, -1)])
    for x_, y_, z_, c in ((-1.95, 4.3, -2.4, "#ffd8b8"), (2.0, 4.15, -2.3, "#d8c4ff")): pod_lamp((x_, y_, z_), .15, c, 1.0)
    return [("AREA", (-2.4, 4.4, 2.8), -.6, 210, (1, .94, .90), 2.0), ("AREA", (0, 3.4, -5.5), 0, 34, (.86, .80, 1), 2.4)], [((0, 3.6, -2.2), 34, (1, .88, .78), .8), ((-3.3, 2.0, -1.9), 20, (1, .76, .72), .5), ((3.3, 2.0, -1.9), 20, (.86, .76, 1), .5)]


# ---------------------------------------------------------------- Milky Way diner
def moonpie(q, at, r, col, top):
    at = np.array(at, float); q(lathe([(0, 0), (r, 0), (r * 1.06, r * .16), (r, r * .32), (0, r * .32)], 24), col, off=at); q(lathe([(0, r * .32), (r * .94, r * .34), (r * .80, r * .52), (0, r * .56)], 24), top, off=at); [q(sphere((np.sin(b) * r * .5, r * .56, np.cos(b) * r * .5), r * .11, 8, 6, (1, .6, 1)), shade(top, .82), off=at) for b in (0, 2, 4)]


def diner():
    orbit_dais("#c8fff4", "#4ac0cc"); Z, H = -4.7, 4.9; WALL, LOW = "#3f9fb8", "#ff9aa8"
    add(box(10.4, H, .3, (0, G + H / 2, Z)), WALL)
    for i in range(35):
        for j in range(4): add(box(.285, .285, .04, (-4.95 + .291 * i, G + .15 + .291 * j, Z + .16), .008, False), (PEARL, "#ff9aa8")[(i + j) % 2])
    add(box(10.4, .10, .12, (0, G + 1.22, Z + .18), .012), SIL, "gold"); lettering()
    for s in (1, -1): add(box(.3, H, 6, (s * 5.1, G + H / 2, -2.0)), WALL)
    # the sign: a swirl of stars round the name
    sign("MILKY WAY", .50, "#ffb0c4", (0, 3.22, Z + .34), back="#7a2c60", font="righteous"); sign("DINER", .34, "#ffa860", (0, 2.80, Z + .34), back="#7a3010", font="righteous"); neon(oval(2.25, .70), AQUA, (0, 3.08, Z + .24), .022); t = np.linspace(.4, PI2 + .1, 60); neon(np.c_[np.cos(t) * 2.75, np.sin(t) * .50 + .30 * np.cos(t), 0 * t], "#ffe98a", (0, 3.08, Z + .28), .015, False)
    for x, y, r, c in ((-2.75, 3.72, .16, "#ffb0c4"), (2.72, 2.95, .20, "#c8b0ff"), (2.2, 4.10, .10, LEMON), (-2.3, 2.72, .11, AQUA)): add(sphere((x, y, Z + .32), r, 18, 12), c, "glow")
    for x, y, r in ((-1.5, 4.15, .10), (-.4, 4.28, .07), (.9, 4.22, .09), (-3.1, 3.1, .08), (3.15, 3.75, .10)): add(cut(star(r, .25, 4), .02), "#ffffff", "glow", at=(x, y, Z + .28))
    # the counter is a long flying saucer
    q = local((0, G, -3.70)); L = np.linspace(0, PI2, 72, endpoint=False); sq = lambda k, y: np.c_[np.sign(np.cos(L)) * np.abs(np.cos(L)) ** .7 * 2.05 * k, np.full(72, y), np.sin(L) * .46 * k]
    P = np.stack([sq(k, y) for k, y in ((.62, 0), (.66, .10), (.80, .55), (1.0, .88), (1.06, .96), (1.04, 1.03), (.02, 1.04))], 1).reshape(-1, 3); q((P, grid_tris(72, 7, True)), np.where(((P[:, 1] > .9))[:, None], rgb(PEARL), rgb("#c0b0ff"))); q(tb(sq(1.06, .97), .030, 7, True), SIL, "gold"); [q(sphere(sq(.92, .70)[k] , .055, 10, 7), CANDY[(k // 4) % 3], "glow") for k in range(0, 72, 4)]
    for k in range(5): x = -1.6 + .8 * k; b = local((x, G, -2.85)); b(lathe([(0, 0), (.18, 0), (.17, .025), (.035, .06), (.03, .54), (.10, .58), (0, .58)], 22), SIL, "gold"); b(sphere((0, .66, 0), .20, 22, 14, (1, .42, 1)), CANDY[k]); b(tb(oval(.30, .10, 30, 0, 0)[:, [0, 2, 1]] * [1, 1, 3] + [0, .655, 0], .014, 6, True), GOLD, "gold")
    y = 1.04
    for k, x in enumerate((-1.62, 1.58)): q(lathe([(0, 0), (.13, 0), (.03, .04), (.025, .16), (.26, .19), (.27, .21), (0, .21)], 26), PEARL, off=(x, y, 0)); [moonpie(q, (x + np.sin(b) * .13 * (j > 0), y + .21 + (0 if j else .0), np.cos(b) * .13 * (j > 0)), .075, "#c88a58", (CORAL, "#fff4e0", AQUA, LILAC, LEMON)[j]) for j, b in enumerate((0, .4, 1.9, 3.5, 5.0)) if j]; moonpie(q, (x, y + .25, 0), .075, "#c88a58", (CORAL, "#fff4e0")[k])
    for k in range(3): b = local((-.62 + .30 * k, G + y, -3.62)); c = (CORAL, AQUA, LILAC)[k]; b(lathe([(0, 0), (.055, 0), (.05, .02), (.02, .04), (.045, .08), (.075, .26), (0, .26)], 18), c); b(sphere((0, .29, 0), .08, 14, 9, (1, .8, 1)), "#fffaff"); b(cut(star(.045), .02), LEMON, "glow", off=(0, .39, 0)); b(tb([[.03, .28, 0], [.075, .50, 0]], .010, 6), PEARL)
    q(sphere((.62, y + .20, 0), .17, 22, 15), "#ffffff", "glass"); q(lathe([(0, 0), (.13, 0), (.10, .05), (0, .05)], 22), CORAL, off=(.62, y, 0)); [q(sphere((.62 + rng.uniform(-.09, .09), y + rng.uniform(.09, .22), rng.uniform(-.08, .08)), .032, 8, 6), CANDY[k % 6]) for k in range(26)]; q(sphere((.62, y + .39, 0), .035, 9, 7), CORAL)
    # shelves and jars, porthole windows, menus with planets
    for y_ in (1.50, 1.98):
        for s in (1, -1):
            add(soft((s * 1.15, G + y_, Z + .30), (.88, .030, .15), .3), PEARL); b = local((s * 1.15, G + y_ + .03, Z + .32))
            for k in range(6):
                x = -.70 + .28 * k; c = CANDY[(k + int(y_ * 9)) % 6]
                if (k + s) % 3: b(lathe([(0, 0), (.085, 0), (.085, .23), (0, .23)], 18), c, off=(x, 0, 0)); [b(sphere((x + .05 * np.sin(j * 2.4), .04 + .02 * j, .055 + .02 * np.cos(j * 2.4)), .026, 8, 6), CANDY[(j + k) % 6]) for j in range(9)]; b(lathe([(.09, .23), (.09, .26), (.05, .29), (0, .32)], 18), SIL, "gold", off=(x, 0, 0))
                else: b(sphere((x, .12, 0), .09, 16, 11), c); b(tb(ring(.14, .12, 26) + [x, 0, 0], .012, 6, True), GOLD, "gold")
    for s in (1, -1):
        b = local((s * 3.55, G + 2.55, Z + .16)); b(sphere((0, 0, -.10), .92, 40, 22, (1, 1, .06)), "#20206c", "far"); b(tb(oval(.92, .92, 48), .10, 11, True), PEARL); b(tb(oval(.80, .80, 48, .04), .022, 6, True), GOLD, "gold"); [b(sphere((np.cos(k * np.pi / 6) * .92, np.sin(k * np.pi / 6) * .92, .10), .034, 9, 7), GOLD, "gold") for k in range(12)]; g = np.random.default_rng(3 + s); [b(sphere((g.uniform(-.62, .62), g.uniform(-.55, .62), -.02), g.uniform(.008, .020), 6, 4), "#ffffff", "glow") for _ in range(22)]
        planet((s * 3.55 + .12, G + 2.55 - .10, Z + .16), .30, (("#ffb0a0", "#ffe0b0", "#ff90b8"), ("#90e8e0", "#c8b8ff", "#e0fff0"))[s > 0], 4, (1.35, 1.9, ("#fff0b8", "#ffc0e0")), .3 * s, .45, 3)
        # crescent booths under planet lamps
        q = local((s * 3.80, G, -2.45), -s * .85); t = np.linspace(-1.25, 1.25, 28); c = np.stack([np.sin(t) * .86, 0 * t, .30 - np.cos(t) * .86], 1); q(roll(c + [0, .20, 0], .20), PEARL); q(roll(c + [0, .42, .03], .16), CORAL if s < 0 else LEMON); q(roll(np.stack([np.sin(t) * 1.04, 0 * t + .82, .30 - np.cos(t) * 1.04], 1), .22), CORAL if s < 0 else LEMON); q(tb(np.stack([np.sin(t) * 1.04, 0 * t + 1.05, .30 - np.cos(t) * 1.04], 1), .035, 7), SIL, "gold")
        q(lathe([(0, 0), (.22, 0), (.22, .03), (.05, .07), (.04, .66), (.10, .70), (0, .70)], 20), SIL, "gold", off=(0, 0, .34)); q(lathe([(0, .70), (.44, .70), (.47, .73), (.44, .76), (0, .76)], 40), PEARL, off=(0, 0, .34)); q(tb(ring(.47, .73, 40) + [0, 0, .34], .014, 6, True), AQUA, "glow"); moonpie(q, (-.14, .76, .36), .10, "#c88a58", LILAC); b2 = (0.16, .76, .28); q(lathe([(0, 0), (.05, 0), (.06, .16), (0, .16)], 16), AQUA, "glow", off=b2)
        pod_lamp((s * 3.6, 3.15, -2.0), .19, "#ffe2b0", 1.8); pod_lamp((s * 1.9, 3.85, -2.7), .13, ("#ffc4d8", "#c4f4ff")[s > 0], 1.2)
    saucer((-1.0, 4.35, -2.4), .34, pilot="#a8f0b8", tilt=.14, lights=10); rocket((.95, 3.95, -2.5), .30, tilt=-.9, fire=True); [add(tb([[x, y0, z], [x, 5.2, z]], .004, 4), "#ffffff") for x, y0, z in ((-1.0, 4.5, -2.4), (1.15, 4.2, -2.5))]
    return [("AREA", (-2.4, 4.3, 2.8), -.6, 225, (1, .97, .95), 2.0)], [((0, 3.2, -2.5), 34, (1, .90, .92), .6), ((-3.5, 2.5, -1.8), 26, (1, .84, .74), .4), ((3.5, 2.5, -1.8), 26, (.90, .96, 1), .4)]


# ---------------------------------------------------------------- the crystal observatory, dressed for a gala
def observatory():
    orbit_dais("#c8d8ff", "#3a4cc0", GOLD); Z = -5.0; ST, ST2, DK = "#5a70dc", "#4458c4", "#2a3698"
    # a dome of midnight panels, open down the middle
    R, C = 5.3, np.array([0, G, -.6])
    for k in range(-5, 6):
        if abs(k) < 2: continue
        a0, a1 = (k - np.sign(k) * .5) * .30, (k + np.sign(k) * .5) * .30; lo, hi = min(a0, a1), max(a0, a1); u = np.linspace(lo, hi, 7); v = np.linspace(0, 1, 26); y = np.where(v < .55, v / .55 * 3.1, 3.1 + np.sin((v - .55) / .45 * np.pi / 2) * 2.4); r = np.where(v < .55, R, np.maximum(np.cos((v - .55) / .45 * np.pi / 2), .12) * R)
        p = np.stack([np.outer(np.sin(u), r), np.tile(y, (7, 1)), -np.outer(np.cos(u), r)], -1).reshape(-1, 3); add((p, grid_tris(7, 26)), blend(ST, DK, np.tile(v, 7)), at=C, face=-np.array([np.sin((lo + hi) / 2), 0, -np.cos((lo + hi) / 2)]))
        g = np.random.default_rng(k + 20); S = []
        for _ in range(7): uu, vv = g.uniform(lo + .05, hi - .05), g.uniform(.28, .80); yy, rr = np.interp(vv, v, y), np.interp(vv, v, r) - .05; S.append(C + [np.sin(uu) * rr, yy, -np.cos(uu) * rr])
        S = np.array(sorted(S, key=lambda s: s[1])); [add(sphere(s, g.uniform(.022, .045), 8, 6), "#fff4c8", "glow") for s in S]; add(tb(S, .007, 4), "#a8c0ff", "glow")
        for e in ((lo, hi) if abs(k) == 2 else ((hi,) if k > 0 else (lo,))): add(tb(np.stack([np.sin(e) * r, y, -np.cos(e) * r], 1) + C, .060, 8), GOLD, "gold")
    add(tb(np.stack([np.sin(np.linspace(-1.65, 1.65, 60)) * (R - .02), np.full(60, 3.1), -np.cos(np.linspace(-1.65, 1.65, 60)) * (R - .02)], 1)[[i for i in range(60) if abs(-1.65 + 3.3 * i / 59) > .45][:22]] + C, .075, 8), GOLD, "gold"); e = np.linspace(.45, 1.65, 24); add(tb(np.stack([np.sin(e) * (R - .02), np.full(24, 3.1), -np.cos(e) * (R - .02)], 1) + C, .075, 8), GOLD, "gold")
    # outside: a spiral galaxy, wheeling
    g = np.random.default_rng(9); T = np.array([[.94, .34, 0], [-.24, .66, .71], [.24, -.67, .70]])
    for k in range(620): arm = k % 3; u = g.uniform(.05, 1) ** .8; a = arm * PI2 / 3 + u * 5.2 + g.normal(0, .16); r = u * 7.2 + g.normal(0, .12); q = np.array([np.cos(a) * r, np.sin(a) * r, g.normal(0, .12)]); p = np.array([q[0], q[1] * .62, q[1] * -.6]); c, s = np.cos(.32), np.sin(.32); p = np.array([p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2]]); add(sphere(p + [0, 4.0, -26], g.uniform(.02, .085) * (1.4 - .6 * u), 6, 4), ("#fff4d0", "#ffb8e0", "#a8d0ff", "#d0b0ff")[min(int(u * 4), 3)], "glow")
    for r, c in ((1.5, "#7a58d0"), (1.0, "#c888e8"), (.6, "#ffd8e8")): add(sphere((0, 4.0, -26.6 + (1.6 - r)), r, 30, 18, (1.5, .75, .3)), c, "far")
    for k in range(26): add(sphere((g.uniform(-13, 13), g.uniform(-1.6, .1), g.uniform(-20, -14)), g.uniform(.9, 1.9), 16, 10, (1.8, .7, 1)), ("#8a6ae0", "#b07cf0", "#f0a0e0", "#6a68dc")[k % 4], "far")
    planet((-4.2, 1.8, -19), .7, ("#ffd090", "#ff9aa0", "#fff0c0"), 4, (1.35, 1.9, ("#c8f0ff",)), .3, .3, 5); planet((4.6, 6.4, -20), .5, ("#90e8d8", "#d0fff0"), 3, seed=3); stardust(40, (-8, 8), (0, 9), (-28, -22), (.03, .06), seed=15)
    # the great brass telescope looks out through the gap
    q = local((0, G, -4.0)); q(lathe([(0, 0), (.95, 0), (.95, .12), (.78, .16), (.72, .34), (.30, .42), (.22, .95), (.34, 1.05), (0, 1.05)], 44), DK); [q(tb(ring(r, y, 44), .024, 7, True), GOLD, "gold") for r, y in ((.95, .12), (.72, .34), (.34, 1.05))]; d = np.array([.42, .72, -.56]); d /= np.linalg.norm(d); x = np.cross(d, [0, 0, 1.0]); x /= np.linalg.norm(x); y_ = np.cross(x, d); M = np.stack([x, d, y_]); put = lambda pr, c, cls="gold", n=40: (lambda m: q((m[0] @ M + [0, 1.42, 0], m[1]), c, cls))(lathe(pr, n))
    put([(0, -.95), (.10, -.95), (.10, -.72), (.17, -.70), (.17, .05), (.25, .08), (.25, .95), (.33, 1.0), (.33, 1.75), (.37, 1.78), (.37, 1.86), (.30, 1.86), (.28, 1.70), (0, 1.70)], "#ffd890"); [put([(r, y0), (r + .035, y0 + .01), (r + .035, y0 + .06), (r, y0 + .07)], "#ff9ab0") for r, y0 in ((.17, -.45), (.25, .30), (.33, 1.25))]; put([(0, 1.72), (.28, 1.72)], ICE, "glow"); [q(tb([[s * .30, 1.05, 0], [s * .34, 1.45, 0]], .05, 9), GOLD, "gold") for s in (1, -1)]
    for s in (1, -1):
        # crystal columns holding lamps, golden armillary spheres and a sweep of steps
        for x, z, h in ((2.05, -4.15, 2.35), (3.55, -3.35, 2.9)):
            p = local((s * x, G, z)); p(lathe([(0, 0), (.36, 0), (.36, .10), (.26, .18), (.22, .30), (0, .30)], 28), PEARL); p(tb(ring(.30, .15, 28), .022, 6, True), GOLD, "gold"); crystal((s * x, G + .26, z), h * .74, .17, ("#90b0ff", "#d0a8ff")[x > 3], 0, .3, tip=.16); [crystal((s * x + np.sin(b) * .13, G + .26, z + np.cos(b) * .13), h * .30, .075, "#b8d8ff", -np.sin(b) * .22, b) for b in np.arange(5) * 1.257]; p(sphere((0, h, 0), .17, 20, 14), "#fff0d0", "glow"); th = np.linspace(0, PI2, 40, endpoint=False); [p(tb(np.stack([np.sin(th) * .29 * np.cos(w), h + np.cos(th) * .29, np.sin(th) * .29 * np.sin(w)], 1), .012, 6, True), GOLD, "gold") for w in (.3, 1.35)]; p(tb(ring(.33, h, 40), .014, 6, True), GOLD, "gold")
        q = local((s * 4.35, G, -2.05), -s * .8); [q(box(1.5, .16, .42, (0, .08 + .16 * k, -.34 * k), .015), shade(ST, 1.15 + .05 * k)) for k in range(4)]; [q(box(1.52, .014, .02, (0, .16 + .16 * k, .21 - .34 * k), .002), GOLD, "gold") for k in range(4)]; q(lathe([(0, .64), (.20, .64), (.17, .72), (.06, .80), (.06, 1.0), (.14, 1.05), (0, 1.05)], 24), PEARL, off=(0, 0, -1.02)); th = np.linspace(0, PI2, 44, endpoint=False)
        for w, l, r in ((0, 0, .48), (.9, .2, .45), (1.9, -.3, .42)): q(tb(np.stack([np.sin(th) * np.cos(w), np.cos(th) * np.cos(l) + np.sin(th) * np.sin(l) * .3, np.sin(th) * np.sin(w)], 1) * r + [0, 1.52, -1.02], .018, 7, True), GOLD, "gold")
        q(sphere((0, 1.52, -1.02), .17, 20, 14), CORAL if s < 0 else AQUA, "glow"); [q(sphere(np.array([np.sin(b) * .34, 1.52 + .1 * np.sin(b * 2), -1.02 + np.cos(b) * .34]), .045, 10, 7), CANDY[int(b * 2) % 6]) for b in (.4, 2.3, 4.4)]
        D, tt = drape(s * 1.52, s * 2.05, G + .1, 4.5, Z - .30, 4, .5, .06, tie=.36); add((D, tt), "#ff8fb0", face=(0, 0, 1)); add(soft((s * 1.72, 1.55, Z - .22), (.16, .05, .09), .6), GOLD, "gold")
        for k in range(5): add(tb([[s * (1.2 + .75 * k), 5.6, -2.6 - .2 * k], [s * (1.2 + .75 * k), 4.6 - .35 * (k % 2), -2.6 - .2 * k]], .004, 4), GOLD, "gold"); crystal((s * (1.2 + .75 * k), 4.42 - .35 * (k % 2), -2.6 - .2 * k), .22, .05, ("#ffd0e8", "#c8e0ff", "#fff0b8")[k % 3], 0, k); add(cut(star(.07), .03), LEMON, "glow", at=(s * (1.2 + .75 * k), 4.40 - .35 * (k % 2), -2.56 - .2 * k))
    q = local((0, 4.5, -2.4)); th = np.linspace(0, PI2, 60, endpoint=False)  # orrery chandelier
    for j, (r, c, sz) in enumerate(((.42, CORAL, .075), (.70, AQUA, .095), (1.02, LILAC, .12), (1.34, LEMON, .085))): q(tb(np.stack([np.sin(th) * r, .05 * np.sin(th * 1 + j) + .02 * j, np.cos(th) * r], 1), .012, 6, True), GOLD, "gold"); b = j * 2.1 + .6; q(sphere((np.sin(b) * r, .05 * np.sin(b + j) + .02 * j, np.cos(b) * r), sz, 18, 12), c); q(tb([[0, .45, 0], [np.sin(b + 1) * r, .04, np.cos(b + 1) * r]], .006, 4), GOLD, "gold")
    q(sphere((0, 0, 0), .20, 22, 15), "#fff0c0", "glow"); q(tb([[0, .2, 0], [0, 1.4, 0]], .016, 6), GOLD, "gold")
    return [("AREA", (-2.4, 4.6, 2.8), -.6, 240, (.94, .95, 1), 2.0), ("AREA", (0, 4.0, -7.4), 0, 120, (.90, .82, 1), 2.6)], [((0, 4.0, -2.4), 40, (1, .92, .78), .6), ((-3.3, 2.2, -2.1), 30, (1, .74, .82), .5), ((3.3, 2.2, -2.1), 30, (.70, .90, 1), .5)]


SPACE = {"toward": (-.55, .45, .70), "shade": (.46, .42, .74), "light": (.72, .66, .60), "haze": (.42, .34, .78), "amount": .35, "below": 1.6}
ROOMS = {"deck": (deck, dict(floor="#b8b0e8", world=((.62, .56, .86), .85), far=SPACE)),
    "moon": (moon, dict(floor="#a89cd4", world=((.52, .54, .90), .95), far=SPACE)),
    "disco": (disco, dict(floor="#5a48c0", world=((.52, .42, .86), .8), far=SPACE)),
    "pod": (pod, dict(floor="#ffc8c0", world=((.80, .62, .74), .85), far=SPACE)),
    "diner": (diner, dict(floor="#8fd8d8", world=((.62, .72, .84), .85), far=SPACE)),
    "observatory": (observatory, dict(floor="#4a60c8", world=((.46, .52, .92), .9), far=SPACE))}

if __name__ == "__main__":
    name = sys.argv[1]; fn, opts = ROOMS[name]
    main(f"galaxy-{name}", *(int(x) for x in sys.argv[2:]), build={f"galaxy-{name}": fn}, **opts)
