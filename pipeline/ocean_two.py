"""Ocean Kingdom, part two: Pearl Court, Sunken Treasure and Glowing Deep."""
from atelier import *
from monster import HT, W1, at, cut_, head_side, lathe_, leg_marks, mirror
from ocean import SHELL, SHELLS, conch, fin, shell3, star3
from ocean_kit import drop2d, fish2d, fluke2d, nautilus, scallop2d, seahorse2d, spire, wave2d
from spooky import cut

PRL = lambda r, z=0.0: sphere((0, 0, z), r, 11, 8)
dot = lambda r: lambda q, m, i: [sphere(q + m * r * .5, r, 9, 7)]
drops = lambda r: lambda q, m, i: put([pillow(drop2d(r), r * .4, 4)], q + m * r * .2, m)
fans = lambda r, big_=1.0: lambda q, m, i: put(shell3(r * (1 if i % 2 else big_)), q + m * r * .25, m)
RING = lambda q, r, kind, zone, **k: finish("ring", *tube(q, r, 8, closed=True, **k)[:2], kind, zone)


def ring_beads(q, r, step=1): return [sphere(p, r, 7, 5) for p in q[::step]]


def scalloped(name, kind, y0, y1, flare, n=12, depth=.035, zone=0, **k):
    """A skirt whose hem hangs in rounded shells."""
    return skirt(name, kind, y0, y1, flare, zone=zone, lift=lambda a, t: -depth * t ** 3 * np.abs(np.cos(a * n / 2)) ** .6, **{"folds": n, "fold": .012, "rows": 24, "n": n * 15, "legs": .45, "sway": .8, **k})


def outside(ov, sk, gap=.005):
    """Keeps an overskirt outside the skirt under it, all the way round."""
    G, H_ = ov.p.reshape(*ov.grid, 3), sk.p.reshape(*sk.grid, 3); a, b = np.linspace(0, PI2, ov.grid[0]), np.linspace(0, PI2, sk.grid[0]); R = np.hypot(H_[..., 0], H_[..., 2]); Rn = np.stack([np.interp(a, b, R[:, j]) for j in range(sk.grid[1])], 1); Yn = np.stack([np.interp(a, b, H_[:, j, 1]) for j in range(sk.grid[1])], 1); r = np.hypot(G[..., 0], G[..., 2])
    need = np.stack([np.interp(G[i, :, 1], Yn[i, ::-1], Rn[i, ::-1], right=0) for i in range(len(a))]) + gap; k = np.maximum(gaussian_filter1d(np.maximum(need, r), 1.5, axis=1, mode="nearest"), need) / r; G[..., 0] *= k; G[..., 2] *= k; ov.p = G.reshape(-1, 3); return weld(ov)


def ribbed(c, n, v0=.06, v1=.98, spread=.42, per=5, r=.0020, kind="satin", zone=1):
    """Shell ribs: lines that fan out inside every scallop."""
    P = []
    for i in range(n):
        for j in range(per): u = (j / (per - 1) - .5) * 2; v = np.linspace(0, 1, 12); P.append(((i + .5 * 0) * 360 / n + u * spread * 360 / n * v, v0 + (v1 - v0) * v))
    return c.lines("ribs", P, r, kind, zone)


# ================================================================ PEARL COURT
@garment("pearl-court-gown")
def _():
    b = body(sweetheart(1.300, .024, .03), 1.080, dip=.05, off=.0068, bridge=60); T_ = [scalloped(f"tier{i}", "satin", 1.095, y, f, 12, .040, 0, folds=12, fold=.016, power=.72, clear=.008 + .005 * (2 - i), rows=30 if i == 0 else 22) for i, (y, f) in enumerate(((.045, .400), (.400, .350), (.720, .262)))]; on(b, T_[0]); C = [Cloth(t) for t in T_]; ms = [b.mesh("bodice", "satin", 0)] + T_ + [ribbed(c, 12, zone=1, kind="satin") for c in C]
    for c, t in zip(C, T_): h = hem_ring(t); ms.append(finish("pearlhem", *merge(ring_beads(h["p"] + h["n"] * .004, .0068, 2)), "pearl", 2, w=np.repeat(h["w"][::2], len(sphere((0, 0, 0), 1, 7, 5)[0]), 0), sway=np.repeat(h["sway"][::2], len(sphere((0, 0, 0), 1, 7, 5)[0])), morphs={k: np.repeat(v[::2], len(sphere((0, 0, 0), 1, 7, 5)[0]), 0) for k, v in h["m"].items()}))
    ms += [W1(1.090, .0085, "gold", 2, .0170), piping("top", neckline(b), .0034, "gold", 2), sewn("shells", [g for s in (1, -1) for x, y, r, roll in ((s * .098, 1.292, .040, -s * .55), (s * .062, 1.262, .030, -s * .35)) for g in put(shell3(r), at(x, y, .014), (s * .55, .1, 1), roll=roll)] + put(shell3(.036), at(0, 1.236, .012), (0, 0, 1)), "pearl", 1), sewn("rope", [sphere(at(x, 1.195 - .045 * np.sin((x + .075) / .15 * np.pi), .011), .0048, 9, 7) for x in np.linspace(-.075, .075, 17)] + put(shell3(.034), at(0, 1.090, .026), (0, 0, 1)), "pearl", 2)]; return ms, {"arms": 24, "hide": [torso(.10, 1.24)]}


@garment("nautilus-ballgown")
def _():
    b = body(one_shoulder(1.318), 1.080, dip=.04, off=.0066); sk = skirt("skirt", "satin", 1.095, .030, .330, folds=10, fold=.020, power=.80, rows=36, n=200, zone=0, legs=.45, clear=.012, sway=.8); on(b, sk); c = Cloth(sk); P = []
    for k in range(9): v = np.linspace(.02, .985, 60); P.append((k * 40 + 210 * v ** 1.25, v))
    ov = skirt("wave", "tulle", 1.092, .110, .345, folds=10, fold=.022, power=.80, rows=30, n=200, zone=1, legs=.45, clear=.020, sway=.9, lift=lambda a, t: .50 * t ** 1.2 * np.exp(-(wrap(a + .75) / 1.05) ** 2)); outside(ov, sk, .008); ms = [b.mesh("bodice", "satin", 0), sk, ov, c.lines("whorls", P, .0044, "gold", 2), c.lines("inner", [(d + 13, v) for d, v in P], .0019, "satin", 1), W1(1.090, .0100, "satin", 1, .0165)] + edges(b, .0034, "gold", 2)
    (p, t), u = nautilus(.034); sh = put([(p, t)], at(.105, 1.392, .022), (.55, .35, 1)); (p2, _t), u2 = nautilus(.046); hip = put([(p2, t)], at(-.075, 1.078, .030), (-.55, 0, 1)); return ms + [sewn("nautilus", sh + hip, "pearl", 1), sewn("spray", [g for i in range(7) for g in put([PRL(.0062 - .0005 * i)], at(.085 - .024 * i, 1.352 - .018 * i, .012), (0, 0, 1))], "pearl", 1)], {"arms": 22, "hide": [torso(.08, 1.26)]}


