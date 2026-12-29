"""Story collections 16 to 20: Prom Night, Masquerade Ball, Starlight Academy, Fairytale Wedding, Secret Garden."""
from atelier import *
from atelier import _from_loop

LOB = lambda n, d=.10: (lambda a, t: 0)
petals = lambda r, n=5: lambda q, m, i: put(bloom(r, n, .22), q, m, roll=i * .7)
dot = lambda r: lambda q, m, i: [sphere(q, r, 8, 6)]
jewel = lambda r: lambda q, m, i: put([gem((0, 0, .001), r, 6, .7)], q, m)


def roset(r, n=9): return lambda q, m, i: rosette(q + m * .004, r, tuple(m), n, i)


# ================================================================ PROM NIGHT
@garment("cupcake-prom-dress")
def _():
    b = body(sweetheart(1.306, .032, .04), 1.085, off=.0060, bridge=44, dip=.03); ts = tiers("tulle", [(1.10, .230, .330, 21, .030, 0), (1.10, .420, .320, 19, .032, 1), (1.10, .610, .290, 17, .032, 0), (1.10, .800, .220, 15, .030, 1)], 0, 2, power=.62, legs=.3); ln = skirt("lining", "satin", 1.09, .24, .24, folds=9, fold=.02, rows=14, n=120, zone=0, power=.7, clear=.006, legs=.3, sway=.7); on(b, ts[0]); ms = [b.mesh("bodice", "sequin", 0), ln] + ts + edges(b, .0030, "satin", 2)
    for t in ts: ms.append(piping("tierhem", hem_ring(t), .0042, "satin", 2))
    c = Cloth(ts[3]); return ms + [c.sew("roses", [(d, .92) for d in range(12, 360, 40)], roset(.020), "satin", 2)] + [sewn("bigbow", put(bow(.105, .055, .16, droop=.2), [0, 1.085, on_front(0, 1.08)[2] * -1 - .060], (0, .1, -1)), "satin", 2), sewn("straps", [shoulder_strap(s, .080, r=.0028) for s in (1, -1)], "satin", 2)], {"arms": 26, "hide": [torso(.30, 1.27)]}


@garment("slit-sequin-gown")
def _():
    b = body(one_shoulder(1.322)[0], 1.05, off=.0062) if False else Shell(above(1.045), *one_shoulder(1.322), offset=.0064, relax=14, bridge=50); sk = open_front(skirt("skirt", "sequin", 1.070, .016, .115, folds=7, fold=.026, power=2.2, rows=36, n=240, zone=0, legs=.6, clear=.0080, sway=.7), .1, .1) if False else skirt("skirt", "sequin", 1.070, .016, .115, folds=7, fold=.026, power=2.2, rows=36, n=240, zone=0, legs=.6, clear=.0080, sway=.7)
    G_ = sk.p.reshape(-1, 36, 3).copy(); a = np.arctan2(G_[:, 0, 0], G_[:, 0, 2]); d = np.degrees(a) - 24; y = G_[..., 1]; op = 11 * smooth(.52, .22, y); side_ = np.sign(d)[:, None]; near = np.exp(-(np.abs(d)[:, None] / 26) ** 2); th = np.radians(op * near) * side_; x, z = G_[..., 0].copy(), G_[..., 2].copy(); G_[..., 0] = x * np.cos(th) + z * np.sin(th); G_[..., 2] = z * np.cos(th) - x * np.sin(th); sk.p = G_.reshape(-1, 3)
    q = sk.p[sk.t].mean(1); da = np.degrees(np.arctan2(q[:, 0], q[:, 2])) - 24; e = sk.p[sk.t]; wd = np.max(np.linalg.norm(e - np.roll(e, 1, 1), axis=2), 1); ok = ~((q[:, 1] < .64) & (np.abs(da) < 11 * smooth(.52, .22, q[:, 1]) * .92)); sk.t = sk.t[ok]
    on(b, sk); ms = [b.mesh("bodice", "sequin", 0), sk] + [piping("edge", l, .0030, "satin", 1) for l in b.loops()]; P = []
    for i, (x, y, r) in enumerate(((.085, 1.405, .024), (.060, 1.375, .019), (.103, 1.375, .017), (.040, 1.350, .014))): P += rosette(on_front(x, y, .012), r, (x * 4, .2, 1), 9, i)
    return ms + [sewn("roses", P, "satin", 1), seam([(-.10 + .2 * u, 1.10 + .11 * u ** 1.3) for u in np.linspace(0, 1, 40)], .0045, "gem", 2)], {"arms": 6, "hide": [torso(.57, 1.27)]}


@garment("tulle-rosette-top")
def _():
    b = body(sweetheart(1.300, .024, .02), 1.150, off=.0064, bridge=44); on(b); ms = [b.mesh("top", "satin", 0)] + edges(b, .0026, "satin", 0); P, L_ = [], []
    for r_, y in enumerate((1.280, 1.245, 1.210, 1.175)):
        for x in np.linspace(-.105, .105, 8) + .013 * (r_ % 2):
            q = on_front(x, y, .009)
            if np.isfinite(q).all(): P += rosette(q, .0175, (x * 6, .1, 1), 8, r_ + int(x * 90))
    f, lp = bardot(1.345, .060, "tulle", 1); return ms + [sewn("roses", P, "velvet", 0)] + f + [piping("hem", min(b.loops(), key=lambda l: l["p"][:, 1].mean()), .0040, "gem", 2)], {"hide": [torso(1.17, 1.26)]}


@garment("cloud-tulle-maxi")
def _():
    ts = [skirt(f"t{i}", "tulle", 1.100, y, f, folds=fo, fold=.034, rows=26, n=170, zone=z, seed=i, power=.72, legs=.35, clear=.022 - .005 * i, sway=.9, extras={"sheer": .8, "stars": 1} if i == 0 else {"sheer": .8}) for i, (y, f, fo, z) in enumerate(((.120, .300, 15, 1), (.060, .310, 17, 0), (.020, .320, 19, 0)))]; ln = skirt("lining", "satin", 1.09, .10, .22, folds=9, fold=.02, rows=18, n=120, zone=0, power=.8, clear=.005, legs=.4, sway=.7); on(ts[0]); q, n = ring_points(lambda a: 1.090, 120, off=.020)
    return [ln] + ts + [finish("band", *tube(q, .0170, 10, closed=True, flat=.22, up=n)[:2], "satin", 0), Cloth(ts[0]).sew("stones", scatter(50, .05, .7, 3), jewel(.0050), "gem", 2), sewn("bow", put(bow(.070, .034, .30, droop=.25), on_front(.0, 1.088, .030), (0, 0, 1)), "satin", 1)], {"arms": 22, "hide": [torso(.16, 1.06)]}


@garment("bow-back-gown")
def _():
    b = body(lambda x, y, z, a: np.where(z > 0, 1.335 - y, 1.13 - y), 1.060, off=.0064, bridge=44); sk = skirt("skirt", "satin", 1.080, .016, .150, folds=9, fold=.034, power=1.7, rows=34, n=168, zone=0, legs=.5, clear=.0082, sway=.8); on(b, sk); z = on_front(0, 1.06)[2] * -1 - .055; P = put(bow(.150, .075, 0, puff=.5), [0, 1.075, z], (0, .1, -1)); t = np.linspace(-1, 1, 9); T = []
    for s in (1, -1):
        rows = [np.stack([s * (.02 + .10 * k) + t * (.022 + .050 * k), 1.06 - 1.00 * k + 0 * t, z - .012 - .10 * k - .010 * np.cos(t * 4 + k * 5)], 1) for k in np.linspace(0, 1, 22)]; T.append(loft(rows, False))
    ms = [b.mesh("bodice", "satin", 0), sk, sewn("bow", P, "satin", 1)] + edges(b, .0026, "satin", 0); m = finish("tails", *merge(T), "satin", 1); m.attrs["sway"] = smooth(1.06, .1, m.p[:, 1]) * .8; cs = Cloth(sk)
    return ms + [m, sewn("straps", [tube(np.array([on_front(s * (.080 + .012 * u), 1.33 + .125 * u, .006) for u in np.linspace(0, 1, 14)]), .0036, 6)[:2] for s in (1, -1)], "gem", 2), fronts([-.075, -.05, -.025, 0, .025, .05, .075], [1.320] * 7, lambda q: [gem((0, 0, .001), .0058, 6, .7)], "gem", 2, "neckstones")], {"arms": 10, "hide": [torso(.12, 1.30)]}


@garment("rose-corsage")
def _():
    q, d = on_arm(1.78, 40, .012); q2, d2 = on_arm(1.70, 5, .010); q3, d3 = on_arm(1.70, 80, .010); r, n = wrist(.030, .0040, 48); A_ = lambda nm, P, k, z: finish(nm, *merge(P), k, z, torso=False, arm=1.8)
    rb = sum([put([tube(np.array([[0, 0, 0], [s * .006, -.020, .004], [s * .012, -.042, .002]]), .0024, 5, flat=.3)[:2]], q, d) for s in (1, -1, 2)], []); return pair([A_("band", [tube(r, .0042, 7, closed=True, flat=.4, up=n)[:2]], "satin", 1), A_("roses", rosette(q, .024, tuple(d), 11) + rosette(q2, .015, tuple(d2), 8, 1) + rosette(q3, .015, tuple(d3), 8, 2), "satin", 0), A_("leaves", put(turn([leaf(.030)], .9) + turn([leaf(.030)], 2.9) + turn([leaf(.030)], -1.1), q - d * .002, d) + rb, "satin", 2)])[:3], NO


@garment("sweetheart-tiara")
def _():
    P, a, p, top, out, ax = crown_of(lambda a: .012 + .030 * np.exp(-(a / .30) ** 2) + .014 * np.exp(-((np.abs(a) - .68) / .14) ** 2), arc=1.25, kind="silver", bars=6); S = [gem(top[i] + out[i] * .002, .0036, 6, .7, out[i]) for i in range(2, 95, 4)] + [gem(p[i] + out[i] * .003, .0030, 6, .7, out[i]) for i in range(1, 95, 3)]; k = 48; hrt = put([facet(heart2(.0135), .006)], p[k] + ax * .024 + out[k] * .004, out[k]); return [H("frame", P, "silver", 0), H("stones", S, "gem", 1), H("heart", hrt + sum([put([facet(heart2(.0072), .004)], p[i] + ax * .013 + out[i] * .003, out[i]) for i in (22, 74)], []), "gem", 2)], NO


