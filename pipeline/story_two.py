"""Story collections 6 to 10: Hollywood Starlet, Teen Movie Diaries, Royal Society, Midnight Magic, Disco Fever."""
from atelier import *
from atelier import _from_loop


# ================================================================ HOLLYWOOD STARLET
@garment("silver-screen-gown")
def _():
    b = body(halter(.125, .20, .30, 1.13, dw=.045), 1.05, off=.0066, bridge=50)
    sk = skirt("skirt", "satin", 1.075, .016, .165, folds=9, fold=.034, power=2.6, rows=36, n=170, zone=0, legs=.55, clear=.0078, sway=.8)
    reshape(sk, lambda a, y: (y, 1 - .10 * smooth(.85, .55, y) * smooth(.12, .45, y) + .30 * smooth(.30, 0, y) * (np.cos(a) < 0) * np.cos(a) ** 2)); on(b, sk)
    ms = [b.mesh("bodice", "satin", 0), sk] + edges(b, .0024, "satin", 0) + [piping("waist", hem_ring(sk, 1), .0050, "satin", 0)]
    for q in range(4): ms.append(seam([(x, 1.285 - .040 * q - .050 * (1 - (x / .10) ** 2)) for x in np.linspace(-.092 + .012 * q, .092 - .012 * q, 30)], .0062 - .0006 * q, "satin", 0, .010, flat=.6))
    ms.append(sewn("brooch", put([gem((0, 0, 0), .014, 12, .6)] + ring_of(lambda p, a, i: [gem(p, .0062, 8, .7)], 10, .022) + ring_of(lambda p, a, i: [gem(p, .0048, 4, .7)], 10, .033), on_front(0, 1.085, .014), (0, 0, 1)), "gem", 1))
    return ms, {"arms": 10, "hide": [torso(.10, 1.18)]}


@garment("wiggle-dress")
def _():
    b = body(climb(lambda x, y, z, a: 1.300 + 2.2 * np.maximum(np.abs(x) - .070, 0) - .012 * np.exp(-(x / .02) ** 2) - y, .110, 1.42), 1.06, arms=.30, off=.0066); sk = skirt("skirt", "wool", 1.085, .520, .004, folds=1, fold=0, rows=26, n=160, zone=0, power=1, legs=.62, clear=.0078, sway=.12); reshape(sk, lambda a, y: (y, 1 - .07 * smooth(.86, .55, y)))
    on(b, sk); c = Cloth(sk); ms = [b.mesh("bodice", "wool", 0), sk, piping("neck", neckline(b), .0062, "velvet", 1), piping("hem", hem_ring(sk), .0034, "velvet", 1)] + belt(1.088, .0125, "velvet", 1, .0135)
    ms += [c.lines("darts", [((s * 22, s * 26), (.02, .26)) for s in (1, -1)] + [((180, 180), (.0, 1.0))], .0014, "velvet", 1), sewn("bow", put(bow(.062, .026, .0), on_front(0, 1.296, .012), (0, .1, 1)), "velvet", 1)]; return ms, {"hide": [torso(.50, 1.28), sleeve(0, .22)]}


@garment("peplum-suit-jacket")
def _():
    b, ms, ex = jacket("wool", 0, 1.110, 1.74, (.004, .006), (.076, .11, .022), .0140, .003); pe = open_front(skirt("peplum", "wool", 1.125, .985, .075, folds=7, fold=.012, rows=12, n=220, zone=0, power=.8, clear=.019, legs=.1, sway=.3), 1.6, 5); on(b, pe); c, e = lapels(b, "velvet", 1, 1.33, .014, .050, .020)
    ms += [pe] + c + bind("edge", pe, 1.6, 5, .0026, "velvet", 1) + [piping("waist", hem_ring(pe, 0), .0040, "wool", 0), buttons([0] * 3, [1.290, 1.225, 1.160], .0080, .021, "gold", 2)] + [piping("cuff", l, .0060, "velvet", 1) for l in sleeves_of(b)]
    ms.append(sewn("brooch", put([sphere((0, 0, 0), .009, 12, 8, (1, 1, .5))] + ring_of(lambda p, a, i: turn([leaf(.024, .3)], 0) and put([leaf(.022, .32)], p * .3, (0, 0, 1), roll=a), 7, .010), on_front(.098, 1.335, .030), (.4, .1, 1)), "gold", 2)); return ms, ex


@garment("palazzo-trousers")
def _():
    b = wide_legs("palazzo", "satin", 1.135, .030, .0085, .070); on(b); q, n = ring_points(lambda a: 1.118, 120, off=.0125); ms = [b.mesh("trousers", "satin", 0), finish("band", *tube(q, .0165, 10, closed=True, flat=.22, up=n)[:2], "satin", 0)]
    ms += [buttons([s * .040 for s in (1, 1, -1, -1)], [1.108, 1.070, 1.108, 1.070], .0068, .017, "pearl", 1)]; return ms, {"hide": [torso(.05, 1.10)]}


@garment("ostrich-wrap")
def _():
    sh = Shell(lambda x, y, z, a: a + .24, lambda x, y, z, a: 1.05 - a, lambda x, y, z, a: np.where(z > .02, np.abs(x) - .088, 1), lambda x, y, z, a: y - 1.22, below(1.440), offset=.014, relax=14); ms = [sh.mesh("wrap", "satin", 0)]; rng = np.random.default_rng(3); n = normals(sh.p, sh.T); P, idx = [], []
    for i in rng.permutation(len(sh.p))[:330]:
        d = n[i] * .75 + np.array([0, -.55, 0]) + rng.normal(0, .15, 3); d /= np.linalg.norm(d); k = np.linspace(0, 1, 7); L = rng.uniform(.045, .075); c = sh.p[i] + np.outer(k * L, d) + np.outer(k ** 2 * L * .55, [0, -1, 0]); P.append(tube(c, .0085 * np.sin(np.pi * np.clip(.15 + .8 * k, 0, 1)) ** .8, 5, flat=.22, up=np.tile(n[i], (7, 1)))[:2]); idx.append(np.full(35, i))
    p, t = merge(P); i = np.concatenate(idx); f = finish("plumes", p, t, "feather", 1, w=sh.w[i], sway=.22, arm=sh.arm[i], morphs={"district": district(p), **{k: v[i] for k, v in sh.m.items()}}); return ms + [f], {"hide": [sleeve(.05, .95)]}


@garment("draped-turban")
def _():
    ms, g0, g, c, ex = brimmed([[.0005, .108], [.055, .100], [.098, .070], [.116, .020]], [[.116, .020], [.119, .002], [.118, -.014], [.114, -.026]], (.03, -.16), "satin", 0, hat=1.712); a = np.linspace(-1.45, 1.45, 40); F = []
    for q in range(5): u = np.linspace(-1, 1, 44); th = u * np.pi * .98; y = .010 + .015 * q + .030 * np.cos(th) * (.4 + .15 * q); R_ = .1165 - .010 * q; F.append(tube(np.stack([np.sin(th) * R_, y, np.cos(th) * R_ * 1.10], 1) @ hat_axes((.03, -.16)) + c, .0135, 9, flat=.55, up=np.stack([np.sin(th), 0 * th, np.cos(th)], 1) @ hat_axes((.03, -.16)))[:2])
    f = g[0, 3] + [0, .034, .012]; ms += [H("folds", F, "satin", 0), H("knot", put([sphere((0, 0, 0), .022, 14, 10, (.8, 1.5, .7))], f, (0, .3, 1)), "satin", 0), H("jewel", put([gem((0, 0, .016), .014, 12, .6)] + ring_of(lambda p, a, i: [gem(p + [0, 0, .012], .0052, 8, .7)], 9, .020), f, (0, .3, 1)), "gem", 1)]
    ms.append(H("aigrette", [plume(f + [0, .012, .006], .12 - .012 * abs(i), np.pi / 2 + .16 * i, .02 * i, .010) for i in (-1, 0, 1)], "feather", 2)); return ms, ex


@garment("peep-toe-heels")
def _():
    L = Last(off=.0032, point=.004); s = lambda p: p @ L.d; f = lambda p: np.minimum(.056 - p[:, 1] - .064 * smooth(.03, .10, s(p)) + .09 * smooth(.108, .134, s(p)), .172 - s(p) + .4 * np.abs((p - L.d * s(p)[:, None]) @ L.x - L.C[24, 0]) + 3 * np.maximum(.012 - p[:, 1], 0)); p, t = cut(L.points(), L.tris(), f); th, T = .55, .014
    ms = [piece("shoe", p, t, "satin", 0), piece("sole", *L.sole(lambda u: .004 + (T - .004) * smooth(.5, .65, u), wide=0), "satin", 0)]; h = heel_post(th, T, .018, .0075, L); ms += [piece("heel", *h, "satin", 0, w=bone_mix(len(h[0]), footL=1)), piece("clip", *on_toe(L, ring_of(lambda p, a, i: [gem(p, .0050, 8, .7)], 9, .013) + [gem((0, 0, .001), .0080, 10, .6)], .122, .054), "gem", 1)]
    m, q, D = ankle(.086, .0042); return pair(ms + [piece("strap", *m, "satin", 0), piece("buckle", *sphere(q[12] + D[12] * .004, .0050, 10, 7), "gem", 1)]), {"heel": th, "lift": lift_of(th, T), "hide": []}


