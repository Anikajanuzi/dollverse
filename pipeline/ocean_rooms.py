"""The six rooms of Ocean Kingdom, built with the toolkit in rooms.py.
   python3 pipeline/ocean_rooms.py <room> [samples]      rooms: see ROOMS at the end
Output: assets/sets/ocean-<room>.glb, baked like the others."""
import sys

import numpy as np

import rooms
import sets
from ocean_kit import fish2d, fluke2d, nautilus, scallop2d, seahorse2d, spire, starfish, valve
from places import kelp
from rooms import (G, INK, add, blend, box, dais, disc, drape, heart2d, lathe, leaves, local, lumps, main, neon, rgb, ring, shade, sign, soft, sphere, star2d, swag, tb)
from shapes import grid_tris, smooth
from spooky import cut, moon2d

rng = np.random.default_rng(47)
GOLD, PEARL, AQUA, TEAL, DEEP, CORAL, PINK, SAND, FOAM, LILAC, SUN = "#f0c25c", "#fff4ee", "#7fe6e0", "#1f9aa8", "#0f4f86", "#ff7f6a", "#ff8fc0", "#ffe2b4", "#e8fffa", "#b79cf4", "#ffd35c"
REEF = ("#ff7f6a", "#ff9ac8", "#ffb84c", "#b48af8", "#5fd8c8", "#ff6fa0")


# ---------------------------------------------------------------- shared pieces
def grand(at, s=1.0, a=AQUA, b=TEAL, edge=GOLD):
    dais((a, b), edge)
    for k in range(24):  # pearls and little shells run round the edge
        t = 2 * np.pi * k / 24; p = (np.sin(t) * 1.80, G + .085, np.cos(t) * 1.80)
        add(sphere(p, .034, 10, 8), PEARL) if k % 2 else add(cut(scallop2d(.055), .016), PINK if k % 4 else SUN, at=(np.sin(t) * 1.858, G + .015, np.cos(t) * 1.858), yaw=t)


def star(q, at, r, col, yaw=0.0, lie=False, roll=0.0):
    p, t = starfish(r); c, d = np.cos(roll), np.sin(roll); p = np.stack([p[:, 0] * c - p[:, 1] * d, p[:, 0] * d + p[:, 1] * c, p[:, 2]], 1)
    if lie: p = np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1)
    k = np.linalg.norm(p, axis=1) / r; q((p, t), blend(shade(col, 1.2), shade(col, .9), k), off=at, turn=yaw)


def tubes(at, h, col, n=9, seed=0, cls="matte", lit=None):
    """Organ-pipe sponge: open tubes of different heights."""
    g = np.random.default_rng(seed); at = np.array(at, float)
    for k in range(n):
        b = k * 2.4; d = .055 * h * k ** .62; H = h * g.uniform(.45, 1.0) * (1 - .035 * k); r = h * g.uniform(.055, .085); p = at + [np.sin(b) * d * 1.6, 0, np.cos(b) * d]
        add(lathe([(r * .7, 0), (r * .8, H * .5), (r * 1.05, H * .93), (r * 1.15, H), (r * .85, H), (r * .7, H * .85), (0, H * .8)], 16), blend(shade(col, .62), shade(col, 1.15), np.tile([0, .5, .9, 1, .9, .2, 0], 16)), cls, at=p, tilt=-.12 * np.sin(b) - .05)
        if lit: add(disc(ring(r * .82, H * .90, 14)), lit, "glow", at=p, tilt=-.12 * np.sin(b) - .05, face=(0, 1, 0))


def fan(at, h, col, seed=0, yaw=0.0, cls="matte"):
    """A sea fan: a flat lace of branches."""
    g = np.random.default_rng(seed); q = local(at, yaw); tips = []

    def grow(p, a, L, r, k):
        e = p + np.array([np.sin(a) * L, np.cos(a) * L, 0]); m = (p + e) / 2 + [g.normal(0, .06) * L, 0, 0]; q(tb([p, m, e], np.array([r, r * .85, r * .7]), 6), shade(col, .75 + .10 * (5 - k)), cls)
        if k == 0: tips.append(e); return
        for s in ((-1, 1) if k < 4 else (-1, 0, 1)): grow(e, a + s * g.uniform(.24, .46), L * g.uniform(.72, .88), r * .70, k - 1)
    grow(np.array([0, 0, 0.]), 0, h * .25, h * .038, 5)
    for t in tips: q(sphere(t, h * .013, 7, 5), shade(col, 1.35), cls)


def antler(at, h, col, seed=0, r=.06, cls="matte", tip=None, k0=3):
    """Staghorn coral."""
    g = np.random.default_rng(seed)

    def grow(p, d, L, r, k):
        e = p + d * L; m = (p + e) / 2 + g.normal(0, .08, 3) * L; add(tb([p, m, e], np.array([r, r * .84, r * .72]), 8), shade(col, .74 + .13 * (k0 - k)), cls)
        if k == 0: add(sphere(e, r * .80, 8, 6), tip or shade(col, 1.4), "glow" if tip else cls); return
        for s in range(3 if k == k0 else 2):
            v = d + g.normal(0, .62, 3) * [1.1, .2, .6]; v[1] = abs(v[1]) * .8 + .35; grow(e, v / np.linalg.norm(v), L * g.uniform(.66, .92), r * .74, k - 1)
    grow(np.array(at, float), np.array([0, 1.0, 0]), h * .30, r, k0)


def brain(at, r, col, seed=0):
    """A round coral with winding grooves."""
    p, t = sphere((0, 0, 0), 1, 54, 28); f = np.sin(p[:, 0] * 11 + 2.2 * np.sin(p[:, 1] * 6 + seed) + 1.7 * np.cos(p[:, 2] * 7)) ; k = np.clip(f * 1.6, -1, 1) * .5 + .5; add((p * (1 + .045 * k)[:, None] * [r, r * .72, r], t), blend(shade(col, .58), shade(col, 1.12), k), at=at)


def anemone(at, r, col, tip, n=34, cls="matte"):
    at = np.array(at, float); add(lathe([(0, 0), (r, 0), (r * .82, r * .5), (r * 1.05, r * .8), (0, r * .8)], 18), shade(col, .8), at=at)
    for j in range(n):
        b = j * 2.4; d = r * (j / n) ** .5; c = np.array([np.sin(b), 0, np.cos(b)]); p = at + [0, r * .7, 0] + c * d; q = p + c * d * .7 + [0, r * 1.0, 0]; e = q + c * r * .28 + [.10 * r * np.sin(j), r * .30, 0]; add(tb([p, q, e], np.array([.13, .12, .09]) * r, 6), col, cls); add(sphere(e, .15 * r, 8, 6), tip, "glow")


def rock(at, s, col="#7c86c8", seed=0, cls="matte"):
    p, t = sphere((0, 0, 0), 1, 22, 14); k = lumps(p, 2.2, seed * 1.7 + .3); add((p * (1 + .22 * k)[:, None] * np.array(s), t), blend(shade(col, .70), shade(col, 1.16), p[:, 1] * .5 + .5 + .15 * k), cls, at=at)


def reef(x, z, s, w=1.0, seed=0, lit=None):
    """A garden of corals on rocks, for a corner."""
    g = np.random.default_rng(seed); c = lambda: REEF[g.integers(6)]
    for k in range(4): rock((x + g.uniform(-.5, .5) * w, G + .03, z + g.uniform(-.25, .25)), np.array([.36, .20, .28]) * s * g.uniform(.7, 1.3), ("#8a8ad8", "#6f9ad0", "#a08ad8")[k % 3], k + seed)
    fan((x - .30 * w * s, G + .12, z - .16), 1.15 * s, c(), seed + 1, .2); antler((x + .34 * w * s, G + .10, z - .05), .92 * s, c(), seed + 2); tubes((x + .02, G + .12, z + .14), .56 * s, c(), 8, seed + 3, lit=lit); brain((x - .46 * w * s, G + .10, z + .24), .20 * s, c(), seed); anemone((x + .50 * w * s, G + .08, z + .26), .115 * s, c(), "#fff0c8")
    star(add_at, (x + .16 * s, G + .16, z + .34), .10 * s, c(), 0, True)


def add_at(m, col, cls="matte", off=(0, 0, 0), turn=0.0, **k): add(m, col, cls, at=off, yaw=turn, **k)


def swimmer(at, s, a, b, yaw=0.0, kind=0, cls="matte"):
    """0 angelfish, 1 clownfish, 2 long and slim."""
    q = local(at, yaw); sc = ((.74, 1, .24), (1, .60, .34), (1.35, .34, .24))[kind]; p, t = sphere((0, 0, 0), 1, 26, 16); f = np.sin(p[:, 0] * (7, 6, 9)[kind] + 1.2); p = p * sc; q((p * s, t), blend(a, b, np.clip(f * 5, 0, 1)), cls)
    L = sc[0]; q(cut(np.array([[-L * .9, 0], [-L - .50, .52], [-L - .34, 0], [-L - .50, -.52]]) * s, .05 * s), b, cls)
    if kind == 0: [q(cut(np.array([[.25, .8], [-.55, 1.75], [-.62, 1.1], [-.45, .6]]) * [s, s * k], .04 * s), b, cls) for k in (1, -1)]
    else: q(cut(np.array([[.4, .4], [-.1, .85], [-.6, .72], [-.6, .25]]) * [s, s * (1 if kind == 1 else .6)], .04 * s), b, cls)
    for z in (1, -1): q(sphere((L * .62 * s, .12 * s, sc[2] * .80 * s * z), .13 * s, 9, 7), "#ffffff", cls); q(sphere((L * .66 * s, .12 * s, sc[2] * 1.02 * s * z), .075 * s, 8, 6), INK, cls)


def seahorse(at, h, col, yaw=0.0, belly=PEARL, crown=GOLD):
    """A statue: curled tail, ridged belly, small crown."""
    q = local(at, yaw); c = np.array([[.10, .30], [.02, .12], [-.12, .10], [-.16, .24], [-.06, .30], [-.00, .20]])[::-1]; k = np.linspace(0, 1, 60); from_ = np.r_[c, [[.18, .44], [.12, .62], [-.02, .78], [.0, .98], [.08, 1.10]]]
    from scipy.interpolate import CubicSpline
    s = CubicSpline(np.linspace(0, 1, len(from_)), from_)(k) * h * .8; r = h * np.interp(k, [0, .3, .52, .68, .80, .90, 1], [.018, .040, .072, .105, .085, .062, .070]); r = r * (1 + .10 * np.sin(k * 90)); q(tb(np.c_[s, 0 * k], r, 14), col); hd = s[-1]
    q(sphere((hd[0] + .02 * h, hd[1] + .02 * h, 0), .085 * h, 16, 11, (1.1, 1, .9)), col); q(tb([[hd[0] + .06 * h, hd[1] + .01 * h, 0], [hd[0] + .20 * h, hd[1] - .05 * h, 0]], np.array([.042, .032]) * h, 10), col); q(sphere((hd[0] + .21 * h, hd[1] - .053 * h, 0), .036 * h, 9, 7), shade(col, .8))
    for z in (1, -1): q(sphere((hd[0] + .055 * h, hd[1] + .045 * h, z * .070 * h), .020 * h, 9, 7), INK)
    for j in range(5): q(tb([[hd[0] + (-.04 + .03 * j) * h, hd[1] + .08 * h, 0], [hd[0] + (-.06 + .04 * j) * h, hd[1] + (.16 + .02 * (j % 2)) * h, 0]], np.array([.014, .004]) * h, 6), crown, "gold")
    i = 36; o = np.array([[0, 0], [-.20, .10], [-.24, -.02], [-.18, -.06], [-.20, -.14], [-.02, -.12]]) * h; q(cut(o, .022 * h), belly, off=(s[i][0] - .05 * h, s[i][1], 0))


