"""Story collections 1 to 5: Once Upon a Dream, Enchanted Garden, Ballet Academy, Under the Sea, The 2004 Closet."""
from atelier import *
from atelier import _from_loop


# ================================================================ ONCE UPON A DREAM
@garment("briar-ballgown")
def _():
    b = body(sweetheart(1.306, .026, .03), 1.090, dip=.045)
    sk = skirt("skirt", "satin", 1.105, .028, .390, folds=12, fold=.050, power=.78, legs=.35, rows=32, n=168, zone=0, clear=.009, drape={"bend": .8})
    ov = skirt("swags", "satin", 1.110, .46, .345, folds=14, fold=.016, power=.76, legs=.35, rows=22, n=182, zone=1, clear=.024, lift=swags(7, .17))
    c, o = Cloth(sk), Cloth(ov); on(b, sk)
    band_, lp = bardot(1.350, frill=False, kind="satin", zone=1); pts = [(i * 360 / 7 + 360 / 14, .985) for i in range(7)]
    ms = [b.mesh("bodice", "brocade", 0), sk, ov, *band_, piping("waist", hem_ring(sk, 1), .0065, "gold", 2), ruffle("swaglace", hem_ring(ov), .026, zone=1, flare=.4), piping("hem", hem_ring(sk), .0065, "gold", 2)]
    ms += [o.sew("caught", pts, roses(.050), "satin", 0), o.sew("caughtleaves", [(d + s, v) for d, v in pts for s in (-8, 8)], leaves(.055), "satin", 2)]
    ms += embroidered(c, .88, .040, 9, r=.0028, size=.026)
    ms.append(sewn("corsage", rosette(on_front(0, 1.318) + [0, 0, .020], .026, (0, .15, 1), 10), "satin", 0)); ms += [seam([(s * (.020 + .035 * k), 1.10 + .19 * k) for k in np.linspace(0, 1, 20)], .0022, "gold", 2) for s in (1, -1)]
    return ms, {"arms": 32, "hide": [torso(.12, 1.25)]}


@garment("tower-kirtle")
def _():
    b = body(climb(scoop(.092, .070, .03), .094), 1.050, arms=1.15, off=.0070, bridge=50)
    sk = skirt("skirt", "velvet", 1.070, .018, .215, folds=10, fold=.040, power=1.1, legs=.45, rows=34, n=160, zone=0, clear=.009, sway=.8)
    on(b, sk); c = Cloth(sk); ms = [b.mesh("bodice", "velvet", 0), sk, braid("neck", neckline(b), .0036), piping("hem", hem_ring(sk), .0085, "brocade", 2)]
    ms += hanging(1.02, 1.92, .045, .125, "velvet", 0, folds=5, fold=.007, sag=.26, hem=(.0055, "gold", 2), power=1.2) + hanging(1.02, 1.80, .034, .040, "satin", 1, folds=9, fold=.002, sag=0, name="undersleeve", sway=.1)
    q, n = waist_ring(1.060, .0165, .055); ms.append(W("girdle", chain(q, n, .0026, .015), "gold", 2)); u = np.arange(0, 32); e = [on_front(0, 1.005 - .016 * i, .018) for i in u]
    ms.append(finish("drop", *merge([sphere(v, .0052 if i % 4 else .0085, 9, 6) for i, v in enumerate(e)]), "gold", 2, sway=np.repeat(.5 * (u / 32) ** 1.2, 54 if len(sphere((0, 0, 0), 1, 9, 6)[0]) == 54 else len(sphere((0, 0, 0), 1, 9, 6)[0]))))
    ms.append(c.lines("panel", [(np.linspace(s * 7, s * 15, 40), np.linspace(.02, 1, 40)) for s in (1, -1)], .0040, "gold", 2)); ms.append(c.sew("fleurs", [(0, v) for v in np.linspace(.16, .94, 8)], stars(.026), "gold", 2))
    return ms, {"arms": 16, "hide": [torso(.12, 1.24), sleeve(.05, 1.0)]}


@garment("sugar-rose-gown")
def _():
    b = body(climb(sweetheart(1.300, .02), .104), 1.095, sleeve_at=.104, off=.0066); ts = tiers("tulle", [(1.10, .03, .370, 19, .024, 0), (1.10, .27, .330, 18, .022, 1), (1.10, .50, .275, 17, .020, 0), (1.10, .72, .205, 16, .018, 1)], extras={"sheer": .85})
    un = skirt("lining", "satin", 1.10, .05, .33, folds=9, fold=.02, rows=20, n=120, zone=0, power=.8, clear=.006, legs=.45, sway=.7); on(b, *ts)
    ms = [b.mesh("bodice", "satin", 0), un] + ts + [ruffle(f"frill{i}", hem_ring(t), .030, kind="satin", zone=1 - i % 2, flare=.5, amp=.009, freq=.7) for i, t in enumerate(ts)] + puff(-.22, .52, .066, "tulle", 1, trim="satin", neck=.104, base=.009)
    ms += [Cloth(t).sew("buds", [(k * 360 / 11 + i * 14, .97) for k in range(11)], roses(.026), "satin", 2) for i, t in enumerate(ts[1:])]
    ms += [bow_at("bow", 0, 1.105, .075, .034, .30, out=.016), piping("neck", neckline(b), .0030, "satin", 2), beads("pearls", neckline(b), .0034, .012, "pearl", 1, out=.004)]
    return ms, {"arms": 30, "hide": [torso(.12, 1.25)]}


@garment("herald-capelet")
def _():
    ms, _c = cape(1.02, .10, "velvet", 0, 34, ("gold", .0044)); m = ms[0]; G_ = m.p.reshape(80, 30, 3)
    P, A_ = [], []
    for i in range(4, 80, 8):
        q = G_[i, 23]; o = q * [1, 0, 1]; o = o / np.linalg.norm(o); P += put([facet(star2(.024, .5, 4), .006)] + ring_of(lambda p, a, k: [sphere(p, .0036, 7, 5)], 4, .026, start=np.pi / 4), q + o * .005, o)
    ms.append(finish("crests", *merge(P), "gold", 2, w="chest", sway=.45)); e = np.concatenate([G_[:, 27]]); ms.append(finish("border", *tube(e + [0, 0, 0], .0030, 6)[:2], "gold", 2, w="chest", sway=.8))
    cl = G_[[0, -1], 1]; ms.append(finish("clasp", *merge([gem(q + [0, -.004, .006], .013, 10, .6) for q in cl] + [tube(np.linspace(cl[0], cl[1], 12) + np.outer(np.sin(np.linspace(0, np.pi, 12)), [0, -.020, .030]), .0026, 6)[:2]]), "gem", 1, w="chest"))
    return ms, {"hide": []}


@garment("glass-bow-slippers")
def _():
    L, ms, ex = pump("crystal", 0, ("silver", 2), ("crystal", 0), th=.46, r=(.018, .0070), point=.010)
    ms.append(piece("bow", *on_toe(L, bow(.036, .017, 0)), "crystal", 1)); ms.append(piece("stone", *on_toe(L, [gem((0, 0, .010), .0078, 10, .6)]), "gem", 1)); return pair(ms), ex


@garment("briar-tiara")
def _():
    P, a, p, top, out, ax = crown_of(lambda a: .010 + .046 * np.abs(np.cos(a * 2.6)) ** 3 * np.exp(-(a / 1.0) ** 2) + .012, arc=1.35, bars=0); S = []
    for s in (0, 1): u = np.linspace(0, 1, 90); q = np.stack([np.interp(u * 95, np.arange(96), (p + (top - p) * (.5 + .42 * np.sin(np.arange(96) * .33 + s * np.pi))[:, None])[:, k]) for k in range(3)], 1); P.append(tube(q, .0019, 6)[:2])
    for i in range(8, 92, 13): S += rosette(p[i] * .45 + top[i] * .55 + out[i] * .004, .0125 if i != 47 else .017, out[i], 9, i)
    T = [gem(top[i], .0045, 8, .7, out[i]) for i in range(4, 94, 9)]
    return [H("metal", P, "gold", 0), H("roses", S, "satin", 1), H("stones", T, "gem", 2)], NO


@garment("true-heart-pendant")
def _():
    ms, c = pendant(.095, step=.0060, wire=.0011); c = c + [0, -.020, .004]
    ms += [finish("heart", *merge(shift([pillow(heart2(.017), .008, 7)], c)), "gem", 1, w="chest"), finish("rim", *merge(shift([tube(np.column_stack([heart2(.0190, 50), np.zeros(50)]), .0017, 6, closed=True)[:2]] + ring_of(lambda p, a, i: [], 1, 1) + [tube(np.array([[s * .004, .018, 0], [s * .022, .030, -.002], [s * .034, .020, -.004], [s * .026, .012, -.002]]), .0016, 6)[:2] for s in (1, -1)], c)), "gold", 0, w="chest")]
    return ms, NO


