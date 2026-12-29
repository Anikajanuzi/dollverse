"""Monster Academy, part two: Howl Club, Web Couture, Tomb Queen and Phantom Prom."""
from atelier import *
from monster import B, HT, T, W1, at, cut_, fluff, lathe_, leg_marks, stitched, tail_line
from spooky import bat2d, coffin2d, cut, ghost2d, moon2d

MN = lambda r, d=.004: cut(moon2d(r), d)


def circ(r, w, n=30):
    a = np.linspace(0, PI2, n, endpoint=False); return tube(np.stack([r * np.cos(a), r * np.sin(a), 0 * a], 1), w, 7, closed=True)[:2]


def paw(r, d=.005):
    """One big pad and four toes."""
    return [sphere((0, -.18 * r, 0), r * .55, 16, 10, (1.15, .90, d / r * 1.6))] + [sphere((r * x, r * y, 0), r * k, 11, 8, (.85, 1.1, d / r * 2.4)) for x, y, k in ((-.72, .22, .24), (-.27, .66, .26), (.27, .66, .26), (.72, .22, .24))]


def bone(L, r):
    """A cartoon bone lying along x."""
    return [tube(np.array([[-L / 2, 0, 0], [0, 0, 0], [L / 2, 0, 0]]), np.array([r, r * .82, r]), 10)[:2]] + [sphere((s * L / 2, e * r * .95, 0), r * 1.28, 12, 9) for s in (1, -1) for e in (1, -1)]


def fur_ring(lp, count, L, w, zone, r=.010): return tuft_ring(lp, count, L, w, zone, seed=3, r=r)


# ================================================================ HOWL CLUB
@garment("howl-varsity")
def _():
    b = Shell(above(1.045), jacket_open(.010, .028), scoop(.076, .05, .022), arms_to(1.74), offset=lambda x, y, z, a: .0150 + .010 * smooth(.2, 1.3, a) * smooth(1.76, 1.6, a), relax=20, thick=.005, bridge=60).drape(.04, gravity=.7, frames=18, bend=3.0, stiff=16, gap=.011); on(b); big = max(b.loops(), key=lambda l: len(l["p"])); ms = [b.mesh("body", "wool", 0), piping("edge", big, .0078, "knit", 1)] + [piping("cuff", l, .0110, "knit", 1) for l in sleeves_of(b)]
    g = lambda x, y: at(x, y, .021); return ms + [sewn("moon", put([sphere((0, 0, 0), .028, 24, 12, (1, 1, .10))], g(.068, 1.262), (.35, 0, 1)), "satin", 2), sewn("paw", put(paw(.018, .003), g(.068, 1.262) + [.002, 0, .004], (.35, 0, 1)), "wool", 1), sewn("patch", put([pillow(star2(.018), .003, 4)], g(-.070, 1.290), (-.35, 0, 1)), "satin", 2), buttons([.022] * 4, [1.225, 1.180, 1.135, 1.090], .0062, .022, "silver", 2)], {"hide": [sleeve(.05, 1.68), {"y": [1.09, 1.33], "arm": [-9, .05], "back": 1}]}


@garment("moonlit-crop-tee")
def _():
    b = body(climb(scoop(.100, .046, .022), .106), 1.170, arms=.55, off=.0095, loose=True, fit=.06); on(b); g = lambda x, y: at(x, y, .0115); pines = [cut(np.array([[-.010, 0], [.010, 0], [.003, .012], [.008, .012], [0, .034], [-.008, .012], [-.003, .012]]) * k, .0022) for k in (1.0, .8, 1.1)]
    return [b.mesh("tee", "cotton", 0), piping("neck", neckline(b), .0040, "knit", 1)] + [piping("hem", l, .0034, "knit", 1) for l in b.loops() if l["p"][:, 1].mean() < 1.22 or l["arm"].mean() > .3] + [sewn("moon", put([sphere((0, 0, 0), .043, 30, 12, (1, 1, .08))], g(0, 1.270), (0, 0, 1)), "satin", 2), sewn("wolf", put([cut(np.array([[-.030, -.030], [-.022, -.006], [-.016, .006], [-.013, .020], [-.007, .012], [.000, .016], [.010, .036], [.013, .033], [.008, .018], [.007, .004], [.014, -.010], [.018, -.030]]), .003)] + shift([pines[0]], (.028, -.034, 0)) + shift([pines[1]], (-.036, -.032, 0)), g(0, 1.270) + [0, 0, .003], (0, 0, 1)), "cotton", 1)], {"hide": [torso(1.21, 1.35), sleeve(.05, .42)]}


@garment("clawed-jeans")
def _():
    b = pants("jeans", "denim", 1.050, .055, .0070, flare=.006, knee=.5, baggy=.006); on(b); X = []
    for s, y0, x0 in ((1, .74, .055), (-1, .60, -.050), (1, .36, .060)):
        for j in range(4):
            q = np.array([at(x0 + .0125 * (j - 1.5) + .012 * u, y0 + .030 - .060 * u, .0075) for u in np.linspace(-.35, 1.2, 9)]); q = q[np.isfinite(q).all(1)]
            if len(q) > 3: X.append(tube(q, .0036 * np.sin(np.linspace(.25, np.pi - .15, len(q))), 6, flat=.4)[:2])
    m = merge(X); return [b.mesh("jeans", "denim", 0)] + belt(1.042, .0120, "leather", 1, .0125) + [finish("claws", *m, "wool", 2, torso=False, w=skin_near(m[0], 20, soft=.04))] + [piping("cuff", l, .0060, "denim", 0) for l in b.loops() if l["p"][:, 1].mean() < .2], {"hide": [torso(.10, 1.02)]}


@garment("fur-hem-skirt")
def _():
    sk = skirt("skirt", "wool", 1.060, .745, .065, folds=7, fold=.010, rows=18, n=168, zone=0, power=.9, legs=.65, clear=.010, sway=.35); on(sk); c = Cloth(sk); return [sk] + belt(1.056, .0120, "leather", 1, .0150) + fur_ring(hem_ring(sk), 900, .034, .0052, 1) + [c.sew("paws", [(22, .34), (30, .62), (14, .80)], lambda q, m, i: put(paw(.014, .003), q + m * .001, m, roll=.3), "satin", 2), sewn("chain", [tube(np.array([at(-.020 - .075 * u, 1.045 - .085 * np.sin(u * np.pi), .017) for u in np.linspace(0, 1, 26)]), .0018, 6)[:2]], "silver", 2)], {"arms": 6, "hide": [torso(.80, 1.03)]}


