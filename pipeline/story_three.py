"""Story collections 11 to 15: Strawberry Picnic, Pop Star Diaries, Winter Wonderland, Dreamland, Summer in Paris."""
from atelier import *
from atelier import _from_loop

berry = lambda r: lambda q, m, i: put([sphere((0, -.004, .004), r, 12, 9, (.88, 1.12, .6))], q, m)
berrytop = lambda r: lambda q, m, i: put(shift(bloom(r * .85, 5, .1), (0, r * .85, r * .65)), q, m)


# ================================================================ STRAWBERRY PICNIC
@garment("gingham-picnic-dress")
def _():
    b = body(climb(scoop(.086, .050, .030), .104), 1.100, sleeve_at=.104, off=.0068); un = skirt("net", "tulle", 1.110, .560, .215, folds=17, fold=.020, rows=14, n=136, zone=1, power=.7, clear=.007, seed=3, sway=.8); sk = skirt("skirt", "cotton", 1.120, .590, .215, folds=13, fold=.030, rows=22, n=160, zone=0, power=.68, clear=.013, sway=.8, extras={"pattern": "plaid"}); on(b, sk); c = Cloth(sk)
    ms = [b.mesh("bodice", "cotton", 0, extras={"pattern": "plaid"}), un, sk, ruffle("netlace", hem_ring(un), .016, zone=1), ruffle("hemlace", hem_ring(sk), .014, zone=1, flare=.3), piping("band", hem_ring(sk, 1), .0095, "satin", 2)] + puff(-.22, .38, .046, "cotton", 0, trim="satin", neck=.104, base=.009) + peter_pan(b, trim=(.0018, "satin", 2)); S = [(-34, .40), (-22, .52), (-36, .64), (34, .40), (22, .52), (36, .64)]
    return ms + [bow_at("bow", 0, 1.398, .034, .015, .06, out=.018), buttons([0] * 5, [1.34 - .045 * i for i in range(5)], .0054, .012, "pearl", 1), c.sew("berries", S, berry(.024), "velvet", 2), c.sew("berrytops", S, berrytop(.024), "satin", 1)], {"arms": 20, "hide": [torso(.80, 1.34)]}


@garment("strawberry-field-dress")
def _():
    b = body(climb(vee(1.250, .34, .006), .104), 1.110, sleeve_at=.104, off=.0066, dip=.02); ln = skirt("lining", "satin", 1.12, .52, .19, folds=9, fold=.02, rows=14, n=110, zone=0, power=.8, clear=.007, sway=.7); sk = skirt("skirt", "tulle", 1.130, .400, .235, folds=17, fold=.026, rows=26, n=160, zone=0, power=.8, clear=.013, sway=.9, extras={"sheer": .75}); t2 = ruffle("tier", hem_ring(sk), .060, kind="tulle", zone=0, flare=.5, amp=.012, freq=.5); c = Cloth(sk); S = [q for q in scatter(34, .16, .95, 1)]; on(b, sk)
    ms = [b.mesh("bodice", "satin", 0), ln, sk, t2, c.sew("berries", S, berry(.0165), "sequin", 1), c.sew("berrytops", S, berrytop(.0165), "satin", 2), piping("waist", hem_ring(sk, 1), .0075, "velvet", 2), piping("neck", neckline(b), .0026, "satin", 0)] + puff(-.22, .62, .070, "tulle", 0, trim="velvet", neck=.104, base=.010); P = [on_front(x, y, .009) for x, y in ((.05, 1.20), (-.045, 1.17), (.02, 1.14), (-.075, 1.23), (.085, 1.15))]
    return ms + [sewn("bodiceberries", sum([berry(.0120)(p, (p[0] * 5, 0, 1), 0) for p in P], []), "sequin", 1), sewn("bodicetops", sum([berrytop(.0120)(p, (p[0] * 5, 0, 1), 0) for p in P], []), "satin", 2), bow_at("bow", 0, 1.238, .036, .015, .10, 2, "velvet", .012)], {"arms": 22, "hide": [torso(.72, 1.24)]}


@garment("milkmaid-blouse")
def _():
    b = body(climb(square(1.292, .092, 1.36), .108), 1.070, sleeve_at=.108, off=.0082, loose=True, fit=.05); ms = [b.mesh("blouse", "cotton", 0), ruffle("frill", neckline(b), .020, down=(0, 1, 0), zone=1, flare=.1, amp=.004), piping("cord", neckline(b), .0030, "satin", 2)] + puff(-.22, .70, .058, "cotton", 0, trim="satin", neck=.108, base=.010); q, n = ring_points(lambda a: 1.180, 120, off=.0125)
    for d in (-.010, 0, .010): ms.append(finish("shirring", *tube(ring_points(lambda a: 1.182 + d, 120, off=.0095)[0], .0030, 5, closed=True)[:2], "cotton", 0))
    return ms + [bow_at("bow", 0, 1.290, .030, .013, .075, out=.014), ruffle("hem", min(b.loops(), key=lambda l: l["p"][:, 1].mean()), .018, zone=1, flare=.2), sewn("flowers", sum([put(bloom(.011, 5, .2), on_front(x, y, .011), (x * 5, 0, 1)) for x, y in ((.05, 1.24), (-.05, 1.24), (.03, 1.13), (-.03, 1.13), (0, 1.215))], []), "satin", 2)], {"hide": [torso(1.10, 1.26)]}


@garment("apron-prairie-skirt")
def _():
    sk = skirt("skirt", "cotton", 1.080, .300, .200, folds=13, fold=.034, rows=26, n=160, zone=0, power=.9, clear=.010, legs=.5, sway=.8, extras={"pattern": "floral"}); r0 = ruffle("flounce", hem_ring(sk), .085, kind="cotton", zone=0, flare=.35, amp=.012, freq=.4); c = Cloth(sk); on(sk); d = np.linspace(-46, 46, 40); v = np.linspace(.02, .72, 26); D, V_ = np.meshgrid(d, v, indexing="ij"); D = D * (.55 + .45 * smooth(0, .3, V_)); V2 = V_ - .10 * (np.abs(d)[:, None] / 46) ** 3 * V_
    p, m, k = c.at(D, V2); q = (p + m * .012).reshape(-1, 3); k = k.reshape(-1); T = grid_tris(40, 26); nn = normals(q, T); T = T[:, ::-1] if (nn * m.reshape(-1, 3)).sum() < 0 else T; ap = finish("apron", q, T, "cotton", 1, w=sk.w[k], sway=sk.attrs["sway"][k], morphs={a: g[k] for a, g in sk.morphs.items()}, uv=np.stack([D.reshape(-1) * .004, V2.reshape(-1)], 1))
    e = np.concatenate([np.arange(26), np.arange(40) * 26 + 25, np.arange(26)[::-1] + 39 * 26]); fr = [tube(q[e], .0040, 6)[:2]]; fa = np.repeat(k[e], 6); lace = finish("apronedge", *fr[0], "lace", 1, w=sk.w[fa], sway=sk.attrs["sway"][fa], morphs={a: g[fa] for a, g in sk.morphs.items()}); pk = c.sew("pocket", [(20, .30)], lambda a_, m_, i: put([boxy((.034, .030, .004), (0, 0, .012), .3)] + shift([pillow(heart2(.012), .003, 4)], (0, 0, .016)), a_, m_), "cotton", 2)
    return [sk, r0, ap, lace, pk, piping("waist", hem_ring(sk, 0), .0115, "cotton", 1), sewn("tie", put(bow(.075, .030, .26, droop=.2), [0, 1.072, on_front(0, 1.07)[2] * -1 - .052], (0, .05, -1)), "cotton", 1)], {"arms": 16, "hide": [torso(.40, 1.05)]}


@garment("crochet-daisy-cardigan")
def _():
    b, ms, ex = jacket("knit", 0, 1.150, 1.62, (.006, .060), (.084, .06, .022), .0125, .012, y0=1.15, y1=1.44); on(b); ms += [piping("rib", l, .0048, "knit", 1) for l in b.loops()]; F, E_ = [], []
    for x, y in ((.050, 1.200), (.090, 1.230), (.070, 1.280), (.105, 1.320), (.095, 1.180)):
        for s in (1, -1): p = on_front(s * x, y, .016); F += put(bloom(.0155, 8, .12, .42), p, (s * x * 5, 0, 1)); E_ += put([sphere((0, 0, .002), .0050, 8, 6, (1, 1, .6))], p, (s * x * 5, 0, 1))
    S = [];
    for t, a in ((.35, 60), (.60, 20), (.85, 70), (1.1, 30), (1.35, 60)): q, d = on_arm(t, a, .026); S += put(bloom(.0155, 8, .12, .42), q, d)
    return ms + [sewn("daisies", F, "knit", 1), sewn("eyes", E_, "knit", 2)] + pair([finish("armdaisies", *merge(S), "knit", 1, torso=False, arm=1.0)]) + [sewn("tie", put(bow(.030, .012, .08), on_front(0, 1.262, .016), (0, 0, 1)), "satin", 2)], ex