@garment("lace-gauntlets")
def _():
    sh, ms, ex = gloves(1.05, 1.98, "lace", 0, .0026, ("satin", 1, .0028)); P = []
    for k in range(6):
        for s in (1, -1): q, d = on_arm(1.15 + .13 * k, 20 + s * 16, .006); P.append(sphere(q, .0030, 7, 5)); r, d2 = on_arm(1.15 + .13 * (k + 1), 20 - s * 16, .006); P.append(tube(np.linspace(q, r, 4), .0014, 5)[:2])
    return ms + pair([A("lacing", P, "satin", 1)]), {"hide": []}


@garment("rose-scepter")
def _():
    s = np.linspace(-.12, .26, 40); st = [tube(np.stack([.003 * np.sin(s * 30), s, .003 * np.cos(s * 30)], 1), .0046, 8)[:2]] + [sphere((0, y, 0), .008, 10, 7, (1, .6, 1)) for y in (-.12, .04, .25)]
    lf = [(p @ np.array([[0, 1, 0], [np.cos(k), 0, np.sin(k)], [-np.sin(k), 0, np.cos(k)]]) + [0, .262, 0], t) for k in np.arange(5) * PI2 / 5 for p, t in [leaf(.05, .3, .5)]]
    return in_hand([("staff", st, "gold", 0), ("rose", rosette(np.array([0, .295, 0]), .050, (0, .6, 1), 13), "velvet", 1), ("leaves", lf + turn([tube(np.array([[0, .10, .004], [.03, .13, .01], [.045, .16, .01]]), .0022, 5)[:2]], 0) + shift(turn([leaf(.035)], -.8), (.02, .125, .008)), "satin", 2)])


@garment("mirror-reticule")
def _():
    fr = [tube(np.stack([.040 * np.cos(a), .052 * np.sin(a) - .056, 0 * a], 1), .0052, 8, closed=True)[:2] for a in [np.linspace(0, PI2, 50, endpoint=False)]]; curl = [tube(np.stack([s * (.016 + .012 * np.cos(u)), .004 + .010 * np.sin(u), 0 * u], 1), .0022, 6)[:2] for s in (1, -1) for u in [np.linspace(-1, 4, 24)]]
    body_ = [pillow(np.stack([.041 * np.cos(a), .053 * np.sin(a) - .056], 1), .020, 6) for a in [np.linspace(0, PI2, 44, endpoint=False)]]
    gl = shift([disc(.027, .0024)], (0, -.056, .0195)); gl = [(p * [1, 1.22, 1] + [0, .0123, 0], t) for p, t in gl]
    return slung([("bag", body_, "velvet", 0), ("mirror", gl, "silver", 1), ("frame", fr + curl + [tube(np.stack([.029 * np.cos(a), .036 * np.sin(a) - .056, .0195 + 0 * a], 1), .0024, 6, closed=True)[:2] for a in [np.linspace(0, PI2, 40, endpoint=False)]] + shift([tube(np.array([[0, -.110, 0], [0, -.150, 0]]), np.array([.003, .009]), 9)[:2]], (0, 0, 0)), "gold", 2)], .13)


@garment("tower-hennin")
def _():
    M = hat_axes((0, -.50)); k = dense([[.0008, .315], [.018, .285], [.066, .13], [.112, .0], [.121, -.028]], 40); cr, t, g = spun(HAT_C + [0, -.012, .004], M, k[:, 0], k[:, 1]); tip = g[:, 0].mean(0)
    def spiral(u):
        i, j = u * 420 % 96, u * 38.9; a, b = i.astype(int), j.astype(int); f, h = (i - a)[:, None], (j - b)[:, None]; a2 = (a + 1) % 96
        return (g[a, b] * (1 - f) + g[a2, b] * f) * (1 - h) + (g[a, b + 1] * (1 - f) + g[a2, b + 1] * f) * h
    sp = [tube(spiral(np.linspace(.06, .93, 260)), .0032, 6)[:2]]
    u, v = np.meshgrid(np.linspace(-1, 1, 15), np.linspace(0, 1, 34), indexing="ij"); P = tip + np.stack([u * (.012 + .15 * v ** .8), .01 - .78 * v ** 1.25, -.02 - .13 * np.sin(v * 2.4) + .02 * np.cos(u * 6) * v], -1)
    veil = finish("veil", P.reshape(-1, 3), grid_tris(15, 34), "tulle", 1, w=bone_mix(15 * 34, head=1.0), torso=False, sway=.9 * v.reshape(-1) ** 1.4, uv=np.stack([u.reshape(-1) * .1, v.reshape(-1) * .8], 1), extras={"stars": 1})
    return [H("cone", [(cr, t)], "satin", 0), H("spiral", sp + [tube(g[:, -2], .0062, 8, closed=True)[:2]], "gold", 2), veil, H("tip", [sphere(tip, .009, 12, 8)], "pearl", 2)], {"hide": [], "hat": 1.712}


# ================================================================ ENCHANTED GARDEN
@garment("foxglove-dress")
def _():
    b = body(sweetheart(1.300, .02, .06), 1.10, off=.0062); ms = [b.mesh("bodice", "satin", 0)]
    for q, (y1, fl, z, n) in enumerate(((.52, .205, 1, 7), (.60, .185, 0, 7), (.72, .150, 0, 6))):
        f = lambda a, t, n=n, q=q: -.075 * smooth(.45, 1, t) * (np.abs(np.cos((a + q * .45) * n / 2)) ** .8 - .55)
        sk = skirt(f"petals{q}", "satin", 1.118 - .001 * q, y1, fl, folds=n, fold=.030, power=.62, rows=22, n=196, zone=z, clear=.008 + .004 * q, legs=.5, sway=.7, lift=f, seed=q)
        ms += [sk, piping(f"petaledge{q}", hem_ring(sk), .0026, "satin", 2)]
    c = Cloth(ms[-2]); ms.append(c.sew("dew", scatter(24, .35, .92), stones(.0062), "gem", 2)); on(b); P, L_ = [], []
    for i, (x, y, r) in enumerate(((.085, 1.318, .026), (.050, 1.300, .020), (.104, 1.285, .017), (-.036, 1.115, .022), (.005, 1.122, .028), (.046, 1.112, .020))):
        P += put(bloom(r, 6, .5, seed=i), on_front(x, y, .010) + [0, 0, .008], (x * 4, .1, 1)); L_ += put(turn([leaf(r * 1.6)], i * 2.2) + turn([leaf(r * 1.5)], i * 2.2 + 2), on_front(x, y, .009), (x * 4, .1, 1))
    return ms + [sewn("flowers", P, "satin", 1), sewn("greens", L_, "satin", 2), sewn("strap", [shoulder_strap(s, .082, r=.0030) for s in (1, -1)], "satin", 2)], {"arms": 20, "hide": [torso(.80, 1.25)]}


@garment("dandelion-dress")
def _():
    b = body(climb(scoop(.080, .030, .02), .110), 1.075, off=.0070, arms=.02); sk = skirt("skirt", "tulle", 1.090, .640, .150, folds=9, fold=.012, rows=20, n=140, zone=0, power=.55, clear=.010, sway=.7, extras={"sheer": .9}); ln = skirt("lining", "satin", 1.09, .66, .135, folds=5, fold=.005, rows=14, n=110, zone=0, power=.55, clear=.007, sway=.6)
    c = Cloth(sk); rng = np.random.default_rng(3); on(b, sk)
    def seed(ctr, m, q):
        L = .030 * (.8 + .5 * rng.random()); m = m + rng.normal(0, .22, 3); m /= np.linalg.norm(m); u = np.cross(m, [.3, 1, .2]); u /= np.linalg.norm(u); v = np.cross(m, u); return [tube(np.array([ctr, ctr + m * L]), .0009, 3)[:2]] + [tube(np.array([ctr + m * L, ctr + m * (L + .008) + (np.cos(k) * u + np.sin(k) * v) * .013]), np.array([.0011, .0004]), 3)[:2] for k in np.arange(7) * PI2 / 7]
    ms = [b.mesh("bodice", "knit", 1), ln, sk, c.sew("seeds", scatter(300, .06, 1.0), seed, "feather", 0), piping("waist", hem_ring(sk, 1), .0095, "satin", 1)] + edges(b, .0034, "satin", 1)
    ms.append(sewn("bloom", sum([put(bloom(.030 - .004 * k, 11, .15 + .22 * k, .22, seed=k * .3), on_front(.055, 1.10, .014), (.25, .1, 1)) for k in range(4)], []), "satin", 2)); return ms, {"arms": 20, "hide": [torso(.72, 1.33)]}