@garment("waterfall-diamonds")
def _():
    S = [gem((0, 0, .002), .0070, 10, .6)]; M_ = [tube(np.array([[0, 0, 0], [0, -.060, 0]]), .0009, 4)[:2]]
    for j, w in enumerate((1, 2, 3, 2, 1)):
        for k in range(w): S.append(gem(((k - (w - 1) / 2) * .0092, -.014 - .0105 * j, .001), .0046, 4 if j % 2 else 8, .7))
    q = gem(np.zeros(3), .0068, 8, .6); return ear([("stones", S + [(q[0] * [1, 1.8, 1] + [0, -.072, .001], q[1])], "gem", 0), ("setting", M_, "silver", 1)])


@garment("minaudiere-clutch")
def _():
    bd = [boxy((.076, .042, .017), (0, -.046, 0), .35)]; ln = [tube(np.array([[-.074 + .0185 * i, -.006, .0165], [-.074 + .0185 * i + .010, -.086, .0165]]), .0014, 5)[:2] for i in range(8)]; rim_ = [tube(np.array([[-.077, -.034, z] , [.077, -.034, z]]), .0022, 6)[:2] for z in (.0172,)]
    return slung([("case", bd, "gold", 0), ("rays", ln + rim_, "gold", 1), ("clasp", [gem((-.008, -.002, .004), .008, 10, .7), gem((.008, -.002, .004), .008, 10, .7)] + ring_of(lambda p, a, i: [gem(p + [0, -.046, .0165], .0052, 8, .6)], 8, .016), "gem", 2)], .11, .0014, .030, ("gold", 0))


@garment("starlet-sunglasses")
def _():
    from jewels import part, both, rim, bridge, arm, lens, superellipse, to_face, LENS_C
    o = superellipse(.0335, .0235, 2.3, 84, skew=.006, lift=.010); f = both([rim(o, .0030, .8)]) + [bridge(o, .0032, .006, .003)]; e = to_face(o); st = both([gem(e[i] + [0, 0, .003], .0022, 6, .7) for i in (6, 10, 14, 80)]); return [part("frame", f, "vinyl", 0), part("arms", both([arm(o, .0020, 2.4)]), "vinyl", 0), part("stones", st, "gem", 1), part("lens", both([lens(o)]), "lens", 2)], NO


@garment("velvet-opera-coat")
def _():
    b = Shell(above(1.16), jacket_open(.004, .02, 1.16, 1.45), scoop(.082, .05, .022), arms_to(1.40), offset=lambda x, y, z, a: .0200 + .030 * smooth(.2, 1.4, a), relax=26, thick=.005, bridge=90); sk = open_front(skirt("coat", "velvet", 1.190, .060, .200, folds=8, fold=.026, rows=34, n=220, zone=0, power=.7, legs=.40, clear=.034, sway=.8), 2, 9); on(b, sk)
    ms = [b.mesh("bodice", "velvet", 0), sk] + bind("lining", sk, 2, 9, .0060, "satin", 1); q, n = ring_points(lambda a: 1.440 - .030 * np.cos(a), 140, off=.034, zc=-.004); an = np.linspace(0, PI2, 140, endpoint=False); k = np.abs(wrap(an)) > .30; o = np.argsort(an[k]); c = q[k][o]
    r = .034 * np.sin(np.linspace(.12, np.pi - .12, len(c))) ** .45 * (1 + .12 * np.sin(np.linspace(0, 60, len(c)))); ms.append(finish("collar", *tube(c, r, 14, flat=.9, up=n[k][o])[:2], "satin", 1, w="chest")); ms += [piping("cuff", l, .0115, "satin", 1) for l in sleeves_of(b, .9)]
    ms.append(sewn("clasp", put([hoop(.018, .0040), gem((0, 0, .002), .013, 12, .6)], on_front(0, 1.300, .034), (0, 0, 1)), "gem", 2)); return ms, {"arms": 18, "hide": [sleeve(.05, 1.30), {"y": [.12, 1.40], "arm": [-9, .05], "back": 1}]}


# ================================================================ TEEN MOVIE DIARIES
@garment("checked-crop-jacket")
def _():
    b, ms, ex = jacket("wool", 0, 1.150, 1.72, (.0035, .007), (.074, .10, .022), .0150, .004); ms[0].extras["pattern"] = "plaid"; c, e = lapels(b, "wool", 1, 1.33, .012, .044, .026); ms += c + [piping("edge", l, .0030, "satin", 1) for l in b.loops()] + [buttons([0] * 3, [1.300, 1.245, 1.190], .0078, .022, "gold", 2)]
    ms.append(sewn("pockets", [tube(np.array([on_front(s * (.045 + .055 * k), 1.232, .021) for k in np.linspace(0, 1, 10)]), .0062, 7, flat=.5)[:2] for s in (1, -1)], "satin", 1)); return ms, ex


@garment("knife-pleat-mini")
def _():
    sk = pleats("mini", "wool", 1.070, .735, .055, 0, 22, .016, extras={"pattern": "plaid"}); on(sk); return [sk, piping("band", hem_ring(sk, 0), .0115, "satin", 1), Cloth(sk).sew("kilt", [(28, v) for v in (.10, .22)], lambda p, m, q: put([tube(np.array([[-.022, 0, .010], [.022, 0, .010]]), .0036, 7, flat=.5)[:2]], p, m), "leather", 1), buttons([.052, .052], [1.040, 1.004], .0062, .024, "gold", 2)], {"arms": 8, "hide": [torso(.80, 1.045)]}


@garment("argyle-vest")
def _():
    b = body(climb(vee(1.262, .40), .104), 1.055, off=.0095, sleeve_at=.104, loose=True, fit=.04, bridge=50); ms = [b.mesh("vest", "knit", 0)] + [piping("rib", l, .0050, "knit", 1) for l in b.loops()]; D, L_ = [], []
    for x, y in ((0, 1.200), (.062, 1.200), (-.062, 1.200), (.031, 1.150), (-.031, 1.150), (.093, 1.150), (-.093, 1.150), (0, 1.100), (.062, 1.100), (-.062, 1.100), (.066, 1.300), (-.066, 1.300), (.095, 1.250), (-.095, 1.250)):
        o = np.array([[0, .038], [.022, 0], [0, -.038], [-.022, 0]]); q = np.concatenate([np.linspace(o[i], o[(i + 1) % 4], 5)[:-1] for i in range(4)]); g, t = pillow(q, .0014, 3, .1); g = np.array([on_front(x + u, y + v, .011) + [0, 0, w] for u, v, w in g]);
        if np.isfinite(g).all(): D.append((g, t))
        r = np.array([on_front(x + u, y + v, .0125) for u, v in np.linspace([-.022, -.038], [.022, .038], 8)]); r2 = np.array([on_front(x + u, y + v, .0125) for u, v in np.linspace([.022, -.038], [-.022, .038], 8)]); L_ += [tube(z, .0009, 4)[:2] for z in (r, r2) if np.isfinite(z).all()]
    return ms + [sewn("diamonds", D, "knit", 2), sewn("lines", L_, "satin", 1)], {"hide": [torso(1.09, 1.27)]}