@garment("picnic-bloomers")
def _():
    b = pants("bloomers", "cotton", 1.060, .700, .0095, baggy=.022, relax=18); on(b); ms = [b.mesh("bloomers", "cotton", 0), finish("waist", *tube(ring_points(lambda a: 1.045, 120, off=.013)[0], .0095, 8, closed=True)[:2], "cotton", 0)]
    for l in b.loops():
        if l["p"][:, 1].mean() < .9: ms += [piping("gather", l, .0042, "satin", 2), ruffle("frill", l, .040, kind="lace", zone=1, flare=.6, amp=.008, freq=.8)]
    return ms + [bow_at("bow", 0, 1.042, .024, .011, .04, out=.018), sewn("kneebows", sum([put(bow(.020, .010, .030), on_front(s * .090, .708, .012), (s * .3, 0, 1)) for s in (1, -1)], []), "satin", 2, torso=False)], {"hide": [torso(.73, 1.03)]}


@garment("straw-boater")
def _():
    ms, g0, g, c, ex = brimmed([[.0005, .076], [.094, .076], [.100, .070], [.108, .000]], [[.108, 0], [.150, -.003], [.188, -.003]], (.05, -.12), "knit", 0, c=HAT_C + [0, -.034, -.004]); ms += [hatband(g0, c, (18, 20, 22), "satin", 1), H("rows", [tube(g[:, j] + [0, .0012, 0], .0014, 5, closed=True)[:2] for j in (6, 11, 15)] + [tube(g[:, -1], .0032, 6, closed=True)[:2]], "knit", 0)]; q = g0[22, 20]; z = (q - c) * [1, 0, 1]
    ms += [H("berries", sum([put([sphere((x, y, .012), .0105, 10, 8, (.9, 1.1, .9))], q, z) for x, y in ((0, 0), (.022, .008), (-.018, .012))], []), "velvet", 2), H("leaves", put(turn([leaf(.034)], .8) + turn([leaf(.034)], 2.4) + turn([leaf(.030)], -.6), q, z), "satin", 1)]; return ms, ex


@garment("picnic-basket")
def _():
    bs = [boxy((.066, .040, .044), (0, -.090, 0), .3)]; W_ = [tube(np.stack([.0665 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .35, -.124 + .0135 * j + .0022 * np.sin(a * 16 + j * np.pi), .0445 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .35], 1), .0052, 5, closed=True)[:2] for j in range(6) for a in [np.linspace(0, PI2, 72, endpoint=False)]]
    cl = [boxy((.058, .009, .037), (0, -.045, 0), .5)]; dr = [pillow(np.array([[-.026, .0], [.026, .0], [.0, -.040]]) * (1.1 if s else 1), .003, 3) for s in (0,)]; fr = [sphere((x, -.030, z), .012, 10, 8, (.9, 1.05, .9)) for x, z in ((-.03, .012), (.0, .020), (.028, .008), (-.012, -.012), (.018, -.014))]
    return slung([("basket", bs + W_, "knit", 0), ("cloth", cl + shift(dr, (.018, -.046, .049)), "cotton", 1), ("berries", fr, "velvet", 2), ("posts", [tube(np.array([[s * .050, .004, 0], [s * .062, -.030, 0], [s * .068, -.075, 0]]), .0062, 7)[:2] for s in (1, -1)], "knit", 0)], .13, .0062, .050, ("knit", 0))


@garment("gingham-kerchief")
def _():
    from hair import scalp
    U, V_ = np.meshgrid(np.linspace(-1, 1, 45), np.linspace(0, 1, 24), indexing="ij"); ph = U * (1.62 + 0 * V_); el = .95 - .10 * np.cos(ph) * 0 + 0 * V_; p = np.zeros((45, 24, 3))
    for i in range(45):
        for j in range(24): u, v = U[i, j], V_[i, j]; a = u * 1.70; f = np.array([np.sin(a), 0, np.cos(a)]); e0 = .98 - .36 * abs(u) ** 1.5; p[i, j] = scalp(np.array([a + (np.pi * np.sign(u if u else 1) - a) * v * .97]), np.array([e0 + (1.45 - e0) * np.sin(v * np.pi) ** .7 * (1 - abs(u)) * 1.0 - .55 * v * (1) + .0]), .052)[0]
    p = gaussian_filter1d(gaussian_filter1d(p, 1.5, axis=0, mode="nearest"), 1.5, axis=1, mode="nearest"); P = p.reshape(-1, 3); T = grid_tris(45, 24); n = normals(P, T); T = T[:, ::-1] if (n * (P - HEAD_C)).sum() < 0 else T; k = np.linspace(0, 1, 24); tie = []
    for s, i in ((1, 44), (-1, 0)): q = np.array([p[i, 0], [s * .092, 1.560, .040], [s * .060, 1.510, .070], [0, 1.492, .098]]); from scipy.interpolate import make_interp_spline; tie.append(tube(make_interp_spline(np.linspace(0, 1, 4), q, 3)(k), .0085, 7, flat=.4)[:2])
    return [H("scarf", [(P, T)], "cotton", 0, extras={"pattern": "plaid"}), H("edge", [tube(p[:, 0], .0040, 6)[:2]], "satin", 1), H("tie", tie + put(bow(.026, .011, .045, droop=.4), (0, 1.490, .102), (0, 0, 1)), "cotton", 0)], NO


@garment("wooden-clogs")
def _():
    L = Last(off=.0055, point=.004); f = lambda p: np.minimum(p @ L.d - .058, 9); p, t = cut(L.points(), L.tris(), f); T = .034; e = [tube(gaussian_filter1d(np.array([L.points(.006).reshape(L.n, L.m, 3)[int(np.argmin(np.abs(L.S - .061))), j] for j in sorted([j for j in range(L.m) if np.sin(L.ang[j]) > -.6], key=lambda j: L.ang[j] if L.ang[j] < 4 else L.ang[j] - PI2)]), 1, axis=0, mode="nearest"), .0030, 6)[:2]]
    P = L.points(.006).reshape(L.n, L.m, 3); st = [sphere(P[int(np.argmin(np.abs(L.S - s))), j], .0032, 7, 5) for s in np.linspace(.066, .160, 8) for j in ([int(np.argmin(np.abs(np.angle(np.exp(1j * (L.ang - a)))))) for a in (-.25, np.pi + .25)])]; th = .24; h = heel_post(th, T, .029, .026, L, square=True)
    return pair([piece("upper", p, t, "leather", 0), piece("binding", *e[0], "leather", 0), piece("sole", *L.sole(lambda u: T if u > .42 else .010, wide=.006, ytop=.006), "leather", 1), piece("heel", *h, "leather", 1, w=bone_mix(len(h[0]), footL=1)), piece("studs", *merge(st), "gold", 2), piece("daisy", *on_toe(L, bloom(.020, 8, .15, .4), .126, .058), "cotton", 2)]), {"heel": th, "lift": lift_of(th, T), "hide": []}


@garment("cherry-charm-necklace")
def _():
    ms, c = pendant(.070, step=.0058); C_, S_, L_ = [], [], []
    for i, (dx, dy) in enumerate(((0, 0), (.034, .012), (-.034, .012))):
        o = c + [dx, dy - .004, -.003 * abs(i)]; S_ += [tube(np.array([o, o + [s * .004, -.012, .001], o + [s * .008, -.024, .002]]), .0010, 5)[:2] for s in (1, -1)]; C_ += [sphere(o + [s * .0085, -.030, .003], .0078, 12, 9) for s in (1, -1)]; L_ += put([leaf(.016)], o, (0, 0, 1), roll=.5)
    return ms + [finish("cherries", *merge(C_), "vinyl", 1, w="chest"), finish("stems", *merge(S_ + L_), "satin", 2, w="chest")], NO


# ================================================================ POP STAR DIARIES
@garment("mirror-tile-minidress")
def _():
    b = body(halter(.118, .02, .26, 1.18), 1.05, off=.0062); sk = skirt("skirt", "satin", 1.075, .760, .030, folds=1, fold=0, rows=18, n=160, zone=0, power=1, clear=.0082, legs=.72, sway=.15); on(b, sk); c = Cloth(sk); tile = lambda q, m, i: put([boxy((.0098, .0098, .0016), (0, 0, .002), .12, 8, 6)], q, m); ms = [b.mesh("bodice", "satin", 0), sk, c.sew("tiles", [(k * 9 + 4.5 * (r % 2), .06 + .078 * r) for r in range(12) for k in range(40)], tile, "silver", 1)] + edges(b, .0026, "silver", 1); T = []
    for y in np.arange(1.100, 1.44, .0245):
        for x in np.arange(-.1225, .125, .0245): p = on_front(x, y, .009); w = .112 - max(y - 1.28, 0) * .26; T += put([boxy((.0098, .0098, .0016), (0, 0, .002), .12, 8, 6)], p, (x * 6, .02, 1)) if np.isfinite(p).all() and abs(x) < w else []
    return ms + [sewn("fronttiles", T, "silver", 1), beads("hem", hem_ring(sk), .0040, .0120, "gem", 2, out=.002)], {"hide": [torso(.80, 1.18)]}