@garment("prom-queen-sash")
def _():
    on(); S = np.linspace(0, 1, 70); lo, hi = [], []
    for u in S: x = .118 - .235 * u; y = 1.445 - .395 * u; lo.append(on_front(x - .0195, y + .0116, .013)); hi.append(on_front(x + .0195, y - .0116, .013))
    P = np.stack([np.array(lo), (np.array(lo) + hi) / 2 + [0, 0, .0015], np.array(hi)], 1); ok = np.isfinite(P).all((1, 2)); P = gaussian_filter1d(P[ok], 2, axis=0, mode="nearest"); n = len(P); f = loft(list(P), False); f = [(f[0], f[1] if normals(*f)[:, 2].mean() > 0 else f[1][:, ::-1])]
    bk = []
    for u in S: x = .118 - .235 * u; y = 1.445 - .395 * u; bk.append([np.array([x - .0195, y + .0116, -ray(np.array([x - .0195, y + .0116, 0]), np.array([0, 0, -1.0])) - .013]), np.array([x + .0195, y - .0116, -ray(np.array([x + .0195, y - .0116, 0]), np.array([0, 0, -1.0])) - .013])])
    B_ = np.array(bk); ok = np.isfinite(B_).all((1, 2)); B_ = gaussian_filter1d(B_[ok], 2, axis=0, mode="nearest"); q, T = loft(list(B_), False); T = T[:, ::-1] if normals(q, T)[:, 2].mean() > 0 else T
    ed = [tube(P[:, j] + [0, 0, .001], .0022, 5)[:2] for j in (0, 2)] + [tube(B_[:, j], .0022, 5)[:2] for j in (0, 1)]; c = P[n // 2, 1] + [0, 0, .006]; ax_ = [tube(np.array([P[0, j], B_[0, k]]), .003, 5)[:2] for j, k in ((0, 0), (2, 1))] + [tube(np.array([P[-1, j], B_[-1, k]]), .003, 5)[:2] for j, k in ((0, 0), (2, 1))]
    st = sum([put([facet(star2(.0075), .002)], P[i, 1] + [0, 0, .003], (P[i, 1, 0] * 4, 0, 1)) for i in (8, 15, 22, n - 24, n - 17, n - 10)], []); cr = put([pillow(np.array([[-.016, -.010], [.016, -.010], [.020, .012], [.009, .001], [0, .016], [-.009, .001], [-.020, .012]]), .003, 3)], c, (0, 0, 1)); return [sewn("sash", f + [(q, T)], "satin", 0), sewn("edge", ed + ax_, "satin", 1), sewn("crown", cr + st, "gold", 2)], NO


@garment("platform-prom-heels")
def _():
    L, ms, ex = pump("satin", 0, ("satin", 0), ("satin", 0), th=.40, T=.030, r=(.026, .018), point=.004, vamp=-.004, square=True); m, q, D = ankle(.092, .0046); ms.append(piece("strap", *m, "satin", 0)); st = [gem(q[i] + D[i] * .003, .0036, 6, .7, D[i]) for i in range(0, len(q), 3)]; return pair(ms + [piece("anklestones", *merge(st), "gem", 1), piece("heart", *on_toe(L, [facet(heart2(.015), .007)], .132, .052), "gem", 1)]), ex


@garment("crystal-shell-clutch")
def _():
    a = np.linspace(-.02, np.pi + .02, 60); o = np.stack([.062 * np.cos(a), .056 * np.sin(a) * (1 + .05 * np.cos(a * 11)) - .068], 1); o = np.vstack([o, [[-.030, -.082], [.030, -.082]]]); rb = [tube(np.stack([np.cos(t) * np.linspace(.012, .058, 10), -.074 + np.sin(t) * np.linspace(.008, .052, 10), .018 * np.sin(np.linspace(.35, .95, 10) * np.pi) + .006], 1), .0026, 6)[:2] for t in np.linspace(.2, np.pi - .2, 9)]
    return slung([("shell", [pillow(o, .020, 7)], "satin", 0), ("ribs", rb, "gem", 1), ("clasp", [sphere((0, -.080, .008), .0085, 12, 9)], "pearl", 1)], .085, .0020, .030, ("silver", 2))


@garment("rhinestone-tassel-drops")
def _():
    S = [gem((0, 0, .002), .0058, 8, .7)]; L_ = [tube(np.array([[0, -.004, 0], [0, -.012, 0]]), .001, 5)[:2]]; S += [gem((0, -.018, .002), .0085, 8, .7)]
    for i, x in enumerate(np.linspace(-.010, .010, 5)): S += [gem((x * (1 + .03 * j), -.030 - .0072 * j, .001 - .001 * (i % 2)), .0030, 6, .7) for j in range(7 - abs(i - 2))]; L_.append(tube(np.array([[x, -.027, -.001], [x * 1.2, -.030 - .0072 * (6 - abs(i - 2)), -.001]]), .0007, 4)[:2])
    return ear([("stones", S, "gem", 0), ("setting", L_ + [tube(circle(.0096) + [0, -.018, 0], .0012, 5, closed=True)[:2]], "silver", 1)])


# ================================================================ MASQUERADE BALL
@garment("harlequin-gown")
def _():
    b = body(climb(square(1.300, .096, 1.37), .108), 1.060, sleeve_at=.108, off=.0066, dip=.07, bridge=50); sk = skirt("skirt", "satin", 1.085, .020, .300, folds=1, fold=0, rows=34, n=192, zone=0, power=.62, clear=.010, legs=.35, sway=.55); on(b, sk); c = Cloth(sk); V0 = np.linspace(.04, .99, 8); D_, S_ = [], []
    def dia(rows, z):
        P, T, W_, SW, M_, o = [], [], [], [], {m: [] for m in sk.morphs}, 0
        for k in range(16):
            for r_ in rows:
                if (k + r_) % 2 != z or r_ % 2: continue
                v0, v1 = V0[r_], V0[r_ + 1]; u = np.linspace(-1, 1, 9); g = np.linspace(-1, 1, 9); U, G2 = np.meshgrid(u, g, indexing="ij"); d = (k * 22.5) + (U + G2) * .5 * 22.5; v = (v0 + v1) / 2 + (U - G2) * .5 * (v1 - v0); p, m, i = c.at(d, np.clip(v, .0, .998)); P.append((p + m * .0046).reshape(-1, 3)); t = grid_tris(9, 9); nn = normals(P[-1], t); t = t[:, ::-1] if (nn * m.reshape(-1, 3)).sum() < 0 else t; T.append(t + o); o += 81; i = i.reshape(-1); W_.append(sk.w[i]); SW.append(sk.attrs["sway"][i]); [M_[m].append(sk.morphs[m][i]) for m in M_]
        return finish("diamonds", np.concatenate(P), np.concatenate(T), "velvet", 1, w=np.concatenate(W_), sway=np.concatenate(SW), morphs={m: np.concatenate(v) for m, v in M_.items()})
    X = [c.lines("lattice", [(np.linspace(k * 22.5, k * 22.5 + s * 22.5 * 3.5, 60), np.linspace(V0[0], V0[-1], 60)) for k in range(16) for s in (1, -1)], .0032, "gold", 2)]; ms = [b.mesh("bodice", "velvet", 1), sk, dia(range(7), 0)] + X + [piping("hem", hem_ring(sk), .0070, "gold", 2), ruffle("neckruff", neckline(b), .022, down=(0, 1, 0), kind="lace", zone=0, flare=.25, amp=.005)] + puff(-.22, .52, .056, "satin", 0, trim="gold", neck=.108, base=.010)
    return ms + [sewn("bells", sum([put([sphere((0, 0, .004), .0085, 10, 8)], on_front(0, y, .010), (0, 0, 1)) for y in (1.265, 1.225, 1.185, 1.145, 1.105)], []), "gold", 2), Cloth(sk).sew("hembells", [(k * 22.5, .985) for k in range(16)], dot(.0105), "gold", 2)], {"arms": 26, "hide": [torso(.12, 1.26)]}


@garment("peacock-gown")
def _():
    b = body(sweetheart(1.312, .040, .06), 1.045, off=.0062, bridge=44); sk = skirt("skirt", "satin", 1.065, .016, .200, folds=9, fold=.030, power=2.0, rows=36, n=170, zone=0, legs=.5, clear=.0082, sway=.75); reshape(sk, lambda a, y: (y, 1 + .30 * smooth(.45, 0, y) * (np.cos(a) < 0) * np.cos(a) ** 2)); on(b, sk); c = Cloth(sk); E1, E2, E3 = [], [], []; pts = []
    for r_, v in enumerate((.24, .37, .50, .63, .76, .89)): n = 11 + 2 * (r_ // 2); pts += [((k + .5 * (r_ % 2)) * 360 / n, v) for k in range(n)]
    def eye(rx, ry, z, dy=0): return lambda q, m, i: put([pillow(np.array([[rx * np.cos(t), ry * np.sin(t) + dy] for t in np.linspace(0, PI2, 18, endpoint=False)]), .0022, 3, .1)], q + m * z, m)
    def barb(q, m, i): return put([tube(np.array([[0, .020, .002], [0, .075, .002]]), .0016, 4)[:2]] + [tube(np.array([[0, .030 + .012 * j, .002], [s * .012, .040 + .012 * j, .002]]), .0010, 4)[:2] for j in range(3) for s in (1, -1)], q, m)
    ms = [b.mesh("bodice", "sequin", 0), sk] + edges(b, .0030, "gold", 2) + [c.sew("fans", pts, eye(.027, .034, .001), "velvet", 1), c.sew("golds", pts, eye(.019, .024, .0032, -.004), "gold", 2), c.sew("hearts", pts, eye(.0115, .0145, .0054, -.007), "velvet", 0), c.sew("barbs", pts, barb, "gold", 2)]
    P = [];
    for s in (1, -1):
        for i in range(5): q = on_front(s * (.030 + .020 * i), 1.305 + .010 * i, .010); P.append(plume(q, .085 + .010 * i, np.pi / 2 - s * (.10 + .16 * i), s * .02, .013, .004))
    return ms + [sewn("bustfeathers", P, "feather", 1)], {"arms": 10, "hide": [torso(.12, 1.27)]}


@garment("venetian-coat")
def _():
    b = Shell(above(1.080), jacket_open(.018, .010, 1.08, 1.44), scoop(.080, .05, .022), arms_to(1.30), offset=lambda x, y, z, a: .0170 + .004 * smooth(0, 1.2, a), relax=20, bridge=80, thick=.005); sk = open_front(skirt("coat", "brocade", 1.105, .400, .170, folds=7, fold=.030, rows=26, n=220, zone=0, power=.8, clear=.024, legs=.45, sway=.5), 9, 30); on(b, sk); ms = [b.mesh("bodice", "brocade", 0), sk] + bind("edge", sk, 9, 30, .0052, "gold", 2) + [piping("trim", max(b.loops(), key=lambda l: len(l["p"])), .0046, "gold", 2)] + hanging(1.18, 1.52, .056, .092, "velvet", 1, folds=1, fold=0, sag=.03, sway=.1, hem=(.0048, "gold", 2), name="cuff", power=.8) + hanging(1.30, 1.82, .040, .075, "lace", 1, folds=9, fold=.006, sag=.06, sway=.5, name="frill"); B_ = []
    for i in range(6):
        for s in (1, -1): y = 1.375 - .052 * i; B_ += put([sphere((0, 0, .003), .0066, 10, 7, (1, 1, .6)), tube(np.array([[0, 0, 0], [s * .024, 0, 0]]), .0024, 5)[:2]], on_front(s * (.030 - .002 * i), y, .023), (s * .2, 0, 1))
    pk = Cloth(sk).sew("pockets", [(48, .20), (-48, .20)], lambda q, m, i: put([boxy((.040, .014, .004), (0, 0, .004), .4)] + [sphere((x, -.004, .010), .0050, 8, 6) for x in (-.022, 0, .022)], q, m), "gold", 2); return ms + [sewn("buttons", B_, "gold", 2), pk], {"arms": 16, "hide": [sleeve(.05, 1.18), {"y": [.50, 1.10], "arm": [-9, .05], "back": 2}]}


@garment("jester-skirt")
def _():
    sk = skirt("skirt", "satin", 1.075, .640, .165, folds=1, fold=0, rows=22, n=192, zone=0, power=.62, clear=.010, legs=.45, sway=.55); un = skirt("net", "tulle", 1.065, .580, .130, folds=17, fold=.022, rows=14, n=150, zone=1, power=.62, clear=.005, legs=.45, sway=.8); reshape(sk, lambda a, y: (y - .105 * smooth(1.0, .64, y) * (np.abs(np.sin(a * 4))) ** 1.0 + .03 * smooth(1.0, .64, y), 1 + 0 * y)); on(sk); c = Cloth(sk); W_ = []
    N_ = sk.grid[0] - 1; tc = (sk.t // sk.grid[1]); lo_ = tc.min(1); hi_ = tc.max(1); lo_ = np.where(hi_ - lo_ > 2, hi_, lo_); band_ = np.floor(lo_ / N_ * 8 + 1e-6).astype(int) % 2 == 0; W_.append(finish("panel", *(lambda u: (sk.p[u[0]], u[1].reshape(-1, 3)))(np.unique(sk.t[band_], return_inverse=True)), "velvet", 1, w=sk.w[np.unique(sk.t[band_])], sway=sk.attrs["sway"][np.unique(sk.t[band_])], morphs={a: g[np.unique(sk.t[band_])] for a, g in sk.morphs.items()})); hem_, wst = hem_ring(sk), hem_ring(sk, 0); BL = c.sew("bells", [(22.5 + 45 * k, .995) for k in range(8)], lambda q, m, i: [sphere(q + [0, -.010, 0], .0120, 12, 9), sphere(q + [0, .001, 0], .0045, 7, 5)], "gold", 2); sk.t = sk.t[~band_]
    return [un, sk] + W_ + [piping("hem", hem_, .0036, "gold", 2), BL, piping("waist", wst, .0105, "velvet", 1), sewn("bow", put(bow(.030, .013, .05), on_front(0, 1.070, .022), (0, 0, 1)), "gold", 2)], {"arms": 18, "hide": [torso(.70, 1.045)]}


@garment("feathered-mask")
def _():
    ms, mk, zf = mask(lambda x: .022 + .020 * smooth(.02, .075, x), lambda x: -.024 + .010 * smooth(.02, .07, x), "sequin"); F = []
    for s in (1, -1):
        for i in range(7): x = s * (.078 - .008 * i); y = 1.668 + .000 * i - .004 * i; F.append(plume([x, y, float(zf(x, y)) - .002], .105 - .010 * i, np.pi / 2 - s * (.75 - .10 * i), s * .015, .0135, .02))
    S = [];
    for s in (1, -1): S += put([facet(circle(.0072, 8)[:, :2], .004)], [s * .068, 1.660, float(zf(.068, 1.66)) + .003], (s * .4, 0, 1)); S += [gem([s * (.012 + .008 * j), 1.6485 + .0012 * j, float(zf(.012 + .008 * j, 1.65)) + .002], .0022, 6, .7) for j in range(6)]
    return ms + [mk("feathers", F, "feather", 1), mk("stones", S + put([gem((0, 0, 0), .0062, 8, .7)], [0, 1.652, float(zf(0, 1.652)) + .003], (0, 0, 1)), "gem", 2)], NO


@garment("moon-mask-on-a-stick")
def _():
    a = np.linspace(0, PI2, 80, endpoint=False); o = np.stack([.074 * np.cos(a), .052 * np.sin(a) * (1 - .12 * np.abs(np.cos(a)))], 1); from geom import _clip; g = 61; X, Y = np.meshgrid(np.linspace(-.076, .076, g), np.linspace(-.056, .056, 45), indexing="ij"); f = 1 - (X / .074) ** 2 - (Y / .050) ** 2
    for s in (1, -1): f = np.minimum(f, ((X * s - .034) / .020) ** 2 + ((Y - .006 - .15 * (X * s - .034)) / .011) ** 2 - 1)
    q = np.stack([X, Y, -3.2 * X ** 2 - 1.5 * Y ** 2 + .008 * np.exp(-(X / .010) ** 2) * (Y < .01)], 2).reshape(-1, 3); p, t, _ = _clip(q, grid_tris(g, 45), f.reshape(-1)); up = [0, .235, .0]; sh = lambda P: shift(P, (0, .235, .012)); z = lambda x, y: -3.2 * x ** 2 - 1.5 * y ** 2
    rim_ = [tube(np.stack([.074 * np.cos(a), .050 * np.sin(a), z(.074 * np.cos(a), .050 * np.sin(a))], 1), .0026, 6, closed=True)[:2]] + [tube(np.stack([s * (.034 + .020 * np.cos(a)), .006 + .003 * np.cos(a) + .011 * np.sin(a), z(.034 + .020 * np.cos(a), .006 + .011 * np.sin(a))], 1), .0018, 6, closed=True)[:2] for s in (1, -1)]
    m = np.linspace(-2.3, 2.3, 24); mn = put([tube(np.stack([-.015 * np.cos(m), .015 * np.sin(m), 0 * m], 1), .0045 * np.cos(m / 2.5 * np.pi / 2) ** .6 + .0004, 7)[:2]], (0, .034, .004), (0, .2, 1)); st = sum([put([facet(star2(.007), .002)], (x, y, z(x, y) + .003), (x * 6, 0, 1)) for x, y in ((.055, .024), (-.055, .024), (.030, -.026), (-.030, -.026))], []); k = np.linspace(-.10, .19, 40)
    rb = [tube(np.stack([.0068 * np.cos(k * 90), k, .0068 * np.sin(k * 90)], 1), .0018, 5)[:2]]; tl = [tube(np.stack([s * (.006 + .018 * u) + .004 * np.sin(u * 9), .185 - .13 * u, .012 + .008 * u], 1), .0036, 5, flat=.3)[:2] for s in (1, -1) for u in [np.linspace(0, 1, 16)]]
    return in_hand([("mask", sh([(p, t)] + [(p - [0, 0, .003], t[:, ::-1])]), "velvet", 0), ("gilt", sh(rim_ + mn + st) + [tube(np.array([[0, -.11, 0], [0, .20, .004]]), .0042, 8)[:2], sphere((0, -.112, 0), .0075, 9, 7)], "gold", 1), ("ribbons", rb + tl + put(bow(.024, .010, 0), (0, .186, .014), (0, 0, 1)), "satin", 2)], .005, "rod")


@garment("plumed-tricorne")
def _():
    f = lambda a, p: p + np.stack([0 * a[:, None] * p[..., 0], (.062 * np.abs(np.cos(1.5 * (a + 0))) ** .8)[:, None] * smooth(.120, .180, np.hypot(p[..., 0], p[..., 2])), 0 * a[:, None] * p[..., 0]], -1) - (p * [1, 0, 1]) * (.26 * np.abs(np.cos(1.5 * a)) ** .8)[:, None, None] * smooth(.120, .180, np.hypot(p[..., 0], p[..., 2]))[..., None]
    ms, g0, g, c, ex = brimmed([[.0005, .080], [.070, .076], [.096, .058], [.108, .000]], [[.108, 0], [.150, .000], [.192, .004]], (.05, -.12), "velvet", 0, wave=f, c=HAT_C + [0, -.030, -.004]); e = g[:, -1]; q = g[24, 14]; P = [plume(g0[88, 20] + [0, .012, -.006], .150 - .03 * i, np.pi / 2 + .55 + .28 * i, -.05, .019, .06) for i in range(3)]
    return ms + [H("braid", [tube(e, .0042, 7, closed=True)[:2], tube(g0[:, 21], .0060, 7, closed=True, flat=.4)[:2]], "gold", 1), H("plumes", P, "feather", 2), H("cockade", rosette(g0[90, 19] + (g0[90, 19] - c) * .10, .020, tuple(g0[90, 19] - c), 10), "satin", 2)], ex


@garment("pleated-ruff")
def _():
    n = 260; a = np.linspace(0, PI2, n, endpoint=False); p, nn = collar(1.482, .006, n=90); k = np.linspace(0, 90, n, endpoint=False); q = np.stack([np.interp(k, np.arange(91), np.r_[p[:, j], p[0, j]]) for j in range(3)], 1); o = q - q.mean(0); o[:, 1] = 0; o /= np.linalg.norm(o, axis=1, keepdims=True); L_ = []
    for h, w, ph in ((.004, .058, 0), (.018, .050, np.pi)):
        rows = [q + o * (w * r) + np.outer(h + .0085 * np.sin(a * 26 + ph) * r ** .6 + .012 * r * (o[:, 2] < 0) - .010 * r, [0, 1, 0]) for r in np.linspace(0, 1, 7)]; L_.append((rows, loft(rows)))
    ed = [tube(r[-1], .0016, 4, closed=True)[:2] for r, _l in L_]; bd = tube(q + [0, .010, 0], .0085, 8, closed=True, flat=.5, up=o)[:2]; c = q[0] + o[0] * .010 + [0, .006, 0]; return [finish("ruff", *merge([l for _r, l in L_]), "cotton", 0, w="neck"), finish("edge", *merge(ed), "gold", 1, w="neck"), finish("band", *bd, "satin", 0, w="neck"), finish("jewel", *merge(put([gem((0, 0, .002), .0085, 8, .7)], c, (0, 0, 1))), "gem", 2, w="neck")], NO


@garment("laced-opera-gloves")
def _():
    sh, ms, ex = gloves(.62, 9, "velvet", 0, .0024, ("gold", 1, .0030)); P = []
    for i, t in enumerate(np.linspace(.74, 1.74, 13)):
        for s in (1, -1): p0 = on_arm(t, 40 + s * 16, .0060)[0]; p1 = on_arm(t + .083, 40 - s * 16, .0060)[0]; P.append(tube(np.array([p0, (p0 + p1) / 2 + on_arm(t + .04, 40, .0)[1] * .002, p1]), .0014, 4)[:2]); P.append(sphere(p0, .0026, 6, 5))
    q, d = on_arm(.70, 40, .010); return ms + pair([finish("lacing", *merge(P + put(bow(.024, .011, .034), q, d)), "satin", 2, torso=False, arm=1.3)]), ex


@garment("court-buckle-shoes")
def _():
    L, ms, ex = pump("satin", 0, ("leather", 1), ("leather", 1), th=.36, T=.006, r=(.022, .017), point=.008, vamp=-.020); a = np.linspace(0, PI2, 40, endpoint=False); bk = tube(np.stack([.0185 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .5, .0135 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .5, 0 * a], 1), .0030, 6, closed=True)[:2]; tng = pillow(np.array([[-.020, -.006], [.020, -.006], [.026, .030], [0, .036], [-.026, .030]]), .003, 4); return pair(ms + [piece("tongue", *on_toe(L, [tng], .108, .066), "satin", 0), piece("buckle", *on_toe(L, [bk], .112, .070), "gold", 2), piece("stones", *on_toe(L, [gem((.0185 * np.sign(np.cos(b)) * np.abs(np.cos(b)) ** .5, .0135 * np.sign(np.sin(b)) * np.abs(np.sin(b)) ** .5, .003), .0026, 6, .7) for b in a[::3]], .112, .070), "gem", 2)]), ex


@garment("velvet-secret-pouch")
def _():
    a = np.linspace(0, PI2, 72, endpoint=False); K = [(.0005, -.098), (.026, -.098), (.046, -.080), (.050, -.058), (.036, -.030), (.017, -.016), (.030, .004), (.034, .010)]; rows = dense([[r, y] for r, y in K][::1], 26) if False else np.array(K); sh = [loft([np.stack([r * np.cos(a) * (1 + .07 * np.cos(a * 11) * (r > .01)), y + 0 * a, r * .8 * np.sin(a) * (1 + .07 * np.cos(a * 11) * (r > .01))], 1) for r, y in np.stack([np.interp(np.linspace(0, 7, 34), np.arange(8), rows[:, j]) for j in (0, 1)], 1)])]; cd = [tube(circle(.0185)[:, [0, 2, 1]] * [1, 1, .8] + [0, -.016, 0], .0036, 6, closed=True)[:2]]; ts = [tube(np.array([[s * .008, -.016, .017], [s * .016, -.040, .042], [s * .018, -.066, .043]]), .0018, 5)[:2] for s in (1, -1)] + [tube(np.array([[s * .018, -.066, .043], [s * .018, -.090, .042]]), np.array([.0045, .0075]), 8)[:2] for s in (1, -1)]
    em = put(turn([facet(star2(.016, .45, 8), .003)], 0), (0, -.060, .041), (0, 0, 1)); return slung([("pouch", sh, "velvet", 0), ("cord", cd + ts, "satin", 1), ("star", em, "gold", 2)], .13, .0024, .022, ("satin", 1))


# ================================================================ STARLIGHT ACADEMY
@garment("house-crest-blazer")
def _():
    b, ms, ex = jacket("wool", 0, 1.020, 1.72, (.008, .012), (.074, .056, .022), .0160, .003, fit=.02, y0=1.02, y1=1.46); c, e = lapels(b, "wool", 0, 1.215, .012, .040, .030); big = max(b.loops(), key=lambda l: len(l["p"])); ms += c + [piping("edge", big, .0040, "satin", 1), finish("lapeledge", *tube(e + [0, .0012, .001], .0026, 6)[:2], "satin", 1)] + [piping("cuff", l, .0040, "satin", 1) for l in sleeves_of(b)]
    sh = np.array([[-.017, .018], [.017, .018], [.017, -.002], [.010, -.014], [0, -.021], [-.010, -.014], [-.017, -.002]]); ms += [sewn("crest", put([pillow(sh, .0030, 4)], on_front(.070, 1.262, .021), (.35, 0, 1)), "satin", 1), sewn("creststar", put([facet(star2(.0115), .003)] + shift([tube(np.stack([.0125 * np.cos(k), -.004 + .0125 * np.sin(k), 0 * k], 1), .0012, 4)[:2] for k in [np.linspace(np.pi * 1.1, PI2 * .95, 14)]], (0, 0, .001)), on_front(.070, 1.262, .0255), (.35, 0, 1)), "gold", 2), buttons([.010, .010], [1.165, 1.110], .0078, .021, "gold", 2), sewn("pockets", [boxy((.030, .0055, .003), on_front(s * .075, 1.080, .021), .3) for s in (1, -1)], "satin", 1)]; return ms, ex


@garment("constellation-pleated-skirt")
def _():
    sk = pleats("skirt", "wool", 1.075, .660, .080, 0, 20, .018); on(sk); c = Cloth(sk); L_ = [(np.linspace(0, 360, 200), np.full(200, v)) for v in (.86, .90)]; Z = [(-38, .40), (-26, .52), (-12, .46), (2, .60), (18, .54), (30, .68)]; Z2 = [(150, .42), (164, .56), (180, .48), (196, .62), (212, .52)]
    return [sk, piping("band", hem_ring(sk, 0), .0115, "wool", 0), c.lines("stripes", L_, .0026, "satin", 1), c.lines("constellation", [(np.interp(np.linspace(0, len(z) - 1, 50), np.arange(len(z)), [q[0] for q in z]), np.interp(np.linspace(0, len(z) - 1, 50), np.arange(len(z)), [q[1] for q in z])) for z in (Z, Z2)], .0014, "gold", 2), c.sew("stars", Z + Z2, stars(.0150), "gold", 2)], {"arms": 8, "hide": [torso(.73, 1.045)]}


@garment("sailor-collar-middy")
def _():
    b = body(climb(vee(1.270, .32, .004), .104), 1.055, sleeve_at=.104, off=.0088, loose=True, fit=.04); on(b); p = b.p; n = 60; a0 = .20; A = np.linspace(a0, PI2 - a0, n); R_ = []
    ms = [b.mesh("top", "cotton", 0)] + puff(-.22, .44, .026, "cotton", 0, trim="satin", neck=.104, base=.011); c, e = peter_pan(b, "cotton", 1, .062, 1.31)[:1], None; ms += peter_pan(b, "cotton", 1, .066, 1.300, trim=(.0026, "satin", 2)); ms += [piping("hem", min(b.loops(), key=lambda l: l["p"][:, 1].mean()), .0046, "cotton", 1)]
    kn = on_front(0, 1.262, .016); return ms + [sewn("scarf", put(bow(.042, .024, .075, droop=.5), kn, (0, 0, 1)), "satin", 2), sewn("anchorstar", put([facet(star2(.014), .003)], on_front(.0, 1.115, .012), (0, 0, 1)), "satin", 2)], {"hide": [torso(1.09, 1.27)]}


@garment("capelet-uniform-dress")
def _():
    b = body(climb(scoop(.082, .024, .018), .108), 1.080, arms=1.80, off=.0068); sk = skirt("skirt", "wool", 1.100, .560, .130, folds=9, fold=.026, rows=24, n=160, zone=0, power=.85, clear=.010, legs=.55, sway=.6); on(b, sk); cp, _c = cape(1.225, .055, "wool", 1, 7, ("gold", .0030)); G_ = cp[0].p.reshape(80, 30, 3); for_ = [G_[[i], 24][0] for i in range(4, 80, 9)]; m1 = finish("capestars", *merge(sum([put([facet(star2(.0125), .003)], q + (q * [1, 0, 1]) * .02, q * [1, 0, 1]) for q in for_], [])), "gold", 2, w="chest", sway=.5)
    ms = [b.mesh("bodice", "wool", 0), sk] + cp + [m1, piping("waist", hem_ring(sk, 1), .0100, "leather", 1), Cloth(sk).lines("bands", [(np.linspace(0, 360, 200), np.full(200, v)) for v in (.86, .92)], .0032, "satin", 1)]; q, n = collar(1.488, .0050); return ms + [finish("collar", *tube(q, .0125, 8, closed=True, flat=.28, up=n)[:2], "cotton", 1, w="neck"), sewn("neckbow", put(bow(.036, .018, .065, droop=.4), on_front(0, 1.440, .040), (0, .1, 1)), "gold", 2)] + [piping("cuff", l, .0068, "wool", 1) for l in sleeves_of(b)], {"arms": 12, "hide": [torso(.66, 1.40), sleeve(.05, 1.73)]}


@garment("stargazer-robe")
def _():
    b = Shell(above(1.090), jacket_open(.014, .040, 1.08, 1.45), scoop(.080, .05, .02), arms_to(.50), offset=.0165, relax=20, bridge=50, thick=.004); sk = open_front(skirt("robe", "velvet", 1.115, .060, .200, folds=9, fold=.030, rows=32, n=220, zone=0, power=1.0, clear=.026, legs=.45, sway=.6), 6, 20); on(b, sk); c = Cloth(sk); ms = [b.mesh("bodice", "velvet", 0), sk] + bind("edge", sk, 6, 20, .0060, "satin", 1) + [piping("collar", max(b.loops(), key=lambda l: len(l["p"])), .0070, "satin", 1)] + hanging(.44, 1.70, .066, .120, "velvet", 0, folds=5, fold=.006, sag=.17, power=1.0, hem=(.0055, "satin", 1)); S = [q for q in scatter(46, .12, .97, 8, 1.5) if 26 < q[0] % 360 < 334]
    return ms + [c.sew("stars", S, lambda q, m, i: put([facet(star2((.012, .018, .025)[i % 3]), .003)], q, m, roll=i), "satin", 2), sewn("clasp", put([facet(star2(.022), .006)], on_front(.030, 1.405, .026), (.2, 0, 1)) + put([facet(star2(.022), .006)], on_front(-.030, 1.405, .026), (-.2, 0, 1)) + [tube(np.linspace(on_front(.030, 1.40, .028), on_front(-.030, 1.40, .028), 14) + np.outer(np.sin(np.linspace(0, np.pi, 14)), [0, -.022, .010]), .0022, 5)[:2]], "gold", 2)], {"arms": 16, "hide": [sleeve(.05, .46), {"y": [.12, 1.40], "arm": [-9, .05], "back": 2}]}


@garment("spellbook")
def _():
    a = np.linspace(-1, 1, 25); T = lambda P: [(p @ np.array([[1, 0, 0], [0, .94, -.34], [0, .34, .94]]) + [0, .035, .030], t) for p, t in P]; pg = lambda s: loft([np.stack([s * (.004 + .070 * u) + 0 * a, .052 * a, .006 + .016 * np.sin(u * np.pi * .9) ** .8 * (1 - .15 * u) + 0 * a], 1) for u in np.linspace(0, 1, 14)] + [np.stack([s * .074 + 0 * a, .052 * a, -.002 + 0 * a], 1), np.stack([0 * a, .052 * a, -.002 + 0 * a], 1)], False); pp = [pg(s) for s in (1, -1)]; pp = [(p, t if (normals(p, t)[:200, 2].mean() > 0) else t[:, ::-1]) for p, t in pp]; cv = [boxy((.080, .058, .003), (0, 0, -.005), .15)]; ln = [tube(np.stack([s * np.linspace(.014, .062, 10), .034 - .012 * j + 0 * np.linspace(0, 1, 10), .0072 + .016 * np.sin((np.linspace(.014, .062, 10) - .004) / .070 * np.pi * .9) ** .8 * (1 - .15 * np.linspace(.14, .83, 10))], 1), .0009, 4)[:2] for s in (1, -1) for j in range(6) if not (s < 0 and j < 3)]
    fl = [facet(star2(.014 - .003 * i), .004) for i in range(3)]; st = shift([fl[0]], (.0, .010, .060)) + shift([fl[1]], (.030, .032, .078)) + shift([fl[2]], (-.026, .040, .072)); co = [sphere((x, y, -.002), .0068, 8, 6, (1, 1, .6)) for x in (-.078, .078) for y in (-.056, .056)]; return in_hand([("cover", T(cv), "leather", 0), ("pages", T(pp), "cotton", 1), ("ink", T(ln), "leather", 0), ("stars", T(st + co + put([facet(star2(.013), .003)], (-.040, .026, .027), (0, 0, 1))), "glow", 2)], .012, "cup")


@garment("first-year-hat")
def _():
    def bend(a, p): q = p.copy(); h = smooth(.06, .22, p[..., 1]); q[..., 0] -= .030 * h ** 1.6; q[..., 2] -= .020 * h; q[..., 0] += .004 * np.sin(p[..., 1] * 60) * smooth(0, .05, p[..., 1]); return q
    M = hat_axes((.10, -.10)); C2 = HAT_C + [.0, -.030, -.004]; k = dense([[.0008, .225], [.026, .165], [.062, .095], [.092, .040], [.108, .004]], 28); cr, t, g0 = spun(C2, M, k[:, 0], k[:, 1], f=bend); b_ = dense([[.108, .004], [.138, -.002], [.170, .004]], 14); br, t2, g = spun(C2, M, b_[:, 0], b_[:, 1], n=120); tp = g0[:, 0].mean(0); q = g0[2, 21]
    return [H("felt", [(cr, t), (br, t2)], "velvet", 0), H("ribbon", [tube(g0[:, j], .0070, 7, closed=True, flat=.4, up=g0[:, j] - C2)[:2] for j in (24, 26)], "satin", 1), H("stars", put([facet(star2(.022), .006)], q + (q - C2) * .06, (0, 0, 1)) + put([facet(star2(.017), .005)], tp + [0, .010, .002], (0, 0, 1)) + sum([put([facet(star2(.008), .003)], g0[i, j] + (g0[i, j] - C2) * [.05, 0, .05], (g0[i, j] - C2) * [1, 0, 1]) for i, j in ((86, 14), (12, 11), (30, 17), (66, 16), (48, 12))], []), "satin", 2)], {"hide": [], "hat": 1.714}


@garment("house-tie")
def _():
    on(); q, n = collar(1.478, .0062); y = np.linspace(q[0, 1] - .012, 1.200, 40); w = .0085 + .0125 * smooth(1.44, 1.24, y); w = np.where(y < 1.222, w * (y - 1.200) / .022, w); c = np.array([on_front(0, v, .013) for v in y]); bad = ~np.isfinite(c).all(1); c[bad] = c[np.argmin(bad)]; k_ = np.linspace(0, 1, 9)[:, None]; c[:9] = (q[0] + [0, -.012, .005]) * (1 - k_) + c[9] * k_; c[:, 1] = y; c = gaussian_filter1d(c, 1.5, axis=0, mode="nearest"); c[:, 1] = y; s = np.linspace(-1, 1, 9); rows = [np.stack([w[i] * s, 0 * s + y[i], c[i, 2] + .0035 * (1 - s ** 2)], 1) for i in range(40)]; f = loft(rows, False); f = (f[0], f[1] if normals(*f)[:, 2].mean() > 0 else f[1][:, ::-1]); St = []
    for y0 in np.arange(1.245, 1.43, .032):
        P = [];
        for u in np.linspace(-.96, .96, 9): yy = y0 + u * .012; i = np.interp(-yy, -y, np.arange(40)); wi = np.interp(-yy, -y, w); P.append([u * wi, yy, np.interp(-yy, -y, c[:, 2]) + .0040 * (1 - u * u) + .0008])
        St.append(tube(np.array(P), .0032, 5, flat=.4, up=np.tile([0, 0, 1.0], (9, 1)))[:2])
    kn = sphere(q[0] + [0, -.007, .006], .0115, 12, 9, (1.05, 1.05, .6)); return [finish("tie", *f, "satin", 0), sewn("stripes", St, "satin", 1), finish("knot", *merge([kn, tube(q, .0052, 7, closed=True, flat=.5, up=n)[:2]]), "satin", 0, w="neck"), sewn("pin", put([facet(star2(.0085), .003)], [0, 1.330, float(np.interp(-1.330, -y, c[:, 2])) + .006], (0, 0, 1)), "gold", 2)], NO


@garment("star-knee-socks")
def _():
    sh, ms, ex = socks(.455, "knit", 0, ("knit", 1, .0045), [(.425, .435)]); S = sum([put([pillow(star2(.0145), .0020, 3)], *on_shin(y, a, .0058)) for y, a in ((.375, .2), (.375, 1.6), (.375, -1.3), (.300, .9), (.300, -.5), (.300, -2.0), (.300, 2.4), (.225, .2), (.225, 1.6), (.225, -1.3), (.150, .9), (.150, -.5))], []); m = merge(S); return ms + pair([piece("stars", *m, "satin", 2, w=skin_near(m[0]))]), ex


@garment("star-buckle-shoes")
def _():
    L, ms, ex = flat("vinyl", 0, .000, .000, ("leather", 1)); T = .020; ms[1] = piece("sole", *L.sole(lambda u: T, wide=.003, ytop=.004), "leather", 1); r = over_foot(L, .084, .0050) ; return pair(ms + [r if hasattr(r, "p") else piece("strap", *r, "vinyl", 0), piece("star", *on_toe(L, [facet(star2(.017), .005)], .088, .072), "gold", 2)]), {"heel": 0, "lift": T, "hide": []}


@garment("scholars-satchel")
def _():
    bd = [boxy((.070, .050, .020), (0, -.060, 0), .22)]; fl = [boxy((.072, .030, .005), (0, -.036, .021), .25)]; st = [boxy((.0065, .042, .0030), (s * .034, -.052, .027), .3) for s in (1, -1)]; bk = [tube(np.array([[-.0095, -.008, 0], [.0095, -.008, 0], [.0095, .008, 0], [-.0095, .008, 0]]) + [s * .034, -.076, .031], .0018, 5, closed=True)[:2] for s in (1, -1)]; hd = [tube(np.stack([.022 * np.cos(k), .014 * np.sin(k) - .010, 0 * k], 1), .0040, 7)[:2] for k in [np.linspace(0, np.pi, 20)]]; rl = [tube(np.array([[-.060, -.004, -.006], [.060, -.002, -.006]]), .0085, 10)[:2]]; return slung([("body", bd, "leather", 0), ("flap", fl + st + hd, "leather", 1), ("buckles", bk + put([facet(star2(.013), .004)], (0, -.045, .027), (0, 0, 1)), "gold", 2)], .15, .0040, .060, ("leather", 1))


@garment("messenger-owl-pin")
def _():
    q = on_front(.066, 1.345, .012); z = (.3, 0, 1); B = [sphere((0, 0, .003), .0125, 14, 10, (.95, 1.25, .5)), sphere((0, .014, .004), .0105, 12, 9, (1.1, .85, .55))] + [pillow(np.array([[s * .004, .020], [s * .012, .020], [s * .011, .030]]), .002, 3) for s in (1, -1)]; W_ = [sphere((s * .012, -.002, .004), .0085, 10, 8, (.5, 1.35, .5)) for s in (1, -1)]; E_ = [facet(circle(.0045, 10)[:, :2] + [s * .0048, .0155], .003) for s in (1, -1)]; ch = [tube(np.stack([.018 * np.sin(k * np.pi / 2) * 0 + .034 * k, -.004 - .018 * np.sin(k * np.pi), 0 * k], 1), .0010, 4)[:2] for k in [np.linspace(0, 1, 20)]] + shift([facet(star2(.009), .003)], (.036, -.003, .002)); return [sewn("owl", put(B, q, z), "silver", 0), sewn("wings", put(W_ + ch, q, z), "gold", 1), sewn("eyes", put(shift(E_, (0, 0, .008)), q, z), "gem", 2)], NO


# ================================================================ FAIRYTALE WEDDING
@garment("cathedral-gown")
def _():
    b = body(climb(sweetheart(1.300, .024, -.03), .100, 1.42), 1.070, arms=0, sleeve_at=.100, off=.0064, dip=.05); sk = skirt("skirt", "satin", 1.095, .016, .360, folds=9, fold=.046, rows=36, n=180, zone=0, power=.70, legs=.3, clear=.010, sway=.55); reshape(sk, lambda a, y: (y, 1 + .42 * smooth(.55, 0, y) * (np.cos(a) < 0) * np.cos(a) ** 2)); ov = skirt("over", "tulle", 1.100, .016, .372, folds=9, fold=.046, rows=30, n=180, zone=1, power=.70, legs=.3, clear=.020, sway=.65, extras={"sheer": .65}); reshape(ov, lambda a, y: (y, 1 + .42 * smooth(.55, 0, y) * (np.cos(a) < 0) * np.cos(a) ** 2)); on(b, sk); c = Cloth(ov); lc = Shell(lambda x, y, z, a: a - .02, lambda x, y, z, a: 1.86 - a, lambda x, y, z, a: a + 9, offset=.0032, relax=5, thick=0)
    ms = [b.mesh("bodice", "lace", 1), Shell(above(1.07), sweetheart(1.296, .024, .01), no_arms(.02), offset=.0044, relax=8).mesh("under", "satin", 0), sk, ov, lc.mesh("sleeves", "lace", 1)] + [piping("wrist", l, .0026, "satin", 1) for l in lc.loops() if l["arm"].mean() > 1.2] + [ruffle("hemlace", hem_ring(ov), .040, kind="lace", zone=1, flare=.3, amp=.004), piping("waist", hem_ring(sk, 1), .0070, "satin", 0), beads("waistpearls", hem_ring(sk, 1), .0042, .0125, "pearl", 2, out=.008)] + embroidered(c, .80, .045, 10, .0020, "satin", 1, "satin", 1, "satin", 1, .021)
    return ms + [c.sew("lilies", scatter(20, .20, .62, 6, 1.4), petals(.016, 6), "satin", 1), buttons([0] * 6, [1.275 - .030 * i for i in range(6)], .0045, .012, "pearl", 2)], {"arms": 26, "hide": [torso(.10, 1.25)]}


@garment("tea-length-bridal")
def _():
    b = body(climb(scoop(.108, .016, .014), .112), 1.080, off=.0066, sleeve_at=.112); sk = skirt("skirt", "satin", 1.100, .420, .250, folds=11, fold=.036, rows=24, n=168, zone=0, power=.62, legs=.35, clear=.013, sway=.7); n1 = skirt("net", "tulle", 1.09, .390, .245, folds=19, fold=.022, rows=14, n=150, zone=1, power=.62, legs=.35, clear=.007, sway=.9); on(b, sk); c = Cloth(sk); q, n = ring_points(lambda a: 1.090, 120, off=.0165); ms = [b.mesh("bodice", "satin", 0), n1, sk, ruffle("nethem", hem_ring(n1), .018, zone=1), finish("sash", *tube(q, .0165, 10, closed=True, flat=.22, up=n)[:2], "satin", 2), beads("neckpearls", neckline(b), .0040, .0115, "pearl", 1, out=.003)] + [piping("arm", l, .0024, "satin", 0) for l in b.loops()[:0]]
    sc = c.lines("scallops", [(np.linspace(0, 360, 400), .93 - .045 * np.abs(np.sin(np.radians(np.linspace(0, 360, 400)) * 9)))], .0030, "satin", 1); return ms + [sc, c.sew("scallopflowers", [(k * 20, .93) for k in range(18)], petals(.017), "satin", 1), c.sew("scalloppearls", [(k * 20, .93) for k in range(18)], lambda q, m, i: [sphere(q + m * .006, .0050, 8, 6)], "pearl", 1), sewn("backbow", put(bow(.085, .042, .30, droop=.2), [0, 1.090, -on_front(0, 1.09)[2] - .060], (0, .1, -1)), "satin", 2)], {"arms": 20, "hide": [torso(.50, 1.36)]}


@garment("meadow-lace-gown")
def _():
    b = body(climb(vee(1.235, .36, .004, 1.30), .100), 1.115, sleeve_at=.100, off=.0068); sk = skirt("skirt", "cotton", 1.140, .016, .170, folds=11, fold=.032, rows=36, n=170, zone=0, power=1.3, legs=.5, clear=.0090, sway=.8); on(b, sk); c = Cloth(sk); ms = [b.mesh("bodice", "lace", 1), Shell(above(1.115), vee(1.225, .36, .004), no_arms(.03), offset=.0046, relax=8).mesh("lining", "cotton", 0), sk, ruffle("hem", hem_ring(sk), .050, kind="lace", zone=1, flare=.35, amp=.008, freq=.5), piping("waist", hem_ring(sk, 1), .0060, "satin", 2)] + hanging(-.02, 1.20, .050, .118, "lace", 1, folds=9, fold=.008, sag=.10, power=1.1, sway=.7)
    for v in (.34, .62): ms.append(c.lines("insert", [(np.linspace(0, 360, 260), v + .012 * np.sin(np.radians(np.linspace(0, 360, 260)) * 24)), (np.linspace(0, 360, 260), v - .012 * np.sin(np.radians(np.linspace(0, 360, 260)) * 24))], .0022, "cotton", 1))
    return ms + [c.sew("daisies", scatter(26, .68, .95, 4, 1.3), petals(.016, 8), "satin", 1), sewn("tie", put(bow(.030, .012, .26, droop=.5), on_front(0, 1.128, .016), (0, 0, 1)), "satin", 2)], {"arms": 14, "hide": [torso(.12, 1.21)]}


@garment("cathedral-veil")
def _():
    p, up, _b = band(.030, .004, .6, lo=.10); n, r = 61, 34; U = np.linspace(-1, 1, n); k = np.linspace(0, 1, r); from hair import scalp; P = np.zeros((n, r, 3)); S = np.zeros((n, r))
    for i, u in enumerate(U):
        a = np.pi + u * 1.35; o = np.array([np.sin(a), 0, np.cos(a)]); q0 = scalp(np.array([a]), np.array([1.02 - .10 * abs(u)]), .040)[0]; side_ = scalp(np.array([a]), np.array([.10]), .060)[0]
        for j, t in enumerate(k):
            y = q0[1] + (.06 - q0[1]) * t; rad = np.interp(y, [.06, .60, 1.10, 1.40, 1.52, 1.62], [.40, .30, .235, .200, .175, .140]); base = np.array([0, 0, -.005]) + o * [rad, 0, rad * .92]; h = smooth(1.62, 1.72, y); q = base * [1, 0, 1] * (1 - h) + (q0 * (1 - smooth(1.72, 1.50, y)) + side_ * smooth(1.72, 1.50, y)) * [1, 0, 1] * h; w_ = np.cos(u * 26) * .016 * smooth(1.62, .6, y); P[i, j] = [q[0] + o[0] * w_, y, q[2] + o[2] * w_]; S[i, j] = 1.1 * t ** 1.4
    P = gaussian_filter1d(P, 1.3, axis=1, mode="nearest"); q = P.reshape(-1, 3); T = grid_tris(n, r); T = T[:, ::-1] if (normals(q, T) * (q * [1, 0, 1])).sum() < 0 else T; hb = smooth(1.40, 1.55, q[:, 1]); w = bone_mix(len(q), head=hb, chest=1 - hb); v = finish("veil", q, T, "tulle", 0, w=w, sway=S.reshape(-1), extras={"sheer": .45}, torso=False); e = np.concatenate([np.arange(r) + 0, np.arange(n) * r + r - 1, np.arange(r)[::-1] + (n - 1) * r]); ed = tube(q[e], .0052, 5, flat=.4)[:2]; kk = np.repeat(e, 5); edge = finish("veiledge", *ed, "lace", 1, w=w[kk], sway=S.reshape(-1)[kk], torso=False)
    fl = [];
    for i in range(8, 53, 4): fl += put(bloom(.0125, 5, .35), p[i] + up[i] * .005, up[i] + [0, 0, .5])
    return [v, edge, H("flowers", fl, "satin", 1), H("pearls", [sphere(p[i] + up[i] * .009 + [0, 0, .004], .0042, 8, 6) for i in range(8, 53, 4)] + [tube(p, .0030, 6)[:2]], "pearl", 2)], NO


@garment("orange-blossom-tiara")
def _():
    P, a, p, top, out, ax = crown_of(lambda a: .010 + .026 * np.exp(-(a / .5) ** 2), arc=1.35, kind="gold", wire=.0022); rng = np.random.default_rng(3); F, B_, L_ = [], [], []
    for i in range(3, 94, 6): h = rng.uniform(.25, 1); q = p[i] * (1 - h) + top[i] * h + out[i] * .004; F += put(bloom(.0135 + .004 * np.exp(-(a[i] / .5) ** 2), 5, .35, .5), q, out[i], roll=i); B_.append(sphere(q + out[i] * .005, .0036, 8, 6)); L_ += put(turn([leaf(.022)], i * 2.1), p[i] + out[i] * .002, out[i])
    for i in range(6, 92, 6): B_ += [sphere(top[i] + out[i] * .002 + ax * .004, .0040, 8, 6)]
    return [H("wire", P + L_, "gold", 0), H("blossom", F, "satin", 1), H("pearls", B_, "pearl", 2)], NO


@garment("cascade-bouquet")
def _():
    rng = np.random.default_rng(8); R1, R2, L_ = [], [], []
    for i in range(30):
        u = i / 29; h = .050 - .30 * u ** 1.25; w = .062 * (1 - u) ** .8 + .010; an = i * 2.4; x = np.cos(an) * w * rng.uniform(.3, 1); q = np.array([x, h, .030 + .040 * np.sqrt(max(1 - (x / .075) ** 2, 0)) * (1 - .3 * u) + .02 * u]); z = (x * 9, .5 - u * .4, 1); r = .024 * (1 - .45 * u) * rng.uniform(.85, 1.1); (R1 if i % 3 else R2).extend(rosette(q, r, z, 9, i)); L_ += put(turn([leaf(.034 * (1 - .3 * u))], an), q - [0, 0, .010], z)
    for s in range(5): k = np.linspace(0, 1, 18); c = np.stack([(s - 2) * (.012 + .012 * k) + .006 * np.sin(k * 8 + s), -.05 - (.24 + .03 * (s % 3)) * k, .050 + .01 * np.sin(k * 3)], 1); L_.append(tube(c, .0014, 4)[:2]); L_ += sum([put(turn([leaf(.017)], j * 2.6), c[j], (0, 0, 1)) for j in range(4, 18, 3)], [])
    hd = [tube(np.array([[0, -.055, 0], [0, .020, .010]]), .011, 12)[:2]] + put(bow(.040, .018, .13, droop=.4), (0, -.030, .016), (0, 0, 1)); return in_hand([("roses", R1, "satin", 0), ("buds", R2 + hd, "satin", 1), ("leaves", L_, "satin", 2)], .010, "rod")


@garment("lace-bolero")
def _():
    b = Shell(above(1.255), jacket_open(.030, .080, 1.25, 1.44), scoop(.084, .05, .022), arms_to(1.10), offset=.0125, relax=16, bridge=50, thick=.002); on(b); big = max(b.loops(), key=lambda l: len(l["p"])); return [b.mesh("bolero", "lace", 0), ruffle("edge", big, .020, kind="lace", zone=0, flare=.6, amp=.004), beads("pearls", big, .0032, .0105, "pearl", 1, out=.003)] + [ruffle("cuff", l, .030, kind="lace", zone=0, flare=.7, amp=.005, down=(.5, -.8, 0)) for l in sleeves_of(b)] + [piping("ribbon", big, .0026, "satin", 2)], {"hide": []}


@garment("pearl-bridal-sash")
def _():
    p, n = waist_ring(1.095, .0125, 0, 180); c = p[0] + n[0] * .010; P = [p[i] + n[i] * .006 + [0, d, 0] for d in (-.010, .010) for i in range(0, 180, 3)]; F = put(bloom(.026, 6, .3, .5), c, n[0]) + put(bloom(.019, 5, .3, .5), p[8] + n[8] * .009, n[8]) + put(bloom(.019, 5, .3, .5), p[-8] + n[-8] * .009, n[-8]); return [W("ribbon", [tube(p, .0165, 10, closed=True, flat=.2, up=n)[:2]] + F, "satin", 0), W("pearls", [sphere(q, .0036, 8, 6) for q in P] + [sphere(c + n[0] * .010, .0070, 10, 8), sphere(p[8] + n[8] * .016, .005, 9, 7), sphere(p[-8] + n[-8] * .016, .005, 9, 7)], "pearl", 1)], NO


@garment("satin-bridal-shoes")
def _():
    L, ms, ex = pump("satin", 0, ("leather", 0), ("satin", 0), th=.38, T=.005, r=(.017, .009), point=.012); f = on_toe(L, bloom(.019, 6, .3, .5), .136, .050); return pair(ms + [piece("flower", *f, "satin", 0), piece("pearl", *on_toe(L, [sphere((0, 0, .008), .0062, 10, 8)] + [sphere((.021 * np.cos(a), .021 * np.sin(a), .001), .0026, 7, 5) for a in np.arange(10) * PI2 / 10], .136, .050), "pearl", 1)]), ex


@garment("something-blue-garter")
def _():
    sh = Shell(below(.695), above(.655), legs_only, side(1), offset=.0042, relax=3, thick=.002); L_ = sorted(sh.loops(), key=lambda l: l["p"][:, 1].mean()); q, d = on_shin(.672, .35, .012); q = L_[0]["p"][np.argmax(L_[0]["p"][:, 2])] + [0, .020, .008]; m = merge(put(bow(.026, .012, .035), q, (0, 0, 1)) + put([sphere((0, 0, .006), .0045, 8, 6)], q, (0, 0, 1))); return [sh.mesh("band", "satin", 0), ruffle("lo", L_[0], .018, kind="lace", zone=1, flare=.4, amp=.004), ruffle("hi", L_[-1], .014, down=(0, 1, 0), kind="lace", zone=1, flare=.4, amp=.004), piece("bow", *m, "satin", 0, w=skin_near(m[0]))], NO


@garment("lovebird-pearl-drops")
def _():
    bd = lambda s: [sphere((s * .0068, -.022, 0), .0062, 10, 8, (.85, 1.25, .8)), sphere((s * .0045, -.0135, .001), .0045, 9, 7), pillow(np.array([[s * .008, -.027], [s * .013, -.040], [s * .005, -.031]]), .0016, 3)]; return ear([("birds", bd(1) + bd(-1), "pearl", 0), ("ring", [tube(circle(.0165) + [0, -.022, -.001], .0013, 5, closed=True)[:2], tube(np.array([[0, 0, 0], [0, -.0055, 0]]), .0010, 4)[:2], tube(np.array([[-.013, -.030, 0], [.013, -.030, 0]]), .0014, 5)[:2]] + shift([facet(heart2(.0050), .003)], (0, .001, .002)), "gold", 1), ("drop", [sphere((0, -.045, 0), .0055, 10, 8, (1, 1.2, 1))], "pearl", 0)])


# ================================================================ SECRET GARDEN
@garment("wisteria-gown")
def _():
    b = body(climb(vee(1.268, .40, .010, 1.34), .098), 1.090, sleeve_at=.098, off=.0062); sk = skirt("skirt", "satin", 1.110, .016, .235, folds=11, fold=.036, rows=36, n=170, zone=0, power=1.05, legs=.42, clear=.009, sway=.8); on(b, sk); c = Cloth(sk); rng = np.random.default_rng(6); P1, P2, LV = [], [], []
    for d in range(0, 360, 20):
        L_ = rng.uniform(.30, .62); m = int(L_ / .034)
        for j in range(m):
            w = 5.5 * (1 - j / m) ** .7; v = .05 + .034 * j; P1.append((d + w * rng.uniform(-.5, 1), v)); P2.append((d - w * rng.uniform(-.3, 1), v + .016))
        LV += [(d + 6, .035), (d - 6, .045)]
    bl = lambda q, m, i: [sphere(q + m * .003, .0105 - .00004 * (i % 60), 8, 6, (1, .85, .8))]; ms = [b.mesh("bodice", "satin", 0), sk, c.sew("wisteria", P1, petals(.0155, 4), "satin", 1), c.sew("wisteria2", P2, petals(.0130, 4), "velvet", 1), c.sew("leaves", LV, leaves(.040), "satin", 2), piping("waist", hem_ring(sk, 1), .0070, "satin", 2)] + edges(b, .0026, "satin", 2); T = []
    for s in (1, -1): T += [q for x, y in ((.092, 1.44), (.083, 1.40), (.072, 1.36), (.060, 1.325)) for q in put(bloom(.015, 5, .3), on_front(s * x, y, .010), (s * .4, .1, 1))]
    return ms + [sewn("strapflowers", T, "satin", 1)] + hanging(-.02, .34, .046, .072, "tulle", 1, folds=7, fold=.006, sag=.05, sway=.6), {"arms": 18, "hide": [torso(.12, 1.25)]}


@garment("pressed-botanical-dress")
def _():
    b = body(climb(scoop(.086, .030, .020), .104), 1.095, arms=.42, off=.0072, bridge=50); sk = skirt("skirt", "cotton", 1.115, .390, .150, folds=7, fold=.026, rows=26, n=168, zone=0, power=.9, legs=.5, clear=.0100, sway=.7); on(b, sk); c = Cloth(sk); ST, LF, FL, FE = [], [], [], []
    for k in range(12):
        d0 = k * 30; hgt = (.62, .46, .54)[k % 3]; u = np.linspace(0, 1, 26); d = d0 + 5 * np.sin(u * 3 + k); v = .985 - hgt * u; ST.append((d, v)); FL.append((d[-1], v[-1])); LF += [(d[j] + (4.0 if j % 2 else -4.0), v[j]) for j in range(4, 22, 4)]
    fern = lambda q, m, i: put(turn([leaf(.036, .30)], (-.9 if i % 2 else .9)), q, m); head_ = lambda q, m, i: put(bloom((.030, .024, .027)[i % 3], (6, 5, 9)[i % 3], .12, .5), q, m); ms = [b.mesh("bodice", "cotton", 0), sk, c.lines("stems", ST, .0019, "satin", 1), c.sew("leaves", LF, fern, "satin", 1), c.sew("flowers", FL, head_, "satin", 2), c.sew("eyes", FL, lambda q, m, i: [sphere(q + m * .005, .0060, 8, 6)], "gold", 1)] + peter_pan(b, "cotton", 1, .032, 1.405)[:9]
    return ms + [piping("sleeve", l, .0040, "satin", 1) for l in sleeves_of(b)] + belt(1.100, .0085, "leather", 1, .0150, True) + [buttons([0] * 5, [1.375 - .050 * i for i in range(5)], .0056, .012, "leather", 1)], {"arms": 14, "hide": [torso(.48, 1.36), sleeve(.05, .34)]}


@garment("moss-velvet-cape")
def _():
    ms, _c = cape(.30, .16, "velvet", 0, 17, ("satin", .0052)); G_ = ms[0].p.reshape(80, 30, 3); rng = np.random.default_rng(2); L_, F, sw = [], [], []
    e = np.array([G_[i, 28] for i in range(80)]); o = e * [1, 0, 1]; o /= np.linalg.norm(o, axis=1, keepdims=True); vn = e + o * .006 + np.outer(.016 * np.sin(np.arange(80) * .55), [0, 1, 0]) + [0, .035, 0]
    for i in range(1, 80, 2): L_ += put(turn([leaf(.034)], (-1) ** i * .9 + 1.2), vn[i], o[i])
    for i in range(3, 80, 6): F += put(bloom(.019, 5, .25), vn[i] + o[i] * .005, o[i])
    ck = [G_[i, 2] for i in range(0, 80, 4)]; col = sum([put(turn([leaf(.046, .4)], rng.uniform(-.6, .6) + np.pi), q + (q * [1, 0, 1]) * .10 + [0, .006, 0], q * [1, 0, 1] + [0, .08, 0]) for q in ck], []); cl = G_[[0, -1], 1]
    return ms + [finish("vine", *merge(L_ + [tube(vn, .0024, 5)[:2]]), "satin", 1, w="chest", sway=.95), finish("collarleaves", *merge(col), "satin", 1, w="chest"), finish("blooms", *merge(F), "satin", 2, w="chest", sway=.95), finish("clasp", *merge(sum([put(bloom(.018, 5, .3), q + [0, -.004, .010], (0, 0, 1)) for q in cl], []) + [tube(np.linspace(cl[0], cl[1], 12) + np.outer(np.sin(np.linspace(0, np.pi, 12)), [0, -.018, .040]), .0026, 6)[:2]]), "gold", 2, w="chest")], {"hide": [{"y": [.335, 1.02], "arm": [-9, .05], "back": 2}]}


@garment("thorn-and-rose-corset")
def _():
    b = body(sweetheart(1.312, .036, .06), 1.030, dip=.05, off=.0064); on(b); ms = [b.mesh("corset", "brocade", 0)] + [piping("edge", l, .0030, "satin", 1) for l in b.loops()]; V_, T, R_, L_ = [], [], [], []
    for s in (1, -1):
        u = np.linspace(0, 1, 60); x = s * (.018 + .070 * u + .018 * np.sin(u * 9)); y = 1.055 + .235 * u; q = np.array([on_front(a, b_, .0095) for a, b_ in zip(x, y)]); ok = np.isfinite(q).all(1); q = q[ok]; V_.append(tube(q, .0026, 6)[:2])
        for j in range(4, len(q), 5): T.append(tube(np.array([q[j], q[j] + [s * (-1) ** j * .008, .005, .004]]), np.array([.0022, .0003]), 5)[:2]); L_ += put(turn([leaf(.022)], j * 1.3), q[j], (q[j, 0] * 6, 0, 1)) if j % 2 else []
        for j, r in ((len(q) - 4, .022), (len(q) // 2, .016), (8, .013)): R_ += rosette(q[j] + [0, 0, .005], r, (q[j, 0] * 6, .1, 1), 10, j)
    return ms + [sewn("briar", V_ + T + L_, "satin", 1), sewn("roses", R_, "velvet", 2)], {"hide": [torso(1.06, 1.27)]}


@garment("trellis-skirt")
def _():
    sk = skirt("skirt", "cotton", 1.080, .470, .180, folds=1, fold=0, rows=26, n=180, zone=0, power=.72, legs=.45, clear=.010, sway=.55); on(sk); c = Cloth(sk); L_ = [(np.linspace(k * 24, k * 24 + s * 72, 60), np.linspace(.10, .92, 60)) for k in range(15) for s in (1, -1)]; X = [(k * 12 + 0, .10 + .82 * j / 6) for j in range(7) for k in range(30) if (k + j) % 2 == 0]; rng = np.random.default_rng(3); pick = [X[i] for i in rng.permutation(len(X))[:46]]
    return [sk, c.lines("trellis", L_, .0026, "satin", 1), c.sew("roses", pick, roset(.0155, 8), "satin", 2), c.sew("leaves", [(d + 2.5, v + .02) for d, v in pick], leaves(.024), "satin", 1), piping("waist", hem_ring(sk, 0), .0110, "cotton", 0), piping("hem", hem_ring(sk), .0050, "satin", 1), sewn("sash", put(bow(.034, .015, .10), on_front(.05, 1.075, .022), (.2, 0, 1)), "satin", 2)], {"arms": 18, "hide": [torso(.56, 1.05)]}


@garment("head-gardeners-hat")
def _():
    wv = lambda a, p: p + np.stack([0 * p[..., 0], (-.018 * np.abs(np.sin(a)) + .007 * np.sin(a * 5))[:, None] * smooth(.120, .200, np.hypot(p[..., 0], p[..., 2])), 0 * p[..., 0]], -1); ms, g0, g, c, ex = brimmed([[.0005, .086], [.066, .080], [.094, .056], [.108, .000]], [[.108, 0], [.160, -.010], [.214, -.026]], (.05, -.12), "knit", 0, wave=wv, c=HAT_C + [0, -.032, -.004]); F, L_ = [], []; ms += [hatband(g0, c, (20, 22), "satin", 1)]
    for i, (k, r) in enumerate(((6, .024), (14, .030), (23, .022), (30, .016), (92, .016), (38, .012))): q = g0[k, 21]; z = (q - c) * [1, 0, 1] / np.linalg.norm((q - c) * [1, 0, 1]); F += put(bloom(r, 6, .25, .5), q + z * .014 + [0, .004 * (i % 2), 0], z + [0, .3, 0]); L_ += put(turn([leaf(r * 1.5)], 1.4 + i) + turn([leaf(r * 1.5)], -1.4 + i), q + z * .008, z + [0, .3, 0]); F += put([sphere((0, 0, .004), r * .22, 8, 6)], q + z * .016, z)
    return ms + [H("leaves", L_, "satin", 1), H("flowers", F, "satin", 2), H("rows", [tube(g[:, j] + [0, .0012, 0], .0014, 5, closed=True)[:2] for j in (6, 11, 15)], "knit", 0)], ex


@garment("copper-watering-can")
def _():
    a = np.linspace(0, PI2, 40, endpoint=False); cn = [loft([np.stack([r * np.cos(a), y + 0 * a, r * np.sin(a)], 1) for r, y in ((.0005, -.100), (.040, -.100), (.044, -.094), (.037, -.030), (.035, -.022), (.031, -.022), (.030, -.040))])]; sp = [tube(np.array([[.036, -.078, 0], [.062, -.060, 0], [.088, -.022, 0], [.102, -.004, 0]]), np.array([.0095, .0075, .0058, .0052]), 10)[:2], tube(np.array([[.100, -.006, 0], [.114, .010, 0]]), np.array([.0060, .0175]), 14)[:2]]; k = np.linspace(-.35, np.pi * .92, 26); hd = [tube(np.stack([-.012 - .036 * np.cos(k) * 1.0, -.030 + .036 * np.sin(k), 0 * k], 1), .0040, 8)[:2]]; bn = [tube(np.stack([r * np.cos(a), y + 0 * a, r * np.sin(a)], 1), .0022, 5, closed=True)[:2] for r, y in ((.0422, -.082), (.0385, -.042))]; fl = put(bloom(.018, 6, .2, .5), (0, -.062, .042), (0, .1, 1)); lf = put(turn([leaf(.024)], 1.2) + turn([leaf(.024)], -2.0), (0, -.062, .040), (0, .1, 1)); dr = [sphere((.122 + .008 * i, -.012 - .020 * i, (-1) ** i * .005), .0030, 7, 5, (1, 1.4, 1)) for i in range(4)]
    return in_hand([("can", shift(cn + sp, (.010, -.006, 0)), "gold", 0), ("bands", shift(hd + bn + lf, (.010, -.006, 0)), "satin", 1), ("bloom", shift(fl + dr, (.010, -.006, 0)), "satin", 2)], .008, "hook")


@garment("garden-gate-key")
def _():
    ms, c = pendant(.105, step=.0062); a = np.linspace(0, PI2, 30, endpoint=False); K = [tube(circle(.0068) + [x, y, 0], .0021, 6, closed=True)[:2] for x, y in ((-.0078, -.012), (.0078, -.012), (0, .001))] + [tube(np.array([[0, -.018, 0], [0, -.066, 0]]), .0030, 8)[:2], boxy((.0070, .0028, .0018), (.0070, -.058, 0), .3, 10, 8), boxy((.0055, .0028, .0018), (.0060, -.065, 0), .3, 10, 8), sphere((0, -.019, 0), .0048, 9, 7, (1.3, .8, 1))]; iv = [tube(np.stack([.0042 * np.cos(k * 14), -.020 - .040 * k, .0042 * np.sin(k * 14)], 1), .0012, 5)[:2] for k in [np.linspace(0, 1, 40)]] + sum([put(turn([leaf(.0135)], j * 2.2), (.004 * np.cos(j * 2), -.024 - .010 * j, .005), (0, 0, 1)) for j in range(4)], []); c = c + [0, -.012, .004]; return ms + [finish("key", *merge(shift(K, c)), "gold", 0, w="chest"), finish("ivy", *merge(shift(iv, c)), "satin", 1, w="chest"), finish("flower", *merge(put(bloom(.0095, 5, .3), c + [0, -.020, .007], (0, 0, 1))), "satin", 2, w="chest")], NO


@garment("poppy-wellies")
def _():
    L, ms, ex, rim_ = boot("vinyl", 0, .345, 0, .014, sole=("vinyl", 1), point=.000, flarey=.016, off=.0100, cuff=(.0062, "vinyl", 1)); P, C_ = [], []
    for y, a in ((.290, .3), (.225, 1.2), (.215, -.6), (.150, .4), (.285, -1.2), (.280, 1.9), (.150, -1.4), (.160, 2.1), (.225, 2.8)): q, d = on_shin(y, a, .0120 + .013 * smooth(.19, .345, y)); P += put(bloom(.0230, 5, .10, .75), q, d); C_ += put([sphere((0, 0, .003), .0052, 8, 6, (1, 1, .6))], q, d)
    m, e = merge(P), merge(C_); bk = [boxy((.0035, .020, .010), (0, 0, 0), .4)]; return pair(ms + [piece("poppies", *m, "satin", 2, w=skin_near(m[0])), piece("eyes", *e, "vinyl", 1, w=skin_near(e[0]))]), {"heel": 0, "lift": .014, "hide": ex["hide"]}


@garment("butterfly-lace-gloves")
def _():
    sh, ms, ex = gloves(1.52, 9, "lace", 0, .0026, ("satin", 1, .0026)); q, d = on_arm(1.86, 40, .012); w = lambda s: [pillow(np.array([[0, .001], [s * .010, .016], [s * .024, .020], [s * .027, .010], [s * .017, .001]]), .0014, 3), pillow(np.array([[0, -.001], [s * .015, -.002], [s * .019, -.012], [s * .010, -.017]]), .0014, 3)]; B = [(p + np.stack([0 * p[:, 0], 0 * p[:, 0], np.abs(p[:, 0]) * .55], 1), t) for p, t in w(1) + w(-1)]; bd = [tube(np.array([[0, -.012, .002], [0, .012, .002]]), .0020, 6)[:2]] + [tube(np.array([[0, .012, .002], [s * .006, .022, .006]]), .0007, 4)[:2] for s in (1, -1)]; return ms + pair([finish("butterfly", *merge(put(B, q, d)), "satin", 1, torso=False, arm=1.8), finish("body", *merge(put(bd, q, d)), "gold", 2, torso=False, arm=1.8)]), {"hide": []}


@garment("birdcage-bag")
def _():
    a = np.linspace(0, PI2, 40, endpoint=False); k = np.linspace(0, 1, 18); pr = lambda t: np.where(t < .55, .046, .046 * np.cos(np.clip((t - .55) / .45, 0, 1) * np.pi / 2) ** .8 + .002); y = lambda t: -.128 + .118 * t; bars = [tube(np.stack([pr(k) * np.cos(b), y(k), pr(k) * np.sin(b)], 1), .0016, 5)[:2] for b in np.arange(14) * PI2 / 14]; rg = [tube(np.stack([pr(np.array(t)) * np.cos(a), y(t) + 0 * a, pr(np.array(t)) * np.sin(a)], 1), .0024, 6, closed=True)[:2] for t in (0, .28, .55)]; fl = [loft([np.stack([r * np.cos(a), h + 0 * a, r * np.sin(a)], 1) for r, h in ((.0005, -.132), (.048, -.132), (.048, -.126), (.0005, -.126))]), sphere((0, -.006, 0), .0062, 9, 7)]; bird = [sphere((0, -.086, 0), .0145, 14, 10, (1.25, 1, .9)), sphere((.013, -.071, .002), .0098, 12, 9), pillow(np.array([[-.014, -.086], [-.036, -.092], [-.034, -.100], [-.012, -.094]]), .0028, 3)]; lf = sum([put(turn([leaf(.022)], i * 2), (np.cos(i) * .046, -.030 - .008 * (i % 3), np.sin(i) * .046), (np.cos(i), 0, np.sin(i))) for i in np.arange(0, 6.2, .7)], []); ro = sum([put(bloom(.012, 5, .3), (np.cos(b) * .048, -.052, np.sin(b) * .048), (np.cos(b), 0, np.sin(b))) for b in np.arange(5) * PI2 / 5 + .3], []); return slung([("cage", bars + rg + fl + [tube(np.array([[-.030, -.104, 0], [.030, -.104, 0]]), .0022, 5)[:2]], "gold", 0), ("bird", bird + ro, "velvet", 1), ("ivy", lf + [tube(np.array([[.022, -.071, .002], [.028, -.072, .002]]), np.array([.0028, .0004]), 6)[:2]], "satin", 2)], .12, .0024, .022, ("gold", 0))


@garment("fern-frond-earrings")
def _():
    P = [tube(np.stack([.004 * np.sin(k * 3), -.004 - .050 * k, 0 * k], 1), .0012, 5)[:2] for k in [np.linspace(0, 1, 16)]]; L_ = []
    for i in range(8): t = i / 8; y_ = -.010 - .040 * t; ln = .017 * np.sin(np.pi * (.25 + .70 * t)); L_ += sum([put(turn([leaf(max(ln, .006), .20, .1)], -s * 2.0), (.004 * np.sin(t * 3), y_, .001), (0, 0, 1)) for s in (1, -1)], [])
    return ear([("stem", P + [sphere((0, 0, .001), .0042, 9, 7)], "gold", 0), ("fronds", L_, "satin", 1), ("dew", [sphere((x, y, .003), .0024, 7, 5) for x, y in ((.010, -.020), (-.009, -.030), (.006, -.040))], "pearl", 2)])