@garment("letterman-jacket")
def _():
    b = Shell(above(1.060), jacket_open(.004, .018), below(1.462), arms_to(.12), offset=.0165, relax=18, thick=.005, bridge=60); ms = [b.mesh("body", "wool", 0)]; on(b)
    for s in (1, -1):
        sl = Shell(lambda x, y, z, a: a - .08, lambda x, y, z, a: 1.82 - a, side(s), offset=lambda x, y, z, a: .0165 + .012 * np.sin(np.pi * np.clip(a / 1.8, 0, 1)), relax=16, thick=.004); ms.append(sl.mesh("sleeve", "leather", 1)); cf = Shell(lambda x, y, z, a: a - 1.74, lambda x, y, z, a: 1.90 - a, side(s), offset=.0110, relax=6); ms += [cf.mesh("cuff", "knit", 0)] + [piping("stripe", l, .0030, "knit", 1) for l in cf.loops()]
    ms += [piping("rib", max(b.loops(), key=lambda l: len(l["p"])), .0068, "knit", 1), buttons([.010] * 5, [1.35 - .062 * i for i in range(5)], .0058, .022, "silver", 2)]; a = np.linspace(.5, PI2 - .5, 30); st = [tube(np.stack([.024 * np.cos(a), .028 * np.sin(a), 0 * a + .003], 1), .0062, 8, flat=.6)[:2]]
    ms += [sewn("letter", put(st, on_front(.078, 1.288, .020), (.3, 0, 1)), "velvet", 1), sewn("patch", put([facet(star2(.022), .004)], on_front(-.080, 1.300, .020), (-.3, 0, 1)), "velvet", 1), sewn("pocket", [tube(np.array([on_front(s * (.060 + .040 * k), 1.165 - .050 * k, .020) for k in np.linspace(0, 1, 10)]), .0038, 7, flat=.6)[:2] for s in (1, -1)], "leather", 1)]
    return ms, {"hide": [sleeve(.05, 1.82), {"y": [1.10, 1.34], "arm": [-9, .05], "back": 1}]}


@garment("dungaree-dress")
def _():
    f = lambda x, y, z, a: np.maximum(np.where(z > 0, np.minimum(1.290 - y, .080 - np.abs(x) + np.maximum(1.18 - y, 0) * 3), 1.18 - y), np.minimum(.010 - np.abs(np.abs(x) - .070), 1.468 - y)); b = Shell(above(1.05), f, no_arms(-.02), offset=.0120, relax=14, bridge=70); sk = skirt("skirt", "denim", 1.070, .700, .070, folds=3, fold=.004, rows=18, n=160, zone=0, power=.9, clear=.0125, legs=.7, sway=.25); on(b, sk); c = Cloth(sk)
    ms = [b.mesh("bib", "denim", 0), sk, piping("waist", hem_ring(sk, 1), .0070, "denim", 0), c.lines("stitch", [(np.linspace(0, 360, 200), np.full(200, .955)), ((0, 0), (.02, 1)), (np.linspace(20, 62, 14), .10 + .16 * np.linspace(0, 1, 14) ** 2), (np.linspace(-20, -62, 14), .10 + .16 * np.linspace(0, 1, 14) ** 2)], .0014, "satin", 1, .001)] + [piping("edge", l, .0024, "satin", 1) for l in b.loops()]
    o = np.array([[-.040, .026], [.040, .026], [.036, -.030], [0, -.040], [-.036, -.030], [-.040, .026]]); ms += [sewn("pocket", [tube(np.array([on_front(u, 1.232 + v, .0145) for u, v in np.concatenate([np.linspace(o[i], o[i + 1], 7) for i in range(5)])]), .0016, 5)[:2]], "satin", 1), buttons([.070, -.070], [1.272, 1.272], .0092, .017, "gold", 2), sewn("pin", put([pillow(heart2(.013), .005, 5)], on_front(.026, 1.246, .015), (0, 0, 1)), "vinyl", 1)]
    return ms, {"hide": [torso(.77, 1.05)], "over": 1}


@garment("penny-loafers")
def _():
    L = Last(off=.0045, point=.004); f = lambda p: .056 - p[:, 1] - .024 * smooth(.02, .08, p @ L.d) + .09 * smooth(.085, .110, p @ L.d); p, t = cut(L.points(), L.tris(), f); T = .018
    ms = [piece("shoe", p, t, "leather", 0), piece("sole", *L.sole(lambda u: T if u < .32 else T * .55, wide=.003, ytop=.008), "leather", 1), piece("strap", *over_foot(L, .108, .0125, .004, .20, -.2), "leather", 0), piece("penny", *on_toe(L, shift([sphere((0, 0, 0), .0068, 12, 7, (1, 1, .4))], (0, 0, .006)), .110, .062), "gold", 2)]; k = int(np.argmin(np.abs(L.S - .128))); P = L.points(.0052).reshape(L.n, L.m, 3)
    u = [P[int(np.argmin(np.abs(L.S - (.150 - .050 * abs(v) ** 2)))), int(np.argmin(np.abs(np.angle(np.exp(1j * (L.ang - (np.pi / 2 + v * 1.1)))))))] for v in np.linspace(-1, 1, 24)]; return pair(ms + [piece("apron", *tube(gaussian_filter1d(np.array(u), 1.2, axis=0, mode="nearest"), .0022, 6)[:2], "leather", 1)]), {"heel": 0, "lift": T * .8, "hide": []}


@garment("striped-knee-socks")
def _():
    sh, ms, ex = socks(.470, "knit", 0, ("knit", 1, .0045), [(.418, .432), (.388, .402)]); return ms, ex


@garment("padded-headband")
def _():
    p, up, _b = band(.036, .010, .6, lo=.02); t = np.linspace(0, 1, 60); r = .0150 + .0100 * np.sin(t * np.pi) ** 2; return [H("band", [tube(p, r, 14, flat=.66, up=up)[:2]], "velvet", 0), H("binding", [tube(p + up * (r * .62)[:, None], .0016, 5)[:2]], "satin", 1)], NO


@garment("locker-tote")
def _():
    st = [facet(star2(.022), .004)]; return slung([("tote", [boxy((.072, .070, .024), (0, -.066, 0), .22, taper=-.06)], "cotton", 0), ("trim", [boxy((.074, .010, .026), (0, -.004, 0), .22), boxy((.070, .012, .0255), (0, -.126, 0), .22)], "leather", 1), ("badges", shift(st, (-.030, -.050, .026)) + shift([pillow(heart2(.016), .004, 4)], (.022, -.074, .026)) + shift([disc(.014, .004)], (-.012, -.096, .026)), "vinyl", 2), ("books", [boxy((.040, .030, .006), (-.014, .012, -.006), .1), boxy((.034, .036, .005), (.010, .014, .008), .1)], "vinyl", 2)], .14, .0052, .036, ("leather", 1))


@garment("heart-note-necklace")
def _():
    ms, c = pendant(.120, step=.0060); c = c + [0, -.018, .003]; ev = [boxy((.020, .014, .0024), (0, 0, 0), .12)]; fl = [tube(np.array([[-.019, .013, .003], [0, -.001, .0036], [.019, .013, .003]]), .0011, 5)[:2]]; return ms + [finish("letter", *merge(shift(ev, c)), "pearl", 1, w="chest"), finish("flap", *merge(shift(fl, c)), "gold", 0, w="chest"), finish("seal", *merge(shift([pillow(heart2(.0062), .003, 5)], c + [0, -.001, .0036])), "vinyl", 2, w="chest")], NO


@garment("instant-camera")
def _():
    lens_ = shift([loft([circle(r, 30, z) for r, z in ((.020, 0), (.020, .010), (.016, .012), (.011, .009), (.0005, .009))])], (0, -.004, .024)); ph = [boxy((.022, .020, .0012), (0, -.058, .012), .1)]
    return in_hand([("body", [boxy((.044, .034, .024), (0, 0, 0), .28), boxy((.040, .012, .016), (0, .036, -.002), .3)], "vinyl", 0), ("lens", lens_ + [boxy((.012, .006, .004), (-.024, .036, .014), .3), boxy((.006, .005, .004), (.026, .036, .014), .3), tube(np.array([[-.044, -.024, .0245], [.044, -.024, .0245]]), .0020, 5)[:2]], "vinyl", 1), ("photo", ph, "pearl", 2)], .020, "cup")


# ================================================================ ROYAL SOCIETY
@garment("assembly-gown")
def _():
    b = body(climb(square(1.322, .080), .100), 1.205, sleeve_at=.100, off=.0066, bridge=40); sk = skirt("skirt", "satin", 1.222, .022, .135, folds=11, fold=.026, power=1.05, legs=.45, rows=32, n=150, zone=0, clear=.010, sway=.7); ov = skirt("veil", "tulle", 1.225, .045, .155, folds=13, fold=.026, power=1.05, legs=.45, rows=26, n=150, zone=1, clear=.015, sway=.8, seed=2, extras={"sheer": .5}); c = Cloth(ov); on(b, sk)
    ms = [b.mesh("bodice", "satin", 0), sk, ov, piping("ribbon", hem_ring(sk, 1), .0100, "satin", 2), ruffle("chemise", neckline(b), .009, down=(0, 1, 0), zone=1, flare=-.2, amp=.0012), piping("neck", neckline(b), .0024, "satin", 2)] + puff(-.22, .40, .040, "satin", 0, trim="satin", neck=.100, base=.009) + embroidered(c, .91, .025, 11, r=.0026, kind="satin", zone=2, size=.020)
    return ms + [bow_at("bow", 0, 1.214, .034, .015, .24, out=.012)], {"arms": 14, "hide": [torso(.12, 1.27)]}