@garment("leaf-bodice")
def _():
    b = body(sweetheart(1.296, .030, .07), 1.085, dip=.05, off=.0060); P, V_ = [], []
    for r_, (y, n) in enumerate(((1.125, 7), (1.165, 6), (1.205, 7), (1.245, 6), (1.280, 7))):
        for x in np.linspace(-.105, .105, n) * (1 if y > 1.22 or y < 1.13 else .92):
            c = on_front(x, y, .008); z = (x * 7, .25, 1); g = turn([leaf(.060, .30, .12)], -np.pi / 2 + x * 2.5); P += put(shift(g, (0, .022, .002 + .001 * r_)), c, z); V_ += put(turn([tube(np.array([[0, 0, .0065], [.028, 0, .0115], [.054, 0, .0065]]), .0009, 4)[:2]], -np.pi / 2 + x * 2.5), c + [0, .022, .001 * r_], z)
    return [b.mesh("bodice", "satin", 0), sewn("leaves", P, "satin", 0), sewn("veins", V_, "gold", 1)] + [piping("edge", l, .0030, "satin", 2) for l in b.loops()] + [sewn("strap", [shoulder_strap(s, .082, r=.0026) for s in (1, -1)], "satin", 2)], {"hide": [torso(1.12, 1.24)]}


@garment("tulip-skirt")
def _():
    ms = []
    for q in range(2):
        s = 1 if q else -1; sk = skirt(f"petal{q}", "satin", 1.065, .640, .060, folds=4, fold=.010, rows=24, n=190, zone=q, power=.55, clear=.0085 + .006 * q, legs=.6, sway=.45, lift=lambda a, t, s=s: .20 * t ** 1.5 * bump(a, s * .45, .62) + .035 * t * np.cos(a) ** 2)
        reshape(sk, lambda a, y: (y, 1 + .10 * np.sin(np.pi * np.clip((1.065 - y) / .42, 0, 1)) - .10 * smooth(.80, .64, y))); ms += [sk, piping(f"lip{q}", hem_ring(sk), .0036, "satin", 2)]
    on(*ms[::2]); ms.append(piping("waist", hem_ring(ms[2], 0), .0095, "satin", 2)); ms.append(sewn("stem", put(turn([leaf(.075, .22, .3)], 2.3) + turn([leaf(.060, .22, .3)], .6), on_front(.05, 1.055, .014), (.3, .1, 1)), "satin", 2)); return ms, {"arms": 10, "hide": [torso(.76, 1.04)]}


@garment("swallowtail-wings")
def _():
    return wings([[[0, 0], [.05, .16], [.18, .33], [.36, .42], [.45, .38], [.41, .22], [.31, .06], [.12, -.02]], [[0, -.02], [.14, -.03], [.28, -.06], [.30, -.16], [.26, -.25], [.27, -.40], [.23, -.42], [.20, -.29], [.10, -.24], [.03, -.11]]],
                 spots=[(0, .34, .33, .030), (0, .27, .25, .020), (0, .36, .24, .015), (1, .22, -.13, .026), (1, .24, -.21, .016)], vein=("velvet", 1, .0046))


@garment("dragonfly-wings")
def _():
    return wings([[[0, 0], [.10, .09], [.26, .20], [.44, .29], [.52, .30], [.51, .25], [.38, .15], [.20, .04]], [[0, -.03], [.12, -.02], [.30, .02], [.47, .06], [.50, .02], [.44, -.05], [.28, -.08], [.10, -.07]]], spots=[(0, .475, .285, .014), (1, .455, .030, .014)], vein=("gold", 1, .0024), veins=16, beat=.5)


@garment("toadstool-cap")
def _():
    ms, g0, g, c, ex = brimmed([[.0005, .105], [.050, .098], [.105, .064], [.140, .010]], [[.140, .010], [.150, -.008], [.140, -.020], [.108, -.012]], (.10, -.10), "velvet", 0, hat=1.710); S = []
    for i, (k, j, r) in enumerate(((2, 14, .017), (12, 19, .012), (84, 18, .014), (24, 13, .015), (72, 12, .011), (40, 18, .016), (56, 14, .013), (93, 22, .010), (30, 22, .012), (64, 22, .012), (8, 7, .012), (48, 7, .014))): q = g0[k, j]; S += put([sphere((0, 0, 0), r, 12, 7, (1, 1, .3))], q, q - c)
    gl = [tube(np.array([g[k, 13] , g[k, 19] + [0, .001, 0]]), .0018, 4)[:2] for k in range(0, 120, 3)]
    return ms + [H("spots", S, "cotton", 1), H("gills", gl, "satin", 1), H("ladybird", put([sphere((0, 0, .004), .010, 12, 8, (1, 1.2, .7))], g0[7, 16], g0[7, 16] - c), "vinyl", 2)], ex


@garment("vine-sandals")
def _():
    L, ms, ex = flat("leather", 1, 9); ms = ms[1:]; P, V_ = [], []
    V_ += [over_foot(L, .126, .0052), over_foot(L, .100, .0045)]
    for ph, tw in ((0, 1), (np.pi, -1)):
        q = np.array([on_shin(.060 + .26 * u, ph + tw * u * PI2 * 1.6 + 1.2, .0045)[0] for u in np.linspace(0, 1, 70)]); V_.append(tube(q, .0030, 6)[:2])
        for k in range(6, 68, 9): y = .060 + .26 * k / 69; a = ph + tw * k / 69 * PI2 * 1.6 + 1.2; c, d = on_shin(y, a, .007); P += put(turn([leaf(.026)], k * 1.3), c, d)
    fl = merge(put(bloom(.018, 5, .4) + shift(bloom(.010, 5, .6), (0, 0, .004)), toe_at(L, .126, .056), L.d * .5 + [0, .86, 0], up=(0, .5, -.86)))
    m = [piece("vines", *merge(V_), "satin", 0, w=skin_near(merge(V_)[0])), piece("leaves", *merge(P), "satin", 0, w=skin_near(merge(P)[0])), piece("flower", *fl, "satin", 2)]
    return pair(ms + m), {**ex, "lift": .003}


@garment("petal-collar")
def _():
    P, Q = [], []
    p, n = ring_points(lambda a: 1.462 - .016 * np.cos(a), 96, off=.007, zc=-.004)
    for r_, (cnt, L, dn) in enumerate(((16, .066, .30), (16, .050, .55))):
        for i in range(cnt):
            k = int((i + r_ * .5) * 96 / cnt) % 96; z = n[k] * dn + [0, .75, 0]; x = n[k]; f = np.array([n[k] * .75 + [0, -.62, 0]])[0]; f /= np.linalg.norm(f); s = np.linspace(0, 1, 8); up = np.cross(np.cross(f, z), f); up /= np.linalg.norm(up)
            c = p[k] + np.outer(s * L, f) + np.outer(.012 * np.sin(s * np.pi) + .004 * r_, up); P.append(tube(c, L * .36 * np.sin(np.pi * np.clip(.12 + .84 * s ** .8, 0, 1)) ** .7, 8, flat=.14, up=np.tile(up, (8, 1)))[:2])
    return [finish("petals", *merge(P), "satin", 0), finish("beads", *merge([sphere(q, .0036, 8, 6) for q in p[::3] + n[::3] * .006]), "pearl", 1), finish("flower", *merge(put(bloom(.022, 6, .5), p[0] + [0, .002, .016], (0, .2, 1))), "satin", 2)], NO


@garment("dewdrop-earrings")
def _():
    lf = turn([leaf(.024, .34)], -1.2) + turn([leaf(.018, .34)], -2.2); d = [(q * [1, 1.4, 1] + [.004 * i, -.026 - .012 * i, .003], t) for i, r in enumerate((.0040, .0052, .0068)) for q, t in [sphere((0, 0, 0), r, 12, 8)]]
    return ear([("leaf", lf, "satin", 0), ("dew", d, "crystal", 1), ("wire", [tube(np.array([[0, 0, 0], [.004, -.03, .003], [.008, -.05, .003]]), .0008, 5)[:2]], "gold", 2)])


@garment("snail-bag")
def _():
    u = np.linspace(0, 1, 90); a = -.4 + u * PI2 * 2.3; r = .058 * (1 - u) ** .75 + .004; q = np.stack([np.cos(a) * r - .004, np.sin(a) * r - .062, .012 * u], 1)
    b_ = np.array([[.060, -.112, 0], [.020, -.124, 0], [-.045, -.122, 0], [-.078, -.108, 0], [-.090, -.082, 0]]); from scipy.interpolate import make_interp_spline
    bd = make_interp_spline(np.linspace(0, 1, 5), b_, 3)(np.linspace(0, 1, 30)); ey = [tube(np.array([[-.088, -.080, s * .008], [-.100, -.052, s * .014]]), .0024, 6)[:2] for s in (1, -1)] + [sphere((-.100, -.050, s * .014), .0052, 8, 6) for s in (1, -1)]
    return slung([("shell", [tube(q, .024 * (1 - u) ** .6 + .005, 14, flat=1.0)[:2]], "vinyl", 0), ("body", [tube(bd, .017 * np.sin(np.linspace(.5, np.pi - .55, 30)) ** .6, 12)[:2]] + ey, "satin", 1), ("spiral", [tube(q + [0, 0, .024], .0022, 5)[:2]], "gold", 2)], .14)