@garment("encore-tail-skirt")
def _():
    sh = pants("shorts", "sequin", 1.075, .830, .0070, relax=12); sk = open_front(skirt("tail", "tulle", 1.085, .080, .300, folds=17, fold=.036, rows=30, n=220, zone=1, power=.8, clear=.014, legs=.35, sway=1.0, extras={"sheer": .7, "stars": 1}), 42, 78); s2 = open_front(skirt("tail2", "tulle", 1.080, .260, .270, folds=15, fold=.030, rows=24, n=220, zone=1, power=.75, clear=.022, legs=.35, sway=1.0, seed=4, extras={"sheer": .7}), 48, 84); on(sh)
    ms = [sh.mesh("shorts", "sequin", 0), sk, s2] + bind("edge", sk, 42, 78, .0022, "satin", 2) + belt(1.075, .0150, "sequin", 0, .0140, False) + [sewn("buckle", put([facet(star2(.030), .008)], on_front(0, 1.074, .020), (0, 0, 1)), "gem", 2)]; return ms, {"arms": 14, "hide": [torso(.85, 1.05)]}


@garment("hologram-bomber")
def _():
    b, ms, ex = jacket("crystal", 0, 1.130, 1.80, (.030, .046), (.080, .06, .02), .0180, -.006, fit=.05); on(b); ms[0] = b.mesh("jacket", "vinyl", 0, extras={"pattern": "iridescent"}); ms += [piping("rib", l, .0095, "knit", 1) for l in b.loops() if l["arm"].mean() > 1]; big = max(b.loops(), key=lambda l: len(l["p"])); ms += [piping("ribbing", big, .0080, "knit", 1), sewn("stars", sum([put([facet(star2(r), .004)], on_front(s * x, y, .022), (s * .4, 0, 1)) for s in (1, -1) for x, y, r in ((.085, 1.300, .022), (.070, 1.200, .014))], []), "silver", 2)]
    return ms, ex


@garment("starburst-bodysuit")
def _():
    b = body(sweetheart(1.310, .034, .07), .985, off=.0050, bridge=36); u = Shell(below(1.0), lambda x, y, z, a: y - .885 - .85 * np.maximum(np.abs(x) - .014, 0), no_arms(.02), offset=.0048, relax=10); on(b); ms = [b.mesh("suit", "sequin", 0), u.mesh("seat", "sequin", 0)] + edges(b, .0028, "satin", 1) + [piping("leg", l, .0026, "satin", 1) for l in u.loops()]; R_ = []
    for k in np.linspace(0, PI2, 25)[:-1]:
        L = .105 if round(k / (PI2 / 24)) % 2 == 0 else .062; P = [on_front(np.cos(k) * r, 1.195 + np.sin(k) * r, .0085) for r in np.linspace(.020, L, 12)]; P = np.array([p for p in P if np.isfinite(p).all() and abs(p[0]) < .108]); R_ += [tube(P, np.linspace(.0040, .0008, len(P)), 5)[:2]] if len(P) > 3 else []
    return ms + [sewn("rays", R_, "gold", 1), sewn("star", put([facet(star2(.026), .009)], on_front(0, 1.195, .010), (0, 0, 1)), "gem", 2), sewn("straps", [shoulder_strap(s, .080, r=.0030) for s in (1, -1)], "gem", 2)], {"hide": [torso(1.0, 1.27)]}


@garment("chart-topper-boots")
def _():
    on(); L = Last(off=.0050, top=.12, point=.010); sh = Shell(below(.680), above(.060), legs_only, side(1), offset=lambda x, y, z, a: .0068 + .004 * smooth(.5, .68, y), relax=18, bridge=16); th, T = .46, .018; ms = [piece("foot", L.points(), L.tris(), "vinyl", 0), sh.mesh("shaft", "vinyl", 0), piping("top", max(sh.loops(), key=lambda l: l["p"][:, 1].mean()), .0048, "gem", 1), piece("sole", *L.sole(lambda u: .005 + (T - .005) * smooth(.45, .6, u), wide=.002), "gem", 1)]; h = heel_post(th, T, .020, .013, L, square=True)
    S = [sphere(q + d * .0, .0040, 7, 5) for i, y in enumerate(np.linspace(.10, .47, 22)) for q, d in [on_shin(y, 1.5 + .0 * i, .0105)]]; m = merge(S); st = merge(sum([put([facet(star2(.018 - .002 * i), .005)], *on_shin(.42 - .07 * i, .15 + .3 * (i % 2), .011)) for i in range(5)], [])); return pair(ms + [piece("heel", *h, "gem", 1, w=bone_mix(len(h[0]), footL=1)), piece("studs", *m, "gem", 1, w=skin_near(m[0])), piece("stars", *st, "sequin", 2, w=skin_near(st[0]))]), {"heel": th, "lift": lift_of(th, T), "hide": [torso(-1, .650)]}


@garment("rhinestone-microphone")
def _():
    S = [];
    for j in range(12):
        for k in range(12): a = PI2 * (k + .5 * (j % 2)) / 12; r = .0128 + .0005 * j; S.append(gem((np.cos(a) * r, -.055 + .0095 * j, np.sin(a) * r), .0036, 6, .5, (np.cos(a), 0, np.sin(a))))
    a = np.linspace(0, PI2, 28, endpoint=False); gr = [sphere((0, .088, 0), .0265, 20, 14)] ; ms_ = [tube(np.stack([.0268 * np.cos(e) * np.cos(a), .088 + .0268 * np.sin(e) + 0 * a, .0268 * np.cos(e) * np.sin(a)], 1), .0012, 4, closed=True)[:2] for e in np.linspace(-1.2, 1.2, 9)] + [tube(np.stack([.0268 * np.cos(a) * np.cos(q), .088 + .0268 * np.sin(a), .0268 * np.cos(a) * np.sin(q)], 1), .0012, 4, closed=True)[:2] for q in np.linspace(0, np.pi, 9)[:-1]]
    return in_hand([("handle", [tube(np.array([[0, -.062, 0], [0, .060, 0]]), np.array([.0118, .0165]), 16)[:2]], "vinyl", 1), ("stones", S, "gem", 0), ("grille", gr + ms_ + [tube(np.stack([.0272 * np.cos(a), .086 + 0 * a, .0272 * np.sin(a)], 1), .0034, 6, closed=True)[:2]], "silver", 2)], .012, "rod")


@garment("headset-mic")
def _():
    from hair import scalp
    from jewels import worn_morphs
    e = lobe() + [.008, .035, -.004]; u = np.linspace(0, 1, 26)[:, None]; tip = np.array([.046, 1.572, .150]); mid = np.array([.092, 1.585, .096]); q = e * (1 - u) ** 2 + 2 * u * (1 - u) * mid + tip * u ** 2; h = np.linspace(0, PI2, 24, endpoint=False); lp = tube(e + np.stack([0 * h, .024 * np.sin(h) + .002, .016 * np.cos(h)], 1), .0026, 6, closed=True)[:2]; P = [tube(q, .0022, 6)[:2], lp]
    mk = lambda n, parts, k, z: (lambda m: finish(n, *m, k, z, w="head", torso=False))(merge(parts)); return [mk("wire", P, "vinyl", 0), mk("mic", [sphere(tip, .0080, 12, 9, (1, 1, 1.1))], "gem", 1), mk("star", put([facet(star2(.016), .005)], e + [.008, 0, 0], (1, 0, .2)), "gem", 1)], NO


@garment("single-sequin-glove")
def _():
    sh = Shell(lambda x, y, z, a: a - 1.62, side(1), offset=.0024, relax=2, thick=.0015); return [sh.mesh("glove", "sequin", 0)] + [m for l in sh.loops() if len(l["p"]) > 12 for m in (piping("edge", l, .0036, "satin", 1), beads("stones", l, .0030, .0080, "gem", 2, out=.004))], {"hide": [{"y": [-9, 9], "arm": [9, 9.1]}]}


@garment("superstar-shades")
def _():
    from jewels import part, both, bridge, arm, to_face, lens
    o = star2(.036, .60); k = np.concatenate([np.linspace(o[i], o[(i + 1) % 10], 8)[:-1] for i in range(10)]); from geom import tube as tb; f = both([tb(to_face(k), .0028, 7, closed=True)[:2]]) + [bridge(k, .0028, .006, .003)]; return [part("frame", f, "vinyl", 0), part("arms", both([arm(k, .0020, 2.2, .010)]), "vinyl", 1), part("lens", both([lens(k)]), "lens", 2)], NO


