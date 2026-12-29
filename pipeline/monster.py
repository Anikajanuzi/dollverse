"""Monster Academy, part one: monster features, Fang Club and the Patchwork Lab.
Horns, tails, fangs and skin marks are garments like any other, so every doll in every world can wear them."""
from atelier import *
from atelier import _from_loop
from jewels import face_at, through
from spooky import bat2d, coffin2d, cut, ghost2d, moon2d

rng = np.random.default_rng(13)
B = lambda r, d=.004: cut(bat2d(r), d)
HT = lambda r, d=.004: cut(heart2(r), d)
at = lambda x, y, out=.012: on_front(x, y, out)
W1 = lambda y, r, kind="satin", zone=1, off=.0125, flat=.22: (lambda q, n: finish("band", *tube(q, r, 9, closed=True, flat=flat, up=n)[:2], kind, zone))(*ring_points(lambda a: y, 140, off=off))


def head_side(s, ph, el, off=.004):
    """A spot on the crown (s = side) and the way it faces."""
    from hair import scalp
    a, e = np.array([s * ph]), np.array([el]); c = scalp(a, e, off)[0]; n = scalp(a, e, off + .05)[0] - c
    return c, n / np.linalg.norm(n)


def horn(c, path, r, ridges=0, sides=12, tip=.03):
    k = np.linspace(0, 1, len(path)); w = r * (1 - (1 - tip) * k ** 1.15)
    if ridges: w = w * (1 + .10 * np.sin(k * np.pi * 2 * ridges))
    return tube(c + path, w, sides)[:2]


def mirror(parts): return parts + [(p * [-1, 1, 1], np.asarray(t)[:, ::-1]) for p, t in parts]


# ================================================================ MONSTER FEATURES
@garment("imp-horns")
def _():
    c, n = head_side(1, .62, .92, .010); k = np.linspace(0, 1, 40)[:, None]; P = np.c_[.030 * np.sin(k * 2.6), .088 * k, -.012 * k + .030 * k ** 2]; h = horn(c, P, .0165, 7)
    tipk = horn(c, P[26:], .0085, 0); return [H("horns", mirror([h]), "satin", 0), H("tips", mirror([(tipk[0] + [0, .0006, 0], tipk[1])]), "gem", 1), H("cuffs", mirror([tube(c + P[12] + np.stack([np.cos(a) * .0150, 0 * a, np.sin(a) * .0150], 1), .0026, 6, closed=True)[:2] for a in [np.linspace(0, PI2, 26, endpoint=False)]]), "silver", 2)], NO


@garment("ram-horns")
def _():
    c, n = head_side(1, 1.05, .62, .012); k = np.linspace(0, 1, 90); a = k * 5.6; R = .050 * (1 - .52 * k); P = np.stack([.012 + .048 * k ** .8, .046 - np.cos(a) * R - .030 * k * 0, -np.sin(a) * R - .012], 1); P -= P[0]
    return [H("horns", mirror([horn(c, P, .0185, 15, 14, .12)]), "satin", 0), H("tips", mirror([sphere(c + P[-1], .0046, 10, 8)] + [sphere(c + P[j] + [.0135 * (1 - .6 * j / 90), 0, 0], .0034, 8, 6) for j in range(10, 80, 12)]), "gem", 1)], NO


def pointed_ear(c, L, w, n, lean, cup=.35, m=13, r=15):
    """A cupped ear: outer skin and inner lining."""
    u, v = np.meshgrid(np.linspace(-1, 1, m), np.linspace(0, 1, r), indexing="ij"); ww = w * (1 - v ** 1.7) * (1 + .25 * np.sin(v * np.pi)) + .0008; p = np.stack([u * ww, L * v, -cup * w * (1 - u ** 2) * (1 - v * .7) - .006 * (u == 9)], -1).reshape(-1, 3); t = grid_tris(m, r); t = t if normals(p, t)[:, 2].mean() > 0 else t[:, ::-1]
    up = np.asarray(lean, float); return put([(p, t)], c, n, up), put([(p - [0, 0, .0042], t[:, ::-1])], c, n, up), put([(lambda e: tube(p.reshape(m, r, 3)[e[0], e[1]], .0032, 6)[:2])((np.r_[np.zeros(r, int), np.full(r, m - 1)], np.r_[np.arange(r), np.arange(r)[::-1]]))], c, n, up)


def fluff(c, n, count, L, w, spread, seed=1, dirn=None):
    """Tufts springing from a spot."""
    g = np.random.default_rng(seed); out = []
    for _ in range(count):
        d = np.asarray(dirn if dirn is not None else n, float) + g.normal(0, spread, 3); d /= np.linalg.norm(d); k = np.linspace(0, 1, 6)[:, None]; b = c + g.normal(0, .5, 3) * w * 2.2; q = b + d * L * g.uniform(.7, 1.2) * k + np.array([0, -.10 * L, 0]) * k ** 2; out.append(tube(q, w * np.sin(np.pi * np.clip(.18 + .80 * k[:, 0], 0, 1)) ** .8, 5, flat=.6)[:2])
    return out


@garment("wolf-ears")
def _():
    F, I = [], []
    for s in (1, -1):
        c, n = head_side(s, .82, .84, .016); z = np.array([s * .28, .05, 1.0]); inn, out, rim_ = pointed_ear(c, .092, .034, z, (s * .32, 1, 0)); F += out + rim_ + fluff(c + [s * .004, .004, .002], (s * .3, 1, .4), 12, .026, .0034, .26, 3); I += inn + fluff(c + [0, .010, .004], (s * .2, 1, .5), 9, .036, .0034, .16, 5)
        for j in range(7): F += fluff(c + np.array([s * .32, 1, 0]) * (.030 + .010 * j) + [s * (.030 - .004 * j), 0, 0], (s * .9, .8, .1), 3, .014, .0026, .22, j)
    return [H("fur", F, "velvet", 0), H("lining", I, "velvet", 1)], NO


