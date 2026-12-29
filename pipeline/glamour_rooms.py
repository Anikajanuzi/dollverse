"""Glamour World's four rooms, baked with sets.py.
  python3 pipeline/glamour_rooms.py bedroom|closet|terrace|premiere [samples]
Everything here is modelled from scratch; there are no brand names, logos or copied designs."""
import sys

import numpy as np

import sets
from shapes import rbox
from shapes import grid_tris, smooth, sphere, tube
from sets import arch_wall, drape, heart2d, inside_out, lathe, put, rose, star2d, swag, tb, tint

F = -.14
W, IV, PALE, PK, HOT, DEEP, GOLD, MINT, SKY = "#fffafc", "#fff0f4", "#ffd9e8", "#ffa6cb", "#ff4f9e", "#d42a78", "#e8b64c", "#a8e6d4", "#a9dcf5"
rng = np.random.default_rng(8)
AX = lambda n, lo=0, hi=2 * np.pi: np.linspace(lo, hi, n, endpoint=False)


# ---------------------------------------------------------------- pieces shared by the rooms
def both(m, two=False, toward=(.0, .6, .8)):
    """A thin sheet. The baked material draws both sides, so one skin turned to the light is enough (two would
    shadow each other); distant scenery draws one side only and gets a second skin."""
    p, t = np.asarray(m[0]), np.asarray(m[1])
    if np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]).sum(0) @ np.array(toward) < 0:
        t = t[:, ::-1]
    if not two:
        return p, t
    return np.concatenate([p, p - 1e-4]), np.concatenate([t, t[:, ::-1] + len(p)])


def box(sx, sy, sz, c=(0, 0, 0), b=0.0):
    """sets.box with every bevel turned outwards, so none of them bakes black."""
    p, t = sets.box(sx, sy, sz, c, b); n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    return p, np.where(((n * (p[t].mean(1) - np.array(c))).sum(1) < 0)[:, None], t[:, ::-1], t)


def pill(c, h, exp=.45, taper=0., n=28, m=14):
    return inside_out(rbox(np.array(c, float), h, exp=exp, taper=taper, n=n, m=m))


def plane(w, h, c=(0, 0, 0)):
    return np.array([[-w / 2, 0, 0], [w / 2, 0, 0], [w / 2, h, 0], [-w / 2, h, 0]]) + c, np.array([[0, 1, 2], [0, 2, 3]])


def frame(w, h, r, col, at, yaw=0., cls="matte", n=5):
    q = np.array([[-w / 2, 0], [w / 2, 0], [w / 2, h], [-w / 2, h]])
    q = np.concatenate([np.linspace(q[k], q[(k + 1) % 4], n)[:-1] for k in range(4)])
    put(tb(np.c_[q, 0 * q[:, 0]], r, 6, True), col, cls, at=at, yaw=yaw)


def puffy(outline, depth, n=6):
    """Cushioned solid from a flat outline, rounded towards +z."""
    o = np.asarray(outline)[:, :2]; c = o.mean(0); k = np.linspace(0, np.pi / 2, n)
    L = [np.c_[o, 0 * o[:, 0]]] + [np.c_[c + (o - c) * max(np.cos(a) ** .55, 1e-3), np.full(len(o), depth * np.sin(a))] for a in k]
    m = len(o); P = np.concatenate(L); i = np.arange(m); j = (i + 1) % m; T = []
    for r in range(n):
        a, b = r * m, (r + 1) * m
        T += [np.stack([a + i, a + j, b + j], 1), np.stack([a + i, b + j, b + i], 1)]
    T = np.concatenate(T)
    # outward winding: the front must face +z
    nz = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])[:, 2].sum()
    return P, (T if nz > 0 else T[:, ::-1])


def stripes(w, h, a, b, at, yaw=0., n=16):
    s = w / n
    for k in range(n):
        put(plane(s + .001, h, (-w / 2 + s * (k + .5), 0, 0)), b if k % 2 else a, at=at, yaw=yaw)


def dais(top="#ffe6f0", side=W, line=GOLD, cls="gold"):
    for r0, y1, y0, col in ((1.55, 0, -.07, top), (1.85, -.07, -.14, side)):
        put(lathe([(r0 - .02, y1), (r0, y1 - .012), (r0, y0)], 72), col)
        a = AX(90); put(tb(np.stack([np.sin(a) * (r0 + .002), 0 * a + y1 - .02, np.cos(a) * (r0 + .002)], 1), .010, 6, True), line, cls)


def bow(at, s, col, yaw=0., knot=None):
    for sg in (1, -1):
        a = np.linspace(0, 2 * np.pi, 30)
        q = np.stack([sg * s * (.5 - .5 * np.cos(a)), .30 * s * np.sin(a) * (.35 + .65 * (.5 - .5 * np.cos(a))) + .10 * s * (.5 - .5 * np.cos(a)), 0 * a], 1)
        put(puffy(q[:-1], .13 * s), col, at=at, yaw=yaw)
        k = np.linspace(0, 1, 12); put(tb(np.stack([sg * s * (.06 + .42 * k), -s * 1.0 * k, .05 * s * np.sin(k * 6)], 1), s * (.06 + .09 * k), 8, flat=.18), tint(col, .93), at=at, yaw=yaw)
    put(pill((0, .03 * s, .08 * s), (.13 * s, .13 * s, .10 * s), .7, n=14, m=8), knot or tint(col, .88), at=at, yaw=yaw)


def chandelier(at, r=.55, tiers=2, cord=1.2):
    x, y, z = at
    put(tb([[x, y + .55, z], [x, y + .55 + cord, z]], .012, 5), GOLD, "gold")
    put(lathe([(0, -.12), (.05, -.08), (.07, 0), (.035, .08), (.06, .16), (.09, .22), (.03, .30), (.02, .55), (0, .56)], 20), GOLD, "gold", at=at)
    for tr in range(tiers):
        R, yy, n = r * (1 - .42 * tr), .02 + .30 * tr, 8 - 2 * tr
        for a in AX(n, tr * .3, tr * .3 + 2 * np.pi):
            s = np.linspace(0, 1, 14); d = np.array([np.sin(a), 0, np.cos(a)])
            c = d * (R * s)[:, None] + np.array([0, 1, 0]) * (yy - .16 * np.sin(np.pi * s) + .06 * s)[:, None]
            put(tb(c, .012, 5), GOLD, "gold", at=at)
            e = np.array(at) + c[-1]
            put(lathe([(0, 0), (.035, .01), (.045, .03), (.018, .035), (.016, .11), (0, .11)], 10), W, at=e)
            put(sphere((0, .145, 0), .026, 8, 6, (1, 1.6, 1)), "#fff0cc", "glow", at=e)
            for q in range(3):
                put(sphere((0, -.045 - .05 * q, 0), .020 - .004 * q, 6, 4), "#ffe8f6", "glass", at=e)
        for k, a in enumerate(AX(n, tr * .3, tr * .3 + 2 * np.pi)):
            a2 = a + 2 * np.pi / n
            c = swag([np.sin(a) * R, yy + .05, np.cos(a) * R], [np.sin(a2) * R, yy + .05, np.cos(a2) * R], .10, 0, 9)
            for q in c[1:-1]:
                put(sphere(q, .015, 6, 4), "#fff2fa", "glass", at=at)


def bouquet(at, s, cols, n=13, vase=W, seed=1):
    g = np.random.default_rng(seed)
    put(lathe([(0, 0), (.05, 0), (.035, .02), (.075, .10), (.07, .17), (.045, .21), (.06, .235)], 20), vase, at=at, scale=s)
    for k in range(n):
        a, rr = k * 2.4, .15 * np.sqrt(k / n); p = np.array([np.sin(a) * rr, .33 + .10 * (1 - k / n) + g.uniform(-.02, .02), np.cos(a) * rr])
        c = cols[k % len(cols)]; q = np.array(at) + p * s
        put(sphere(q, .052 * s, 9, 6), c)
        for j in range(5):
            b = j * 1.257 + k; put(sphere(q + np.array([np.sin(b) * .035, .012, np.cos(b) * .035]) * s, .036 * s, 7, 5), tint(c, 1.04 if j % 2 else .92))
    for k in range(8):
        a = k * .785; put(sphere(np.array(at) + np.array([np.sin(a) * .13, .27, np.cos(a) * .13]) * s, .05 * s, 6, 4, (1, .5, 1)), "#6fb080")


def pump(at, col, yaw=0., s=1.):
    k = np.linspace(0, 1, 12); z, y = -.055 + .15 * k, .072 * (1 - smooth(0, .62, k)) + .008
    put(tb(np.stack([0 * k, y, z], 1), .020 + .008 * np.sin(k * np.pi), 8, flat=.35), tint(col, .8), at=at, yaw=yaw, scale=s)
    put(pill((0, .022, .066), (.027, .018, .034), .8, n=12, m=8), col, at=at, yaw=yaw, scale=s)
    put(pill((0, .098, -.052), (.022, .026, .022), .7, n=12, m=8), col, at=at, yaw=yaw, scale=s)
    put(tb([[0, .075, -.060], [0, 0, -.064]], np.array([.012, .006]), 6), GOLD, "gold", at=at, yaw=yaw, scale=s)


