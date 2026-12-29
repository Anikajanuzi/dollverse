"""Pets and toys for Glamour World's four rooms, built like the ones in props.py.
  python3 pipeline/glamour_props.py [bedroom closet terrace premiere]"""
import sys

import numpy as np

import props
from shapes import rbox
from shapes import grid_tris, sphere
from props import fan, limb, part, pet_eyes, put, ringy, soft, solid, tb, tint
from sets import box, heart2d, inside_out, lathe, star2d

PK, HOT, W, PALE, GOLD = "#ffa6cb", "#ff4f9e", "#fffafc", "#ffd9e8", "#e8b64c"
circle = lambda r, n=28: np.c_[r * np.cos(np.linspace(0, 2 * np.pi, n, endpoint=False)), r * np.sin(np.linspace(0, 2 * np.pi, n, endpoint=False))]
turn = lambda m: (np.asarray(m[0])[:, [0, 2, 1]], np.asarray(m[1])[:, ::-1])  # a lathe lying along z
pill = lambda c, h, e=.4: inside_out(rbox(np.array(c, float), h, exp=e))


def pom(at, r, col, seed=0, n=26):
    """A clipped puff of curls."""
    g = np.random.default_rng(seed); out = [sphere(at, r * .86, 16, 12)]
    for i in range(n):
        y = 1 - 2 * (i + .5) / n; q = np.sqrt(1 - y * y); a = i * 2.39996
        out.append(sphere(np.array(at) + np.array([np.cos(a) * q, y, np.sin(a) * q]) * r * .80, r * g.uniform(.24, .31), 9, 7))
    p, t = soft(out, max(.0055, r * .085), 2); put((p, t), col, "soft")


def poodle():
    T, FUR, PF = "poodle", "#f6e8ec", "#ff9fc6"
    part(T); body = [sphere((0, .150, -.030), .066, 18, 12, (1, 1, 1.35)), sphere((0, .185, .030), .055, 16, 11), limb((0, .19, .035), (0, .27, .045), .034, .028)]
    for s in (1, -1):
        body += [limb((s * .036, .15, .040), (s * .038, .03, .052), .020, .015), limb((s * .040, .14, -.080), (s * .044, .03, -.088), .024, .015), sphere((s * .038, .012, .062), .019, 12, 8, (1, .7, 1.35)), sphere((s * .044, .012, -.078), .019, 12, 8, (1, .7, 1.35))]
    put(soft(body), FUR, "soft"); pom((0, .195, .018), .080, PF, 1, 34)
    for s in (1, -1):
        pom((s * .038, .058, .052), .031, PF, 2, 16); pom((s * .044, .058, -.088), .033, PF, 3, 16); pom((s * .040, .155, -.086), .038, PF, 4, 16)
    put(ringy(.036, 0, .0075, 32), HOT, at=(0, .262, .044)); put(solid(heart2d(.016), .005), GOLD, "gold", at=(0, .243, .086))
    part(T, "tail", (0, .175, -.105)); put(limb((0, .175, -.105), (0, .255, -.140), .010, .007), FUR, "soft"); pom((0, .275, -.147), .032, PF, 5, 16)
    part(T, "head", (0, .285, .048)); h = np.array([0, .335, .056])
    put(soft([sphere(h, .056, 20, 14, (1, 1, 1)), limb(h + [0, -.014, .035], h + [0, -.022, .092], .031, .021), sphere(h + [0, -.022, .094], .022, 12, 9)], .0055, 4), FUR, "soft"); put(sphere(h + [0, -.010, .116], .0100, 14, 9, (1.25, .9, .8)), "#2a1a1c")
    for s in (1, -1):
        a = np.linspace(0, np.pi, 8); put(tb(np.stack([s * .010 - .010 * np.cos(a), -.033 - .006 * np.sin(a), .110 - .004 * np.sin(a)], 1) + h, .0016, 6), "#a8506a")
    pom(h + [0, .062, -.006], .052, PF, 6, 26); pet_eyes(T, .026, .347, .104, .0140, "#6a4a9c")
    for k in (1, -1):
        put(sphere(h + [k * .020, .070, .050], .013, 12, 8, (1.4, 1, .7)), HOT)
    put(sphere(h + [0, .070, .053], .008, 10, 7), GOLD, "gold")
    for s, nm in ((1, "earL"), (-1, "earR")):
        r0 = h + [s * .046, .022, -.002]; part(T, nm, tuple(r0)); pom(r0 + [s * .018, -.030, .004], .030, PF, 7, 16); pom(r0 + [s * .022, -.066, .006], .027, PF, 8, 14)