@garment("pearl-lattice-corset")
def _():
    b = body(sweetheart(1.298, .024, .03), 1.040, dip=.05, off=.0066, bridge=50); on(b); L = []; Q = []
    for d in (1, -1):
        for k in range(-5, 6): L.append([(k * .030 + d * u * .13, 1.055 + u * .20) for u in np.linspace(0, 1, 16)])
    for pts in L:
        q = np.array([at(x, y, .0085) for x, y in pts if abs(x) < .118 and y < 1.245 + .05 * abs(x)]); q = q[np.isfinite(q).all(1)] if len(q) else q
        if len(q) > 3: Q.append(tube(q, .0013, 5)[:2])
    K = [at(i * .030 + (j % 2) * .015, 1.078 + j * .0231, .0100) for j in range(8) for i in range(-3, 4) if abs(i * .030 + (j % 2) * .015) < .105]; return [b.mesh("corset", "brocade", 0)] + edges(b, .0032, "gold", 2, 1.0) + [sewn("lattice", Q, "gold", 2), sewn("pearls", [sphere(p, .0050, 9, 7) for p in K if np.isfinite(p).all()], "pearl", 1), ruffle("frill", neckline(b), .020, down=(0, 1, 0), kind="lace", zone=1, flare=.35)], {"hide": [torso(1.06, 1.25)]}


@garment("scallop-court-skirt")
def _():
    a_ = scalloped("skirt", "satin", 1.065, .030, .230, 10, .040, 0, power=.95, rows=34, clear=.009); o = scalloped("over", "satin", 1.068, .560, .170, 10, .045, 1, power=.8, clear=.018); on(a_, o); c, d = Cloth(a_), Cloth(o); return [a_, o, ribbed(d, 10, zone=0), ribbed(c, 10, .30, .98, zone=1), W1(1.066, .0100, "gold", 2, .0170), d.sew("pearls", [(k * 36, .985) for k in range(10)] + [(k * 36 + 18, .84) for k in range(10)], dot(.0085), "pearl", 2), SHELLS(d, 8, .028, 2, .03)], {"arms": 16, "hide": [torso(.10, 1.03)]}


@garment("high-tide-robe")
def _():
    b = Shell(above(1.085), jacket_open(.030, .070, 1.08, 1.46), scoop(.090, .07, .02), arms_to(.62), offset=.0170, relax=20, bridge=60, thick=.004); sk = open_front(skirt("train", "velvet", 1.110, .020, .260, folds=9, fold=.024, rows=30, n=240, zone=0, power=.72, clear=.034, legs=.35, sway=.8), 24, 58); on(b, sk); c = Cloth(sk); ms = [b.mesh("robe", "velvet", 0), sk] + bind("edge", sk, 24, 58, .0052, "gold", 2) + hanging(.45, 1.75, .062, .150, "velvet", 0, folds=6, fold=.010, sag=.24, hem=(.0045, "gold", 2)) + hanging(.45, 1.70, .055, .135, "satin", 1, folds=6, fold=.010, sag=.21, clear=.004)
    ms += [piping("front", l, .0046, "gold", 2) for l in b.loops() if len(l["p"]) > 60 and l["arm"].mean() < .3]; w_ = lambda q, m, i: put([cut(wave2d(.034 if i % 2 else .044), .005)], q + m * .002, m); return ms + [c.sew("waves", [(d, .90) for d in np.linspace(68, 292, 12)] + [(d, .72) for d in np.linspace(80, 280, 9)], w_, "satin", 1), c.sew("foam", [(d, .965) for d in np.linspace(62, 298, 34)], dot(.0062), "pearl", 1), W1(1.098, .0065, "gold", 2, .0310) if False else c.sew("clasp", [(27, .02), (-27, .02)], fans(.034), "gold", 2)], {"arms": 20, "hide": [sleeve(.05, .55), {"y": [.70, 1.34], "arm": [-9, .05], "back": 1}]}


@garment("queen-conch-crown")
def _():
    P, a, p, top, out, ax = crown_of(lambda a: 0 * a + .016, base=(.84, .021), wire=.0036); S, G_ = [], []
    for i in range(0, 96, 8):
        h = .085 if i == 0 else (.058 if i % 16 == 0 else .036); (q, t), k, u = spire(.0125 * (h / .06) ** .5, h, 4.5, 16, 34, .26, .85); S += put([(q, t)], p[i] + ax * .010, out[i], up=ax + out[i] * .28); G_.append(sphere(p[i] + (ax + out[i] * .28) * (h + .012), .0052, 11, 8))
        j = i + 4; S += put(shell3(.0150), p[j] + ax * .018 + out[j] * .005, out[j], up=ax)
    G_ += [sphere(p[i] + ax * .004 + out[i] * .004, .0036, 9, 7) for i in range(0, 96, 3)]; return [H("band", P, "gold", 0), H("conches", S, "pearl", 1), H("pearls", G_, "pearl", 2)], NO


@garment("pearl-hair-net")
def _():
    from hair import scalp
    a = np.linspace(.75, PI2 - .75, 25); wr = lambda x: np.where(x > np.pi, x - PI2, x); els = np.linspace(.92, -.10, 9); G_, P = [], []; q = np.stack([[scalp(np.array([wr(x + .5 * (j % 2) * (a[1] - a[0]))]), np.array([e]), .026)[0] for x in a] for j, e in enumerate(els)])
    for j in range(8):
        for i in range(25):
            P.append(sphere(q[j, i], .0040, 8, 6))
            for k in ((i, i - 1) if j % 2 == 0 else (i, i + 1)):
                if 0 <= k < 25: G_.append(tube(np.array([q[j, i], (q[j, i] + q[j + 1, k]) / 2 * 1.0, q[j + 1, k]]), .0009, 4)[:2])
    P += [sphere(x, .0050, 8, 6) for x in q[8]]; band_ = np.array([scalp(np.array([wr(x)]), np.array([.96]), .024)[0] for x in np.linspace(.55, PI2 - .55, 60)]); G_.append(tube(band_, .0028, 7)[:2]); c, n = on_hair(np.pi, .62, .034); return [H("net", G_, "gold", 0), H("pearls", P, "pearl", 1), H("shell", put(shell3(.036), c, n), "pearl", 1)], NO


@garment("pearl-rope")
def _():
    M, S = [], []
    for d, hw, r, g in ((.075, .056, .0062, 3), (.135, .066, .0054, 3), (.205, .074, .0048, 2)):
        p, n = long_loop(d, hw, .0060, 220); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[p, p[:1]], axis=0), axis=1))]; k = np.linspace(0, s[-1], int(s[-1] / (r * 2.05)), endpoint=False); q = np.stack([np.interp(k, s, np.r_[p, p[:1]][:, i]) for i in range(3)], 1); M += [sphere(x, r, 9, 7) for x in q]; c = p[0]
    S += shift(shell3(.024), c + [0, -.020, .006]) + shift([pillow(drop2d(.013), .006, 5)], c + [0, -.056, .007]); return [finish("pearls", *merge(M), "pearl", 0), finish("shell", *merge(S), "gold", 1)], NO