@garment("vine-armlets")
def _():
    V_, L_ = [], []
    q = np.array([on_arm(.42 + .42 * u, u * 360 * 2.4, .0045)[0] for u in np.linspace(0, 1, 90)]); V_.append(tube(q, .0026, 6)[:2])
    for k in range(4, 90, 8): c, d = on_arm(.42 + .42 * k / 89, k / 89 * 864, .007); L_ += put(turn([leaf(.022)], k), c, d)
    fl = sum([put(bloom(.013, 5, .4), *on_arm(t, g, .009)) for t, g in ((.48, 60), (.66, 20), (.80, 80))], [])
    return pair([finish(n, *merge(P), k, z, torso=False, arm=1.0) for n, P, k, z in (("vine", V_, "gold", 0), ("leaves", L_, "satin", 1), ("flowers", fl, "satin", 2))]), NO


# ================================================================ BALLET ACADEMY
@garment("sugarplum-tutu")
def _():
    b = body(sweetheart(1.300, .024, .05), 1.02, off=.0055, dip=.04); on(b); ms = [b.mesh("bodice", "satin", 0)]
    for i in range(7): ms.append(skirt(f"net{i}", "tulle", 1.040 - .008 * i, 1.030 - .020 * i, .275 - .022 * i, folds=28 + 3 * i, fold=.005, hem=.008, rows=8, n=170, zone=1, power=.9, legs=.08, seed=i, clear=.006, sway=.4, extras={"sheer": .7}))
    pl = skirt("plate", "brocade", 1.052, 1.046, .190, folds=1, fold=0, rows=12, n=180, zone=0, legs=.05, clear=.008, sway=.3, scallop=0, lift=lambda a, t: .004 * np.cos(a * 12) * t); reshape(pl, lambda a, y: (y, 1 - .16 * np.abs(np.sin(a * 6)) * smooth(1.052, 1.046, y)))
    c = Cloth(pl); ms += [pl, piping("plateedge", hem_ring(pl), .0030, "gold", 2), c.lines("rays", [((k * 30, k * 30), (.10, .92)) for k in range(12)], .0022, "gold", 2), c.sew("plums", [(k * 30 + 15, .60) for k in range(12)] + [(k * 30, .95) for k in range(12)], stones(.0100), "gem", 2)]
    ms.append(Shell(below(1.05), lambda x, y, z, a: y - .875 - .55 * np.maximum(np.abs(x) - .012, 0), no_arms(.02), offset=.0045, relax=12).mesh("panty", "satin", 0))
    ms += [seam([(s * .055 * np.sin(k * 3) , 1.285 - .22 * k) for k in np.linspace(.02, 1, 30)], .0022, "gold", 2) for s in (1, -1)] + [fronts([0] * 5, [1.275 - .045 * i for i in range(5)], lambda q: [gem((0, 0, 0), .0085 - .0007 * q, 8, .6)], "gem", 2), beads("neck", neckline(b), .0032, .0085, "pearl", 2)]
    return ms, {"arms": 40, "hide": [torso(.93, 1.24)]}


@garment("moonlight-romantic-tutu")
def _():
    b = body(square(1.300, .086, 1.30), 1.075, off=.0055, dip=.05); ms = [b.mesh("bodice", "velvet", 0)] + [skirt(f"net{i}", "tulle", 1.100 - .003 * i, .330 + .012 * i, .265 - .025 * i, folds=19 + 3 * i, fold=.024, rows=20, n=156, zone=1, power=.70, legs=.45, seed=i + 2, clear=.016 - .003 * i, sway=.9, extras={"sheer": .48, **({"stars": 1} if i == 0 else {})}) for i in range(4)]
    ms.append(skirt("lining", "satin", 1.095, .56, .165, folds=9, fold=.018, rows=16, n=120, zone=1, power=.72, legs=.45, clear=.005, sway=.8)); on(b); ms += edges(b, .0028, "satin", 2) + lacing(1.270, 1.110, 5) + [piping("basque", l, .0030, "satin", 2) for l in b.loops() if l["p"][:, 1].mean() < 1.15]
    for s in (1, -1):  # little sleeves of loose net off the shoulder
        t = np.linspace(-.9, 1.1, 20)
    fr, lp = bardot(1.345, .050, "tulle", 1, amp=.010, out=.012); ms += fr; return ms, {"arms": 24, "hide": [torso(1.0, 1.24)]}


@garment("barre-leotard")
def _():
    h = halter(.112, .06, .20, 1.17, 1.470, .05); b = body(lambda x, y, z, a: np.maximum(h(x, y, z, a), 1.20 - y), .97, off=.0042, fall=False, bridge=20); b2 = Shell(below(1.0), lambda x, y, z, a: y - .885 - .50 * np.maximum(np.abs(x) - .02, 0), no_arms(.02), offset=.0040, relax=10)
    ms = [b.mesh("leotard", "satin", 0, hem=False), b2.mesh("seat", "satin", 0, hem=False)] + edges(b, .0022, "satin", 1) + [piping("leg", l, .0022, "satin", 1) for l in b2.loops() if l["p"][:, 1].mean() < .97]
    P = [[on_front(s * .088 * (1 - k), 1.300 - .10 * k, .006) for k in np.linspace(0, 1, 16)] for s in (1, -1)]; ms.append(sewn("seams", [tube(np.array(p), .0018, 5)[:2] for p in P], "satin", 1)); c = collar(1.480, .0045); ms.append(finish("collar", *tube(c[0], .0052, 8, closed=True, flat=.5, up=c[1])[:2], "satin", 1))
    return ms, {"hide": [torso(.99, 1.20)]}


@garment("chiffon-wrap-skirt")
def _():
    sk = skirt("wrap", "tulle", 1.070, .700, .070, folds=9, fold=.016, rows=22, n=190, zone=0, power=.85, clear=.008, legs=.62, sway=.75, extras={"sheer": .80}, lift=lambda a, t: -.10 * t * np.cos(a + np.pi) + .13 * t ** 1.2 * bump(a, .5, .5)); on(sk); c = Cloth(sk)
    ms = [sk, piping("hem", hem_ring(sk), .0020, "satin", 1), piping("tie", hem_ring(sk, 0), .0070, "satin", 1), c.lines("edge", [(np.linspace(26, 34, 30), np.linspace(0, 1, 30))], .0028, "satin", 1)]
    B_ = put(bow(.040, .015, .20, droop=.4), on_front(.095, 1.055, .012), (.7, 0, 1)); ms.append(sewn("bow", B_, "satin", 1)); return ms, {"hide": []}


@garment("cygnet-bolero")
def _():
    b, ms, ex = jacket("knit", 0, 1.235, 1.86, (.050, .080), (.092, .07, .03), .0100, .003, .005, 30, .03, 1.24, 1.44); ms += [piping("rib", l, .0050, "knit", 1) for l in b.loops()]
    ms.append(sewn("ties", [tube(np.linspace(on_front(s * .052, 1.246, .018), on_front(s * .006, 1.236, .020), 8), .0030, 6)[:2] for s in (1, -1)] + put(bow(.034, .013, .075, droop=.3), on_front(0, 1.236, .018), (0, 0, 1)), "satin", 1)); return ms, {"hide": [sleeve(.05, 1.80)]}


@garment("ribbon-stockings")
def _():
    sh = Shell(below(.62), legs_only, offset=.0018, relax=1, thick=0); R_ = []
    for ph, tw in ((0, 1), (np.pi, -1)): R_.append(tube(np.array([on_shin(.09 + .33 * u, ph + tw * u * PI2 * 2 + .3, .0042)[0] for u in np.linspace(0, 1, 90)]), .0052, 6, flat=.25, up=np.array([on_shin(.09 + .33 * u, ph + tw * u * PI2 * 2 + .3, 0)[1] for u in np.linspace(0, 1, 90)]))[:2])
    q, d = on_shin(.425, .3, .009); m = merge(R_); b_ = merge(put(bow(.030, .013, .06), q, d))
    return [sh.mesh("tights", "stocking", 0, hem=False)] + pair([piece("ribbon", *m, "satin", 1, w=skin_near(m[0])), piece("bow", *b_, "satin", 1, w=skin_near(b_[0]))]) + [ruffle("top", l, .014, down=(0, 1, 0), zone=1, flare=.1) for l in sh.loops() if len(l["p"]) > 14], NO


@garment("demi-slippers")
def _():
    L, ms, ex = flat("leather", 0, .010, .000, ("velvet", 1)); P = [tube(np.array([L.points(.003).reshape(L.n, L.m, 3)[int(np.argmin(np.abs(L.S - (.040 + .05 * k))))][7 + (s > 0) * 0] + L.x * s * (.030 - .060 * k) * 1 for k in np.linspace(0, 1, 10)]), .0042, 6, flat=.35)[:2] for s in (1, -1)]
    ms += [piece("elastic", *merge(P), "satin", 1), piece("bow", *on_toe(L, bow(.014, .007, .012), .118, .050), "satin", 1)]; return pair(ms), ex