def bubbles(n, x, y, z, r, seed=0, col="#e8fcff"):
    g = np.random.default_rng(seed)
    for _ in range(n): add(sphere((g.uniform(*x), g.uniform(*y), g.uniform(*z)), g.uniform(*r), 14, 10), col, "glass")


def lampjelly(at, r, col, cord=None, seed=0, long=2.4, soft_=False):
    """A sleeping jellyfish that gives light."""
    q = local(at); a = np.linspace(0, np.pi / 2, 12); q(lathe(np.r_[[(0, .10 * r), (r * .7, .06 * r)], np.c_[np.cos(a) * r, np.sin(a) * r * .92]], 34, 9, .10, -1, r * .4), col, "matte" if soft_ else "glow")
    if soft_: [q(sphere((np.sin(j * 2.4) * r * 1.0 * np.sin(e), .92 * r * np.cos(e), np.cos(j * 2.4) * r * np.sin(e)), r * .045, 8, 6), PEARL, "glow") for j, e in enumerate(np.linspace(.15, 1.35, 26))]
    for k in range(9): b = k * 2 * np.pi / 9; q(sphere((np.sin(b) * r * .98, .0, np.cos(b) * r * .98), r * .10, 8, 6), PEARL, "glow")
    for k in range(10):
        b = k * 2 * np.pi / 10 + .2; t = np.linspace(0, 1, 16); d = r * (.78 if k % 2 else .35); q(tb(np.stack([np.sin(b) * d + .13 * r * np.sin(t * 8 + k + seed), -t * r * (long + .5 * (k % 3)), np.cos(b) * d + .10 * r * np.cos(t * 7 + k)], 1), (.045 if k % 2 else .075) * r * (1.15 - t), 6), shade(col, 1.0 if k % 2 else 1.2), "glow" if k % 2 else "matte")
    if cord: q(tb([[0, .9 * r, 0], [0, cord - at[1], 0]], .008, 5), GOLD, "gold")


def weeds(n, x, z, h, seed=0, cols=("#2fae8c", "#58c878", "#1f8a8a"), w=.10):
    g = np.random.default_rng(seed)
    for k in range(n): kelp((g.uniform(*x) * (1 if k % 2 else -1), G, g.uniform(*z)), g.uniform(*h), cols[k % 3], k * 1.7 + seed, w)


def hills(seed, cols, n=30, z=(-19, -8.5), y=(-3.4, -.9)):
    g = np.random.default_rng(seed)
    for k in range(n): r = g.uniform(.8, 2.1); add(sphere((g.uniform(-13, 13), g.uniform(*y), g.uniform(*z)), r, 13, 9, (1.5, .8, 1)), cols[k % len(cols)], "far")


def farschool(seed, n, cols, x=6.5, y=(1.2, 5.2), z=(-14, -8.5)):
    g = np.random.default_rng(seed)
    for k in range(n): swimmer((g.uniform(-x, x), g.uniform(*y), g.uniform(*z)), g.uniform(.09, .17), cols[k % len(cols)], shade(cols[k % len(cols)], 1.25), 0 if g.random() < .5 else np.pi, k % 3, "far")


def tower(at, r, h, wall, roof, trim=PEARL, turns=4.5, rh=2.6, seed=0, cls="matte", gold="gold", lit="#fff0a8", winds=3):
    """A castle tower whose roof is a conch."""
    q = local(at); q(lathe([(r * 1.16, 0), (r * 1.12, .10 * r), (r, .4 * r), (r * .90, h * .9), (r * 1.10, h * .97), (r * 1.22, h), (0, h)], 30, 10, .06, .4 * r, h * .9), wall, cls); q(tb(ring(r * 1.18, h, 34), r * .085, 8, True), trim, cls); q(tb(ring(r * 1.02, h * .9, 34), r * .04, 6, True), GOLD, gold)
    (p, t), k, u = spire(r * 1.24, r * rh, turns, 44, 64, .20, .82); q((p + [0, h, 0], t), blend(shade(roof, .66), shade(roof, 1.12), k), cls); q(sphere((0, h + r * rh + .06 * r, 0), r * .16, 12, 9), PEARL if cls == "matte" else "#fff2dc", cls if cls == "matte" else "glow")
    for j in range(winds):
        b = (.0, .75, -.75)[j % 3]; y = h * (.32 + .45 * j / max(winds - 1, 1)); w = local(np.array(at) + [np.sin(b) * r * .97, y, np.cos(b) * r * .97], b); o = np.r_[[[-.5, 0], [.5, 0]], np.stack([np.cos(np.linspace(0, np.pi, 10)) * .5, .9 + np.sin(np.linspace(0, np.pi, 10)) * .6], 1)] * r * .34; w(cut(o, .03), lit, "glow"); 
        if cls == "matte": w(tb(np.c_[o[2:], np.full(10, .03)], r * .035, 6), trim)


# ---------------------------------------------------------------- the castle gates
def gate():
    grand(None, a="#9ff0e4", b="#2a8fb0"); WALL, WALL2, ROOF = "#7fd4dc", "#4fb0c8", "#ff8a78"; Z = -4.9
    # the gatehouse: a deep arch between two great conch towers
    for s in (1, -1):
        tower((s * 1.95, G, Z + .10), .74, 3.35, WALL, ROOF, seed=1, winds=3); tower((s * 3.55, G, Z - .35), .60, 2.35, "#96dce4", "#c08af0", seed=2, rh=2.4, winds=2); tower((s * 4.95, G, Z + .35), .55, 2.95, WALL, "#ffb45c", seed=3, rh=2.4, winds=2); add(box(3.2, 1.55, .5, (s * 3.7, G + .78, Z - .1)), WALL2); add(box(3.3, .14, .62, (s * 3.7, G + 1.58, Z - .1), .02), PEARL)
        for k in range(8): add(cut(scallop2d(.20), .14), PEARL if k % 2 else "#ffc8d8", at=(s * (2.55 + .36 * k), G + 1.72, Z + .02))
    a = np.linspace(0, np.pi, 40); R = 1.10; sp = 1.75; H = 3.25; o = np.r_[[[-1.45, 0], [-1.45, H], [1.45, H], [1.45, 0], [R, 0]], np.c_[np.cos(a) * R, sp + np.sin(a) * R * 1.05], [[-R, 0]]]; add(cut(o, .8), WALL, at=(0, G, Z)); add(box(3.0, .16, 1.0, (0, G + H + .04, Z), .02), PEARL)
    arc = np.r_[[[R, 0]], np.c_[np.cos(a) * R, sp + np.sin(a) * R * 1.05], [[-R, 0]]]; add(tb(np.c_[arc * [1.05, 1.02], np.full(len(arc), Z + .44)] + [0, G, 0], .10, 10), PEARL); add(tb(np.c_[arc * [.97, .985], np.full(len(arc), Z + .42)] + [0, G, 0], .035, 7), GOLD, "gold")
    (p, t), k, w = __import__("places").scallop(.72, 11); add((p, t), blend("#fff4ee", CORAL, np.clip(k * 1.05 - .1 + .15 * w, 0, 1)), at=(0, G + H - .30, Z + .62), face=(0, 0, 1)); add((p - [0, 0, .05], t), shade(CORAL, .8), at=(0, G + H - .30, Z + .62), face=(0, 0, -1)); add(sphere((0, G + H - .10, Z + .84), .16, 18, 13), "#fffaf4")
    # gates of gilded waves, standing open; the city glows behind
    for s in (1, -1):
        q = local((s * R * .96, G, Z + .30), s * .95); q(tb([[0, 0, 0], [0, 2.3, 0]], .035, 8), GOLD, "gold"); q(tb([[-s * .95, 0, 0], [-s * .95, 2.62, 0]], .030, 8), GOLD, "gold")
        for y in (.08, 1.2, 2.2): q(tb([[0, y, 0], [-s * .95, y + (.25 if y > 2 else 0), 0]], .024, 7), GOLD, "gold")
        for j in range(5): x = -s * (.16 + .16 * j); yy = np.linspace(.1, 2.25, 36); q(tb(np.stack([x + .045 * np.sin(yy * 8 + j), yy, 0 * yy], 1), .014, 6), GOLD, "gold")
        q(cut(seahorse2d(.36) * [s * -1, 1], .05), PEARL, off=(-s * .47, 1.62, .04)); q(cut(scallop2d(.17), .05), PINK, off=(-s * .47, .58, .04))
    for k, (x, z, r, h) in enumerate(((0, -13, .8, 4.4), (-1.5, -12, .5, 3.0), (1.6, -12, .5, 3.2), (-6.5, -15, .9, 4.6), (6.6, -15, .9, 5.0), (-9.6, -16, 1.0, 5.6), (9.6, -16, .9, 4.8), (-3.4, -17, .8, 6.2), (3.4, -17, .8, 6.6))): tower((x, -1.6, z), r, h, ("#8fc8ec", "#a8d8f0", "#9fb8f0")[k % 3], ("#ff9cb0", "#c8a0f4", "#ffc48a")[k % 3], cls="far", gold="far", winds=5)
    # seahorse guards on shell plinths, lamps on coral posts, the shell path
    for s in (1, -1):
        q = local((s * 2.55, G, -3.05)); q(lathe([(0, 0), (.42, 0), (.42, .10), (.30, .18), (.27, .52), (.38, .62), (.38, .70), (0, .70)], 30), PEARL); q(tb(ring(.33, .58, 32), .022, 6, True), GOLD, "gold"); q(cut(scallop2d(.17), .05), CORAL, off=(0, .28, .28)); seahorse((s * 2.55 - s * .02, G + .58, -3.05), 1.55, "#ffb0a4" if s > 0 else "#ffc488", 0 if s < 0 else np.pi)
        x, z = s * 1.62, -3.35; add(tb([[x, G, z], [x + .02 * s, G + .8, z], [x, G + 1.45, z]], np.array([.06, .042, .035]), 9), CORAL); [add(tb([[x, G + y_, z], [x + d_ * .16, G + y_ + .16, z + .04]], np.array([.03, .014]), 7), CORAL) for y_, d_ in ((.55, 1), (.8, -1), (1.05, 1))]; add(sphere((x, G + 1.62, z), .17, 18, 13), "#fff2c0", "glow"); [add(tb(np.stack([x + np.sin(b_) * .19 * np.sin(np.linspace(.3, 2.8, 12)), G + 1.62 - .20 * np.cos(np.linspace(.3, 2.8, 12)), z + np.cos(b_) * .19 * np.sin(np.linspace(.3, 2.8, 12))], 1), .012, 5), GOLD, "gold") for b_ in np.arange(6) * np.pi / 3]
        reef(s * 3.75, -2.25, 1.10, 1.1, 10 + (s > 0) * 7); reef(s * 4.55, -.85, .75, .9, 30 + (s > 0) * 9)
        for k in range(3): c = swag((s * (1.95 + 1.6 * k), 3.05 - .5 * k, -4.0), (s * (3.55 + 1.5 * k), 2.55 - .1 * k, -4.0), .35, 0, 16); add(tb(c, .012, 5), GOLD, "gold"); [add(cut(np.array([[-.09, 0], [.09, 0], [0, -.22]]), .015), REEF[(j + k) % 6], at=c[j]) for j in range(1, 15, 2)]
    for k in range(9): add(cut(scallop2d(.17), .035), (PEARL, "#ffd0d8", "#ffe8b8")[k % 3], at=(.30 * np.sin(k * 2.2), G + .02, -2.15 - .30 * k), tilt=0) if False else add(soft((.28 * np.sin(k * 2.2), G + .012, -2.1 - .30 * k), (.24, .025, .13), .6), (PEARL, "#ffd8d0", "#ffeac4")[k % 3])
    weeds(16, (4.0, 5.6), (-4.2, -1.6), (1.2, 3.0), 3); hills(5, ("#4f9ad8", "#5fb0d8", "#7a94dc")); farschool(8, 26, ("#ffc07a", "#a0d8ff", "#ffa0b8", "#d8c0ff"))
    for k, (x, y, z, s_, yaw, kd, a_, b_) in enumerate(((-2.75, 2.25, -2.6, .13, .3, 1, "#ff8a3c", "#ffffff"), (-3.15, 2.05, -2.8, .10, .3, 1, "#ff8a3c", "#ffffff"), (2.9, 2.45, -2.7, .14, np.pi - .3, 0, "#ffd84c", "#6f5af0"), (3.35, 2.15, -2.8, .11, np.pi - .3, 0, "#ffd84c", "#6f5af0"), (-1.1, 3.95, -3.4, .10, .1, 2, "#ff7fb4", "#ffd0e4"), (-1.5, 4.08, -3.4, .08, .1, 2, "#ff7fb4", "#ffd0e4"), (1.2, 4.1, -3.4, .09, np.pi, 2, "#5fd8e8", "#d0ffff"))): swimmer((x, y, z), s_, a_, b_, yaw, kd)
    bubbles(16, (-4, 4), (1.2, 4.4), (-3.4, -1.8), (.03, .10), 4)
    return [("AREA", (-2.4, 4.8, 2.8), -.6, 270, (.94, 1, .98), 2.0), ("AREA", (0, 3.6, -7.0), 0, 90, (1, .9, .8), 2.4)], [((0, 1.6, -4.4), 18, (1, .86, .62), .4), ((-3.4, 2.4, -2.4), 30, (.8, 1, .98), .5), ((3.4, 2.4, -2.4), 30, (1, .86, .9), .5)]