@garment("oyster-earrings")
def _():
    o = lambda k: [(p * k, t) for p, t in shell3(.0165, 6, .40)]; bk = [(p * [1, 1, -.6] + [0, 0, -.003], np.asarray(t)[:, ::-1]) for p, t in o(1.0)]; return ear([("wire", [tube(np.array([[0, 0, 0], [0, -.014, 0]]), .0010, 5)[:2], sphere((0, 0, 0), .0026, 9, 7)], "gold", 0), ("oysters", shift(put(o(1), (0, 0, 0), (0, .9, .5)), (0, -.020, .002)) + shift(put(o(1), (0, 0, 0), (0, -.35, 1)), (0, -.034, -.004)), "pearl", 1), ("pearls", [sphere((0, -.030, .010), .0062, 13, 10)], "pearl", 2)])


@garment("court-gloves")
def _():
    sh, ms, ex = gloves(.42, kind="satin", trim=("gold", 1, .0024)); P = [sphere(on_arm(t, 60, .0035)[0], .0040, 9, 7) for t in np.linspace(.52, 1.62, 13)]; m = merge(P); s = merge([g for t in (.44,) for a in range(0, 360, 60) for g in put(shell3(.0120), *on_arm(t, a, .005))]); return ms + pair([finish("pearls", *m, "pearl", 2, torso=False, arm=1.0), finish("shells", *s, "gold", 1, torso=False, arm=.5)]), ex


@garment("clam-clutch")
def _():
    o = shell3(.080, 9, .30); f = [(p + [0, -.075, .002], t) for p, t in o]; b = [(p * [1, 1, -1] + [0, -.075, -.002], np.asarray(t)[:, ::-1]) for p, t in o]; e = scallop2d(.080, 9); return slung([("clam", f + b, "pearl", 0), ("rim", [tube(np.c_[e, 0 * e[:, 0]] + [0, -.075 - .45 * .08 * 0 - .036, 0], .0026, 6, closed=True)[:2]] + [PRL(.0090)] and [sphere((0, -.022, .004), .0095, 13, 10)], "gold", 1)], .12, .0020, .034, ("pearl", 1))


@garment("coral-sceptre")
def _():
    g = np.random.default_rng(5); P, K = [tube(np.array([[0, -.30, 0], [.003, 0, 0], [0, .22, 0], [.002, .34, 0]]), np.array([.0052, .0062, .0056, .0062]), 10)[:2]], []

    def grow(p, d, L, r, k):
        e = p + d * L; P.append(tube(np.array([p, (p + e) / 2 + g.normal(0, .08, 3) * L, e]), np.array([r, r * .85, r * .7]), 7)[:2])
        if k == 0: K.append(sphere(e, r * 1.1, 8, 6)); return
        for s in (1, -1): v = d + np.array([s * g.uniform(.35, .75), 0, g.normal(0, .3)]); grow(e, v / np.linalg.norm(v), L * .78, r * .74, k - 1)
    for s in (1, -1): grow(np.array([0, .335, 0]), np.array([s * .75, .66, 0]), .046, .0056, 2)
    K += [sphere((0, .400, 0), .030, 24, 18)]; G_ = [tube(np.stack([np.cos(a) * .0085, 0 * a + y, np.sin(a) * .0085], 1), .0022, 6, closed=True)[:2] for a in [np.linspace(0, PI2, 22, endpoint=False)] for y in (-.29, .05, .10, .325)] + shift(shell3(.020), (0, .305, .010)); return in_hand([("coral", P, "satin", 0), ("pearls", K, "pearl", 1), ("rings", G_, "gold", 2)], .006, "rod")


@garment("conch-heels")
def _():
    L, ms, ex = pump("satin", 0, th=.56, T=.006, r=(.0165, .0060), point=.012); th = .56; A_ = J("footL"); hp = next(m for m in ms if m.name == "heel") if any(m.name == "heel" for m in ms) else None; R_ = [tube(np.array([[0, 0, 0]]), .001, 4)[:2]] if False else []
    if hp is not None:
        h = np.asarray(hp.p); lo, hi = h[np.argmin(h[:, 1])], h[h[:, 1] > h[:, 1].max() - .004].mean(0); ax = hi - lo; ax_l = np.linalg.norm(ax); ax /= ax_l
        for i, u in enumerate(np.linspace(.12, .92, 7)): c = lo + ax * ax_l * u; e = np.linspace(0, PI2, 20, endpoint=False); x = np.cross(ax, [0, 0, 1.0]); x /= np.linalg.norm(x); y = np.cross(ax, x); r = .0072 + .0115 * u; R_.append(tube(c + (np.cos(e)[:, None] * x + np.sin(e)[:, None] * y) * r, .0030 + .0014 * u, 6, closed=True)[:2])
    return pair(ms + ([piece("whorls", *merge(R_), "pearl", 2)] if R_ else []) + [piece("shell", *on_toe(L, shell3(.020), .112, .048), "pearl", 2)]), ex


@garment("pearl-cuffs")
def _():
    P, S = [], []
    for t in (1.62, 1.70, 1.78): P += [sphere(on_arm(t, a, .0040)[0], .0052, 9, 7) for a in np.linspace(0, 360, 20, endpoint=False)]
    S += put(shell3(.021), *on_arm(1.70, 60, .010)); return pair([finish("pearls", *merge(P), "pearl", 0, torso=False, arm=1.7), finish("shell", *merge(S), "gold", 1, torso=False, arm=1.7)]), NO


# ================================================================ SUNKEN TREASURE
COIN = lambda r: [tube(np.array([[0, 0, 0], [0, 0, .0004], [0, 0, r * .22], [0, 0, r * .22 + .0004]]), np.array([.0004, r, r, .0004]), 16)[:2], (lambda m: (m[0] + [0, 0, r * .20], m[1]))(facet(star2(r * .62), r * .10))]