@garment("moon-hoodie-dress")
def _():
    b = jumper("knit", scoop(.088, .040, .026), .900, 1.80, .0125, 0, (.0085, 1), vol=.012)
    ms, ex = b[-2], b[-1]; on(*[m for m in ms if len(m.p) > 3000][:1]); g = lambda x, y: at(x, y, .006); a = np.linspace(.55, PI2 - .55, 40); v = np.linspace(0, 1, 12); R_ = []
    for k in v: rr = .078 + .040 * np.sin(k * np.pi) + .010 * k; bk = np.maximum(-np.cos(a), 0); R_.append(np.stack([rr * np.sin(a) * 1.05, 1.462 - .010 * k + .030 * np.sin(k * np.pi) - .085 * k * bk ** 1.5, rr * np.cos(a) * .92 - .012 - .050 * bk * np.sin(k * np.pi)], 1))
    P = np.stack(R_, 1).reshape(-1, 3); t = grid_tris(40, 12); o = P * [1, 0, 1]; t = t if (normals(P, t) * o).sum() > 0 else t[:, ::-1]; w = bone_mix(len(P), chest=.9, neck=.1)
    return ms + [finish("hood", P, t, "knit", 0, w=w), finish("hoodin", P - normals(P, t) * .003, t[:, ::-1], "knit", 1, w=w), sewn("cords", [tube(np.array([g(s * .022 + .003 * np.sin(u * 5), 1.418 - .11 * u) + [0, 0, .003] for u in np.linspace(0, 1, 14)]), .0026, 6)[:2] for s in (1, -1)] + [sphere(g(s * .020, 1.305) + [0, 0, .004], .0065, 9, 7) for s in (1, -1)], "satin", 2), sewn("moon", put([MN(.055, .004)], g(-.006, 1.215), (0, 0, 1)), "satin", 2), sewn("stars", [q for x, y, r in ((.045, 1.240, .013), (.030, 1.185, .009), (.062, 1.195, .007)) for q in put([facet(star2(r), .003)], g(x, y), (0, 0, 1))], "satin", 2), sewn("pocket", [tube(np.array([g(x, y) for x, y in zip(np.interp(np.linspace(0, 1, 40), [0, .22, .78, 1], [-.082, -.052, .052, .082]), np.interp(np.linspace(0, 1, 40), [0, .22, .78, 1], [1.000, 1.078, 1.078, 1.000]))]), .0022, 5)[:2]], "knit", 1)], ex


@garment("paw-boots")
def _():
    L, ms, ex, r_ = boot("velvet", 0, .245, .16, .022, (.034, .036), ("leather", 1), .002, .010, cuff=(.0060, "velvet", 1)); g = np.random.default_rng(2); F = []
    for i in range(420): y = g.uniform(.205, .262); q, d = on_shin(y, g.uniform(0, PI2), .017); e = np.linspace(0, 1, 5)[:, None]; v = d * .7 + np.array([g.normal(0, .3), g.uniform(-.8, .5), g.normal(0, .3)]); F.append(tube(q + v / np.linalg.norm(v) * .030 * e, .0050 * np.sin(np.pi * np.clip(.15 + .83 * e[:, 0], 0, 1)), 4, flat=.5)[:2])
    C = [tube(np.array([toe_at(L, u - .10 * abs(x), .022, x), toe_at(L, u + .012 - .10 * abs(x), .024, x), toe_at(L, u + .020 - .10 * abs(x), .008, x)]), np.array([.0066, .0048, .0005]), 8)[:2] for x in (-.022, 0, .022) for u in [.190]]
    return pair(ms + [piece("fur", *merge(F), "velvet", 1), piece("claws", *merge(C), "pearl", 2)]), ex


@garment("fluffy-warmers")
def _():
    sh = Shell(below(.46), above(.10), legs_only, offset=lambda x, y, z, a: .0125 + .006 * np.sin(y * 70), relax=8, thick=.004); return [sh.mesh("warmers", "velvet", 0), tufts(sh, 2100, .028, .0050, seed=6, stand=.50)] + [piping("edge", l, .0062, "knit", 1) for l in sh.loops() if len(l["p"]) > 14], {"hide": [torso(.15, .41)]}


@garment("paw-mitts")
def _():
    sh = Shell(lambda x, y, z, a: a - 1.55, offset=.0052, relax=6, thick=.002); L = J("handL") * .35 + J("middle1L") * .65; up = np.array([.3, .95, .1]); p0 = L + up / np.linalg.norm(up) * .020
    m = merge(put(paw(.018, .004), L + np.array([.35, .90, .05]) * .0240, (.42, .9, .05), up=(1, -.4, 0))); return [sh.mesh("mitts", "velvet", 0)] + [q for l in sh.loops() if len(l["p"]) > 12 for q in fur_ring(l, 260, .026, .0044, 1, r=.008)] + pair([finish("pads", *m, "satin", 2, w=skin_near(m[0], 20, soft=.03), torso=False)]), {"hide": [sleeve(1.64, 9)]}


@garment("moon-tag-collar")
def _():
    on(); q, n = collar(1.490, .0045); c = q[0]; S = [gem(q[i] + n[i] * .003, .0050, 4, .9, n[i]) for i in range(0, len(q), 7) if abs(i) > 4]; return [finish("band", *tube(q, .0105, 8, closed=True, flat=.25, up=n)[:2], "leather", 0, w="neck"), finish("studs", *merge(S), "silver", 1, w="neck"), finish("tag", *merge(shift([circ(.0062, .0012)], c + [0, -.016, .004]) + shift([MN(.020, .003)], c + [0, -.040, .005])), "glow", 2, w="neck")], NO


@garment("bone-clip")
def _():
    c, n = on_hair(.80, .55, .026); return [H("bone", put(bone(.054, .0068), c, n, roll=.5), "pearl", 0), H("bow", put(bow(.036, .022, .0), c + n * .009, n, roll=.5), "satin", 1)], NO


@garment("bone-earrings")
def _():
    return ear([("bones", shift([(p @ np.array([[0, 1.0, 0], [1.0, 0, 0], [0, 0, 1.0]]), np.asarray(t)[:, ::-1]) for p, t in bone(.026, .0032)], (0, -.024, 0)), "pearl", 0), ("moons", shift([MN(.0070, .002)], (0, -.001, .001)), "silver", 1)])


@garment("pup-backpack")
def _():
    y0 = 1.235; z0 = -ray(np.array([0, y0, 0]), np.array([0, 0, -1.0])); c = np.array([0, y0, z0 - .052]); g = lambda P: [(p * [1, 1, -1] + c, np.asarray(t)[:, ::-1]) for p, t in P]; e = [pillow(np.array([[-.022, 0], [.022, 0], [.004, .050], [-.004, .050]]), .010, 5)]
    F = [boxy((.078, .078, .042), (0, 0, 0), .75), sphere((0, -.022, .042), .034, 16, 11, (1.1, .8, .7))] + shift(turn(e, -.28), (.050, .062, 0)) + shift(turn(e, .28), (-.050, .062, 0)); E_ = [sphere((s * .030, .014, .040), .0095, 11, 8, (1, 1.1, .6)) for s in (1, -1)] + [sphere((0, -.010, .066), .0095, 11, 8, (1.3, .9, .7))] + [tube(np.array([[0, -.018, .067], [s * .008, -.030, .065], [s * .018, -.026, .061]]), .0014, 5)[:2] for s in (1, -1)]; I_ = shift(turn([pillow(np.array([[-.012, 0], [.012, 0], [.002, .030], [-.002, .030]]), .004, 4)], -.28), (.052, .070, .009)) + shift(turn([pillow(np.array([[-.012, 0], [.012, 0], [.002, .030], [-.002, .030]]), .004, 4)], .28), (-.052, .070, .009)) + [sphere((s * .048, -.008, .036), .011, 10, 7, (1, .7, .5)) for s in (1, -1)]
    st = [tube(gaussian_filter1d(np.array([[s * .072, 1.420, on_front(s * .07, 1.40, .014)[2] - .055], [s * .092, 1.395, .035], [s * .102, 1.330, .070], [s * .118, 1.240, .035], [s * .110, 1.190, -.050], [s * .060, 1.190, z0 - .02]]).repeat(5, 0), 2.5, axis=0, mode="nearest"), .0072, 8, flat=.4)[:2] for s in (1, -1)]; return [finish("fur", *merge(g(F)), "velvet", 0, w="chest"), finish("lining", *merge(g(I_) + st), "satin", 1, w="chest"), finish("face", *merge(g(E_)), "vinyl", 2, w="chest")], NO