# ---------------------------------------------------------------- a mermaid's bedroom
def clam():
    grand(None, a="#ffc4dc", b="#8a6ad8"); Z = -4.7; WALL, WALL2 = "#8aa4f4", "#6a74dc"
    # a cave wall, softly lumpy, with three round windows on the reef
    u, v = np.meshgrid(np.linspace(-5.4, 5.4, 190), np.linspace(0, 5.2, 92), indexing="ij"); wins = ((-3.1, 2.35, .82), (3.1, 2.35, .82)); d = np.min([np.hypot(u - x, v - y) / r for x, y, r in wins], 0); q = np.stack([u, v + G, Z + .10 * np.sin(u * 2.1 + np.sin(v * 1.7)) * np.cos(v * 2.3) + .05 * np.sin(u * 5.1 + v * 3.3)], -1).reshape(-1, 3); T = grid_tris(190, 92); keep = (d.ravel()[T] > 1).all(1); add((q, T[keep]), blend("#b08af0", "#6fc4ec", np.clip(q[:, 1] / 4.6 + .16 * np.sin(q[:, 0] * 2.1 + np.sin(q[:, 1] * 1.7)) * np.cos(q[:, 1] * 2.3), 0, 1)), face=(0, 0, 1))
    for x, y, r in wins:
        a = np.linspace(0, 2 * np.pi, 60, endpoint=False); c = np.stack([x + np.cos(a) * r, G + y + np.sin(a) * r, np.full(60, Z + .10)], 1); add(tb(c, .13, 12, True), "#ffb8d8"); add(tb(c * 1, .03, 6, True), GOLD, "gold", at=(0, 0, .12)); [add(sphere((x + np.cos(b) * r, G + y + np.sin(b) * r, Z + .24), .055, 10, 8), PEARL) for b in np.arange(12) * np.pi / 6]
        for t in (0, np.pi / 3, 2 * np.pi / 3): add(tb([[x - np.cos(t) * r, G + y - np.sin(t) * r, Z + .02], [x, G + y, Z + .02], [x + np.cos(t) * r, G + y + np.sin(t) * r, Z + .02]], .022, 6), "#ffd8ea")
        for s in (1, -1): kelp((x + s * (r + .18), G + .55, Z + .32), 2.65, "#2fae9c", x + s, .11); kelp((x + s * (r + .32), G + .35, Z + .36), 2.2, "#57c88a", x + s * 2, .10)
    for s in (1, -1): add(box(.3, 5.2, 6, (s * 5.1, G + 2.6, -2.0)), WALL2)
    # the bed: a giant clam, open, with a tufted cushion and a pearl for a night light
    C = np.array([0, G + .22, -3.15]); (p, t), k, w = valve(1.46, 6, .24, .085); col = blend("#ffe8f4", "#a06ae8", np.clip(k ** 3 * 1.2 + .10 * w * k, 0, 1)); add((p, t), col, at=C, face=(0, 1, 0)); add((p - [0, .05, 0], t), blend("#c8a8f0", "#7a50c8", np.clip(.5 + .5 * w, 0, 1)), at=C, face=(0, -1, 0))
    e = p.reshape(160, 22, 3)[:, -1]; add(tb(e, .045, 9), "#ff9ad0", at=C)
    from places import scallop
    (p2, t2), k2, w2 = scallop(2.05, 8, 1.28, .26, 200, 30); U = C + [0, .16, -.62]; p2 = p2 * [1.06, .98, 1]; add((p2, t2), blend("#fff2f8", "#b07cf0", np.clip(k2 ** 1.7 + .16 * w2 * k2, 0, 1)), at=U, face=(0, 0, 1)); add((p2 - [0, 0, .08], t2), "#8a5ad0", at=U, face=(0, 0, -1)); g2 = p2.reshape(200, 30, 3); add(tb(g2[:, -1], .055, 9), "#ff9ad0", at=U)
    for i in np.linspace(12, 187, 15).astype(int): add(sphere(g2[i, -1] + [0, .03, .07], .080, 14, 10), PEARL, at=U)
    for i in np.linspace(24, 175, 8).astype(int): add(tb(g2[i, 4:] + [0, 0, .03], np.linspace(.010, .022, 26), 6), "#ffd0ea", at=U)
    for x_, y_, r_, c_ in ((-1.62, 3.35, .20, CORAL), (1.62, 3.35, .20, SUN), (-4.35, 3.55, .22, PINK), (4.35, 3.55, .22, AQUA), (-4.5, 1.6, .18, SUN), (4.55, 1.4, .18, LILAC), (-1.75, .9, .15, PINK), (1.8, .95, .15, AQUA)): star(add_at, (x_, y_, Z + .22), r_, c_, 0, False, x_)
    for x_, y_, r_, c_ in ((-2.0, 4.0, .24, "#ffc4dc"), (2.0, 4.0, .24, "#ffe0b0"), (-.95, 4.25, .17, "#d8c4ff"), (.95, 4.25, .17, "#b8f4ec"), (-4.6, 2.5, .22, "#ffd8c0"), (4.65, 2.5, .22, "#ffc4dc")): add(cut(scallop2d(r_), .07), c_, at=(x_, y_, Z + .22)); [add(tb([[x_ + np.sin(b_) * .05, y_, Z + .27], [x_ + np.sin(b_) * r_ * .92, y_ + np.cos(b_) * r_ * .92, Z + .27]], .008, 5), "#ffffff") for b_ in (-.8, -.4, 0, .4, .8)]
    add(soft((0, .30, .05), (1.02, .16, .78), .55), "#ff9cc8", at=C)
    for i in range(7):
        for j in range(4): x, z = -.72 + .24 * i + .12 * (j % 2), -.35 + .27 * j; add(sphere((x, .455 - .05 * (abs(x) > .7), z), .022, 8, 6), PEARL, at=C)
    add(soft((0, .42, .42), (.96, .09, .40), .5), "#6fd8dc", at=C); [add(tb([[x, .505 - .06 * abs(x), .06], [x * 1.02, .50 - .05 * abs(x), .45], [x * 1.04, .40, .80]], .012, 6), "#b8fff4", at=C) for x in np.linspace(-.8, .8, 9)]
    for x, z, r, c in ((-.42, -.40, .24, "#fff6fa"), (.42, -.40, .24, "#fff6fa")): add(soft((x, .56, z), (.32, .20, .13), .6), c, at=C, tilt=0)
    p, t = starfish(.27, .34); add((p, t), SUN, at=C + [0, .66, -.18]); add(cut(scallop2d(.17), .10), "#ff7fb0", at=C + [-.02, .47, -.02])
    # vanity of coral with a bubble mirror; a shell chest of drawers
    q = local((3.35, G, -3.35), -.42); q(soft((0, .80, 0), (.72, .055, .30), .4), "#fff0ea"); [q(tb([[x, 0, z], [x * .85, .4, z * .7], [x * 1.02, .78, z]], np.array([.05, .032, .045]), 8), CORAL) for x in (-.55, .55) for z in (-.18, .18)]; [q(tb([[s * .50, .40, -.1], [s * .28, .62, -.1], [s * .34, .76, -.1]], np.array([.03, .024, .014]), 7), CORAL) for s in (1, -1)]
    a = np.linspace(0, 2 * np.pi, 44, endpoint=False); q(disc(np.c_[np.cos(a) * .46, 1.42 + np.sin(a) * .50, np.full(44, -.10)]), "#d0f4ff", "gold", face=(0, 0, 1)); q(tb(np.c_[np.cos(a) * .47, 1.42 + np.sin(a) * .51, np.full(44, -.09)], .045, 9, True), "#ffb0d4"); [q(sphere((np.cos(b) * .52, 1.42 + np.sin(b) * .56, -.07), .045, 10, 8), PEARL) for b in np.linspace(0, 2 * np.pi, 16, endpoint=False)]; q(cut(scallop2d(.20), .06), SUN, off=(0, 2.0, -.06))
    for k, (x, r, hh, c) in enumerate(((-.50, .06, .20, "#ff9ac8"), (-.34, .045, .26, AQUA), (.36, .055, .18, LILAC), (.52, .045, .24, SUN))): q(lathe([(0, 0), (r, 0), (r * 1.1, hh * .4), (r * .4, hh * .7), (r * .4, hh * .85), (0, hh * .85)], 16), c, off=(x, .85, .02)); q(sphere((x, .85 + hh, .02), r * .5, 9, 7), PEARL)
    q(lathe([(0, 0), (.22, 0), (.24, .06), (.10, .20), (.09, .30), (.24, .42), (.26, .48), (0, .50)], 24, 8, .08), "#ff9cc8", off=(0, 0, .72)); (p, t), k = nautilus(.13); q((p, t), blend("#fff2e4", "#ff9a7a", (np.sin(k * 60) > .2) * k), off=(.08, .95, .06))
    q = local((-3.35, G, -3.35), .42)
    for j in range(3): (p, t) = soft((0, .22 + .37 * j, 0), (.62 - .05 * j, .19, .30), .35); q((p, t), ("#7fdcd8", "#ffb0cc", "#ffd890")[j]); q(cut(scallop2d(.13), .04), PEARL, off=(0, .19 + .37 * j, .31)); q(tb([[-.42, .10 + .37 * j, .29], [-.42, .33 + .37 * j, .29], [.42, .33 + .37 * j, .29], [.42, .10 + .37 * j, .29]], .010, 5, True), GOLD, "gold")
    (p, t), k, u_ = spire(.15, .46, 5, 30, 50, .25, .9); q((p, t), blend("#d86a8a", "#ffd0c4", k), off=(-.30, 1.16, 0)); star(q, (.10, 1.24, .05), .13, CORAL); antler(np.array([-3.35, G + 1.14, -3.35]) + [.32, 0, -.1], .62, "#ff9ab4", 5, .034)
    # jellyfish lamps, strings of pearls, bubbles
    for k, (x, y, z, r, c) in enumerate(((-1.75, 3.35, -2.9, .26, "#ffb0dc"), (1.8, 3.15, -2.9, .30, "#b8a8ff"), (-4.0, 3.75, -2.5, .22, "#a0f0f0"), (4.05, 3.8, -2.5, .22, "#ffd8a8"))): lampjelly((x, y, z), r, c, 5.0, k)
    for s in (1, -1):
        for k in range(3): c = swag((s * .15, 4.75, -4.2 + .1 * k), (s * (2.0 + 1.3 * k), 4.6, -4.2 + .1 * k), .55 + .12 * k, 0, 22); [add(sphere(i, .038, 8, 6), PEARL) for i in c]
        reef(s * 4.45, -1.35, .72, .8, 50 + (s > 0) * 5)
    add(cut(fluke2d(.50), .10), "#ffb8dc", at=(0, 3.78, Z + .30)); add(sphere((0, 3.82, Z + .42), .10, 14, 10), PEARL)
    # what swims past the windows
    hills(12, ("#4a78d0", "#5a90d8", "#6a7ad8"), 22); farschool(13, 30, ("#ffb07a", "#ffe08a", "#ff9ac0", "#a8f0ff"), 5.5, (1.0, 3.6), (-9, -6)); [fan((x, G + .9 - .2 * k, -6.2), 1.6, ("#ff8a9a", "#c88af4")[k % 2], 70 + k, 0, "far") for k, x in enumerate((-3.6, -2.7, 2.6, 3.6))]; bubbles(12, (-4, 4), (1.4, 4.4), (-3.2, -1.8), (.03, .085), 9)
    return [("AREA", (-2.4, 4.4, 2.8), -.6, 230, (1, .94, .98), 2.0)], [((0, 2.6, -2.2), 34, (1, .80, .92), .5), ((-3.3, 2.8, -2.2), 28, (.78, .90, 1), .5), ((3.3, 2.8, -2.2), 28, (.92, .82, 1), .5)]