def cat():
    T, FUR, PF = "fluffycat", "#efe2de", "#f7b6c6"
    part(T); g = np.random.default_rng(4); body = [sphere((0, .095, -.02), .100, 22, 15, (1.05, .95, 1.1)), sphere((0, .150, .030), .072, 18, 12)]
    for s in (1, -1):
        body += [sphere((s * .036, .020, .092), .026, 14, 9, (1, .8, 1.3)), sphere((s * .088, .040, -.01), .050, 14, 10)]
    for i in range(16):  # chest ruff
        a = g.uniform(-1.3, 1.3); body.append(sphere((np.sin(a) * .066, .165 + g.uniform(-.03, .02), .045 + np.cos(a) * .040), g.uniform(.018, .026), 8, 6, (.8, 1.5, .8)))
    p, t = soft(body); put((p, t), tint(p, FUR, ((0, .17, .09), (.05, .05, .05), PF)), "soft")
    put(tb([[-.050, .205, .040], [-.03, .193, .082], [0, .188, .094], [.03, .193, .082], [.050, .205, .040]], .0060, 7), GOLD, "gold"); put(solid(heart2d(.017), .006), HOT, at=(0, .172, .105))
    part(T, "tail", (0, .05, -.105)); s = np.linspace(0, 1, 18); c = np.stack([.15 * np.sin(s * 2.4), .05 + .20 * s, -.105 - .07 * np.sin(s * 2.4)], 1); q = soft([tb(c, .030 + .020 * np.sin(s * np.pi) ** .7, 14), sphere(c[0], .028, 12, 8), sphere(c[-1], .031, 12, 8)], .008, 3); put(q, tint(q[0], FUR, (c[-1], (.06, .06, .06), PF)), "soft")
    part(T, "head", (0, .205, .030)); h = np.array([0, .268, .040]); blobs = [sphere(h, .080, 22, 15, (1.15, .95, .95))]
    for s_ in (1, -1):
        blobs += [sphere(h + [s_ * .058, -.030, .010], .048, 14, 10, (1.1, .9, 1)), sphere(h + [s_ * .018, -.032, .066], .026, 12, 9)]
        k = np.linspace(0, 1, 8); blobs.append(tb(h + np.array([s_ * .055, .050, -.006]) * (1 - k)[:, None] + np.array([s_ * .082, .108, -.004]) * k[:, None], .032 * (1 - k) ** .7 + .005, 14, flat=.6))
    p, t = soft(blobs, .0062, 4); put((p, t), tint(p, FUR, (h + [.082, .105, 0], (.03, .04, .04), PF), (h + [-.082, .105, 0], (.03, .04, .04), PF), (h + [0, -.020, .085], (.03, .025, .03), PF)), "soft")
    put(sphere(h + [0, -.016, .090], .0082, 12, 8, (1.4, .85, .8)), "#ff6f98")
    for s_ in (1, -1):
        for dy in (0, -.010):
            put(tb([h + [s_ * .036, -.026 + dy, .084], h + [s_ * .080, -.022 + dy * 1.8, .074], h + [s_ * .118, -.028 + dy * 2.6, .054]], np.array([.0014, .0011, .0004]), 5), "#ffffff")
    c = h + [0, .078, .012]; a = np.linspace(-1.2, 1.2, 24); put(tb(np.stack([np.sin(a) * .046, .004 * np.cos(a), np.cos(a) * .030], 1) + c, .0036, 7), "#e8e4f0", "mirror")
    for k in (-2, -1, 0, 1, 2):
        q = c + [np.sin(k * .42) * .046, 0, np.cos(k * .42) * .030]; hh = .030 - .006 * abs(k); put(tb([q, q + [0, hh, 0]], np.array([.0036, .0012]), 6), "#e8e4f0", "mirror"); put(sphere(q + [0, hh, 0], .0048, 8, 6), HOT if k % 2 == 0 else "#ffffff")
    pet_eyes(T, .036, .278, .108, .0185, "#4fc0a0")