def bag(at, col, yaw=0., s=1., trim=GOLD):
    put(pill((0, .085, 0), (.115, .082, .045), .4, .12), col, at=at, yaw=yaw, scale=s)
    put(pill((0, .125, .006), (.112, .045, .046), .4), tint(col, .9), at=at, yaw=yaw, scale=s)
    a = np.linspace(0, np.pi, 12); put(tb(np.stack([.075 * np.cos(a), .16 + .10 * np.sin(a), 0 * a], 1), .009, 6), trim, "gold", at=at, yaw=yaw, scale=s)
    put(sphere((0, .095, .052), .015, 8, 6), GOLD, "gold", at=at, yaw=yaw, scale=s)


def hatbox(at, r, h, col, lid, s=1.):
    put(lathe([(0, 0), (r, 0), (r, h), (0, h)], 28), col, at=at, scale=s); put(lathe([(r * 1.05, h * .72), (r * 1.05, h * 1.03), (0, h * 1.04)], 28), lid, at=at, scale=s)
    put(pill((0, h * 1.07, 0), (r * .3, .018, r * .14), .8, n=10, m=6), HOT, at=at, scale=s)


def perfume(at, col, s=1., k=0):
    if k % 3 == 0:
        put(sphere((0, .05, 0), .045, 14, 9), col, "glass", at=at, scale=s); y = .095
    elif k % 3 == 1:
        put(box(.075, .09, .045, (0, .045, 0), .008), col, "glass", at=at, scale=s); y = .09
    else:
        put(puffy(heart2d(.05) + [0, .05, 0], .02), col, "glass", at=at, scale=s); y = .075
    put(lathe([(.012, y), (.012, y + .015), (.02, y + .018), (.02, y + .045), (0, y + .05)], 12), GOLD, "gold", at=at, scale=s)


def gown(at, col, col2, yaw=0., L=.95, full=.30, waist=.09, hang=True):
    """A dress on a satin hanger or a form: softly pleated, two-tone."""
    if hang:
        put(tb([[-.17, -.06, 0], [-.08, -.01, 0], [0, .02, 0], [.08, -.01, 0], [.17, -.06, 0]], .010, 5), GOLD, "gold", at=at, yaw=yaw)
        put(tb([[0, .02, 0], [0, .07, 0], [.02, .09, 0]], .006, 5), GOLD, "gold", at=at, yaw=yaw)
    n, m = 40, 18; v = np.linspace(0, 1, m); a = AX(n)
    r = np.interp(v, [0, .06, .16, .34, .42, 1], [.06, .15, .145, waist, waist + .02, full]); fl = smooth(.36, .9, v)
    d = np.interp(v, [0, .16, .34, 1], [.04, .09, .06, full * (.55 if hang else 1)])
    p = np.stack([np.cos(a)[:, None] * r * (1 + .10 * fl * np.cos(a * 9)[:, None]), np.tile(-.03 - L * v, (n, 1)), np.sin(a)[:, None] * d * (1 + .10 * fl * np.cos(a * 9)[:, None])], -1).reshape(-1, 3)
    c = np.where((np.tile(v, n) > .40)[:, None], sets.rgb(col2), sets.rgb(col)); put((p, grid_tris(n, m, True)), c, at=at, yaw=yaw)
    q = np.stack([np.cos(a) * (waist + .012), 0 * a - .03 - L * .36, np.sin(a) * .072], 1); put(tb(q, .012, 6, True), tint(col, .8), at=at, yaw=yaw)


def form(at, col, col2, yaw=0., L=1.0, full=.42):
    """A dressed shop form on a gold stand."""
    at = np.array(at, float)
    put(lathe([(0, 0), (.20, 0), (.20, .02), (.03, .05), (.018, .10), (.018, .55), (0, .55)], 24), GOLD, "gold", at=at)
    put(lathe([(.07, 1.28), (.055, 1.36), (.05, 1.42), (.035, 1.45), (0, 1.455)], 20), IV, at=at); put(sphere((0, 1.475, 0), .022, 8, 6), GOLD, "gold", at=at)
    gown(at + [0, 1.36, 0], col, col2, yaw, L, full, .10, False)


def palm(at, h, lean=.35, cls="matte", s=1., n=11, seed=0, green="#4f9e6a", trunk="#b98a6a"):
    g = np.random.default_rng(seed); at = np.array(at, float); k = np.linspace(0, 1, 30)
    c = at + np.stack([lean * k ** 1.7, h * k, .1 * lean * k], 1)
    put(tb(c, s * (.085 - .035 * k) * (1 + .10 * (np.arange(30) % 2)), 8), trunk, cls)
    top = c[-1]
    for i in range(n):
        a = i * 2 * np.pi / n + g.uniform(-.2, .2); up = g.uniform(.15, .62); L = s * g.uniform(.95, 1.25)
        d = np.array([np.sin(a), 0, np.cos(a)]); side = np.array([np.cos(a), 0, -np.sin(a)]); t = np.linspace(0, 1, 15)
        sp = top + d * (L * t)[:, None] + np.array([0, 1, 0]) * (L * (up * t - (up + .75) * t ** 2.1))[:, None]
        w = s * .20 * np.sin(np.pi * np.clip(t * .93 + .06, 0, 1)) ** .6; w = w * np.where(np.arange(15) % 2, 1.0, .62)
        P = np.concatenate([sp, sp + side * w[:, None] - [0, 1, 0] * (w * .55)[:, None], sp - side * w[:, None] - [0, 1, 0] * (w * .55)[:, None]])
        i0 = np.arange(14); T = np.concatenate([np.stack([i0, i0 + 15, i0 + 16], 1), np.stack([i0, i0 + 16, i0 + 1], 1), np.stack([i0, i0 + 31, i0 + 30], 1), np.stack([i0, i0 + 1, i0 + 31], 1)])
        put(both((P, T), cls == "far", (0, 1, 0)), tint(green, g.uniform(.82, 1.12)), cls)


def cloud(at, s, col="#ffffff", seed=0):
    g = np.random.default_rng(seed)
    for k in range(9):
        put(sphere((g.uniform(-1.3, 1.3), g.uniform(-.05, .25) * (1 + k % 2), g.uniform(-.2, .2)), g.uniform(.32, .62), 12, 8, (1.15, .62, .6)), col, "far", at=at, scale=s)


def house(at, w, h, col, roof, cls="far", yaw=0., seed=0):
    put(box(w, h, w * .8, (0, h / 2, 0)), col, cls, at=at, yaw=yaw)
    for x in (-w * .27, w * .27):
        for y in np.arange(.45, h - .3, .75):
            put(box(w * .20, .42, .04, (x, y + .1, w * .4)), "#fff6e0", cls, at=at, yaw=yaw); put(box(w * .24, .05, .08, (x, y - .13, w * .4 + .02)), W, cls, at=at, yaw=yaw)
    P = np.array([[-w * .56, h, w * .46], [w * .56, h, w * .46], [0, h + w * .5, w * .46], [-w * .56, h, -w * .46], [w * .56, h, -w * .46], [0, h + w * .5, -w * .46]], float)
    put((P, np.array([[0, 1, 2], [5, 4, 3], [0, 2, 5], [0, 5, 3], [1, 4, 5], [1, 5, 2]])), roof, cls, at=at, yaw=yaw, flat=True)


def hills(z, cols, seed=2, y=-1.2, amp=1.3):
    g = np.random.default_rng(seed)
    for j, c in enumerate(cols):
        for x in np.linspace(-15, 15, 8):
            put(sphere((x + g.uniform(-1, 1), y - .3 * j, z + 3.2 * j), 1, 22, 12, (g.uniform(2.6, 4.2), g.uniform(.8, 1.3) * amp, 1.6)), tint(c, g.uniform(.93, 1.05)), "far")


def curtain(at, x0, x1, y0, y1, col, yaw=0., gather=True, folds=5):
    d = drape(x0, x1, y1, y0, 0, folds, .46 if gather else 0, .05, .62 if gather else None)
    put(d if x0 > x1 else (d[0], np.asarray(d[1])[:, ::-1]), col, at=at, yaw=yaw)
    if gather:
        put(tb([[x0 + (x1 - x0) * .56 * u, y1 + (y0 - y1) * .62 + .02 * np.sin(u * 3), .075] for u in np.linspace(0, 1, 7)], .026, 7), GOLD, "gold", at=at, yaw=yaw)


def pelmet(at, w, y, col, yaw=0., n=4, drop=.24):
    v = drape(-w / 2, w / 2, y, y - .40, .10, n * 4, 0, .035, n=96, m=8)
    v[0][:, 1] -= drop * np.abs(np.sin(v[0][:, 0] / w * np.pi * n)) * (y - v[0][:, 1]) / .40
    put(inside_out(v), col, at=at, yaw=yaw); put(tb([[x, y + .01, .09] for x in np.linspace(-w / 2 - .04, w / 2 + .04, 6)], .03, 8), GOLD, "gold", at=at, yaw=yaw)