@garment("swan-headpiece")
def _():
    F, S = [], []
    from hair import scalp
    for s in (1, -1):  # feathers lie along the hair, from the temple towards the back
        for i in range(9):
            k = np.linspace(0, 1, 12); ph = s * (1.12 + .05 * i + (.95 - .05 * i) * k); el = .42 + .085 * i + (.42 - .10 * i) * np.sin(k * 1.5); c = np.array([scalp(np.array([u]), np.array([v]), .030 + .0022 * (8 - i) + .012 * w)[0] for u, v, w in zip(ph, el, k)]); n = np.array([scalp(np.array([u]), np.array([v]), .08)[0] for u, v in zip(ph, el)]) - c; n /= np.linalg.norm(n, axis=1, keepdims=True)
            F.append(tube(c, .0170 * np.sin(np.clip(.10 + .86 * k, 0, 1) * np.pi) ** .7, 8, flat=.16, up=n)[:2])
    p, up, _b = band(.026, .004, .6, lo=.0); S = [gem(p[i] + up[i] * .004, .0055 if i % 2 else .0035, 8, .6, up[i]) for i in range(4, 57, 2)]
    return [H("feathers", F, "feather", 0), H("band", [tube(p, .0036, 8, flat=.6, up=up)[:2]], "silver", 1), H("stones", S, "gem", 2)], NO


@garment("rehearsal-duffel")
def _():
    a = np.linspace(0, PI2, 40, endpoint=False); s = np.linspace(-1, 1, 24); r = .050 * np.minimum(1, ((1 - np.abs(s)) / .06 + .01)) ** .35; dr = [loft([np.stack([v * .095 + 0 * a, r_ * np.sin(a) - .058, r_ * np.cos(a)], 1) for v, r_ in zip(s, r)])]
    hs = [tube(np.stack([x + 0 * a, .0508 * np.sin(a) - .058, .0508 * np.cos(a)], 1), .0060, 6, closed=True, flat=.35)[:2] for x in (-.045, .045)]
    sl = shift([pillow(np.stack([.011 * np.cos(a), .030 * np.sin(a)], 1), .008, 4)], (.0, -.058, .054)); rb = [tube(np.stack([.018 * np.sin(k * 6), -.030 - .05 * k, .058 + .002 * k], 1), .0024, 6, flat=.4)[:2] for k in [np.linspace(0, 1, 26)]]
    return slung([("duffel", dr, "cotton", 0), ("straps", hs, "leather", 1), ("slippers", sl + rb, "satin", 1)], .15, .0040, .045, ("leather", 1))


@garment("recital-choker")
def _():
    p, n = collar(1.492, .0052); B_ = tube(p, .0060, 8, closed=True, flat=.3, up=n)[:2]; S = [gem(p[i] + n[i] * .003, .0036, 6, .7, n[i]) for i in range(0, 90, 3)]; c = p[0] + [0, -.004, .006]; D = []
    for k, L in ((0, .034), (-1, .022), (1, .022)): D += [gem(c + [k * .010, -.008 - j * .0095, .001 + j * .003], .0046 if j < L / .0095 - 1 else .0062, 8, .65) for j in range(int(L / .0095) + 1)]
    return [finish("ribbon", *B_, "velvet", 0), finish("stones", *merge(S + D), "gem", 1)], NO


@garment("floor-class-shorts")
def _():
    b = pants("shorts", "knit", 1.075, .800, .0085, baggy=.010, relax=16); on(b); q, n = ring_points(lambda a: 1.055, 120, off=.012)
    ms = [b.mesh("shorts", "knit", 0), finish("roll", *tube(q, .0140 * (1 + .06 * np.sin(np.linspace(0, PI2, 120, endpoint=False) * 7)), 10, closed=True, flat=.55, up=n)[:2], "knit", 1)] + [piping("rib", l, .0050, "knit", 1) for l in b.loops() if l["p"][:, 1].mean() < .9]
    ms.append(bow_at("tie", 0, 1.052, .024, .010, .060, 2, "satin", .022)); return ms, {"hide": [torso(.82, 1.05)]}


# ================================================================ UNDER THE SEA
@garment("coral-reef-gown")
def _():
    b = body(sweetheart(1.310, .034, .08), 1.03, off=.0062, bridge=50); sk = skirt("tail", "sequin", 1.060, .30, .030, folds=1, fold=0, rows=30, n=168, zone=0, power=1, legs=.6, clear=.0072, sway=.3); reshape(sk, lambda a, y: (y, 1 - .20 * smooth(.88, .46, y)))
    on(b, sk); base = hem_ring(sk, 24); ms = [b.mesh("bodice", "sequin", 0), sk]
    for q, (L, fl, z) in enumerate(((.42, .30, 1), (.36, .23, 0), (.28, .16, 1))):
        lp = smooth_loop(base, 2); a = np.arctan2(lp["p"][:, 0], lp["p"][:, 2]); N = len(a); m = 22; s = np.linspace(0, 1, m); r = np.hypot(lp["p"][:, 0], lp["p"][:, 2])[:, None] + .004 * (3 - q) + fl * s ** 1.3 + .028 * s * np.sin(9 * a + q)[:, None] + .008 * s * np.sin(27 * a)[:, None]; y = np.maximum(lp["p"][:, 1:2] - (L + .05 * np.sin(5 * a + q)[:, None]) * s, .012)
        P = np.stack([np.sin(a)[:, None] * r, y, np.cos(a)[:, None] * r], -1).reshape(-1, 3); e = _from_loop(f"fin{q}", lp, P, grid_tris(N, m, True)[:, ::-1], np.repeat(np.arange(N), m), "tulle", z, uv=np.stack([np.repeat(a * .2, m), np.tile(s * L, N)], 1), extras={"sheer": .8}); e.attrs["sway"] = np.tile(.3 + .7 * s, N); ms.append(e)
    rng = np.random.default_rng(4); C_ = []
    def branch(p, d, L, k):
        e = p + d * L; C_.append(tube(np.array([p, (p + e) / 2 + rng.normal(0, .002, 3), e]), np.array([.0042, .0036, .0028]) * (.72 ** k), 6)[:2])
        if k < 3:
            for s in (1, -1): v = d + np.array([s * .75, .1, .10]); branch(e, v / np.linalg.norm(v), L * .74, k + 1)
        else: C_.append(sphere(e, .0030, 7, 5))
    for x, dx in ((.030, .35), (-.045, -.45), (.085, .5)): branch(on_front(x, 1.09, .009), np.array([dx, 1, .05]) / np.linalg.norm([dx, 1, .05]), .050, 0)
    ms += [sewn("coral", [(np.stack([p[:, 0], p[:, 1], np.fmax(p[:, 2], [on_front(x, y, .010)[2] if y < 1.31 and abs(x) < .12 else -9 for x, y in p[:, :2]])], 1), t) for p, t in C_], "vinyl", 2), beads("pearls", neckline(b), .0042, .0100, "pearl", 1), beads("kneepearls", base, .0050, .0125, "pearl", 1, out=.004)]
    return ms, {"arms": 14, "hide": [torso(.36, 1.25)]}


def shell2(r, n=9):
    a = np.linspace(-1.25, 1.25, 80); k = r * (1 + .06 * np.abs(np.cos((a / 2.5 + .5) * n * np.pi))); return np.vstack([np.stack([np.sin(a) * k, np.cos(a) * k * 1.02 - r * .12], 1), [[r * .22, -r * .32], [r * .20, -r * .46], [-r * .20, -r * .46], [-r * .22, -r * .32]]])


def scallop_shell(r, d=.30, n=9):
    """A scallop in relief with raised ribs."""
    p = pillow(shell2(r, n), r * d, 7, .3); R_ = []
    for k in np.linspace(-1.12, 1.12, n):
        s = np.linspace(.12, .97, 9); x, y = np.sin(k) * r * s, (np.cos(k) * r * 1.02 + r * .30) * s - r * .42; rr = np.clip(np.hypot(x, y + r * .05) / r, 0, 1); R_.append(tube(np.stack([x, y, r * d * np.sqrt(np.maximum(1 - rr ** 2.4, .02)) * 1.0], 1), r * .045 * (.4 + s), 5)[:2])
    return p, R_


@garment("shell-top")
def _():
    f = lambda x, y, z, a: np.maximum(np.minimum(.013 * 2 - np.abs(y - 1.205) , 1), np.where(z > .02, .0, -1)); b = Shell(above(1.185), below(1.285), no_arms(0.0), offset=.0050, relax=10, bridge=30); on(b); S, R_, P = [], [], []
    for s in (1, -1): p, r = scallop_shell(.060, .52); c = on_front(s * .066, 1.262, .002); S += put([p], c, (s * .30, .06, 1)); R_ += put(r, c, (s * .30, .06, 1))
    ms = [b.mesh("band", "satin", 0), sewn("shells", S, "pearl", 1), sewn("ribs", R_, "pearl", 1), sewn("straps", [shoulder_strap(s, .078, r=.0028) for s in (1, -1)], "pearl", 1)] + [piping("edge", l, .0024, "gold", 2) for l in b.loops()]
    ms.append(fronts([0, 0, 0], [1.245, 1.228, 1.208], lambda q: [sphere((0, 0, .004), (.0095, .0070, .0055)[q], 12, 8)], "gold", 2)); return ms, {"hide": [torso(1.205, 1.262)]}


