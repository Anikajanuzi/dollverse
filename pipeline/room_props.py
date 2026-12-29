"""One plaything for each of the newer rooms, built like those in props.py.
   python3 pipeline/room_props.py [room ...]        Output: assets/sets/<room>-things.glb"""
import sys

import numpy as np

import props
from props import part, ringy, solid, tb
from sets import heart2d, lathe, star2d
from rooms import box
from shapes import grid_tris, rbox, smooth, sphere

GOLD, STEEL = "#e8b64c", "#d9d6e6"


def put(m, col, cls="shiny", at=(0, 0, 0), flat=False, face=None):
    """props.put with the outside always facing out."""
    p, t = np.asarray(m[0], float), np.asarray(m[1]); n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    s = (n @ np.asarray(face, float)).sum() if face is not None else (n * (p[t].mean(1) - p.mean(0))).sum()
    props.put((p, t if s >= 0 else t[:, ::-1]), col, cls, at, flat)


def pillow(c, h, exp=.35, taper=0.0, n=28, m=14):
    return rbox(np.array(c, float), h, exp=exp, taper=taper, n=n, m=m)


def bluebird():
    T, B, W = "bluebird", "#5fb4f4", "#fff6f0"; part(T)
    put(lathe([(0, 0), (.17, 0), (.17, .03), (.07, .07), (.055, .12), (.05, .50), (.07, .56), (.24, .63), (.30, .71), (.31, .74), (.28, .74), (.23, .68), (0, .66)], 44, 14, .12, .12, .5), "#fff1e6"); put(ringy(.302, .74, .010), GOLD, "gold"); put(ringy(.172, .02, .008), GOLD, "gold")
    put(lathe([(0, .705), (.262, .705)], 40), "#8fe0ff", "glass", face=(0, 1, 0)); put(lathe([(0, .69), (.25, .69)], 40), "#6fc4f0", face=(0, 1, 0))
    for k in range(9):
        a = k * .7; q = np.array([np.sin(a) * .31, .75, np.cos(a) * .31])
        for j in range(5):
            b = j * 1.2566; put(sphere(q + [np.cos(b) * .018, .008, np.sin(b) * .018], .014, 8, 6, (1, .6, 1)), ("#ff8fb8", "#fff0f4", "#ffd36b")[k % 3])
        put(sphere(q + [0, .015, 0], .009, 8, 6), "#ffe08a")
    y = .765; part(T, "bird", (0, y, .27))
    c = np.array([0, y + .085, .26]); p, t = props.soft([sphere(c, .070, 20, 14, (.92, .95, 1.12)), sphere(c + [0, .055, .035], .056, 18, 12), tb([c + [0, -.01, -.05], c + [0, .0, -.11], c + [0, .02, -.17]], np.array([.045, .024, .012]), 12, flat=.5)], .0055, 5)
    put((p, t), props.tint(p, B, (c + [0, -.02, .065], (.055, .060, .055), "#ffc09a"), (c + [0, .045, .085], (.034, .030, .03), W)), "soft")
    put(tb([c + [0, .050, .085], c + [0, .046, .118]], np.array([.014, .002]), 8), "#ffb84c")
    for s in (1, -1):
        e = c + [s * .030, .066, .078]; put(sphere(e, .0135, 14, 10), "#1a1018"); put(sphere(e + [-.003, .005, .010], .0045, 8, 6), "#ffffff", "glow")
        put(tb([c + [s * .022, -.06, .01], c + [s * .024, -.088, .014]], .005, 6), "#ffa04c")
        for k in range(3):
            put(tb([c + [s * .024, -.086, .012], c + [s * .024 + .012 * (k - 1), -.090, .036]], .0036, 5), "#ffa04c")
    for k in range(3):
        put(tb([c + [0, .105, .035], c + [0, .128 + .006 * k, .020 - .012 * k]], np.array([.008, .002]), 6), B, "soft")
    for s, nm in ((1, "wingL"), (-1, "wingR")):
        part(T, nm, tuple(c + [s * .058, .025, .01]))
        for k in range(4):
            u = np.linspace(0, 1, 10); L = .125 - .018 * k; f = np.stack([s * (.060 + .012 * np.sin(u * 3)), .025 - .018 * k - .030 * u, .02 - L * u], 1) + c; put(tb(f, .020 * np.sin(np.clip(u * .88 + .08, 0, 1) * np.pi) ** .7 + .002, 9, flat=.35, up=np.tile([s * 1., 0, 0], (10, 1))), ("#3f8fe0", "#4aa0ec", "#7fc8ff", "#a8dcff")[k], "soft")