def cornice(Wd, Z, H, col=W):
    for dy, dz, r in ((0, .05, .07), (-.13, .03, .035), (.12, .13, .09)):
        put(tb([[-Wd / 2, H + dy, Z + dz], [Wd / 2, H + dy, Z + dz]], r, 8), col)
        for s in (1, -1):
            put(tb([[s * (Wd / 2 - dz), H + dy, Z], [s * (Wd / 2 - dz), H + dy, 3]], r, 8), col)
    for x in np.arange(-Wd / 2 + .15, Wd / 2, .26):  # scallops
        put(sphere((x, H - .24, Z + .02), .105, 10, 6, (1, 1, .35)), col)


# ---------------------------------------------------------------- the dream bedroom
def bedroom():
    Wd, Z, H = 9.0, -4.4, 3.9
    for s in (1, -1):
        at = (s * 3.05, F, Z)
        wl, rv, ol = arch_wall(2.9, H, 1.7, .55, 2.25, .3, 1.0)
        put(wl, "#ffbcd8", at=at); put(rv, W, at=at); o = np.c_[ol, np.full(len(ol), .02)]; put(tb(o, .065), W, at=at)
        put(box(1.95, .09, .30, (0, .53, .06), .012), W, at=at)
        put(tb([[0, y, -.18] for y in np.linspace(.55, 3.05, 5)], .022, 6), W, at=at)
        for y in (1.15, 1.75, 2.30):
            put(tb([[-.85, y, -.18], [.85, y, -.18]], .018, 6), W, at=at)
        for q in (1, -1):
            curtain((at[0], at[1], Z + .20), q * 1.28, q * .62, .02, 3.30, HOT if q * s > 0 else "#ff6cae")
        pelmet((at[0], at[1], Z + .20), 2.75, 3.36, HOT); bow((at[0], 3.26, Z + .42), .26, PALE)
        for k in range(3):
            bouquet((at[0] - .45 + .45 * k, F + .575, Z + .08), .8, [["#ff8fc0", W], ["#ffd36b", "#ffb0d0"], [HOT, PALE]][k], 9, [W, PK, MINT][k], k)
        stripes(7.4, 2.9, "#ffcfe2", "#ffbcd8", (s * Wd / 2, F + .95, Z + 3.7), -s * np.pi / 2, 24)
        put(box(.06, .95, 7.4, (s * (Wd / 2 - .02), F + .475, Z + 3.7)), W); put(box(.10, .05, 7.4, (s * (Wd / 2 - .04), F + .97, Z + 3.7), .01), W)
        for z in np.arange(-3.7, 1, .95):
            frame(.70, .62, .014, PALE, (s * (Wd / 2 - .06), F + .16, z), -s * np.pi / 2)
        # framed pictures: simple original motifs
        for z, y, m in ((-3.35, 1.95, 0), (-2.3, 2.15, 1), (-1.3, 1.90, 2)):
            at2 = (s * (Wd / 2 - .04), y - .38, z); put(plane(.62, .76), [PALE, MINT, "#ffe9a8"][m], at=at2, yaw=-s * np.pi / 2); frame(.66, .80, .035, GOLD, (at2[0] - s * .01, at2[1] - .02, z), -s * np.pi / 2, "gold")
            put(puffy([heart2d(.17), star2d(.21), heart2d(.13)][m] + [0, .38, 0], .035), [HOT, W, DEEP][m], at=(at2[0] - s * .01, at2[1], z), yaw=-s * np.pi / 2)
    stripes(3.2, H, "#ffe3ee", "#ffcfe2", (0, F, Z), 0, 12); cornice(Wd, Z, H - .16)
    # ceiling with a stepped tray and painted hearts
    put((plane(Wd, 7.4)[0][:, [0, 2, 1]] + [0, H - .06, Z], np.array([[0, 1, 2], [0, 2, 3]])), "#fff3f8")
    # bed: heart headboard, canopy, quilt and cushions
    B = (0, F, Z + .22)
    put(box(2.7, .16, 1.9, (0, .08, 1.0), .03), W, at=B); put(pill((0, .38, 1.02), (1.42, .24, 1.0), .22, n=60, m=16), "#ffd3e4", at=B)
    hb = heart2d(1.42) + [0, 1.42, 0]; put(puffy(hb, .20, 9), PK, at=B); put(tb(hb + [0, 0, .03], .062, 8, True), GOLD, "gold", at=B)
    for r in (.95, .55):
        put(tb(heart2d(r) + [0, 1.42, .155 if r > .8 else .188], .016, 6, True), HOT, at=B)
    for k in range(-2, 3):
        for j in range(3):
            x, y = k * .42 + (.21 if j % 2 else 0), 1.12 + .32 * j
            if (abs(x) < 1.0 - .18 * j):
                put(sphere((x, y, .185), .030, 8, 6), W, at=B)
    n = 90; a = np.linspace(-1, 1, n); vv = np.linspace(0, 1, 10)  # frilled valance round the mattress
    X = np.clip(a * 2.45, -1.45, 1.45); Zv = np.where(np.abs(a * 2.45) > 1.45, 2.03 - (np.abs(a * 2.45) - 1.45) * 2.0, 2.03)
    for lvl, (yt, yb, c) in enumerate(((.46, .20, W), (.27, .02, PK))):
        P = np.stack([np.repeat(X[:, None], 10, 1) * (1 + .02 * vv), yt + (yb - yt) * np.repeat(vv[None], n, 0) , Zv[:, None] + .03 * np.cos(np.arange(n) * 1.5)[:, None] * vv + .03 * (1 - lvl)], -1).reshape(-1, 3)
        put(both((P, grid_tris(n, 10))), c, at=B)
    for x, y, z, r, c in ((-.92, .82, .45, .34, W), (.92, .82, .45, .34, W), (-.45, .82, .55, .30, "#ffe9a8"), (.45, .82, .55, .30, MINT), (0, .80, .72, .27, HOT)):
        if c == HOT:
            put(puffy(heart2d(r) + [x, y, z], .13, 7), c, at=B)
        else:
            q = r * .92; e = np.array([[np.sign(np.cos(t)) * abs(np.cos(t)) ** .45, np.sign(np.sin(t)) * abs(np.sin(t)) ** .45, 0] for t in AX(40)]); put(puffy(e * q * [1, .78, 1] + [x, y, z], .14, 7), c, at=B)
            put(tb(e * q * [1, .78, 1] + [x, y, z + .01], .016, 6, True), HOT if c == W else W, at=B)
    put(lathe([(.62, 0), (.66, .02), (.66, .10), (.58, .13), (.50, .20), (.30, .30), (.10, .36), (0, .37)], 40), PK, at=(0, 3.00, Z + .55)); put(tb(np.stack([np.sin(AX(40)) * .66, 0 * AX(40) + 3.05, np.cos(AX(40)) * .66 + Z + .55], 1), .03, 8, True), GOLD, "gold")
    for s in (1, -1):
        k = np.linspace(0, 1, 30); u = np.linspace(-1, 1, 26)
        cx = s * (.45 + 1.10 * smooth(0, .75, k)); cy = 3.02 - 2.85 * k; wd = .16 + .26 * k
        P = np.stack([cx[None] + u[:, None] * wd[None], np.repeat(cy[None], 26, 0), Z + .50 + .05 * np.cos(u * 14)[:, None] + 0 * k[None]], -1).reshape(-1, 3); put(both((P, grid_tris(26, 30))), "#ffdcea")
        # bedside tables, lamps, books and an alarm clock
        T = (s * 1.98, F, Z + .55)
        put(lathe([(0, 0), (.20, 0), (.20, .03), (.05, .07), (.04, .45), (.08, .50), (.30, .53), (.30, .57), (0, .57)], 28), W, at=T)
        put(lathe([(0, .57), (.09, .57), (.05, .60), (.08, .70), (.04, .80), (.02, .92), (0, .92)], 20), HOT, at=T); put(lathe([(.21, .86), (.12, 1.14)], 32, 16, .06), "#ffd8b8", "glow", at=T); put(tb(np.stack([np.sin(AX(32)) * .215, 0 * AX(32) + .86, np.cos(AX(32)) * .215], 1), .014, 6, True), HOT, at=T)
        put(box(.20, .035, .14, (s * .12, .59, .14), .004), MINT, at=T, yaw=.2); put(box(.18, .03, .13, (s * .12, .622, .14), .004), HOT, at=T, yaw=-.1)
    # vanity, left
    V, yv = (-3.1, F, -2.35), .72
    put(box(1.25, .06, .50, (0, .76, 0), .018), W, at=V, yaw=yv); put(box(1.18, .20, .44, (0, .63, 0), .014), PALE, at=V, yaw=yv)
    for x in (-.38, 0, .38):
        put(puffy(heart2d(.034) + [x, .63, .22], .018), GOLD, "gold", at=V, yaw=yv); frame(.33, .15, .007, GOLD, tuple(np.array(V) + [x * np.cos(yv) + .225 * np.sin(yv), .555, -x * np.sin(yv) + .225 * np.cos(yv)]), yv, "gold")
    for x in (-.55, .55):
        for z in (-.18, .18):
            s_ = np.linspace(0, 1, 10); put(tb(np.stack([x + .03 * np.sin(s_ * 5) * np.sign(x), .56 * (1 - s_), 0 * s_ + z], 1), .032 - .014 * s_, 8), W, at=V, yaw=yv)
    m = heart2d(.52) * [1, 1.02, 1] + [0, 1.37, -.12]
    put((np.r_[m, [[0, 1.37, -.12]]], np.stack([np.arange(48), np.full(48, 48), (np.arange(48) + 1) % 48], 1)[:, ::-1]), "#dff0ff", "glass", at=V, yaw=yv); put(tb(m, .045, 8, True), HOT, at=V, yaw=yv)
    for q in m[::3]:
        put(sphere(q * [1.0, 1.0, 1] + [0, 0, .045], .024, 8, 6), "#fff0cc", "glow", at=V, yaw=yv)
    c, s = np.cos(yv), np.sin(yv); on = lambda x, z, y=.79: (V[0] + x * c + z * s, V[1] + y, V[2] - x * s + z * c)
    for k, (x, z) in enumerate(((-.50, .05), (-.38, .12), (-.27, .02), (.30, .10), (.42, .02), (.52, .12))):
        perfume(on(x, z), ["#ff8fc4", "#ffe08a", "#9fe0ff", "#c9a8ff", "#ff6aa8", "#a8f0d8"][k], 1.15, k)
    for x, cc in ((-.08, HOT), (.02, DEEP), (.12, "#ff8a7a")):
        put(lathe([(0, 0), (.018, 0), (.018, .05), (0, .05)], 10), GOLD, "gold", at=on(x, .12)); put(lathe([(.012, .05), (.012, .075), (0, .088)], 10), cc, at=on(x, .12))
    S = np.array(on(.05, .62, 0)); put(lathe([(0, 0), (.24, 0), (.22, .03), (.06, .08), (.05, .30), (.22, .36), (.24, .40)], 28), GOLD, "gold", at=S); put(pill((0, .44, 0), (.27, .075, .27), .8), HOT, at=S)
    # a pink dolls' house on a chest, right
    D, yd = (3.15, F, -2.45), -.70
    put(box(1.25, .72, .50, (0, .38, 0), .02), W, at=D, yaw=yd)
    for j in range(2):
        for x in (-.3, .3):
            put(box(.54, .27, .03, (x, .22 + .32 * j, .25), .01), PALE, at=D, yaw=yd); put(sphere((x, .22 + .32 * j, .275), .024, 8, 6), GOLD, "gold", at=D, yaw=yd)
    c, s = np.cos(yd), np.sin(yd); on = lambda x, y, z=0: (D[0] + x * c + z * s, D[1] + y, D[2] - x * s + z * c)
    put(box(.90, .03, .36, (0, .755, 0)), W, at=D, yaw=yd)
    for y in (.76, 1.06):
        put(box(.84, .30, .03, (0, y + .15, -.15)), PALE if y < 1 else MINT, at=D, yaw=yd); put(box(.86, .025, .32, (0, y + .295, 0)), W, at=D, yaw=yd)
        for x in (-.42, 0, .42):
            put(box(.025, .30, .32, (x, y + .15, 0)), HOT, at=D, yaw=yd)
    put(box(.14, .06, .10, (-.22, .80, .02), .01), HOT, at=D, yaw=yd); put(puffy(heart2d(.07) + [-.22, .87, -.06], .02), HOT, at=D, yaw=yd); put(box(.12, .10, .08, (.2, .82, 0), .01), GOLD, at=D, yaw=yd)
    put(lathe([(0, 0), (.05, 0), (.012, .015), (.012, .07), (.055, .08), (0, .085)], 14), W, at=on(-.2, 1.085)); put(box(.16, .09, .08, (.2, 1.13, 0), .02), "#ffd36b", at=D, yaw=yd)
    P = np.array([[-.50, 1.37, .18], [.50, 1.37, .18], [0, 1.80, .18], [-.50, 1.37, -.18], [.50, 1.37, -.18], [0, 1.80, -.18]]); put((P, np.array([[0, 1, 2], [5, 4, 3], [0, 2, 5], [0, 5, 3], [1, 4, 5], [1, 5, 2]])), HOT, at=D, yaw=yd, flat=True); put(puffy(heart2d(.10) + [0, 1.52, .181], .02), W, at=D, yaw=yd)
    # rug, hat boxes, slippers, gifts
    a = AX(80); r = .10 * np.cos(a * 16); put(lathe([(2.62, 0), (2.55, .012), (0, .012)], 80), "#ffcfe2", at=(0, F, -.1)); put(tb(np.stack([np.sin(a) * 2.62, 0 * a + F + .015, np.cos(a) * 2.62 - .1], 1), .05 + r * .15, 6, True), PK)
    for k, (x, z, r0, h, c1, c2) in enumerate(((2.35, -1.75, .24, .22, PALE, HOT), (2.35, -1.75, .19, .18, MINT, W), (2.35, -1.75, .14, .15, "#ffe9a8", PK))):
        hatbox((x, F + [0, .235, .425][k], z), r0, h, c1, c2)
    hatbox((2.85, F, -1.35), .20, .20, HOT, W)
    chandelier((0, 2.62, -1.9), .62, 2, .8)
    # garden outside
    hills(-13, ["#8fd0a0", "#a8dfae"], 3); [palm((x, -1.5, -9.5), h, l, "far", 1.6, seed=k) for k, (x, h, l) in enumerate(((-6.2, 4.4, .6), (-3.9, 3.6, -.5), (4.4, 4.2, .5), (6.9, 3.5, -.5)))]
    for k, x in enumerate((-9, -6.8, 7.6, 10)):
        house((x, -1.3, -15), 2.0, 2.2, [PALE, "#fff0c0", MINT, "#ffc0d8"][k], [HOT, "#ff9a7a", PK, DEEP][k])
    cloud((-7, 5.2, -20), 1.6, seed=1); cloud((6.5, 6.0, -21), 1.9, seed=2); dais()
    return [("AREA", (s * 3.05, 1.7, Z - .7), np.pi, 90, (1, .93, .84), 2.0) for s in (1, -1)], [((0, 2.5, -1.9), 110, (1, .86, .74), .4), ((0, 3.1, 1.6), 330, (1, .93, .92), .9), ((-1.98, 1.0, Z + .9), 14, (1, .70, .45), .15), ((1.98, 1.0, Z + .9), 14, (1, .70, .45), .15), ((-2.6, 1.5, -1.5), 22, (1, .86, .70), .25)]