@garment("siren-tail-skirt")
def _():
    sk = skirt("tail", "satin", 1.045, .10, .020, folds=1, fold=0, rows=44, n=168, zone=0, power=1, legs=.55, clear=.0078, sway=.45); reshape(sk, lambda a, y: (y, 1 - .26 * smooth(.88, .40, y) + .35 * smooth(.30, .10, y) + .55 * smooth(.28, .10, y) * np.abs(np.sin(a)) ** 3)); on(sk); c = Cloth(sk); S = []
    for r_ in range(15): S += [((k + .5 * (r_ % 2)) * 18, .10 + .046 * r_) for k in range(20)]
    def scale(p, m, q): return put([pillow(np.array([[.0275 * np.cos(t), .012 - .046 * np.abs(np.sin(t)) ** .75] for t in np.linspace(0, np.pi, 12)]), .0028, 3, .1)], p + m * .002, m + [0, .10, 0])
    hem = hem_ring(sk); ms = [sk, c.sew("scales", S, scale, "sequin", 0), piping("waist", hem_ring(sk, 0), .0090, "pearl", 1), ruffle("fin", hem, .085, kind="tulle", zone=1, flare=.75, amp=.014, freq=.45), ruffle("fin2", hem, .055, kind="tulle", zone=1, flare=1.1, amp=.012, freq=.5)]
    ms.append(Cloth(sk).sew("hippearls", [(d, .035 + .035 * np.cos(np.radians(d * 4))) for d in range(0, 360, 7)], lambda p, m, q: [sphere(p, .0052, 9, 6)], "pearl", 2)); return ms, {"arms": 8, "hide": [torso(.14, 1.02)]}


@garment("jellyfish-dress")
def _():
    b = body(one_shoulder(1.318), 1.10, off=.0064); sk = skirt("bell", "satin", 1.115, .720, .200, folds=8, fold=.016, rows=22, n=176, zone=0, power=.42, clear=.010, legs=.5, sway=.6, lift=lambda a, t: -.022 * np.abs(np.cos(a * 8)) * smooth(.8, 1, t)); vl = skirt("veil", "tulle", 1.118, .660, .220, folds=8, fold=.018, rows=20, n=176, zone=1, power=.42, clear=.014, legs=.5, sway=.7, extras={"sheer": .5, "stars": 1})
    on(b, sk); h = hem_ring(sk); T, idx, sw = [], [], []; rng = np.random.default_rng(2)
    for k in range(0, len(h["p"]), 8):
        s = np.linspace(0, 1, 22); L = rng.uniform(.26, .44); w = .0075 if k % 16 else .013; cen = h["p"][k] * [.86, 1, .86]; c = cen + np.stack([.016 * np.sin(s * 9 + k), -L * s, .016 * np.cos(s * 9 + k)], 1); T.append(tube(c, w * (1.1 - .7 * s) * (1 + .22 * np.sin(s * 38)), 6, flat=.25)[:2]); idx.append(np.full(22 * 6, k)); sw.append(np.repeat(.5 + .8 * s, 6))
    p, t = merge(T); i = np.concatenate(idx); te = _from_loop("tentacles", h, p, t, i, "satin", 1); te.attrs["sway"] = np.concatenate(sw)
    ms = [b.mesh("bodice", "satin", 0), sk, vl, te, ruffle("lip", h, .022, kind="satin", zone=2, flare=.5, amp=.008), piping("waist", hem_ring(sk, 1), .0060, "pearl", 2)] + edges(b, .0030, "satin", 2); ms.append(Cloth(sk).sew("glows", scatter(40, .2, .92, 3), lambda p, m, q: put([sphere((0, 0, 0), .0052, 8, 5, (1, 1, .5))], p, m), "glow", 2)); return ms, {"arms": 20, "hide": [torso(.78, 1.25)]}


@garment("fishing-net-shrug")
def _():
    b = Shell(above(1.18), jacket_open(.075, .085, 1.2, 1.45), scoop(.090, .06, .03), arms_to(1.35), offset=.0100, relax=14, bridge=20); e = np.concatenate([b.T[:, [0, 1]]]); rng = np.random.default_rng(1); P, W_ = [], []
    for t in np.arange(.24, 1.20, .125):  # knotted cords round the arm, crossing each other
        for tw in (1, -1): q = np.array([on_arm(max(t + .17 * u, .06), tw * u * 360 + 90, .011)[0] for u in np.linspace(0, 1, 34)]); P.append(tube(q, .0019, 5)[:2]); W_.append(np.full(34 * 5, t))
    kn = [sphere(on_arm(max(t + .085, .06), 90 + 180, .011)[0], .0036, 7, 5) for t in np.arange(.24, 1.20, .125)] + [sphere(on_arm(max(t, .06), 90, .011)[0], .0036, 7, 5) for t in np.arange(.24, 1.20, .125)]
    st = put([pillow(star2(.024, .5), .008, 5)], *on_arm(.30, 60, .016)); ms = [b.mesh("net", "lace", 0)] + [piping("rope", l, .0044, "knit", 1) for l in b.loops()]
    return ms + pair([finish("cords", *merge(P + kn), "knit", 1, torso=False, arm=1.0), finish("starfish", *merge(st), "velvet", 2, torso=False, arm=1.0)]), NO


@garment("seashell-crown")
def _():
    P, a, p, top, out, ax = crown_of(lambda a: 0 * a + .016, arc=1.45); S, R_, Q = [], [], []
    for i, r in ((47, .040), (31, .030), (63, .030), (17, .022), (78, .022)): s, rb = scallop_shell(r, .34); c = p[i] + ax * (r * .62 + .012) + out[i] * .008; z = out[i] + [0, .22, 0]; S += put([s], c, z); R_ += put(rb, c, z)
    for i in range(2, 95, 4): Q.append(sphere(p[i] + ax * .010 + out[i] * .005, .0046 + .0016 * (i % 3), 10, 7))
    for i, k in ((39, 1), (55, -1)): Q += [sphere(p[i] + ax * (.030 + .012 * j) + out[i] * .008, .0052 - .0008 * j, 9, 6) for j in range(4)]
    return [H("metal", P, "gold", 0), H("shells", S + R_, "pearl", 1), H("pearls", Q, "pearl", 2)], NO


@garment("pearl-net-necklace")
def _():
    P, G_ = [], []; rows = [ring_points(lambda a, d=d: 1.466 - d * ((np.cos(a) + 1) / 2) ** 1.3, 96, off=.006, zc=-.004)[0] for d in (.012, .045, .080, .115)]
    for r_, q in enumerate(rows):
        for i in range(-20, 21, 4): P.append(sphere(q[(i + 2 * (r_ % 2)) % 96], .0046 - .0003 * r_, 9, 6))
        if r_: G_ += [tube(np.linspace(rows[r_ - 1][(i + 2 * ((r_ - 1) % 2)) % 96], q[(i + 2 * (r_ % 2) + d) % 96], 4), .0010, 4)[:2] for i in range(-20, 21, 4) for d in ((0, -4) if r_ % 2 else (0, 4))]
    G_.append(tube(rows[0], .0016, 6, closed=True)[:2]); P.append(sphere(rows[3][0] + [0, -.018, .004], .0105, 14, 10)); return [finish("pearls", *merge(P), "pearl", 0), finish("net", *merge(G_), "gold", 1)], NO


@garment("starfish-earrings")
def _():
    return ear([("star", shift([pillow(star2(.019, .44), .0065, 6)], (0, -.030, 0)), "velvet", 0), ("dots", [sphere((np.sin(k) * r, np.cos(k) * r - .030, .0062 - r * .22), .0014, 5, 4) for k in np.arange(5) * PI2 / 5 for r in (.004, .008, .012)], "gold", 1), ("wire", [tube(np.array([[0, 0, 0], [0, -.014, 0]]), .0009, 5)[:2], sphere((0, 0, 0), .0040, 10, 7)], "pearl", 1)])


@garment("conch-bag")
def _():
    u = np.linspace(0, 1, 120); a = u * PI2 * 4.2; r = .052 * (1 - u) ** 1.1 + .002; q = np.stack([np.cos(a) * r * .62, -.110 + .012 + u ** .8 * .125 * 1 - .02, np.sin(a) * r * .62], 1); q[:, 1] = -.095 + .100 * u ** .7
    lip = np.stack([.050 * np.cos(np.linspace(-1.6, 1.9, 24)) + .010, -.095 + .055 * np.sin(np.linspace(-1.6, 1.9, 24)), .030 + 0 * np.linspace(0, 1, 24)], 1); sp = [tube(np.array([q[i], q[i] + (q[i] - [0, q[i][1], 0]) * .55 + [0, .008, 0]]), np.array([.007, .0008]) * (1 - i / 140), 6)[:2] for i in range(6, 90, 9)]
    return slung([("shell", [tube(q, .034 * (1 - u) ** .9 + .003, 14)[:2]] + sp, "vinyl", 0), ("lip", [tube(lip, .0105 * np.sin(np.linspace(.3, 2.9, 24)) ** .5, 10)[:2]], "pearl", 1), ("pearls", [sphere((.02 * np.cos(k), -.150 - .012 * k, 0), .006, 10, 7) for k in range(3)], "pearl", 1)], .13)