# ================================================================ WEB COUTURE
def webbed(c, name, spokes, vs, zone, r=.0017, kind="silver", sag=.055):
    """A web spun round a skirt: spokes down, threads sagging between them."""
    A = [(np.full(20, d), np.linspace(vs[0] * .6, 1.0, 20)) for d in spokes]; e = list(spokes) + [spokes[0] + 360]
    for v in vs: A.append((np.concatenate([np.linspace(e[i], e[i + 1], 12)[:-1] for i in range(len(spokes))]), np.concatenate([v - sag * np.sin(np.linspace(0, np.pi, 12))[:-1] for _ in range(len(spokes))])))
    return c.lines(name, A, r, kind, zone)


def spin(r, n=8, rings=4, w=.0012, sag=.16):
    """A small round web in its own frame."""
    A = np.arange(n) * PI2 / n + .2; O = [tube(np.array([[0, 0, 0], [np.cos(a) * r, np.sin(a) * r, 0]]), w, 5)[:2] for a in A]
    for k in range(1, rings + 1):
        rr = r * (k / (rings + .25)) ** 1.1; O.append(tube(np.concatenate([np.stack([np.cos(u) * rr * s, np.sin(u) * rr * s, 0 * u], 1) for a in A for u in [np.linspace(a, a + PI2 / n, 6)[:-1]] for s in [(1 - sag * np.sin(np.linspace(0, np.pi, 6)[:-1]))]]), w * .85, 5, closed=True)[:2])
    return O


def spidey(s=1.0):
    P = [sphere((0, 0, .004 * s), .0085 * s, 13, 9, (1, 1.2, .8)), sphere((0, .0120 * s, .004 * s), .0052 * s, 11, 8)]
    for g in (1, -1):
        for i in range(4): y = (i - 1.2) * .0050 * s; P.append(tube(np.array([[g * .003 * s, y * .5, .004 * s], [g * .012 * s, y + .006 * s, .010 * s], [g * .019 * s, y * 2.1 - .002 * s, 0]]), .0010 * s, 5)[:2])
    return P


@garment("spider-silk-gown")
def _():
    b = body(halter(.118, .20, .27, 1.16), 1.050, off=.0064, bridge=50); sk = skirt("skirt", "velvet", 1.075, .016, .210, folds=9, fold=.034, power=2.4, rows=36, n=180, zone=0, legs=.55, clear=.0082, sway=.7); reshape(sk, lambda a, y: (y, 1 - .10 * smooth(.85, .55, y) * smooth(.14, .45, y) + .34 * smooth(.30, 0, y) * (np.cos(a) < 0) * np.cos(a) ** 2)); on(b, sk); c = Cloth(sk)
    ms = [b.mesh("bodice", "velvet", 0), sk] + edges(b, .0024, "satin", 1); ms += [webbed(c, "web", [k * 30 for k in range(12)], (.62, .72, .81, .89, .96), 2, .0019), c.sew("dew", scatter(40, .60, .97, 3), lambda q, m, i: [gem(q + m * .004, .0052, 6, .7, m)], "gem", 1), sewn("spider", put(spidey(2.1), at(0, 1.150, .010), (0, 0, 1)), "gem", 1), sewn("thread", [tube(np.array([at(0, y, .011) for y in np.linspace(1.180, 1.275, 12)]), .0010, 5)[:2]], "silver", 2)]; return ms, {"arms": 12, "hide": [torso(.10, 1.14)]}


@garment("widow-top")
def _():
    b = body(one_shoulder(1.318), 1.085, dip=.03, off=.0064); sl = Shell(lambda x, y, z, a: a - .06, arms_to(1.80), side(1), offset=.0040, relax=4, thick=0); on(b); ms = [b.mesh("top", "satin", 0), sl.mesh("sleeve", "lace", 1)] + edges(b, .0030, "satin", 1); o = put(spin(.075, 9, 5, .0013), (0, 0, 0), (0, 0, 1)); W_ = []
    for p, t in o: q = np.array([at(np.clip(.045 + x, -.10, .115), 1.245 + y, .0085) for x, y, _z in p]); z = np.nanmedian(q[:, 2]); q[~np.isfinite(q)] = z; W_.append((q, t))
    return ms + [sewn("web", W_, "silver", 2), sewn("spider", put(spidey(1.5), at(-.050, 1.175, .011), (-.3, 0, 1)), "gem", 1)], {"hide": [torso(1.12, 1.27)]}


@garment("spun-skirt")
def _():
    un = skirt("slip", "satin", 1.075, .620, .060, folds=5, fold=.008, rows=20, n=160, zone=0, power=.9, legs=.65, clear=.008, sway=.4); sk = skirt("tulle", "tulle", 1.085, .420, .200, folds=13, fold=.024, rows=26, n=180, zone=1, power=.8, legs=.45, clear=.016, sway=.8, lift=lambda a, t: .22 * t ** 1.5 * np.clip(np.cos(a), 0, 1) ** 2); on(un, sk); c = Cloth(sk); return [un, sk, W1(1.080, .0110, "velvet", 0, .0170), webbed(c, "web", [k * 36 for k in range(10)], (.30, .46, .61, .75, .88, .985), 2, .0016), c.sew("spiders", [(40, .55), (150, .70), (-60, .80)], lambda q, m, i: put(spidey(1.5), q + m * .003, m, roll=i), "gem", 0)], {"arms": 12, "hide": [torso(.72, 1.05)]}


@garment("silk-web-cape")
def _():
    ms, _c = cape(.42, .24, "lace", 0, 52, ("silver", .0026), lining=False); return ms + [sewn("clasp", put(spidey(2.2), [0, 1.405, at(0, 1.405, .026)[2]], (0, 0, 1)), "gem", 1, w="chest"), sewn("cord", [tube(np.array([[s * .010, 1.405, at(0, 1.405, .024)[2]], [s * .045, 1.422, at(.04, 1.42, .014)[2]], [s * .080, 1.448, at(.075, 1.43, .010)[2]]]), .0020, 6)[:2] for s in (1, -1)], "silver", 2, w="chest")], {"hide": []}