@garment("equalizer-belt")
def _():
    p, n = waist_ring(1.060, .0190, .010, 180); B1, B2 = [], []
    for i in range(0, 180, 4): h = .006 + .016 * abs(np.sin(i * .37) * np.cos(i * .13)); q = p[i] + n[i] * .002; (B1 if h < .013 else B2).append(put([boxy((.0040, h, .0022), (0, h * .6, .002), .3, 10, 6)], q, n[i])[0])
    return [W("belt", [tube(p, .0100, 8, closed=True, flat=.25, up=n)[:2]], "vinyl", 0), W("low", B1, "glow", 1), W("high", B2, "glow", 2)], NO


@garment("lightning-earrings")
def _():
    from jewels import rounded
    z = np.array([[-.002, .000], [.016, .000], [.006, -.020], [.018, -.020], [-.008, -.056], [-.001, -.028], [-.012, -.028]]) * 1.05; return ear([("bolt", [pillow(rounded(z, .0015, 3), .0032, 4, .5)], "gold", 0), ("stones", [gem((x, y, .0030), .0030, 6, .7) for x, y in ((.006, -.006), (.002, -.016), (.006, -.025), (.002, -.034), (-.002, -.043))], "gem", 1)])


# ================================================================ WINTER WONDERLAND
@garment("skating-coat")
def _():
    b = Shell(above(1.085), jacket_open(.004, .006), scoop(.070, .040, .020), arms_to(1.64), offset=lambda x, y, z, a: .0165 + .004 * smooth(0, 1.5, a), relax=20, bridge=80, thick=.005); sk = open_front(skirt("coat", "wool", 1.110, .560, .215, folds=11, fold=.028, power=.75, rows=22, n=220, zone=0, clear=.022, legs=.45, sway=.7), 1.7, 1.7); on(b, sk)
    G_ = hem_ring(sk); a = np.degrees(np.abs(np.arctan2(G_["p"][:, 0], G_["p"][:, 2]))); k = np.where(a > 1.6)[0]; sub = lambda l, i: {q: (v[i] if q != "m" else {m: w[i] for m, w in v.items()}) for q, v in l.items()}; ms = [b.mesh("bodice", "wool", 0), sk] + tuft_ring(sub(G_, k), 620, .034, .0065, 1, r=.013)
    for l in sleeves_of(b): ms += tuft_ring(l, 170, .030, .006, 1, r=.012)
    n = max(b.loops(), key=lambda l: len(l["p"])); q = np.where(n["p"][:, 1] > 1.40)[0]; br = np.where(np.diff(q) > 1)[0]; q = np.r_[q[br[0] + 1:], q[:br[0] + 1]] if len(br) else q; ms += tuft_ring(sub(n, q), 300, .034, .0065, 1, r=.015)[1:] + bind("edge", sk, 1.7, 1.7, .0030, "satin", 2) + belt(1.098, .011, "satin", 2, .0225, False); F = []
    for y in (1.355, 1.300, 1.245, 1.190, 1.140): F += [tube(np.array([on_front(s * (.006 + .040 * np.sin(v * np.pi) ** .8), y + .010 * np.sin(v * PI2), .021) for v in np.linspace(0, 1, 24)]), .0019, 5)[:2] for s in (1, -1)] + [sphere(on_front(.002, y, .024), .0060, 10, 7, (1, 1, .7))]
    return ms + [sewn("frogs", F, "gold", 2)], {"arms": 18, "hide": [sleeve(.05, 1.57), {"y": [.66, 1.42], "arm": [-9, .05]}]}


def flake(r):
    """A six-pointed snowflake from fine bars."""
    P = []
    for k in np.arange(6) * np.pi / 3:
        P.append(tube(np.array([[0, 0, 0], [0, r, 0]]), r * .040, 5)[:2]); P += [tube(np.array([[0, r * h, 0], [s * r * l, r * (h + l * .8), 0]]), r * .030, 4)[:2] for h, l in ((.40, .26), (.66, .20)) for s in (1, -1)]; P[-5:] = turn(P[-5:], k)
    return P


@garment("snowflake-gown")
def _():
    b = body(climb(sweetheart(1.305, .026, -.04), .104), 1.085, arms=1.80, off=.0058, dip=.05); sk = skirt("skirt", "satin", 1.100, .022, .330, folds=10, fold=.040, rows=32, n=160, zone=0, power=.9, clear=.009, legs=.4, sway=.8); ov = open_front(skirt("over", "tulle", 1.105, .028, .350, folds=13, fold=.034, rows=28, n=200, zone=1, power=.9, clear=.018, legs=.4, sway=.9, seed=2, extras={"stars": 1, "sheer": .7}), 10, 30); on(b, sk); c = Cloth(sk); co = Cloth(ov)
    big = [(0, .55), (0, .80), (-6, .34), (7, .92)]; ms = [b.mesh("bodice", "velvet", 0), sk, ov, c.sew("flakes", big, lambda q, m, i: put(flake((.060, .080, .036, .040)[i]), q + m * .006, m), "silver", 2), co.sew("overflakes", [(d, v) for d, v in scatter(26, .30, .97, 5, 1.6) if 34 < d < 326], lambda q, m, i: put(flake(.030 + .012 * (i % 3)), q, m, roll=i), "silver", 2)] + bind("edge", ov, 10, 30, .0034, "silver", 2)
    top = neckline(b); ms += tuft_ring(top, 330, .024, .0055, 1, r=.010) + [sewn("chestflake", put(flake(.036) + [gem((0, 0, .002), .007, 6, .7)], on_front(0, 1.235, .010), (0, 0, 1)), "silver", 2)]
    for l in sleeves_of(b): ms += tuft_ring(l, 150, .024, .0055, 1, r=.010)
    return ms, {"arms": 24, "hide": [torso(.12, 1.25), sleeve(.05, 1.73)]}


@garment("fair-isle-jumper")
def _():
    b, ms, ex = jumper("knit", scoop(.080, .030, .018), 1.040, 1.90, .0110, vol=-.003, rib=(.0070, 1)); on(b); S, T = [], []; an = np.linspace(-1.35, 1.35, 23)
    for r_, y in enumerate((1.385, 1.362, 1.340)):
        for i, x in enumerate(np.linspace(-.118, .118, 25)):
            q = on_front(x, y - .10 * x ** 2 * 10 * 0, .0135)
            if np.isfinite(q).all() and abs(x) < .128: (S if (i + r_) % 2 else T).append(sphere(q, .0048, 7, 5, (1, .85, .45)))
    F = sum([put(flake(.030), on_front(x, 1.285 - .000 * x, .0125), (x * 5, 0, 1)) for x in (-.070, 0, .070)], []); L_ = [tube(np.array([on_front(x, y + .006 * np.sin(x * 160), .0125) for x in np.linspace(-.110, .110, 60)]), .0024, 4)[:2] for y in (1.312, 1.240)]; ms += [sewn("dots", S + F, "knit", 1), sewn("dots2", T + L_, "knit", 2)]; return ms, ex


@garment("quilted-winter-skirt")
def _():
    sk = skirt("skirt", "satin", 1.075, .610, .140, folds=1, fold=0, rows=30, n=168, zone=0, power=.85, clear=.013, legs=.6, sway=.35); G_ = sk.p.reshape(169, 30, 3); a = np.linspace(0, PI2, 169)[:, None]; t = np.linspace(0, 1, 30)[None]; q = .011 * (np.abs(np.sin(a * 12 + t * 14)) * np.abs(np.sin(a * 12 - t * 14))) ** .5; G_[..., 0] += np.sin(a) * q; G_[..., 2] += np.cos(a) * q; sk.p = G_.reshape(-1, 3); weld(sk); on(sk)
    return [sk] + tuft_ring(hem_ring(sk), 640, .032, .0065, 1, r=.013) + [piping("waist", hem_ring(sk, 0), .0125, "knit", 2), Cloth(sk).sew("buttons", [(24, .15 + .17 * i) for i in range(5)], lambda p, m, i: put([sphere((0, 0, .004), .0085, 12, 7, (1, 1, .5))], p, m), "pearl", 1)], {"arms": 14, "hide": [torso(.70, 1.05)]}


