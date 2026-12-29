"""Galaxy World, part two: Meteor Rock, Aurora Royals and Little Green Friends."""
from atelier import *
from galaxy import HT, IR, PS, arms, lathe_z, loop, orbit, planet_ring, round_arm, round_leg, saturn, shard, stuck
from monster import T, W1, at, cut_, lathe_, leg_marks
from spooky import cut, moon2d


def cracks(y0, y1, half, n=5, seed=1, step=.026, fork=.55):
    """Lightning-shaped cracks as (x, y) paths on the front."""
    g = np.random.default_rng(seed); out = []
    for i in range(n):
        x = half * (2 * (i + .5) / n - 1) + g.normal(0, .006); y = y1; p = [(x, y)]; sg = 1
        while y < y0: y += step * g.uniform(.7, 1.2); x += sg * g.uniform(.008, .020); sg = -sg; p.append((x, min(y, y0)))
        out.append(p)
        for q in p[1:-1]:
            if g.uniform() < fork: s = g.choice([-1, 1]); out.append([q, (q[0] + s * .014, q[1] + .010), (q[0] + s * .024, q[1] + .004)])
    return out


def cracked(name, paths, r, zone=1, out=.0080, kind="glow"):
    P = []
    for p in paths:
        q = np.array([at(np.interp(u, np.linspace(0, 1, len(p)), [a[0] for a in p]), np.interp(u, np.linspace(0, 1, len(p)), [a[1] for a in p]), out) for u in np.linspace(0, 1, 6 * len(p))]); q = q[np.isfinite(q).all(1)]
        if len(q) > 4: P.append(tube(q, r * np.sin(np.linspace(.35, np.pi - .25, len(q))) ** .6, 6)[:2])
    return sewn(name, P, kind, zone)


def split(n, seed, v0=.10, v1=1.0, wide=9.0):
    """The same kind of cracks for a skirt, climbing from the hem: paths of (degrees, v)."""
    g = np.random.default_rng(seed); out = []
    for i in range(n):
        d, v = 360 * (i + .5) / n + g.normal(0, 4), v1; top = v0 + (v1 - v0) * g.uniform(0, .55); A, B_ = [d], [v]; sg = g.choice([-1, 1])
        while v > top: v -= g.uniform(.05, .10); d += sg * g.uniform(.4, 1) * wide * (.4 + v); sg = -sg; A.append(d); B_.append(max(v, top))
        out.append((A, B_)); 
        for a, b in list(zip(A, B_))[1:-1]:
            if g.uniform() < .5: s = g.choice([-1, 1]); out.append(([a, a + s * wide * .7, a + s * wide * 1.3], [b, b - .02, b + .03]))
    f = lambda p: (np.interp(np.linspace(0, 1, 5 * len(p[0])), np.linspace(0, 1, len(p[0])), p[0]), np.interp(np.linspace(0, 1, 5 * len(p[1])), np.linspace(0, 1, len(p[1])), p[1])); return [f(p) for p in out]


def stone(c, r, seed=0, sq=(1, 1, 1)):
    """A lump of asteroid with flat faces."""
    p, t = sphere((0, 0, 0), 1, 9, 6); g = np.random.default_rng(seed); u, inv = np.unique(np.round(p, 5), axis=0, return_inverse=True); p = (u * g.uniform(.82, 1.14, len(u))[:, None])[inv.ravel()] * r * np.array(sq) + np.asarray(c); q = p[np.asarray(t)].reshape(-1, 3); return q, np.arange(len(q)).reshape(-1, 3)


def spikes(p, n, idx, L, r, tilt=(0, .3, 0)): return [shard(p[i] - n[i] * .004, n[i] + np.array(tilt), L(k), r(k), 5, .55, .75, i) for k, i in enumerate(idx)]


# ================================================================ METEOR ROCK
@garment("molten-dress")
def _():
    b = body(halter(.116, .06, .26, 1.24, dw=.05), 1.070, off=.0066); sk = skirt("skirt", "leather", 1.085, .640, .070, folds=7, fold=.012, rows=30, n=190, zone=0, power=.9, legs=.65, clear=.009, sway=.35, lift=lambda a, t: .034 * smooth(.6, 1, t) * (np.abs(((a * 7 / np.pi) % 2) - 1) * 2 - 1)); on(b, sk); c = Cloth(sk); q, n = ring_points(lambda a: 1.082 - .012 * np.cos(a), 150, off=.0145)
    return [b.mesh("bodice", "leather", 0), sk] + edges(b, .0030, "glow", 1) + [cracked("cracks", cracks(1.330, 1.105, .085, 5, 3), .0030), c.lines("lava", split(15, 5), .0040, "glow", 1), piping("hem", hem_ring(sk), .0042, "glow", 1), finish("belt", *tube(q, .0100, 9, closed=True, flat=.3, up=n)[:2], "leather", 0), sewn("shards", spikes(q, n, (0, 5, 145, 10, 140, 16, 134), lambda k: (.040, .034, .034, .026, .026, .018, .018)[k], lambda k: (.010, .008, .008, .007, .007, .005, .005)[k], (0, .9, 0)), "gem", 2)], {"arms": 8, "hide": [torso(.72, 1.22)]}