@garment("spinner-gloves")
def _():
    sh, ms, ex = gloves(.62, kind="lace", trim=("silver", 1, .0022)); P = []
    for t in (.72, .95, 1.18, 1.41): P.append(tube(np.array([on_arm(t + .035 * abs(np.sin(np.radians(a) * 3)), a, .0040)[0] for a in np.linspace(0, 360, 60, endpoint=False)]), .0013, 5, closed=True)[:2])
    for a in range(0, 360, 60): P.append(tube(np.array([on_arm(t, a, .0040)[0] for t in np.linspace(.66, 1.50, 24)]), .0011, 5)[:2])
    m = merge(P); s = merge(put(spidey(1.5), *on_arm(1.06, 60, .006))); return ms + pair([finish("web", *m, "silver", 1, torso=False, arm=1.0), finish("spider", *s, "gem", 2, torso=False, arm=1.0)]), ex


@garment("eight-eyed-heels")
def _():
    L = Last(off=.0032, point=.016); th, T_ = .56, .010; f = lambda p: .055 - p[:, 1] - .062 * smooth(.03, .10, p @ L.d) + .09 * smooth(.120, .146, p @ L.d); p, t = cut_(L, f); h = heel_post(th, T_, .016, .0052, L); ms = [piece("upper", p, t, "satin", 0), piece("sole", *L.sole(lambda u: T_, wide=.002, ytop=.004), "leather", 1), piece("heel", *h, "satin", 0)]; ey = [sphere((x, y, .003), r, 9, 7, (1, 1, .7)) for x, y, r in ((-.0055, 0, .0050), (.0055, 0, .0050), (-.0140, .003, .0036), (.0140, .003, .0036), (-.004, .009, .0030), (.004, .009, .0030), (-.011, .011, .0024), (.011, .011, .0024))]
    q = np.array([on_shin(.112 + .006 * np.cos(k), k, .0040)[0] for k in np.linspace(0, PI2, 40, endpoint=False)]); return pair(ms + [piece("eyes", *on_toe(L, ey, .112, .052), "gem", 2), piece("strap", *tube(q, .0030, 7, closed=True)[:2], "satin", 0)]), {"heel": th, "lift": lift_of(th, T_), "hide": []}


@garment("web-tights")
def _():
    sh = Shell(below(1.02), legs_only, offset=.0016, relax=1, thick=0); P = []
    for a in np.arange(0, PI2, PI2 / 6): P.append(tube(np.array([on_shin(y, a, .0026)[0] for y in np.linspace(.09, .47, 22)]), .0010, 4)[:2])
    for y in np.linspace(.12, .46, 7): P.append(tube(np.array([on_shin(y + .012 * abs(np.sin(a * 3)), a, .0026)[0] for a in np.linspace(0, PI2, 60, endpoint=False)]), .0010, 4, closed=True)[:2])
    m = merge(P); return [sh.mesh("tights", "stocking", 0, hem=False)] + pair([piece("web", *m, "satin", 1, w=skin_near(m[0]))]), NO


@garment("spider-tiara")
def _():
    P, a, p, top, out, ax = crown_of(lambda a: .012 + .040 * np.exp(-(a / .55) ** 2) + .008 * np.abs(np.cos(a * 6)), arc=1.35, wire=.0024); S = []; c = p[48] + ax * .034 + out[48] * .006; P += put(spin(.026, 8, 3, .0010), c, out[48]); S += put(spidey(1.3), c + out[48] * .004, out[48]); S += [gem(top[i] + ax * .005, .0046, 8, .7, out[i]) for i in (20, 28, 36, 60, 68, 76)]
    for i in range(6, 92, 6): P.append(tube(np.array([p[i], top[i]]), .0011, 5)[:2])
    return [H("metal", P, "silver", 0), H("stones", S, "gem", 1)], NO


@garment("dangling-spiders")
def _():
    return ear([("thread", [tube(np.array([[0, 0, 0], [0, -.040, 0]]), .0006, 5)[:2]], "silver", 0), ("spiders", shift(turn(spidey(.85), np.pi), (0, -.046, 0)), "gem", 1)])


@garment("web-parasol")
def _():
    n = 8; a = np.linspace(0, PI2, 97); k = np.linspace(0, 1, 12); R = np.outer(1 - .10 * np.abs(np.sin(a * n / 2)), k * .235); Y = .56 - .105 * k[None] ** 2 + 0 * R; P = np.stack([np.sin(a)[:, None] * R, Y, np.cos(a)[:, None] * R], -1); p = P.reshape(-1, 3); t = grid_tris(97, 12); t = t if normals(p, t)[:, 1].mean() > 0 else t[:, ::-1]; ribs = [tube(P[int(i * 96 / n)] + [0, .001, 0], .0018, 5)[:2] for i in range(n)] + [tube(P[:-1, j] + [0, .0012, 0], .0012, 5, closed=True)[:2] for j in (3, 5, 7, 9, 11)]; hk = np.linspace(0, np.pi * 1.1, 14); rod = [tube(np.array([[0, -.10, 0], [0, .59, 0]]), .0040, 8)[:2], tube(np.stack([.018 - .018 * np.cos(hk), -.10 - .018 * np.sin(hk), 0 * hk], 1), .0048, 8)[:2]]; M = np.array([[.94, .34, 0], [-.34, .94, 0], [0, 0, 1.0]]); f = lambda Q: [(q @ M, t_) for q, t_ in Q]
    return in_hand([("canopy", f([(p, t), (p - [0, .0015, 0], t[:, ::-1])]), "tulle", 0), ("web", f(ribs), "silver", 1), ("rod", f(rod + shift(spidey(1.5), (.09, .42, .10)) + [tube(np.array([[.09, .43, .10], [.09, .535, .10]]), .0006, 4)[:2]]), "leather", 2)], .005, "rod")


@garment("web-collar")
def _():
    G_, S = [], []; rows = [ring_points(lambda a, d=d: 1.476 - d * (.55 + .45 * (np.cos(a) + 1) / 2) - .010 * np.abs(np.sin(a * 6)) * (d > .02), 144, off=.0050, zc=-.004)[0] for d in (.006, .032, .058, .086)]; G_ += [tube(q, .0013, 5, closed=True)[:2] for q in rows]; n = ring_points(lambda a: 1.40, 144, off=.0050, zc=-.004)[1]
    for i in range(0, 144, 12): G_.append(tube(np.array([r[i] for r in rows]), .0012, 5)[:2]); S.append(gem(rows[-1][i] + [0, -.006, .002], .0048, 8, .7, n[i]))
    return [finish("web", *merge(G_), "silver", 0), finish("drops", *merge(S), "gem", 1)], NO


@garment("web-purse")
def _():
    a = np.linspace(0, PI2, 65)[:-1]; o = np.stack([np.sin(a), np.cos(a)], 1) * (.066 * (1 - .10 * np.abs(np.sin(4 * a))))[:, None]; c = (0, -.072, 0); return slung([("bag", shift([pillow(o, .022, 6)], c), "velvet", 0), ("web", shift(spin(.060, 8, 4, .0015), (0, -.072, .0215)) + shift([tube(np.c_[o, 0 * o[:, 0]], .0028, 6, closed=True)[:2]], c), "silver", 1), ("spider", shift(spidey(1.5), (.012, -.080, .024)), "gem", 2)], .13, .0018, .030, ("silver", 1))