@garment("court-mantua")
def _():
    b = body(climb(square(1.300, .092, 1.38), .110), 1.085, arms=1.02, off=.0068, dip=.05); wide = lambda sk, k: reshape(sk, lambda a, y: (y, 1 + k * np.abs(np.sin(a)) ** 3 * smooth(1.10, .98, y) - .16 * np.cos(a) ** 2 * smooth(1.10, .98, y)))
    un = wide(skirt("petticoat", "brocade", 1.095, .030, .220, folds=13, fold=.016, rows=30, n=170, zone=1, power=.32, clear=.010, legs=.35, sway=.6), .62); ov = open_front(wide(skirt("overskirt", "satin", 1.100, .045, .240, folds=11, fold=.022, rows=30, n=240, zone=0, power=.32, clear=.020, legs=.35, sway=.7, seed=3), .62), 8, 34); on(b, un)
    ms = [b.mesh("bodice", "satin", 0), un, ov, ruffle("neckfrill", neckline(b), .012, down=(0, 1, 0), zone=1, flare=-.1, amp=.002)]
    for s in (1, -1):
        p, w, sw = edge_line(ov, 8, 34, s); u = np.linspace(0, len(p) - 1, 26); i = np.round(u).astype(int); z = {k: np.zeros((1, 3)) for k in ov.morphs}; R_ = [rosette(p[k] + [0, 0, .010], .017 + .010 * j / 26, (s * .3, .1, 1), 7, j) for j, k in enumerate(i[::3])]
        for j, r in enumerate(R_): q, t = merge(r); k = i[::3][j]; ms.append(finish("robing", q, t, "satin", 2, w=np.repeat(w[k:k + 1], len(q), 0), sway=sw[k], morphs={m: np.zeros_like(q) for m in ov.morphs}))
    ms += bind("ovedge", ov, 8, 34, .0050, "gold", 2) + [fronts([0] * 4, [1.265 - .045 * i for i in range(4)], lambda q: bow(.040 - .006 * q, .017 - .002 * q), "satin", 2, "bows", .012)] + hanging(.98, 1.32, .044, .085, "lace", 1, folds=9, fold=.007, sag=.06, sway=.4) + hanging(.98, 1.18, .046, .075, "satin", 0, folds=9, fold=.007, sag=.03, sway=.3) + [piping("hem", hem_ring(un), .0050, "gold", 2)]
    return ms, {"arms": 34, "hide": [torso(.12, 1.25), sleeve(.05, .95)]}


@garment("riding-habit")
def _():
    b = Shell(above(1.085), jacket_open(.0035, .006), scoop(.072, .07, .020), arms_to(1.74), offset=lambda x, y, z, a: .0145 + .006 * bump(a, .3, .4), relax=18, bridge=80, thick=.004); tl = open_front(skirt("tails", "wool", 1.105, .700, .085, folds=6, fold=.014, rows=18, n=200, zone=0, power=.8, clear=.024, legs=.4, sway=.6), 26, 62); sk = skirt("skirt", "wool", 1.100, .030, .185, folds=9, fold=.034, rows=32, n=150, zone=1, power=1.0, clear=.010, legs=.45, sway=.7); on(b, sk)
    c, e = lapels(b, "velvet", 2, 1.36, .016, .050, .030); ms = [b.mesh("coat", "wool", 0), tl, sk] + c + bind("tailedge", tl, 26, 62, .0034, "velvet", 2) + [buttons([s * (.022 + .012 * i / 5) for i in range(5) for s in (1, -1)], [1.330 - .048 * i for i in range(5) for s in (1, -1)], .0060, .021, "gold", 2), piping("waist", hem_ring(sk, 1), .0070, "wool", 0)] + [piping("cuff", l, .0085, "velvet", 2) for l in sleeves_of(b)]
    J_ = [tube(np.stack([.010 * np.sin(k * 9 + q) + .004 * q, 1.440 - .100 * k, np.array([on_front(0, min(y, 1.45), .018)[2] for y in 1.440 - .100 * k]) + .010 * (1 - k)], 1), .0110 * (1 - .3 * k), 8, flat=.5)[:2] for q in range(3) for k in [np.linspace(0, 1, 20)]]; return ms + [sewn("jabot", J_, "lace", 2)], {"arms": 14, "hide": [torso(.12, 1.42), sleeve(.05, 1.67)]}


@garment("spencer-jacket")
def _():
    b, ms, ex = jacket("velvet", 0, 1.212, 1.80, (.004, .030), (.080, .06, .022), .0115, .002, y0=1.21, y1=1.44); on(b); ms += [braid("edge", l, .0032, "gold", 1, .001) for l in b.loops()] + puff(-.18, .34, .022, "velvet", 0, trim="gold", neck=.108, base=.013); ms += [sewn("frogs", [tube(np.array([on_front(s * (.010 + .045 * np.sin(v * np.pi)), y + .009 * np.sin(v * PI2), .016) for v in np.linspace(0, 1, 22)]), .0018, 5)[:2] for y in (1.285, 1.250) for s in (1, -1)], "gold", 1)]; return ms, {"hide": [sleeve(.05, 1.73)]}


@garment("poke-bonnet")
def _():
    M = hat_axes((0, -.75)); k = dense([[.0005, .118], [.064, .114], [.092, .086], [.113, .020], [.120, -.022]], 24); cr, t, g0 = spun(HAT_C + [0, -.022, -.020], M, k[:, 0], k[:, 1]); a = np.linspace(-1.75, 1.75, 50); v = np.linspace(0, 1, 14)
    c0 = HAT_C + [0, -.055, .010]; inner = np.stack([np.sin(a) * .104, np.cos(a) * .112, 0 * a + .020], 1); outer = np.stack([np.sin(a) * .138, np.cos(a) * .156, .100 + .010 * np.cos(a)], 1); G_ = c0 + inner[:, None] * (1 - v[None, :, None]) + outer[:, None] * v[None, :, None]; br = (G_.reshape(-1, 3), grid_tris(50, 14)); lace = ruffle.__name__
    P = [tube(G_[:, -1], .0044, 7)[:2]] + [tube(G_[:, j], .0013, 4)[:2] for j in (4, 7, 10)]; pl = [tube(G_[i, -1] - [0, 0, .004] + np.array([[0, 0, 0], [0, -.008, .002], [0, -.014, -.002]]) * [1, 1, 1], np.array([.006, .007, .003]), 5, flat=.3)[:2] for i in range(1, 49)]
    rb = []
    for s in (1, -1): q = np.array([G_[-1 if s > 0 else 0, 4], [s * .096, 1.575, .030], [s * .072, 1.520, .060], [s * .030, 1.492, .094], [0, 1.488, .104]]); from scipy.interpolate import make_interp_spline; rb.append(tube(make_interp_spline(np.linspace(0, 1, 5), q, 3)(np.linspace(0, 1, 30)), .0095, 7, flat=.22, up=np.tile([s * .6, 0, .8], (30, 1)))[:2])
    rb += put(bow(.036, .016, .110, droop=.3), (.012, 1.484, .112), (0, .1, 1)); fl = sum([rosette(c0 + [s * (.118 - .006 * abs(i)), .070 + .026 * i, .046], .020, (s, .5, .5), 9, i) for s in (1,) for i in (-1, 0, 1)], []); return [H("straw", [(cr, t), br] + P, "knit", 0), H("frill", pl, "lace", 1), H("ribbon", rb + [tube(g0[:, -2] * 1.0, .0085, 7, closed=True, flat=.3, up=g0[:, -2] - HAT_C)[:2]], "satin", 1), H("roses", fl, "satin", 2)], NO


@garment("lace-parasol")
def _():
    n = 16; a = np.linspace(0, PI2, n * 6, endpoint=False); s = np.linspace(0, 1, 16); sc = 1 - .07 * np.abs(np.sin(a * n / 2)) ** .7; R_ = .30; top = .47; f = lambda s, k: np.stack([np.sin(a) * R_ * s * (1 - (1 - k) * s), top - .125 * s ** 1.9 + .012 * (1 - k) * s, np.cos(a) * R_ * s * (1 - (1 - k) * s)], 1)
    can = loft([f(max(v, .01), sc) for v in s]); edge = f(1.0, sc); fr = [sphere(q, .0062, 7, 5) for q in edge[::3]] + [tube(edge, .0030, 5, closed=True)[:2]]; rb = [tube(np.stack([np.sin(k) * R_ * s, top - .128 * s ** 1.9, np.cos(k) * R_ * s], 1), .0018, 4)[:2] for k in np.arange(n) * PI2 / n]
    til = lambda P: [(p @ np.array([[1, 0, 0], [0, .94, -.34], [0, .34, .94]]), t) for p, t in P]; return in_hand([("canopy", til([can]), "satin", 0), ("lace", til(fr), "lace", 1), ("handle", til(rb + [tube(np.array([[0, -.16, 0], [0, .505, 0]]), .0044, 8)[:2], sphere((0, .505, 0), .008, 9, 6)] + [tube(np.stack([.016 - .016 * np.cos(k), -.16 - .020 * np.sin(k), 0 * k], 1), .0048, 8)[:2] for k in [np.linspace(0, np.pi, 14)]]), "gold", 2), ("bow", til(put(bow(.040, .018, .09), (0, .06, .008), (0, 0, 1))), "satin", 0)], .005)