@garment("captains-tailcoat")
def _():
    b = Shell(above(1.085), jacket_open(.018, .040, 1.08, 1.46), scoop(.080, .055, .022), arms_to(1.55), offset=lambda x, y, z, a: .0155 + .006 * smooth(.2, 1.4, a), relax=20, bridge=60, thick=.004); sk = open_front(skirt("tails", "velvet", 1.110, .480, .150, folds=7, fold=.020, rows=24, n=240, zone=0, power=.9, clear=.026, legs=.40, sway=.6, lift=lambda a, t: .20 * t ** 2 * smooth(-.2, 1, np.cos(a))), 14, 44); on(b, sk); c = Cloth(sk); col, e = lapels(b, "velvet", 0, 1.22, .024, .052, .040)
    ms = [b.mesh("coat", "velvet", 0), sk] + col + [finish("braid", *tube(e + [0, .002, .001], .0030, 6)[:2], "gold", 1)] + bind("edge", sk, 14, 44, .0040, "gold", 1); ms += cuffs(1.14, 1.52, "satin", 2, .026, (.0034, "gold", 1)); ms += [W1(1.098, .0080, "gold", 1, .0300)] if False else []
    ms += [ruffle("lace", l, .050, down=(.0, -.4, .2), kind="lace", zone=2, flare=.4) for l in sleeves_of(b)]; fr = [tube(np.array([at(s * x, y, .0235) for x in np.linspace(.030, .072, 8)]), .0030, 6)[:2] for s in (1, -1) for y in (1.215, 1.180, 1.145)]; ms += [sewn("frogs", fr, "gold", 1), buttons([s * .034 for s in (1, -1) for _ in range(3)], [1.215, 1.180, 1.145] * 2, .0072, .024, "gold", 1), c.sew("tailbuttons", [(150, .03), (210, .03), (62, .25), (-62, .25)], lambda q, m, i: put(COIN(.0110), q + m * .002, m), "gold", 1), c.lines("pockets", [((48, 78), (.24, .24)), ((-48, -78), (.24, .24)), ((180, 180), (.10, .99))], .0036, "gold", 1)]
    P = [];
    for s in (1, -1):
        q, _d = on_arm(-.05, 0, .022); P += put([pillow(np.stack([.036 * np.cos(np.linspace(0, PI2, 24, endpoint=False)), .026 * np.sin(np.linspace(0, PI2, 24, endpoint=False))], 1), .007, 4)], q * [s, 1, 1], (s * .35, 1, 0), up=(0, 0, -1)); P += [tube(np.array([q * [s, 1, 1] + [s * (.030 * np.cos(a)), -.003, .026 * np.sin(a)], q * [s, 1, 1] + [s * (.042 * np.cos(a) + .006), -.034, .032 * np.sin(a)]]), .0026, 5)[:2] for a in np.linspace(-1.7, 1.7, 13)]
    return ms + [sewn("epaulettes", P, "gold", 1)], {"arms": 14, "hide": [sleeve(.05, 1.48), {"y": [.75, 1.34], "arm": [-9, .05], "back": 1}]}


@garment("galleon-blouse")
def _():
    b = body(climb(vee(1.255, .30, .012), .108), 1.060, sleeve_at=.108, off=.0085, loose=True, fit=.05); on(b); sl = Shell(lambda x, y, z, a: a + .02, arms_to(1.62), offset=bishop(.036, 1.64), relax=14, thick=0).drape(.02, gravity=.7, frames=12, bend=2.0); ms = [b.mesh("blouse", "cotton", 0)] + [sl.mesh("sleeves", "cotton", 0)]
    ms += [ruffle("cuff", l, .046, down=(0, -.6, .1), kind="lace", zone=1, flare=.5) for l in sl.loops() if l["arm"].mean() > .8] + [piping("tie", l, .0044, "satin", 2) for l in sl.loops() if l["arm"].mean() > .8] + [ruffle("neck", neckline(b), .034, down=(0, -.35, .1), kind="cotton", zone=1, flare=1.0), ruffle("neck2", neckline(b), .022, down=(0, .8, 0), kind="lace", zone=1, flare=.5)] + lacing(1.290, 1.185, 4, .013, "satin", 2); return ms, {"hide": [torso(1.10, 1.23), sleeve(-.05, 1.56)]}


@garment("plunder-corset")
def _():
    b = body(sweetheart(1.302, .024, .03), 1.035, dip=.055, off=.0072, bridge=50); on(b); return [b.mesh("corset", "leather", 0)] + edges(b, .0034, "gold", 2, 1.0) + [sewn("straps", wide_straps(1.285, .080, .0095), "leather", 1) if False else sewn("straps", [shoulder_strap(s, .080, r=.0050) for s in (1, -1)], "leather", 1)] + [seam([(s * (.040 + .012 * (y - 1.05) / .2), y) for y in np.linspace(1.255, 1.05, 18)], .0030, "satin", 1, .010) for s in (1, -1)] + lacing(1.245, 1.060, 6, .022, "satin", 1) + [sewn("coins", [g for s in (1, -1) for i in range(5) for g in put(COIN(.0092), at(s * (.066 + .004 * i), 1.075 + .032 * i, .010), (s * .5, 0, 1))], "gold", 2)], {"hide": [torso(1.06, 1.24)]}


@garment("deckhand-breeches")
def _():
    b = Shell(below(1.045), above(.44), legs_only, offset=lambda x, y, z, a: .009 + .026 * smooth(.95, .62, y) * smooth(.43, .52, y), relax=16).drape(.03, gravity=.7, frames=18, bend=3, stiff=16); on(b); S = [];
    for y0, y1 in [(.52 + .10 * k, .555 + .10 * k) for k in range(5)]: pass
    ms = [b.mesh("breeches", "cotton", 0)] + belt(1.040, .0125, "leather", 1, .0135) + [piping("cuff", l, .0085, "leather", 1) for l in b.loops() if l["p"][:, 1].mean() < .6]; return ms + [sewn("buttons", [g for s in (1, -1) for y in (.995, .960) for g in put(COIN(.0080), at(s * .042, y, .013), (0, 0, 1))], "gold", 2), sewn("flap", [tube(np.array([at(x, y, .0125) for x, y in zip(np.r_[np.full(8, -.054), np.linspace(-.054, .054, 12), np.full(8, .054)], np.r_[np.linspace(1.020, .930, 8), np.full(12, .925), np.linspace(.930, 1.020, 8)])]), .0022, 5)[:2]], "satin", 1)], {"hide": [torso(.48, 1.02)]}


@garment("mutiny-skirt")
def _():
    L_ = lambda a, t: .20 * t ** 1.3 * np.exp(-(wrap(a - .55) / .55) ** 2); spec = ((.330, .200, 0), (.480, .205, 1), (.640, .192, 0)); T_ = [skirt(f"t{i}", "cotton", 1.060, y, f, folds=11, fold=.020, rows=20, n=176, zone=z, power=.75, legs=.5, clear=.008 + .007 * i, sway=.7, lift=L_, ragged=.012) for i, (y, f, z) in enumerate(spec)]; on(*T_); c = Cloth(T_[2]); return T_ + [ruffle("hem", hem_ring(t), .024, kind="lace", zone=1) for t in T_[:1]] + belt(1.056, .0130, "leather", 2, .0190) + [sewn("swag", [sphere(at(-.02 - .085 * u, 1.045 - .080 * np.sin(u * np.pi), .024), .0042, 8, 6) for u in np.linspace(0, 1, 22)] + [g for u in (.25, .5, .75) for g in put(COIN(.0125), at(-.02 - .085 * u, 1.032 - .080 * np.sin(u * np.pi), .026), (-.4, 0, 1))], "gold", 2)], {"arms": 13, "hide": [torso(.72, 1.03)]}