# ================================================================ TOMB QUEEN
def wraps(ys, r=.0100, off=.0085, kind="cotton", zone=0, seed=0):
    """Linen strips wound round the body, never quite level."""
    P = [];
    for i, y in enumerate(ys): t = .012 * np.sin(i * 2.3 + seed); q, n = ring_points(lambda a, y=y, t=t: y + t * np.sin(a + i), 120, off=off + .0012 * (i % 2)); P.append(tube(q, r, 7, closed=True, flat=.20, up=n)[:2])
    return finish("wraps", *merge(P), kind, zone)


@garment("bandage-gown")
def _():
    b = body(square(1.312, .080, 1.36), 1.050, off=.0062); sk = skirt("skirt", "cotton", 1.070, .020, .120, folds=7, fold=.022, power=1.8, rows=36, n=170, zone=0, legs=.55, clear=.018, sway=.6, lift=lambda a, t: .62 * smooth(.45, 1, t) * np.exp(-((((a + np.pi) % PI2) - np.pi - .45) / .34) ** 2)); on(b, sk); c = Cloth(sk); q, n = ring_points(lambda a: 1.072 - .020 * np.cos(a), 150, off=.0245)
    ms = [b.mesh("bodice", "cotton", 0), sk, wraps(np.arange(1.105, 1.300, .026), .0135, .0092), c.lines("wrapped", [(np.linspace(0, 360, 180), v + .035 * np.sin(np.radians(np.linspace(0, 360, 180)) + v * 20)) for v in np.arange(.10, .92, .085)], .0075, "cotton", 0, flat=.22), finish("girdle", *tube(q, .0150, 10, closed=True, flat=.25, up=n)[:2], "gold", 1), piping("neck", neckline(b), .0044, "gold", 1), piping("hem", hem_ring(sk), .0036, "gold", 1)]
    P = np.asarray(sk.p); front = lambda x, y: P[(np.abs(P[:, 0] - x) < .040) & (np.abs(P[:, 1] - y) < .030), 2].max()  # the sash hangs on the skirt, not on the body under it
    ys = np.linspace(1.062, .820, 16); W = np.linspace(-.030, .030, 5); zs = np.maximum.accumulate([max(front(-.018 + x, y) for x in W) for y in ys]) + .012; G = np.array([[[-.018 + x, y, z] for x in W] for y, z in zip(ys, zs)]).reshape(-1, 3); T = grid_tris(16, 5); sash = [(np.r_[G, G - [0, 0, .0025]], np.r_[T, T[:, ::-1] + len(G)])]
    ms += [sewn("panel", sash, "satin", 2), sewn("scarab", put(scarab(1.35), q[0] + n[0] * .010, n[0]), "gem", 2), sewn("bars", [tube(np.array([[-.018 + x, y, np.interp(-y, -ys, zs) + .001] for x in (-.031, 0, .031)]), .0028, 5)[:2] for y in (.835, .870, .905, .940, .975)], "gold", 1)]
    from scipy.spatial import cKDTree
    for m in ms:  # sash and bars move with the cloth they lie on
        if m.name in ("panel", "bars"):
            k = cKDTree(P).query(m.p)[1]; m.w = np.asarray(sk.w)[k]
            for q in ("attrs", "morphs"): setattr(m, q, {n: np.asarray(v)[k] for n, v in (getattr(sk, q) or {}).items()})
    return ms, {"arms": 10, "hide": [torso(.672, 1.28)]}


def scarab(s=1.0):
    P = [sphere((0, 0, .003 * s), .0155 * s, 18, 12, (1, 1.25, .55)), sphere((0, .0200 * s, .003 * s), .0095 * s, 13, 9, (1.2, .8, .6))]
    for g in (1, -1): P += [tube(np.array([[g * .010 * s, y, .002 * s], [g * .020 * s, y + .005 * s * k, .003 * s], [g * .024 * s, y + .014 * s * k, 0]]), .0018 * s, 5)[:2] for y, k in ((.010 * s, 1), (0, -.3), (-.010 * s, -1))]
    return P


def feathers2(s, n=7, L=.05):
    """One spread wing of long plates, for jewels."""
    return [tube(np.array([[s * .012, 0, 0], [s * (.012 + L * .5 * np.cos(a)), L * .5 * np.sin(a) + .006, .002], [s * (.012 + L * k * np.cos(a)), L * k * np.sin(a), 0]]), np.array([.0030, .0046, .0022]), 6, flat=.35, up=np.tile([0, 0, 1.0], (3, 1)))[:2] for i in range(n) for a, k in [(-.35 + 1.05 * i / (n - 1), 1 - .06 * abs(i - 3))]]


@garment("gilded-wrap-top")
def _():
    b = body(halter(.105, .10, .24, 1.22), 1.160, off=.0062, bridge=40); on(b); return [b.mesh("top", "satin", 0)] + edges(b, .0032, "gold", 1, 1.0) + [wraps((1.180, 1.204, 1.228), .0125, .0095, "satin", 0), sewn("wings", put(feathers2(1, 7, .062) + feathers2(-1, 7, .062), at(0, 1.262, .012), (0, 0, 1)), "gold", 1), sewn("scarab", put(scarab(.9), at(0, 1.262, .013), (0, 0, 1)), "gem", 2)], {"hide": [torso(1.19, 1.27)]}


@garment("nile-linen-skirt")
def _():
    sk = pleats("skirt", "cotton", 1.055, .130, .130, 0, 30, .011, rows=30, clear=.009, legs=.6, power=1.1); on(sk); c = Cloth(sk); q, n = ring_points(lambda a: 1.052 - .010 * np.cos(a), 150, off=.0145); return [sk, finish("girdle", *tube(q, .0165, 10, closed=True, flat=.22, up=n)[:2], "gold", 1), c.lines("bands", [(np.linspace(0, 360, 240), np.full(240, v)) for v in (.925, .965)], .0034, "gold", 1), sewn("panel", [boxy((.030, .170, .0032), at(0, .865, .010), .10)], "satin", 2), sewn("rungs", [tube(np.array([at(x, y, .0150) for x in (-.030, 0, .030)]), .0026, 5)[:2] for y in np.arange(.715, 1.03, .045)] + put(scarab(1.3), q[0] + n[0] * .010, n[0]), "gold", 1)], {"arms": 8, "hide": [torso(.22, 1.03)]}


@garment("sun-disc-collar")
def _():
    ms = []; R_ = [ring_points(lambda a, d=d: 1.474 - d * (.55 + .45 * (np.cos(a) + 1) / 2), 160, off=.0060 + .0004 * i, zc=-.004) for i, d in enumerate((.004, .024, .044, .064, .084))]
    for i, (q, n) in enumerate(R_[:-1]): m = (q + R_[i + 1][0]) / 2; ms.append(finish("band", *tube(m, .0088, 7, closed=True, flat=.22, up=n)[:2], ("gem", "gold", "gem", "gold")[i], (1, 0, 2, 0)[i]))
    q, n = R_[-1]; D = []
    for i in range(0, 160, 5): D.append(tube(np.array([q[i], q[i] + [0, -.012, .001], q[i] + [0, -.018, .001]]), np.array([.0020, .0038, .0008]), 6)[:2])
    return ms + [finish("drops", *merge(D), "gold", 0)] + [finish("wire", *merge([tube(q_, .0016, 5, closed=True)[:2] for q_, _n in R_]), "gold", 0)], NO