# ---------------------------------------------------------------- the captain's cabin of a sunken ship
def chest(at, yaw, s=1.0, seed=0):
    g = np.random.default_rng(seed); q0 = local(at, yaw); q = lambda m, c, cl="matte", off=(0, 0, 0), **k: q0((np.asarray(m[0]) * s, m[1]), c, cl, np.array(off) * s, **k); q(box(.95, .44, .56, (0, .22, 0), .015), "#a85c38"); [q(box(.95, .012, .57, (0, y, 0), 0), "#7a3f28") for y in (.15, .30)]; [q(box(.07, .46, .59, (x, .22, 0), .005), GOLD, "gold") for x in (-.42, 0, .42)]
    a = np.linspace(0, np.pi, 18); lid = np.stack([np.cos(a) * .28, np.sin(a) * .24], 1); P = np.stack([np.stack([np.full(18, x), .70 + lid[:, 0] * .98, -.36 - lid[:, 1]], 1) for x in (-.475, .475)], 0).reshape(-1, 3); q((P, grid_tris(2, 18)), "#b86a40", face=(0, 0, -1)); q((P + [0, 0, .014], grid_tris(2, 18)), "#8a4a30", face=(0, 0, 1)); [q(tb(np.stack([np.full(18, x), .70 + lid[:, 0], -.36 - lid[:, 1] + .02], 1), .03, 6), GOLD, "gold") for x in (-.44, 0, .44)]
    q(soft((0, .42, 0), (.43, .15, .23), .6), GOLD, "gold")
    for k in range(60):
        x, z = g.uniform(-.40, .40), g.uniform(-.20, .24); y = .56 - .45 * x * x - .8 * z * z; j = k % 4
        q(lathe([(0, 0), (.045, 0), (.045, .012), (0, .012)], 14), GOLD, "gold", off=(x, y, z), tilt=g.uniform(-.6, .6)) if j < 2 else q(sphere((x, y, z), .032, 9, 7), PEARL) if j == 2 else q(sphere((x, y + .01, z), .040, 6, 4), REEF[k % 6], "gold")
    c = swag((-.30, .52, .20), (.36, .50, .22), .22, 0, 20) + np.outer(np.sin(np.linspace(0, np.pi, 20)), [0, 0, .12]); [q(sphere(i, .026, 8, 6), PEARL) for i in c]; q(tb(ring(.10, 0, 24) @ np.array([[1, 0, 0], [0, .9, -.4], [0, .4, .9]]) + [.18, .60, .02], .016, 6, True), GOLD, "gold")


def lantern(at, h=.34, col="#ffd88a", top=None):
    q = local(at); q(lathe([(0, 0), (h * .38, 0), (h * .38, .06 * h), (0, .06 * h)], 12), "#c89040", "gold"); q(sphere((0, h * .45, 0), h * .27, 14, 10, (1, 1.25, 1)), col, "glow"); [q(tb([[np.sin(b) * h * .34, .05 * h, np.cos(b) * h * .34], [np.sin(b) * h * .36, .45 * h, np.cos(b) * h * .36], [np.sin(b) * h * .26, .84 * h, np.cos(b) * h * .26]], .035 * h, 6), "#c89040", "gold") for b in np.arange(6) * np.pi / 3]; q(lathe([(h * .32, .82 * h), (h * .16, .98 * h), (0, 1.05 * h)], 14), "#c89040", "gold"); q(tb(np.c_[np.sin(np.linspace(0, 6.28, 14, endpoint=False)) * .10 * h, 1.13 * h + np.cos(np.linspace(0, 6.28, 14, endpoint=False)) * .10 * h, np.zeros(14)], .02 * h, 5, True), "#c89040", "gold")
    if top: q(tb([[0, 1.2 * h, 0], [0, top - at[1], 0]], .010, 5), "#8a6a4a")


def barrel(at, h=.72, tilt=0.0, yaw=0.0, open_=None):
    q = local(at, yaw); r = h * .36; t = np.linspace(0, 1, 9); q(lathe(np.r_[[(0, 0)], np.c_[r * (1 + .20 * np.sin(t * np.pi)), t * h], [(r * .9, h), (r * .88, h * .93), (0, h * .93)]], 22, 11, .03), "#a8683c", tilt=tilt); [q(tb(ring(r * (1.02 + .20 * np.sin(y * np.pi)), y * h, 24), .018, 6, True), "#7a6a68", "gold", tilt=tilt) for y in (.12, .34, .66, .88)]
    if open_: [q(sphere((np.sin(k * 2.4) * r * .7 * (k / 14) ** .5, h * .97, np.cos(k * 2.4) * r * .7 * (k / 14) ** .5), r * .24, 9, 7), open_) for k in range(14)]