def toadstools():
    T = "toadstools"; part(T); put(pillow((0, .025, 0), (.42, .035, .20), .8), "#6cc07a", "soft")
    for k, (x, z, h, r, c) in enumerate(((-.30, .03, .20, .095, "#ff7ab0"), (-.13, -.05, .33, .125, "#ffb04c"), (.05, .06, .24, .105, "#5fd0c0"), (.20, -.05, .42, .135, "#a07af0"), (.35, .05, .17, .085, "#ff6f7a"))):
        part(T, f"m{k}", (x, .03, z)); at = np.array([x, .03, z]); s = np.linspace(0, 1, 10)
        put(tb(np.stack([0 * s, h * s, 0 * s], 1) + at, r * (.36 - .10 * np.sin(s * 2.8)), 16), "#fff2dc", "soft")
        put(lathe(np.array([(0, .72), (.35, .68), (.70, .52), (.93, .26), (1.0, .02), (.92, -.05), (.5, .04), (.2, .06)]) * r + [0, h - .02], 32), c, at=at)
        for j in range(9):
            b, e = j * 2.4 + k, .2 + .65 * ((j * .618) % 1); yy = np.interp(e, [0, .35, .7, .93], [.72, .68, .52, .26]) * r; put(sphere((np.sin(b) * e * r, h - .02 + yy, np.cos(b) * e * r), r * .12, 10, 6, (1, .45, 1)), "#fff6d8", "glow", at=at)
        for s_ in (1, -1):
            put(sphere((s_ * r * .16, h * .55, r * .30), r * .06 + .003, 9, 7, (1, 1.4, .6)), "#2a1a2a", at=at)
        a = np.linspace(.3, np.pi - .3, 8); put(tb(np.stack([np.cos(a) * r * .10, h * .55 - r * .10 - np.sin(a) * r * .06, 0 * a + r * .325], 1), .0028, 5), "#c04a6a", at=at)


def swan():
    from scipy.interpolate import CubicSpline
    T, W = "swan", "#fffaff"; part(T); s = np.linspace(0, 1, 30)
    p, t = props.soft([sphere((-.02, .17, 0), .20, 26, 18, (1.55, .78, .92)), tb([[-.24, .20, 0], [-.36, .28, 0], [-.43, .37, 0]], np.array([.10, .055, .012]), 14, flat=.7), sphere((.20, .20, 0), .13, 20, 14)], .011, 6); put((p, t), W, "soft")
    for sd in (1, -1):
        for k in range(7):
            u = np.linspace(0, 1, 14); L = .40 - .030 * k; f = np.stack([.14 - L * u ** .9, .24 + (.20 - .034 * k) * np.sin(u * 1.75), sd * (.135 + .045 * np.sin(u * np.pi) - .004 * k)], 1); put(tb(f, .040 * np.sin(np.clip(u * .88 + .10, 0, 1) * np.pi) ** .8 + .004, 9, flat=.42, up=np.tile([0, 0, sd * 1.], (14, 1))), W if k % 2 else "#f0dcf4", "soft")
    part(T, "neck", (.22, .24, 0)); nk = CubicSpline(np.linspace(0, 1, 6), np.array([[.22, .20, 0], [.34, .34, 0], [.30, .52, 0], [.24, .66, 0], [.31, .78, 0], [.40, .755, 0]]))(s); put(tb(nk, .072 - .038 * smooth(0, .8, s), 16), W, "soft")
    h = nk[-1]; put(sphere(h + [.0, .0, 0], .052, 18, 12, (1.25, .95, .92)), W, "soft"); put(tb([h + [.04, -.004, 0], h + [.09, -.022, 0], h + [.135, -.036, 0]], np.array([.030, .021, .006]), 10, flat=.8), "#ff9a4c")
    for sd in (1, -1):
        put(sphere(h + [.030, .012, sd * .041], .012, 12, 8), "#2a1a2a"); put(tb([h + [.052, .010, sd * .036], h + [.034, .026, sd * .044], h + [.010, .026, sd * .045]], .0045, 6), "#5a3a5a")
    c = h + [-.012, .050, 0]; put(ringy(.034, 0, .006, 28, 7), GOLD, "gold", at=c)
    for k in range(7):
        b = k * 2 * np.pi / 7; q = c + [np.sin(b) * .034, 0, np.cos(b) * .034]; put(tb([q, q + [np.sin(b) * .006, .036, np.cos(b) * .006]], np.array([.0065, .001]), 6), GOLD, "gold"); put(sphere(q + [np.sin(b) * .006, .038, np.cos(b) * .006], .0055, 8, 6), "#ff8fc0")