@garment("bobble-hat")
def _():
    ms, g0, g, c, ex = brimmed([[.0005, .112], [.040, .108], [.082, .082], [.108, .030]], [[.108, .030], [.113, .010], [.115, -.012]], (0, -.12), "knit", 0, hat=1.712); rng = np.random.default_rng(1); top = g0[:, 0].mean(0) + [0, .030, 0]; P = []
    for i in range(330): y = 1 - 2 * (i + .5) / 330; r = np.sqrt(1 - y * y); d = np.array([np.cos(i * 2.4) * r, y, np.sin(i * 2.4) * r]); P.append(tube(np.array([top + d * .008, top + d * (.036 + .006 * rng.random()) + rng.normal(0, .002, 3)]), np.array([.0034, .0016]), 4)[:2])
    cf = [tube(g[:, j], .0125, 9, closed=True, flat=.8, up=g[:, j] - c)[:2] for j in (6, 13, 18)]; ms += [H("cuff", cf, "knit", 1), H("bobble", P, "knit", 1)]; q = [g0[(k * 8) % 96, 17] for k in range(12)]; return ms + [H("flakes", sum([put(flake(.016), v + (v - c) * .03, v - c) for v in q], []), "knit", 2)], ex


@garment("fluffy-earmuffs")
def _():
    p, up, _b = band(.030, .008, .6, lo=.02); e = lobe() + [.010, .036, -.004]; rng = np.random.default_rng(4); F = []; C_ = []
    for s in (1, -1):
        o = e * [s, 1, 1]; C_.append(sphere(o, .026, 14, 10, (.6, 1, 1)))
        for i in range(260): y = 1 - 2 * (i + .5) / 260; r = np.sqrt(1 - y * y); d = np.array([np.cos(i * 2.4) * r, y, np.sin(i * 2.4) * r]); d[0] = abs(d[0]) * s if d[0] * s < -.3 else d[0]; F.append(tube(np.array([o + d * [.012, .022, .022], o + d * [.034, .044, .044] + rng.normal(0, .002, 3)]), np.array([.0042, .0012]), 4)[:2])
    return [H("band", [tube(p, .0062, 9, flat=.6, up=up)[:2]], "vinyl", 1), H("pads", C_, "velvet", 0), H("fluff", F, "feather", 0)], NO


@garment("ice-skates")
def _():
    L, ms, ex, rim_ = boot("leather", 0, .235, 0, .010, sole=("leather", 1), point=.004, flarey=.006, cuff=(.0062, "velvet", 1)); T = .052; P, B_ = [], []
    for i, y in enumerate(np.linspace(.100, .205, 7)): q, d = on_shin(y, .30, .0120 + .004 * smooth(.1, .23, y)); r, d2 = on_shin(y + .013, -.30, .0120 + .004 * smooth(.1, .23, y)); P.append(tube(np.array([q, (q + r) / 2 + [0, 0, .004], r]), .0022, 5)[:2]); q, d = on_shin(y, -.30, .0120); r, d2 = on_shin(y + .013, .30, .0125); P.append(tube(np.array([q, (q + r) / 2 + [0, 0, .005], r]), .0022, 5)[:2])
    q, d = on_shin(.222, 0, .020); P += put(bow(.030, .012, .045, droop=.4), q, d); x0 = L.x * L.C[14, 0]; s = np.linspace(L.S[0] - .006, L.S[-1] + .012, 30); yb = -.052 + .014 * smooth(.8, 1.0, np.linspace(0, 1, 30)) ** 2 + .008 * smooth(.12, 0, np.linspace(0, 1, 30)); bl = tube(x0 + np.outer(s, L.d) + np.outer(yb + .010, [0, 1, 0]), .0088, 6, flat=.22, up=np.tile(L.x, (30, 1)))[:2]
    B_ = [bl] + [tube(np.array([x0 + L.d * v + [0, -.004, 0], x0 + L.d * (v + .002) + [0, -.040, 0]]), np.array([.010, .0055]), 8)[:2] for v in (L.S[8], L.S[24])]; m = merge(P); b_ = merge(B_); return pair(ms + [piece("laces", *m, "satin", 1, w=skin_near(m[0])), piece("blade", *b_, "silver", 2, w=bone_mix(len(b_[0]), footL=1))]), {"heel": 0, "lift": T, "hide": ex["hide"]}


@garment("snow-mittens")
def _():
    sh = Shell(lambda x, y, z, a: a - 1.70, offset=lambda x, y, z, a: .0120, relax=60, thick=.003, bridge=60); ms = [sh.mesh("mittens", "knit", 0)]; 
    for l in [l for l in sh.loops() if len(l["p"]) > 12]: ms += tuft_ring(l, 170, .026, .0055, 1, r=.011)
    q, d = on_arm(1.96, 20, .016); return ms + pair([finish("flake", *merge(put(flake(.020), q + d * .004, d)), "knit", 2, torso=False, arm=2.0)]), {"hide": [sleeve(1.76, 9)]}


@garment("fur-muff")
def _():
    a = np.linspace(-1, 1, 26); rng = np.random.default_rng(3); r = .050 * (1 - .20 * np.abs(a) ** 3); co = [tube(np.stack([a * .068, 0 * a - .060, 0 * a], 1), r, 18)[:2]]; F = []
    for i in range(620): u = rng.uniform(-1, 1); t = rng.uniform(0, PI2); d = np.array([u * .25, np.cos(t), np.sin(t)]); q = np.array([u * .068, -.060, 0]) + d * [0, 1, 1] * .046; F.append(tube(np.array([q, q + d * .022 + [0, -.006, 0]]), np.array([.0048, .0010]), 4)[:2])
    return slung([("core", co, "velvet", 0), ("fur", F, "feather", 0), ("lining", [tube(np.stack([s * .069 + 0 * k, -.060 + .030 * np.cos(k), .030 * np.sin(k)], 1), .0085, 7, closed=True)[:2] for s in (1, -1) for k in [np.linspace(0, PI2, 28, endpoint=False)]] + put(bow(.034, .015, .05), (0, -.006, .036), (0, .3, 1)), "satin", 1)], .15, .0030, .040, ("satin", 1))


@garment("snowflake-earrings")
def _():
    return ear([("flake", shift(flake(.024), (0, -.034, 0)), "silver", 0), ("stones", [gem((0, -.034, .001), .0052, 6, .7), gem((0, 0, .002), .0045, 8, .7)] + shift(turn([gem((0, .0235, .001), .0028, 6, .7)], 0) + sum([turn([gem((0, .0235, .001), .0028, 6, .7)], k) for k in np.arange(1, 6) * np.pi / 3], []), (0, -.034, 0)), "gem", 1)])


@garment("hot-cocoa")
def _():
    a = np.linspace(0, PI2, 40, endpoint=False); cup = [loft([np.stack([r * np.cos(a), y + 0 * a, r * np.sin(a)], 1) for r, y in ((.0005, -.036), (.026, -.036), (.030, -.030), (.033, .030), (.0345, .034), (.031, .034), (.0295, .022))])]; h = np.linspace(-1.5, 1.5, 20); cup.append(tube(np.stack([.032 + .020 * np.cos(h), .022 * np.sin(h), 0 * h], 1), .0050, 8)[:2]); cr = [loft([np.stack([r * np.cos(a) , y + 0 * a, r * np.sin(a)], 1) for r, y in ((.0300, .028), (.0005, .029))])]; w = [sphere((x, .036 + .004 * i, z), .0105, 10, 7, (1, .75, 1)) for i, (x, z) in enumerate(((0, 0), (.013, .006), (-.012, .008), (.003, -.013), (0, .003)))]
    cn = [tube(np.array([[-.006, .020, -.012], [-.012, .062, -.016], [-.016, .072, -.012], [-.022, .070, -.008]]), .0032, 7)[:2]]; ht = put([pillow(heart2(.013), .003, 4)], (0, 0, .0325), (0, 0, 1)); return in_hand([("mug", cup, "vinyl", 0), ("cocoa", cr, "leather", 1), ("cream", w + cn + ht, "cotton", 2)], .024, "cup")


# ================================================================ DREAMLAND
@garment("moonbeam-nightgown")
def _():
    b = body(climb(scoop(.078, .020, .015), .106), 1.225, sleeve_at=.106, off=.0082, loose=True, fit=.05, bridge=50); sk = skirt("skirt", "cotton", 1.245, .110, .170, folds=13, fold=.030, rows=36, n=156, zone=0, power=.95, clear=.012, legs=.45, sway=.8); on(b, sk); c = Cloth(sk); ms = [b.mesh("yoke", "cotton", 0), sk, ruffle("yokefrill", hem_ring(sk, 0), .024, zone=1, flare=.5, amp=.006), ruffle("hem", hem_ring(sk), .055, kind="cotton", zone=0, flare=.35, amp=.012, freq=.45), ruffle("hemlace", hem_ring(sk), .018, zone=1, flare=.6, out=.004), ruffle("collar", neckline(b), .018, down=(0, 1, 0), zone=1, flare=.25, amp=.004)] + puff(-.22, 1.55, .036, "cotton", 0, trim="satin", neck=.106, base=.011, rows=34)
    return ms + [bow_at("bow", 0, 1.420, .030, .013, .11, out=.014), buttons([0] * 4, [1.375, 1.340, 1.305, 1.270], .0050, .013, "pearl", 1), c.lines("ribbon", [(np.linspace(0, 360, 180), np.full(180, .86))], .0050, "satin", 2, flat=.4)], {"arms": 16, "hide": [torso(.24, 1.42), sleeve(.05, 1.48)]}