@garment("asp-crown")
def _():
    P, a, p, top, out, ax = crown_of(lambda a: 0 * a + .020, base=(.74, .022), arc=1.7, wire=.0034); c = p[48] + out[48] * .004; k = np.linspace(0, 1, 40); s = c + np.outer(k, ax) * .075 + np.outer(.020 * np.sin(k * 5.2) + .010 * k, out[48]); P.append(tube(s, .0062 * (1 - .15 * k), 9)[:2]); hd = s[-1]; P += [sphere(hd + out[48] * .006, .0095, 13, 9, (1, .8, 1.35))]; S = put([sphere((0, 0, 0), .020, 16, 10, (1, 1.25, .28))], s[27] - out[48] * .002, out[48]) + [gem(p[i] * .5 + top[i] * .5 + out[i] * .003, .0066, 4, .6, out[i]) for i in range(8, 90, 8) if i != 48]; E_ = [sphere(hd + out[48] * .012 + np.array([g * .005, .004, 0]), .0022, 7, 5) for g in (1, -1)] + put([sphere((0, 0, 0), .012, 16, 10, (1, 1, .4))], hd + ax * .020, out[48])
    return [H("metal", P, "gold", 0), H("hood", S, "gem", 1), H("sun", E_, "gem", 2)], NO


@garment("scarab-sandals")
def _():
    L = Last(off=.0030, toe=.006); th, T_ = .30, .016; ms = [piece("sole", *L.sole(lambda u: T_, wide=.0030, ytop=.003), "leather", 1), piece("heel", *heel_post(th, T_, .024, .020, L, square=True), "gold", 0)]; S = []
    for u in (.075, .105, .135): r = over_foot(L, u, .0050); S.append((r.p, r.t) if hasattr(r, "p") else r)
    W_ = [tube(np.array([on_shin(.080 + .26 * u, ph + tw * u * PI2 * 1.5, .0036)[0] for u in np.linspace(0, 1, 70)]), .0040, 6, flat=.3, up=np.array([on_shin(.080 + .26 * u, ph + tw * u * PI2 * 1.5, 0)[1] for u in np.linspace(0, 1, 70)]))[:2] for ph, tw in ((0, 1), (np.pi, -1))] + [tube(np.array([on_shin(.345, k, .0040)[0] for k in np.linspace(0, PI2, 40, endpoint=False)]), .0055, 7, closed=True, flat=.4)[:2]]
    return pair(ms + [piece("straps", *merge(S + W_), "gold", 0), piece("scarab", *on_toe(L, scarab(.95), .106, .056), "gem", 2)]), {"heel": th, "lift": lift_of(th, T_), "hide": []}


@garment("linen-arm-wraps")
def _():
    P = [];
    for i, t in enumerate(np.arange(.62, 1.80, .085)): P.append(tube(np.array([on_arm(t + .050 * np.sin(np.radians(a + i * 100)), a, .0042 + .0010 * (i % 2))[0] for a in np.linspace(0, 360, 50, endpoint=False)]), .0105, 6, closed=True, flat=.18, up=np.array([on_arm(t, a, 0)[1] for a in np.linspace(0, 360, 50, endpoint=False)]))[:2])
    e = on_arm(.70, 200, .006)[0]; k = np.linspace(0, 1, 14); tl = tube(e + np.stack([.010 * np.sin(k * 6), -.13 * k, -.020 * k], 1), .0080 * (1 - .3 * k), 6, flat=.2)[:2]; g = [tube(np.array([on_arm(t, a, .0085)[0] for a in np.linspace(0, 360, 50, endpoint=False)]), .0030, 7, closed=True)[:2] for t in (.60, 1.80)]; return pair([finish("linen", *merge(P + [tl]), "cotton", 0, torso=False, arm=1.0), finish("bangles", *merge(g), "gold", 1, torso=False, arm=1.0)]), NO


@garment("scarab-earrings")
def _():
    return ear([("rings", shift([circ(.013, .0016)], (0, -.016, 0)), "gold", 0), ("scarabs", shift(scarab(.62), (0, -.040, .001)), "gem", 1)])


@garment("asp-armlet")
def _():
    k = np.linspace(0, 1, 110); q = np.array([on_arm(.42 + .30 * u, 90 + 360 * 2.6 * u, .0062)[0] for u in k]); r = .0040 * np.clip(.25 + k * 1.4, 0, 1); hd = on_arm(.72, 90 + 360 * 2.6, .0085)[0]; return [finish("snake", *merge([tube(q, r, 9)[:2], sphere(hd, .0082, 12, 9, (1.2, .8, 1))]), "gold", 0, torso=False, arm=1.0), finish("eyes", *merge([sphere(hd + [d, .004, .006], .0018, 7, 5) for d in (-.004, .004)] + [gem(q[i] + on_arm(.42 + .30 * k[i], 90 + 360 * 2.6 * k[i], 0)[1] * .004, .0028, 4, .6, on_arm(.42 + .30 * k[i], 90 + 360 * 2.6 * k[i], 0)[1]) for i in range(20, 106, 7)]), "gem", 1, torso=False, arm=1.0)], NO


@garment("pharaoh-belt")
def _():
    p, n = waist_ring(1.065, .0155, .014, 180); c = p[0] + n[0] * .010; D = [];
    for i in range(6, 176, 8): D.append(tube(np.array([p[i] + [0, -.008, 0], p[i] + n[i] * .003 + [0, -.030, 0], p[i] + n[i] * .003 + [0, -.044, 0]]), np.array([.0018, .0040, .0009]), 6)[:2])
    return [W("belt", [tube(p, .0130, 10, closed=True, flat=.25, up=n)[:2]] + D + put(feathers2(1, 6, .066) + feathers2(-1, 6, .066), c, n[0]), "gold", 0), W("sun", put([sphere((0, .016, .004), .014, 18, 10, (1, 1, .4))] + shift(scarab(1.0), (0, -.012, .004)), c, n[0]) + [gem(p[i] + n[i] * .006, .0060, 4, .6, n[i]) for i in range(14, 170, 8)], "gem", 1)], NO


@garment("crook-of-dawn")
def _():
    k = np.linspace(0, np.pi * 1.28, 34); rod = tube(np.r_[[[0, -.22, 0], [0, .1, 0], [0, .30, 0]], np.stack([-.042 + .042 * np.cos(k), .30 + .062 * np.sin(k), 0 * k], 1)], .0066, 9)[:2]; b_ = [tube(np.array([[0, y, 0], [0, y + .020, 0]]), .0078, 10)[:2] for y in np.arange(-.20, .29, .050) if not -.05 < y < .05]; return in_hand([("gold", [rod, sphere((0, -.225, 0), .012, 12, 9)], "gold", 0), ("bands", b_, "satin", 1), ("sun", [sphere((-.042, .322, 0), .017, 18, 12)] + [q for q in shift([circ(.026, .0016)], (-.042, .322, 0))], "glow", 2)], .0066, "rod")