def rocking_horse():
    T, W, P = "horse", "#fff6fb", "#ff8fc0"; part(T, "horse", (0, 0, 0)); a = np.linspace(-.95, .95, 26)
    for z in (-.13, .13):
        put(tb(np.stack([np.sin(a) * .52, .54 - np.cos(a) * .52 + .02, 0 * a + z], 1), .022, 10), P)
        for x in (-.20, .22):
            put(tb([[x * 1.25, .06, z], [x * 1.1, .22, z * .9], [x * .85, .40, z * .62]], np.array([.026, .030, .045]), 12), W); put(sphere((x * 1.25, .075, z), .034, 12, 8, (1.2, .8, 1)), GOLD, "gold")
    for x in (-.30, .30):
        put(tb([[x, .10, -.13], [x, .10, .13]], .016, 8), GOLD, "gold")
    p, t = props.soft([sphere((0, .47, 0), .125, 22, 16, (1.75, .92, .88)), tb([[.15, .50, 0], [.25, .66, 0], [.29, .80, 0]], np.array([.105, .078, .065]), 16), sphere((.33, .82, 0), .068, 18, 12, (1.25, .95, .85)), sphere((.42, .765, 0), .048, 16, 10, (1.15, 1, .9))], .008, 5); put((p, t), W)
    for s in (1, -1):
        put(tb([[.285, .87, s * .035], [.275, .94, s * .045]], np.array([.020, .003]), 8), W); put(sphere((.365, .835, s * .052), .0145, 12, 9), "#2a1a2a"); put(sphere((.371, .840, s * .062), .0045, 7, 5), "#ffffff", "glow"); put(sphere((.40, .79, s * .040), .014, 10, 7, (1, .8, .5)), "#ffb0cc")
        put(tb([[.44, .775, s * .043], [.34, .77, s * .062], [.27, .82, s * .055], [.05, .60, s * .10]], .007, 6), P)
    for k in range(13):  # mane
        u = k / 12; q = np.array([.245 - .13 * u + .03, .895 - .38 * u, 0]); put(sphere(q + [-.045, 0, .018 * (-1) ** k], .042, 12, 8, (1, 1.1, .8)), ("#c79bff", "#ffb0d8")[k % 2], "soft")
    s = np.linspace(0, 1, 16)
    for k in range(4):
        put(tb(np.stack([-.20 - .16 * s - .02 * k, .52 + .07 * np.sin(s * 3) - .26 * s ** 1.6 + .015 * k, .028 * (k - 1.5) * (1 + s)], 1), .034 * np.sin(np.clip(s * .85 + .12, 0, 1) * np.pi), 9), ("#c79bff", "#ffb0d8")[k % 2], "soft")
    put(pillow((-.02, .575, 0), (.13, .035, .105), .6), "#a07ae8"); put(tb([[-.13, .60, -.06], [-.145, .645, 0], [-.13, .60, .06]], .020, 9), GOLD, "gold"); put(tb([[-.01, .58, .11], [0, .40, .135], [0, .34, .135]], .008, 6), GOLD, "gold"); put(ringy(.028, .32, .007, 20, 6), GOLD, "gold", at=(0, 0, .135))
    put(solid(star2d(.045), .010), GOLD, "gold", at=(.215, .60, .092)); put(solid(heart2d(.035), .008), P, at=(-.02, .50, .112))


