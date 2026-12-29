"""Pets and toys for Ocean Kingdom's six rooms, built like the ones in props.py.
  python3 pipeline/ocean_props.py [gate clam wreck deep stage cove]"""
import sys

import numpy as np

import props
from monster_props import face, hollow, pill, plate, turn
from ocean_kit import fish2d, fluke2d, scallop2d, spire, starfish
from props import fan, limb, part, pet_eyes, put, ringy, soft, tb, tint
from sets import heart2d, inside_out, lathe
from shapes import grid_tris, merge, smooth, sphere

AQUA, TEAL, CORAL, PINK, PEARL, SAND, GOLD, NIGHT, GLOW, LILAC = "#5fd8d4", "#1f8a9c", "#ff7a6a", "#ff9cc0", "#fff6f0", "#f6dcae", "#f0c050", "#2a2470", "#8ffff0", "#b89af4"
rng = np.random.default_rng


def curve(P, n=30):
    from scipy.interpolate import CubicSpline
    P = np.array(P, float); return CubicSpline(np.linspace(0, 1, len(P)), P)(np.linspace(0, 1, n))


def spin(p, x=0.0, y=0.0, z=0.0):
    a, b, c = (np.array([[np.cos(k), -np.sin(k)], [np.sin(k), np.cos(k)]]) for k in (x, y, z)); p = np.array(p, float)
    p[:, [1, 2]] = p[:, [1, 2]] @ a.T; p[:, [2, 0]] = p[:, [2, 0]] @ b.T; p[:, [0, 1]] = p[:, [0, 1]] @ c.T; return p


def shell(r, col, at=(0, 0, 0), th=.02, cls="shiny", ribs="#ffffff"):
    """A scallop facing forward, with raised ribs."""
    plate(scallop2d(r), th, col, cls, at)
    for a in np.linspace(-1.0, 1.0, 6): put(tb(np.array([[np.sin(a) * r * .22, np.cos(a) * r * .22 + .05 * r, th * .7], [np.sin(a) * r * .97, np.cos(a) * r * .97 + .05 * r, th * .6]]) + at, r * .035, 6), ribs)


def stand(y, r=.13, col=PEARL, trim=GOLD):
    hollow([(0, 0), (r, 0), (r, .02), (r * .55, .05), (r * .30, .10), (r * .26, y - .07), (r * .50, y - .03), (r * .85, y - .01), (r * .85, y), (0, y)], col); put(ringy(r, .015, .009), trim, "gold"); put(ringy(r * .85, y - .005, .008), trim, "gold")


# ---------------------------------------------------------------- gate
def seahorse():
    T, C = "seahorse", "#ffb04c"; part(T); s = curve([(0, .40, .035), (0, .32, .060), (0, .22, .030), (0, .15, -.005)], 30); r = np.interp(np.linspace(0, 1, 30), [0, .35, 1], [.042, .066, .036]) * (1 + .07 * np.sin(np.arange(30) * 1.9)); put(tb(s, r, 18), C, "soft"); put(tb(s[4:22] + [0, 0, .028], r[4:22] * .72, 14), "#ffe8b8", "soft")
    for sd in (1, -1): plate(spin(np.c_[scallop2d(.045), np.zeros(len(scallop2d(.045)))], z=-sd * 1.3)[:, :2], .008, "#ff7f9c", "soft", (sd * .062, .33, .01))
    part(T, "tail", (0, .155, -.005)); q = np.array([[0, .16 - .13 * u, -.005 - .02 * np.sin(u * 3)] for u in np.linspace(0, 1, 14)]); a = np.linspace(0, 6.6, 44); rr = .044 * (1 - a / 8.2); c0 = q[-1] + [0, 0, .044]; q = np.r_[q, np.stack([0 * a, c0[1] - np.sin(a) * rr, c0[2] - np.cos(a) * rr], 1)[1:]]
    put(tb(q, np.linspace(.036, .008, len(q)) * (1 + .06 * np.sin(np.arange(len(q)) * 1.9)), 12), C, "soft")
    part(T, "head", (0, .41, .03)); h = np.array([0, .462, .050]); p, t = soft([sphere(h, .062, 20, 14, (.95, 1, 1.05)), limb(h + [0, -.014, .045], h + [0, -.030, .135], .026, .021), sphere(h + [0, -.031, .140], .025, 12, 9)], .005, 4); put((p, t), tint(p, C, (h + [0, -.03, .150], .035, "#ff8a7a")), "soft")
    for i, z in enumerate((.03, 0, -.03)): put(limb(h + [0, .055, z], h + [0, .100 - abs(z) * .5, z * 1.5 - .006], .010, .004), "#ff7f9c", "soft"); put(sphere(h + [0, .103 - abs(z) * .5, z * 1.5 - .006], .010, 9, 7), PEARL)
    for s_ in (1, -1): put(sphere(h + [s_ * .042, -.026, .036], .013, 10, 7, (.6, .8, 1)), "#ff8fa8", "soft")
    pet_eyes(T, .040, h[1] + .012, h[2] + .034, .0215, "#3fc8c0")
    part(T, "fin", (0, .28, -.03)); p, t = cutx(scallop2d(.080), .010); p = spin(p, z=1.45); p = spin(p, y=np.pi / 2); put((p + [0, .275, -.028], t), "#ff7f9c", "soft")


def cutx(o, d):
    from spooky import cut
    p, t = cut(o, d); return p - [0, 0, (p[:, 2].min() + p[:, 2].max()) / 2], t