@garment("buccaneer-dress")
def _():
    b = body(bn := climb(square(1.300, .086), .108), 1.080, sleeve_at=.108, off=.0072); T_ = [skirt("under", "cotton", 1.090, .560, .230, folds=13, fold=.024, rows=20, n=180, zone=1, power=.7, legs=.45, clear=.007, sway=.9), skirt("skirt", "cotton", 1.095, .640, .205, folds=10, fold=.018, rows=22, n=180, zone=0, power=.72, legs=.45, clear=.014, sway=.8, lift=swags(6, .085))]; on(b, T_[1]); c = Cloth(T_[1]); ms = [b.mesh("bodice", "cotton", 0)] + T_ + puff(-.22, .55, .040, "cotton", 1, trim="satin", neck=.108) + [ruffle("neck", neckline(b), .030, down=(0, .3, 0), kind="lace", zone=1, flare=.7), ruffle("hem", hem_ring(T_[0]), .030, kind="lace", zone=1), W1(1.088, .0150, "leather", 2, .0175)] + lacing(1.270, 1.115, 5, .020, "satin", 2)
    q = at(0, 1.088, .030); return ms + [sewn("buckle", put([tube(np.array([[-.022, -.018, 0], [.022, -.018, 0], [.022, .018, 0], [-.022, .018, 0]]).repeat(3, 0), .0036, 6, closed=True)[:2]], q, (0, 0, 1)), "gold", 2), c.sew("bows", [(k * 60 + 30 * 0, .60) for k in range(6)], lambda q, m, i: put(bow(.026, .015, .04), q + m * .006, m), "satin", 2)], {"arms": 15, "hide": [torso(.74, 1.26)]}


@garment("bucket-boots")
def _():
    L, ms, ex, r_ = boot("leather", 0, .430, .24, .014, (.030, .027), ("leather", 1), .006, .010); F = []; a = np.linspace(0, PI2, 60, endpoint=False); prof = [(.430, .012), (.452, .030), (.455, .044), (.430, .052), (.395, .050), (.365, .040)]; R_ = np.stack([[on_shin(min(y, .43), k, o + .004 * np.sin(k * 3))[0] + [0, y - min(y, .43), 0] for k in a] for y, o in prof]); P = R_.transpose(1, 0, 2).reshape(-1, 3); t = grid_tris(60, 6, True); on_ = P - np.repeat(P.reshape(60, 6, 3).mean(0)[None], 60, 0).reshape(-1, 3); t = t if (normals(P, t) * on_).sum() > 0 else t[:, ::-1]
    return pair(ms + [piece("cuff", P, t, "leather", 1), piece("cuffin", P - normals(P, t) * .002, t[:, ::-1], "leather", 1), piece("buckle", *merge([tube(np.array([on_shin(.105, k, .0125)[0] for k in np.linspace(0, PI2, 40, endpoint=False)]), .0070, 7, closed=True, flat=.4)[:2]]), "leather", 1), piece("metal", *merge(put([tube(np.array([[-.014, -.012, 0], [.014, -.012, 0], [.014, .012, 0], [-.014, .012, 0]]).repeat(3, 0), .0026, 6, closed=True)[:2]], *on_shin(.105, .3, .020)) + put(COIN(.0120), *on_shin(.385, 1.2, .060))), "gold", 2)]), ex


@garment("tricorn-hat")
def _():
    f = lambda a, p: p + np.stack([0 * p[..., 0], (.074 * np.abs(np.cos(1.5 * (a - np.pi) + 0)) ** 1.0)[:, None] * smooth(.112, .185, np.hypot(p[..., 0], p[..., 2])), 0 * p[..., 0]], -1) * [1, 1, 1] - np.stack([p[..., 0] * .34, 0 * p[..., 0], p[..., 2] * .34], -1) * ((np.abs(np.cos(1.5 * (a - np.pi)))) ** 1.0)[:, None, None] * smooth(.112, .185, np.hypot(p[..., 0], p[..., 2]))[..., None]
    ms, g0, g, c, ex = brimmed([[.001, .070], [.070, .066], [.100, .045], [.116, -.022]], [[.116, -.022], [.152, -.020], [.200, -.014]], wave=f); ex = {**ex, "hat": 1.738}; pl = [plume(g[70, 8] + [0, .012, 0], .19, 2.35, -.06, .020, .10), plume(g[72, 8] + [0, .012, 0], .15, 2.75, -.05, .017, .08)]; bd = g0[4, 18] + [0, .006, .030]
    return ms + [H("braid", [tube(g[:, -1], .0038, 7, closed=True)[:2]] + put(COIN(.0190), g[6, 12] + [.004, .024, .018], (.3, .2, 1)), "gold", 1), hatband(g0, c, (20,), "satin", 1), H("plumes", pl, "feather", 2)], ex


@garment("treasure-belt")
def _():
    on(); q, n = ring_points(lambda a: 1.036 - .012 * np.cos(a), 150, off=.0160); C_ = [g for i in range(0, 150, 7) if i for g in put(COIN(.0115), q[i] + n[i] * .008 + [0, -.024, 0], n[i])]; X = [sphere(q[i] + n[i] * .008 + [0, -.010, 0], .0036, 8, 6) for i in range(0, 150, 7)]; b = at(0, 1.028, .030); return [RING(q, .0135, "leather", 0, flat=.25, up=n), finish("coins", *merge(C_ + X), "gold", 1), finish("buckle", *merge(put(shell3(.034), b, (0, 0, 1))), "gold", 1), finish("jewel", *merge(put([gem((0, 0, .010), .0110, 10, .6)], b, (0, 0, 1))), "gem", 2)], NO


@garment("doubloon-necklace")
def _():
    p, n = necklace(.075, .0024, "gold", 120, .0045); C_ = [g for i, r in ((0, .0165), (8, .0125), (-8, .0125), (15, .0100), (-15, .0100), (21, .0085), (-21, .0085)) for g in put(COIN(r), p[i] + n[i] * .003 + [0, -r * .9, 0], n[i])]; return [finish("chain", *merge(chain(p, n, .0011, .0060)), "gold", 0), finish("coins", *merge(C_), "gold", 0), finish("ruby", *merge(put([gem((0, 0, .004), .0075, 8, .6)], p[0] + n[0] * .003 + [0, -.0150, 0], n[0])), "gem", 1)], NO


@garment("anchor-earrings")
def _():
    a = np.linspace(np.pi + .15, PI2 - .15, 18); A_ = [tube(np.array([[0, -.008, 0], [0, -.040, 0]]), .0017, 6)[:2], tube(np.stack([.0125 * np.cos(a), -.0285 + .0125 * np.sin(a), 0 * a], 1), .0018, 6)[:2], tube(np.array([[-.007, -.016, 0], [.007, -.016, 0]]), .0014, 6)[:2], hoop(.0036, .0010)] + shift([facet(np.array([[0, .004], [.0035, -.003], [-.0035, -.003]]), .0015)], (.0128, -.0285, 0)) + shift([facet(np.array([[0, .004], [.0035, -.003], [-.0035, -.003]]), .0015)], (-.0128, -.0285, 0)); A_[3] = (A_[3][0] + [0, -.005, 0], A_[3][1]); return ear([("anchors", A_, "gold", 0), ("ropes", [tube(np.array([[.006 * np.sin(k * 6) * .8, -.012 - .026 * k, .0022 * np.cos(k * 6)] for k in np.linspace(0, 1, 26)]), .0011, 5)[:2]], "satin", 1), ("stones", [gem((0, 0, .001), .0038, 8, .7)], "gem", 2)])