@garment("bat-ears")
def _():
    O, I, S = [], [], []
    for s in (1, -1):
        c, n = head_side(s, .90, .78, .014); z = np.array([s * .25, 0, 1.0]); inn, out, rim_ = pointed_ear(c, .118, .040, z, (s * .52, 1, 0), .5); O += out + rim_; I += inn
        for q in (-.4, 0, .4): O += put([tube(np.array([[q * .040, .004, -.010], [q * .034, .045, -.008], [q * .012, .092, -.001]]), np.array([.0020, .0017, .0008]), 5)[:2]], c, z, (s * .52, 1, 0))
        S += put([tube(np.array([[.028 + .006 * np.cos(a), .052 + .007 * np.sin(a), 0] for a in np.linspace(0, PI2, 18, endpoint=False)]), .0014, 6, closed=True)[:2]], c, z, (s * .52, 1, 0))
    return [H("ears", O, "velvet", 0), H("lining", I, "satin", 1), H("rings", S, "silver", 2)], NO


@garment("moth-antennae")
def _():
    F, T = [], []
    for s in (1, -1):
        c, n = head_side(s, .34, 1.02, .010); k = np.linspace(0, 1, 34); P = c + np.stack([s * (.020 * k + .070 * k ** 1.8), .135 * np.sin(k * 1.9), .050 * np.sin(k * 2.2)], 1); F.append(tube(P, .0026 * (1.2 - .7 * k), 7)[:2])
        for j in range(4, 33):
            L = .030 * np.sin(np.pi * (j - 2) / 33) ** .7
            for g in (1, -1): e = np.linspace(0, 1, 5)[:, None]; F.append(tube(P[j] + np.array([g * .85, .45, .15]) * L * e + np.array([0, .012, 0]) * e ** 2 * (L / .03), .0016 * (1.1 - .8 * e[:, 0]), 5, flat=.6)[:2])
        T.append(sphere(P[-1], .0062, 12, 9))
    return [H("feathers", F, "feather", 0), H("tips", T, "glow", 1)], NO


def tail_line(L, up=.30, side_=.34, n=60, y=.985):
    """From the small of the back out, round and up to her side."""
    z0 = -ray(np.array([0, y, 0]), np.array([0, 0, -1.0])); k = np.linspace(0, 1, n); q = np.stack([side_ * smooth(.12, .85, k) + .05 * np.sin(k * 5) * k, y - .20 * np.sin(np.clip(k * 1.55, 0, 1) * np.pi) * (1 - .3 * k) + up * smooth(.45, 1, k), z0 + .004 - .24 * np.sin(np.clip(k * 1.25, 0, 1) * np.pi / 2) + .10 * smooth(.5, 1, k)], 1)
    return gaussian_filter1d(q, 1.5, axis=0, mode="nearest") * [L, 1, 1], k


def T(name, parts, ks, kind, zone):
    p, t = merge(parts); s = np.concatenate([np.full(len(q[0]), k) if np.ndim(k) == 0 else k for q, k in zip(parts, ks)]); return finish(name, p, t, kind, zone, w="hips", sway=.9 * s ** 1.4)


@garment("wolf-tail")
def _():
    q, k = tail_line(1.0, .20, .30); w = .013 + .046 * np.sin(np.pi * np.clip(k * .96 + .02, 0, 1)) ** .9; g = np.random.default_rng(4); core = tube(q, w * .80, 14)[:2]; F, K, F2, K2 = [core], [np.repeat(k, 14)], [], []; tn = np.gradient(q, axis=0); tn /= np.linalg.norm(tn, axis=1, keepdims=True)
    for i in range(1000):
        j = int(g.uniform(2, 59)); r = np.cross(tn[j], g.normal(size=3)); r /= np.linalg.norm(r); d = tn[j] * .95 + r * .42; d /= np.linalg.norm(d); e = np.linspace(0, 1, 5)[:, None]; L = g.uniform(.034, .058); m = tube(q[j] + r * w[j] * .72 + d * L * e, .0062 * np.sin(np.pi * np.clip(.15 + .83 * e[:, 0], 0, 1)) ** .8, 4, flat=.5)[:2]; (F2 if k[j] > .74 else F).append(m); (K2 if k[j] > .74 else K).append(k[j])
    return [T("fur", F, K, "velvet", 0), T("tip", F2, K2, "velvet", 1)], NO


@garment("heart-tail")
def _():
    q, k = tail_line(1.05, .42, .36); m = tube(q, .0098 * (1 - .52 * k), 10)[:2]; d = q[-1] - q[-6]; d /= np.linalg.norm(d); h = put([pillow(heart2(.036) * [1, -1], .012, 6)], q[-1] + d * .022, (0, 0, 1), up=d); b = put(bow(.036, .018, .05), q[42] + [0, 0, .010], (0, 0, 1)); return [T("tail", [m], [np.repeat(k, 10)], "satin", 0), T("heart", h, [1.0] * len(h), "satin", 1), T("bow", b, [.7] * len(b), "satin", 2)], NO