def wreck():
    grand(None, a="#e8b478", b="#8a4a34"); Z = -4.8; WOOD, WOOD2, BEAM = "#a8624a", "#8a4c42", "#6a3838"; TRIM = "#f0b45c"
    # hull planks bowing out round the stern windows
    H = 4.7
    for j in range(19):
        y = G + .125 + j * .25; g = np.random.default_rng(j); c = shade((WOOD, WOOD2, "#9a5848")[j % 3], g.uniform(.90, 1.08)); hole = 1.35 < y < 3.45
        for x0, x1 in (((-5.2, -2.70), (2.70, 5.2)) if hole else ((-5.2, 0), (0, 5.2))): add(box(x1 - x0 - .012, .236, .14, ((x0 + x1) / 2, y, Z + .05 * np.sin(j * 1.7)), .012), c)
    add(box(2.6, 5.2, .04, (-3.95, 2.3, Z - .08)), BEAM); add(box(2.6, 5.2, .04, (3.95, 2.3, Z - .08)), BEAM); add(box(5.4, 1.5, .04, (0, .55, Z - .08)), BEAM); add(box(5.4, 1.6, .04, (0, 4.25, Z - .08)), BEAM)
    # the great stern gallery: five leaning lattice windows
    for k in range(5):
        x = -2.16 + 1.08 * k; q = local((x, 1.34, Z + .04)); w = .50; h = 1.95; a = np.linspace(0, np.pi, 16); o = np.r_[[[w, 0]], np.c_[np.cos(a) * w, h - w + np.sin(a) * w * 1.0], [[-w, 0]]]; q(tb(np.c_[o, 0 * o[:, 0]], .050, 8), TRIM); q(tb([[-w, 0, 0], [w, 0, 0]], .05, 8), TRIM)
        for d in np.arange(-3, 4) * .33:
            for s in (1, -1):
                u = np.linspace(-w, w, 24); v = .95 + d * 1.1 + s * u * 1.25; ok = (v > 0) & (v < h - w + np.sqrt(np.clip(w ** 2 - u ** 2, 0, None)))
                if ok.sum() > 2: q(tb(np.stack([u[ok], v[ok], 0 * u[ok]], 1), .011, 5), TRIM, "gold")
        if k < 4: q(lathe([(0, -.05), (.075, -.05), (.075, .1), (.045, .16), (.045, 1.9), (.09, 2.0), (.09, 2.12), (0, 2.12)], 14), BEAM, off=(.54, 0, .06)); star(q, (.54, 2.24, .12), .10, SUN)
    add(box(5.7, .16, .50, (0, 1.24, Z + .12), .02), BEAM); add(box(5.7, .18, .34, (0, 3.46, Z + .08), .02), BEAM); add(tb([[-2.8, 1.33, Z + .38], [2.8, 1.33, Z + .38]], .025, 7), TRIM, "gold")
    # ribs and deck beams, a mast, rigging
    for s in (1, -1):
        for x, z in ((s * 3.05, Z + .22), (s * 4.75, Z + .30)): y = np.linspace(G, 4.8, 18); add(tb(np.stack([x + s * .22 * np.sin(y / 4.8 * np.pi), y, np.full(18, z)], 1), .12, 8), BEAM)
        add(box(.24, H, 6, (s * 5.15, G + H / 2, -2.0)), WOOD2)
    for z in (-4.2, -2.9): x = np.linspace(-5.2, 5.2, 30); add(tb(np.stack([x, 4.42 - .012 * x ** 2, np.full(30, z)], 1), .13, 8), BEAM)
    # a ship's wheel on the wall, charts, portholes
    q = local((3.95, 2.45, Z + .28)); [q(tb(np.c_[np.cos(np.linspace(0, 6.28, 40, endpoint=False)) * r, np.sin(np.linspace(0, 6.28, 40, endpoint=False)) * r, np.zeros(40)], w, 9, True), c, cl) for r, w, c, cl in ((.52, .055, "#c8844c", "matte"), (.45, .016, TRIM, "gold"), (.13, .06, "#c8844c", "matte"))]; [q(tb([[np.cos(b) * .1, np.sin(b) * .1, 0], [np.cos(b) * .55, np.sin(b) * .55, 0], [np.cos(b) * .75, np.sin(b) * .75, 0]], np.array([.028, .036, .022]), 8), "#c8844c") for b in np.arange(8) * np.pi / 4]; q(sphere((0, 0, .05), .08, 14, 10), TRIM, "gold")
    q = local((-3.95, 2.45, Z + .22)); q(box(1.25, .95, .03, (0, 0, 0), .005), "#f4dca8"); [q(tb([[-.68, y, .02], [.68, y, .02]], .035, 8), "#c8844c") for y in (-.50, .50)]; L = lambda pts, c="#a8623c", r=.010: q(tb(np.c_[np.array(pts, float), np.full(len(pts), .03)], r, 5), c); th = np.linspace(0, 6.28, 30); L(np.stack([-.25 + (.20 + .04 * np.sin(th * 3)) * np.cos(th), .1 + (.17 + .03 * np.cos(th * 4)) * np.sin(th)], 1), "#3f9a8a"); L(np.stack([.32 + (.15 + .03 * np.sin(th * 5)) * np.cos(th), -.15 + .13 * np.sin(th)], 1), "#3f9a8a"); [q(box(.035, .012, .008, (-.05 + .055 * k, .02 - .09 * np.sin(k * .9), .03), 0), "#d8483c") for k in range(6)]; L([[.28, -.10], [.38, -.20]], "#d8483c", .014); L([[.38, -.10], [.28, -.20]], "#d8483c", .014); q(cut(star2d(.10, .3, 4)[::2], .01), "#d8883c", off=(.42, .28, .03)); q(cut(fish2d(.10), .012), "#4f8ad0", off=(-.32, -.28, .03))
    # map table, globe, treasure
    q = local((-2.75, G, -3.45), .30); q(box(1.7, .10, .72, (0, .82, 0), .02), "#b8744c"); [q(lathe([(0, 0), (.07, 0), (.05, .1), (.085, .25), (.05, .40), (.07, .7), (0, .8)], 12), BEAM, off=(x, 0, z)) for x in (-.72, .72) for z in (-.24, .24)]; q(box(.85, .012, .52, (-.22, .88, 0), 0), "#f4dca8"); [q(tb([[x, .90, -.26], [x, .90, .26]], .028, 7), "#ecd09a") for x in (-.65, .21)]; q(cut(star2d(.12, .28, 4)[::2], .01) if False else soft((-.22, .90, 0), (.10, .008, .10), 1.4), "#d8483c")
    q(lathe([(0, 0), (.14, 0), (.12, .03), (.03, .06), (.025, .16), (0, .16)], 18), TRIM, "gold", off=(.55, .87, 0)); p, t = sphere((0, 0, 0), .19, 34, 20); q((p, t), blend("#3f9ad0", "#7fd08a", (lumps(p * 5, 1.7, 2) > .15).astype(float)), off=(.55, 1.22, 0)); q(tb(np.c_[np.cos(np.linspace(-1.9, 1.6, 24)) * .225, np.sin(np.linspace(-1.9, 1.6, 24)) * .225, np.zeros(24)] + [.55, 1.22, 0], .012, 6), TRIM, "gold")
    lantern((-2.12 - .42, G + .88, -3.2), .30); [q(box(.30 - .02 * j, .06, .22, (-.62, .91 + .065 * j, -.12), .004), ("#c8485c", "#3f7ab8", "#e8a83c")[j]) for j in range(3)]
    chest((2.70, G, -3.25), -.38, 1.12, 2); barrel((4.15, G, -3.35), .86, open_=PEARL); barrel((4.55, G, -2.55), .70, open_="#ff8a5c"); barrel((-4.35, G, -3.2), .86); barrel((-4.55, G, -2.4), .72, open_=SUN)
    for k in range(70):  # gold that spilled out
        a, r = rng.uniform(0, 6.28), rng.uniform(.1, 1) ** .6; x, z = 2.55 + np.cos(a) * 1.0 * r, -2.55 + np.sin(a) * .38 * r; add(lathe([(0, 0), (.048, 0), (.048, .013), (0, .013)], 14), GOLD, "gold", at=(x, G + .012 + .02 * rng.random(), z), tilt=rng.uniform(-.25, .25)) if k % 5 else add(sphere((x, G + .035, z), .035, 9, 7), PEARL if k % 2 else REEF[k % 6])
    # the sea has moved in: coral, kelp, starfish, an anchor
    for x, z, h, c, k in ((-4.6, -4.2, 1.5, CORAL, 1), (4.75, -4.2, 1.6, "#ff9ac8", 2), (3.4, -4.25, .8, "#b48af8", 3), (-3.35, -4.3, .7, SUN, 4)): antler((x, G, z), h, c, k, .07)
    for x, y, z, r, c, k in ((-3.05, 3.4, Z + .42, .15, CORAL, .3), (3.2, 1.0, Z + .42, .13, PINK, .8), (-4.7, 1.1, Z + .4, .16, SUN, .1), (4.8, 3.9, Z + .4, .14, LILAC, .5), (-1.1, .75, Z + .26, .12, "#ff9a5c", .2), (.8, .55, Z + .26, .15, PINK, .9)): star(add_at, (x, y, z), r, c, 0, False, k)
    q = local((0, G + .72, Z + .26)); 
    for a in (0,): q(tb([[0, -.55, .05], [0, .32, .05]], .045, 9), "#8fa8b8", "gold"); q(tb(np.stack([np.cos(np.linspace(np.pi + .25, 2 * np.pi - .25, 24)) * .42, -.15 + np.sin(np.linspace(np.pi + .25, 2 * np.pi - .25, 24)) * .42, np.full(24, .05)], 1), .045, 9), "#8fa8b8", "gold"); q(tb([[-.24, .16, .05], [.24, .16, .05]], .035, 8), "#8fa8b8", "gold"); q(tb(np.c_[np.sin(np.linspace(0, 6.28, 16, endpoint=False)) * .09, .41 + np.cos(np.linspace(0, 6.28, 16, endpoint=False)) * .09, np.full(16, .05)], .022, 7, True), "#8fa8b8", "gold")
    weeds(10, (4.4, 5.0), (-3.8, -1.2), (1.4, 2.8), 8); reef(-4.2, -1.0, .72, .8, 81); reef(4.2, -.95, .72, .8, 88)
    for x, y, z, r in ((-1.7, 3.45, -3.6, .44), (1.7, 3.35, -3.6, .44), (-3.6, 3.3, -2.7, .38), (3.6, 3.25, -2.7, .38)): lantern((x, y, z), r, top=4.5)
    for k in range(4): c = swag((-4.8 + 2.4 * k, 4.35, -2.9), (-2.4 + 2.4 * k, 4.35, -2.9), .30, 0, 16); add(tb(c, .022, 6), "#d8b88a")
    # net full of shells
    n = 9
    for i in range(n + 1): c = np.stack([np.linspace(-5.0, -3.3, 14), 4.2 - .9 * np.sin(np.linspace(0, np.pi, 14)) * i / n - .02 * i, np.full(14, -3.6 + .05 * i)], 1); add(tb(c, .009, 4), "#e8d0a0")
    for j in range(0, 14, 1): add(tb(np.array([[-5.0 + 1.7 * j / 13, 4.2 - .9 * np.sin(np.pi * j / 13) * i / n - .02 * i, -3.6 + .05 * i] for i in range(n + 1)]), .009, 4), "#e8d0a0")
    # outside: the blue, a whale going by, shoals
    p, t = sphere((0, 0, 0), 1, 40, 24); x = p[:, 0]; p = p * [2.9, .95, .9]; p[:, 1] += .35 * np.clip(-x - .2, 0, 1) ** 1.6 * 2; p[:, 1:] *= (1 - .55 * np.clip(-x, 0, 1) ** 1.5)[:, None]; W = np.array([.6, 2.75, -12.5]); add((p, t), blend("#e8f4ff", "#5f8ae0", smooth(-.35, .1, p[:, 1])), "far", at=W); add(cut(fluke2d(1.25), .16), "#5f8ae0", "far", at=W + [-3.05, .55, 0], tilt=1.0); add(sphere((1.95, .0, .72), .10, 9, 7), INK, "far", at=W); add(cut(np.array([[0, 0], [.5, .05], [-.2, -1.0], [-.55, -.9]]), .1), "#4f78cc", "far", at=W + [.6, -.55, .8])
    hills(14, ("#3a7ac0", "#4a90c8", "#5a78cc"), 26, y=(-3.4, -.6)); farschool(17, 40, ("#ffc07a", "#ffe89a", "#a0e8ff", "#ffa8c8"), 4.2, (1.5, 3.4), (-9.5, -6.5)); bubbles(12, (-3.4, 3.4), (1.2, 4.0), (-3.6, -2), (.03, .09), 21)
    return [("AREA", (-2.4, 4.0, 2.8), -.6, 235, (1, .95, .88), 2.0), ("AREA", (0, 2.8, -5.6), 0, 60, (.6, .85, 1), 2.4)], [((-1.7, 3.0, -3.1), 26, (1, .74, .42), .3), ((1.7, 3.0, -3.1), 26, (1, .74, .42), .3), ((-3.5, 2.8, -2.2), 24, (1, .76, .50), .3), ((3.5, 2.8, -2.2), 24, (1, .76, .50), .3)]