@garment("star-eyepatch")
def _():
    from jewels import worn_morphs
    c, n = face_at_(.0395, 1.6325); o = heart2(.026); p, t = pillow(o * [1.08, .98], .0085, 6); q = p + [.0395, 1.632, .1600 + .004]; st = [(x + [.0395, 1.633, .1735], t_) for x, t_ in [facet(star2(.0115), .004)]]; a = np.linspace(-np.pi, np.pi, 90); from hair import scalp
    band_ = np.array([scalp(np.array([x]), np.array([.16 + .12 * np.cos(x) + .10 * np.sin(x)]), .022)[0] for x in a]); mk = lambda nm, parts, k, z: (lambda m: finish(nm, m[0], m[1], k, z, w="head", morphs=worn_morphs(m[0])))(merge(parts)); L_ = [tube(np.array([[.060, 1.648, .158], [.085, 1.668, .120]]), .0016, 5)[:2]]
    return [mk("patch", [(q, t)], "velvet", 0), mk("star", st, "gold", 1), H("cord", [tube(gaussian_filter1d(band_, 2, axis=0, mode="wrap"), .0026, 6, closed=True)[:2]], "satin", 0)], NO


def face_at_(x, y):
    from jewels import face_at
    return face_at(x, y)


@garment("brass-spyglass")
def _():
    s = lathe_([(.0005, 0), (.0125, 0), (.0135, .004), (.0125, .010), (.0120, .070), (.0150, .072), (.0150, .080), (.0155, .082), (.0150, .140), (.0185, .142), (.0190, .150), (.0190, .215), (.0225, .220), (.0225, .232), (.0170, .234), (.0005, .230)], 28); s = [(s[0] - [0, .06, 0], s[1])]; B_ = lathe_([(.0157, .084), (.0164, .086), (.0160, .136), (.0150, .138)], 28), lathe_([(.0193, .154), (.0200, .156), (.0200, .208), (.0190, .211)], 28); return in_hand([("brass", s, "gold", 0), ("leather", [(p - [0, .06, 0], t) for p, t in B_], "leather", 1), ("lens", [sphere((0, .172, 0), .0165, 18, 10, (1, .22, 1))], "crystal", 2)], .012, "rod")


@garment("little-treasure-chest")
def _():
    a = np.linspace(0, np.pi, 18); o = np.r_[[[-.032, -.060], [.032, -.060]], np.stack([np.cos(a) * .032, -.022 + np.sin(a) * .026], 1)]; p, t = cut(o, .108); q = np.stack([p[:, 2], p[:, 1] - .010, p[:, 0]], 1); t = np.asarray(t)[:, ::-1]; S = lambda x: tube(np.stack([0 * o[:, 0] + x, o[:, 1] * 1.04 - .0095, o[:, 0] * 1.05], 1), .0036, 6, closed=True)[:2]; g = np.random.default_rng(2)
    return slung([("chest", [(q, t)], "leather", 0), ("metal", [S(x) for x in (-.050, -.018, .018, .050)] + [tube(np.array([[-.054, -.031, .034], [.054, -.031, .034]]), .0030, 6)[:2]] + shift(put([boxy((.0085, .010, .004), (0, 0, 0), .4)], (0, -.036, .035), (0, 0, 1)), (0, 0, 0)), "gold", 1), ("jewels", [gem((x, -.012 + .010 * np.cos(x * 40), .030), .0060, 8, .7) for x in (-.034, 0, .034)] + [sphere((g.uniform(-.045, .045), -.031, .036), .0040, 8, 6) for _ in range(9)], "gem", 2)], .13, .0024, .036, ("gold", 1))


# ================================================================ GLOWING DEEP
def lights(c, paths, zone=2, r=.0024): return c.lines("lights", paths, r, "glow", zone)


@garment("anglerfish-gown")
def _():
    b = body(halter(.112, .22, .27, 1.13), 1.050, off=.0064, bridge=50); sk = skirt("skirt", "velvet", 1.075, .016, .190, folds=9, fold=.034, power=2.6, rows=38, n=180, zone=0, legs=.55, clear=.0082, sway=.7); reshape(sk, lambda a, y: (y, 1 - .13 * smooth(.85, .52, y) * smooth(.14, .45, y) + .40 * smooth(.32, 0, y) * (np.cos(a) < 0) * np.cos(a) ** 2)); on(b, sk); c = Cloth(sk); W_ = [(np.linspace(0, 360, 260), v + .020 * np.sin(np.radians(np.linspace(0, 360, 260)) * 7 + i)) for i, v in enumerate((.70, .79, .88, .965))]; ov = skirt("veil", "tulle", .520, .030, .330, folds=15, fold=.030, rows=18, n=200, zone=1, power=.85, legs=.5, clear=.004, sway=1.0); outside(ov, sk, .007)
    ms = [b.mesh("bodice", "velvet", 0), sk, ov] + edges(b, .0024, "glow", 2) + [lights(c, W_), c.sew("lamps", scatter(64, .10, .97, 5, 1.6), lambda q, m, i: [sphere(q + m * .003, .0030 + .0022 * ((i * .618) % 1), 8, 6)], "glow", 2)]; P = []; K = []
    for i in range(7): a = (i - 3) * .28; P.append(tube(np.array([at(.004 * (i - 3), 1.095, .012) + np.array([np.sin(a) * .16 * u, -.10 * u - .10 * u * u, .030 * np.sin(u * 2)]) for u in np.linspace(0, 1, 12)]), .0016 * np.linspace(1.4, .6, 12), 5)[:2]); K.append(sphere(P[-1][0][-5:].mean(0), .0070, 11, 8))
    return ms + [sewn("threads", P, "satin", 1, sway=.18), sewn("bulbs", K, "glow", 2, sway=.18), sewn("knot", put(shell3(.026), at(0, 1.098, .020), (0, 0, 1)), "satin", 1), W1(1.066, .0120, "velvet", 0, .0110)], {"arms": 12, "hide": [torso(.10, 1.12)]}