@garment("lagoon-sandals")
def _():
    L, ms, ex = pump("satin", 0, ("satin", 2), ("crystal", 2), th=.44, r=(.020, .009)); ms = ms[1:]; T = [over_foot(L, .124, .0062), over_foot(L, .100, .0050)]; m, q, D = ankle(.090, .0046); T.append(m)
    s, r = scallop_shell(.021, .4, 7); z = L.d * .5 + [0, .86, 0]; c = toe_at(L, .118, .058); ms += [piece("straps", *merge(T), "satin", 0), piece("shell", *merge(put([s] + r, c, z, up=(0, .5, -.86))), "pearl", 1), piece("pearls", *merge([sphere(q[i] + D[i] * .005, .0042, 9, 6) for i in range(0, 40, 2)]), "pearl", 1)]
    return pair(ms), ex


@garment("fin-gloves")
def _():
    sh, ms, ex = gloves(.95, 1.96, "sequin", 0, .0024, ("satin", 1, .0026)); F = []
    q = np.array([on_arm(t, 180, .004)[0] for t in np.linspace(1.0, 1.85, 30)]); d = np.array([on_arm(t, 180, 0)[1] for t in np.linspace(1.0, 1.85, 30)]); s = np.linspace(0, 1, 30); h = .075 * np.sin(np.pi * np.clip(s * .95 + .03, 0, 1)) ** .7 * (.75 + .25 * np.abs(np.cos(s * 14))); v = np.linspace(0, 1, 6)
    P = (q[:, None] + d[:, None] * (h[:, None] * v)[..., None] + np.array([0, 0, -.5]) * (h[:, None] * v ** 2)[..., None]); fin = finish("fin", P.reshape(-1, 3), grid_tris(30, 6), "tulle", 1, torso=False, arm=1.4, w=np.repeat(skin_near(q), 6, 0), sway=np.tile(v * .3, 30), uv=np.stack([np.repeat(s, 6), np.tile(v, 30)], 1), extras={"sheer": .85})
    ribs = [tube(P[i], .0018, 5)[:2] for i in range(2, 30, 4)]; return ms + pair([fin, finish("ribs", *merge(ribs), "pearl", 2, torso=False, arm=1.4, w=np.concatenate([np.repeat(skin_near(q[i:i + 1]), 30, 0) for i in range(2, 30, 4)]), sway=np.tile(np.repeat(v * .3, 5), 7))]), ex


@garment("tide-trident")
def _():
    st = [tube(np.array([[0, -.42, 0], [0, 0, 0], [0, .36, 0]]), .0056, 10)[:2]] + [sphere((0, y, 0), .0095, 12, 8, (1, .7, 1)) for y in (-.42, .30, .36)]
    for s in (1, -1): st.append(tube(np.array([[0, .36, 0], [s * .030, .365, 0], [s * .048, .385, 0], [s * .050, .43, 0], [s * .046, .48, 0]]), np.array([.0050, .0050, .0048, .0042, .0006]), 8)[:2])
    st.append(tube(np.array([[0, .36, 0], [0, .44, 0], [0, .515, 0]]), np.array([.005, .0046, .0006]), 8)[:2]); tp = [facet(np.array([[0, .018], [.009, -.004], [0, 0], [-.009, -.004]]) + 0, .004)]
    return in_hand([("staff", st + shift(tp, (0, .508, 0)) + shift(tp, (.046, .475, 0)) + shift(tp, (-.046, .475, 0)), "gold", 0), ("pearl", [sphere((0, .345, .010), .014, 14, 10)], "pearl", 1), ("ribbon", [tube(np.stack([.018 * np.sin(k * 7) + s * .01, .30 - .20 * k, .012 + .006 * np.cos(k * 7)], 1), .0060, 6, flat=.2)[:2] for s in (1, -1) for k in [np.linspace(0, 1, 26)]], "satin", 2)])


# ================================================================ THE 2004 CLOSET
@garment("layered-lace-cami")
def _():
    b = body(sweetheart(1.292, .02, .07), 1.045, off=.0072, fit=.03, loose=True, bridge=45); u = Shell(above(1.005), below(1.10), no_arms(0.0), offset=.0052, relax=10, bridge=30); on(b)
    low = min(b.loops(), key=lambda l: l["p"][:, 1].mean()); ul = min(u.loops(), key=lambda l: l["p"][:, 1].mean()); ms = [u.mesh("under", "cotton", 1), b.mesh("cami", "satin", 0), ruffle("underlace", ul, .018, zone=1, flare=.2), ruffle("hem", low, .010, zone=1, flare=.2)]
    ms += [ruffle("bust", l, .014, down=(0, 1, 0), zone=1, flare=0, amp=.0015) for l in tops(b, 1.24)[:1]] + edges(b, .0018, "satin", 0) + [sewn("straps", [shoulder_strap(s, .082, r=.0022) for s in (1, -1)], "satin", 0), bow_at("bow", 0, 1.285, .020, .009, .030, 2), seam([(x, 1.215 - .004 * np.cos(x * 30)) for x in np.linspace(-.100, .100, 30)], .0026, "satin", 2)]
    return ms, {"hide": [torso(1.03, 1.24)]}


@garment("rhinestone-lowrise")
def _():
    b = pants("jeans", "denim", 1.000, .012, .0072, flare=.060, knee=.50); on(b); ms = [b.mesh("jeans", "denim", 0), piping("band", max(b.loops(), key=lambda l: l["p"][:, 1].mean()), .0070, "denim", 0)]; S, T = [], []
    for s in (1, -1):
        for k in range(26):  # a swirl of stones climbing one thigh, and a pocket line
            u = k / 25; x = s * (.078 + .022 * np.sin(u * 7)); y = .90 - .34 * u; S.append(gem(on_front(x, y, .010), .0042 + .0018 * ((k * .618) % 1), 6, .6))
        T += [tube(np.array([on_front(s * (.040 + .055 * k), .985 - .050 * k ** 2, .011) for k in np.linspace(0, 1, 14)]), .0016, 5)[:2]]
    S = [g for g in S if np.isfinite(g[0]).all()]
    ms += [sewn("stones", S, "gem", 2, torso=False), sewn("stitch", T, "satin", 1), buttons([0], [.988], .0075, .013, "silver", 2), seam([(0, y) for y in np.linspace(.975, .90, 10)], .0016, "satin", 1)]; return ms, {"hide": [torso(.05, .965)]}


@garment("cargo-mini")
def _():
    sk = skirt("skirt", "cotton", 1.020, .745, .045, folds=1, fold=0, rows=18, n=160, zone=0, power=.8, clear=.0095, legs=.72, sway=.2); on(sk); c = Cloth(sk); ms = [sk, piping("hem", hem_ring(sk), .0040, "cotton", 0)] + belt(1.012, .0135, "cotton", 1, .0135)
    pk = lambda w, h, d, z: lambda p, m, q: put([boxy((w, h, d), (0, z, d * .6), .3)], p, m); ms += [c.sew("pockets", [(62, .55), (-62, .55), (118, .55), (-118, .55)], pk(.036, .044, .009, 0), "cotton", 0), c.sew("flaps", [(62, .34), (-62, .34), (118, .34), (-118, .34)], pk(.038, .015, .012, .004), "cotton", 1), c.sew("snaps", [(62, .38), (-62, .38), (118, .38), (-118, .38)], lambda p, m, q: [sphere(p + m * .016, .0048, 9, 6)], "silver", 2)]
    ms.append(c.lines("cords", [(np.full(12, d) + 3 * np.sin(np.linspace(0, 6, 12)), np.linspace(.92, 1, 12)) for d in (55, -55)], .0022, "satin", 2)); return ms, {"hide": [torso(.80, 1.0)]}