def photobooth():
    T, TQ, P = "photobooth", "#27c4c9", "#ff5fa8"; part(T)
    put(box(.80, .06, .62, (0, .03, 0), .01), "#fff6fc")
    for m, c in ((box(.05, 1.62, .60, (-.375, .87, 0), .012), TQ), (box(.36, 1.62, .60, (.20, .87, 0), .015), TQ), (box(.80, 1.62, .05, (0, .87, -.285), .01), TQ), (box(.84, .30, .66, (0, 1.80, 0), .03), P)):
        put(m, c)
    put(box(.32, .20, .20, (-.16, .42, -.12), .02), "#ffc93c"); put(box(.40, 1.6, .02, (-.16, .86, -.25)), "#ffd9ee")
    from rooms import words
    q = words("SMILE!", .27); props.put(q, "#fff2c0", "glow", (0, 1.80, .345), True)
    for k in range(12):
        for y in (1.68, 1.92):
            put(sphere((-.37 + .74 * k / 11, y, .335), .013, 8, 6), "#fff0b8", "glow")
    put(box(.22, .30, .02, (.20, 1.22, .302), .004), "#2a2436"); put(sphere((.20, 1.28, .312), .045, 18, 10, (1, 1, .4)), "#5a6a90"); put(sphere((.187, 1.293, .328), .010, 8, 6), "#ffffff", "glow")
    for k in range(3):  # sample strips on the side
        put(box(.055, .055, .008, (.10 + .0, .92 - .068 * k, .304)), ("#ffe08a", "#ffb0d8", "#b8e8ff")[k]); put(sphere((.10, .925 - .068 * k, .310), .013, 9, 7, (1, 1.1, .4)), "#c98a62")
    put(box(.075, .025, .02, (.27, .86, .302), .002), "#2a2436")
    part(T, "flash", (.20, 1.12, .32)); put(box(.18, .07, .012, (.20, 1.12, .316), .003), "#ffffff", "glow")
    part(T, "strip", (.27, .86, .310)); put(box(.058, .24, .005, (.27, .98, .309)), "#ffffff")
    for k in range(4):
        put(box(.046, .046, .003, (.27, .895 + .057 * k, .3125)), ("#ff9ccb", "#ffe08a", "#a8ecf0", "#d0b0ff")[k]); put(sphere((.27, .893 + .057 * k, .3145), .012, 9, 7, (1, 1.1, .25)), ("#f6cfb4", "#6f4029", "#c98a62", "#f6cfb4")[k])
    part(T, "curtain", (-.35, 1.62, .27)); u, v = np.meshgrid(np.linspace(0, 1, 50), np.linspace(0, 1, 14), indexing="ij")
    P_ = np.stack([-.355 + .27 * u, 1.62 - 1.02 * v, .275 + .020 * np.sin(u * 38) * (.5 + .5 * v)], -1).reshape(-1, 3); g = grid_tris(50, 14); put((P_, g), "#8d5be0", "soft", face=(0, 0, 1)); put((P_ - [0, 0, .003], g), "#7a4ad0", "soft", face=(0, 0, -1)); part(T); put(tb([[-.36, 1.62, .275], [.02, 1.62, .275]], .010, 8), STEEL, "gold")


def fireworks():
    T = "fireworks"; part(T); put(box(.52, .30, .34, (0, .15, 0), .012), "#e8b080")
    for y in (.06, .15, .24):
        for z in (-.172, .172):
            put(box(.53, .075, .012, (0, y, z), .003), "#d8986a")
    put(solid(star2d(.09), .012), "#ffc93c", at=(0, .15, .185))
    for k, (x, c, c2) in enumerate(((-.16, "#ff5fa8", "#ffe45c"), (0, "#27c4c9", "#ff9ad0"), (.16, "#8d5be0", "#7ef0ff"))):
        part(T, f"rocket{k}", (x, .42, 0)); at = np.array([x, .28, 0]); h = .06 * (k == 1)
        put(lathe([(0, 0), (.045, 0), (.045, .26), (0, .26)], 24), c, at=at + [0, h, 0]); put(lathe([(.060, .255), (.032, .33), (0, .42)], 24), c2, at=at + [0, h, 0])
        for y in (.05, .13, .21):
            put(ringy(.046, y, .006, 24, 6), c2, at=at + [0, h, 0])
        for j in range(3):
            b = j * 2.094; put(tb([[np.sin(b) * .045, .10, np.cos(b) * .045], [np.sin(b) * .085, .02, np.cos(b) * .085], [np.sin(b) * .080, -.03, np.cos(b) * .080]], np.array([.006, .016, .004]), 6), c2, at=at + [0, h, 0])
        part(T, f"flame{k}", (x, .27 + h, 0)); put(lathe([(0, 0), (.026, -.02), (.034, -.06), (0, -.20)], 14), "#ffc04c", "glow", at=(x, .27 + h, 0))