@garment("moon-jelly-dress")
def _():
    b = body(sweetheart(1.300, .024, .03), 1.080, dip=.03, off=.0066, bridge=60); bell = skirt("bell", "satin", 1.095, .700, .185, folds=8, fold=.009, rows=26, n=176, zone=0, power=.62, legs=.35, clear=.012, sway=.5); reshape(bell, lambda a, y: (y, 1 - .22 * smooth(.775, .700, y) ** 1.6)); ov = skirt("skin", "tulle", 1.098, .690, .205, folds=8, fold=.009, rows=26, n=176, zone=1, power=.62, legs=.35, clear=.022, sway=.6, scallop=16); reshape(ov, lambda a, y: (y, 1 - .10 * smooth(.765, .690, y) ** 1.6)); outside(ov, bell, .008); on(b, bell); c, d = Cloth(bell), Cloth(ov); P, S = [], []; h = hem_ring(bell); n_ = len(h["p"])
    for i in range(0, n_, 7): k = np.linspace(0, 1, 22); L = .30 + .12 * ((i * .618) % 1); b0 = h["p"][i]; o = h["n"][i] * [1, 0, 1]; q = b0 + np.outer(k * L, [0, -1, 0]) + np.outer(.014 * np.sin(k * 9 + i) * k + .02 * k, o) + np.outer(.012 * np.cos(k * 8 + i) * k, [o[2], 0, -o[0]]); P.append(tube(q, .0030 * (1.3 - k), 5)[:2]); S.append(np.repeat(.5 + .9 * k, 5))
    arcs = [((k * 45, k * 45), (.04, .60)) for k in range(8)]
    return [b.mesh("bodice", "satin", 0), bell, ov, lights(d, arcs, 2, .0022), d.sew("spots", [(k * 45, .66) for k in range(8)] + [(k * 45 + 22.5, .40) for k in range(8)], lambda q, m, i: [sphere(q + m * .002, .0065 if i < 8 else .0042, 9, 7)], "glow", 2), piping("rim", h, .0050, "glow", 2), finish("strands", *merge(P), "glow", 2, w="hips", sway=np.concatenate(S), morphs={}), W1(1.088, .0080, "glow", 2, .0150), ruffle("top", neckline(b), .022, down=(0, 1, 0), kind="tulle", zone=1, flare=.4)], {"arms": 15, "hide": [torso(.76, 1.24)]}


@garment("trench-top")
def _():
    b = body(climb(lambda x, y, z, a: 1.452 - y, .100, 1.45), 1.150, arms=1.80, off=.0052, relax=8); on(b); P = [np.array([at(s * (.018 + .070 * smooth(1.42, 1.30, y)), y, .0062) for y in np.linspace(1.405, 1.165, 26)]) for s in (1, -1)]; A_ = [np.array([on_arm(t, 90, .0062)[0] for t in np.linspace(.15, 1.72, 40)])]; m = merge([tube(q, .0022, 5)[:2] for q in A_]); D = merge([sphere(on_arm(t, 60, .0060)[0], .0034, 8, 6) for t in np.linspace(.3, 1.65, 10)])
    return [b.mesh("top", "vinyl", 0)] + [piping("hem", l, .0034, "satin", 1) for l in b.loops()] + [sewn("lines", [tube(q, .0024, 5)[:2] for q in P] + [sphere(at(0, y, .0075), r, 11, 8) for y, r in ((1.300, .0072), (1.272, .0056), (1.250, .0044), (1.232, .0034))], "glow", 2)] + pair([finish("arm", *m, "glow", 2, torso=False, arm=1.0), finish("dots", *D, "glow", 2, torso=False, arm=1.0)]), {"hide": [torso(1.18, 1.40), sleeve(-.1, 1.74)]}


@garment("current-trousers")
def _():
    b = wide_legs("trousers", "satin", 1.050, .030, .0075, spread=.085); on(b); P = []
    for s in (1, -1):
        for a in (.6, 1.57, 2.5):
            q = [];
            for y in np.linspace(.94, .06, 34):
                i = np.argsort(np.abs(b.p[:, 1] - y) + 3 * (np.sign(b.base[:, 0]) != s))[:60]; e = b.p[i]; c = e.mean(0); an = np.arctan2((e[:, 0] - c[0]) * s, e[:, 2] - c[2]); q.append(e[np.argmin(np.abs(wrap(an - a)))])
            q = gaussian_filter1d(np.array(q), 1.6, axis=0, mode="nearest"); P.append(q + np.array([s * np.sin(a), 0, np.cos(a)]) * .0040)
    m = merge([tube(q, .0026, 6)[:2] for q in P]); return [b.mesh("trousers", "satin", 0), finish("lights", *m, "glow", 2, torso=False, w=skin_near(m[0], 30, soft=.05))] + [piping("hem", l, .0040, "glow", 2) for l in b.loops() if l["p"][:, 1].mean() < .3] + [W1(1.045, .0130, "velvet", 1, .0130), sewn("clasp", put(shell3(.026), at(0, 1.045, .020), (0, 0, 1)), "glow", 2)], {"hide": [torso(.06, 1.02)]}


@garment("firefly-squid-tights")
def _():
    sh = Shell(below(1.02), legs_only, offset=.0016, relax=1, thick=0); m = leg_marks(np.arange(.10, .46, .040), PI2 / 5, lambda j: [sphere((0, 0, 0), .0030 + .0014 * (j % 3), 8, 6, (1, 1, .5))], .0018); return [sh.mesh("tights", "stocking", 0, hem=False)] + pair([piece("lamps", *m, "glow", 1, w=skin_near(m[0]))]), NO


@garment("lumen-heels")
def _():
    L = Last(off=.0032, point=.012); th, T_ = .50, .016; f = lambda p: .055 - p[:, 1] - .062 * smooth(.03, .10, p @ L.d) + .09 * smooth(.112, .138, p @ L.d); p, t = cut_(L, f); ms = [piece("upper", p, t, "vinyl", 0), piece("sole", *L.sole(lambda u: T_, wide=.003, ytop=.004), "glow", 1), piece("heel", *heel_post(th, T_, .020, .015, L, square=True), "crystal", 1)]; T2 = [np.array([on_shin(.10 + .035 * k + .010 * np.sin(e), e, .0050)[0] for e in np.linspace(0, PI2, 44, endpoint=False)]) for k in range(4)]
    return pair(ms + [piece("rings", *merge([tube(q, .0030, 6, closed=True)[:2] for q in T2]), "glow", 1), piece("back", *tube(np.array([on_shin(y, np.pi, .0050)[0] for y in np.linspace(.055, .205, 14)]), .0040, 6)[:2], "vinyl", 0)]), {"heel": th, "lift": lift_of(th, T_), "hide": []}


@garment("abyss-gloves")
def _():
    sh, ms, ex = gloves(.30, kind="vinyl", trim=("glow", 1, .0030)); P = [tube(np.array([on_arm(t, 60 + 35 * np.sin(t * 7), .0040)[0] for t in np.linspace(.36, 1.66, 60)]), .0022, 5)[:2]] + [sphere(on_arm(t, 60 - 35 * np.sin(t * 7), .0040)[0], .0042, 9, 7) for t in np.linspace(.45, 1.6, 9)]; return ms + pair([finish("lights", *merge(P), "glow", 1, torso=False, arm=1.0)]), ex