@garment("paisley-shawl")
def _():
    sh = Shell(lambda x, y, z, a: a + .24, lambda x, y, z, a: .80 - a, lambda x, y, z, a: np.where(z > .02, np.abs(x) - .056, 1), lambda x, y, z, a: y - 1.16, below(1.448), offset=.0135, relax=16, thick=.003); on(sh); n = normals(sh.p, sh.T); lp = max(sh.loops(), key=lambda l: len(l["p"]))
    rng = np.random.default_rng(2); P, idx = [], []; ok = np.where((sh.p[:, 1] < 1.40) & (sh.p[:, 1] > 1.12))[0]; pick = []
    for i in rng.permutation(ok):
        if all(np.linalg.norm(sh.p[i] - sh.p[j]) > .052 for j in pick): pick.append(i)
    for k, i in enumerate(pick):
        for g in put([sphere((0, 0, .001), .0125, 9, 6, (.72, 1.2, .16)), sphere((.006, .013, .002), .0055, 7, 5, (1, 1, .3)), sphere((.011, .018, .002), .0028, 6, 4, (1, 1, .4))], sh.p[i] + n[i] * .001, n[i], roll=.6 * (-1) ** k): P.append(g); idx.append(np.full(len(g[0]), i))
    p, t = merge(P); i = np.concatenate(idx); m = finish("paisley", p, t, "velvet", 2, w=sh.w[i], arm=sh.arm[i], morphs={"district": district(p), **{k: v[i] for k, v in sh.m.items()}}); low = np.where((lp["p"][:, 1] < 1.33))[0]; sub = {q: (v[low] if q != "m" else {k: w[low] for k, w in v.items()}) for q, v in lp.items()}
    return [sh.mesh("shawl", "wool", 0), piping("border", lp, .0052, "satin", 1), fringe("fringe", sub, 170, .060, "satin", 1, r=.0022, sway=.45), m], {"hide": [sleeve(.05, .70)]}


@garment("cameo-necklace")
def _():
    p, n = collar(1.486, .0052); r = tube(p, .0072, 8, closed=True, flat=.25, up=n)[:2]; c = p[0] + [0, -.012, .006]; o = np.stack([.0165 * np.cos(np.linspace(0, PI2, 40, endpoint=False)), .0215 * np.sin(np.linspace(0, PI2, 40, endpoint=False))], 1); pr = [sphere((0, .006, .005), .0062, 12, 9, (.85, 1.1, .5)), sphere((-.003, .010, .005), .0055, 10, 7, (1, .9, .5)), tube(np.array([[.001, .001, .005], [.001, -.004, .005], [0, -.012, .004]]), np.array([.003, .0032, .0075]), 8, flat=.5)[:2]]
    return [finish("ribbon", *r, "velvet", 0), finish("cameo", *merge(put([pillow(o, .0045, 5)], c, (0, .1, 1))), "vinyl", 0), finish("profile", *merge(put(pr, c, (0, .1, 1))), "pearl", 1), finish("frame", *merge(put([tube(np.column_stack([o, 0 * o[:, 0]]), .0020, 6, closed=True)[:2]] + [sphere((*q, .001), .0022, 6, 5) for q in o[::3] * 1.12], c, (0, .1, 1))), "gold", 2)], NO


@garment("silk-reticule")
def _():
    s = np.linspace(0, 1, 24); a = np.linspace(0, PI2, 48, endpoint=False); r = .050 * np.sin(np.clip(.02 + s * .84, 0, 1) * np.pi) ** .7 + .016 * smooth(.88, 1, s); pt = loft([np.stack([np.cos(a) * k * (1 + .05 * np.cos(a * 10)), 0 * a - .150 + .150 * v, np.sin(a) * k * (1 + .05 * np.cos(a * 10))], 1) for k, v in zip(r, s)])
    return slung([("silk", [pt], "satin", 0), ("cord", [hoop(.019, .0036, 0)] and [(np.stack([q[:, 0], q[:, 2] - .022, q[:, 1]], 1), t) for q, t in [hoop(.021, .0036)]] + [tube(np.array([[0, -.148, 0], [0, -.160, 0], [0, -.200, 0]]), np.array([.003, .0045, .0095]), 9)[:2]], "gold", 2), ("embroidery", shift(bloom(.018, 6, .15) + turn([leaf(.024), leaf(.024)], .6), (0, -.085, .047)), "satin", 1)], .13, .0026, .030, ("gold", 2))


@garment("regency-slippers")
def _():
    L, ms, ex = flat("satin", 0, .006, .010, ("leather", 1)); P = []
    for ph, tw in ((0, 1), (np.pi, -1)): P.append(tube(np.array([on_shin(.066 + .085 * u, ph + tw * u * PI2 + 1.57, .0032)[0] for u in np.linspace(0, 1, 40)]), .0042, 6, flat=.28)[:2])
    q, d = on_shin(.150, .1, .006); m = merge(P + put(bow(.022, .009, .035), q, d)); return pair(ms + [piece("ribbons", *m, "satin", 1, w=skin_near(m[0])), piece("rosette", *merge(rosette(toe_at(L, .124, .052), .013, L.d * .5 + [0, .86, 0], 9)), "satin", 1)]), ex


@garment("ostrich-court-feathers")
def _():
    c, n = on_hair(.35, 1.25, .024); F = [plume(c + [.010 * i, 0, -.006 * abs(i)], .19 - .018 * abs(i), np.pi / 2 - .26 * i, .035 * (1 if i >= 0 else -1), .021, .04, 20) for i in (-1, 0, 1)]; p, up, _b = band(.026, .004, .6, lo=.05); return [H("plumes", F, "feather", 0), H("band", [tube(p, .0045, 8, flat=.6, up=up)[:2]] + put(ring_of(lambda q, a, i: [sphere(q, .0036, 8, 6)], 10, .017), c + n * .008, (0.2, .5, 1)), "gold", 1), H("jewel", put([gem((0, 0, 0), .013, 12, .6)], c + n * .008, (.2, .5, 1)), "gem", 2)], NO


# ================================================================ MIDNIGHT MAGIC
@garment("witching-hour-gown")
def _():
    b = body(climb(vee(1.255, .30, .010), .100, 1.42), 1.075, arms=1.10, off=.0068, dip=.03); f = lambda a, t: .11 * smooth(.6, 1, t) * np.abs(((a * 9 / PI2) % 1) * 2 - 1) ** 1.0; un = skirt("under", "tulle", 1.090, .030, .255, folds=13, fold=.030, rows=28, n=150, zone=1, power=1.05, clear=.009, legs=.45, sway=.8, extras={"stars": 1, "sheer": .8}); sk = skirt("skirt", "velvet", 1.095, .055, .245, folds=9, fold=.036, rows=32, n=198, zone=0, power=1.05, clear=.018, legs=.45, sway=.8, lift=f)
    on(b, sk); c = Cloth(sk); ms = [b.mesh("bodice", "velvet", 0), un, sk, piping("points", hem_ring(sk), .0026, "silver", 2)] + [piping("neck", neckline(b), .0030, "silver", 2)] + hanging(1.0, 1.95, .042, .130, "velvet", 0, folds=6, fold=.008, sag=.22, hem=(.0030, "silver", 2)) + lacing(1.235, 1.105, 5, .014, "silver", 2)
    ln = skirt("lining", "satin", 1.088, .08, .22, folds=7, fold=.02, rows=14, n=100, zone=0, power=1.05, clear=.005, legs=.45, sway=.8); ms += [ln, c.sew("stars", scatter(34, .25, .85, 2), stars(.020), "silver", 2)]; return ms, {"arms": 16, "hide": [torso(.14, 1.24), sleeve(.05, 1.0)]}