def flamingo():
    T, F, F2 = "flamingo", "#ff8ab4", "#ff5f98"
    part(T); put(limb((.016, .33, 0), (.020, .02, .010), .0075, .0065), "#ff9a90"); put(limb((-.016, .33, 0), (-.026, .20, .055), .0075, .0068), "#ff9a90"); put(limb((-.026, .20, .055), (-.012, .235, -.030), .0068, .0060), "#ff9a90"); put(sphere((.020, .190, .005), .011, 10, 8), "#ff7f7a")
    for a in (-.5, 0, .5):
        put(limb((.020, .010, .012), (.020 + .04 * np.sin(a), .004, .012 + .045 * np.cos(a)), .006, .003), "#ff9a90")
    p, t = soft([sphere((0, .405, -.020), .090, 22, 15, (.82, .80, 1.35)), sphere((0, .435, .060), .055, 16, 11), sphere((0, .420, -.130), .038, 14, 10, (.8, .7, 1.5))]); put((p, t), tint(p, F, ((0, .42, -.16), (.06, .05, .06), F2)), "soft")
    for s in (1, -1):
        for j in range(4):
            put(sphere((s * (.068 - .004 * j), .425 - .017 * j, -.030 - .028 * j), .042, 14, 9, (.28, .62, 1.25)), [F2, F, F2, "#ffb0cc"][j], "soft")
    part(T, "tail", (0, .42, -.15)); 
    for a in (-.35, 0, .35):
        put(sphere((np.sin(a) * .04, .430, -.150 - .035 * np.cos(a)), .030, 12, 8, (.42, .4, 1.3)), F2, "soft")
    part(T, "head", (0, .445, .085)); s = np.linspace(0, 1, 30); from_ = np.array([0, .435, .080])
    from scipy.interpolate import CubicSpline
    c = CubicSpline(np.linspace(0, 1, 6), np.array([from_, [0, .490, .150], [0, .575, .150], [0, .640, .085], [0, .705, .078], [0, .730, .120]]))(s)
    put(soft([tb(c, .025 - .007 * s, 14), sphere(c[-1], .036, 16, 11, (.9, .95, 1.1)), sphere(from_, .028, 12, 8)], .006, 3), F, "soft")
    k = np.linspace(0, 1, 12); b = c[-1] + np.stack([0 * k, .002 - .040 * k ** 1.8, .030 + .050 * np.sin(k * 1.7)], 1); q = tb(b, .017 * (1 - .75 * k), 12); put(q, np.where((np.repeat(k, 12) > .55)[:, None], props.rgb("#3a2030"), props.rgb("#fff0e6"))); y, z = c[-1][1], c[-1][2]
    pet_eyes(T, .025, y + .010, z + .018, .0115, "#ffd050")
    put(tb([[0, y + .030, z - .010], [0, y + .058, z - .030], [0, y + .060, z - .050]], np.array([.007, .005, .001]), 7), F2, "soft")


def stand(r=.16, h=.44, col=W):
    put(lathe([(0, 0), (r, 0), (r, .02), (.05, .045), (.030, .10), (.026, h * .55), (.040, h * .62), (.030, h * .7), (.045, h - .05), (r * .95, h - .025), (r * 1.05, h - .012), (r * 1.05, h), (0, h)], 40), col); put(ringy(r * 1.06, h - .008, .007), GOLD, "gold"); put(ringy(r * 1.01, .010, .007), GOLD, "gold")