@garment("jellyfish-hat")
def _():
    f = lambda a, p: p + np.stack([0 * p[..., 0], .010 * np.cos(a * 9)[:, None] * smooth(.110, .165, np.hypot(p[..., 0], p[..., 2])), 0 * p[..., 0]], -1); ms, g0, g, c, ex = brimmed([[.001, .118], [.060, .110], [.110, .075], [.145, .030]], [[.145, .030], [.166, .004], [.168, -.018], [.150, -.026]], kind="satin", wave=f); P, K = [], []; e = g[:, -1]
    for i in range(0, 120, 10):
        a = i / 120 * PI2; fr = np.cos(a) > .55
        L = .10 if fr else .34; k = np.linspace(0, 1, 26); o = np.array([np.sin(a), 0, np.cos(a)]); q = e[i] + np.outer(-k * L, [0, 1, 0]) + np.outer(.012 * np.sin(k * 10 + i) * k + (.02 * k), o) + np.outer(.012 * np.cos(k * 9 + i) * k, [o[2], 0, -o[0]]); P.append(finish("strand", *tube(q, .0030 * (1.3 - k), 5)[:2], "glow", 1, w="head", torso=False, sway=np.repeat(.6 * k ** 1.3, 5)))
    S = [sphere(g0[int(i * 40) % 96, 6 + 5 * (i % 3)] * 1.0, .0055 + .002 * (i % 2), 9, 7) for i in np.arange(14)]; return ms + P + [H("rim", [tube(g[:, 9], .0034, 7, closed=True)[:2]] + S, "glow", 1)], {**ex, "hat": 1.700}


@garment("light-drop-earrings")
def _():
    return ear([("threads", [tube(np.array([[x, 0, 0], [x * 2.2, -L, 0]]), .0007, 5)[:2] for x, L in ((-.003, .026), (0, .046), (.003, .034))] + [sphere((0, 0, .001), .0034, 9, 7)], "silver", 0), ("lights", [sphere((x * 2.2, -L - .004, 0), r, 11, 9) for x, L, r in ((-.003, .026, .0040), (0, .046, .0056), (.003, .034, .0046))], "glow", 1)])


@garment("lure-pendant")
def _():
    m, c = pendant(.115, .058, kind="silver"); k = np.linspace(0, 1, 16); C_ = [tube(c + np.stack([.016 * np.cos(a) * np.sin(k * np.pi * .95) , -.006 - .044 * k, .016 * np.sin(a) * np.sin(k * np.pi * .95)], 1), .0014, 5)[:2] for a in np.arange(6) * PI2 / 6]; return m + [finish("cage", *merge(C_), "silver", 0), finish("light", *sphere(c + [0, -.029, 0], .0105, 16, 12), "glow", 1)], NO


@garment("jar-of-plankton")
def _():
    g = np.random.default_rng(8); J_ = lathe_([(.0005, -.115), (.034, -.115), (.040, -.108), (.040, -.050), (.030, -.036), (.026, -.030), (.026, -.022)], 34); lid = lathe_([(.029, -.030), (.030, -.012), (.026, -.008), (.0005, -.008)], 30); return slung([("jar", [J_], "crystal", 0), ("lid", [lid, tube(np.stack([.0405 * np.cos(a), 0 * a - .080, .0405 * np.sin(a)], 1), .0022, 6, closed=True)[:2]] and [lid], "silver", 1), ("light", [sphere((np.cos(b) * r, y, np.sin(b) * r), s, 9, 7) for b, r, y, s in zip(g.uniform(0, 6.28, 34), g.uniform(0, .031, 34), g.uniform(-.108, -.052, 34), g.uniform(.0018, .0052, 34))], "glow", 2)], .14, .0018, .034, ("silver", 1)) if False else slung([("jar", [J_], "crystal", 0), ("lid", [lid], "silver", 1), ("light", [sphere((np.cos(b) * r, y, np.sin(b) * r), s, 9, 7) for b, r, y, s in zip(g.uniform(0, 6.28, 34), g.uniform(0, .031, 34), g.uniform(-.108, -.052, 34), g.uniform(.0018, .0052, 34))], "glow", 2)], .14, .0018, .034, ("silver", 1))


@garment("jelly-parasol")
def _():
    n = 8; a = np.linspace(0, PI2, 97); k = np.linspace(0, 1, 14); R = np.outer(1 + .05 * np.cos(a * n), np.sin(k * np.pi / 2) * .200); Y = .60 - .150 * (1 - np.cos(k * np.pi / 2))[None] + .012 * np.outer(np.cos(a * n), k ** 4); P = np.stack([np.sin(a)[:, None] * R, Y + 0 * R, np.cos(a)[:, None] * R], -1); p = P.reshape(-1, 3); t = grid_tris(97, 14); t = t if normals(p, t)[:, 1].mean() > 0 else t[:, ::-1]; M = np.array([[.94, .34, 0], [-.34, .94, 0], [0, 0, 1.0]]); f = lambda Q: [(q @ M, t_) for q, t_ in Q]; S = []
    for i in range(16): j = i * 6; e = P[j, -1]; u = np.linspace(0, 1, 20); L = .16 + .10 * ((i * .618) % 1); S.append(tube(e + np.stack([.010 * np.sin(u * 9 + i) * u, -L * u, .010 * np.cos(u * 8 + i) * u], 1), .0026 * (1.3 - u), 5)[:2])
    return in_hand([("bell", f([(p, t), (p - [0, .0020, 0], t[:, ::-1])]), "tulle", 0), ("lights", f(S + [tube(P[:-1, -1], .0034, 6, closed=True)[:2]] + [tube(P[int(i * 12)], .0014, 5)[:2] for i in range(8)]), "glow", 1), ("rod", f([tube(np.array([[0, -.12, 0], [0, .62, 0]]), .0042, 8)[:2], sphere((0, .625, 0), .010, 10, 8), sphere((0, -.125, 0), .011, 10, 8)]), "silver", 2)], .005, "rod")


@garment("drifting-capelet")
def _():
    ms, c_ = cape(.95, .20, "tulle", 0, 48, ("glow", .0030)); m = ms[0]; G_ = m.p.reshape(80, 30, 3); P, S = [], []
    for i in range(4, 78, 6): k = np.linspace(0, 1, 20); q = G_[i, -1] + np.stack([.012 * np.sin(k * 8 + i) * k, -.42 * k * (.7 + .3 * ((i * .618) % 1)), .012 * np.cos(k * 7 + i) * k], 1); P.append(tube(q, .0026 * (1.3 - k), 5)[:2]); S.append(np.repeat(1.1 + .8 * k, 5))
    return ms + [finish("strands", *merge(P), "glow", 2, w="chest", sway=np.concatenate(S), morphs={}), sewn("clasp", put(shell3(.026), [0, 1.408, at(0, 1.405, .026)[2]], (0, 0, 1)) + [tube(np.array([[s * .010, 1.410, at(0, 1.405, .024)[2]], [s * .045, 1.425, at(.04, 1.42, .014)[2]], [s * .080, 1.448, at(.075, 1.43, .010)[2]]]), .0022, 6)[:2] for s in (1, -1)], "silver", 1, w="chest")], {"hide": []}