# ---------------------------------------------------------------- the glowing deep
def deep():
    grand(None, a="#7a6af0", b="#241a78", edge="#8ff8ff"); add(tb(ring(1.86, G + .03, 90), .022, 6, True), "#6ffcf0", "glow"); RCK = ("#3a3a9a", "#2f4aa0", "#5038a0")
    # an old whale's ribs make a cathedral, overgrown with light
    for k in range(6):
        z = -2.35 - .62 * k; R = 2.55 - .10 * k; y = np.linspace(0, 1, 26); a = y * 1.36
        for s in (1, -1):
            c = np.stack([s * R * np.cos(a) ** .75 * 1.12, G - .1 + 4.35 * np.sin(a), np.full(26, z) - .3 * np.sin(y * np.pi)], 1); add(tb(c, .125 * (1.1 - .72 * y), 10), blend("#9a9ae8", "#e8f0ff", np.repeat(y, 10)))
            for j in range(4, 25, 4): m = c[j] + [0, .0, .11]; g = np.random.default_rng(k * 9 + j); add(lathe([(0, 0), (.022, 0), (.018, .07), (0, .07)], 8), "#c8d8ff", at=m); add(sphere(m + [0, .09, 0], .050 * g.uniform(.7, 1.3), 10, 7, (1.3, .7, 1.3)), ("#7ffcf0", "#ff8ff0", "#a8a0ff", "#c8ff9a")[(j // 4 + k) % 4], "glow")
        add(soft((0, G + 4.14, z - .1), (.24, .17, .20), .6), "#c8d0ff"); add(tb([[0, G + 4.2, z - .1], [0, G + 4.55, z - .2]], np.array([.09, .02]), 8), "#c8d0ff")
    # smoking chimneys with embers, tube worms round their feet
    for s, x, z, h in ((1, 3.55, -4.3, 2.3), (-1, -3.6, -4.5, 2.6), (1, 4.6, -3.0, 1.5), (-1, -4.65, -3.1, 1.7)):
        (p, t), k, u = spire(.62, h, 3.2, 34, 40, .22, .55, .20); add((p, t), blend("#2a2a74", "#6a54c0", k * .6 + .4 * u), at=(x, G, z)); add(disc(ring(.19, h - .02, 20)), "#ff9a5c", "glow", at=(x, G, z), face=(0, 1, 0)); [add(sphere((x + .16 * np.sin(j * 1.9), G + h + .22 + .26 * j, z + .1 * np.cos(j * 2.3)), .07 + .012 * j, 10, 8), "#b8c0ff", "glass") for j in range(6)]; g = np.random.default_rng(int(x * 9) + 90)
        for j in range(16): b, r = g.uniform(-1.4, 1.4), g.uniform(.62, .95); H = g.uniform(.35, .95); q = np.array([x + np.sin(b) * r, G, z + np.cos(b) * r * .7]); add(tb([q, q + [.03 * np.sin(j), H * .5, .02], q + [.06 * np.sin(j * 2), H, .05]], .030, 7), "#f0e8ff"); add(sphere(q + [.06 * np.sin(j * 2), H + .05, .05], .060, 9, 7, (1, 1.5, 1)), "#ff6f8f", "glow")
    # the queen of the jellyfish, and her court
    lampjelly((0, 2.75, -5.6), .95, "#ff9cf0", None, 1, 2.7, True); lampjelly((-2.0, 3.1, -4.3), .36, "#8ff4ff", None, 2, 3.4); lampjelly((2.1, 2.8, -4.4), .42, "#b0a4ff", None, 3, 3.0); lampjelly((-3.9, 3.7, -3.0), .30, "#c4ffb0", None, 4, 3.0); lampjelly((3.95, 3.5, -2.8), .26, "#ffb4d8", None, 5, 3.2)
    for k in range(40):  # toadstool corals
        s = (1, -1)[k % 2]; x, z = s * rng.uniform(2.0, 4.9), rng.uniform(-3.9, -.7); r = rng.uniform(.07, .24) * (1 + .25 * (abs(x) > 3.4)); h = r * rng.uniform(1.6, 3.4); c = ("#5ff8e8", "#ff7ff0", "#9a8cff", "#b8ff8a", "#ffb45c")[k % 5]; add(lathe([(r * .34, 0), (r * .24, h * .6), (r * .30, h), (0, h)], 12), "#8a8ae8", at=(x, G, z)); add(lathe([(r * .28, h * .92), (r, h * .96), (r * .92, h + r * .30), (r * .5, h + r * .60), (0, h + r * .68)], 20), shade(c, .72), at=(x, G, z)); add(tb(ring(r * .97, h * .97, 22), r * .07, 5, True), c, "glow", at=(x, G, z)); [add(sphere((x + np.sin(b) * r * .6, G + h + r * .50, z + np.cos(b) * r * .6), r * .11, 7, 5), c, "glow") for b in np.arange(5) * 1.2566]
    for x, z, s, k in ((-2.45, -3.0, .16, 1), (2.6, -2.75, .15, 2), (-4.2, -1.3, .17, 3), (4.1, -1.2, .18, 4), (-3.0, -1.55, .10, 5), (3.05, -1.5, .11, 6)): anemone((x, G, z), s, ("#6a4ae0", "#e04ab8", "#3a78e0")[k % 3], ("#8ffcf4", "#ffb0f4", "#d0ff9a")[k % 3], 42)
    for k in range(22): s = (1, -1)[k % 2]; rock((s * rng.uniform(2.3, 5.2), G, rng.uniform(-4.8, -1.0)), np.array([.42, .24, .34]) * rng.uniform(.5, 1.4), RCK[k % 3], k)
    for x, z, h, c, t, k in ((-3.0, -3.55, 1.3, "#4a48c0", "#7ffcf0", 1), (3.0, -3.45, 1.35, "#7a3ac0", "#ff9cf0", 2), (-4.7, -1.9, 1.0, "#7a3ac0", "#ffd07a", 3), (4.75, -1.8, 1.05, "#4a48c0", "#b8ff9a", 4)): antler((x, G + .06, z), h, c, k, .06, tip=t)
    weeds(14, (4.3, 5.8), (-5.0, -1.6), (1.8, 3.8), 5, ("#2a5ac0", "#5a3ac8", "#1f8a9c"), .11)
    # an anglerfish keeps the lamp lit
    q = local((-3.05, 2.35, -3.3), .35); p, t = sphere((0, 0, 0), 1, 30, 20, (1.15, .92, .72)); q((p * .30, t), blend("#1f2a78", "#5a5ad8", p[:, 1] * .5 + .5)); q(cut(np.array([[-.30, 0], [-.55, .20], [-.48, 0], [-.55, -.20]]), .03), "#7a7af0"); q(tb([[.12, .26, 0], [.26, .50, 0], [.46, .50, 0], [.55, .36, 0]], np.array([.016, .012, .010, .008]), 6), "#7a7af0"); q(sphere((.56, .32, 0), .065, 14, 10), "#d8fff0", "glow"); [q(sphere((.20, .10, z_), .068, 14, 10), "#fffce0") for z_ in (.17, -.17)]; [q(sphere((.235, .10, z_ * 1.22), .036, 10, 8), INK) for z_ in (.17, -.17)]; [q(lathe([(.016, 0), (0, .05)], 6), "#ffffff", off=(.30 - .012 * abs(j), -.115, .05 * j)) for j in range(-2, 3)]
    hills(23, ("#2a3a9c", "#3a2f94", "#24509c"), 30); farschool(24, 24, ("#7ff0f4", "#ff9cec", "#b0a8ff"), 6.5, (1.0, 5.0)); g = np.random.default_rng(3)
    for k in range(5): lampjelly((g.uniform(-7, 7), g.uniform(2.5, 5.4), g.uniform(-13, -9)), g.uniform(.25, .55), ("#8ff0ff", "#ff9cf0", "#b0a4ff")[k % 3], None, k, 2.6)
    for k in range(90): add(sphere((g.uniform(-8, 8), g.uniform(-.2, 5.6), g.uniform(-11, -4.5)), g.uniform(.012, .035), 6, 4), ("#a8fff4", "#ffc0f8", "#d0c8ff")[k % 3], "glow")
    return [("AREA", (-2.4, 4.4, 2.8), -.6, 175, (.82, .86, 1), 2.0)], [((0, 2.2, -4.2), 60, (1, .55, .95), .7), ((-3.2, 1.8, -2.6), 34, (.45, 1, .95), .5), ((3.2, 1.8, -2.6), 34, (.72, .55, 1), .5), ((0, .5, -2.6), 10, (.5, 1, 1), .4)]


# ---------------------------------------------------------------- the coral concert
def horn(at, s, col, yaw=0.0, tilt=0.0, inside="#ffe8d0"):
    """A conch trumpet that works as a loudspeaker."""
    q = local(at, yaw); k = np.linspace(0, 1, 30); c = np.stack([.10 * np.sin(k * 3) * s, (.10 + .95 * k) * s, (-.10 + .28 * k ** 3) * s], 1); q(tb(c, s * (.07 + .10 * k + .16 * k ** 5) * (1 + .05 * np.sin(k * 40)), 16), blend(shade(col, .75), shade(col, 1.15), np.repeat(k, 16)), tilt=tilt)
    m = c[-1]; d = np.array([0, .45, .90]); d /= np.linalg.norm(d); a = np.linspace(0, 2 * np.pi, 33)[:-1]; u = np.array([1.0, 0, 0]); w = np.cross(d, u); R = lambda r, o: m + d * (o - .02) * s + (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w) * (r * (1 + .06 * np.cos(a * 7)))[:, None] * s
    P = np.stack([R(.30, -.02), R(.44, .12), R(.50, .16), R(.38, .10), R(.24, .06), R(.02, .045)], 1).reshape(-1, 3); q((P, grid_tris(32, 6, True)), blend(col, inside, np.tile([0, 0, .6, 1, .35, 0], 32)) * np.tile([1, 1, 1, 1, .62, .22], 32)[:, None], face=(0, .45, .9), tilt=tilt); q(tb(R(.50, .16), .028 * s, 7, True), GOLD, "gold", tilt=tilt)


def stage():
    grand(None, a="#ffc06a", b="#e8486c"); Z = -5.1; C = np.array([0, G + .30, Z + .35])
    # the bandshell: one enormous scallop, ribbed with lights
    from places import scallop
    (p, t), k, w = scallop(4.15, 9, 1.30, .30, 220, 34); p = p * [1.10, 1, 1]; add((p, t), blend("#ffcf6a", "#f0486c", np.clip(k * 1.05 + .10 * w, 0, 1)), at=C, face=(0, 0, 1)); add((p - [0, 0, .12], t), "#b8305c", at=C, face=(0, 0, -1)); G_ = p.reshape(220, 34, 3); add(tb(G_[:, -1], .10, 10), PEARL, at=C)
    for r in range(10):
        i = int(219 * r / 9); L = G_[i] + [0, 0, .06]; add(tb(L, np.linspace(.03, .06, 34), 7), "#ffe6b0", at=C); [add(sphere(L[j] + [0, 0, .07], .045 + .012 * (j / 33), 10, 8), ("#fff4b8", "#ffd0f0")[(r + j) % 2], "glow", at=C) for j in range(5, 34, 3)]
    for i in np.linspace(12, 207, 14).astype(int): add(sphere(G_[i, -1] + [0, .06, .10], .15, 16, 12), PEARL, at=C)
    # the platform, with a wave for a front edge and pearl footlights
    a = np.linspace(-1.25, 1.25, 60); o = np.r_[np.c_[np.sin(a) * 3.35, np.cos(a) * 1.75 - .3], [[3.3, -.6], [-3.3, -.6]]]; P, tt = cut(o, .34); add((np.stack([P[:, 0], P[:, 2] + G + .17, P[:, 1] + Z + .55], 1), tt), "#ff8a5c"); P, tt = cut(o * .985, .05); add((np.stack([P[:, 0], P[:, 2] + G + .355, P[:, 1] + Z + .55], 1), tt), "#ffe0a8")
    for k in range(17): b = -1.12 + 2.24 * k / 16; x, z = np.sin(b) * 3.30, np.cos(b) * 1.75 + Z + .25; add(cut(scallop2d(.17), .05), (PINK, "#ffe08a", AQUA)[k % 3], at=(x * 1.012, G + .13, z + .03), yaw=b); add(sphere((x * .97, G + .43, z - .05), .058, 12, 9), "#fff8d0", "glow")
    # a grand piano in a clam, drums of sand dollars, conch speakers, microphone
    q0 = np.array([-1.95, G + .36, Z + 1.05]); q = local(q0, .45); (p, t), k, w = valve(.62, 4, .22, .10); q((p + [0, .62, 0], t), blend("#fff4ee", "#c07af4", k ** 2), face=(0, 1, 0)); q((p + [0, .58, 0], t), "#8a4ad0", face=(0, -1, 0)); m = (p + [0, 0, .26]) * [1, -1, 1]; cc, ss = np.cos(-1.0), np.sin(-1.0); m = np.stack([m[:, 0], m[:, 1] * cc - m[:, 2] * ss, m[:, 1] * ss + m[:, 2] * cc], 1) + [0, .70, -.26]; q((m, t), blend("#fff4ee", "#d89cff", k ** 2), face=(0, -.4, 1)); q((m - [0, -.02, .04], t), "#8a4ad0", face=(0, .4, -1)); q(tb(m.reshape(160, 22, 3)[:, -1], .022, 7), GOLD, "gold"); q(box(1.10, .07, .24, (0, .80, .46), .01), "#8a4ad0"); [q(box(.052, .035, .17, (-.50 + .0588 * j, .845, .50), .004), PEARL) for j in range(18)]; [q(box(.030, .035, .10, (-.47 + .0588 * j, .868, .46), .003), "#4a2a78") for j in range(17) if j % 7 not in (2, 6)]; [q(lathe([(0, 0), (.045, 0), (.03, .1), (.05, .6), (0, .62)], 10), "#c07af4", off=(x, 0, z)) for x, z in ((-.45, .35), (.45, .35), (0, -.25))]
    q = local((1.95, G + .36, Z + 1.10), -.35)
    for x, y, z, r, h, c in ((0, .02, 0, .32, .42, AQUA), (-.40, .52, .06, .17, .20, "#ff9ac8"), (.38, .52, .06, .19, .22, SUN), (-.62, .22, .30, .20, .28, "#b48af8")):
        if y < .1: P, tt = lathe([(0, 0), (r, 0), (r * 1.06, h * .5), (r, h), (0, h)], 30); q((np.stack([P[:, 0], P[:, 2] + r, P[:, 1] - h / 2], 1), np.asarray(tt)), c); q(tb(np.c_[np.cos(np.linspace(0, 6.28, 34, endpoint=False)) * r, r + np.sin(np.linspace(0, 6.28, 34, endpoint=False)) * r, np.full(34, h / 2)], .022, 7, True), GOLD, "gold"); s_ = starfish(r * .62, .12); q(s_, PEARL, off=(0, r, h / 2))
        else: q(lathe([(0, 0), (r * .8, 0), (r, h), (0, h)], 26), c, off=(x, y, z)); q(tb(ring(r, h, 28), .016, 6, True), GOLD, "gold", off=(x, y, z)); q(lathe([(0, 0), (.02, 0), (.02, y), (0, y)], 7), GOLD, "gold", off=(x, 0, z))
    for x, y in ((-.62, 1.02), (.66, 1.08)): q(lathe([(0, .02), (.24, 0), (.25, .012), (0, .05)], 28, 14, .04), GOLD, "gold", off=(x, y, -.05)); q(tb([[x, 0, -.05], [x, y, -.05]], .012, 6), GOLD, "gold")
    for s in (1, -1): horn((s * 3.55, G, Z + 1.25), 1.28, ("#ff7a9a", "#5fc8e0")[s > 0], -s * .62, s * .05); horn((s * 4.35, G, Z + 1.75), .95, ("#5fc8e0", "#ffb84c")[s > 0], -s * .8, s * .12)
    q = local((0, G + .36, Z + 1.55)); q(lathe([(0, 0), (.18, 0), (.17, .03), (.03, .06), (.018, .10), (.018, 1.15), (0, 1.15)], 18), GOLD, "gold"); star(q, (0, .62, .03), .07, PINK); q(sphere((0, 1.24, 0), .085, 16, 12, (1, 1.25, 1)), PEARL); q(tb(ring(.086, 1.22, 20), .012, 5, True), GOLD, "gold")
    # kelp curtains, seaweed swags, spotlights that are pearls in shells
    for s in (1, -1):
        for k in range(9): x = s * (4.15 + .16 * k); kelp((x, G, Z + .95 - .05 * k), 4.8 + .2 * np.sin(k * 2), ("#e83c78", "#c82c80", "#ff6a8a")[k % 3], k * 1.3 + s, .16)
        q = local((s * 3.0, 4.35, -3.2), -s * .4); q(cut(scallop2d(.24), .14), GOLD, "gold", tilt=np.pi); q(sphere((0, -.12, .10), .13, 14, 10), "#fff8d8", "glow"); reef(s * 4.35, -1.7, .85, .9, 60 + (s > 0) * 4)
        for j in range(5):  # the front row has come early
            x, z = s * (2.35 + .42 * j), -2.75 + .20 * (j % 2) - .1 * j + .5 * (j > 2); c = REEF[(j + (s > 0) * 2) % 6]; add(lathe([(0, 0), (.13, 0), (.15, .06), (.06, .14), (.05, .22), (.14, .30), (.15, .34), (0, .34)], 16), "#ff9a6a", at=(x, G, z)); swimmer((x, G + .52, z), .17, c, shade(c, 1.35), np.pi / 2 + s * 1.1, 1)
    sign("CORAL", .50, "#fff0a0", (0, 3.02, Z + .92), back="#c02c60", font="chewy"); sign("CONCERT", .34, "#a8fff4", (0, 2.60, Z + .92), back="#1f6a8a", font="chewy")
    [neon(np.c_[(seahorse2d(.36) * [s, 1])[::1], np.zeros(39)], "#ffb0e0", (s * 1.42, 2.78, Z + .95), .014) for s in (1, -1)]
    hills(33, ("#c85a9a", "#a860c0", "#e07a8a"), 26); farschool(35, 26, ("#ffd890", "#ffb0c8", "#ffe8c0")); bubbles(18, (-4.2, 4.2), (1.0, 4.4), (-3.2, -1.8), (.03, .10), 31)
    return [("AREA", (-2.4, 4.6, 2.8), -.6, 235, (1, .95, .90), 2.0)], [((0, 3.4, -3.3), 44, (1, .84, .58), .5), ((-3.3, 2.6, -2.5), 28, (1, .66, .82), .5), ((3.3, 2.6, -2.5), 28, (1, .74, .60), .5), ((0, .9, -3.6), 12, (1, .9, .6), .3)]


# ---------------------------------------------------------------- the cove, where the sea meets the sky
def cove():
    dais(("#ffe8c4", "#f0c490"), PEARL, "matte"); STONE = ("#8a86c8", "#7a94c8", "#a08ad0")
    # shallow water with rings of light, out to the horizon
    x, t = np.meshgrid(np.linspace(-26, 26, 170), np.linspace(0, 1, 80) ** 2.1, indexing="ij"); shore = -2.75 + .30 * np.sin(x * .9 + .5) + .16 * np.sin(x * 2.3) - .10 * np.abs(x) * (np.abs(x) < 6); z = shore - t * 36; f = np.sin(x * 2.9 + 2 * np.sin(z * 1.6)) + np.sin(z * 4.1 + 1.7 * np.sin(x * 1.5)); foam = np.exp(-((z - shore) / .13) ** 2) + .7 * np.exp(-((z - shore + .55 + .1 * np.sin(x * 3)) / .09) ** 2) + .5 * np.exp(-(f / .22) ** 2) * np.exp(-t * 4.5)
    c = blend("#8ff4e4", "#3a7ad8", (t ** .45).ravel()); k = np.clip(foam, 0, 1).ravel()[:, None]; add((np.stack([x, G + .012 + .01 * np.sin(z * 3), z], -1).reshape(-1, 3), grid_tris(170, 80)), c * (1 - k) + rgb("#ffffff") * k, "far", face=(0, 1, 0))
    # a great arch of rock, hung with vines, and a waterfall beside it
    a = np.linspace(-.12, np.pi + .12, 40); q = np.stack([np.cos(a) * 3.35, G - .3 + np.sin(a) * 3.95, -4.9 + .15 * np.cos(a * 3)], 1); r = .62 + .16 * np.sin(a * 7) + .30 * np.abs(np.cos(a)) ** 3; p, t = tb(q, r, 22); n = lumps(p, 2.4, 3); d = p - np.repeat(q, 22, 0); p = q.repeat(22, 0) + d * (1 + .26 * n)[:, None]; add((p, t), blend("#5f5ab0", "#b8a8e8", .5 + .28 * n + .30 * d[:, 1]))
    i = rng.integers(len(p), size=5200); i = i[d[i, 1] > .05]; leaves(p[i], d[i] + [0, .4, .3], .10, ("#3fae7a", "#6fd08a", "#2f8a78", "#a8e08a"))
    for j in range(17):
        b = .35 + 2.45 * j / 16; c0 = np.array([np.cos(b) * 3.2, G - .3 + np.sin(b) * 3.95 - .50, -4.35]); L = rng.uniform(.4, 1.25); v = np.stack([c0 + [.05 * np.sin(u * 5 + j), -u * L, .02] for u in np.linspace(0, 1, 9)]); add(tb(v, .012, 5), "#3f9a6a"); leaves(np.repeat(v, 4, 0) + rng.normal(0, .03, (36, 3)), rng.normal(size=(36, 3)) + [0, 0, .6], .06, ("#3fae7a", "#6fd08a")); rooms.bloom(v[-1], .075, ("#ff8fc0", "#ffe08a", "#ffffff")[j % 3], (0, -.2, 1))
    for s in (1, -1):
        for kx, (x_, z_, sx, sy) in enumerate(((3.9, -4.6, 1.1, 1.7), (5.0, -3.6, 1.2, 2.6), (4.9, -2.1, .9, 1.1))): rock((s * x_, G, z_), (sx, sy, .9), STONE[kx], kx + (s > 0) * 5)
        g = np.random.default_rng(7 + (s > 0)); n_ = 260; P = np.c_[s * g.uniform(3.3, 5.6, n_), g.uniform(.4, 2.6, n_), g.uniform(-3.9, -1.7, n_)]
    u, v = np.meshgrid(np.linspace(-1, 1, 40), np.linspace(0, 1, 30), indexing="ij"); wf = np.stack([-4.35 + u * .55 * (1 + .25 * v), 3.5 - 3.6 * v, -3.35 + .85 * np.sqrt(v) + .05 * np.sin(u * 11)], -1).reshape(-1, 3); add((wf, grid_tris(40, 30)), blend("#7fe0f4", "#ffffff", np.clip(.5 + .5 * np.sin(u * 19 + 3 * np.sin(v * 4)) + .6 * (v > .9), 0, 1).ravel()), "far", face=(0, 0, 1)); [add(sphere((-4.35 + rng.uniform(-.8, .8), G + rng.uniform(0, .18), -2.5 + rng.uniform(-.2, .3)), rng.uniform(.10, .24), 11, 8), "#f4ffff", "far") for _ in range(16)]; rock((-4.4, 3.55, -3.7), (1.2, .45, .6), STONE[0], 4)
    # a mermaid's sitting rock with a towel, combs and a mirror; a rowing boat pulled up on the sand
    rock((2.95, G + .05, -3.15), (.85, .46, .55), STONE[1], 9); rock((3.35, G + .25, -3.4), (.5, .52, .42), STONE[2], 12); q = local((2.85, G + .47, -2.95), -.3); q(soft((0, .0, 0), (.42, .03, .26), .4), "#ff8fc0"); [q(soft((-.30 + .15 * j, .012, 0), (.03, .028, .262), .3), "#fff0f8") for j in range(5)]; q(lathe([(0, 0), (.09, 0), (.09, .012), (0, .012)], 24), "#d0f4ff", "gold", off=(.12, .06, .06)); q(tb(ring(.092, .06, 24) + [.12, 0, .06], .014, 6, True), GOLD, "gold"); q(tb([[.05, .06, .13], [-.06, .06, .24]], .014, 6), GOLD, "gold"); star(q, (-.22, .07, .02), .09, SUN, 0, True)
    q = local((-2.75, G + .02, -2.72), .62); a_, b_ = np.meshgrid(np.linspace(-1, 1, 34), np.linspace(-1, 1, 17), indexing="ij"); wid = .40 * (1 - np.abs(a_) ** 2.6) + .02; P = np.stack([a_ * .98, .05 + .36 * np.abs(b_) ** 2.2 + .20 * np.abs(a_) ** 3, b_ * wid], -1).reshape(-1, 3); stripe = np.where((np.abs(b_).ravel() > .82)[:, None], rgb(CORAL), rgb("#fff6ea")); q((P, grid_tris(34, 17)), stripe, face=(0, -1, 0), tilt=.06); q((P + [0, .025, 0], grid_tris(34, 17)), "#d8a070", face=(0, 1, 0), tilt=.06); [q(tb(P.reshape(34, 17, 3)[:, e], .026, 7), "#c8804c", tilt=.06) for e in (0, -1)]; [q(box(.18, .03, .64, (x_, .30, 0), .006), "#c8804c", tilt=.06) for x_ in (-.4, .3)]; [q(tb([[-.5, .42, s * .32], [.4, .46, s * .5]], .018, 6), "#e8c090") for s in (1, -1)]
    lantern((-2.10, G + .02, -2.05), .34); lantern((2.15, G + .02, -2.35), .30); lantern((3.65, G + .72, -3.05), .30)
    # palms, ferns, shells and starfish in the sand
    import glamour_rooms as gr
    for x_, z_, h, l, s in ((-5.3, -2.6, 4.3, 1.0, 1), (5.4, -2.7, 4.5, -1.0, 2), (4.6, -1.0, 2.9, -.55, 5)): gr.palm((x_, G, z_), h, l, "matte", 1.2, 12, s)
    for k in range(34):
        s = (1, -1)[k % 2]; at = np.array([s * rng.uniform(1.95, 4.6), G + .02, rng.uniform(-2.5, .2)]); c = REEF[k % 6]
        if k % 3 == 0: star(add_at, at, rng.uniform(.07, .13), c, k, True)
        elif k % 3 == 1: (p, t), kk, u = spire(.045, .15, 5, 18, 34, .25); add((np.stack([p[:, 1], p[:, 0] + .04, p[:, 2]], 1), t), blend(shade(c, .7), "#fff0e4", kk), at=at, yaw=k)
        else: P, tt = cut(scallop2d(.075), .02); add((np.stack([P[:, 0], P[:, 2], P[:, 1]], 1), tt), blend("#fff0e8", c, np.full(len(P), .45)), at=at, yaw=k)
    for k in range(9): s = (1, -1)[k % 2]; x_, z_ = s * rng.uniform(3.2, 4.8), rng.uniform(-2.4, -.6); [add(tb(np.stack([[x_, G, z_] + np.array([np.sin(b) * u * .45, .42 * u - .28 * u ** 2, np.cos(b) * u * .35]) for u in np.linspace(0, 1, 7)]), .026 * np.sin(np.linspace(.4, 3.0, 7)), 5, flat=.4), ("#3fae7a", "#6fd08a")[j % 2]) for j, b in enumerate(np.linspace(0, 6.28, 9)[:-1])]
    # moon, lighthouse, islands, a tail going under
    q = local((0, 0, 0)); M = np.array([1.35, 3.05, -30.0]); a = np.linspace(0, 2 * np.pi, 56, endpoint=False); add(disc(np.c_[np.cos(a) * 1.9, np.sin(a) * 1.9, 0 * a] + M), "#fff0c4", "glow", face=(0, 0, 1)); [add(disc(np.c_[np.cos(a) * r_, np.sin(a) * r_, 0 * a + .05] + M + [x_, y_, 0]), "#e8cf94", "glow", face=(0, 0, 1)) for x_, y_, r_ in ((-.6, .5, .38), (.5, .7, .22), (.7, -.4, .30), (-.3, -.8, .24))]
    q = local((-1.9, -.2, -19)); q(sphere((0, -.35, 0), 1.7, 20, 11, (1.7, .5, 1)), "#6a78b8", "far"); [q(lathe([(.42 - .05 * k, .35 + .55 * k), (.37 - .05 * k, .90 + .55 * k)], 20), (CORAL, "#fff6f0")[k % 2], "far") for k in range(5)]; q(lathe([(.30, 3.1), (.30, 3.18), (0, 3.18)], 20), "#fff6f0", "far"); q(lathe([(.17, 3.18), (.17, 3.55), (0, 3.55)], 14), "#ffe68a", "glow"); q(lathe([(.26, 3.55), (0, 3.9)], 16), CORAL, "far")
    for x_, z_, r_ in ((9, -26, 3.0), (-9, -27, 3.6), (14, -28, 4.0), (-15, -28, 4.4)): add(sphere((x_, -.6, z_), r_, 18, 10, (1.6, .6, 1)), "#6f86c8", "far")
    q = local((.55, G, -8.6)); q(cut(fluke2d(.72), .10), "#2fb8b0", "far", off=(0, .30, 0), tilt=.12); q(lathe([(.10, .0), (.07, .36), (0, .36)], 14), "#2fb8b0", "far"); [q(tb(ring(r_, .02, 40, 1.6), .022, 5, True), "#f4ffff", "far") for r_ in (.3, .55, .85)]
    for k, (x_, y_, z_, s_) in enumerate(((-8, 6.6, -29, 1.5), (8, 6.8, -29, 1.7), (-3.5, 7.6, -30, 1.1))): gr.cloud((x_, y_, z_), s_, "#ffffff", k)
    return [("AREA", (-3.0, 6.0, 3.6), -.6, 300, (1, .96, .94), 2.0), ("AREA", (1.0, 4.2, -7.5), 0, 120, (.9, .92, 1), 2.6)], [((-2.1, .6, -1.8), 9, (1, .76, .42), .2), ((2.4, .7, -2.0), 9, (1, .76, .42), .2), ((0, 2.6, -4.0), 16, (1, .84, .92), .5)]


BLUE = {"toward": (-.3, .8, .5), "shade": (.42, .55, .82), "light": (.70, .76, .70), "haze": (.12, .42, .66), "amount": .6, "below": 3.6}
ABYSS = {"toward": (0, .8, .5), "shade": (.38, .36, .80), "light": (.50, .50, .70), "haze": (.12, .10, .48), "amount": .65, "below": 3.6}
BLUSH = {"toward": (-.3, .8, .5), "shade": (.62, .44, .70), "light": (.60, .56, .50), "haze": (.72, .28, .52), "amount": .5, "below": 3.0}
DUSK = {"toward": (-.4, .7, .6), "shade": (.62, .62, .86), "light": (.48, .46, .40), "haze": (.72, .70, .98), "amount": .25, "below": 1.6}
ROOMS = {"gate": (gate, dict(floor="#e8d0a8", world=((.42, .70, .86), .95), far=BLUE)), "clam": (clam, dict(floor="#a090d8", world=((.56, .56, .90), .9), far=BLUE)), "wreck": (wreck, dict(floor="#b07a5c", world=((.52, .58, .74), .85), far=BLUE)),
    "deep": (deep, dict(floor="#3a3a9c", world=((.28, .30, .80), .85), far=ABYSS)), "stage": (stage, dict(floor="#f0a080", world=((.80, .54, .70), .9), far=BLUSH)), "cove": (cove, dict(floor="#ffe0b0", world=((.70, .74, 1.0), 1.0), far=DUSK))}

if __name__ == "__main__":
    name = sys.argv[1]; fn, opts = ROOMS[name]
    main(f"ocean-{name}", *(int(x) for x in sys.argv[2:]), build={f"ocean-{name}": fn}, **opts)