@garment("dragon-tail")
def _():
    q, k = tail_line(1.10, .26, .40); w = .034 * (1 - .90 * k) + .004; m = tube(q, w, 16)[:2]; tn = np.gradient(q, axis=0); tn /= np.linalg.norm(tn, axis=1, keepdims=True); S, K, U, K2 = [], [], [], []
    for j in range(3, 58, 4): up = np.cross(np.cross(tn[j], [0, .4, -1.0]), tn[j]); up /= np.linalg.norm(up); S.append(tube(np.array([q[j] + up * w[j] * .7, q[j] + up * (w[j] + .016 * (1.15 - k[j])) + tn[j] * .006, q[j] + up * (w[j] + .034 * (1.15 - k[j])) + tn[j] * .018]), np.array([.013, .008, .0006]) * (1.15 - k[j]), 6, flat=.45, up=np.tile(tn[j], (3, 1)))[:2]); K.append(k[j])
    for j in range(2, 57, 2): dn = np.cross(np.cross(tn[j], [0, -.4, 1.0]), tn[j]); dn /= np.linalg.norm(dn); U.append(sphere(q[j] + dn * w[j] * .62, w[j] * .62, 9, 6)); K2.append(k[j])
    tip = put([pillow(np.array([[0, .060], [.030, .012], [.010, 0], [-.010, 0], [-.030, .012]]), .008, 4)], q[-1], (0, 0, 1), up=tn[-1]); return [T("scales", [m], [np.repeat(k, 16)], "vinyl", 0), T("belly", U, K2, "satin", 1), T("spines", S + tip, K + [1.0] * len(tip), "gem", 2)], NO


@garment("little-fangs")
def _():
    P = []
    for s in (1, -1): p, n = face_at(s * .0125, 1.5715); e = np.linspace(0, 1, 7)[:, None]; P.append(through("fang", [tube(p + [0, .0006, -.0006] + np.array([-.0004 * s, -.0098, .0008]) * e, .0021 * (1 - e[:, 0] ** 1.5) + .0002, 9)[:2]], "pearl", 0, p))
    return P, NO


def big(q, p, d, k): return put([(np.asarray(g[0]) * k, g[1]) for g in q], p, d)


def skin_line(pts, out=.0009): return [face_at(x, y)[0] + face_at(x, y)[1] * out for x, y in pts]


def sewnup(pts, L=.0042):
    """A row of stitches along a line on the face: (line, cross stitches)."""
    q = np.array(skin_line(pts)); d = np.gradient(np.array(pts, float), axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); X = []
    for i in range(1, len(pts) - 1, 1): a, b = np.array(pts[i]) + L * np.array([-d[i, 1], d[i, 0]]), np.array(pts[i]) - L * np.array([-d[i, 1], d[i, 0]]); X.append(tube(np.array(skin_line([a, (a + b) / 2, b], .0013)), .00058, 5)[:2])
    return [tube(q, .00050, 5)[:2]] + X


@garment("cheek-stitches")
def _():
    a = [(.034 + .030 * u, 1.594 - .006 * u + .007 * np.sin(u * 3)) for u in np.linspace(0, 1, 8)]; b = [(-.030 - .012 * u, 1.686 + .016 * u) for u in np.linspace(0, 1, 6)]; return [through("cheek", sewnup(a), "satin", 0, np.array(skin_line(a))[3]), through("brow", sewnup(b, .0036), "satin", 0, np.array(skin_line(b))[2])], NO


@garment("neck-bolts")
def _():
    M, S = [], []; o = J("neck") * .60 + J("head") * .40; put = lambda q, p, d: big(q, p, d, 1.75)
    for s in (1, -1):
        d = np.array([s * 1.0, .02, .10]); d /= np.linalg.norm(d); p = o + d * ray(o, d, False, far=False); M += put([(np.asarray(q[0]), q[1]) for q in [tube(np.array([[0, 0, -.004], [0, 0, .016]]), .0052, 12)[:2], tube(np.array([[0, 0, .015], [0, 0, .0155], [0, 0, .0215], [0, 0, .022]]), np.array([.001, .0098, .0098, .001]), 6)[:2]]], p, d); S += put([tube(np.stack([np.cos(a) * .0090, np.sin(a) * .0090, 0 * a + .0010], 1), .0014, 5, closed=True)[:2] for a in [np.linspace(0, PI2, 22, endpoint=False)]] + [gem((0, 0, .0215), .0052, 8, .5)], p, d)
    return [finish("bolts", *merge(M), "silver", 0, w="neck", torso=False), finish("washers", *merge(S), "gem", 1, w="neck", torso=False)], NO


@garment("third-eye")
def _():
    put = lambda q, p, d: big(q, p, d, 1.65); p, n = face_at(0, 1.6980); a = np.linspace(0, PI2, 40, endpoint=False); o = np.stack([.0125 * np.cos(a), .0066 * np.sin(a) * np.abs(np.sin(a)) ** .25], 1); L = [tube(np.c_[o, 0 * a + .0012], .0010, 6, closed=True)[:2]] + [tube(np.array([[x, y, .001], [x * 1.45, y * 1.9 * np.sign(y) * np.sign(y), .003]]), np.array([.0009, .0002]), 5)[:2] for x, y in [(.0105 * np.sin(q), .0062 * np.cos(q)) for q in np.linspace(-1.1, 1.1, 7)]]
    return [through("lid", put(L, p, n), "satin", 0, p), through("white", put([sphere((0, 0, -.0006), .0060, 16, 10, (1.75, .95, .42))], p, n), "pearl", 1, p), through("iris", put([gem((0, 0, .0012), .0048, 12, .45), sphere((0, 0, .0030), .0019, 9, 7, (1, 1.3, .5))], p, n), "gem", 2, p)], NO