@garment("beetle-clutch")
def _():
    a = np.linspace(0, PI2, 50, endpoint=False); o = np.stack([.074 * np.cos(a), .050 * np.sin(a)], 1); c = (0, -.058, 0); k = np.linspace(-1.1, 1.1, 20); ln = [tube(np.array([[0, -.048, .0235], [0, 0, .0270], [0, .028, .0225]]), .0018, 6)[:2], tube(np.stack([.058 * np.sin(k), .028 - .006 * np.cos(k * 1.2), .0195 * np.cos(k) + .003], 1), .0020, 6)[:2]]; return slung([("shell", shift([pillow(o, .027, 7)], c), "gem", 0), ("gold", shift([tube(np.c_[o, 0 * o[:, 0]], .0034, 7, closed=True)[:2], sphere((0, .054, .004), .010, 12, 8)] + ln, c), "gold", 1)], .125, .0020, .034, ("gold", 1))


@garment("isis-wings")
def _():
    return wings([[[0, 0], [.10, .13], [.26, .20], [.46, .20], [.52, .12], [.50, .00], [.42, -.12], [.30, -.20], [.17, -.20], [.07, -.12]]], "satin", 0, ("gold", 1, .0046), [(0, .22, .06, .020), (0, .33, .06, .017), (0, .42, .05, .014), (0, .17, -.03, .015), (0, .27, -.05, .014), (0, .36, -.05, .012)], veins=12, beat=.30)