@garment("star-zip-hoodie")
def _():
    b, ms, ex = jacket("cotton", 0, 1.045, 1.86, (.0030, .022), (.080, .050, .02), .0150, .006); ms += [piping("rib", l, .0062, "knit", 1) for l in b.loops()]
    u, v = np.meshgrid(np.linspace(-1, 1, 30), np.linspace(0, 1, 16), indexing="ij"); c = np.cos(u * np.pi / 2); x = .105 * np.sin(u * np.pi / 2) * (1 - .25 * v); y = 1.482 - .20 * v * c ** .5; bk = np.array([[ray(np.array([i, min(j, 1.45), 0]), np.array([0, 0, -1.0])) for i, j in zip(p, q)] for p, q in zip(x, y)]); z = -np.clip(bk, .02, .2) - .020 - .055 * np.sin(np.pi * np.clip(v * .9 + .1, 0, 1)) ** .7 * c ** .6
    z = gaussian_filter1d(gaussian_filter1d(z, 1.5, axis=0, mode="nearest"), 1.5, axis=1, mode="nearest"); P = np.stack([x, y, z], -1).reshape(-1, 3); T = grid_tris(30, 16); T = T[:, ::-1] if np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])[:, 2].sum() > 0 else T
    ms += [finish("hood", P, T, "cotton", 0, w="chest"), sewn("pocket", [tube(np.array([on_front(s * (.030 + .070 * k), 1.155 - .070 * k ** 1.5, .017) for k in np.linspace(0, 1, 14)]), .0034, 6)[:2] for s in (1, -1)], "knit", 1), fronts([.082, .058, .098], [1.185, 1.222, 1.232], lambda q: [facet(star2((.028, .020, .012)[q]), .004)], "sequin", 2, out=.018)]
    ms.append(sewn("zip", [tube(np.array([on_front(0, y, .016) for y in np.linspace(1.375, 1.05, 26)]), .0032, 6)[:2]] + [tube(np.array([on_front(s * .040, 1.41 - .010 * k, .024) for k in range(10)]), .0022, 6)[:2] for s in (1, -1)], "silver", 2)); return ms, ex


@garment("hankie-hem-dress")
def _():
    b = body(halter(.112, .10, .34, 1.20), 1.10, off=.0066); f = lambda a, t: -.17 * t ** 1.3 * (np.abs(np.cos(a * 2 + np.pi / 4)) ** 2.2 - .35); sk = skirt("skirt", "satin", 1.115, .640, .125, folds=10, fold=.030, rows=24, n=176, zone=0, power=.9, clear=.010, legs=.5, sway=.9, lift=f); s2 = skirt("under", "satin", 1.112, .560, .110, folds=9, fold=.026, rows=22, n=176, zone=1, power=.9, clear=.007, legs=.5, sway=.9, seed=5, lift=lambda a, t: -.17 * t ** 1.3 * (np.abs(np.cos(a * 2)) ** 2.2 - .35))
    on(b, sk); c = Cloth(sk); ms = [b.mesh("bodice", "satin", 0), s2, sk, piping("hem", hem_ring(sk), .0022, "satin", 2), piping("hem2", hem_ring(s2), .0022, "satin", 2)] + edges(b, .0026, "satin", 2) + [c.sew("butterflies", [(-20, .45), (-32, .62), (-14, .70), (40, .55), (52, .72)], lambda p, m, q: put(butterfly(.026)[0], p, m, roll=q), "sequin", 2)]
    ms.append(sewn("ring", put([hoop(.016, .0030)], on_front(0, 1.292, .012), (0, 0, 1)), "silver", 2)); return ms, {"arms": 12, "hide": [torso(.74, 1.18)]}


@garment("tube-top")
def _():
    b = body(sweetheart(1.300, .004, .02), 1.135, off=.0062, bridge=60); on(b); ms = [b.mesh("tube", "knit", 0)] + [piping("rib", l, .0055, "knit", 1) for l in b.loops()]; ms += [seam([(x, y) for x in np.linspace(-.118, .118, 36)], .0056, "knit", 1, .0072, flat=.5) for y in (1.262, 1.218, 1.174)]
    return ms, {"hide": [torso(1.155, 1.275)]}


@garment("newsboy-cap")
def _():
    M = hat_axes((-.12, -.02)); k = dense([[.0005, .070], [.070, .068], [.128, .040], [.138, .012], [.108, -.012]], 26); k[0, 0] = .0005; pan = lambda a, p: p * (1 + .035 * np.abs(np.cos(a * 4)) ** .5)[:, None, None]; cr, t, g = spun(HAT_C, M, k[:, 0], k[:, 1], n=112, f=pan); a = np.linspace(-1.0, 1.0, 36)
    rows = [np.stack([np.sin(a) * (.108 + .062 * s * np.cos(a / 1.0 * np.pi / 2) ** .6), -.012 - .022 * s - .016 * np.abs(np.sin(a)) ** 2 * s, np.cos(a) * (.108 + .062 * s * np.cos(a / 1.0 * np.pi / 2) ** .6) * 1.1], 1) @ M + HAT_C for s in np.linspace(0, 1, 9)]; bl = loft(rows, False)
    sm = [tube(g[i], .0018, 5)[:2] for i in range(0, 112, 14)]; return [H("cap", [(cr, t)], "wool", 0), H("peak", [bl, (bl[0] - [0, .003, 0], bl[1][:, ::-1]), tube(rows[-1], .0026, 6)[:2]], "wool", 0), H("band", [tube(g[:, -1], .0065, 8, closed=True)[:2]] + sm, "satin", 1), H("button", [sphere(HAT_C + M[1] * .071, .009, 12, 7, (1, .6, 1))], "gold", 2)], {"hide": [], "hat": 1.708}


@garment("logo-shoulder-bag")
def _():
    o = np.array([[-.078, 0], [.078, 0], [.092, -.050], [.070, -.078], [-.070, -.078], [-.092, -.050]]); from jewels import rounded
    q = rounded(o, .016, 10); fl = rounded(np.array([[-.080, .002], [.080, .002], [.084, -.030], [0, -.052], [-.084, -.030]]), .012, 10)
    return slung([("body", [pillow(q, .024, 7)], "vinyl", 0), ("flap", shift([pillow(fl, .010, 5, .2)], (0, 0, .018)), "vinyl", 1), ("clasp", shift([pillow(heart2(.013), .005, 5)] + [tube(np.column_stack([fl, np.zeros(len(fl))]) * [.97, .97, 1] + [0, 0, .002], .0016, 5, closed=True)[:2]], (0, -.030, .025))[:1] + [sphere((s * .078, .002, 0), .0065, 10, 7) for s in (1, -1)], "gold", 2)], .085, .0070, .070, ("vinyl", 1))


@garment("platform-flipflops")
def _():
    L = Last(off=.004, toe=.006); T = .042; S = L.sole(lambda u: T, wide=.006, ytop=.004); st = L.sole(lambda u: T * .55, wide=.0075, ytop=-.010); P0 = L.points(.004).reshape(L.n, L.m, 3); k = int(np.argmin(np.abs(L.S - .085))); y = .054
    toe = toe_at(L, .150, .012, .004); V_ = [tube(np.array([toe, toe_at(L, .138, .042, .003), toe_at(L, .110, .053, s * .018), toe_at(L, .080, .045, s * .036), toe_at(L, .062, .010, s * .040)]), .0058, 8, flat=.45)[:2] for s in (1, -1)]
    return pair([piece("sole", *S, "vinyl", 0), piece("stripe", *st, "vinyl", 1), piece("thong", *merge(V_), "vinyl", 1), piece("flower", *merge(put(bloom(.021, 5, .3, .8) , toe_at(L, .132, .052), L.d * .5 + [0, .86, 0], up=(0, .5, -.86))), "vinyl", 2)]), {"heel": 0, "lift": T, "hide": []}


@garment("butterfly-hip-belt")
def _():
    p, n = waist_ring(1.030, .0190, .022, 180); G_ = chain(p, n, .0022, .0145); wg, bd = [], []
    for i, r in ((0, .030), (18, .020), (162, .020), (34, .015), (146, .015)): w, b_ = butterfly(r); wg += put(w, p[i] + n[i] * .008, n[i]); bd += put(b_, p[i] + n[i] * .008, n[i])
    d = np.linspace(0, 1, 12); hang = [sphere(p[6] + n[6] * .008 + [0, -.03 - .012 * j, .001 * j], .0034, 8, 6) for j in range(10)]; return [W("chain", G_ + bd, "silver", 0), W("wings", wg, "gem", 1), finish("hang", *merge(hang), "silver", 0, sway=.35)], NO


@garment("denim-corset-top")
def _():
    b = body(sweetheart(1.306, .026, .06), 1.060, dip=.05, off=.0066); on(b); ms = [b.mesh("corset", "denim", 0)] + [piping("edge", l, .0030, "denim", 1) for l in b.loops()]; ms += [seam([(s * (x + dx * np.cos((y - 1.08) * 14)), y) for y in np.linspace(1.300, 1.075, 24)], .0017, "satin", 1) for s in (1, -1) for x, dx in ((.030, .006), (.064, .012), (.096, .012))]
    ms += [buttons([0] * 6, [1.290 - .042 * i for i in range(6)], .0058, .012, "silver", 2), sewn("straps", [shoulder_strap(s, .080, r=.0046) for s in (1, -1)], "denim", 0)]; return ms, {"hide": [torso(1.10, 1.25)]}


@garment("tinted-heart-hoops")
def _():
    a = np.column_stack([heart2(.034, 60), np.zeros(60)]); return ear([("heart", shift([tube(a, .0024, 8, closed=True)[:2]], (0, -.036, 0)), "vinyl", 0), ("stones", shift([gem(a[i] + [0, 0, .002], .0030, 6, .6) for i in range(0, 60, 5)], (0, -.036, 0)), "gem", 1)])