@garment("dragon-scales")
def _():
    M = []
    for s in (1, -1):
        for i in range(5):
            for j in range(4 - i // 2):
                x, y = .046 + .0082 * i + .0041 * (j % 2), 1.612 - .0072 * j + .0030 * i; p, n = face_at(s * x, y); r = .0042 * (1 - .07 * i); M.append(through("scale", put([facet(np.array([[0, r], [r * .8, .1 * r], [0, -r * 1.1], [-r * .8, .1 * r]]), r * .35)], p + n * .0003, n), "gem", 0, p))
    for i in range(3): p, n = face_at(0, 1.700 + .0098 * i); M.append(through("scale", put([facet(np.array([[0, .0052], [.0036, 0], [0, -.0055], [-.0036, 0]]) * (1 - .16 * i), .0016)], p + n * .0003, n), "gem", 0, p))
    return M, NO


# ================================================================ FANG CLUB
def bat_collar(b, kind, zone, y=1.40, w=.052):
    """A flat collar cut like two bat wings."""
    ms = []; L = np.array([[0, 0], [.018, .010], [.044, .008], [.078, -.010], [.066, -.020], [.058, -.040], [.044, -.027], [.030, -.048], [.018, -.029], [.006, -.040]]); P = []
    for s in (1, -1):
        p, t = cut(L * [s, 1], .0040); q = np.array([on_front(np.clip(x, -.10, .10), y + yy, .010) + [0, 0, zz] for x, yy, zz in p]); bad = ~np.isfinite(q).all(1); q[bad] = np.c_[p[bad, 0], y + p[bad, 1], np.full(bad.sum(), np.nanmedian(q[:, 2]))]; P.append((q, t))
    return sewn("collar", P, kind, zone)


@garment("bat-collar-blouse")
def _():
    b = body(climb(lambda x, y, z, a: 1.440 - y, .100, 1.46), 1.060, sleeve_at=.100, off=.0080, loose=True, fit=.04); on(b); ms = [b.mesh("blouse", "satin", 0)] + puff(-.22, 1.62, .040, "tulle", 0, trim="satin", neck=.100, base=.010); q, n = collar(1.470, .0050); ms += [finish("stand", *tube(q, .0095, 8, closed=True, flat=.3, up=n)[:2], "satin", 1, w="neck"), bat_collar(b, "satin", 1, 1.425), buttons([0] * 6, [1.350 - .048 * i for i in range(6)], .0052, .012, "gem", 2)]
    return ms + [sewn("bow", put(bow(.036, .018, .10, droop=.4), at(0, 1.432, .026), (0, .1, 1)), "satin", 2)], {"hide": [torso(1.10, 1.40)]}


@garment("vampire-prep-dress")
def _():
    b = body(sweetheart(1.300, .024, .03), 1.080, dip=.05, off=.0068, bridge=60); un = skirt("net", "tulle", 1.075, .650, .215, folds=19, fold=.024, rows=16, n=150, zone=1, power=.62, legs=.45, clear=.008, sway=.9); sk = pleats("skirt", "wool", 1.090, .690, .185, 0, 18, .020, clear=.016, legs=.5, power=.7); on(b, sk); c = Cloth(sk); ms = [b.mesh("bodice", "wool", 0), un, sk, piping("top", neckline(b), .0036, "velvet", 1), ruffle("frill", neckline(b), .022, down=(0, 1, 0), kind="lace", zone=1, flare=.3), ruffle("hem", hem_ring(un), .020, zone=1)]
    ms += lacing(1.260, 1.110, 6, .020, "satin", 2) + [sewn("straps", [shoulder_strap(s, .082, r=.0046) for s in (1, -1)], "velvet", 1), W1(1.088, .0105, "velvet", 1, .0165), c.sew("bats", [(k * 30 + 15, .86) for k in range(12)], lambda q, m, i: put([B(.030, .003)], q + m * .003, m), "satin", 2)]; return ms, {"arms": 14, "hide": [torso(.76, 1.24)]}


@garment("bat-hem-skirt")
def _():
    sc = lambda a, t: .085 * smooth(.55, 1, t) * np.abs(np.sin(a * 4.5)) ** .8; un = skirt("under", "satin", 1.070, .700, .115, folds=9, fold=.012, rows=16, n=150, zone=1, power=.8, clear=.007, legs=.55, sway=.6); sk = skirt("skirt", "velvet", 1.075, .625, .150, folds=9, fold=.020, rows=24, n=198, zone=0, power=.8, clear=.015, legs=.55, sway=.6, lift=sc); on(sk); c = Cloth(sk)
    return [un, sk, piping("hem", hem_ring(sk), .0032, "satin", 1), W1(1.072, .0120, "satin", 1, .0150), c.lines("ribs", [((k * 40, k * 40), (.06, .97)) for k in range(9)], .0022, "satin", 1), sewn("buckle", put([B(.044, .006)], at(0, 1.072, .024), (0, 0, 1)), "silver", 2)], {"arms": 10, "hide": [torso(.76, 1.045)]}


@garment("count-cape")
def _():
    ms, _c = cape(.36, .20, "velvet", 0, 40, ("silver", .0030)); G_ = ms[0].p.reshape(80, 30, 3); a = np.linspace(.62, PI2 - .62, 46); v = np.linspace(0, 1, 12); up = lambda a_: 1 + .30 * np.abs(np.cos(a_ * 1.0)) * (np.cos(a_) > 0); r0 = np.stack([.080 * np.sin(a), 1.462 + .010 * -np.cos(a), .072 * np.cos(a) - .010], 1); o = r0 * [1, 0, 1]; o /= np.linalg.norm(o, axis=1, keepdims=True); hh = .125 * smooth(1.0, .55, np.cos(a)) + .012; R_ = [r0 + o * (.010 + .062 * k ** 1.4)[None] * 1.0 + np.outer(hh, [0, 1, 0]) * k for k in v]
    P = np.stack(R_, 1); q = P.reshape(-1, 3); t = grid_tris(46, 12); t = t if (normals(q, t) * np.repeat(o, 12, 0)).sum() > 0 else t[:, ::-1]; w = bone_mix(len(q), chest=.9, neck=.1); e = np.r_[P[0], P[1:-1, -1], P[-1][::-1]]; return ms + [finish("collar", q, t, "velvet", 0, w=w), finish("inside", q - np.repeat(o, 12, 0) * .0030, t[:, ::-1], "satin", 1, w=w), finish("rim", *tube(e, .0030, 6)[:2], "silver", 2, w="chest"), sewn("clasp", put([B(.034, .006), gem((0, .002, .004), .0085, 10, .6)], [0, 1.405, on_front(0, 1.405, .030)[2]], (0, 0, 1)) + [tube(np.linspace([s * .030, 1.41, on_front(0, 1.405, .028)[2]], [s * .070, 1.445, on_front(.06, 1.43, .012)[2]], 8), .0022, 5)[:2] for s in (1, -1)], "silver", 2, w="chest")], {"hide": []}


@garment("fang-club-vest")
def _():
    b = Shell(above(1.030, .05, .05), jacket_open(.002, .060, 1.10, 1.44), scoop(.086, .06, .03), lambda x, y, z, a: .010 - armhole(1, .110)(x, y, z, a), lambda x, y, z, a: .010 - armhole(-1, .110)(x, y, z, a), offset=.0145, relax=20, thick=.004, bridge=60); on(b); big = max(b.loops(), key=lambda l: len(l["p"]))
    return [b.mesh("vest", "brocade", 0), piping("edge", big, .0036, "satin", 1)] + [piping("arm", l, .0030, "satin", 1) for l in b.loops() if l is not big and len(l["p"]) < len(big["p"])] + [buttons([.010] * 4, [1.215, 1.170, 1.125, 1.080], .0070, .020, "silver", 2), sewn("chain", [tube(np.array([at(x, 1.150 - .030 * np.sin((x - .012) / .078 * np.pi), .021) for x in np.linspace(.012, .090, 24)]), .0014, 5)[:2]] + put([B(.020, .003)], at(.055, 1.112, .022), (.3, 0, 1)), "silver", 2)], {"hide": [{"y": [1.08, 1.30], "arm": [-9, .02], "back": 1}]}


@garment("fang-platforms")
def _():
    L = Last(off=.0040, toe=.010, point=.002); T_, th = .046, .22; f = lambda p: .050 - p[:, 1] - .050 * smooth(.03, .09, p @ L.d) + .085 * smooth(.112, .140, p @ L.d); p, t = cut_(L, f); s = L.sole(lambda u: T_, wide=.0060, ytop=.004); heel = heel_post(th, T_, .030, .034, L, square=True)
    ms = [piece("upper", p, t, "vinyl", 0), piece("sole", *s, "leather", 1), piece("heel", *heel, "leather", 1)]; st = [over_foot(L, u, .0056) for u in (.070, .094)]; ms += [piece("straps", *merge([(q.p, q.t) if hasattr(q, "p") else q for q in st]), "vinyl", 0)]; F = [tube(np.array([toe_at(L, .199, -.006, x), toe_at(L, .201, -.030, x)]), np.array([.0056, .0006]), 8)[:2] for x in (-.013, .013)]
    return pair(ms + [piece("bat", *on_toe(L, [B(.026, .005)], .104, .066), "silver", 2), piece("fangs", *merge(F), "pearl", 2)]), {"heel": th, "lift": lift_of(th, T_), "hide": []}


def cut_(L, f):
    import garments
    return garments.cut(L.points(), L.tris(), f)


def leg_marks(ys, step, build, out=.0045, seed=0):
    P = []
    for j, y in enumerate(ys):
        for a in np.arange(0, PI2, step) + (j % 2) * step / 2 + seed: q, d = on_shin(y, a, out); P += put(build(j), q, d)
    return merge(P)


@garment("bat-stockings")
def _():
    sh = Shell(below(.80), legs_only, offset=.0018, relax=1, thick=0); m = leg_marks((.13, .20, .27, .34, .41), PI2 / 3, lambda j: [B(.0155, .0012)], .0022); return [sh.mesh("tights", "stocking", 0, hem=False), pair([piece("bats", *m, "satin", 1, w=skin_near(m[0]))])[0]] + [ruffle("top", l, .016, down=(0, 1, 0), zone=1, flare=.1) for l in sh.loops() if len(l["p"]) > 14], NO


@garment("fang-choker")
def _():
    on(); q, n = collar(1.492, .0040); c = q[0]; P = [tube(np.array([[s * .0085, -.012, .002], [s * .0080, -.024, .003], [s * .0070, -.034, .002]]), np.array([.0040, .0028, .0003]), 9)[:2] for s in (1, -1)]; return [finish("band", *tube(q, .0115, 8, closed=True, flat=.22, up=n)[:2], "velvet", 0, w="neck"), finish("fangs", *merge(shift(P, c)), "pearl", 1, w="neck"), finish("bat", *merge(put([B(.026, .004)], c + [0, -.003, .004], (0, 0, 1))), "silver", 2, w="neck")], NO


@garment("bat-drops")
def _():
    return ear([("bats", shift([B(.0165, .0022)], (0, -.030, 0)) + [tube(np.array([[0, 0, 0], [0, -.026, 0]]), .0006, 5)[:2]], "silver", 0), ("stones", [gem((0, -.002, .001), .0036, 8, .7), gem((0, -.046, 0), .0050, 8, .8)], "gem", 1)])


@garment("coffin-lunchbox")
def _():
    o = coffin2d(.110, .165) - [0, .165]; c = o.mean(0); body_ = cut(o, .050); f = cut(c + (o - c) * .82, .008); r = np.c_[o, 0 * o[:, 0]]; k = np.linspace(0, np.pi, 18); h = tube(np.stack([.026 * np.cos(k), .026 * np.sin(k), 0 * k], 1), .0042, 8)[:2]
    return slung([("box", [body_], "vinyl", 0), ("panel", shift([f], (0, 0, .025)) + [h], "vinyl", 1), ("metal", shift([tube(r, .0030, 6, closed=True)[:2], B(.034, .006)], (0, 0, .026))[:1] + shift([B(.034, .006)], (0, -.062, .031)) + [boxy((.008, .010, .003), (s * .040, -.050, .026), .3) for s in (1, -1)], "silver", 2)], .115, .0030, .034, ("silver", 2))


@garment("midnight-cocktail")
def _():
    from glitz import turned
    g = turned([(.0005, -.055), (.026, -.055), (.027, -.052), (.005, -.047), (.0035, -.010), (.006, .005), (.030, .030), (.036, .052), (.036, .060)]); j = turned([(.0005, .012), (.022, .022), (.0315, .040), (.0325, .050), (.0005, .050)]); g, j = [(p + [0, .050, .012], t) for p, t in (g, j)]
    return in_hand([("glass", [g], "crystal", 0), ("juice", [j], "gem", 1), ("bat", shift([tube(np.array([[.020, .030, .010], [.034, .110, 0]]), .0013, 5)[:2]] + shift([B(.020, .003)], (.035, .116, 0)), (0, .050, .012)), "satin", 2)], .006, "rod")


@garment("umbra-wings")
def _():
    return wings([[[0, 0], [.05, .16], [.13, .25], [.27, .30], [.44, .27], [.41, .18], [.40, .08], [.32, .11], [.27, .00], [.20, .04], [.13, -.07], [.07, -.03]]], "satin", 0, ("velvet", 1, .0062), [(0, .19, .15, .018, "star"), (0, .30, .19, .012, "star"), (0, .11, .09, .012, "star")], beat=.42)


@garment("bat-bow")
def _():
    c, n = on_hair(-.72, .62, .026); return [H("bow", put(bow(.062, .036, .05), c, n), "satin", 0), H("bat", put([B(.044, .007)], c + n * .020, n), "velvet", 1), H("stone", put([gem((0, 0, 0), .0085, 10, .6)], c + n * .027, n), "gem", 2)], NO


# ================================================================ PATCHWORK LAB
def stitched(c, name, paths, zone=2, r=.0016, step=5.0, L=.018):
    """A seam on a skirt with cross stitches over it."""
    ms = [c.lines(name, paths, r, "satin", zone)]; X = []
    for d, v in paths:
        d, v = np.asarray(d, float), np.asarray(v, float); s = np.linspace(0, 1, max(int((abs(d[-1] - d[0]) + 120 * abs(v[-1] - v[0])) / step), 3)); k = np.linspace(0, 1, len(d)); vert = abs(d[-1] - d[0]) < 100 * abs(v[-1] - v[0])
        for u in s[1:-1]: D, V_ = np.interp(u, k, d), np.interp(u, k, v); X.append(((D - 3.0, D + 3.0), (V_, V_)) if vert else ((D, D), (V_ - L, V_ + L)))
    return ms + [c.lines(name + "x", X, r * 1.15, "satin", zone, out=.004)]


def patch(c, name, spots, zone, kind="cotton", w=.036, sh="square"):
    o = {"square": np.array([[-1, -1], [1, -.9], [.95, 1], [-.9, .95]]) * w, "heart": heart2(w * 1.2)}[sh]; return c.sew(name, spots, lambda q, m, i: put([pillow(o, .0026, 3)], q + m * .001, m, roll=.25 * np.sin(i * 7)), kind, zone)


@garment("patchwork-dress")
def _():
    b = body(climb(scoop(.092, .040, .022), .108), 1.080, sleeve_at=.108, off=.0072); sk = skirt("skirt", "cotton", 1.095, .640, .190, folds=8, fold=.022, rows=26, n=176, zone=0, power=.72, legs=.45, clear=.012, sway=.6); n1 = skirt("net", "tulle", 1.08, .600, .185, folds=17, fold=.022, rows=14, n=150, zone=1, power=.7, legs=.45, clear=.006, sway=.8); on(b, sk); c = Cloth(sk)
    ms = [b.mesh("bodice", "cotton", 0), n1, sk, W1(1.090, .0100, "leather", 1, .0160)] + puff(-.22, .42, .032, "cotton", 1, trim="satin", neck=.108) + stitched(c, "seams", [((k * 45 + 10, k * 45 + 10), (.04, .98)) for k in range(8)] + [(np.linspace(0, 360, 160), .62 + .03 * np.sin(np.radians(np.linspace(0, 360, 160)) * 4))])
    ms += [patch(c, "patches", [(k * 45 + 32, (.36, .82)[k % 2]) for k in range(8)], 1), patch(c, "hearts", [(-12, .40), (168, .42)], 2, "satin", .030, "heart"), seam([(.004 * np.sin(y * 60), y) for y in np.linspace(1.36, 1.115, 30)], .0014, "satin", 2, .009), sewn("cross", [tube(np.array([at(x + d, y, .0105) for d in (-.010, 0, .010)]), .0015, 5)[:2] for x, y in [(0, y) for y in np.linspace(1.345, 1.125, 11)]], "satin", 2), piping("neck", neckline(b), .0032, "satin", 2)]; return ms, {"arms": 12, "hide": [torso(.72, 1.34)]}


@garment("stitched-tee")
def _():
    b = body(climb(scoop(.092, .036, .020), .104), 1.150, arms=.42, off=.0085, loose=True, fit=.05); on(b); ms = [b.mesh("tee", "cotton", 0)] + [piping("neck", neckline(b), .0042, "knit", 1)] + [piping("hem", l, .0032, "knit", 1) for l in b.loops() if l["p"][:, 1].mean() < 1.2 or l["arm"].mean() > .3]
    g = lambda x, y: at(x, y, .0105); sk_ = [sphere((0, .004, 0), .030, 18, 12, (1.05, .95, .10)), boxy((.016, .012, .0028), (0, -.028, 0), .4)]; ey = [HT(.0085, .003), HT(.0085, .003)]; ms += [sewn("skull", put(sk_, g(0, 1.265), (0, 0, 1)), "satin", 1), sewn("eyes", put(shift([ey[0]], (.012, .002, .0045)) + shift([ey[1]], (-.012, .002, .0045)) + shift(bow(.020, .012, 0), (0, .036, .003)), g(0, 1.265), (0, 0, 1)), "satin", 2), sewn("stitches", [tube(np.array([g(x + d, y - d * .4) for d in (-.008, .008)]), .0014, 5)[:2] for x, y in [(-.080 + .012 * k, 1.200 + .002 * k) for k in range(7)]] + [tube(np.array([g(-.084 + .08 * u, 1.200 + .013 * u) for u in np.linspace(0, 1, 12)]), .0012, 5)[:2]], "satin", 2)]; return ms, {"hide": [torso(1.19, 1.36), sleeve(.05, .30)]}


@garment("mad-lab-coat")
def _():
    b = Shell(above(1.085), jacket_open(.012, .030, 1.08, 1.46), scoop(.078, .055, .022), arms_to(1.30), offset=.0160, relax=20, bridge=60, thick=.004); sk = open_front(skirt("tails", "cotton", 1.110, .600, .110, folds=5, fold=.016, rows=22, n=220, zone=0, power=.9, clear=.025, legs=.45, sway=.5), 5, 12); on(b, sk); c = Cloth(sk); col, e = lapels(b, "cotton", 0, 1.26, .012, .046, .034)
    ms = [b.mesh("coat", "cotton", 0), sk] + col + bind("edge", sk, 5, 12, .0028, "satin", 1) + [piping("cuff", l, .0060, "satin", 1) for l in sleeves_of(b)] + [W1(1.100, .0085, "cotton", 0, .0265), buttons([.020, .020, .020], [1.23, 1.18, 1.13], .0070, .023, "satin", 2), sewn("pocket", [boxy((.026, .026, .003), at(.070, 1.270, .020), .3)], "cotton", 0), sewn("pens", [tube(np.array([at(.060 + .010 * i, 1.285, .024), at(.060 + .010 * i, 1.318, .024)]), .0030, 7)[:2] for i in range(3)] + put([HT(.012, .003)], at(.070, 1.268, .0255), (0, 0, 1)), "satin", 1), c.sew("pockets", [(42, .28), (-42, .28)], lambda q, m, i: put([boxy((.040, .036, .004), (0, 0, .003), .3)], q, m), "cotton", 0)]
    return ms + [c.sew("splats", [(60, .75), (72, .60), (-50, .82), (-75, .66), (150, .7), (200, .8), (240, .55)], lambda q, m, i: put([sphere((0, 0, 0), .018, 12, 8, (1, 1, .12))] + [sphere((.026 * np.cos(k), .026 * np.sin(k), 0), .006 + .003 * np.sin(k * 3), 8, 6, (1, 1, .2)) for k in range(6)], q + m * .002, m), "vinyl", 2)], {"arms": 12, "hide": [sleeve(.05, 1.22), {"y": [.70, 1.34], "arm": [-9, .05], "back": 1}]}


@garment("patch-mini")
def _():
    sk = skirt("mini", "denim", 1.050, .765, .045, folds=5, fold=.008, rows=20, n=168, zone=0, power=.9, legs=.65, clear=.010, sway=.3, ragged=.018); on(sk); c = Cloth(sk); return [sk] + belt(1.046, .0110, "leather", 1, .0145) + stitched(c, "seams", [((22, 28), (.10, .96)), ((-34, -28), (.10, .96)), ((120, 124), (.1, .96)), ((205, 200), (.1, .96)), ((285, 290), (.1, .96))]) + [patch(c, "patches", [(5, .62), (75, .50), (160, .62), (240, .5), (318, .40)], 1, "wool", .034), patch(c, "heart", [(-6, .30)], 2, "satin", .020, "heart")], {"arms": 6, "hide": [torso(.82, 1.02)]}


@garment("bolt-boots")
def _():
    L, ms, ex, r_ = boot("leather", 0, .335, .20, .040, (.030, .033), ("leather", 1), .004, .006, cuff=(.0060, "leather", 1)); S, M = [], []
    for y in (.115, .165, .215, .265): q, d = on_shin(y, 0, .016); w = [on_shin(y, a, .0135)[0] for a in np.linspace(-.75, .75, 12)]; S.append(tube(np.array(w), .0038, 6, flat=.5)[:2])
    for a in (np.pi / 2,):
        for y in (.10, .235): q, d = on_shin(y, a, .010); M += put([tube(np.array([[0, 0, 0], [0, 0, .014]]), .0072, 10)[:2], tube(np.array([[0, 0, .013], [0, 0, .0135], [0, 0, .022], [0, 0, .0225]]), np.array([.001, .0135, .0135, .001]), 6)[:2]], q, d)
    return pair(ms + [piece("laces", *merge(S), "satin", 2), piece("bolts", *merge(M), "silver", 2)]), ex


@garment("odd-stockings")
def _():
    sh, ms, ex = socks(.70, "knit", 0, ("knit", 1, .0052), [(y, y + .030) for y in np.arange(.13, .66, .062)]); return ms, ex


@garment("mad-goggles")
def _():
    G_, L_, S = [], [], []
    for s in (1, -1):
        c, n = on_hair(s * .30, .78, .036); G_ += put([tube(np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a + z], 1), w, 8, closed=True)[:2] for a in [np.linspace(0, PI2, 34, endpoint=False)] for r, z, w in ((.029, 0, .0058), (.029, .010, .0044))], c, n); L_ += put([sphere((0, 0, .004), .026, 18, 10, (1, 1, .35))], c, n); S += put([sphere((.034 * np.cos(a), .034 * np.sin(a), .004), .0032, 7, 5) for a in np.arange(6) * PI2 / 6], c, n)
    from hair import scalp
    a = np.linspace(.62, PI2 - .62, 70); el = .78 - .30 * smooth(0, 1, 1 - np.abs(a - np.pi) / 2.55); q = np.array([scalp(np.array([x if x < np.pi else x - PI2]), np.array([e]), .030)[0] for x, e in zip(a, el)]); q = gaussian_filter1d(q, 2, axis=0, mode="nearest"); u = q - (HEAD_C + [0, .02, 0]); u /= np.linalg.norm(u, axis=1, keepdims=True); a1, a2 = on_hair(.085, .80, .040)[0], on_hair(-.085, .80, .040)[0]
    return [H("frames", G_ + [tube(np.array([a1, (a1 + a2) / 2 + [0, .003, .003], a2]), .0040, 7)[:2]] + S, "silver", 0), H("strap", [tube(q, .0110, 8, flat=.22, up=u)[:2]], "leather", 1), H("lenses", L_, "crystal", 2)], NO