@garment("starry-romper")
def _():
    b = body(climb(vee(1.290, .30, .004), .104), 1.040, sleeve_at=.104, off=.0095, loose=True, fit=.05); p = pants("shorts", "satin", 1.060, .770, .0100, baggy=.014, relax=16); on(b, p); ms = [b.mesh("top", "satin", 0, extras={"pattern": "stars"}), p.mesh("shorts", "satin", 0, extras={"pattern": "stars"})] + puff(-.22, .42, .030, "satin", 0, trim="satin", neck=.104, base=.012) + peter_pan(b, "satin", 1, .030, 1.34) + belt(1.060, .0090, "satin", 1, .0170, False)
    for l in p.loops():
        if l["p"][:, 1].mean() < .9: ms.append(ruffle("cuff", l, .022, kind="satin", zone=1, flare=.35, amp=.005))
    return ms + [buttons([0] * 5, [1.275 - .042 * i for i in range(5)], .0054, .014, "pearl", 2), bow_at("tie", 0, 1.058, .030, .013, .075, 1, out=.022)], {"hide": [torso(.80, 1.33)]}


@garment("cloud-kimono-robe")
def _():
    b = Shell(above(1.080), jacket_open(.018, .046, 1.08, 1.45), scoop(.078, .05, .02), arms_to(.55), offset=.0150, relax=20, bridge=50, thick=.004); sk = open_front(skirt("robe", "satin", 1.105, .420, .080, folds=7, fold=.018, rows=26, n=220, zone=0, power=.8, clear=.022, legs=.55, sway=.6), 7, 12); on(b, sk); q = Cloth(sk); ms = [b.mesh("bodice", "satin", 0), sk] + bind("band", sk, 7, 12, .0100, "satin", 1) + hanging(.48, 1.62, .075, .125, "satin", 0, folds=3, fold=.004, sag=.16, power=.6, hem=(.0060, "satin", 1)); big = max(b.loops(), key=lambda l: len(l["p"])); k = np.where(big["p"][:, 1] > 1.10)[0]
    ms += [piping("collar", big, .0095, "satin", 1)]; r, n = ring_points(lambda a: 1.105, 120, off=.028); ms.append(finish("obi", *tube(r, .0260, 10, closed=True, flat=.20, up=n)[:2], "satin", 1)); puffs = lambda p, m, i: put([sphere((x, y, .002), s, 10, 6, (1, 1, .22)) for x, y, s in ((-.024, 0, .016), (0, .008, .022), (.024, 0, .017), (.006, -.004, .018), (-.010, -.004, .016))], p, m); ms += [q.sew("clouds", [(40, .42), (-52, .62), (95, .72), (-110, .40), (160, .62), (62, .88), (-24, .86), (-160, .84)], puffs, "satin", 2), sewn("bow", put(bow(.060, .030, 0), [0, 1.105, -on_front(0, 1.1)[2] - .040], (0, 0, -1)), "satin", 1)]
    return ms, {"arms": 12, "hide": [sleeve(.05, .50), {"y": [.50, 1.40], "arm": [-9, .05], "back": 2}]}


@garment("slumber-camisole")
def _():
    b = body(sweetheart(1.292, .016, .05), 1.050, off=.0085, loose=True, fit=.06); on(b); low = min(b.loops(), key=lambda l: l["p"][:, 1].mean()); ms = [b.mesh("cami", "satin", 0), ruffle("hem", low, .030, zone=1, flare=.35, amp=.006), ruffle("top", neckline(b), .016, down=(0, 1, 0), zone=1, flare=.05, amp=.002), sewn("straps", [shoulder_strap(s, .080, r=.0024) for s in (1, -1)], "satin", 2)]; m = np.linspace(-2.3, 2.3, 24)
    return ms + [sewn("moon", put([tube(np.stack([-.018 * np.cos(m), .018 * np.sin(m), 0 * m], 1), .0052 * np.cos(m / 2.5 * np.pi / 2) ** .6 + .0005, 7)[:2], facet(star2(.008), .002)], on_front(.058, 1.215, .012), (.3, 0, 1)), "satin", 2), bow_at("bow", 0, 1.284, .018, .008, .028, out=.014), seam([(x, 1.200) for x in np.linspace(-.108, .108, 30)], .0024, "satin", 2)], {"hide": [torso(1.08, 1.25)]}


@garment("sleepy-boxer-shorts")
def _():
    b = pants("shorts", "cotton", 1.055, .800, .0100, baggy=.014, relax=16); on(b); ms = [b.mesh("shorts", "cotton", 0, extras={"pattern": "hearts"})] + belt(1.045, .0125, "satin", 1, .0150, False) + [piping("hem", l, .0030, "satin", 1) for l in b.loops() if l["p"][:, 1].mean() < .9]; return ms + [bow_at("tie", 0, 1.044, .026, .011, .060, 1, out=.020), sewn("fly", [tube(np.array([on_front(.004 + .012 * smooth(.95, .92, y), y, .012) for y in np.linspace(1.03, .925, 16)]), .0016, 5)[:2]], "satin", 1), buttons([.004], [.985], .0050, .014, "pearl", 2)], {"hide": [torso(.83, 1.03)]}