def sewing():
    T, P, W = "sewing", "#ff8fc0", "#fff6fb"; part(T)
    put(box(.86, .045, .46, (0, .70, 0), .010), "#e8b080"); put(box(.30, .16, .40, (.24, .60, 0), .010), W); put(sphere((.24, .60, .21), .016, 10, 7), GOLD, "gold")
    for s in (1, -1):
        for z in (-.16, .16):
            put(tb([[s * .37, .68, z], [s * .39, 0, z * 1.15]], .020, 8), W)
    y = .722; put(pillow((0, y + .035, 0), (.29, .036, .105), .25), P); put(pillow((.20, y + .19, 0), (.062, .15, .068), .35), P); put(pillow((-.02, y + .335, 0), (.285, .060, .068), .3), P); put(pillow((-.235, y + .255, 0), (.050, .11, .060), .35), P)
    put(tb([[-.27, y + .335, .069], [.24, y + .335, .069]], .006, 6), GOLD, "gold"); put(solid(heart2d(.032), .006), W, at=(.0, y + .335, .070)); put(solid(star2d(.024), .006), GOLD, "gold", at=(.20, y + .20, .070)); put(box(.15, .006, .11, (-.235, y + .073, .01), .002), STEEL, "gold")
    put(lathe([(0, 0), (.028, 0), (.028, .008), (.018, .010), (.021, .035), (.018, .060), (.028, .062), (.028, .070), (0, .070)], 18), "#8fe0d8", at=(.08, y + .395, 0)); put(tb([[.08, y + .43, .02], [-.10, y + .415, .02], [-.235, y + .37, .062], [-.235, y + .09, .045]], .0022, 5), "#8fe0d8")
    part(T, "wheel", (.272, y + .315, 0)); a = np.linspace(0, 2 * np.pi, 34, endpoint=False); put(tb(np.stack([0 * a + .285, y + .315 + .070 * np.cos(a), .070 * np.sin(a)], 1), .014, 9, True), GOLD, "gold")
    for k in range(4):
        b = k * np.pi / 2; put(tb([[.285, y + .315, 0], [.285, y + .315 + .068 * np.cos(b), .068 * np.sin(b)]], .008, 6), GOLD, "gold")
    part(T, "needle", (-.235, y + .16, .03)); put(tb([[-.235, y + .19, .03], [-.235, y + .12, .03]], .010, 8), STEEL, "gold"); put(tb([[-.235, y + .13, .03], [-.235, y + .078, .03]], .0035, 6), STEEL, "gold"); put(box(.045, .008, .05, (-.235, y + .105, .035), .002), STEEL, "gold")
    part(T, "cloth", (-.2, y + .08, 0)); u, v = np.meshgrid(np.linspace(0, 1, 44), np.linspace(0, 1, 26), indexing="ij"); d = np.maximum(v - .55, 0)
    p = np.stack([-.40 + .34 * u + .01 * np.sin(v * 9), y + .082 + .004 * np.sin(u * 20 + v * 9) - np.maximum(d * .75 - .02, 0) * 1.1, -.15 + .56 * np.minimum(v, .55) + .012 * np.sin(u * 24) * (d > .02) + np.minimum(d, .05)], -1).reshape(-1, 3); k = (np.sin(u * 22) * np.sin(v * 26) > .35).ravel()[:, None]; c = np.where(k, props.rgb("#fff0f8"), props.rgb("#8d6be0"))
    g = grid_tris(44, 26); put((p, g), c, "soft", face=(0, 1, .5)); put((p - [0, .002, .002], g), c, "soft", face=(0, -1, -.5))