@garment("bolt-earrings")
def _():
    z = np.array([[-.004, .0], [.007, .0], [.002, -.013], [.009, -.013], [-.005, -.036], [-.001, -.018], [-.008, -.018]]); return ear([("bolts", shift([cut(z * 1.15, .0030)], (0, -.004, 0)), "gold", 0), ("studs", [gem((0, .001, .002), .0042, 8, .7)], "gem", 1)])


@garment("voltage-belt")
def _():
    p, n = waist_ring(1.060, .0150, .004, 180); m = p[0] + n[0] * .012; z = np.array([[-.010, .026], [.014, .026], [.002, .004], [.017, .004], [-.012, -.030], [-.002, -.005], [-.016, -.005]]); d = [tube(np.stack([.036 * np.cos(a), .036 * np.sin(a), 0 * a], 1), .0040, 8, closed=True)[:2] for a in [np.linspace(0, PI2, 44, endpoint=False)]]; T_ = [q for i in range(16, 165, 11) for q in put([tube(np.array([[0, -.012, 0], [0, .012, 0]]), .0058, 9)[:2]], p[i] + n[i] * .006, n[i])]
    return [W("belt", [tube(p, .0150, 10, closed=True, flat=.2, up=n)[:2]], "leather", 0), W("dial", put(d + [sphere((0, 0, -.002), .034, 24, 12, (1, 1, .12))], m, n[0]) + T_, "silver", 1), W("bolt", put([cut(z, .006)], m + n[0] * .005, n[0]) + [sphere(p[i] + n[i] * .006 + [0, .014, 0], .0040, 8, 6) for i in range(16, 165, 11)], "glow", 2)], NO