@garment("cobweb-corset")
def _():
    b = body(sweetheart(1.306, .030, .06), 1.045, dip=.06, off=.0064); ms = [b.mesh("corset", "satin", 0)] + [piping("edge", l, .0030, "velvet", 1) for l in b.loops()]; c0 = np.array([.045, 1.215]); W_ = []; an = np.linspace(0, PI2, 13)[:-1] + .2; rr = lambda x, y: np.isfinite(on_front(x, y, .009)).all() and abs(x) < .118 and 1.07 < y < 1.30
    for k in an: P = [on_front(c0[0] + np.cos(k) * r, c0[1] + np.sin(k) * r, .0095) for r in np.linspace(.004, .19, 26) if rr(c0[0] + np.cos(k) * r, c0[1] + np.sin(k) * r)]; W_ += [tube(np.array(P), .0013, 4)[:2]] if len(P) > 3 else []
    for r in (.018, .036, .056, .080, .108):
        for i in range(12):
            u = np.linspace(0, 1, 7); k = an[i] + u * PI2 / 12; q = r * (1 - .16 * np.sin(u * np.pi)); P = [on_front(c0[0] + np.cos(x) * y, c0[1] + np.sin(x) * y, .0095) for x, y in zip(k, q)]
            if all(rr(p[0], p[1]) for p in P): W_.append(tube(np.array(P), .0011, 4)[:2])
    sp = [sphere((0, 0, .004), .0075, 10, 7, (1, 1.2, .8)), sphere((0, .010, .004), .0045, 9, 6)] + [tube(np.array([[0, .003, .004], [s * .012, .006 + .006 * i, .009], [s * .018, -.002 + .010 * i, 0]]), .0009, 4)[:2] for s in (1, -1) for i in range(-1, 3)]; ms += [sewn("web", W_, "silver", 2), sewn("spider", put(sp, on_front(-.052, 1.150, .012), (-.3, 0, 1)), "gem", 1), sewn("straps", [shoulder_strap(s, .080, r=.0030) for s in (1, -1)], "velvet", 1), seam([(-.052, y) for y in np.linspace(1.165, 1.20, 8)], .0008, "silver", 2)]
    return ms, {"hide": [torso(1.09, 1.25)]}


@garment("moon-phase-skirt")
def _():
    sk = skirt("skirt", "velvet", 1.075, .330, .205, folds=11, fold=.030, rows=26, n=176, zone=0, power=.85, clear=.010, legs=.5, sway=.75); on(sk); c = Cloth(sk); a = np.linspace(-np.pi / 2, np.pi / 2, 14); r = .034; S = []
    def moon(p, m, q):  # full in front, new at the back, waxing on one side and waning on the other
        k = min(q, 12 - q); u = np.linspace(-np.pi / 2, np.pi / 2, 26) * 1.25; g = 1 if q < 6 else -1
        if k == 0: return put([sphere((0, 0, 0), .046, 26, 12, (1, 1, .10))], p, m)
        if k == 6: return put([hoop(.042, .0026)], p, m)
        w = .042 * (1 - k / 6.5); return put([tube(np.stack([g * (.044 - w * .75) * np.cos(u) + 0 * u, .042 * np.sin(u), .002 + 0 * u], 1), w * np.cos(u / 1.32) ** .8 + .0010, 8, flat=.22, up=np.tile([0, 0, 1.0], (26, 1)))[:2]], p, m)
    ph = [(i * 30, .60) for i in range(12)]; ms = [sk, piping("waist", hem_ring(sk, 0), .0105, "satin", 1), piping("hem", hem_ring(sk), .0040, "silver", 2), c.sew("moons", ph, moon, "silver", 2), c.sew("stars", scatter(44, .30, .92, 4), stars(.0110), "silver", 2), c.lines("orbit", [(np.linspace(0, 360, 180), .60 + .16 * s + .012 * np.sin(np.linspace(0, PI2 * 6, 180))) for s in (1, -1)], .0018, "silver", 2)]; return ms, {"arms": 16, "hide": [torso(.44, 1.05)]}