@garment("eruption-corset")
def _():
    b = body(sweetheart(1.300, .036, .035), 1.050, dip=.05, off=.0072, bridge=60); on(b); nk = neckline(b); L = nk["p"]; m = len(L); idx = [i for i in range(0, m, max(m // 34, 1)) if L[i][2] > .02]; P = [shard(L[i] - nk["n"][i] * .003 + [0, -.010, 0], nk["n"][i] * .55 + [0, 1.0, 0], .026 + .016 * ((k * .618) % 1), .0070, 5, .5, .8, k) for k, i in enumerate(idx)]
    return [b.mesh("corset", "leather", 0), cracked("cracks", cracks(1.285, 1.070, .088, 6, 8), .0030), sewn("crystals", P, "gem", 2), sewn("straps", [shoulder_strap(s, .084, r=.0040) for s in (1, -1)], "leather", 0)] + [piping("hem", l, .0034, "glow", 1) for l in b.loops() if l["p"][:, 1].mean() < 1.15], {"hide": [torso(1.10, 1.25)]}


@garment("crater-mini")
def _():
    sk = skirt("skirt", "leather", 1.050, .770, .050, folds=5, fold=.006, rows=26, n=190, zone=0, power=.9, legs=.65, clear=.011, sway=.25, lift=lambda a, t: .030 * smooth(.6, 1, t) * (np.abs(((a * 6 / np.pi) % 2) - 1) * 2 - 1)); on(sk); c = Cloth(sk); spots = [(20, .42), (-28, .62), (58, .70), (105, .45), (150, .68), (195, .40), (240, .66), (285, .44), (322, .30)]; r = lambda i: .015 + .011 * ((i * .618) % 1)
    return [sk] + belt(1.046, .0130, "leather", 0, .0150, False) + [piping("hem", hem_ring(sk), .0040, "glow", 1), c.sew("craters", spots, lambda q, m, i: put([tube(circle(r(i), 26), r(i) * .24, 7, closed=True)[:2]], q + m * .002, m), "leather", 0), c.sew("lava", spots, lambda q, m, i: put([sphere((0, 0, 0), r(i) * .86, 18, 10, (1, 1, .12))], q + m * .002, m), "glow", 1), sewn("buckle", [shard(at(x, 1.030, .020), (x * 8, 1, .25), h, .0075, 5, .5, .8, x * 99) for x, h in ((0, .042), (.013, .030), (-.013, .032))], "gem", 2)], {"arms": 6, "hide": [torso(.82, 1.02)]}


@garment("shard-jacket")
def _():
    b = Shell(above(1.110), jacket_open(.012, .046), scoop(.080, .055, .022), arms_to(1.74), offset=lambda x, y, z, a: .0150 + .003 * smooth(0, 1.5, a), relax=18, thick=.005, bridge=70).drape(.03, gravity=.7, frames=16, bend=5.0, stiff=18, gap=.0115); on(b); big_ = max(b.loops(), key=lambda l: len(l["p"])); col, e = lapels(b, "leather", 0, 1.32, .016, .050, .040); P = []
    for s in (1,):
        for k, (t, a, h, r) in enumerate(((-.16, -10, .066, .0125), (-.02, 18, .078, .0140), (.02, -30, .060, .0115), (.13, 4, .052, .0110), (.12, 48, .040, .0090), (-.10, 44, .042, .0090), (.14, -44, .040, .0085), (.26, 22, .030, .0075))): c, d = on_arm(t, a, .0120); P.append(shard(c, d * .9 + [.35, .55, 0], h, r, 6, .45, .8, k))
    w = lambda m: skin_near(np.tile(m[0].mean(0), (len(m[0]), 1)), 20, soft=.05); m = merge(P); return [b.mesh("jacket", "leather", 0), piping("edge", big_, .0044, "glow", 1)] + col + [piping("cuff", l, .0044, "glow", 1) for l in sleeves_of(b)] + pair([finish("shards", *m, "gem", 2, w=w(m), torso=False, arm=0.0)]) + pair([arms("lines", [tube(np.array([on_arm(t, 60 + 24 * (abs(((t * 7) % 2) - 1) - .5), .0215)[0] for t in np.linspace(.45, 1.60, 60)]), .0030, 6)[:2]], "glow", 1)]), {"hide": [sleeve(.05, 1.67), {"y": [1.15, 1.33], "arm": [-9, .05], "back": 1}]}


@garment("meteor-boots")
def _():
    L, ms, ex, r_ = boot("leather", 0, .400, .26, .044, (.030, .034), ("leather", 0), .006, .007, cuff=(.0048, "glow", 1)); g = np.random.default_rng(4); P = []
    for a0 in (.1, 1.5, -1.3, 2.9): y, a, sg = .09, a0, 1; A_ = [(y, a)]; [A_.append((A_[-1][0] + g.uniform(.022, .036), a0 + s * g.uniform(.12, .30))) for s in (1, -1, 1, -1, 1, -1, 1, -1)]; k = np.linspace(0, 1, 60); y_, a_ = np.interp(k, np.linspace(0, 1, 9), [q[0] for q in A_]), np.interp(k, np.linspace(0, 1, 9), [q[1] for q in A_]); P.append(tube(np.array([on_shin(u, v, .0125)[0] for u, v in zip(y_, a_)]), .0032 * np.sin(np.linspace(.4, np.pi - .15, 60)) ** .6, 6)[:2])
    S = [shard(on_shin(y, 1.571, .006)[0], on_shin(y, 1.571, 0)[1] + [0, .8, 0], h, h * .19, 6, .5, .8, y * 50) for y, h in ((.355, .046), (.315, .038), (.278, .030))]; return pair(ms + [piece("lava", *merge(P), "glow", 1), piece("shards", *merge(S), "gem", 2), piece("light", *L.sole(lambda u: .016, wide=.0052, ytop=-.012), "glow", 1)]), ex


@garment("asteroid-bag")
def _():
    c = (0, -.078, 0); a = loop(9); return slung([("rock", shift([stone((0, 0, 0), .066, 7, (1.1, .92, .72))], c), "leather", 0), ("lava", shift([tube((np.array([[-.052, .012, .030], [-.026, -.008, .046], [-.008, .014, .050], [.014, -.010, .050], [.034, .010, .041], [.056, -.004, .024]]) * [1.02, 1.02, 1.22]), np.array([.0012, .0034, .0040, .0040, .0032, .0010]), 6)[:2], tube((np.array([[-.008, .014, .050], [-.002, .034, .043], [.012, .048, .030]]) * [1.02, 1.02, 1.22]), np.array([.0036, .0028, .0010]), 6)[:2], tube((np.array([[.014, -.010, .050], [.010, -.032, .043], [.024, -.050, .026]]) * [1.02, 1.02, 1.22]), np.array([.0036, .0028, .0010]), 6)[:2]], c), "glow", 1), ("crystals", shift([shard((x, .048, z), (x * 6, 1, z * 5), h, h * .20, 6, .45, .8, x * 80) for x, z, h in ((0, 0, .044), (.018, .010, .032), (-.020, .006, .036), (.006, .022, .024))], c), "gem", 2)], .125, .0030, .036, ("leather", 0))


@garment("shard-choker")
def _():
    on(); q, n = collar(1.488, .0050); m = len(q); f = [i % m for i in range(-26, 27, 2)]; f = [i for i in f if q[i][2] > 0]; return [finish("band", *tube(q, .0098, 8, closed=True, flat=.24, up=n)[:2], "leather", 0, w="neck"), finish("line", *tube(q + n * .0028, .0022, 6, closed=True)[:2], "glow", 1, w="neck"), finish("shards", *merge([shard(q[i] + n[i] * .001, n[i] * .55 + [0, -1.0, 0], .020 + .030 * np.exp(-(q[i][0] / .022) ** 2), .0052 + .0025 * np.exp(-(q[i][0] / .02) ** 2), 5, .5, .8, i) for i in f]), "gem", 2, w="neck")], NO


@garment("lava-tights")
def _():
    sh = Shell(below(1.02), legs_only, offset=.0016, relax=1, thick=0); g = np.random.default_rng(12); P = []
    for a0 in np.arange(5) * PI2 / 5: y = .075; A_ = [(y, a0)]; s = 1; [A_.append((A_[-1][0] + g.uniform(.030, .055), a0 + (-1) ** i * g.uniform(.10, .34))) for i in range(9)]; k = np.linspace(0, 1, 70); P.append(tube(np.array([on_shin(min(u, .47), v, .0030)[0] for u, v in zip(np.interp(k, np.linspace(0, 1, 10), [q[0] for q in A_]), np.interp(k, np.linspace(0, 1, 10), [q[1] for q in A_]))]), .0019 * np.sin(np.linspace(.3, np.pi - .1, 70)) ** .6, 5)[:2])
    m = merge(P); return [sh.mesh("tights", "stocking", 0, hem=False)] + pair([piece("lava", *m, "glow", 1, w=skin_near(m[0]))]), NO


@garment("shard-earrings")
def _():
    return ear([("shards", [shard((0, -.010, 0), (0, -1, 0), .046, .0068, 6, .5, .7), shard((.007, -.012, .001), (.22, -1, 0), .030, .0046, 5, .5, .7), shard((-.007, -.012, .001), (-.22, -1, 0), .026, .0044, 5, .5, .7)], "gem", 0), ("ember", [sphere((0, -.006, .001), .0058, 14, 10)], "glow", 1)])


@garment("comet-guitar")
def _():
    """A star-bodied electric guitar held by the neck."""
    o = star2(.098, .62); M = np.array([[.90, .44, 0], [-.44, .90, 0], [0, 0, 1.0]]); f = lambda P: [(np.asarray(p) @ M, t) for p, t in P]; y = -.235; bd = shift([pillow(o, .019, 6)], (0, y, 0)); nk = [boxy((.0125, .160, .0080), (0, y + .215, .008), .3), cut(np.array([[-.013, 0], [.013, 0], [.030, .050], [.006, .042], [-.020, .066]]), .013)]; nk[1] = (nk[1][0] + [0, y + .370, .006], nk[1][1]); st = [tube(np.array([[x, y - .045, .0225], [x, y + .390, .0175]]), .0007, 4)[:2] for x in (-.0065, -.002, .002, .0065)] + [boxy((.016, .005, .004), (0, y - .046, .021), .3)] + [tube(np.array([[-.0125, h, .0165], [.0125, h, .0165]]), .0010, 4)[:2] for h in np.linspace(y + .10, y + .36, 9)] + [sphere((s * .021, y + .385 + .018 * i, .006), .0050, 9, 7) for s in (1, -1) for i in (0, 1)]
    gl = [tube(np.c_[np.asarray(o) * .97, 0 * np.asarray(o)[:, 0] + .006] + [0, y, .004], .0030, 6, closed=True)[:2], boxy((.018, .0050, .003), (0, y + .020, .021), .3), boxy((.018, .0050, .003), (0, y - .008, .021), .3)] + shift([PS(.016, .005)], (.030, y - .030, .017)); return in_hand([("body", f(bd + nk), "vinyl", 0), ("light", f(gl), "glow", 1), ("strings", f(st), "silver", 2)], .010, "rod")


@garment("ember-belt")
def _():
    p, n = waist_ring(1.060, .0155, .018, 170); S = []; L_ = []
    for k, i in enumerate(range(4, 168, 7)): L_.append(tube(np.array([p[i] + [0, -.008, 0], p[i] + n[i] * .004 + [0, -.034, 0]]), .0011, 5)[:2]); S.append(shard(p[i] + n[i] * .004 + [0, -.030, 0], n[i] * .10 + [0, -1, 0], .022 + .020 * ((k * .618) % 1), .0050, 5, .5, .7, k))
    return [W("belt", [tube(p, .0120, 10, closed=True, flat=.28, up=n)[:2]] + L_, "leather", 0), W("buckle", put([sphere((0, 0, .004), .0155, 20, 12, (1, 1, .5))], p[0] + n[0] * .006, n[0]) + [tube(p + n * .0034, .0020, 6, closed=True)[:2]], "glow", 1), W("shards", S, "gem", 2)], NO


# ================================================================ AURORA ROYALS
def curtain(c, name, v0, v1, kind, zone, n=9, r=.0026):
    d = np.linspace(0, 360, 260); return c.lines(name, [(d, v0 + (v1 - v0) * k + .030 * np.sin(np.radians(d) * 5 + k * 6) + .014 * np.sin(np.radians(d) * 11 + k * 3)) for k in np.linspace(0, 1, n)], r, kind, zone)


@garment("aurora-gown")
def _():
    b = body(sweetheart(1.305, .028, .03), 1.070, dip=.06, off=.0064, bridge=60); F = dict(rows=34, n=190, power=.95, legs=.42, sway=.85); s0 = skirt("under", "satin", 1.085, .025, .190, folds=9, fold=.024, clear=.008, zone=0, **F, extras=IR); L_ = lambda k, ph: lambda a, t: k * t ** 1.4 * (.5 + .5 * np.sin(a * 2 + ph)); s1 = skirt("veil1", "tulle", 1.090, .060, .240, folds=13, fold=.030, clear=.018, zone=1, **F, lift=L_(.26, .4), extras={"stars": 1}); s2 = skirt("veil2", "tulle", 1.096, .120, .225, folds=11, fold=.030, clear=.027, zone=2, **F, lift=L_(.38, 2.4), extras={"stars": 1}); on(b, s2); c = Cloth(s2); nk = neckline(b); P = []
    for i in range(0, len(nk["p"]), max(len(nk["p"]) // 46, 1)):
        q = nk["p"][i]; k = (i * .618) % 1
        if q[2] > .01: P.append(shard(q + [0, -.022, 0] + nk["n"][i] * .002, nk["n"][i] * .5 + [0, 1, 0], .036 + .022 * k + .020 * np.exp(-((abs(q[0]) - .06) / .03) ** 2), .0072, 6, .4, .8, i))
    return [b.mesh("bodice", "satin", 0, extras=IR), s0, s1, s2, sewn("crystals", P, "gem", 2), c.sew("drops", scatter(54, .12, .96, 4), lambda q, m, i: [shard(q, m * .5 + [0, 1, 0], .012 + .012 * ((i * .618) % 1), .0042, 5, .45, .8, i)], "gem", 2), W1(1.088, .0075, "silver", 2, .0275), sewn("facets", [x for i, (x_, y) in enumerate((x_, 1.255 - .030 * j) for j in range(5) for x_ in np.linspace(-.070 + .010 * j, .070 - .010 * j, 6 - j)) if np.isfinite(at(x_, y)).all() for x in put([gem((0, 0, 0), .0052, 6, .6)], at(x_, y, .0085), (x_ * 5, 0, 1))], "gem", 2)], {"arms": 20, "hide": [torso(.08, 1.23)]}


@garment("crystal-breastplate")
def _():
    b = body(climb(vee(1.300, .30, .010), .112), 1.075, dip=.03, off=.0085, bridge=70); on(b); P, Q = [], []
    for j in range(7):
        y = 1.285 - .032 * j; hw = .086 - .0035 * j; m = 5 + (j % 2)
        for x in np.linspace(-hw, hw, m):
            q = at(x, y, .0065)
            if np.isfinite(q).all() and not (j < 1 and abs(x) < .03): (Q if (j + int(x * 100)) % 4 == 0 else P).extend(put([facet(np.array([[0, .021], [.0165, .006], [.0120, -.015], [0, -.022], [-.0120, -.015], [-.0165, .006]]), .0085)], q, (x * 5, .10, 1)))
    s_ = [shard(on_arm(t, a, .006)[0], on_arm(t, a, 0)[1] + [.3, .35, 0], h, r, 6, .4, .8, k) for k, (t, a, h, r) in enumerate(((-.08, 0, .058, .0125), (.04, 26, .048, .0110), (.03, -28, .044, .0105), (.14, 0, .036, .0095)))]; m = merge(s_); w = skin_near(np.tile(m[0].mean(0), (len(m[0]), 1)), 20, soft=.05); return [b.mesh("bodice", "satin", 0, extras=IR), sewn("plates", P, "gem", 1), sewn("lights", Q, "crystal", 2)] + pair([finish("shoulders", *m, "gem", 1, w=w, torso=False, arm=0.0)]) + edges(b, .0030, "silver", 2), {"hide": [torso(1.11, 1.28)]}


@garment("icefall-skirt")
def _():
    sk = skirt("skirt", "satin", 1.058, .060, .150, folds=10, fold=.024, rows=34, n=190, zone=0, power=1.2, legs=.5, clear=.010, sway=.7, extras=IR, lift=lambda a, t: .34 * t ** 1.5 * np.clip(np.cos(a - .5), 0, 1) ** 3); on(sk); c = Cloth(sk); spots = [(k * 360 / 26, .06 + .10 * ((k * .618) % 1)) for k in range(26)]; return [sk, piping("hem", hem_ring(sk), .0030, "silver", 1), W1(1.058, .0100, "silver", 1, .0150), c.sew("icicles", spots, lambda q, m, i: [shard(q, m * .22 + [0, -1, 0], .060 + .090 * ((i * .381) % 1), .0072, 6, .75, .9, i)], "gem", 2), c.sew("frost", scatter(46, .30, .97, 5), lambda q, m, i: put([PS(.0075 + .006 * ((i * .618) % 1), .002, .3, 6)], q, m), "gem", 2), curtain(c, "lights", .55, .90, "satin", 1, 4, .0032)], {"arms": 10, "hide": [torso(.40, 1.03)]}


@garment("aurora-cape")
def _():
    ms, _c = cape(.050, .34, "tulle", 0, 48, ("silver", .0028), lining=False); m = ms[0]; nu, nv = 80, 30; G_ = m.p.reshape(nu, nv, 3); k0 = lambda a, b: a * nv + b; P, K = [], []
    for z in range(6): j = np.clip(6 + 3.6 * z + 2.0 * np.sin(np.linspace(0, 14, nu) + z), 0, nv - 1); f = np.floor(j).astype(int); q = np.array([G_[i, f[i]] * (1 - (j[i] - f[i])) + G_[i, min(f[i] + 1, nv - 1)] * (j[i] - f[i]) for i in range(nu)]); o = q * [1, 0, 1]; o /= np.linalg.norm(o, axis=1, keepdims=True); P.append(tube(gaussian_filter1d(q, 1, axis=0, mode="nearest") + o * .003, .0052, 6, flat=.35, up=o)[:2]); K.append(np.repeat(np.arange(nu) * nv + f, 6))
    p, t = merge(P); k = np.concatenate(K); bd = finish("bands", p, t, "satin", 1, w=m.w[k], sway=m.attrs["sway"][k], extras={"zone": 1, **IR}); S = []; KS = []; g = np.random.default_rng(3)
    for i in range(60): a, b = g.integers(2, nu - 2), g.integers(5, nv); q = G_[a, b]; o = q * [1, 0, 1]; o /= np.linalg.norm(o); s = put([PS(.006 + .010 * g.uniform() ** 2, .002, .3, 4)], q + o * .005, o); S += s; KS += [np.full(len(x[0]), k0(a, b)) for x in s]
    p, t = merge(S); k = np.concatenate(KS); y = 1.408; z = at(0, y, .026)[2]; return ms + [bd, finish("stars", p, t, "gem", 2, w=m.w[k], sway=m.attrs["sway"][k]), sewn("clasp", [shard((x, y - .012, z), (x * 14, 1, .2), h, .0078, 6, .45, .8, x * 99) for x, h in ((0, .048), (.013, .034), (-.013, .034))] + [shard((s * .070, 1.425, at(.07, 1.42, .012)[2]), (s * .5, 1, .3), .030, .0070) for s in (1, -1)], "gem", 2, w="chest")], {"hide": []}


@garment("spire-crown")
def _():
    P, a, p, top, out, ax = crown_of(lambda a: 0 * a + .008, base=(.80, .021), wire=.0030); S, G_ = [], []; n = len(p)
    for i in range(0, n, 4): f = np.cos(wrap(a[i])); h = .030 + .062 * np.exp(-(wrap(a[i]) / .75) ** 2) * (1 if (i // 4) % 2 == 0 else .62) + .010 * (f > 0); S.append(shard(p[i] + ax * .002, ax + out[i] * .20, h, .0080 + .035 * (h - .03), 6, .35, .8, i))
    for i in range(2, n, 4): G_.append(gem(p[i] + out[i] * .003 + ax * .002, .0052, 8, .7, out[i]))
    return [H("crystals", S, "crystal", 0), H("band", P, "silver", 1), H("stones", G_, "gem", 2)], NO


@garment("starlight-sceptre")
def _():
    y = .285; C = np.array([0, y, 0]); return in_hand([("staff", [tube(np.array([[0, -.300, 0], [0, y - .040, 0]]), .0060, 10)[:2], sphere((0, -.305, 0), .0110, 14, 10), lathe_([(.006, y - .070), (.016, y - .050), (.024, y - .028), (.018, y - .030), (.005, y - .052)], 24)] + [tube(C + np.stack([np.cos(loop(60)) * .058, np.sin(loop(60)) * .058, 0 * loop(60)], 1), .0032, 7, closed=True)[:2]], "silver", 0), ("crystal", [shard((0, y - .040, 0), (0, 1, 0), .105, .0165, 6, .40, .7)] + [shard((s * .010, y - .036, 0), (s * .60, 1, 0), .058, .0095, 6, .42, .7) for s in (1, -1)], "crystal", 1), ("lights", shift([PS(.0125, .005)], (0, y + .084, .002)) + [q for k in range(6) for q in shift([PS(.0070, .003, .4, 4)], C + [np.cos(k * PI2 / 6 + .5) * .058, np.sin(k * PI2 / 6 + .5) * .058, .003])], "glow", 2)], .006, "rod")


@garment("icicle-heels")
def _():
    L = Last(off=.0034, point=.018); th, T_ = .56, .009; f = lambda p: .050 - p[:, 1] - .058 * smooth(.03, .10, p @ L.d) + .09 * smooth(.122, .148, p @ L.d); p, t = cut_(L, f); h = heel_post(th, T_, .017, .0035, L); hf = (h[0][h[1]].reshape(-1, 3), np.arange(h[1].size).reshape(-1, 3)); S = [shard(on_shin(.082, k, .002)[0], on_shin(.082, k, 0)[1] * .42 + [0, 1, 0], .030 + .034 * ((i * .618) % 1), .0052, 5, .5, .8, i) for i, k in enumerate(np.arange(13) * PI2 / 13)]
    q = np.array([on_shin(.084, k, .0040)[0] for k in loop(40)]); return pair([piece("upper", p, t, "crystal", 0), piece("sole", *L.sole(lambda u: T_, wide=.002, ytop=.004), "crystal", 0), piece("heel", *hf, "gem", 1), piece("cuff", *merge(S), "gem", 1), piece("band", *tube(q, .0034, 7, closed=True)[:2], "silver", 2), piece("toe", *on_toe(L, [shard((x, -.004, 0), (x * 40, 1, .35), l, .0044, 5, .5, .8, x * 200) for x, l in ((0, .022), (.007, .016), (-.007, .016))], .106, .050), "gem", 1)]), {"heel": th, "lift": lift_of(th, T_), "hide": []}


@garment("crystal-gauntlets")
def _():
    sh, ms, ex = gloves(1.10, kind="satin", trim=("silver", 2, .0030)); P = [shard(on_arm(t, a, .002)[0], on_arm(t, a, 0)[1] * .75 - ARM * 1.0, h, h * .17, 6, .45, .8, i) for i, (t, a, h) in enumerate([(1.22 + .15 * j, a + 20 * (j % 2), .052 - .007 * j) for j in range(4) for a in (-30, 15, 60)])]; return ms + pair([arms("crystals", P, "gem", 1), arms("star", put([PS(.012, .004)], *on_arm(1.98, 10, .008)), "gem", 1)]), ex


@garment("frostlight-collar")
def _():
    q, n = ring_points(lambda a: 1.452 - .016 * (np.cos(a) + 1) / 2, 150, off=.0060, zc=-.004); P, S = [], []
    for i in range(0, 150, 5): f = np.exp(-(wrap(i / 150 * PI2) / .85) ** 2); P.append(shard(q[i], n[i] * .16 + [0, -1, 0], .018 + .050 * f * (1 if (i // 5) % 2 == 0 else .62), .0050 + .003 * f, 6, .5, .8, i)); S.append(gem(q[i] + n[i] * .003, .0044, 8, .7, n[i]))
    return [finish("wire", *merge([tube(q, .0026, 7, closed=True)[:2]]), "silver", 0), finish("drops", *merge(P), "gem", 1), finish("stones", *merge(S), "gem", 2)], NO


@garment("frost-drop-earrings")
def _():
    return ear([("wire", shift([hoop(.0125, .0012, 0, 30)], (0, -.014, 0)), "silver", 0), ("drops", [shard((np.sin(a) * .0125, -.014 - np.cos(a) * .0125, 0), (np.sin(a) * .5, -1, 0), h, .0032, 5, .55, .8, a) for a, h in ((-1.0, .012), (-.5, .020), (0, .032), (.5, .020), (1.0, .012))] + [gem((0, 0, .002), .0042, 8, .7)], "gem", 1)])


@garment("geode-clutch")
def _():
    a = loop(46); o = np.stack([(.074 + .006 * np.sin(a * 3) + .003 * np.sin(a * 7)) * np.cos(a), (.050 + .004 * np.cos(a * 4)) * np.sin(a)], 1); c = (0, -.058, 0); g = np.random.default_rng(6); C_ = []
    for i in range(44): r, t = .74 * np.sqrt(g.uniform()), g.uniform(0, PI2); x, y = r * .070 * np.cos(t), r * .047 * np.sin(t); C_.append(shard((x, y, .021), (x * 7 + g.normal(0, .15), y * 7 + g.normal(0, .15), 1), g.uniform(.014, .026), .0062, 6, .4, .9, i))
    return slung([("shell", shift([pillow(o, .024, 6)], c), "leather", 0), ("crystals", shift(C_, c), "gem", 1), ("metal", shift([tube(np.c_[o * .80, 0 * a + .0215], .0034, 7, closed=True)[:2]] + [sphere((0, .052, .004), .0085, 12, 8)], c), "silver", 2)], .125, .0020, .034, ("silver", 2))


@garment("aurora-wings")
def _():
    return wings([[[0, 0], [.05, .20], [.12, .36], [.21, .44], [.29, .40], [.30, .28], [.24, .16], [.12, .04]], [[0, 0], [.12, .10], [.27, .14], [.38, .10], [.37, .01], [.26, -.05], [.12, -.05]], [[0, 0], [.09, -.03], [.20, -.10], [.25, -.21], [.19, -.29], [.10, -.22], [.03, -.10]]], "wing", 0, ("silver", 1, .0024), [(0, .20, .32, .020, "star"), (0, .15, .22, .012, "star"), (1, .28, .06, .015, "star"), (2, .17, -.18, .013, "star")], beat=.40)


@garment("comet-ear-climber")
def _():
    from jewels import EAR
    P, S = [], []
    for s in (1, -1): l = lobe() * [s, 1, 1]; k = np.linspace(0, 1, 7); q = l + np.stack([s * (.004 + .010 * k), .006 + .046 * k, -.002 - .016 * k ** 1.5], 1); z = np.array([s * .8, 0, .6]); S += [x for i, c in enumerate(q) for x in put([PS(.0082 - .0008 * i, .0026)], c + z * .003, z, roll=i)]; P.append(tube(q, .0014, 6)[:2])
    return [H("wire", P, "silver", 0), H("stars", S, "gem", 1)], NO


# ================================================================ LITTLE GREEN FRIENDS
def pal(r, body=True, wave=True):
    """A small green visitor facing z: (skin parts, eye parts, light parts)."""
    S = [sphere((0, 0, 0), r, 24, 16, (1.12, .92, .85)), tube(np.array([[r * .40, r * .72, 0], [r * .62, r * 1.30, 0]]), r * .070, 6)[:2], tube(np.array([[-r * .40, r * .72, 0], [-r * .62, r * 1.30, 0]]), r * .070, 6)[:2]]; E_ = [sphere((s * r * .40, r * .05, r * .70), r * .25, 16, 11, (.85, 1.25, .45)) for s in (1, -1)]; k = np.linspace(.35, np.pi - .35, 9); E_.append(tube(np.stack([-r * .16 * np.cos(k), -r * .40 - r * .10 * np.sin(k), 0 * k + r * .80], 1), r * .035, 5)[:2]); L_ = [sphere((s * r * .64, r * 1.38, 0), r * .19, 12, 8) for s in (1, -1)] + [sphere((s * r * .33, r * .20, r * .82), r * .070, 8, 6) for s in (1, -1)]
    if body: S += [sphere((0, -r * 1.25, 0), r * .62, 18, 12, (1, 1.15, .85))] + [tube(np.array([[s * r * .45, -r * .95, 0], [s * r * .95, -r * (.75 if s > 0 and wave else 1.35), r * .1], [s * r * (1.15 if s > 0 and wave else 1.05), -r * (.15 if s > 0 and wave else 1.6), r * .15]]), r * .17, 9)[:2] for s in (1, -1)] + [sphere((s * r * .32, -r * 1.90, r * .10), r * .26, 12, 8, (1, .7, 1.3)) for s in (1, -1)]
    return S, E_, L_


def ufo(r):
    """(hull, dome, lights) of a saucer, top along y."""
    a = np.linspace(0, np.pi / 2, 9); return [lathe_([(.0005, -.24 * r), (.34 * r, -.22 * r), (.86 * r, -.06 * r), (r, 0), (.88 * r, .07 * r), (.46 * r, .17 * r), (.0005, .19 * r)], 40)], [lathe_(list(zip(np.maximum(np.cos(a) * .45 * r, .0005), .15 * r + np.sin(a) * .40 * r)), 28)], [sphere((np.sin(b) * .74 * r, -.105 * r, np.cos(b) * .74 * r), .055 * r, 9, 7) for b in np.arange(12) * PI2 / 12]


@garment("saucer-dress")
def _():
    b = body(climb(square(1.330, .078, 1.38), .106), 1.060, sleeve_at=.106, off=.0072); sk = skirt("top", "vinyl", 1.080, .850, .205, folds=1, fold=0, rows=26, n=180, zone=0, power=1.1, legs=.35, clear=.009, sway=.2, extras=IR); un = skirt("beam", "tulle", .870, .600, .160, folds=1, fold=0, rows=14, n=160, zone=2, power=.6, legs=.35, clear=.010, sway=.25, extras={"stars": 1}); lin = skirt("lining", "satin", 1.075, .700, .060, folds=3, fold=.004, rows=20, n=150, zone=1, power=.9, legs=.6, clear=.007, sway=.2); on(b, sk); c = Cloth(sk); e = hem_ring(sk); q = e["p"]
    ms = [b.mesh("bodice", "vinyl", 0, extras=IR), lin, un, sk, piping("rim", e, .0150, "vinyl", 1), c.sew("lights", [(k * 20, .80) for k in range(18)], lambda q, m, i: [sphere(q, .0110, 14, 9)], "glow", 2), c.sew("lights2", [(k * 30 + 10, .42) for k in range(12)], lambda q, m, i: [sphere(q, .0070, 12, 8)], "glow", 2), W1(1.078, .0100, "vinyl", 1, .0160)] + puff(-.22, .36, .040, "vinyl", 0, trim="vinyl", neck=.106) + [piping("neck", neckline(b), .0040, "vinyl", 1)]
    S, E_, L_ = pal(.030, False); a = np.linspace(0, np.pi / 2, 9); g = at(0, 1.215, .010); return ms + [sewn("pal", put([(p * [1, 1, .5], t) for p, t in S], g, (0, 0, 1)), "vinyl", 1), sewn("palights", put([(p * [1, 1, .5] + [0, 0, .003], t) for p, t in E_ + L_[:2]], g, (0, 0, 1)), "glow", 2)], {"arms": 26, "hide": [torso(.74, 1.29)]}


@garment("visitor-hoodie")
def _():
    b, ms, ex = jumper("knit", scoop(.088, .040, .026), 1.030, 1.80, .0135, 0, (.0085, 0), vol=.012); on(b); a = np.linspace(.55, PI2 - .55, 40); v = np.linspace(0, 1, 12); R_ = []
    for k in v: rr = .078 + .040 * np.sin(k * np.pi) + .010 * k; bk = np.maximum(-np.cos(a), 0); R_.append(np.stack([rr * np.sin(a) * 1.05, 1.462 - .010 * k + .030 * np.sin(k * np.pi) - .085 * k * bk ** 1.5, rr * np.cos(a) * .92 - .012 - .050 * bk * np.sin(k * np.pi)], 1))
    P = np.stack(R_, 1).reshape(-1, 3); t = grid_tris(40, 12); o = P * [1, 0, 1]; t = t if (normals(P, t) * o).sum() > 0 else t[:, ::-1]; w = bone_mix(len(P), chest=.9, neck=.1); e = [pillow(np.stack([.030 * np.cos(loop(36)), .044 * np.sin(loop(36))], 1), .005, 4)]
    E_ = [q for s in (1, -1) for q in stuck(turn(e, -s * .45), s * .046, 1.265, .0045)]; G_ = [q for s in (1, -1) for q in stuck([disc(.0085, .0024, 18)], s * .046 + .010, 1.285, .0115)] + [q for q in stuck([tube(np.stack([.020 * np.cos(k), -.012 * np.sin(k), 0 * k], 1), .0026, 6)[:2] for k in [np.linspace(.2, np.pi - .2, 14)]], 0, 1.205, .0040)]; ant = [tube(np.array([[s * .055, 1.445, -.125], [s * .066, 1.485, -.150], [s * .080, 1.500, -.175]]), np.array([.0050, .0040, .0036]), 8)[:2] for s in (1, -1)]; tips = [sphere((s * .082, 1.504, -.180), .0125, 14, 10) for s in (1, -1)]
    return ms + [finish("hood", P, t, "knit", 0, w=w), finish("hoodin", P - normals(P, t) * .003, t[:, ::-1], "knit", 1, w=w), sewn("eyes", E_, "vinyl", 1), sewn("shine", G_, "glow", 2), finish("antennae", *merge(ant), "knit", 0, w="chest"), finish("tips", *merge(tips), "glow", 2, w="chest")], ex


@garment("crop-circle-skirt")
def _():
    sk = skirt("skirt", "cotton", 1.056, .700, .130, folds=7, fold=.014, rows=26, n=180, zone=0, power=.85, legs=.55, clear=.010, sway=.5); on(sk); c = Cloth(sk); A_ = []; f = lambda d, v, r, n=40: (d + np.degrees(r / .30) * np.cos(np.linspace(0, PI2, n)), v + r / .36 * np.sin(np.linspace(0, PI2, n)))
    for k in range(6):
        d, v = k * 60 + 8, .60; A_ += [f(d, v, r) for r in (.052, .038, .014)] + [f(d + np.degrees(.052 / .30) * np.cos(q) * 1.42, v + .052 / .36 * np.sin(q) * 1.42, .011, 20) for q in np.arange(6) * PI2 / 6] + [([d + 11, d + 49], [v + .02 * (-1) ** k, v + .02 * (-1) ** k])]
    S = [(k * 60 + 8, .60) for k in range(6)]; return [sk, c.lines("circles", A_, .0030, "satin", 1), W1(1.056, .0100, "satin", 1, .0150), piping("hem", hem_ring(sk), .0050, "satin", 1), c.sew("lights", S, lambda q, m, i: [sphere(q, .0080, 12, 8)], "glow", 2)], {"arms": 8, "hide": [torso(.76, 1.03)]}


@garment("landing-saucer-hat")
def _():
    M = hat_axes((.14, -.08)); ax = M[1] if np.shape(M) == (3, 3) else np.array([0, 1.0, 0]); c = HAT_C + ax * .064; hu, do, li = ufo(.128); S, E_, L_ = pal(.030, False); f = lambda P: put([(p[:, [0, 2, 1]] * [1, -1, 1], t) for p, t in P], c, ax, up=(0, 0, -1)); up_ = lambda P, d=(0, 0, 0): put(shift(P, d), c + ax * .052, (0, .05, 1.0), up=ax)
    return [H("hull", f(hu), "vinyl", 0), H("pal", up_(S), "vinyl", 1), H("lights", f(li) + up_(L_[:2]), "glow", 2), H("eyes", up_(E_ + L_[2:]), "gem", 2), H("dome", f(do), "clear", 0)], {"hide": [], "hat": 1.735}


@garment("moonbeam-cow-earrings")
def _():
    r = .0150; hu, do, li = ufo(r); b = [lathe_([(.0045, -.030), (.0125, -.060)], 24)]; cow = [boxy((.0062, .0040, .0032), (0, -.052, 0), .6), sphere((.0072, -.0488, .001), .0032, 9, 7)] + [tube(np.array([[x, -.054, 0], [x, -.0605, 0]]), .0010, 5)[:2] for x in (-.0040, -.0016, .0016, .0040)]; return ear([("saucers", shift(hu + do, (0, -.026, 0)) + [tube(np.array([[0, 0, 0], [0, -.018, 0]]), .0006, 5)[:2]], "silver", 0), ("beams", b + shift(li, (0, -.026, 0)), "glow", 1), ("cows", shift(cow, (0, .004, .0125)), "pearl", 2)])


@garment("zorp-plush-bag")
def _():
    S, E_, L_ = pal(.050); c = (0, -.082, 0); return slung([("plush", shift(S, c), "velvet", 0), ("eyes", shift(E_, c), "vinyl", 1), ("lights", shift(L_ + shift([HT(.012, .005)], (0, -.062, .026)), c), "glow", 2)], .100, .0030, .036, ("satin", 1))


@garment("visitor-slippers")
def _():
    L = Last(off=.0085, toe=.016, point=.004); T_ = .016; f = lambda p: .052 - p[:, 1] - .044 * smooth(.02, .08, p @ L.d) + .080 * smooth(.095, .125, p @ L.d); p, t = cut_(L, f); s_, e_, l_ = pal(.034, False); k = [(q * [1.15, 1, .85], x) for q, x in s_]; return pair([piece("shoe", p, t, "velvet", 0), piece("sole", *L.sole(lambda u: T_, wide=.0050, ytop=.004), "leather", 1), piece("face", *on_toe(L, k, .150, .044), "velvet", 0), piece("eyes", *on_toe(L, [(q * [1.15, 1, .85], x) for q, x in e_], .150, .044), "vinyl", 1), piece("tips", *on_toe(L, [(q * [1.15, 1, .85], x) for q, x in l_], .150, .044), "glow", 2)]), {"heel": 0, "lift": T_, "hide": []}


@garment("abduction-socks")
def _():
    sh, ms, ex = socks(.40, "knit", 0, ("knit", 1, .0068), [(.330, .350), (.295, .312)]); P, Q = [], []
    for a in (.30, 1.75, -1.4): c, d = on_shin(.245, a, .0055); hu, do, li = ufo(.0225); P += put([(p * [1, 1, .30], t) for p, t in hu + do], c, d); Q += put([(p * [1, 1, .30] + [0, 0, .003], t) for p, t in li[-3:] + li[:4]], c, d) + put([cut(np.array([[-.004, -.006], [.004, -.006], [.013, -.050], [-.013, -.050]]), .0014)], on_shin(.240, a, .0045)[0], d)
    return ms + pair([piece("saucers", *merge(P), "satin", 1, w=skin_near(merge(P)[0])), piece("beams", *merge(Q), "glow", 1, w=skin_near(merge(Q)[0]))]), ex


@garment("peace-balloon")
def _():
    y = .44; S, E_, L_ = pal(.074, False); u = lambda P: shift(P, (0, y, 0)); k = np.linspace(0, 1, 30); st = tube(np.stack([.016 * np.sin(k * 7) * (1 - k), -.10 + (y + .035) * k, .010 * np.cos(k * 5) * (1 - k)], 1), .0013, 5)[:2]; return in_hand([("balloon", u(S) + [lathe_([(.0005, y - .064), (.012, y - .078), (.0005, y - .074)], 14)], "vinyl", 0), ("eyes", u(E_), "vinyl", 1), ("lights", u(L_) + [st], "glow", 2)], .003, "rod")


@garment("visitor-shades")
def _():
    from jewels import EAR, front_z, worn_morphs
    a = loop(44); mk = lambda nm, parts, k, z: (lambda g: finish(nm, g[0], g[1], k, z, w="head", morphs=worn_morphs(g[0])))(merge(parts)); F_, L_ = [], []
    for s in (1, -1):
        x = .0265 * np.cos(a); y = .0185 * np.sin(a) * (1 + .22 * np.cos(a)); c, q = np.cos(.42), np.sin(.42); X, Y = .0415 + x * c - y * q, 1.6345 + x * q + y * c; P = np.stack([s * X, Y, front_z(X) + .0008], 1); F_.append(tube(P, .0034, 8, closed=True)[:2]); m = P.mean(0) + [0, 0, .0010]; r = np.linspace(0, 1, 7)[:, None, None]; G_ = (m + (P - m) * r).transpose(1, 0, 2).reshape(-1, 3); t = grid_tris(44, 7, True); t = t if normals(G_, t)[:, 2].mean() > 0 else t[:, ::-1]; L_ += [(G_, t), (G_ - [0, 0, .001], t[:, ::-1])]; e = P[np.argmax(P[:, 0] * s)]; er = np.array(EAR) * [s, 1, 1]; F_.append(tube(np.array([e, e + [s * .004, .001, -.020], er + [s * .002, .002, .004], er + [s * .002, -.014, -.014]]), .0030, 8, flat=.7)[:2])
        an = P[int(44 * .20) if s > 0 else int(44 * .20)]; F_.append(tube(np.array([an, an + [s * .006, .024, .004], an + [s * .016, .040, .008]]), .0016, 6)[:2]); L_ .append(sphere(an + [s * .018, .044, .009], .0055, 12, 8))
    x = np.linspace(-.016, .016, 9); F_.append(tube(np.stack([x, 1.6280 + .004 * np.cos(x * 98), front_z(x) + .002], 1), .0026, 7)[:2]); return [mk("frame", F_, "vinyl", 0), mk("lens", [q for i, q in enumerate(L_) if i % 3 != 2], "lens", 1), mk("tips", [q for i, q in enumerate(L_) if i % 3 == 2], "glow", 2)], NO


@garment("we-come-in-peace-pendant")
def _():
    ms, c = pendant(.085, .058, kind="silver"); S, E_, L_ = pal(.0170, False); d = c + [0, -.020, .006]; z = (0, .1, 1); return ms + [finish("pal", *merge(put(S, d, z)), "gem", 1), finish("eyes", *merge(put(E_ + L_, d, z)), "vinyl", 2)], NO


@garment("tentacle-scarf")
def _():
    q, n = collar(1.462, .0220); R_ = [tube(q + [0, d, 0] + n * e, r * (1 + .10 * np.sin(np.linspace(0, 40, len(q)) + d * 90)), 12, closed=True)[:2] for d, e, r in ((.010, 0, .0195), (-.018, .006, .0185))]; T_, S, sw = [], [], []
    for s, L in ((1, .30), (-1, .22)):
        k = np.linspace(0, 1, 40); y = 1.432 - L * k; x = s * (.030 + .030 * k + .010 * np.sin(k * 7)); z = np.array([np.nan_to_num(at(np.clip(a, -.09, .09), b, 0)[2], nan=.12) for a, b in zip(x, y)]) + .024; cl = np.stack([x, y, z], 1); cl[-9:] += np.stack([s * .020 * np.linspace(0, 1, 9) ** 1.5, .045 * np.linspace(0, 1, 9) ** 2.2, .012 * np.linspace(0, 1, 9)], 1); r = .0180 * (1 - .72 * k); T_.append(tube(cl, r, 12)[:2]); S += [sphere(cl[i] + [s * .35 * r[i], 0, r[i] * .86], r[i] * .30, 10, 7, (1, 1, .5)) for i in range(4, 38, 4)]
    return [finish("wrap", *merge(R_), "velvet", 0, w="chest", torso=False), finish("arms", *merge(T_), "velvet", 0, w="chest"), finish("suckers", *merge(S), "satin", 1, w="chest")], NO


@garment("peeking-pal-clip")
def _():
    c, n = on_hair(.70, .74, .030); S, E_, L_ = pal(.026, False); hd = [sphere((s * .020, -.022, .012), .0075, 11, 8, (1, 1.3, .8)) for s in (1, -1)]; z = n * .4 + np.array([.1, .1, 1.0]); return [H("pal", put(S + hd, c, z), "velvet", 0), H("eyes", put(E_, c, z), "vinyl", 1), H("tips", put(L_, c, z), "glow", 2)], NO