def telephone():
    T, y = "telephone", .46; part(T); stand(.17, y)
    put(pill((0, y + .055, 0), (.115, .055, .085)), HOT); put(pill((0, y + .115, -.012), (.070, .030, .045)), HOT)
    for s in (1, -1):
        put(limb((s * .058, y + .13, -.012), (s * .070, y + .160, -.012), .012, .010), GOLD, "gold")
    part(T, "dial", (0, y + .068, .083)); put((lambda q: (q[0] + [0, y + .068, .084], q[1]))(turn(lathe([(.054, 0), (.052, .012), (0, .012)], 32))), W); put(sphere((0, y + .068, .098), .016, 14, 8, (1, 1, .4)), GOLD, "gold")
    for k in range(10):
        a = .6 + k * .53; put(sphere((np.sin(a) * .037, y + .068 + np.cos(a) * .037, .0975), .0075, 9, 6, (1, 1, .3)), HOT)
    part(T, "receiver", (0, y + .175, -.012)); k = np.linspace(-1, 1, 20); put(tb(np.stack([k * .105, y + .190 - .022 * k ** 2, 0 * k - .012], 1), .014 + .004 * np.abs(k), 12), W)
    for s in (1, -1):
        put(sphere((s * .108, y + .155, -.012), .031, 16, 10, (1, .72, 1)), W); put(ringy(.026, 0, .005, 24), GOLD, "gold", at=(s * .108, y + .142, -.012))
    part(T); s = np.linspace(0, 1, 120); put(tb(np.stack([-.115 - .05 * np.sin(s * np.pi) + .010 * np.cos(s * 70), y + .03 + .110 * s + .010 * np.sin(s * 70), -.03 + 0 * s], 1), .0035, 5), W)


def jewelbox():
    T = "jewelbox"; part(T); put(pill((0, .055, 0), (.135, .055, .095), .25), PK); put(ringy(0.001, 0, .001, 8, 4), GOLD, "gold")
    for s in (1, -1):
        for z in (.075, -.075):
            put(sphere((s * .11, .012, z), .016, 12, 8), GOLD, "gold")
    put(solid(heart2d(.030), .008), GOLD, "gold", at=(0, .062, .094)); put(pill((0, .106, 0), (.122, .010, .082), .25), "#a82a6c", "soft")
    g = np.random.default_rng(5)
    for k in range(46):
        put(sphere((g.uniform(-.10, .10), .118 + g.uniform(0, .014), g.uniform(-.065, .065)), g.uniform(.007, .012), 9, 7), [W, "#ff6aa8", "#8fe0ff", "#ffe08a", W][k % 5], "mirror" if k % 5 in (1, 2) else "shiny")
    a = np.linspace(0, 1, 26)
    for q in a:
        put(sphere((.06 + .08 * q, .128 - .115 * max(q - .45, 0) / .55, .085 + .040 * q), .0062, 8, 6), "#fff6f2")
    part(T, "lid", (0, .112, -.092)); put(pill((0, .145, 0), (.137, .036, .097), .28), HOT); put(sphere((0, .184, 0), .013, 12, 8), GOLD, "gold")
    for x in (-.075, 0, .075):
        put(solid(heart2d(.016), .004), W, at=(x, .148, .095))
    part(T, "ring", (0, .135, 0)); a = np.linspace(0, 2 * np.pi, 30, endpoint=False); put(tb(np.stack([np.cos(a) * .026, .150 + np.sin(a) * .026, 0 * a], 1), .0045, 8, True), GOLD, "gold"); p, t = lathe([(0, -.022), (.020, 0), (.012, .012), (0, .012)], 8); put((p + [0, .198, 0], t), "#ff9ad0", "mirror", flat=True)


def mobile():
    T = "heartmobile"; part(T); put(tb([[0, .06, 0], [0, 2.2, 0]], .004, 4), W); put(sphere((0, .06, 0), .016, 12, 8), GOLD, "gold")
    part(T, "spin", (0, 0, 0)); put(ringy(.17, .02, .007), GOLD, "gold")
    for k in range(6):
        a = k * np.pi / 3; e = np.array([np.sin(a) * .17, .02, np.cos(a) * .17]); L = .16 + .10 * (k % 3); put(tb([[0, .06, 0], e], .003, 4), GOLD, "gold"); put(tb([e, e - [0, L, 0]], .0022, 4), W)
        o = [heart2d(.050), star2d(.052), heart2d(.038)][k % 3]
        for s in (1, -1):
            p, t = solid(o, .014); q = p * [1, 1, s]; c, d = np.cos(a), np.sin(a); put((np.stack([q[:, 0] * c + q[:, 2] * d, q[:, 1], -q[:, 0] * d + q[:, 2] * c], 1) + e - [0, L + .045, 0], t if s > 0 else t[:, ::-1]), [HOT, "#ffe08a", W, "#ff9ccb", "#a8e6ff", HOT][k])