# ---------------------------------------------------------------- the walk-in closet
def closet():
    Wd, Z, H = 9.4, -4.5, 5.0
    stripes(Wd, H, "#ffd6e6", "#ffc4dc", (0, F, Z), 0, 36)
    for s in (1, -1):
        stripes(7.6, H, "#ffcfe2", "#ffbcd8", (s * Wd / 2, F, Z + 3.7), -s * np.pi / 2, 28)
    put((plane(Wd, 7.6)[0][:, [0, 2, 1]] + [0, H - .16, Z], np.array([[0, 1, 2], [0, 2, 3]])), "#fff3f8"); cornice(Wd, Z, H - .30)
    # wall of lit cubbies, two storeys, five bays with columns
    bay = [-3.55, -2.15, 2.15, 3.55]
    for i, x in enumerate(bay):
        put(box(1.36, 2.62, .05, (x, F + 1.36, Z + .03)), "#ffe6ef")
        for j in range(6):
            y = F + .10 + .50 * j; put(box(1.34, .045, .46, (x, y, Z + .25), .008), W)
            if j < 5:
                put(box(1.22, .018, .02, (x, y + .465, Z + .44)), "#ffdcc0", "glow")
        for q in (-.68, .68):
            put(box(.06, 2.68, .50, (x + q, F + 1.36, Z + .25), .008), W); put(tb([[x + q, F + .05, Z + .51], [x + q, F + 2.65, Z + .51]], .013, 6), GOLD, "gold")
        put(box(1.46, .10, .56, (x, F + 2.74, Z + .27), .02), W)
        for j in range(5):
            y = F + .125 + .50 * j; pal = [HOT, W, "#ffd36b", MINT, "#c9a8ff", DEEP, "#ff9a7a", SKY]
            for k in range(4):
                xx = x - .47 + .315 * k; c = pal[(k * 3 + j * 5 + i) % 8]
                if (i + j) % 2 == 0:
                    for d in (-.05, .05):
                        pump((xx + d, y, Z + .28), c, .25, 1.45)
                elif k < 3:
                    if j % 3 == 1:
                        hatbox((x - .40 + .40 * k, y, Z + .25), .16, .20, c, tint(c, .85) if c != W else HOT)
                    else:
                        bag((x - .42 + .42 * k, y, Z + .27), c if c != W else PK, .1, 1.35)
    # centre: triple mirror in a scalloped gold frame under a heart crest
    for x, yw, w_ in ((0, 0, 1.5), (-1.12, .5, .8), (1.12, -.5, .8)):
        z = Z + .20 + (.18 if x else 0); a = np.linspace(0, np.pi, 16); ol = np.concatenate([[[-w_ / 2, .25]], [[-w_ / 2, 1.3]], np.stack([-np.cos(a) * w_ / 2, 2.25 + np.sin(a) * w_ / 2 * .8], 1), [[w_ / 2, 1.3]], [[w_ / 2, .25]]])
        o = np.c_[ol, 0 * ol[:, 0]]; n = len(o); put((np.r_[o, [[0, 1.4, 0]]], np.stack([np.arange(n), (np.arange(n) + 1) % n, np.full(n, n)], 1)[:, ::-1]), "#ffe2ee", "glass", at=(x, F, z), yaw=yw); put(plane(w_, 2.2, (0, .25, -.03)), "#ffd0e4", at=(x, F, z), yaw=yw)
        q = np.concatenate([np.linspace(o[k], o[(k + 1) % n], 4)[:-1] for k in range(n)]); put(tb(q, .055, 8, True), GOLD, "gold", at=(x, F, z), yaw=yw)
        for b in q[4:-4:3]:
            put(sphere(b + [0, 0, .07], .028, 8, 6), "#fff0cc", "glow", at=(x, F, z), yaw=yw)
    put(puffy(heart2d(.26) + [0, 3.02 + F, Z + .24], .10), HOT); put(tb(heart2d(.27) + [0, 3.02 + F, Z + .24], .026, 6, True), GOLD, "gold")
    # gallery above with balustrade and more rails of clothes
    for s in (1, -1):
        put(box(3.0, .14, 1.15, (s * 3.2, F + 2.86, Z + .52), .02), W); put(box(3.0, .05, .03, (s * 3.2, F + 2.86, Z + 1.11)), GOLD, "gold")
        for x in np.linspace(1.80, 4.55, 12):
            put(lathe([(.05, 0), (.05, .03), (.025, .06), (.045, .22), (.022, .40), (.04, .55), (.04, .58)], 12), W, at=(s * x, F + 2.93, Z + 1.0))
        put(tb([[s * 1.72, F + 3.55, Z + 1.0], [s * 4.7, F + 3.55, Z + 1.0]], .045, 8), GOLD, "gold")
        put(tb([[s * 1.9, F + 4.42, Z + .35], [s * 4.6, F + 4.42, Z + .35]], .022, 8), GOLD, "gold")
        for k, x in enumerate(np.linspace(2.0, 4.5, 9)):
            c = [HOT, W, MINT, "#ffd36b", PK, "#c9a8ff", DEEP, SKY, PALE][(k * 4 + (s > 0)) % 9]; gown((s * x, F + 4.33, Z + .35), c, tint(c, .92) if k % 2 else W, 1.15, 1.1, .20)
    # spiral stair, right
    C0 = np.array([3.05, F, -2.35]); n = 15; R = .78
    put(tb([C0, C0 + [0, 3.8, 0]], .06, 12), GOLD, "gold"); put(sphere(C0 + [0, 3.86, 0], .10, 12, 8), HOT)
    th = lambda k: -.3 + k * .36; rail = []
    for k in range(n):
        a = np.linspace(th(k), th(k + 1.08), 5); y = .19 * (k + 1)
        o = np.concatenate([np.stack([np.sin(a) * R, np.cos(a) * R], 1), np.stack([np.sin(a[::-1]) * .05, np.cos(a[::-1]) * .05], 1)]); m = len(o); P = np.concatenate([np.c_[o[:, 0], np.full(m, y), o[:, 1]], np.c_[o[:, 0], np.full(m, y - .05), o[:, 1]]])
        i = np.arange(5); T = [[i[j], i[j + 1], 9 - j - 1] for j in range(4)] + [[i[j], 9 - j - 1, 9 - j] for j in range(4)]; T = np.array(T); e = np.arange(m); f = (e + 1) % m
        put((P, np.concatenate([T, T[:, ::-1] + m, np.stack([e, e + m, f + m], 1), np.stack([e, f + m, f], 1)])), W if k % 2 else PALE, at=C0, flat=True)
        q = np.array([np.sin(th(k + .5)) * R * .96, y, np.cos(th(k + .5)) * R * .96]); put(tb([q, q + [0, .62, 0]], .012, 5), GOLD, "gold", at=C0); put(puffy(heart2d(.045) + q + [0, .33, 0], .02), HOT, at=C0)
    s = np.linspace(0, n - .5, 90); put(tb(np.stack([np.sin(th(s)) * R * .96, .19 * (s + .5) + .62 + .0, np.cos(th(s)) * R * .96], 1), .032, 8), HOT, at=C0)
    # rails of gowns left, dressed forms
    X, zz, yw = -3.35, -2.45, .62; c, s_ = np.cos(yw), np.sin(yw)
    for q in (-.95, .95):
        put(tb([[q, 0, 0], [q, 1.72, 0]], .024, 8), GOLD, "gold", at=(X, F, zz), yaw=yw); put(tb([[q, .02, -.26], [q, .02, .26]], .026, 8), GOLD, "gold", at=(X, F, zz), yaw=yw); put(sphere((q, 1.76, 0), .045, 10, 7), HOT, at=(X, F, zz), yaw=yw)
    put(tb([[-.95, 1.72, 0], [.95, 1.72, 0]], .024, 8), GOLD, "gold", at=(X, F, zz), yaw=yw)
    for k in range(8):
        q = -.80 + .23 * k; cc = [HOT, "#ffe9a8", W, PK, MINT, DEEP, "#c9a8ff", SKY][k]; gown((X + q * c, F + 1.61, zz - q * s_), cc, [W, HOT, PALE, PK, W, DEEP, PALE, W][k], yw + 1.0, 1.25, .30, .105)
    form((-2.15, F, -3.05), HOT, "#ff86bc", .3, 1.15, .46); form((1.95, F, -3.15), W, PALE, -.3, 1.15, .48)
    # jewellery island with a glass top, and a buttoned pouf
    I, yi = (-2.55, F, -1.05), .75
    put(box(.95, .62, .48, (0, .33, 0), .02), W, at=I, yaw=yi); put(box(.98, .05, .52, (0, .66, 0), .01), PK, at=I, yaw=yi); put(box(.90, .15, .44, (0, .765, 0), .006), "#f4faff", "glass", at=I, yaw=yi)
    for x in (-.3, 0, .3):
        put(box(.26, .22, .02, (x, .44, .245), .006), PALE, at=I, yaw=yi); put(sphere((x, .44, .265), .02, 8, 6), GOLD, "gold", at=I, yaw=yi); put(pill((x, .70, 0), (.10, .025, .13), .5), HOT, at=I, yaw=yi)
        a = AX(20); put(tb(np.stack([x + np.sin(a) * .065, .735 + 0 * a, np.cos(a) * .085], 1), .008, 5, True), GOLD if x else W, "gold" if x else "matte", at=I, yaw=yi)
    P0 = (2.45, F, -.85); put(lathe([(0, 0), (.36, 0), (.38, .04), (.40, .30), (.37, .38), (.30, .41), (0, .42)], 44, 11, .07, .03, .36), HOT, at=P0); put(tb(np.stack([np.sin(AX(44)) * .385, 0 * AX(44) + .04, np.cos(AX(44)) * .385], 1), .022, 6, True), GOLD, "gold", at=P0); put(sphere((0, .42, 0), .03, 8, 6), GOLD, "gold", at=P0)
    bag((2.40, F + .41, -.78), "#ffd36b", .3, 1.1)
    # shopping bags on the floor
    for x, z, h, cc, yw2 in ((-1.95, -2.3, .42, HOT, .3), (-1.70, -2.05, .30, W, -.2), (2.05, -1.75, .38, MINT, -.4), (2.28, -1.50, .28, PK, .2)):
        put(box(h * .75, h, h * .38, (0, h / 2, 0), .006), cc, at=(x, F, z), yaw=yw2); put(puffy(heart2d(h * .16) + [0, h * .5, h * .19], .015), W if cc != W else HOT, at=(x, F, z), yaw=yw2)
        a = np.linspace(0, np.pi, 10); put(tb(np.stack([h * .18 * np.cos(a), h + h * .30 * np.sin(a), 0 * a], 1), .008, 5), GOLD, "gold", at=(x, F, z), yaw=yw2)
        for q in range(4):
            put(sphere((-.09 + .06 * q, h + .01, 0), h * .13, 8, 5), PALE, at=(x, F, z), yaw=yw2)
    chandelier((0, 3.35, -2.1), .80, 3, .8); dais("#fff0f5")
    for x in (-3.4, 3.4):
        chandelier((x * .62, 3.75, -1.2), .34, 1, .5)
    return [], [((0, 3.4, -1.9), 190, (1, .88, .80), .5), ((0, 3.6, 1.6), 420, (1, .92, .94), .9), ((-2.9, 1.9, -3.2), 32, (1, .80, .70), .4), ((2.0, 1.9, -3.4), 32, (1, .80, .70), .4), ((-3.3, 4.2, -3.2), 40, (1, .85, .8), .4), ((3.3, 4.3, -3.0), 40, (1, .85, .8), .4)]