@garment("cloud-slippers")
def _():
    L = Last(off=.0075, top=.100, toe=.012); f = lambda p: p @ L.d - .066; p, t = cut(L.points(), L.tris(), f); rng = np.random.default_rng(2); P = L.points(.0075).reshape(L.n, L.m, 3); C_ = [sphere(P[i, j], .0165 + .006 * rng.random(), 9, 6) for i in range(int(np.argmin(np.abs(L.S - .080))), L.n - 4, 3) for j in range(L.m) if np.sin(L.ang[j]) > .05 and j % 4 == (i // 3) % 4 * 1 % 4]
    fc = [sphere((s * .011, .004, .021), .0030, 7, 5) for s in (1, -1)] + [tube(np.stack([.006 * np.cos(k), -.004 + .005 * np.sin(k), .0215 + 0 * k], 1), .0010, 4)[:2] for k in [np.linspace(np.pi, PI2, 10)]]; ck = [sphere((s * .018, -.003, .019), .0040, 7, 5, (1, .8, .5)) for s in (1, -1)]; return pair([piece("inner", p, t, "velvet", 0), piece("cloud", *merge(C_), "velvet", 0), piece("sole", *L.sole(lambda u: .012, wide=.006, ytop=.008), "satin", 1), piece("face", *on_toe(L, fc, .150, .046), "vinyl", 2), piece("cheeks", *on_toe(L, ck, .150, .046), "velvet", 1)]), {"heel": 0, "lift": .012, "hide": []}


@garment("tasselled-nightcap")
def _():
    M = hat_axes((0, -.12)); k = dense([[.0010, .200], [.018, .185], [.060, .120], [.102, .050], [.114, .0]], 30)
    def flop(a, p): q = p.copy(); h = smooth(.045, .20, p[..., 1]); q[..., 0] += .150 * h ** 1.3; q[..., 1] -= .165 * h ** 1.7; q[..., 2] -= .02 * h; return q
    cr, t, g = spun(HAT_C + [0, -.040, -.006], M, k[:, 0], k[:, 1], f=flop); tip = g[:, 0].mean(0); rng = np.random.default_rng(5); P = [tube(np.array([tip + d * .006, tip + d * .026]), np.array([.0036, .0016]), 4)[:2] for i in range(170) for y in [1 - 2 * (i + .5) / 170] for d in [np.array([np.cos(i * 2.4) * np.sqrt(1 - y * y), y, np.sin(i * 2.4) * np.sqrt(1 - y * y)])]]
    st = sum([put([facet(star2(.012), .003)], g[i, j] + (g[i, j] - HAT_C) * .010, (g[i, j] - HAT_C)) for i, j in ((4, 22), (14, 18), (24, 23), (86, 19), (76, 23), (94, 13), (40, 20), (56, 23), (66, 17))], []); return [H("cap", [(cr, t)], "satin", 0), H("band", [tube(g[:, -1] + [0, d, 0], .0105, 9, closed=True)[:2] for d in (0, .012)], "velvet", 1), H("pompom", P, "knit", 1), H("stars", st, "satin", 2)], {"hide": [], "hat": 1.712}


@garment("bedtime-bear")
def _():
    S = [((0, .020, 0), .036, (1, 1.1, .9)), ((0, .078, .004), .031, (1.05, 1, .95)), ((.024, .104, .002), .0125, (1, 1, .6)), ((-.024, .104, .002), .0125, (1, 1, .6)), ((.036, .038, .010), .0135, (1.7, .85, .9)), ((-.036, .038, .010), .0135, (1.7, .85, .9)), ((.020, -.016, .018), .0165, (.9, .9, 1.5)), ((-.020, -.016, .018), .0165, (.9, .9, 1.5))]
    bd = [sphere(c, r, 18, 13, k) for c, r, k in S]; mz = [sphere((0, .070, .030), .0140, 12, 9, (1.1, .85, .8)), sphere((0, .016, .024), .022, 14, 10, (1, 1.1, .5))] + [sphere((s * .020, -.016, .040), .0095, 10, 7, (1, 1, .4)) for s in (1, -1)] + [sphere((s * .024, .104, .008), .0070, 9, 7, (1, 1, .4)) for s in (1, -1)]; fc = [sphere((s * .0115, .083, .030), .0036, 8, 6) for s in (1, -1)] + [sphere((0, .075, .041), .0042, 8, 6, (1.2, .8, .7))]
    return in_hand([("bear", shift(bd, (0, .02, .01)), "velvet", 0), ("muzzle", shift(mz, (0, .02, .01)), "velvet", 1), ("face", shift(fc, (0, .02, .01)), "vinyl", 2), ("bow", put(bow(.026, .012, .03), (0, .072, .042), (0, 0, 1)), "satin", 2)], .024, "cup")


@garment("pillow-bag")
def _():
    a = np.linspace(0, PI2, 80, endpoint=False); o = np.stack([.074 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .5, .052 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .5 - .058], 1) ; o = (o - [0, -.058]) * (1 - .05 * np.abs(np.cos(2 * a)))[:, None] + [0, -.058]; e = np.column_stack([o, 0 * a]); fr = [tube(e, .0034, 6, closed=True)[:2]]; rf = loft([e, (e - [0, -.058, 0]) * [1.10, 1.14, 1] + [0, -.058, 0] + np.stack([0 * a, 0 * a, .004 * np.sin(a * 26)], 1)]); m = np.linspace(-2.3, 2.3, 24)
    return slung([("pillow", [pillow(o, .030, 8)], "satin", 0), ("frill", [rf], "lace", 1), ("moon", shift([tube(np.stack([-.022 * np.cos(m), .022 * np.sin(m), 0 * m], 1), .0062 * np.cos(m / 2.5 * np.pi / 2) ** .6 + .0005, 7)[:2], facet(star2(.009), .003)], (0, -.058, .030)), "satin", 2), ("piping", fr, "satin", 2)], .13, .0044, .050, ("satin", 2))


@garment("counting-sheep-earrings")
def _():
    w = [sphere((.011 * np.cos(k), -.026 + .008 * np.sin(k), 0), .0062, 9, 7) for k in np.arange(8) * PI2 / 8] + [sphere((0, -.026, 0), .0095, 10, 8)]; hd = [sphere((.015, -.024, .002), .0055, 9, 7, (.8, 1.15, .8)), sphere((.012, -.019, .002), .0024, 6, 4, (1.6, .6, .6))] + [tube(np.array([[x, -.034, 0], [x, -.043, 0]]), .0014, 5)[:2] for x in (-.007, -.002, .004, .009)]; return ear([("wool", w, "knit", 0), ("face", hd, "vinyl", 1), ("cloud", [sphere((x, y, 0), r, 9, 6, (1, 1, .6)) for x, y, r in ((0, .001, .0055), (.006, -.001, .0042), (-.006, -.001, .0042))] + [tube(np.array([[0, 0, 0], [0, -.017, 0]]), .0008, 4)[:2]], "pearl", 0)])


# ================================================================ SUMMER IN PARIS
@garment("breton-boat-top")
def _():
    b = body(climb(scoop(.108, .020, .016), .110), 1.065, arms=1.35, off=.0075, loose=True, fit=.03); on(b); ms = [b.mesh("top", "cotton", 0)] + [piping("edge", l, .0024, "cotton", 1) for l in b.loops()]; n = normals(b.p, b.T); y = b.p[:, 1]
    for y0 in np.arange(1.095, 1.360, .0235): s = Shell(above(y0), below(y0 + .0085), no_arms(.02), offset=.0088, relax=3, thick=0, bridge=0) if False else None
    ms[0] = b.mesh("top", "cotton", 0, extras={"pattern": "stripes"}); return ms + [buttons([.088, .098, .108], [1.452, 1.446, 1.438], .0050, .012, "gold", 2)], {"hide": [torso(1.10, 1.36), sleeve(.05, 1.28)]}


@garment("cafe-trench")
def _():
    b = Shell(above(1.080), jacket_open(-.020, .012, 1.08, 1.44), scoop(.078, .06, .02), arms_to(1.72), offset=lambda x, y, z, a: .0175 + .007 * smooth(.2, 1.4, a), relax=22, bridge=80, thick=.005); sk = open_front(skirt("coat", "cotton", 1.105, .500, .130, folds=7, fold=.024, rows=24, n=220, zone=0, power=.9, clear=.024, legs=.5, sway=.6), 1.5, 6); on(b, sk); c, e = lapels(b, "cotton", 0, 1.30, .018, .052, .036); ms = [b.mesh("bodice", "cotton", 0), sk] + c + bind("edge", sk, 1.5, 6, .0024, "satin", 1)
    q, n = ring_points(lambda a: 1.098, 120, off=.030); ms += [finish("belt", *tube(q, .0150, 9, closed=True, flat=.22, up=n)[:2], "cotton", 0), finish("collarpipe", *tube(e + [0, .0015, .001], .0018, 5)[:2], "satin", 1), buttons([s * .040 for s in (1, -1) for _ in range(3)], [1.290, 1.225, 1.160] * 2, .0092, .025, "vinyl", 2), sewn("flap", [boxy((.052, .034, .003), on_front(-.076, 1.335, .024), .3)], "cotton", 0), sewn("beltbow", put(bow(.044, .016, .20, droop=.5), on_front(.040, 1.098, .034), (.2, 0, 1)), "cotton", 0)] + [piping("cuffstrap", l, .0068, "cotton", 0) for l in sleeves_of(b)]
    return ms, {"arms": 12, "hide": [sleeve(.05, 1.65), {"y": [.58, 1.38], "arm": [-9, .05]}]}


@garment("polka-tea-dress")
def _():
    b = body(climb(vee(1.262, .34, .004), .102), 1.105, sleeve_at=.102, off=.0070, dip=0); sk = skirt("skirt", "satin", 1.125, .480, .140, folds=9, fold=.030, rows=26, n=160, zone=0, power=1.0, clear=.0100, legs=.55, sway=.8, extras={"pattern": "dots"}); on(b, sk); ms = [b.mesh("bodice", "satin", 0, extras={"pattern": "dots"}), sk, piping("waist", hem_ring(sk, 1), .0085, "satin", 1), ruffle("hem", hem_ring(sk), .045, kind="satin", zone=0, flare=.3, amp=.010, freq=.45)] + hanging(.02, .52, .052, .098, "satin", 0, folds=8, fold=.009, sag=.03, sway=.3, power=.9) + [ruffle("neckfrill", neckline(b), .020, down=lambda p, n: np.stack([np.sign(p[:, 0]) * .5, -.5 + 0 * p[:, 0], 0 * p[:, 0]], 1), kind="satin", zone=1, flare=.4, amp=.004)]
    return ms + [buttons([0] * 3, [1.225, 1.185, 1.145], .0058, .013, "pearl", 2), sewn("rose", rosette(on_front(.070, 1.118) + [0, 0, .014], .026, (.3, .1, 1), 11), "satin", 2)], {"arms": 14, "hide": [torso(.60, 1.24)]}


@garment("riviera-culottes")
def _():
    b = wide_legs("culottes", "cotton", 1.110, .420, .0085, .055); on(b); q, n = ring_points(lambda a: 1.094, 120, off=.0135); ms = [b.mesh("culottes", "cotton", 0), finish("band", *tube(q, .0150, 9, closed=True, flat=.22, up=n)[:2], "cotton", 0), finish("sash", *tube(q + n * .003 - [0, .002, 0], .0075, 8, closed=True, flat=.3, up=n)[:2], "satin", 1)] + [piping("hem", l, .0036, "satin", 1) for l in b.loops() if l["p"][:, 1].mean() < .8]
    return ms + [sewn("bow", put(bow(.034, .013, .14, droop=.4), on_front(.060, 1.092, .020), (.3, 0, 1)), "satin", 1), buttons([s * .038 for s in (1, 1, 1, -1, -1, -1)], [1.060, 1.020, .980] * 2, .0062, .016, "gold", 2)], {"hide": [torso(.46, 1.08)]}


@garment("seine-silk-headscarf")
def _():
    from hair import scalp
    U, V_ = np.meshgrid(np.linspace(-1, 1, 49), np.linspace(0, 1, 30), indexing="ij"); p = np.zeros((49, 30, 3)); C_ = HEAD_C
    for i in range(49):
        for j in range(30):
            a = U[i, j] * 1.62; e = np.array([np.sin(a), np.cos(a), 0]); b_ = V_[i, j] * 2.05 - .28; d = np.array([np.sin(a) * np.cos(b_ * .9), np.cos(a) * np.cos(b_ * .9) + .25 * np.sin(b_), -np.sin(b_)]); d /= np.linalg.norm(d); ph, el = np.arctan2(d[0], d[2]), np.arcsin(np.clip(d[1], -1, 1)); p[i, j] = scalp(np.array([ph]), np.array([max(el, -.35)]), .044 + .010 * np.sin(b_))[0]
    p = gaussian_filter1d(gaussian_filter1d(p, 1.6, axis=0, mode="nearest"), 1.6, axis=1, mode="nearest"); P = p.reshape(-1, 3); T = grid_tris(49, 30); n = normals(P, T); T = T[:, ::-1] if (n * (P - C_)).sum() < 0 else T; from scipy.interpolate import make_interp_spline; tie = []
    for s, i in ((1, 48), (-1, 0)): q = np.array([p[i, 2], [s * .098, 1.560, .040], [s * .062, 1.505, .070], [0, 1.488, .098]]); tie.append(tube(make_interp_spline(np.linspace(0, 1, 4), q, 3)(np.linspace(0, 1, 24)), .0110 - .003 * np.linspace(0, 1, 24), 7, flat=.4)[:2])
    pt = [loft([np.stack([(.004 + .050 * k) * np.linspace(-1, 1, 7) + s * .030 * k, 1.485 - .085 * k + .02 * np.abs(np.linspace(-1, 1, 7)) * k, .104 + .008 * k + .004 * np.cos(np.linspace(-1, 1, 7) * 5)], 1) for k in np.linspace(0, 1, 9)], False) for s in (1, -1)]
    return [H("scarf", [(P, T)], "satin", 0), H("border", [tube(p[:, 1], .0036, 6)[:2], tube(p[:, 4], .0022, 5)[:2]], "satin", 1), H("tie", tie + [sphere((0, 1.488, .102), .010, 10, 8)] + pt, "satin", 0)], NO


@garment("felt-beret")
def _():
    ax = np.array([.34, .90, -.10]); ax /= np.linalg.norm(ax); M = hat_axes((.36, -.12)); k = dense([[.0005, .052], [.060, .054], [.120, .040], [.146, .020], [.128, .002], [.114, -.006], [.113, -.022]], 34); sl = lambda a, p: p + np.stack([0 * p[..., 0], .010 * np.sin(a * 2 + 1)[:, None] * smooth(.04, .12, np.hypot(p[..., 0], p[..., 2])), 0 * p[..., 0]], -1); cr, t, g = spun(HAT_C + [.002, -.024, -.004], M, k[:, 0], k[:, 1], f=sl); tp = g[:, 0].mean(0)
    return [H("felt", [(cr, t), tube(np.array([tp, tp + M[1] * .014, tp + M[1] * .022 + [.004, 0, 0]]), .0034, 6)[:2]], "velvet", 0), H("band", [tube(g[:, -1], .0052, 7, closed=True)[:2]], "leather", 1), H("pin", put([hoop(.012, .0022), sphere((0, 0, .001), .0062, 10, 7)] + turn([tube(np.array([[-.018, 0, .002], [.018, 0, .002]]), .0014, 5)[:2]], .6), g[88, 17], (g[88, 17] - HAT_C) * [1, .6, 1]), "gold", 2)], {"hide": [], "hat": 1.712}


@garment("cap-toe-ballerinas")
def _():
    L, ms, ex = flat("leather", 0, .004, .002, ("leather", 1)); p, t = ms[0].p, ms[0].t; f = lambda p: 0.050 - p[:, 1] - 0.052 * smooth(.03, .09, p @ L.d) + .085 * smooth(.116, .144, p @ L.d); a, b_ = cut(L.points(), L.tris(), f); body_ = cut(a, b_, lambda q: .142 - q @ L.d); cap = cut(a, b_, lambda q: q @ L.d - .142); ms = [piece("shoe", *body_, "leather", 0), piece("cap", *cap, "vinyl", 1), ms[1]]
    P = L.points(.0008).reshape(L.n, L.m, 3); K = [];
    for s in np.linspace(.020, .110, 9):
        i = int(np.argmin(np.abs(L.S - s)))
        for sg in (0, np.pi): j = int(np.argmin(np.abs(np.angle(np.exp(1j * (L.ang - sg)))))); K.append(sphere(P[i, j], .0016, 5, 4))
    return pair(ms + [piece("quilt", *merge(K), "gold", 2), piece("bow", *on_toe(L, bow(.016, .007, .010), .124, .051), "vinyl", 1)]), ex


@garment("riviera-box-bag")
def _():
    q = [tube(np.array([[-.052 + .026 * i, -.012, .0265], [-.026 + .026 * i, -.096, .0265]]) if s else np.array([[-.026 + .026 * i, -.012, .0265], [-.052 + .026 * i, -.096, .0265]]), .0012, 4)[:2] for i in range(4) for s in (0, 1)]; tw = [tube(np.stack([.0 + .018 * k * 0 + .010 * np.cos(k), -.050 + .013 * np.sin(k), .030 + 0 * k], 1), .0026, 6, closed=True)[:2] for k in [np.linspace(0, PI2, 24, endpoint=False)]]; a = np.linspace(0, np.pi, 26); hd = [tube(np.stack([.030 * np.cos(a), .030 * np.sin(a) - .004, 0 * a], 1), .0048, 8, flat=.7)[:2]]
    return slung([("box", [boxy((.062, .046, .026), (0, -.054, 0), .16)], "leather", 0), ("quilting", q + hd, "leather", 1), ("lock", tw + [sphere((s * .030, -.006, 0), .0055, 9, 7) for s in (1, -1)] + [boxy((.004, .010, .003), (0, -.050, .032), .4, 10, 8)], "gold", 2)], .125, .0018, .046, ("gold", 2))


@garment("paper-bag-baguettes")
def _():
    a = np.linspace(0, PI2, 32, endpoint=False); bg = [loft([np.stack([r * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .6, y + .004 * np.sin(a * 7) * (y > .06), r * .62 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .6], 1) for r, y in ((.0005, -.075), (.030, -.075), (.034, .000), (.037, .075), (.0355, .078))])]; B_, C_ = [], []
    for x, z, h, t in ((-.012, .004, .215, -.10), (.010, -.004, .245, .06), (.018, .010, .185, .18)):
        k = np.linspace(0, 1, 26); c = np.stack([x + t * .25 * k, -.05 + h * k, z + 0 * k], 1); B_.append(tube(c, .0125 * np.sin(np.clip(.04 + .93 * k, 0, 1) * np.pi) ** .28, 10)[:2]); C_ += [tube(np.array([c[i] + [-.008, -.004, .0105], c[i] + [.008, .008, .0105]]), .0020, 4)[:2] for i in range(13, 25, 3)]
    return in_hand([("paper", bg, "cotton", 0), ("bread", B_, "leather", 1), ("cuts", C_, "cotton", 0), ("ribbon", [tube(np.stack([.0360 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .6, 0 * a - .004, .0230 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .6], 1), .0042, 6, closed=True, flat=.4)[:2]] + put(bow(.024, .010, .04), (0, -.004, .026), (0, 0, 1)), "satin", 2)], .028, "cup")


@garment("eclair-pearl-strand")
def _():
    P, K = [], []; p, n = long_loop(.340, .064, .0075, 220); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([p, p[:1]]), axis=0), axis=1))]
    for u in np.linspace(0, s[-1], int(s[-1] / .0112), endpoint=False): i = min(int(np.searchsorted(s, u, side="right")) - 1, 219); P.append(sphere(p[i] + (p[(i + 1) % 220] - p[i]) * (u - s[i]) / max(s[i + 1] - s[i], 1e-9), .0053, 9, 6))
    c = p[0] + [0, .040, .006]; K = put([sphere((0, 0, .004), .0110, 12, 9, (1.2, .8, .9))] + [sphere((s_ * .011, .004, .002), .0060, 9, 6) for s_ in (1, -1)], c, (0, 0, 1)); return [finish("pearls", *merge(P), "pearl", 0), finish("knot", *merge(K), "gold", 1, w="chest")], NO


@garment("left-bank-sunglasses")
def _():
    from jewels import part, both, rim, bridge, arm, lens, superellipse
    o = superellipse(.0325, .0215, 2.2, 84, skew=.0100, lift=.0075); f = both([rim(o, .0034, .9)]) + [bridge(o, .0034, .005, .002)]; return [part("frame", f, "vinyl", 0), part("arms", both([arm(o, .0023, 2.6)]), "vinyl", 1), part("lens", both([lens(o)]), "lens", 2)], NO