def gramophone():
    T, y = "recordplayer", .50; part(T); stand(.18, y, PALE); put(pill((0, y + .045, 0), (.19, .045, .15), .2), HOT); put(pill((0, y + .046, 0), (.195, .010, .155), .2), GOLD, "gold")
    part(T, "disc", (-.03, y + .095, 0)); put(lathe([(0, y + .094), (.115, y + .094), (.118, y + .100), (0, y + .101)], 40), "#ff86bc")
    for r in (.055, .072, .089, .104):
        put(ringy(r, y + .1015, .0011, 48, 4), "#c22a74", at=(0, 0, 0))
    put(lathe([(0, y + .101), (.036, y + .102), (0, y + .103)], 24), W); put(sphere((.018, y + .103, 0), .006, 8, 6), HOT); put(limb((0, y + .10, 0), (0, y + .118, 0), .005, .004), GOLD, "gold")
    part(T, "arm", (.135, y + .10, -.09)); put(limb((.135, y + .09, -.09), (.135, y + .130, -.09), .012, .010), GOLD, "gold"); put(tb([[.135, y + .128, -.09], [.120, y + .130, .0], [.055, y + .112, .045]], .005, 8), GOLD, "gold"); put(box(.018, .012, .024, (.052, y + .110, .048), .003), W)
    part(T); s = np.linspace(0, 1, 24); c = np.stack([.12 - .10 * s, y + .10 + .36 * s, -.12 + .10 * s ** 2], 1); put(tb(c, .012 + .010 * s, 12), GOLD, "gold")
    n, m = 40, 14; a = np.linspace(0, 2 * np.pi, n, endpoint=False); v = np.linspace(0, 1, m); r = .024 + .155 * v ** 2.2; d = np.array([-.10, .30, .95]); d /= np.linalg.norm(d); x = np.cross([0, 1, 0], d); x /= np.linalg.norm(x); w = np.cross(d, x)
    P = c[-1] + d * (v * .20)[None, :, None] + (np.cos(a)[:, None, None] * x + np.sin(a)[:, None, None] * w) * (r * (1 + .07 * v ** 2 * np.cos(a * 8)[:, None]))[:, :, None]; P = P.reshape(-1, 3); t = grid_tris(n, m, True)
    put((np.r_[P, P - d * .002], np.r_[t, t[:, ::-1] + len(P)]), PK); e = P.reshape(n, m, 3)[:, -1]; put(tb(e, .007, 7, True), GOLD, "gold")


def cloche():
    T, y = "slipper", .48; part(T); stand(.19, y); put(lathe([(0, y), (.165, y), (.165, y + .03), (.15, y + .04), (0, y + .04)], 40), HOT); put(sphere((0, y + .435, 0), .018, 12, 8), GOLD, "gold")
    part(T, "glass"); put(lathe([(.150, y + .04), (.150, y + .25), (.135, y + .33), (.09, y + .395), (.03, y + .42), (0, y + .422)], 44), W, "glass"); put(ringy(.151, y + .045, .006), GOLD, "gold")
    part(T, "shoe", (0, y + .06, 0)); k = np.linspace(0, 1, 26); s_ = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
    z, h = -.075 + .185 * k, .085 * (1 - s_(0, .62, k)); put(tb(np.stack([0 * k, y + .075 + h, z], 1), .024 + .010 * np.sin(k * np.pi), 12, flat=.28), "#ff86bc", "mirror"); put(pill((0, y + .097, .085), (.032, .022, .036), .8), "#ff5fa8", "mirror"); put(pill((0, y + .185, -.066), (.026, .030, .022), .8), "#ff5fa8", "mirror"); put(tb([[0, y + .160, -.078], [0, y + .068, -.086]], np.array([.012, .005]), 8), GOLD, "gold")
    for s in (1, -1):
        put(sphere((s * .015, y + .122, .098), .014, 12, 8, (1.2, .8, .6)), W)
    put(sphere((0, y + .122, .100), .007, 10, 7), GOLD, "gold")