# ================================================================ PHANTOM PROM
@garment("phantom-ball-gown")
def _():
    b = body(sweetheart(1.300, .026, .04), 1.060, dip=.06, off=.0064); L_ = lambda k: lambda a, t: k * t ** 2 * np.abs(np.sin(a * 3.5 + k * 20)) ** .7; s1 = skirt("inner", "satin", 1.085, .040, .270, folds=9, fold=.030, rows=32, n=170, zone=0, power=.72, legs=.4, clear=.008, sway=.6); s2 = skirt("mist", "tulle", 1.090, .060, .315, folds=13, fold=.034, rows=30, n=190, zone=1, power=.70, legs=.4, clear=.020, sway=.9, ragged=.03, lift=L_(.10), extras={"stars": 1}); s3 = skirt("veil", "tulle", 1.098, .230, .285, folds=11, fold=.034, rows=26, n=190, zone=1, power=.70, legs=.4, clear=.030, sway=1.0, ragged=.03, lift=L_(.16)); on(b, s3); c = Cloth(s3)
    ms = [b.mesh("bodice", "satin", 0), s1, s2, s3, bardot(1.330, .060, "tulle", 1, True, .010, .016)[0][1], W1(1.090, .0090, "satin", 1, .0290)] + [sewn("frost", [gem(at(x, y, .009), .0042 + .002 * abs(np.sin(i * 3)), 8, .7) for i, (x, y) in enumerate((x_, 1.285 - .021 * j - .2 * abs(x_)) for j in range(8) for x_ in np.linspace(-.075 + .008 * j, .075 - .008 * j, 7 - j // 2)) if np.isfinite(at(x, y)).all()], "gem", 2), c.sew("roses", [(k * 40 + 10, .10 + .05 * (k % 2)) for k in range(9)], roses(.024), "satin", 1), c.sew("drops", scatter(40, .15, .85, 6), stones(.0050), "gem", 2)]; return ms, {"arms": 24, "hide": [torso(.10, 1.23)]}


@garment("faded-corsage")
def _():
    q = wrist(.030, .006); q = q[0] if isinstance(q, tuple) else q; o = q - q.mean(0); i = int(np.argmax(o @ np.array([.5, .8, .3]))); n = o[i] / np.linalg.norm(o[i]); c = q[i] + n * .008; g = np.random.default_rng(1); x = np.cross(n, [0, 1, .1]); x /= np.linalg.norm(x); y = np.cross(n, x); F = [r for k, (u, v, s) in enumerate(((0, 0, .022), (.022, .010, .015), (-.020, .012, .016), (.004, -.022, .015))) for r in rosette(c + x * u + y * v, s, n, 9, k)]
    k = np.linspace(0, 1, 16); R_ = [tube(c + np.outer(np.sin(k * 4 + j) * .008 + (j - 1) * .012 * k, x) + np.stack([0 * k, -.11 * k * (1 + .2 * j), .004 * k], 1), .0052, 6, flat=.18)[:2] for j in range(3)]; Lf = [m for a in range(7) for m in put(turn([leaf(.034)], a * .9), c - n * .002, n)]; return [finish("roses", *merge(F), "satin", 0, torso=False, arm=1.8), finish("ribbon", *merge([tube(q, .0060, 7, closed=True, flat=.35, up=o)[:2]] + R_), "satin", 1, torso=False, arm=1.8), finish("leaves", *merge(Lf), "satin", 2, torso=False, arm=1.8)], NO


@garment("ghost-tiara")
def _():
    P, a, p, top, out, ax = crown_of(lambda a: .012 + .052 * np.abs(np.cos(a * 2.3)) ** 2 * np.exp(-(a / 1.0) ** 2), arc=1.35, wire=.0026); S = [gem(top[i] + ax * .006, .0075 if i == 48 else .0055, 8, .7, out[i]) for i in (48, 19, 77)] + [gem(p[i] + ax * .008 + out[i] * .003, .0040, 8, .7, out[i]) for i in range(6, 92, 5)]; q = p[48] + ax * .026 + out[48] * .004
    for i in range(4, 94, 5): P.append(tube(np.array([p[i], top[i]]), .0011, 5)[:2])
    return [H("metal", P, "silver", 0), H("stones", S, "gem", 1), H("ghost", put([cut(ghost2d(.013), .005)], q, out[48]), "glow", 2)], NO


@garment("clearly-haunted-heels")
def _():
    L = Last(off=.0036, point=.010); th, T_ = .50, .012; f = lambda p: .055 - p[:, 1] - .062 * smooth(.03, .10, p @ L.d) + .09 * smooth(.118, .144, p @ L.d); p, t = cut_(L, f); o = [cut(ghost2d(.0125), .004)]; return pair([piece("upper", p, t, "crystal", 0), piece("sole", *L.sole(lambda u: T_, wide=.002, ytop=.004), "crystal", 0), piece("heel", *heel_post(th, T_, .018, .010, L), "crystal", 0), piece("ghost", *on_toe(L, o, .110, .058), "glow", 1), piece("eyes", *on_toe(L, [sphere((s * .0042, .002, .0028), .0018, 7, 5) for s in (1, -1)], .110, .058), "gem", 2)]), {"heel": th, "lift": lift_of(th, T_), "hide": []}


@garment("boo-balloon")
def _():
    y = .46; g = lathe_([(.0005, y - .085), (.030, y - .070), (.062, y - .030), (.074, y + .015), (.066, y + .055), (.040, y + .083), (.0005, y + .092)], 36); k = np.linspace(0, 1, 30); st = tube(np.stack([.016 * np.sin(k * 7) * (1 - k), -.10 + (y + .015) * k, .010 * np.cos(k * 5) * (1 - k)], 1), .0013, 5)[:2]; hem = [sphere((.056 * np.cos(a), y - .052, .056 * np.sin(a)), .017, 12, 8) for a in np.arange(8) * PI2 / 8]; ey = [sphere((s * .022, y + .022, .066), .0115, 12, 9, (1, 1.35, .45)) for s in (1, -1)] + [sphere((0, y - .008, .071), .0085, 12, 9, (1.2, 1, .4))]; ch = [sphere((s * .038, y + .002, .060), .008, 10, 7, (1.2, .8, .4)) for s in (1, -1)]
    return in_hand([("ghost", [g] + hem, "vinyl", 0), ("face", ey, "vinyl", 1), ("cheeks", ch + [st] + shift(bow(.020, .012, .03), (0, y - .092, .004)), "satin", 2)], .003, "rod")


@garment("candle-gloves")
def _():
    sh, ms, ex = gloves(.36, kind="satin", trim=("satin", 1, .0036)); D = []
    for i, a in enumerate(np.arange(0, 360, 30)): q, d = on_arm(.38, a, .006); L = .018 + .020 * abs(np.sin(i * 2.1)); D.append(tube(np.array([on_arm(.38 + e * L * 5, a, .0055)[0] for e in np.linspace(0, 1, 6)]), np.linspace(.0052, .0046, 6), 7)[:2]); D.append(sphere(on_arm(.38 + L * 5, a, .0058)[0], .0062, 9, 7))
    m = merge(D); r = merge(put(rosette(np.zeros(3), .020, (0, 0, 1), 9, 1), *on_arm(.46, 70, .010))); return ms + pair([finish("wax", *m, "satin", 1, torso=False, arm=.6), finish("rose", *r, "satin", 2, torso=False, arm=.6)]), ex


@garment("ghost-lantern")
def _():
    y = -.115; P = [lathe_([(.0005, y - .050), (.036, y - .050), (.038, y - .044), (.0005, y - .042)]), lathe_([(.0005, y + .046), (.040, y + .044), (.034, y + .058), (.012, y + .074), (.0005, y + .076)])] + [tube(np.array([[.034 * np.cos(a), y - .046, .034 * np.sin(a)], [.036 * np.cos(a), y + .046, .036 * np.sin(a)]]), .0024, 6)[:2] for a in np.arange(6) * PI2 / 6 + .3] + shift([circ(.013, .0020)], (0, y + .088, 0)) + [tube(np.array([[0, y + .100, 0], [0, 0, 0]]), .0018, 5)[:2]]; gh = shift([pillow(ghost2d(.017), .010, 6)], (0, y + .002, 0)); return in_hand([("metal", P, "silver", 0), ("ghost", gh, "glow", 1), ("glass", [lathe_([(.032, y - .044), (.034, y + .044)])], "clear", 2)], .003, "rod")


@garment("candle-earrings")
def _():
    return ear([("candles", [tube(np.array([[0, -.014, 0], [0, -.034, 0]]), .0036, 10)[:2], sphere((.0032, -.020, .002), .0020, 7, 5), sphere((-.003, -.024, .002), .0018, 7, 5)], "satin", 0), ("flames", [tube(np.array([[0, -.0135, 0], [0, -.0090, 0], [0, -.0030, 0]]), np.array([.0012, .0026, .0002]), 8)[:2]], "glow", 1), ("dish", shift([circ(.0065, .0014)], (0, -.034, 0)) + [sphere((0, -.036, 0), .0060, 12, 8, (1, .3, 1))], "silver", 2)])


@garment("spirit-chains")
def _():
    p, n = waist_ring(1.070, .0150, .010, 170); P = chain(p, n, .0016, .0095); L_ = []
    for i0, i1, d in ((12, 48, .12), (125, 160, .13), (20, 40, .07)): k = np.linspace(0, 1, 60); q = p[i0] * (1 - k)[:, None] + p[i1] * k[:, None] + np.outer(np.sin(k * np.pi), [0, -d, 0]) + (n[i0] * (1 - k)[:, None] + n[i1] * k[:, None]) * (.010 + .040 * np.sin(k * np.pi))[:, None]; L_ += chain(q[:-1], np.tile([0, 0, 1.0], (59, 1)), .0014, .0090)[1:-1]
    c = p[0] + n[0] * .008; k = [boxy((.017, .015, .006), (0, -.030, 0), .35)] + [tube(np.stack([.011 * np.cos(a), -.016 + .015 * np.sin(a), 0 * a], 1), .0026, 7)[:2] for a in [np.linspace(0, np.pi, 16)]]; return [W("chains", P + L_, "silver", 0), W("padlock", put(k, c, n[0]), "gold", 1), W("heart", put([HT(.0085, .003)], c + [0, -.030, .0085], n[0]), "gem", 2)], NO


@garment("vapor-veil")
def _():
    from hair import scalp
    n, r = 61, 30; U = np.linspace(-1, 1, n); k = np.linspace(0, 1, r); P = np.zeros((n, r, 3)); S = np.zeros((n, r))
    for i, u in enumerate(U):
        a = np.pi + u * 1.45; o = np.array([np.sin(a), 0, np.cos(a)]); q0 = scalp(np.array([a]), np.array([.95 - .12 * abs(u)]), .038)[0]; s_ = scalp(np.array([a]), np.array([.10]), .060)[0]; end = 1.02 + .10 * np.sin(u * 11) + .05 * np.sin(u * 23)
        for j, t in enumerate(k): y = q0[1] + (end - q0[1]) * t; rad = np.interp(y, [.90, 1.20, 1.40, 1.52, 1.62], [.270, .225, .200, .175, .140]); h = smooth(1.62, 1.72, y); q = np.array([o[0] * rad, y, o[2] * rad * .92 - .005]) * [1, 0, 1] * (1 - h) + (q0 * (1 - smooth(1.72, 1.50, y)) + s_ * smooth(1.72, 1.50, y)) * [1, 0, 1] * h; w_ = np.cos(u * 24) * .016 * smooth(1.62, .9, y); P[i, j] = [q[0] + o[0] * w_, y, q[2] + o[2] * w_]; S[i, j] = 1.1 * t ** 1.3
    P = gaussian_filter1d(P, 1.2, axis=1, mode="nearest"); q = P.reshape(-1, 3); T_ = grid_tris(n, r); T_ = T_[:, ::-1] if (normals(q, T_) * (q * [1, 0, 1])).sum() < 0 else T_; hb = smooth(1.40, 1.55, q[:, 1]); w = bone_mix(len(q), head=hb, chest=1 - hb); p, up, _b = band(.030, .004, .6, lo=.12); F = [m for i in range(8, 53, 5) for m in rosette(p[i] + up[i] * .006, .015 + .004 * np.sin(i), up[i] + [0, 0, .5], 8, i)]; return [finish("veil", q, T_, "tulle", 0, w=w, sway=S.reshape(-1), extras={"sheer": .5}, torso=False), H("roses", F, "satin", 1), H("drops", [gem(p[i] + up[i] * .010 + [0, 0, .004], .0042, 8, .7, up[i]) for i in range(5, 56, 5)], "gem", 2)], NO