def jukebox():
    T = "jukebox"; part(T); a = np.linspace(0, np.pi, 26)
    def arch(w, h, r=1.0):
        return np.r_[[[w, 0]], np.c_[np.cos(a) * w, h + np.sin(a) * w * r], [[-w, 0]]]
    from rooms import slab
    put(slab(arch(.36, .82), .40), "#7a3fd0", at=(0, .06, 0)); put(box(.78, .07, .46, (0, .035, 0), .012), "#2a2436"); put(slab(arch(.285, .80), .02), "#ffe6b0", "glow", at=(0, .08, .205)); put(slab(arch(.24, .28, .0), .03), "#2a2436", at=(0, .12, .215))
    for k in range(8):
        put(tb([[-.20 + .057 * k, .14, .238], [-.20 + .057 * k, .38, .238]], .011, 7), GOLD, "gold")
    put(solid(heart2d(.075), .012), "#ff4f8a", at=(0, .26, .245)); put(box(.50, .13, .06, (0, .50, .225), .012), "#ff8fc4")
    for k in range(8):
        put(pillow((-.19 + .054 * k, .50, .262), (.020, .022, .010), .4), ("#ffe45c", "#7ef0ff", "#ffffff", "#ff7ad0")[k % 4])
    for j, (r, c) in enumerate(((.345, "#ff6fc0"), (.305, "#ffd04c"))):
        o = np.concatenate([[[r, y] for y in np.linspace(.08, .84, 8)], np.c_[np.cos(a) * r, .86 + np.sin(a) * r], [[-r, y] for y in np.linspace(.84, .08, 8)]]); put(tb(np.c_[o, 0 * o[:, 0] + .215], .017, 9), c, "glow")
    o = np.r_[np.c_[np.cos(a) * .325, .86 + np.sin(a) * .325]]; put(tb(np.c_[o, 0 * o[:, 0] + .225], .008, 7), GOLD, "gold")
    bulbs = np.concatenate([[[.325, y] for y in (.18, .40, .62)], np.c_[np.cos(np.linspace(.0, np.pi, 6)) * .325, .86 + np.sin(np.linspace(0, np.pi, 6)) * .325], [[-.325, y] for y in (.62, .40, .18)]])
    for k, (x, y) in enumerate(bulbs):
        part(T, f"bulb{k}", (x, y, .235)); put(sphere((x, y, .235), .021, 12, 8), ("#7ef0ff", "#ffffff", "#a8ff9a")[k % 3], "glow")
    part(T, "record", (0, .86, .235)); d = lambda r, z: (np.r_[[[0, .86, z]], np.stack([np.cos(b) * r, .86 + np.sin(b) * r, 0 * b + z], 1)], np.stack([0 * k_, k_ + 1, (k_ + 1) % 40 + 1], 1)); b = np.linspace(0, 2 * np.pi, 40, endpoint=False); k_ = np.arange(40)
    put(d(.190, .230), "#1e1a28", face=(0, 0, 1)); put(d(.075, .233), "#ff5fa8", face=(0, 0, 1)); put(solid(star2d(.040), .003), "#ffe45c", at=(0, .86, .235))
    for r in (.10, .13, .16):
        put(tb(np.stack([np.cos(b) * r, .86 + np.sin(b) * r, 0 * b + .231], 1), .0016, 4, True), "#6a6484")
    part(T); put(tb([[.21, 1.0, .235], [.19, .93, .250], [.135, .885, .250]], .008, 7), STEEL, "gold"); put(sphere((0, 1.24, .05), .05, 14, 10), GOLD, "gold")


ROOMS = {"garden": bluebird, "forest": toadstools, "theatre": swan, "tower": rocking_horse, "mall": photobooth, "rooftop": fireworks, "studio": sewing, "arcade": jukebox}

if __name__ == "__main__":
    for w in sys.argv[1:] or ROOMS:
        props.THINGS.clear(); ROOMS[w](); props.export(w)