def atomiser():
    T = "atomiser"; part(T); p, t = solid(heart2d(.105), .040); put((p + [0, .115, 0], t), "#ff86bc"); put((p * [1, 1, -1] + [0, .115, 0], t[:, ::-1]), "#ff86bc"); put(lathe([(0, 0), (.055, 0), (.050, .012), (.02, .025), (0, .025)], 24), GOLD, "gold"); put(lathe([(.020, .185), (.022, .215), (.032, .22), (.032, .245), (0, .25)], 22), GOLD, "gold"); put(limb((0, .235, 0), (0, .235, .045), .007, .006), GOLD, "gold")
    s = np.linspace(0, 1, 20); put(tb(np.stack([.03 + .11 * s, .235 - .02 * np.sin(s * np.pi) - .06 * s ** 2, 0 * s], 1), .005, 7), HOT); part(T, "bulb", (.155, .165, 0)); put(sphere((.158, .160, 0), .032, 18, 12, (1, 1.15, 1)), HOT, "soft")
    for k in range(7):
        put(limb((.158 + .006 * np.sin(k), .125, .006 * np.cos(k)), (.158 + .018 * np.sin(k), .075, .018 * np.cos(k)), .0035, .002), "#ffe08a", "soft")


def beachball():
    T = "bigball"; part(T, "ball", (0, .20, 0)); n, m = 48, 25; a, b = np.meshgrid(np.linspace(0, 2 * np.pi, n, endpoint=False), np.linspace(-np.pi / 2, np.pi / 2, m), indexing="ij")
    p = np.stack([np.cos(b) * np.sin(a), np.sin(b), np.cos(b) * np.cos(a)], -1).reshape(-1, 3) * .20 + [0, .20, 0]; pal = np.array([props.rgb(c) for c in (HOT, W, "#ffd36b", W, "#5fd0e0", W)]); put((p, inside_out((p, grid_tris(n, m, True)))[1] if np.cross(p[grid_tris(n, m, True)[60, 1]] - p[grid_tris(n, m, True)[60, 0]], p[grid_tris(n, m, True)[60, 2]] - p[grid_tris(n, m, True)[60, 0]]) @ (p[grid_tris(n, m, True)[60, 0]] - [0, .2, 0]) < 0 else grid_tris(n, m, True)), pal[(np.repeat(np.arange(n), m) // 8) % 6])
    for y in (.0, .40):
        put(sphere((0, y, 0), .022, 14, 8, (1, .25, 1)), HOT)


def bubblecart():
    T = "bubblecart"; part(T); put(pill((0, .34, 0), (.22, .15, .15), .25), "#8fe0e0"); put(pill((0, .20, 0), (.225, .012, .155), .25), GOLD, "gold"); put(pill((0, .485, 0), (.225, .014, .155), .25), GOLD, "gold")
    for x in (-.11, .11):
        put(solid(heart2d(.040), .006), W, at=(x, .34, .150))
    put(lathe([(.10, .49), (.12, .50), (.135, .56), (.13, .57), (.11, .52), (0, .515)], 32), HOT)
    for s in (1, -1):
        put(limb((s * .20, .48, -.12), (s * .20, .98, -.12), .010, .010), W); put(limb((s * .15, .18, -.05), (s * .15, .04, -.10), .012, .010), W)
    for k in range(10):
        x = -.27 + .06 * k; o = np.array([[x, .95, .17], [x + .054, .95, .17], [x + .054, 1.08, -.05], [x, 1.08, -.05], [x, .95, -.27], [x + .054, .95, -.27]]); t = np.array([[0, 1, 2], [0, 2, 3], [3, 2, 5], [3, 5, 4]]); put((np.r_[o, o - [0, .002, 0]], np.r_[t, t[:, ::-1] + 6]), HOT if k % 2 else W); put(sphere((x + .027, .945, .17), .027, 10, 7, (1, 1, .2)), HOT if k % 2 else W)
    put(limb((-.20, .98, -.12), (.20, .98, -.12), .009, .009), W)
    for s, nm in ((1, "wheelR"), (-1, "wheelL")):
        c = np.array([s * .245, .13, .03]); part(T, nm, tuple(c)); a = np.linspace(0, 2 * np.pi, 36, endpoint=False); put(tb(np.stack([0 * a, np.cos(a) * .13, np.sin(a) * .13], 1) + c, .014, 8, True), HOT)
        for k in range(4):
            q = k * np.pi / 4; put(tb([c + [0, np.cos(q) * .125, np.sin(q) * .125], c - [0, np.cos(q) * .125, np.sin(q) * .125]], .005, 6), GOLD, "gold")
        put(sphere(c, .022, 12, 8), GOLD, "gold")
    for k in range(9):
        part(T, f"bubble{k}", (0, .56, 0)); put(sphere((0, .56, 0), .030 + .010 * (k % 4), 20, 14), ["#ffd0ea", "#d0f4ff", "#fff4d0"][k % 3], "glass")


def pinata():
    T = "starpinata"; part(T); put(tb([[0, .28, 0], [0, 2.2, 0]], .004, 4), W); part(T, "swing", (0, .45, 0)); put(tb([[0, .15, 0], [0, .45, 0]], .004, 4), W); PAL = [HOT, "#ffe08a", "#5fd0e0", "#ff9a7a", W]
    for s in (1, -1):
        for j, r in enumerate((.185, .150, .115, .080, .045)):
            p, t = solid(star2d(r, .5), .022); put((p * [1, 1, s] + [0, 0, s * .018 * (j + .4)], t if s > 0 else t[:, ::-1]), PAL[j], "soft")
    for k in range(5):
        a = k * 2 * np.pi / 5; e = np.array([np.sin(a) * .185, np.cos(a) * .185, 0])
        for q in range(7):
            b = q * .9; put(limb(e, e * 1.30 + [.022 * np.cos(b), -.040 + .01 * np.sin(b), .022 * np.sin(b)], .004, .0025, 5), PAL[(k + q) % 5], "soft")


def filmcamera():
    T, y = "filmcamera", .80; part(T)
    for a in (.0, 2.1, 4.2):
        put(limb((0, y, 0), (np.sin(a) * .25, 0, np.cos(a) * .25), .016, .011), W); put(sphere((np.sin(a) * .25, .012, np.cos(a) * .25), .016, 10, 7), GOLD, "gold")
    put(lathe([(0, y - .05), (.05, y - .05), (.06, y), (0, y)], 24), GOLD, "gold"); put(pill((0, y + .115, 0), (.085, .11, .16), .2), HOT); put(pill((0, y + .115, -.17), (.030, .030, .030), .6), "#3a2030")
    for zz, r in ((.17, .045), (.21, .050), (.25, .060)):
        q = turn(lathe([(0, .03), (r, .03), (r, 0), (0, 0)], 26)); put((q[0] + [0, y + .115, zz - .015], q[1]), "#3a2030" if zz != .21 else GOLD, "shiny" if zz != .21 else "gold")
    put(sphere((0, y + .115, .265), .046, 18, 10, (1, 1, .35)), "#a8d8ff", "mirror"); put(sphere((.055, y + .19, .160), .010, 10, 7), "#ff3030", "glow")
    for nm, z, yy, r in (("reelA", .085, y + .315, .105), ("reelB", -.10, y + .325, .115)):
        c = np.array([0, yy, z]); part(T, nm, tuple(c)); a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
        for s in (1, -1):
            put(tb(np.stack([0 * a + s * .026, np.cos(a) * r, np.sin(a) * r], 1) + c, .007, 7, True), W); put(tb(np.stack([0 * a + s * .026, np.cos(a) * r * .32, np.sin(a) * r * .32], 1) + c, .007, 7, True), GOLD, "gold")
            for k in range(5):
                b = k * 2 * np.pi / 5; put(tb([c + [s * .026, np.cos(b) * r * .32, np.sin(b) * r * .32], c + [s * .026, np.cos(b) * r, np.sin(b) * r]], .009, 6), W)
        put(tb(np.stack([0 * a, np.cos(a) * r * .80, np.sin(a) * r * .80], 1) + c, .022, 8, True), "#4a2f4a")
    part(T, "crank", (.09, y + .10, -.05)); put(limb((.085, y + .10, -.05), (.125, y + .10, -.05), .008, .008), GOLD, "gold"); put(limb((.125, y + .10, -.05), (.125, y + .16, -.05), .007, .007), GOLD, "gold"); put(limb((.125, y + .16, -.05), (.165, y + .16, -.05), .012, .012), W)


def popcorn():
    T = "popcorn"; part(T); put(pill((0, .22, 0), (.17, .16, .15), .18), HOT); put(pill((0, .05, 0), (.18, .02, .16), .2), GOLD, "gold"); put(pill((0, .385, 0), (.18, .015, .16), .2), GOLD, "gold")
    for k in range(5):
        put(box(.030, .28, .004, (-.13 + .065 * k, .22, .150)), W)
    put(solid(star2d(.055), .010), "#ffe08a", at=(0, .22, .152))
    for sx in (1, -1):
        for z in (.135, -.135):
            put(limb((sx * .155, .39, z), (sx * .155, .78, z), .010, .010), GOLD, "gold")
        a = np.linspace(0, 2 * np.pi, 30, endpoint=False); put(tb(np.stack([0 * a + sx * .185, .06 + .06 * np.cos(a), .06 * np.sin(a)], 1), .014, 8, True), "#3a2030")
    put(pill((0, .80, 0), (.18, .025, .16), .2), HOT); put(lathe([(.15, .82), (.12, .88), (.04, .92), (0, .925)], 30), W); put(sphere((0, .94, 0), .020, 12, 8), GOLD, "gold"); g = np.random.default_rng(6)

    def corn(c, s=1.):
        for q in range(4):
            put(sphere(np.array(c) + g.uniform(-.011, .011, 3) * s, .0125 * s, 8, 6), ["#fff8e6", "#fff2cc", "#ffffff", "#ffeaa8"][q], "soft")
    for k in range(120):
        x, z = g.uniform(-.13, .13), g.uniform(-.11, .115); corn((x, .41 + g.uniform(0, .10) * (1 - (x / .16) ** 2) + .03 * (1 - (z / .15) ** 2), z))
    put(limb((0, .78, 0), (0, .69, 0), .006, .006), GOLD, "gold"); put(lathe([(0, .60), (.05, .61), (.055, .68), (.045, .69), (0, .69)], 26), "#e8e4f0", "mirror"); put(sphere((0, .775, .0), .030, 14, 8, (1, .4, 1)), "#fff0cc", "glow")
    part(T, "glass"); [put(box(sx, .37, sz, (x, .585, z)), W, "glass") for sx, sz, x, z in ((.30, .003, 0, .14), (.003, .26, .16, 0), (.003, .26, -.16, 0))]
    for k in range(10):
        part(T, f"corn{k}", (0, .52, 0)); corn((0, .52, 0), 1.25)


def starlight():
    T = "starlight"; part(T); put(tb([[0, .20, 0], [0, 2.2, 0]], .006, 4), GOLD, "gold"); part(T, "star"); 
    for s in (1, -1):
        p, t = solid(star2d(.19, .46), .07); put((p * [1, 1, s], t if s > 0 else t[:, ::-1]), "#ffd9a0", "glow")
    o = star2d(.195, .46); put(tb(np.c_[o[:, :2], 0 * o[:, 0]], .008, 7, True), GOLD, "gold")
    for k in range(5):
        a = k * 2 * np.pi / 5; e = np.array([np.sin(a) * .20, np.cos(a) * .20, 0]); put(sphere(e, .016, 12, 8), GOLD, "gold")


ROOMS = {"bedroom": (poodle, telephone, jewelbox, mobile, atomiser), "closet": (cat, gramophone, cloche), "terrace": (flamingo, bubblecart, beachball, pinata), "premiere": (filmcamera, popcorn, starlight)}
if __name__ == "__main__":
    for w in sys.argv[1:] or ROOMS:
        props.THINGS.clear()
        for f in ROOMS[w]:
            f()
        props.export(f"glamour-{w}")