@garment("raven-capelet")
def _():
    sh = Shell(lambda x, y, z, a: a + .24, lambda x, y, z, a: .80 - a, lambda x, y, z, a: np.where(z > .02, np.abs(x) - .050, 1), lambda x, y, z, a: y - 1.16, below(1.452), offset=.013, relax=14); n = normals(sh.p, sh.T); rng = np.random.default_rng(6); P, idx = [], []; ids = rng.permutation(len(sh.p)); ids = ids[np.argsort(sh.p[ids, 1])][::max(len(ids) // 520, 1)]
    for i in ids:
        d = n[i] * .30 + np.array([sh.p[i, 0] * 1.5, -1.0, 0]); d /= np.linalg.norm(d); k = np.linspace(0, 1, 6); L = rng.uniform(.050, .070) * (1.35 if sh.p[i, 1] < 1.30 else 1); P.append(tube(sh.p[i] + np.outer(k * L, d) + np.outer(.006 * np.sin(k * 3), n[i]), .0125 * np.sin(np.pi * np.clip(.16 + .82 * k, 0, 1)) ** .7, 5, flat=.16, up=np.tile(n[i], (6, 1)))[:2]); idx.append(np.full(30, i))
    p, t = merge(P); i = np.concatenate(idx); f = finish("feathers", p, t, "feather", 0, w=sh.w[i], sway=.10, arm=sh.arm[i], morphs={"district": district(p), **{k: v[i] for k, v in sh.m.items()}}); on(sh); return [sh.mesh("cape", "velvet", 0), f, sewn("clasp", put([gem((0, 0, .004), .016, 6, .7), hoop(.021, .0032)], on_front(0.052, 1.405, .024), (.2, .1, 1)) + put([gem((0, 0, .004), .016, 6, .7), hoop(.021, .0032)], on_front(-.052, 1.405, .024), (-.2, .1, 1)) + [tube(np.linspace(on_front(.052, 1.402, .026), on_front(-.052, 1.402, .026), 12) + np.outer(np.sin(np.linspace(0, np.pi, 12)), [0, -.018, .012]), .0018, 5)[:2]], "gem", 1, w="chest")], {"hide": [sleeve(.05, .70)]}


@garment("crooked-witch-hat")
def _():
    def bend(a, p): q = p.copy(); h = smooth(.10, .32, p[..., 1]); q[..., 0] += .085 * h ** 1.6; q[..., 1] -= .035 * h ** 2; q[..., 2] -= .040 * h; q[..., 0] *= 1; r = 1 + .07 * np.sin(p[..., 1] * 95) * smooth(.05, .16, p[..., 1]); q[..., 0] = (q[..., 0] - .085 * h ** 1.6) * r + .085 * h ** 1.6; return q
    ms, g0, g, c, ex = brimmed([[.0010, .330], [.014, .290], [.045, .170], [.082, .070], [.112, .0]], [[.112, 0], [.170, -.008], [.225, -.014], [.245, -.010]], (.04, -.10), "velvet", 0, lambda a, p: p + np.stack([0 * p[..., 0], .012 * np.sin(a * 3 + .6)[:, None] * smooth(.12, .24, np.hypot(p[..., 0], p[..., 2])), 0 * p[..., 0]], -1), f=bend, c=HAT_C + [0, -.030, -.004])
    j = 20; k = 0; ms += [hatband(g0, c, (21, 23), "satin", 1, .0105), H("edge", [tube(g[:, -1], .0030, 6, closed=True)[:2]], "satin", 1)]; z = np.array([0, .2, 1.0]); m = g0[0, 22] + [0, .002, .014]; a = np.linspace(-2.2, 2.2, 26); ms += [H("moon", put([tube(np.stack([-.022 * np.cos(a), .022 * np.sin(a), 0 * a], 1), .0068 * np.cos(a / 2.4 * np.pi / 2) ** .6 + .0006, 8)[:2]], m, z), "silver", 2), H("charms", [q for i, d in enumerate((.02, .045, .03)) for q in ([tube(np.array([g0[:, 0].mean(0) + [.006 * i - .006, 0, 0], g0[:, 0].mean(0) + [.006 * i - .006, -d, .004]]), .0009, 4)[:2]] + put([facet(star2(.010), .003)], g0[:, 0].mean(0) + [.006 * i - .006, -d - .008, .004], (0, 0, 1)))], "silver", 2)]; return ms, ex


@garment("crescent-crown")
def _():
    P, a, p, top, out, ax = crown_of(lambda a: 0 * a + .012, arc=1.30); c = p[48] + ax * .052 + out[48] * .004; t = np.linspace(-2.45, 2.45, 40); P.append(tube(put([(np.stack([.036 * np.sin(t), -.036 * np.cos(t), 0 * t], 1), None)], c, out[48] + [0, .1, 0])[0][0], .0085 * np.cos(t / 2.6 * np.pi / 2) ** .7 + .0008, 9)[:2]); S = put([gem((0, 0, 0), .0105, 10, .6)], c + [0, -.002, .003], out[48] + [0, .1, 0])
    for i, h in ((36, .034), (60, .034), (26, .024), (70, .024), (16, .016), (80, .016)): P.append(tube(np.linspace(p[i], p[i] + ax * h, 4), .0014, 5)[:2]); S += put([facet(star2(.0085 + h * .10), .004)], p[i] + ax * (h + .008), out[i])
    return [H("metal", P, "silver", 0), H("stones", S, "gem", 1)], NO


@garment("buckle-witch-boots")
def _():
    L, ms, ex, rim_ = boot("leather", 0, .30, .34, .008, (.022, .012), ("leather", 0), .030, .010, cuff=(.0042, "leather", 0)); B_, K = [], []
    for y in (.10, .155, .210, .262):
        q = np.array([on_shin(y, a, .0125 + .006 * smooth(.16, .30, y))[0] for a in np.linspace(0, PI2, 40, endpoint=False)]); o = q - shin(y); B_.append(tube(q, .0072, 7, closed=True, flat=.25, up=o)[:2]); r, d = on_shin(y, .75, .0165 + .006 * smooth(.16, .30, y)); K += put([tube(np.array([[-.009, .009, 0], [.009, .009, 0], [.009, -.009, 0], [-.009, -.009, 0]]), .0018, 5, closed=True)[:2], tube(np.array([[-.009, 0, .001], [.004, 0, .002]]), .0012, 4)[:2]], r, d)
    m, n_ = merge(B_), merge(K); return pair(ms + [piece("straps", *m, "velvet", 1), piece("buckles", *n_, "silver", 2)]), ex


@garment("ritual-chains")
def _():
    P, S = [], []
    for d, st in ((.045, .0060), (.085, .0068), (.135, .0076)): p, n = long_loop(d, .060, .0052, 160); P += chain(p, n, .0010, st)
    c = p[0] + [0, -.024, .004]; t = np.linspace(-2.4, 2.4, 30); P.append(tube(c + np.stack([.017 * np.sin(t), -.017 * np.cos(t), 0 * t], 1), .0042 * np.cos(t / 2.6 * np.pi / 2) ** .7 + .0005, 8)[:2]); S.append(gem(c + [0, 0, .002], .0075, 8, .7)); p, n = long_loop(.085, .060, .0052, 160); S += [gem(p[i] + [0, -.008, .003], .0046, 6, .8) for i in (0, 9, 18, -9, -18)]; return [finish("chains", *merge(P), "silver", 0), finish("stones", *merge(S), "gem", 1)], NO


@garment("moth-wings")
def _():
    return wings([[[0, 0], [.08, .13], [.22, .22], [.40, .24], [.46, .20], [.40, .10], [.34, .03], [.24, -.03], [.12, -.04]], [[0, -.03], [.12, -.03], [.24, -.06], [.29, -.13], [.24, -.20], [.17, -.22], [.10, -.19], [.04, -.12]]], "velvet", 0, ("satin", 1, .0032), [(0, .28, .12, .034), (0, .28, .12, .016), (1, .19, -.12, .024), (0, .39, .19, .010, "star")], beat=.28)


@garment("coffin-bag")
def _():
    from jewels import rounded
    o = np.array([[-.024, 0], [.024, 0], [.048, -.045], [.026, -.140], [-.026, -.140], [-.048, -.045]]); q = rounded(o, .005, 6); c = np.array([0, -.066]); return slung([("bag", [pillow(q, .020, 5)], "velvet", 0), ("lining", shift([tube(np.column_stack([c + (q - c) * .80, 0 * q[:, 0]]), .0022, 6, closed=True)[:2], tube(np.column_stack([q, 0 * q[:, 0]]), .0034, 6, closed=True)[:2]], (0, 0, .013)), "satin", 1), ("cross", shift([tube(np.array([[0, .026, 0], [0, -.030, 0]]), .0034, 6)[:2], tube(np.array([[-.015, .010, 0], [.015, .010, 0]]), .0034, 6)[:2], gem((0, .010, .002), .0055, 6, .7)], (0, -.060, .021)), "silver", 2)], .12, .0018, .030, ("silver", 2))


@garment("crystal-ball")
def _():
    a = np.linspace(0, PI2, 40, endpoint=False); b_ = [tube(np.stack([r * np.cos(a), 0 * a + y, r * np.sin(a)], 1), w, 7, closed=True)[:2] for r, y, w in ((.034, .012, .0065), (.026, .024, .0045))] + [(lambda q: (q[0] + [np.cos(k) * .032, .002, np.sin(k) * .032], q[1]))(sphere((0, 0, 0), .0075, 9, 6)) for k in np.arange(4) * PI2 / 4]; return in_hand([("glass", [sphere((0, .072, 0), .052, 30, 20)], "crystal", 0), ("spark", [sphere((.018 * np.cos(i * 2.4), .072 + .018 * np.sin(i * 1.7), .018 * np.sin(i * 2.4)), .0032, 6, 5) for i in range(9)] + shift([facet(star2(.017), .006)], (0, .072, 0)), "glow", 1), ("stand", b_, "gold", 2)], .022, "cup")


# ================================================================ DISCO FEVER
@garment("disco-jumpsuit")
def _():
    b = body(halter(.120, .21, .22, 1.20, dw=.030), 1.02, off=.0070); p = wide_legs("legs", "sequin", 1.045, .020, .0072, .085, .56); on(b, p); ms = [b.mesh("top", "sequin", 0), p.mesh("legs", "sequin", 0)] + edges(b, .0024, "gold", 1) + belt(1.060, .017, "gold", 1, .0135, False)
    return ms + [sewn("buckle", put([hoop(.024, .0046), gem((0, 0, .001), .011, 10, .6)], on_front(0, 1.060, .022), (0, 0, 1)), "gold", 1)], {"arms": 10, "hide": [torso(.05, 1.21)]}


@garment("studio-wrap-dress")
def _():
    b = body(climb(vee(1.225, .30, .004), .108, 1.44), 1.085, arms=1.80, off=lambda x, y, z, a: .0070 + .016 * smooth(1.1, 1.75, a)); sk = skirt("skirt", "satin", 1.105, .560, .085, folds=8, fold=.022, rows=24, n=176, zone=0, power=1.1, clear=.0095, legs=.6, sway=.65, lift=lambda a, t: .10 * t ** 1.4 * bump(a, .55, .35)); on(b, sk); c = Cloth(sk)
    ms = [b.mesh("bodice", "satin", 0), sk, piping("neck", neckline(b), .0032, "satin", 1), piping("sash", hem_ring(sk, 1), .0110, "satin", 1), c.lines("edge", [(np.linspace(26, 34, 30), np.linspace(0, 1, 30))], .0026, "satin", 1)] + peter_pan(b, "satin", 1, .046, 1.30); ms.append(sewn("tie", put(bow(.034, .013, .26, droop=.6), on_front(-.092, 1.095, .014), (-.7, 0, 1)), "satin", 1)); return ms, {"hide": [torso(.70, 1.20), sleeve(.05, 1.70)]}


@garment("power-shoulder-blazer")
def _():
    b = Shell(above(1.000), jacket_open(.004, .024, 1.05, 1.44), scoop(.076, .07, .022), arms_to(1.55), offset=lambda x, y, z, a: .0190 + .026 * np.exp(-((a - .02) / .16) ** 2) * smooth(1.36, 1.44, y) + .006 * smooth(.2, 1.4, a), relax=16, bridge=90, thick=.006); on(b); c, e = lapels(b, "satin", 1, 1.24, .012, .040, .040); ms = [b.mesh("blazer", "wool", 0)] + c + [piping("edge", l, .0030, "satin", 1) for l in b.loops()]
    ms += [buttons([.022, -.022, .022, -.022], [1.165, 1.165, 1.105, 1.105], .0095, .025, "gold", 2), sewn("pockets", [boxy((.034, .0095, .003), on_front(s * .078, 1.070, .024), .4) for s in (1, -1)], "wool", 0)] + [piping("sleeveroll", l, .0120, "satin", 1) for l in sleeves_of(b)]; return ms, {"hide": [sleeve(.05, 1.48), {"y": [1.04, 1.30], "arm": [-9, .05], "back": 1}]}


@garment("roller-shorts")
def _():
    b = pants("shorts", "satin", 1.075, .830, .0075, baggy=.006, relax=12); on(b); ms = [b.mesh("shorts", "satin", 0)] + belt(1.066, .0120, "knit", 1, .0125, False) + [piping("binding", l, .0038, "satin", 1) for l in b.loops() if l["p"][:, 1].mean() < .95]; P = []
    for s in (1, -1):
        for d in (0, .016): q = []; 
        for y in np.linspace(1.055, .855, 22): o = np.array([0, y, .012]); v = np.array([s, 0, .10]); v /= np.linalg.norm(v); q.append(o + v * (ray(o, v, True) + .0105))
        P.append(tube(gaussian_filter1d(np.array(q), 1.5, axis=0, mode="nearest"), .0062, 6, flat=.35)[:2])
    ms.append(finish("stripes", *merge(P), "satin", 1)); return ms, {"hide": [torso(.85, 1.05)]}


@garment("fringed-suede-vest")
def _():
    b, ms, ex = jacket("leather", 0, 1.095, .06, (.040, .058), (.090, .06, .022), .0130, 0, fit=.01); on(b); lp = min(b.loops(), key=lambda l: l["p"][:, 1].min()); k = np.where(lp["p"][:, 1] < 1.115)[0]; sub = lambda i: {q: (v[i] if q != "m" else {m: w[i] for m, w in v.items()}) for q, v in lp.items()}; a = np.argsort(np.arctan2(lp["p"][k, 0], -lp["p"][k, 2])); ms += [fringe("fringe", sub(k[a]), 130, .150, "leather", 0, r=.0026, sway=.5)] + [piping("lace", l, .0030, "leather", 1) for l in b.loops()]
    F = []; 
    for s in (1, -1): F += put(bloom(.020, 6, .2) + shift(bloom(.011, 6, .3), (0, 0, .004)), on_front(s * .086, 1.300, .018), (s * .3, 0, 1)) + put([leaf(.022)], on_front(s * .086, 1.270, .018), (s * .3, 0, 1), roll=-1.4)
    ms += [sewn("flowers", F, "leather", 2), sewn("conchos", [sphere(on_front(s * .064, y, .020), .0070, 10, 6, (1, 1, .4)) for s in (1, -1) for y in (1.215, 1.165, 1.120)], "silver", 2)]; return ms, {"hide": []}


@garment("aerobics-leotard")
def _():
    b = body(climb(scoop(.095, .115, .06), .098, 1.36), .985, off=.0044, arms=.02, bridge=20, fall=False); u = Shell(below(1.0), lambda x, y, z, a: y - .885 - .95 * np.maximum(np.abs(x) - .016, 0), no_arms(.02), offset=.0042, relax=10); tg = Shell(below(.98), no_arms(.1), offset=.0020, relax=1, thick=0); ms = [tg.mesh("tights", "stocking", 1, hem=False), b.mesh("leotard", "satin", 0, hem=False), u.mesh("seat", "satin", 0, hem=False)] + edges(b, .0028, "satin", 2) + [piping("leg", l, .0026, "satin", 2) for l in u.loops()]
    b_ = belt(1.105, .0130, "knit", 2, .0100, False); ms += b_ + [seam([(-.112 + .19 * k, 1.300 - .34 * k + d) for k in np.linspace(0, 1, 30)], .0055, "satin", z, .0062, flat=.4) for d, z in ((0, 2), (-.026, 1), (-.052, 2))]; return ms, {"hide": [torso(1.0, 1.26)]}


@garment("slouch-neck-sweatshirt")
def _():
    b = Shell(above(1.135), lambda x, y, z, a: 1.372 + .32 * np.maximum(x, -.03) - y + 1.5 * np.maximum(x - .10, 0), arms_to(1.15), offset=lambda x, y, z, a: .0125 + .016 * smooth(.1, .9, a), relax=16, thick=.004, bridge=50).drape(.07, gravity=.9, frames=20, bend=1.4, gap=.008); on(b); ms = [b.mesh("sweat", "cotton", 0)] + [piping("rawedge", l, .0042, "cotton", 0) for l in b.loops()]
    z = np.array([[-.030, .040], [.018, .040], [-.004, .008], [.026, .008], [-.022, -.050], [-.004, -.008], [-.034, -.008]]); from jewels import rounded; q, t = pillow(rounded(z, .003, 4), .003, 5, .1); q = np.array([on_front(u + .008, v + 1.232, .0145) + [0, 0, w] for u, v, w in q]); return ms + [finish("bolt", q, t, "vinyl", 1), sewn("splash", [sphere(on_front(x, y, .0145), r, 9, 5, (1, 1, .25)) for x, y, r in ((.066, 1.275, .008), (.078, 1.225, .005), (-.060, 1.200, .007), (-.072, 1.262, .005), (.052, 1.180, .006))], "vinyl", 2)], {"hide": [torso(1.17, 1.32), sleeve(.3, 1.07)]}


@garment("rainbow-platforms")
def _():
    L = Last(off=.0045, point=.006); f = lambda p: np.minimum(.060 - p[:, 1] - .040 * smooth(.03, .09, p @ L.d) + .09 * smooth(.100, .126, p @ L.d), 9); p, t = cut(L.points(), L.tris(), f); th, T = .30, .046; ms = [piece("upper", p, t, "vinyl", 0)]
    for k, z in enumerate((1, 2, 0)): ms.append(piece(f"layer{k}", *L.sole(lambda u, k=k: T * (k + 1) / 3 if u > .42 else .004, wide=.0040 + .0012 * (k % 2), ytop=.005 - T * k / 3 * 0), "vinyl", z)) if k == 2 else ms.append(piece(f"layer{k}", *[q for q in L.sole(lambda u, k=k: (T * (k + 1) / 3 - .002) if u > .42 else .002, wide=.0062 - .0004 * k, ytop=.004)], "vinyl", z))
    h = heel_post(th, T, .030, .026, L, square=True); m, q, D = ankle(.090, .0070); ms += [piece("heel", *h, "vinyl", 2, w=bone_mix(len(h[0]), footL=1)), piece("strap", *m, "vinyl", 1), piece("star", *on_toe(L, [facet(star2(.022), .006)], .124, .056), "vinyl", 2)]; return pair(ms), {"heel": th, "lift": lift_of(th, T), "hide": []}


@garment("sweat-headband")
def _():
    a = np.linspace(0, PI2, 90, endpoint=False); from hair import scalp
    q = np.array([scalp(a, 0 * a + .52 + .10 * np.cos(a) + d, .019) for d in (-.045, 0, .045)]); return [H("band", [tube(q[0], .0085, 9, closed=True, flat=.6, up=q[0] - HEAD_C)[:2], tube(q[2], .0085, 9, closed=True, flat=.6, up=q[2] - HEAD_C)[:2]], "knit", 0), H("stripe", [tube(q[1], .0090, 9, closed=True, flat=.65, up=q[1] - HEAD_C)[:2]], "knit", 1)], NO


@garment("mirrorball-bag")
def _():
    M_ = []; r = .050
    for i in range(13):
        e = -np.pi / 2 + np.pi * (i + .5) / 13; n = max(int(26 * np.cos(e)), 3)
        for k in range(n): a = PI2 * (k + .5 * (i % 2)) / n; d = np.array([np.cos(e) * np.sin(a), np.sin(e), np.cos(e) * np.cos(a)]); M_ += put([boxy((.0052, .0052, .0012), (0, 0, 0), .1, 8, 6)], d * r + [0, -.056, 0], d, up=(0, 1, .001) if abs(d[1]) < .95 else (1, 0, 0))
    return slung([("core", [sphere((0, -.056, 0), r * .985, 26, 18)], "vinyl", 1), ("mirrors", M_, "silver", 0), ("cap", [sphere((0, -.004, 0), .012, 12, 8, (1, .6, 1))], "gold", 2)], .11, .0018, .034, ("gold", 2))


@garment("lucite-disc-earrings")
def _():
    P = []; 
    return ear([("discs", shift([disc(.0130, .003)], (0, -.016, 0)) + shift([disc(.0200, .003)], (0, -.054, 0)), "vinyl", 0), ("inner", shift([disc(.0070, .0045)], (0, -.016, 0)) + shift([disc(.0110, .0045)], (0, -.054, 0)), "vinyl", 1), ("links", [sphere((0, 0, 0), .0042, 10, 7), tube(np.array([[0, 0, 0], [0, -.034, 0]]), .0010, 5)[:2]], "gold", 2)])


@garment("oversized-disco-shades")
def _():
    from jewels import part, both, rim, bridge, arm, lens, superellipse
    o = superellipse(.0375, .0300, 2.6, 84, drop=-.08); o[:, 1] -= .003; f = both([rim(o, .0032, .8)]) + [bridge(o, .0034, .008, .002), ]; return [part("frame", f, "vinyl", 0), part("arms", both([arm(o, .0021, 2.6)]), "gold", 1), part("lens", both([lens(o)]), "lens", 2)], NO