# ---------------------------------------------------------------- the poolside terrace
def ripples(x0, x1, z0, z1, y, nx=90, nz=44):
    x, z = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(z1, z0, nz), indexing="ij")
    f = np.sin(x * 5 + 2 * np.sin(z * 3.1)) + np.sin(z * 7.3 + 1.7 * np.sin(x * 2.7)) + .8 * np.sin(x * 3.3 - z * 5.1)
    k = np.exp(-(f / .34) ** 2)[..., None] * .85
    c = sets.rgb("#35bfdc") * (1 - k) + sets.rgb("#d8fbff") * k
    return (np.stack([x, 0 * x + y, z], -1).reshape(-1, 3), grid_tris(nx, nz)), c.reshape(-1, 3)


def terrace():
    # pool with a scalloped coping
    x0, x1, z0, z1 = -2.6, 2.9, -5.6, -2.55
    m, c = ripples(x0, x1, z0, z1, F + .10); nrm = np.cross(m[0][m[1][0, 1]] - m[0][m[1][0, 0]], m[0][m[1][0, 2]] - m[0][m[1][0, 0]])[1]
    put(m if nrm > 0 else inside_out(m), c, "far")
    q = np.array([[x0, z0], [x1, z0], [x1, z1], [x0, z1]], float); e = np.concatenate([np.linspace(q[k], q[(k + 1) % 4], 24)[:-1] for k in range(4)])
    put(tb(np.c_[e[:, 0], 0 * e[:, 0] + F + .12, e[:, 1]], .11, 10, True), W); put(tb(np.c_[e[:, 0], 0 * e[:, 0] + F + .03, e[:, 1]] * [1.03, 1, 1], .10, 8, True), PK)
    # pool toys: ring, lilo, ball
    a = AX(40); put(tb(np.stack([np.sin(a) * .30 - 1.25, 0 * a + F + .16, np.cos(a) * .30 - 3.35], 1), .105, 12, True), np.where((np.arange(40).repeat(12) // 5 % 2)[:, None], sets.rgb(HOT), sets.rgb(W)))
    for k in range(6):
        put(tb([[1.0 + .13 * k, F + .17, -3.15], [1.0 + .13 * k, F + .17, -4.35]], .068, 9), "#ffd36b" if k % 2 else W)
    put(pill((1.33, F + .24, -4.30), (.38, .07, .13), .7), HOT)
    # pink spiral slide
    s = np.linspace(0, 1, 90); th = 2.6 + s * 6.9; ctr = np.array([-2.75, 0, -4.45]); r = .62 + .10 * s
    c = ctr + np.stack([np.sin(th) * r, 2.55 * (1 - s) ** 1.05 + .10, np.cos(th) * r], 1); tg = np.gradient(c, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]
    sd = np.cross([0, 1, 0], tg); sd /= np.linalg.norm(sd, axis=1)[:, None]; up = np.cross(tg, sd); b = np.linspace(0, np.pi, 12)
    P = (c[:, None] + sd[:, None] * (np.cos(b) * .27)[None, :, None] - up[:, None] * (np.sin(b) * .23)[None, :, None]).reshape(-1, 3); put(both((P, grid_tris(90, 12))), HOT)
    for sg in (1, -1):
        put(tb(c + sd * .27 * sg, .032, 7), W)
    put(tb([ctr + [0, F, 0], ctr + [0, 3.3, 0]], .07, 12), W); put(puffy(star2d(.22) + ctr + [0, 3.5, 0], .06), GOLD, "gold")
    for k in range(9):
        put(tb([ctr + [-.55, F + .30 * k, -.62], ctr + [-.15, F + .30 * k, -.78]], .022, 6), W)
    for o in ((-.55, -.62), (-.15, -.78)):
        put(tb([ctr + [o[0], F, o[1]], ctr + [o[0], 3.1, o[1]]], .030, 7), W)
    # dream house facade, right
    H0, yh = (4.55, F, -3.6), -.85
    put(box(4.2, 5.2, .3, (0, 2.6, -.15)), "#ffb3d2", at=H0, yaw=yh)
    for x in (-1.45, 0, 1.45):
        for y, hh in ((.1, 1.9), (2.75, 1.7)):
            a = np.linspace(0, np.pi, 12); ol = np.concatenate([[[-.45, 0]], np.stack([-np.cos(a) * .45, hh * .74 + np.sin(a) * hh * .26], 1), [[.45, 0]]]); o3 = np.c_[ol, 0 * ol[:, 0]] + [x, y, .015]; n = len(o3)
            put((np.r_[o3, [[x, y + hh * .4, .015]]], np.stack([np.arange(n), (np.arange(n) + 1) % n, np.full(n, n)], 1)[:, ::-1]), "#cfeaff" if x else "#ffe6c0", at=H0, yaw=yh)
            put(tb(o3 + [0, 0, .02], .055, 7, True), W, at=H0, yaw=yh); put(tb([[x, y, .04], [x, y + hh * .98, .04]], .02, 5), W, at=H0, yaw=yh)
            for q in (.33, .62):
                put(tb([[x - .43, y + hh * q, .04], [x + .43, y + hh * q, .04]], .016, 5), W, at=H0, yaw=yh)
            if y > 1:
                put(pelmet_awning(x, y + hh + .02), HOT, at=H0, yaw=yh)
    put(box(4.3, .14, 1.0, (0, 2.52, .45), .02), W, at=H0, yaw=yh)
    for x in np.linspace(-2.05, 2.05, 19):
        put(lathe([(.04, 0), (.022, .05), (.042, .20), (.022, .38), (.035, .46)], 10), W, at=tuple(np.array(H0) + [x * np.cos(yh) + .88 * np.sin(yh), 2.59, -x * np.sin(yh) + .88 * np.cos(yh)]))
    put(tb([[-2.12, 3.08, .88], [2.12, 3.08, .88]], .045, 8), W, at=H0, yaw=yh)
    for x in (-2.0, -.7, .7, 2.0):
        put(lathe([(.16, 0), (.16, .08), (.11, .14), (.10, 2.25), (.15, 2.33), (.15, 2.45)], 24, 12, .08, .15, 2.2), W, at=tuple(np.array(H0) + [x * np.cos(yh) + .80 * np.sin(yh), 0, -x * np.sin(yh) + .80 * np.cos(yh)]))
    for k in range(26):
        x = -2.05 + 4.1 * k / 25; p = np.array(H0) + [x * np.cos(yh) + .98 * np.sin(yh), 2.64 + .06 * np.sin(k * 2), -x * np.sin(yh) + .98 * np.cos(yh)]; put(sphere(p, .10, 7, 5), "#6fb887"); rose(p + [-.03, .05, .06], .06, [HOT, W, "#ffb0d0"][k % 3])
    put(box(4.6, .16, .7, (0, 5.2, .05), .03), W, at=H0, yaw=yh)
    # striped cabana, left, with curtains and cushions
    K, yk = (-4.15, F, -2.35), .75
    for x in (-.85, .85):
        for z in (-.6, .6):
            put(tb([[x, 0, z], [x, 2.25, z]], .035, 8), W, at=K, yaw=yk)
    for k in range(12):
        x = -.9 + .15 * k; P = np.array([[x, 2.25, .68], [x + .15, 2.25, .68], [(x + .15) * .12, 2.95, 0], [x * .12, 2.95, 0]]); put(both((P, np.array([[0, 1, 2], [0, 2, 3]]))), HOT if k % 2 else W, at=K, yaw=yk); a = np.linspace(np.pi, 2 * np.pi, 9)
        put(both((np.r_[np.c_[x + .075 + .075 * np.cos(a), 2.25 + .13 * np.sin(a), 0 * a + .685], [[x + .075, 2.25, .685]]], np.array([[j, j + 1, 9] for j in range(8)]))), HOT if k % 2 else W, at=K, yaw=yk)
    put(sphere((0, 2.98, 0), .06, 10, 7), GOLD, "gold", at=K, yaw=yk)
    for x in (-.80, .80):
        curtain(tuple(np.array(K) + [x * np.cos(yk) + .58 * np.sin(yk), 0, -x * np.sin(yk) + .58 * np.cos(yk)]), np.sign(x) * .05, np.sign(x) * -.38, .03, 2.2, PALE, yk, True, 4)
    put(box(1.6, .30, 1.0, (0, .15, 0), .03), W, at=K, yaw=yk); put(pill((0, .38, 0), (.78, .11, .50), .3), PK, at=K, yaw=yk)
    for x, cc in ((-.5, "#ffd36b"), (0, HOT), (.5, MINT)):
        put(pill((x, .62, -.25), (.22, .19, .09), .5), cc, at=K, yaw=yk)
    # lounger with towel, parasol, drinks trolley
    G, yg = (2.35, F, -1.75), -.55
    for x in (-.30, .30):
        put(tb([[x, .28, .75], [x, .28, -.25], [x, .72, -.75]], .028, 8), W, at=G, yaw=yg)
        for z in (.6, -.2):
            put(tb([[x, .28, z], [x, 0, z]], .024, 7), W, at=G, yaw=yg)
    for k, (z, y) in enumerate(zip(np.r_[np.linspace(.70, -.22, 9), np.linspace(-.32, -.72, 5)], np.r_[np.full(9, .33), np.linspace(.40, .74, 5)])):
        put(tb([[-.30, y, z], [.30, y, z]], .058, 8), HOT if k % 2 else W, at=G, yaw=yg)
    put(pill((0, .82, -.70), (.24, .09, .07), .6), "#ffd36b", at=G, yaw=yg)
    U = np.array([3.15, F, -2.15]); put(tb([U, U + [-.10, 2.3, 0]], .028, 8), W); n = 12
    for k in range(n):
        a = np.linspace(k, k + 1, 5) * 2 * np.pi / n; s = np.linspace(0, 1, 7); rr = 1.05 * np.sin(s * 1.35) / np.sin(1.35)
        P = np.stack([np.sin(a)[:, None] * rr, np.tile(.48 * np.cos(s * 1.35) - .10, (5, 1)), np.cos(a)[:, None] * rr], -1).reshape(-1, 3); put(both((P, grid_tris(5, 7))), HOT if k % 2 else W, at=U + [-.10, 2.05, 0])
    # terracotta pots of flowers, surfboards against the wall, steps of lanterns
    for k, (x, z, r) in enumerate(((-1.95, -2.05, .20), (-2.35, -1.65, .16), (1.55, -2.2, .16), (-3.1, -1.25, .22), (3.35, -1.05, .20))):
        put(lathe([(0, 0), (r * .7, 0), (r, r * 1.5), (r * 1.12, r * 1.5), (r * 1.12, r * 1.75), (r * .9, r * 1.75)], 22), [PK, W, HOT, W, PK][k], at=(x, F, z)); g = np.random.default_rng(k)
        for j in range(16):
            a, q = j * 2.4, r * 1.25 * np.sqrt(j / 16); p = np.array([x + np.sin(a) * q, F + r * 2.1 + (1 - j / 16) * r * 1.1, z + np.cos(a) * q]); put(sphere(p - [0, .03, 0], r * .42, 7, 5), "#5fae7c"); rose(p + [0, .05, .02], r * .38, [[HOT, "#ffb0d0"], ["#ffd36b", W], ["#ff8a7a", PALE], [HOT, W], ["#c9a8ff", W]][k][j % 2])
    palm((-3.55, F, -3.75), 3.6, .55, "matte", 1.25, seed=3); palm((2.0, F, -5.9), 4.1, -.7, "matte", 1.35, seed=5); palm((-1.6, F, -6.1), 3.3, .5, "matte", 1.2, seed=9)
    # low garden wall, then the bay
    for x in np.arange(-6, 6.1, .26):
        put(lathe([(.075, 0), (.045, .05), (.07, .18), (.04, .36), (.06, .44)], 10), W, at=(x, F, -6.3))
    put(box(12.4, .09, .26, (0, F + .48, -6.3), .02), W); put(box(12.4, .08, .26, (0, F + .02, -6.3)), PALE)
    put((np.array([[-30, -1.6, -8], [30, -1.6, -8], [30, -1.6, -36], [-30, -1.6, -36]], float), np.array([[0, 1, 2], [0, 2, 3]])), "#46c4dc", "far")
    for k, (x, z, w_) in enumerate(((-12, -24, 5), (-6.5, -28, 4), (10, -25, 6), (16, -27, 5))):
        put(sphere((x, -1.7, z), 1, 24, 12, (w_, 2.2 + k % 2, 2)), ["#a8d8a0", "#8fc8a8"][k % 2], "far")
    for k in range(13):
        x = [-14, -12.4, -11, -9.4, -7.4, -5.6, 6.6, 8.2, 9.8, 11.4, 13, 14.8, 5.2][k]; house((x, -1.4 + 1.5 * np.exp(-((abs(x) - 11.5) / 3) ** 2), -21 - (k % 3)), 1.25, 1.3 + .5 * (k % 3), [PALE, "#fff0c0", MINT, "#ffc0d8", SKY, W][k % 6], [HOT, "#ff9a7a", PK, DEEP][k % 4])
    for x, z, sc in ((-2.0, -18, 1.), (3.0, -22, 1.2)):  # sailing boats
        put(pill((x, -1.45, z), (.55 * sc, .16, .2), .7), W, "far"); put(both((np.array([[x, -1.2, z], [x + .5 * sc, -1.2, z], [x, .5 * sc, z]]), np.array([[0, 1, 2]])), True), HOT, "far"); put(both((np.array([[x - .06, -1.2, z], [x - .06, .3 * sc, z], [x - .42 * sc, -1.2, z]]), np.array([[0, 1, 2]])), True), W, "far")
    cloud((-9, 5.4, -28), 2.0, seed=4); cloud((8, 6.4, -30), 2.4, seed=5); cloud((0, 7.4, -31), 1.8, seed=6)
    dais("#fff0f0", PALE)
    return [("AREA", (-5.5, 6.5, 3.5), .8, 700, (1, .92, .80), 2.5)], [((-3.5, 5.0, 2.5), 900, (1, .92, .80), .6), ((2, 3.5, 2.5), 200, (1, .85, .88), .9)]


def pelmet_awning(x, y):
    a = np.linspace(-.55, .55, 14); s = np.linspace(0, 1, 6); P = np.stack([x + np.repeat(a[:, None], 6, 1), y + .10 - .34 * np.sin(s * 1.4)[None] * np.ones((14, 1)), .04 + .42 * (1 - np.cos(s * 1.4))[None] * np.ones((14, 1)) + .10 * s], -1).reshape(-1, 3)
    return both((P, grid_tris(14, 6)))


# ---------------------------------------------------------------- premiere night
def premiere():
    Z = -5.0; NV, PL, CR = "#3c1c5c", "#6a2f86", "#ffe9d8"
    # theatre: stepped facade with fins, marquee and doors
    for w, h, z, c in ((9.6, 3.4, -.2, PL), (6.4, 4.6, -.05, "#8a3a98"), (3.7, 6.0, .10, "#b8489e")):
        put(box(w, h, .4, (0, h / 2 + F, Z + z)), c); put(box(w + .16, .12, .5, (0, h + F, Z + z), .02), GOLD, "gold")
    for x in (-3.0, -2.4, 2.4, 3.0, -4.2, 4.2):
        h = 5.0 if abs(x) < 3 else 4.1 if abs(x) < 4 else 3.0; put(box(.16, h, .24, (x, h / 2 + F, Z + .26), .03), PK); put(tb([[x, F + .4, Z + .41], [x, F + h - .1, Z + .41]], .022, 6), "#ff8ac4", "glow"); put(sphere((x, h + F + .06, Z + .28), .10, 10, 7), GOLD, "gold")
    # sunburst with a star over the marquee
    for k, a in enumerate(np.linspace(-1.25, 1.25, 13)):
        L = 1.35 if k % 2 == 0 else 1.0; put(tb([[np.sin(a) * .42, 4.35 + np.cos(a) * .42, Z + .36], [np.sin(a) * L, 4.35 + np.cos(a) * L, Z + .36]], .030, 6), "#ffd48a" if k % 2 == 0 else "#ff7ab8", "glow")
    put(puffy(star2d(.40) + [0, 4.40, Z + .38], .12), GOLD, "gold"); put(tb(star2d(.43) + [0, 4.40, Z + .38], .022, 6, True), "#fff0cc", "glow")
    M = F + 2.75; put(pill((0, M + .20, Z + .95), (2.35, .40, .85), .16, n=80, m=16), HOT); put(pill((0, M + .20, Z + 1.02), (2.22, .27, .83), .16, n=80, m=12), CR)
    f = lambda v: np.sign(v) * np.abs(v) ** .16
    for y in (M - .13, M + .53):
        for a in np.linspace(.05, np.pi - .05, 46):
            put(sphere((f(np.cos(a)) * 2.38, y, Z + .95 + f(np.sin(a)) * .87), .036, 8, 6), "#ffe6b0", "glow")
    for k in range(-3, 4):  # a row of symbols instead of a title
        o = [heart2d(.17), star2d(.21)][k % 2]; put(puffy(o + [k * .58, M + .20, Z + 1.84], .04), HOT if k % 2 == 0 else "#8d5be0")
    for i in range(9):
        for j in range(3):
            put(sphere((-1.9 + .475 * i, M - .205, Z + .45 + .4 * j), .035, 8, 5), "#ffe6b0", "glow")
    for x in (-.95, 0, .95):  # gold doors with porthole hearts
        put(box(.88, 2.05, .08, (x, 1.03 + F, Z + .34), .01), "#a82a6c"); frame(.80, 1.95, .022, GOLD, (x, F + .05, Z + .39), 0, "gold"); [frame(.56, h_, .014, GOLD, (x, F + y_, Z + .39), 0, "gold") for y_, h_ in ((.20, .55), (.92, .98))]; put(puffy(heart2d(.13) + [x, F + 1.45, Z + .39], .03), GOLD, "gold"); put(tb([[x + .30, F + .8, Z + .43], [x + .30, F + 1.15, Z + .43]], .018, 6), GOLD, "gold")
    for s in (1, -1):  # poster cases with bulbs and drawn gowns
        for j, x in enumerate((1.95, 3.35)):
            at = (s * x, F + .45, Z + .30 - .12 * j); put(plane(.86, 1.45, (0, 0, .02)), ["#ffd9e8", "#c9a8ff"][j], at=at); frame(.90, 1.49, .045, GOLD, (at[0], at[1] - .02, at[2] + .03), 0, "gold", 9)
            gown((at[0], at[1] + 1.18, at[2] + .10), HOT if j == 0 else W, PK if j == 0 else "#ffe9a8", 0, .95, .27, .07, False); put(sphere((at[0], at[1] + 1.24, at[2] + .09), .055, 10, 7), "#f0c0a0"); put(sphere((at[0], at[1] + 1.27, at[2] + .075), .068, 10, 7), ["#7a3a20", "#ffd36b"][j])
            for b in np.linspace(-.42, .42, 6):
                put(sphere((at[0] + b, at[1] + 1.54, at[2] + .06), .026, 7, 5), "#ffe6b0", "glow")
    # carpet from the doors, over the steps, past the dais
    for y, z, w in ((.06, .85, 3.3), (.12, .60, 3.0)):
        put(box(w, .12, 1.0, (0, F + y, Z + z), .01), IV)
    k = np.linspace(0, 1, 30); z = Z + .5 + (4.0 - Z - .5) * k; y = np.where(z < Z + 1.10, F + .19, np.where(z < Z + 1.35, F + .13, F + .012)); P = np.stack([np.repeat(np.array([-1.15, 1.15])[:, None], 30, 1), np.repeat(y[None], 2, 0), np.repeat(z[None], 2, 0)], -1).reshape(-1, 3)
    q = (P, grid_tris(2, 30)); nn = np.cross(P[q[1][0, 1]] - P[q[1][0, 0]], P[q[1][0, 2]] - P[q[1][0, 0]])[1]; put(q if nn > 0 else inside_out(q), HOT)
    # rope posts
    for s in (1, -1):
        zs = [Z + 1.75, Z + 2.55, Z + 3.30]; pr = None
        for z in zs:
            x = s * (1.42 + .16 * (z - zs[0])); put(lathe([(0, 0), (.15, 0), (.15, .02), (.03, .05), (.022, .10), (.022, .82), (.04, .85), (.05, .90), (.03, .95), (0, .96)], 20), GOLD, "gold", at=(x, F, z)); c = np.array([x, F + .84, z])
            if pr is not None:
                put(tb(swag(pr, c, .20, 0, 16), .028, 8), DEEP)
            pr = c
        # flashing press cameras on tripods
        for j, (x, z, yw) in enumerate(((2.15, -2.35, -.55), (2.75, -1.75, -.85), (2.55, -3.15, -.45))):
            at = (s * x, F, z); yw = s * yw; hh = 1.15 + .12 * (j % 2)
            for a in (0, 2.1, 4.2):
                put(tb([[0, hh, 0], [np.sin(a) * .28, 0, np.cos(a) * .28]], .016, 6), "#2a2030", at=at, yaw=yw)
            put(box(.26, .18, .14, (0, hh + .10, 0), .02), "#2a2030" if j != 1 else W, at=at, yaw=yw); put(tb([[0, hh + .10, .07], [0, hh + .10, .19]], .065, 14), PK, at=at, yaw=yw); put(sphere((0, hh + .10, .185), .052, 12, 8, (1, 1, .4)), "#cfe8ff", "glass", at=at, yaw=yw)
            put(tb([[.0, hh + .20, 0], [0, hh + .30, 0]], .016, 6), "#2a2030", at=at, yaw=yw); put(sphere((0, hh + .36, 0), .10, 14, 8, (1, 1, .35)), "#e8e4f0", "gold", at=at, yaw=yw); put(sphere((0, hh + .36, .045), .045, 10, 7), "#fff8ff", "glow", at=at, yaw=yw)
    # long pink limousine, right
    L, yl = (3.95, F, -2.95), -1.02
    put(pill((0, .42, 0), (1.95, .25, .52), .28, n=56, m=14), PK, at=L, yaw=yl); put(pill((-.15, .80, 0), (1.30, .25, .45), .35, .12, n=56, m=12), PK, at=L, yaw=yl); put(pill((-.15, .80, 0), (1.22, .185, .462), .30, .10, n=56, m=10), "#4a3a68", at=L, yaw=yl)
    for x in (-1.0, -.45, .10, .65):
        put(box(.05, .40, .95, (x, .80, 0), .01), PK, at=L, yaw=yl)
    put(box(3.9, .035, 1.06, (0, .40, 0), .01), "#f0ecf4", "gold", at=L, yaw=yl)
    for x in (-1.25, 1.25):
        for z in (-.50, .50):
            a = AX(26); put(tb(np.stack([x + np.sin(a) * .19, .20 + np.cos(a) * .19, 0 * a + z], 1), .075, 9, True), "#2a2030", at=L, yaw=yl); put(sphere((x, .20, z), .15, 14, 7, (1, 1, .35)), "#f0ecf4", "gold", at=L, yaw=yl)
    for z in (-.35, .35):
        put(sphere((-1.92, .46, z), .085, 12, 7, (.5, 1, 1)), "#fff0cc", "glow", at=L, yaw=yl)
    put(puffy(heart2d(.10) + [-1.55, .72, 0], .03), GOLD, "gold", at=L, yaw=yl)
    # searchlight and giant award, left
    A = (-3.75, F, -2.65); put(lathe([(0, 0), (.42, 0), (.42, .12), (.34, .14), (.34, .34), (.28, .36), (.13, .42), (.08, .60), (.05, .95), (0, .96)], 32), GOLD, "gold", at=A); a = AX(40); put(tb(np.stack([np.sin(a) * .34, 1.30 + np.cos(a) * .34, 0 * a], 1), .035, 8, True), GOLD, "gold", at=A, yaw=.5); put(puffy(star2d(.46) + [0, 1.32, .0], .14), GOLD, "gold", at=A, yaw=.5); put(inside_out(puffy(star2d(.46) + [0, 1.32, 0], -.14)), GOLD, "gold", at=A, yaw=.5); put(lathe([(.345, .16), (.352, .24), (.345, .32)], 32), HOT, at=A)
    for x, z in ((-4.7, -3.5), (3.1, -3.9)):
        at = (x, F, z); put(lathe([(0, 0), (.24, 0), (.24, .08), (.08, .12), (.06, .40), (0, .40)], 20), "#2a2030", at=at); put(tb([[0, .42, 0], [.10, .85, -.05]], .22, 18), PL, at=at); put(sphere((.11, .88, -.05), .205, 14, 8, (1, .25, 1)), "#ffe9f8", "glow", at=at)
    # palms with string lights
    for k, (x, z, h, l) in enumerate(((-3.0, -3.9, 3.7, -.5), (3.55, -4.2, 3.9, .45))):
        palm((x, F, z), h, l, "matte", 1.15, seed=k + 20, green="#3f8f72"); s = np.linspace(0, 1, 44); r = .115 - .03 * s
        for q in s:
            put(sphere((x + l * q ** 1.7 + np.sin(q * 46) * (.115 - .03 * q), F + h * q * .95, z + np.cos(q * 46) * (.115 - .03 * q)), .017, 5, 4), "#ffd9a0", "glow")
    # city hills and lit towers behind
    g = np.random.default_rng(3); hills(-22, ["#3a2470"], 5, -.6, 1.6)
    for k in range(46):
        x, z = g.uniform(-16, 16), g.uniform(-25, -13); w, h = g.uniform(.9, 1.9), g.uniform(2, 8.5) * (.75 + .4 * np.exp(-((abs(x) - 6) / 4) ** 2)); put(box(w, h + 4, w, (x, h / 2 - 2, z)), ["#4a2a80", "#5c3494", "#3a2470", "#6e3a9c"][k % 4], "far")
        for _ in range(int(h * 3.4)):
            put(box(.11, .15, .02, (x + g.integers(-3, 4) * w / 8, h - .25 - g.integers(0, int(h / .3) + 1) * .3, z + w / 2 + .01)), ["#ffe08a", "#ff9ad0", "#ffc8e8", "#fff3c8"][g.integers(4)], "glow")
    # string lights overhead
    for s in (1, -1):
        for a, b in (((s * 4.6, 3.6, -3.2), (s * 1.6, 3.9, Z + 1.0)), ((s * 4.6, 3.6, -3.2), (s * 3.4, 3.2, .8))):
            c = swag(a, b, .32, 0, 18); put(tb(c, .008, 4), "#2a2030"); [put(sphere(q - [0, .05, 0], .034, 7, 5), ["#ffe6b0", "#ff9ad0"][j % 2], "glow") for j, q in enumerate(c[1:-1])]
    dais("#ffdcea", PALE)
    return [], [((0, 2.2, Z + 1.3), 95, (1, .80, .55), .5), ((0, 3.4, 1.4), 330, (1, .80, .90), .8), ((-3.0, 2.6, -2.4), 70, (1, .45, .72), .4), ((3.2, 2.6, -1.9), 80, (1, .62, .80), .4), ((-1.9, 4.6, Z + 1.5), 60, (1, .55, .80), .3), ((1.9, 4.6, Z + 1.5), 60, (1, .55, .80), .3), ((-4.3, 1.4, -3.6), 30, (.85, .65, 1), .3)]


DAY = {"toward": (-.55, .62, .56), "shade": (.62, .60, .72), "light": (.52, .48, .40), "haze": (.80, .88, .96), "amount": .55, "below": 2.4}
ROOMS = {
    "bedroom": dict(build=bedroom, floor="#ffd6e4", world=((1, .86, .92), .55), far=DAY),
    "closet": dict(build=closet, floor="#ffdce8", world=((1, .82, .90), .55), far=DAY),
    "terrace": dict(build=terrace, floor="#ffd8d8", world=((.75, .88, 1), 1.0), far=DAY),
    "premiere": dict(build=premiere, floor="#7a3a80", world=((.42, .22, .58), .7)),
}
if __name__ == "__main__":
    r = sys.argv[1]; sets.main(f"glamour-{r}", int(sys.argv[2]) if len(sys.argv) > 2 else 48, **ROOMS[r])