@garment("specimen-jar-bag")
def _():
    a = np.linspace(0, PI2, 40, endpoint=False); jar = lathe_([(.0005, -.150), (.044, -.150), (.050, -.142), (.050, -.050), (.042, -.036), (.0005, -.036)]); lid = [lathe_([(.0005, -.038), (.043, -.038), (.045, -.034), (.045, -.018), (.040, -.013), (.0005, -.013)])]; blob = [sphere((0, -.100, 0), .027, 18, 12, (1, .9, 1))] + [tube(np.stack([.022 * np.cos(k) + .010 * np.cos(k) * e, -.108 - .030 * e, .022 * np.sin(k) + .008 * np.sin(e * 5 + k)], 1), .0060 * (1.15 - e), 7)[:2] for k in np.arange(7) * PI2 / 7 for e in [np.linspace(0, 1, 7)]]
    ey = [sphere((0, -.094, .024), .0115, 14, 10)]; return slung([("glass", [jar], "crystal", 0), ("lid", lid + [sphere((.030 * np.sin(i * 2.4), -.065 - .010 * (i % 7), .030 * np.cos(i * 2.4)), .0026, 6, 5) for i in range(7)], "silver", 2), ("creature", blob, "gem", 1), ("eye", ey, "pearl", 2), ("pupil", [sphere((0, -.094, .0345), .0052, 10, 7, (1, 1, .5))], "leather", 1)], .125, .0026, .034, ("silver", 2))