def conchhorn():
    T, y = "conchhorn", .62; part(T); stand(y, .20)
    for a in np.arange(3) * 2.094: put(limb((np.sin(a) * .06, y, np.cos(a) * .06), (np.sin(a) * .15, y + .09, np.cos(a) * .15), .014, .011), GOLD, "gold")
    part(T, "horn", (0, y + .10, 0)); (p, t), k, u = spire(.20, .46, 5, 64, 90, .16, .85); q = spin(p, z=1.15); q = spin(q, y=-.55) + [-.10, y + .18, .06]; c = np.array(props.rgb("#ff9c86")) * (.55 + .45 * k[:, None]) * (1 - .5 * u[:, None]) + np.array(props.rgb("#fff0dc")) * .5 * u[:, None]; put((q, t), np.clip(c, 0, 1))
    # the pink mouth, wide open to the front
    a = np.linspace(0, 2 * np.pi, 48, endpoint=False); C = np.array([.13, y + .17, .15]); n = np.array([.35, .10, 1.0]); n /= np.linalg.norm(n); x = np.cross([0, 1, 0], n); x /= np.linalg.norm(x); w = np.cross(n, x); W = 1 + .08 * np.cos(a * 6)
    ring = lambda r, o: C + n * o + (np.cos(a) * r * W * .78)[:, None] * x + (np.sin(a) * r * W)[:, None] * w
    L = [ring(.10, -.14), ring(.17, -.03), ring(.215, .045), ring(.225, .055), ring(.185, .035), ring(.12, -.02), ring(.05, -.08), ring(.001, -.10)]; P = np.stack(L, 1).reshape(-1, 3); m = grid_tris(48, 8, True); col = np.tile([props.rgb(i) for i in ("#ff9c86", "#ffb09a", "#ffd0c0", "#fff0e4", "#ffb8c4", "#ff8fa8", "#e05f88", "#c04070")], (48, 1)); nn = np.cross(P[m[:, 1]] - P[m[:, 0]], P[m[:, 2]] - P[m[:, 0]]); good = np.einsum("ij,j->i", nn, n)
    m = m if good[(np.arange(len(m)) // 2) % 7 > 3].sum() > 0 else m[:, ::-1]; put((P, m), col)
    part(T, "ring", (0, y + .17, .20)); put(tb(ring(.10, .10), .007, 6, True), GLOW, "glow")


def puffer():
    T, C = "puffer", "#ffd04c"; part(T); q = np.array([0, .17, 0])
    part(T, "body", tuple(q)); p, t = sphere(q, .115, 30, 22, (1, .95, 1)); put((p, t), tint(p, C, ((0, .06, .05), (.13, .10, .15), "#fff8e4"), *[((np.sin(a) * .09, .255, np.cos(a) * .07), .022, "#f09434") for a in np.arange(7) * .9]), "soft")
    for s in (1, -1): put(sphere(q + [s * .070, -.018, .086], .015, 10, 7, (1.2, .7, .5)), PINK, "soft")
    put(tb(np.stack([.017 * np.cos(np.linspace(0, 6.28, 20)[:-1]), .151 + .011 * np.sin(np.linspace(0, 6.28, 20)[:-1]), 0 * np.arange(19) + .115], 1), .0055, 7, True), CORAL)
    for s, nm in ((1, "eyeL"), (-1, "eyeR")): part(T, nm, tuple(q)); c = q + [s * .046, .042, .090]; put(sphere(c, .027, 16, 11), "#ffffff"); put(sphere(c + [0, 0, .010], .0195, 14, 10), "#1f8a9c"); put(sphere(c + [0, 0, .0165], .0135, 12, 9), "#141020"); put(sphere(c + [-.008, .010, .024], .0055, 8, 6), "#ffffff", "glow")
    part(T, "spikes", tuple(q)); N = 60
    for i in range(N):
        yy = 1 - 2 * (i + .5) / N; a = i * 2.39996; d = np.array([np.sin(a) * (1 - yy * yy) ** .5, yy, np.cos(a) * (1 - yy * yy) ** .5])
        if d[2] > .62 and -.45 < d[1] < .65: continue
        put(limb(q + d * .100, q + d * .140, .0085, .0012, 4), "#f0963c")
    for s, nm in ((1, "finL"), (-1, "finR")): part(T, nm, tuple(q + [s * .10, 0, .02])); o = scallop2d(.055); o = spin(np.c_[o, 0 * o[:, 0]], z=-s * 1.35)[:, :2]; plate(o, .009, CORAL, "soft", q + [s * .115, 0, .02])
    part(T, "tail", tuple(q + [0, 0, -.10])); p, t = cutx(scallop2d(.060), .009); p = spin(spin(p, z=1.57), y=np.pi / 2); put((p + q + [0, 0, -.115], t), CORAL, "soft")


# ---------------------------------------------------------------- clam
def octobaby():
    T, C = "octobaby", "#b98af0"; part(T); g = [sphere((0, .085, 0), .074, 18, 12)]
    for i in range(8):
        a = i * np.pi / 4 + .39; d = np.array([np.sin(a), 0, np.cos(a)]); q = curve([d * .035 + [0, .085, 0], d * .095 + [0, .050, 0], d * .150 + [0, .020, 0], d * .195 + [0, .030, 0], d * .195 + [0, .066, 0], d * .170 + [0, .060, 0]], 26); g.append(merge([tb(q, np.linspace(.031, .013, 26), 11), sphere(q[0], .031, 11, 8), sphere(q[-1], .013, 9, 7)])); [put(sphere(q[j] + [0, .012, 0] + d * .010, .0075 - j * .00015, 8, 6), "#ffd0f0") for j in range(15, 25, 3)]
    p, t = soft(g, .0055, 4); put((p, t), tint(p, C, *[((np.sin(i * .785 + .39) * .19, .05, np.cos(i * .785 + .39) * .19), .045, "#e0a8ff") for i in range(8)]), "soft")
    part(T, "tail", (0, .1, -.05)); put(sphere((0, .1, -.05), .012, 6, 5), C, "soft")
    part(T, "head", (0, .115, 0)); h = np.array([0, .205, -.004]); p, t = soft([sphere(h, .098, 26, 18, (1, 1.02, .98)), sphere(h + [0, -.065, .015], .070, 16, 11)], .006, 4); put((p, t), tint(p, C, *[(h + np.array(o), r, "#e4b4ff") for o, r in (((.05, .075, .03), .022), ((-.03, .090, .02), .016), ((-.065, .055, .03), .014), ((.01, .07, -.07), .025))]), "soft")
    for s in (1, -1): put(sphere(h + [s * .064, -.038, .072], .015, 10, 7, (1.2, .7, .5)), "#ff8fc8", "soft")
    a = np.linspace(.3, np.pi - .3, 12); put(tb(np.stack([-.015 * np.cos(a), h[1] - .036 - .011 * np.sin(a), 0 * a + .097], 1), .0026, 6), "#5a2a80"); pet_eyes(T, .043, h[1] + .002, h[2] + .080, .0265, "#ff7ab8")
    part(T, "bow", tuple(h + [.055, .080, .03]))
    p, t = starfish(.040); put((spin(p, x=-.75, z=-.35) + h + [.052, .088, .035], t), CORAL)


def shellphone():
    T, y = "shellphone", .46; part(T); stand(y, .14, "#fff0f6"); put(pill((0, y + .035, 0), (.115, .040, .085), .5), PINK); shell(.055, "#ffe0ec", (0, y + .005, .084), .012)
    for a in np.arange(8) * .785: put(sphere((np.sin(a) * .036, y + .080 + 0 * a, np.cos(a) * .036), .0085, 8, 6), PEARL)
    for s in (1, -1): put(limb((s * .055, y + .06, 0), (s * .065, y + .115, 0), .012, .010), GOLD, "gold")
    q = np.stack([.10 + .018 * np.cos(np.linspace(0, 60, 160)) + .06 * np.sin(np.linspace(0, 3.14, 160)), np.linspace(y + .02, y - .20, 160), .018 * np.sin(np.linspace(0, 60, 160)) + .05], 1); put(tb(q, .0042, 6), PINK)
    part(T, "handset", (0, y + .13, 0)); c = curve([(-.125, y + .125, .01), (-.07, y + .165, 0), (.07, y + .165, 0), (.125, y + .125, .01)], 24); put(tb(c, .020, 12), PEARL)
    for s in (1, -1):
        (p, t), k, u = spire(.052, .115, 4, 36, 40, .18, .8); p = spin(p, z=-s * .55); put((p + [s * .118, y + .10, .01], t), np.clip(np.array(props.rgb("#ffb4c8")) * (.72 + .28 * k[:, None]), 0, 1)); put(sphere((s * .118, y + .098, .012), .049, 16, 8, (1, .35, 1)), "#ff7fa4")


def jellylamp():
    T, y = "jellylamp", 0; part(T); put(tb([[0, .15, 0], [0, 1.4, 0]], .004, 5), GOLD, "gold")
    part(T, "bell", (0, .02, 0)); a = np.linspace(0, np.pi / 2, 14); r = .155; put(lathe(np.r_[[(0, .02), (r * .75, .012)], np.c_[np.cos(a) * r, np.sin(a) * r * .95]], 48, 9, .08, -1, .07), "#ffb4dc", "glow"); [put(sphere((np.sin(k * .698) * r * .97, .002, np.cos(k * .698) * r * .97), .015, 10, 7), PEARL, "glow") for k in range(9)]; put(sphere((0, r * .96, 0), .022, 10, 7), GOLD, "gold"); face((0, .055, 0), .148, .95, "#7a2a70")
    for j in range(8):
        part(T, f"arm{j}", (np.sin(j * .785) * r * .6, 0, np.cos(j * .785) * r * .6)); t = np.linspace(0, 1, 24); d = r * (.72 if j % 2 else .42); L = .34 + .09 * (j % 3); put(tb(np.stack([np.sin(j * .785) * d + .014 * np.sin(t * 9 + j), -t * L, np.cos(j * .785) * d + .012 * np.cos(t * 8 + j)], 1), (.0075 if j % 2 else .013) * (1.15 - t), 7), "#ffd8f0" if j % 2 else "#d8a8ff", "glow")


# ---------------------------------------------------------------- wreck
def treasure():
    T, w, h, d = "treasure", .62, .30, .40; part(T); BR = "#a8583a"; put(pill((0, h / 2, 0), (w / 2, h / 2, d / 2), .10), BR); [put(pill((0, y, 0), (w / 2 + .003, .006, d / 2 + .003), .1), "#6a3426") for y in (.10, .20)]; [put(pill((x, h / 2, 0), (.030, h / 2 + .006, d / 2 + .010), .10), GOLD, "gold") for x in (-.24, .24)]; put(pill((0, h - .01, 0), (w / 2 + .010, .016, d / 2 + .010), .15), GOLD, "gold")
    p, t = sphere((0, h - .01, 0), 1, 30, 14); put(((p - [0, h - .01, 0]) * [w * .45, .10, d * .43] + [0, h - .01, 0], t), GOLD, "gold"); g = rng(4)
    for i in range(46):
        a, k = g.uniform(0, 6.28), g.uniform(0, .95) ** .5; x, z = np.sin(a) * k * w * .42, np.cos(a) * k * d * .40; y = h - .01 + .10 * (1 - k * k) ** .5
        if i % 3: q, t = lathe([(0, 0), (.028, 0), (.028, .007), (0, .007)], 16); put((spin(q, x=g.uniform(-.7, .9), z=g.uniform(-.6, .6)) + [x, y, z], t), GOLD, "gold")
        else: put(sphere((x, y + .008, z), .021, 6 if i % 2 else 12, 4 if i % 2 else 8), [CORAL, PEARL, "#3fd0b0", PEARL, "#7a8cff"][i % 5], "shiny")
    part(T, "pearl", (0, h + .10, .02)); put(sphere((0, h + .10, .02), .075, 26, 18), "#fff0f8", "glow")
    part(T, "lid", (0, h + .01, -d / 2)); a = np.linspace(0, np.pi, 24); o = np.r_[np.stack([np.cos(a) * d / 2, np.sin(a) * .15], 1)]
    for i, wd, k, c, cl in ((0, w / 2, 1.0, "#b8663f", "shiny"), (1, .030, 1.05, GOLD, "gold"), (-1, .030, 1.05, GOLD, "gold")):
        P = np.r_[[(x_, q[1] * k + h + .012, q[0] * k) for x_ in (-wd, wd) for q in o]] + [i * .24, 0, 0]; n = len(o); m = np.concatenate([[[j, j + 1, n + j], [j + 1, n + j + 1, n + j]] for j in range(n - 1)] + [[[0, j + 1, j]] for j in range(1, n - 1)] + [[[n, n + j, n + j + 1]] for j in range(1, n - 1)] + [[[0, n, n - 1], [n, 2 * n - 1, n - 1]]]); mm = np.cross(P[m[:, 1]] - P[m[:, 0]], P[m[:, 2]] - P[m[:, 0]]); bad = np.einsum("ij,ij->i", mm, P[m].mean(1) - P.mean(0)) < 0; m[bad] = m[bad][:, ::-1]; put((P, m), c, cl)
    shell(.060, GOLD, (0, h - .01, d / 2 + .012), .022, "gold", "#fff0b8")


def shipwheel():
    T, y = "shipwheel", .92; part(T); BR = "#a8603c"; put(pill((0, .03, 0), (.20, .03, .16), .2), "#6a3a28"); hollow([(0, .05), (.075, .05), (.055, .12), (.050, y - .20), (.075, y - .15), (.080, y + .10), (0, y + .14)], BR); put(ringy(.060, .13, .012), GOLD, "gold"); put(ringy(.079, y - .13, .011), GOLD, "gold"); put(limb((0, y, 0), (0, y, .12), .030, .026), GOLD, "gold")
    part(T, "wheel", (0, y, .12)); a = np.linspace(0, 2 * np.pi, 64, endpoint=False); C = lambda r, z=.12: np.stack([np.cos(a) * r, np.sin(a) * r + y, 0 * a + z], 1); put(tb(C(.255), .026, 12, True, flat=.8), "#c07a48"); put(tb(C(.255, .143), .008, 7, True), GOLD, "gold"); put(tb(C(.075), .020, 10, True), "#c07a48"); put(sphere((0, y, .125), .058, 20, 13, (1, 1, .55)), GOLD, "gold")
    for k in range(8): b = k * np.pi / 4; u = np.array([np.cos(b), np.sin(b), 0]); put(limb(u * .07 + [0, y, .12], u * .27 + [0, y, .12], .013, .013), BR); s = np.linspace(0, 1, 12); put(tb(np.outer(.275 + .095 * s, u) + [0, y, .12], .010 + .011 * np.sin(np.pi * s), 10), CORAL if k == 2 else "#c07a48"); put(sphere(u * .372 + [0, y, .12], .013, 10, 7), GOLD, "gold")
    p, t = starfish(.05); put((p + [0, y, .150], t), CORAL)


def bottle():
    T = "bottle"; part(T); p, t = lathe([(0, 0), (.24, 0), (.21, .016), (.13, .036), (0, .044)], 44); put((p * [1, 1, .72], t), "#e8c48c", "soft"); g = rng(3); [put(sphere((np.sin(a) * .19, .02, np.cos(a) * .13), .016, 9, 6, (1.3, .7, 1)), c) for a, c in zip((.6, 2.2, 4.0, 5.3), (PINK, PEARL, AQUA, CORAL))]
    O = lambda q: spin(q, z=-1.30) + [-.15, .078, 0]
    part(T, "glass", (0, .10, 0)); q, t = lathe([(0, 0), (.062, .003), (.068, .02), (.068, .19), (.050, .235), (.026, .262), (.024, .310), (.031, .315), (.031, .328), (.022, .330)], 40); put((O(q), t), "#c8fff0", "glass")
    part(T, "cork", tuple(O(np.array([[0, .33, 0]]))[0])); q, t = lathe([(0, .300), (.021, .300), (.025, .362), (0, .366)], 20); put((O(q), t), "#c8905c")
    part(T, "note", tuple(O(np.array([[0, .14, 0]]))[0])); q, t = lathe([(.0, .05), (.022, .05), (.022, .22), (0, .22)], 20); put((O(q), t), "#fff2d0"); q = np.stack([np.cos(a := np.linspace(0, 6.28, 25)[:-1]) * .0235, 0 * a + .135, np.sin(a) * .0235], 1); put(tb(O(q), .0042, 6, True), CORAL)
    part(T, "sheet", (0, .34, .06)); x, y = np.meshgrid(np.linspace(-1, 1, 14), np.linspace(-1, 1, 12), indexing="ij"); q = np.stack([x * .125, .34 + y * .095, .06 + .022 * np.sin(y * 3.2) + .008 * x * x], -1).reshape(-1, 3); t = grid_tris(14, 12); m = np.cross(q[t[0, 1]] - q[t[0, 0]], q[t[0, 2]] - q[t[0, 0]]); t = t if m[2] > 0 else t[:, ::-1]; put((q, t), "#fff2d0", "soft"); put((q - [0, 0, .002], t[:, ::-1]), "#f0dca8", "soft"); plate(heart2d(.040)[::2, :2], .008, CORAL, "shiny", (0, .34, .070)); [put(limb((-.09, .34 + s * .062, .062 + .022 * np.sin(s * 2.1)), (.09, .34 + s * .062, .062 + .022 * np.sin(s * 2.1)), .0026, .0026), TEAL) for s in (1, -1)]


# ---------------------------------------------------------------- deep
def angler():
    T, C = "angler", "#5a48c8"; part(T); q = np.array([0, .30, 0]); p, t = soft([sphere(q, .125, 24, 16, (1, .95, 1.05)), sphere(q + [0, -.04, .06], .100, 18, 12, (1.1, .75, 1)), limb(q + [0, .01, -.10], q + [0, .02, -.20], .060, .026)], .008, 4); put((p, t), tint(p, C, ((0, .20, .06), (.12, .08, .15), "#a89af8")), "soft")
    for s, nm in ((1, "finL"), (-1, "finR")): part(T, nm, tuple(q + [s * .11, -.01, -.01])); o = scallop2d(.080); o = spin(np.c_[o, 0 * o[:, 0]], z=-s * 1.45)[:, :2]; plate(o, .010, "#ff8fe0", "soft", q + [s * .125, -.01, -.01])
    part(T, "tail", tuple(q + [0, .02, -.20])); p, t = cutx(fluke2d(.13), .012); p = spin(spin(p, z=0), x=-1.57); p = spin(p, z=1.57); put((p + q + [0, .02, -.19], t), "#ff8fe0", "soft")
    part(T, "jaw", tuple(q + [0, -.045, .04])); p, t = soft([sphere(q + [0, -.085, .075], .085, 18, 12, (1.18, .42, 1)), sphere(q + [0, -.09, .03], .07, 14, 10, (1.2, .5, 1))], .006, 4); put((p, t), "#8a7af0", "soft")
    for k in range(5): x = (k - 2) * .034; put(limb(q + [x, -.058, .150 - abs(x) * .45], q + [x, -.022 - .004 * (k % 2), .156 - abs(x) * .45], .0085, .0016), "#ffffff")
    part(T, "eyes", tuple(q)); [put(sphere(q + [s * .052, .048, .098], .036, 18, 12), "#f4fff8") or put(sphere(q + [s * .052, .046, .113], .026, 16, 11), "#3fd8c0") or put(sphere(q + [s * .052, .046, .122], .0185, 14, 10), "#141030") or put(sphere(q + [s * .052 - .010, .060, .134], .0075, 8, 6), "#ffffff", "glow") for s in (1, -1)]; [put(sphere(q + [s * .094, -.005, .088], .014, 10, 7, (1.1, .7, .6)), "#ff8fe0", "soft") for s in (1, -1)]
    part(T, "lure", tuple(q + [0, .11, .03])); c = curve([q + [0, .105, .03], q + [0, .20, .05], q + [0, .235, .13], q + [0, .175, .19]], 24); put(tb(c, np.linspace(.012, .006, 24), 9), C, "soft"); part(T, "bulb", tuple(c[-1])); put(sphere(c[-1] + [0, -.012, 0], .034, 18, 12), GLOW, "glow")


def glowpipes():
    T = "glowpipes"; part(T); p, t = sphere((0, 0, 0), 1, 40, 12); put((p * [.36, .12, .20], t), "#4a40a0", "soft"); g = rng(6); [put(sphere((np.sin(a) * .30, .055, np.cos(a) * .15), .030, 10, 7), ["#ff8fe0", LILAC, GLOW][i % 3], "shiny") for i, a in enumerate(np.linspace(-1.3, 1.3, 6))]
    H = (.42, .52, .62, .74, .60, .50, .40)
    for i, h in enumerate(H):
        x = (i - 3) * .092; z = -.02 - .03 * abs(i - 3) * .3; col = [GLOW, "#8fc8ff", LILAC, "#ff9ce8", "#ffb0c8", "#ffe08a", "#b8ffa8"][i]; part(T, f"pipe{i}", (x, .06, z)); q, t = lathe([(0, 0), (.030, 0), (.034, h * .5), (.044, h - .02), (.050, h), (.042, h + .006), (.030, h - .02), (0, h - .06)], 26); put((q + [x, .05, z], t), col, "shiny"); [put(tb(np.stack([x + np.cos(b := np.linspace(0, 6.28, 25)[:-1]) * (.036 + .010 * k), 0 * b + .05 + h * k, z + np.sin(b) * (.036 + .010 * k)], 1), .0055, 6, True), "#ffffff", "glow") for k in (.3, .55, .8)]
        part(T, f"puff{i}", (x, h + .10, z)); put(sphere((x, h + .10, z), .030, 14, 10), col, "glow")


def seaslug():
    T, C = "seaslug", "#7fe8ff"; part(T); k = np.linspace(0, 1, 26); s = np.stack([0 * k, .062 + .012 * np.sin(k * 3.1), -.15 + .24 * k], 1); p, t = soft([tb(s, .064 * np.sin(np.pi * (k * .86 + .10)) ** .6, 20)], .006, 4); put((p, t), tint(p, C, ((0, .02, 0), (.09, .035, .2), "#f0ffff")), "soft")
    for sd in (1, -1):  # a frilled hem that runs along each side
        a = np.linspace(0, 1, 60); w = .050 + .012 * np.sin(a * 32); q0 = np.stack([sd * .045 * np.sin(np.pi * (a * .8 + .1)), .030 + 0 * a, -.15 + .23 * a], 1); q1 = q0 + np.stack([sd * w * np.sin(np.pi * (a * .84 + .08)), -.014 + .014 * np.cos(a * 32), 0 * a], 1); P = np.stack([q0, q1], 1).reshape(-1, 3); m = grid_tris(60, 2); put((P, m), "#ff8fe0", "soft"); put((P - [0, .002, 0], m[:, ::-1]), "#ff8fe0", "soft"); put(tb(q1, .0045, 6), "#ffe08a", "glow")
    part(T, "tail", (0, .10, -.08))
    for i in range(16): a = i * 2.4; r = .034 * (i / 15) ** .5; b = np.array([np.sin(a) * r, .105, -.075 + np.cos(a) * r]); e = b + [np.sin(a) * r * 1.3, .075 - r * .5, np.cos(a) * r * 1.3 - .01]; put(limb(b, e, .010, .012), "#a88cff", "soft"); put(sphere(e, .0145, 10, 7), "#ff9ce8" if i % 2 else GLOW, "glow")
    part(T, "head", (0, .085, .08)); h = np.array([0, .105, .105]); p, t = sphere(h, .070, 24, 16, (1.05, .92, .95)); put((p, t), tint(p, C, (h + [0, -.05, .04], (.05, .035, .06), "#f0ffff")), "soft"); pet_eyes(T, .031, h[1] + .010, h[2] + .054, .0195, "#a04ae0"); part(T, "head", (0, .085, .08)); [put(sphere(h + [s * .050, -.020, .046], .011, 9, 6, (1.2, .7, .5)), "#ff8fd0", "soft") for s in (1, -1)]; a = np.linspace(.3, np.pi - .3, 10); put(tb(np.stack([-.011 * np.cos(a), h[1] - .020 - .008 * np.sin(a), 0 * a + h[2] + .064], 1), .0022, 6), "#2a3a80")
    for s, nm in ((1, "earL"), (-1, "earR")): r0 = h + [s * .030, .055, .005]; part(T, nm, tuple(r0)); c = curve([r0, r0 + [s * .012, .040, .002], r0 + [s * .030, .070, .010]], 12); put(tb(c, np.linspace(.011, .009, 12), 9), "#a88cff", "soft"); put(sphere(c[-1], .0155, 12, 8), "#ff9ce8", "glow")


# ---------------------------------------------------------------- stage
def crab():
    T, C = "crab", "#ff6a54"; part(T); p, t = soft([sphere((0, .115, 0), .1, 24, 16, (1.35, .78, .95))], .007, 3); put((p, t), tint(p, C, ((0, .06, .07), (.10, .035, .05), "#ffd8b8"), *[((x, .18, .0), .016, "#ffb04c") for x in (-.06, 0, .06)]), "soft")
    for s in (1, -1):
        for j in range(3): z = (j - 1) * .045; put(tb(curve([(s * .10, .095, z), (s * .165, .115, z * 1.3), (s * .195, .010, z * 1.6)], 14), np.linspace(.015, .007, 14), 9), "#e0503c", "soft")
    part(T, "tail", (0, .1, -.08)); put(sphere((0, .1, -.08), .01, 6, 5), C, "soft"); part(T, "head", (0, .15, .04)); h = np.array([0, .215, .055])
    for s in (1, -1): put(limb((s * .038, .165, .050), (s * .040, .215, .055), .011, .010), C, "soft"); put(sphere((s * .074, .118, .078), .014, 10, 7, (1.1, .7, .6)), PINK, "soft")
    a = np.linspace(.2, np.pi - .2, 14); put(tb(np.stack([-.030 * np.cos(a), .125 - .020 * np.sin(a), .094 + .002 * np.sin(a)], 1), .0036, 7), "#7a1c24"); pet_eyes(T, .041, .226, .060, .026, "#2f9d8c")
    for s, nm in ((1, "armL"), (-1, "armR")):
        part(T, nm, (s * .115, .13, .03)); e = np.array([s * .205, .215, .065]); put(tb(curve([(s * .11, .125, .03), (s * .175, .135, .05), e], 14), .017, 10), C, "soft"); p, t = soft([sphere(e + [s * .004, .030, 0], .040, 14, 10, (1, 1, .7)), limb(e + [-s * .022, .05, 0], e + [-s * .008, .090, 0], .017, .006), limb(e + [s * .026, .05, 0], e + [s * .020, .092, 0], .015, .006)], .0055, 3); put((p, t), C, "soft"); m = e + [s * .008, .085, .012]; put(limb(m, m + [s * .012, .070, .01], .008, .008), "#c8905c"); q = m + [s * .020, .115, .015]; put(sphere(q, .046, 20, 14, (1, 1.15, 1)), AQUA if s > 0 else "#ffd04c"); r = np.linspace(0, 6.28, 40)[:-1]; put(tb(np.stack([np.cos(r) * .0465, .008 * np.sin(r * 5), np.sin(r) * .0465], 1) + q, .0058, 7, True), PINK)


def clamhalf(at, r, h, col, inner):
    """One ribbed half of a clam: a dome (h > 0) or a bowl (h < 0) with a wavy rim and a lined inside."""
    a, b = np.meshgrid(np.linspace(0, 2 * np.pi, 120, endpoint=False), np.linspace(0, np.pi / 2, 14), indexing="ij"); w = 1 + .055 * np.cos(a * 11) * np.cos(b) ** .5 * smooth(-.9, .3, np.cos(a)); y = np.sin(b) * h * r + .045 * r * np.cos(a * 11) * np.cos(b) ** 6 * smooth(-.6, .6, np.cos(a))
    P = np.stack([np.sin(a) * np.cos(b) * r * 1.18 * w, y, np.cos(a) * np.cos(b) * r * .92 * w], -1).reshape(-1, 3); m = grid_tris(120, 14, True); up = lambda q, g: np.cross(q[g[:, 1]] - q[g[:, 0]], q[g[:, 2]] - q[g[:, 0]])[:, 1].sum()
    m = m if up(P, m) * h > 0 else m[:, ::-1]; put((P + at, m), col); f = fan(np.stack([P[::14, 0], P[::14, 2]], 1) * .96)[0]; k = np.arange(120); g = np.stack([0 * k, k + 1, (k + 1) % 120 + 1], 1); D = np.stack([f[:, 0], .30 * h * r * np.r_[1.0, np.zeros(120)] + np.r_[0, P[::14, 1]], f[:, 1]], 1); g = g if up(D, g) * h < 0 else g[:, ::-1]; put((D + at, g), inner)


def choir():
    T = "choir"; part(T); p, t = sphere((0, 0, 0), 1, 40, 12); put((p * [.42, .13, .24], t), "#e87a5c", "soft"); [put(tb(curve([(x, .05, z), (x * 1.08, .16, z), (x * 1.18, h, z + .02)], 12), np.linspace(.022, .012, 12), 9), c, "soft") for x, z, h, c in ((-.33, .06, .27, PINK), (.34, .05, .24, "#ffd04c"), (-.30, -.10, .36, AQUA), (.31, -.10, .38, LILAC))]
    for i, (x, y, z, r, c, inner) in enumerate(((-.21, .12, .07, .125, "#ff9cc0", "#ffe4ee"), (0, .24, -.06, .150, "#8f9cf4", "#e8ecff"), (.21, .12, .07, .115, "#ffc04c", "#fff2d0"))):
        o = np.array([x, y, z]); part(T, f"low{i}", tuple(o + [0, .02, -.80 * r])); clamhalf(o + [0, .02, 0], r, -.42, c, inner); put(sphere(o + [0, .035, .35 * r], .020 + r * .10, 16, 11), PEARL, "glow")
        part(T, f"top{i}", tuple(o + [0, .02, -.80 * r])); clamhalf(o + [0, .024, 0], r, .62, c, "#ff7a9c")
        for s in (1, -1): e = o + [s * r * .38, .024 + .56 * r, r * .42]; put(sphere(e, r * .20, 14, 10), "#ffffff"); put(sphere(e + [0, .002, r * .075], r * .145, 12, 9), "#1c1438"); put(sphere(e + [-r * .04, r * .07, r * .17], r * .045, 7, 5), "#ffffff", "glow")


def kelpharp():
    T = "kelpharp"; part(T); put(lathe([(0, 0), (.19, 0), (.19, .035), (.15, .06), (.13, .10), (0, .11)], 40), "#ffe0c8"); put(ringy(.19, .02, .009), GOLD, "gold"); L = curve([(-.14, .09, 0), (-.23, .42, 0), (-.24, .78, 0), (-.14, 1.02, 0), (-.03, 1.04, 0), (-.02, .95, 0), (-.08, .93, 0)], 60); R = L * [-1, 1, 1]
    for q in (L, R): put(tb(q, np.linspace(.034, .012, 60), 12), CORAL); [put(sphere(q[i] + [0, 0, .030 - i * .0003], .010, 9, 7), PEARL) for i in range(4, 52, 6)]
    put(limb((-.235, .80, 0), (.235, .80, 0), .018, .018), GOLD, "gold"); put(limb((-.15, .13, 0), (.15, .13, 0), .020, .020), GOLD, "gold"); p, t = starfish(.075); put((p + [0, 1.02, .02], t), "#ffd04c")
    for i in range(7): x0, x1 = (i - 3) * .040, (i - 3) * .062; part(T, f"string{i}", (x0, .13, 0)); s = np.linspace(0, 1, 40); q = np.stack([x0 + (x1 - x0) * s, .13 + .67 * s, .012 * np.sin(s * 14 + i)], 1); put(tb(q, .0085 * (1 + .55 * np.sin(s * 40 + i)), 7, flat=.5), ["#58c878", AQUA, "#a8e060", "#3fc8a0"][i % 4], "shiny")


# ---------------------------------------------------------------- cove
def dolphin():
    T, C = "dolphin", "#6fa8e8"; part(T); q = np.array([0, .34, 0]); k = np.linspace(0, 1, 30); s = np.stack([0 * k, .34 + .035 * np.sin(k * 3.1), -.22 + .36 * k], 1); p, t = soft([tb(s, np.interp(k, [0, .3, .7, 1], [.036, .078, .104, .085]), 22), sphere(s[-1], .085, 18, 12)], .007, 4); put((p, t), tint(p, C, ((0, .255, .04), (.085, .055, .24), "#f4fbff")), "soft")
    p, t = cutx(np.array([[0, 0], [.10, 0], [.015, .085], [-.012, .098], [-.004, .050]]), .018); p = spin(p, y=-np.pi / 2); put((p + [0, .455, -.055], t), "#5a90d8", "soft")
    for sd, nm in ((1, "finL"), (-1, "finR")): part(T, nm, (sd * .085, .315, .06)); c = curve([(sd * .075, .315, .065), (sd * .135, .270, .040), (sd * .170, .225, -.005)], 16); put(tb(c, .038 * np.sin(np.linspace(1.2, 2.95, 16)), 12, flat=.35), "#5a90d8", "soft")
    part(T, "tail", (0, .345, -.20)); put(limb((0, .342, -.20), (0, .352, -.30), .040, .020), C, "soft"); p, t = cutx(fluke2d(.155), .020); p = spin(p, x=-1.45); put((p + [0, .352, -.285], t), "#5a90d8", "soft")
    part(T, "head", (0, .36, .12)); h = np.array([0, .372, .165]); p, t = soft([sphere(h, .092, 24, 16, (.98, .95, 1)), limb(h + [0, -.028, .075], h + [0, -.038, .150], .036, .022)], .006, 4); put((p, t), tint(p, C, (h + [0, -.075, .05], (.085, .045, .16), "#f4fbff")), "soft"); a = np.linspace(-1, 1, 24); put(tb(np.stack([.046 * a, h[1] - .034 + .014 * a * a, h[2] + .172 - .105 * a * a], 1), .0024, 6), "#3a5a98")
    for sd in (1, -1): put(sphere(h + [sd * .070, -.020, .050], .014, 10, 7, (.6, .8, 1.1)), PINK, "soft")
    pet_eyes(T, .062, h[1] + .012, h[2] + .058, .0235, "#3a6ad8")


def turtle():
    T, C = "turtle", "#8fd87a"; part(T); p, t = sphere((0, .070, -.02), 1, 40, 20); d = (p - [0, .070, -.02]); f = np.where(d[:, 1] > 0, .098, .026); put((d * np.stack([0 * f + .125, f, 0 * f + .140], 1) + [0, .070, -.02], t), "#ffb86a"); put(tb(np.stack([.128 * np.sin(a := np.linspace(0, 6.28, 49)[:-1]), .068 + .004 * np.cos(a * 12), .143 * np.cos(a) - .02], 1), .0135, 9, True), "#ff8a5c")
    for i, (x, z) in enumerate(((0, 0), *[(np.sin(b) * .60, np.cos(b) * .60) for b in np.arange(6) * 1.0472])): y = (1 - x * x - z * z) ** .5; n = np.array([x / .125, y / .098, z / .140]); n /= np.linalg.norm(n); c = np.array([x * .125, .070 + y * .098, z * .140 - .02]); q, m = lathe([(0, 0), (.040, 0), (.034, .007), (0, .010)], 6); u = np.cross(n, [0, 0, 1.0]); u /= np.linalg.norm(u); v = np.cross(u, n); put((q @ np.stack([u, n, v]) + c, m), "#3fc0a8" if i else "#ff7a9c", "shiny", flat=True)
    for sx in (1, -1):
        for sz, nm in ((1, "f"), (-1, "b")): part(T, f"{nm}{'L' if sx > 0 else 'R'}", (sx * .10, .055, sz * .07 - .01)); r = .115 if sz > 0 else .06; c = curve([(sx * .09, .055, sz * .07 - .01), (sx * (.09 + r * .7), .045, sz * .10 - .01), (sx * (.09 + r), .018, sz * .10 - .04)], 16); put(tb(c, .040 * np.sin(np.linspace(1.0, 2.9, 16)) * (1 if sz > 0 else .8), 12, flat=.45), C, "soft")
    part(T, "tail", (0, .055, -.15)); put(limb((0, .055, -.14), (0, .045, -.195), .018, .005), C, "soft"); part(T, "head", (0, .085, .11)); h = np.array([0, .135, .175]); p, t = soft([sphere(h, .068, 22, 15, (1, .95, 1)), limb((0, .070, .10), h + [0, -.02, -.02], .038, .040)], .006, 4); put((p, t), tint(p, C, (h + [0, -.04, .05], (.045, .030, .04), "#e4ffd0")), "soft"); [put(sphere(h + [s * .048, -.018, .045], .011, 9, 6, (1.1, .7, .6)), PINK, "soft") for s in (1, -1)]; a = np.linspace(.3, 2.84, 10); put(tb(np.stack([-.016 * np.cos(a), h[1] - .020 - .009 * np.sin(a), 0 * a + h[2] + .065], 1), .0024, 6), "#2f6a4a"); pet_eyes(T, .032, h[1] + .013, h[2] + .052, .0200, "#d8783c")


def sandcastle():
    T, S = "sandcastle", "#f6dcae"; part(T); p, t = sphere((0, 0, 0), 1, 44, 12); put((p * [.27, .06, .21], t), S, "soft"); put(pill((0, .11, 0), (.15, .075, .095), .14), S, "soft")
    for x, z, r, h in ((-.15, .06, .050, .24), (.15, .06, .050, .24), (0, -.05, .068, .34)):
        q, t = lathe([(0, .02), (r * 1.12, .02), (r, h), (r * 1.12, h + .012), (r * 1.12, h + .030), (0, h + .030)], 28); put((q + [x, 0, z], t), S, "soft"); [put(pill((x + np.sin(a) * r * .92, h + .040, z + np.cos(a) * r * .92), (.014, .016, .014), .2), S, "soft") for a in np.arange(6) * 1.0472]; put(pill((x, h * .72, z + r * .98), (.012, .024, .010), .7), "#a87a4c")
    put(pill((0, .085, .094), (.032, .055, .010), .7), "#a87a4c"); shell(.036, PINK, (0, .165, .098), .012); [shell(.024, c, (x, .10, .099), .009) for x, c in ((-.085, AQUA), (.085, CORAL))]; put(limb((0, .36, -.05), (0, .56, -.05), .005, .005), "#c07a48"); put(sphere((0, .565, -.05), .010, 9, 7), GOLD, "gold")
    part(T, "flag", (0, .38, -.05)); x, y = np.meshgrid(np.linspace(0, 1, 16), np.linspace(-1, 1, 5), indexing="ij"); q = np.stack([.006 + .125 * x, .42 + y * .036 * (1 - x * .85), -.05 + .012 * np.sin(x * 7)], -1).reshape(-1, 3); t = grid_tris(16, 5); n = np.cross(q[t[0, 1]] - q[t[0, 0]], q[t[0, 2]] - q[t[0, 0]]); t = t if n[2] > 0 else t[:, ::-1]; put((q, t), CORAL, "soft"); put((q - [0, 0, .001], t[:, ::-1]), CORAL, "soft")
    part(T, "crabling", (0, .05, .13)); c = np.array([0, .075, .150]); put(sphere(c, .030, 16, 11, (1.3, .8, .9)), "#ff5f4c"); [put(limb(c + [s * .012, .018, .010], c + [s * .013, .040, .012], .0045, .004), "#ff5f4c") or put(sphere(c + [s * .013, .045, .014], .0095, 10, 7), "#ffffff") or put(sphere(c + [s * .013, .045, .020], .0055, 8, 6), "#1c1438") or put(sphere(c + [s * .050, .016, .008], .016, 10, 7, (1, 1.1, .7)), "#ff5f4c") for s in (1, -1)]


ROOMS = {"gate": (seahorse, conchhorn, puffer), "clam": (octobaby, shellphone, jellylamp), "wreck": (treasure, shipwheel, bottle), "deep": (angler, glowpipes, seaslug), "stage": (crab, choir, kelpharp), "cove": (dolphin, turtle, sandcastle)}
if __name__ == "__main__":
    for w in sys.argv[1:] or ROOMS:
        props.THINGS.clear()
        for f in ROOMS[w]: f()
        props.export(f"ocean-{w}")