def lathe_(prof, n=40):
    from glitz import turned
    return turned(prof, n)


@garment("bubbling-flask")
def _():
    fl = lathe_([(.0005, 0), (.034, .001), (.037, .006), (.013, .058), (.011, .064), (.011, .086), (.014, .089)]); br = lathe_([(.0005, .003), (.0325, .004), (.0345, .008), (.0190, .040), (.0005, .040)]); sm = [sphere((.012 * np.sin(i * 2.1) * (1 + .15 * i), .096 + .013 * i, .008 * np.cos(i * 1.7)), .0060 + .0020 * (i % 3), 12, 8) for i in range(6)]; up = lambda P: shift(P, (0, .012, .010)); return in_hand([("glass", up([fl]), "crystal", 0), ("brew", up([br]), "glow", 1), ("bubbles", up(sm + [sphere((.017 * np.cos(i * 2.4), .012 + .004 * i, .017 * np.sin(i * 2.4)), .0030, 7, 5) for i in range(6)]), "crystal", 2)], .010, "cup")


@garment("stitched-heart")
def _():
    ms, c = pendant(.115, .060, .0010, .0056, "silver", 0); c = c + [0, -.026, .005]; X = [tube(np.array([[x - .004, y + .003, .0085], [x + .004, y - .003, .0085]]), .0009, 5)[:2] for x, y in [(-.002 + .005 * np.sin(k * 1.3), .012 - .0062 * k) for k in range(6)]] + [tube(np.array([[-.002 + .005 * np.sin(k * 1.3), .014 - .0062 * k, .0080] for k in np.linspace(0, 5.6, 16)]), .0008, 5)[:2]]; return ms + [finish("heart", *merge(put([pillow(heart2(.024), .0080, 6)], c, (0, 0, 1))), "vinyl", 1), finish("stitches", *merge(put(X, c, (0, 0, 1))), "satin", 2)], NO
