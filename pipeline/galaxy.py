"""Galaxy World, part one: celestial features, Cosmic Cadet, Hologram Pop and Orbit Couture."""
from atelier import *
from jewels import face_at, through
from monster import T, W1, at, big, cut_, head_side, horn, lathe_, leg_marks, mirror, pointed_ear, tail_line
from spooky import cut, moon2d

IR = {"pattern": "iridescent"}  # cloth that shifts colour as she turns
PS = lambda r, d=.003, k=.42, n=5: facet(star2(r, k, n), d)
HT = lambda r, d=.004: cut(heart2(r), d)
loop = lambda n=48: np.linspace(0, PI2, n, endpoint=False)


def orbit(R, w, dip=.32, roll=-.30, n=54, sides=7, flat=None, a0=0.0, a1=PI2):
    """A ring seen at a slant, for planets that face the viewer (z)."""
    c = a1 - a0 > PI2 - .01; a = np.linspace(a0, a1, n, endpoint=not c); q = np.stack([np.cos(a) * R, np.sin(a) * R * np.sin(dip), np.sin(a) * R * np.cos(dip)], 1); s, k = np.sin(roll), np.cos(roll); q = np.stack([q[:, 0] * k - q[:, 1] * s, q[:, 0] * s + q[:, 1] * k, q[:, 2]], 1); ax = np.array([-s * np.cos(dip), k * np.cos(dip), -np.sin(dip)])
    return tube(q, w, sides, closed=c, **({} if flat is None else {"flat": flat, "up": np.tile(ax, (len(q), 1))}))[:2]


def saturn(r, R=1.8, w=.22, dip=.34, roll=-.30, at_=(0, 0, 0)):
    """(planet, ring) as local parts."""
    return shift([sphere((0, 0, 0), r, 22, 15)], at_), shift([orbit(r * R, r * w, dip, roll, flat=.22), orbit(r * (R - .38), r * .07, dip, roll)], at_)


def shard(c, d, h, r, n=6, tip=.30, base=.7, turn_=.3):
    """A crystal with flat, separate faces, growing from c along d."""
    d = np.asarray(d, float); d = d / np.linalg.norm(d); x = np.cross(d, [0, 0, 1.0] if abs(d[2]) < .9 else [1.0, 0, 0]); x /= np.linalg.norm(x); y = np.cross(d, x); a = np.arange(n) * PI2 / n + turn_; P = np.stack([np.asarray(c) + d * h * k + np.outer(np.cos(a) * w, x) * r + np.outer(np.sin(a) * w, y) * r for k, w in ((0, base), (.22, 1.0), (1 - tip, .88), (1, .01))], 1).reshape(-1, 3); t = grid_tris(n, 4, True); q = P[t]; ctr = np.asarray(c) + d * h * .5
    if (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) * (q.mean(1) - ctr)).sum() < 0: t = t[:, ::-1]
    p = P[t].reshape(-1, 3); return p, np.arange(len(p)).reshape(-1, 3)


def rocketlet(h):
    """(body, trim) of a small plump rocket standing along y, middle at the origin."""
    u = np.linspace(0, 1, 16); b = [lathe_([(.0005, -h * .36)] + [(max(h * .165 * np.sin(np.pi * np.clip(.18 + .82 * k, 0, 1)) ** .8, .0005), h * (-.36 + .86 * k)) for k in u], 22)]; f = [cut(np.array([[s * .10, .02], [s * .30, -.28], [s * .29, -.46], [s * .10, -.36]]) * h, h * .05) for s in (1, -1)] + [boxy((h * .025, h * .16, h * .10), (0, -h * .30, h * .15), .5)]
    f += [lathe_([(max(h * .172 * np.sin(np.pi * np.clip(.18 + .82 * k, 0, 1)) ** .8, .0005), h * (-.36 + .87 * k)) for k in np.linspace(.70, 1, 8)], 22), tube(np.stack([np.cos(loop(22)) * h * .068, h * .12 + np.sin(loop(22)) * h * .068, 0 * loop(22) + h * .150], 1), h * .018, 6, closed=True)[:2]]; return b, f


def round_arm(t, off, w, flat=None, n=52, tilt=0.0):
    a = np.linspace(0, 360, n, endpoint=False); q = [on_arm(t + tilt * np.sin(np.radians(x)), x, off) for x in a]; return tube(np.array([k[0] for k in q]), w, 8, closed=True, **({} if flat is None else {"flat": flat, "up": np.array([k[1] for k in q])}))[:2]


def arms(name, parts, kind, zone): return finish(name, *merge(parts), kind, zone, torso=False, arm=1.0)


def round_leg(y, off, w, flat=.3, n=44): return tube(np.array([on_shin(y, k, off)[0] for k in loop(n)]), w, 7, closed=True, flat=flat, up=np.array([on_shin(y, k, 0)[1] for k in loop(n)]))[:2]


def quilt(base, amp, pitch, y0=0.0, apitch=.19):
    """Offset for padded cloth: rolls across the body and round the arms."""
    return lambda x, y, z, a: base + amp * np.where(a > .08, np.abs(np.sin(np.pi * a / apitch)), np.abs(np.sin(np.pi * (y - y0) / pitch))) ** .55


def stuck(parts, x0, y0, out=.0105, roll=0.0):
    """A flat print or patch that follows the cloth it sits on: local x, y are kept, local z stands off."""
    c, s_ = np.cos(roll), np.sin(roll); P = []
    for p, t in parts:
        p = np.asarray(p, float); x, y = x0 + p[:, 0] * c - p[:, 1] * s_, y0 + p[:, 0] * s_ + p[:, 1] * c; key = np.round(np.c_[x, y] / .002).astype(int); u, inv = np.unique(key, axis=0, return_inverse=True); z = np.array([at(a * .002, b * .002, 0)[2] for a, b in u]); bad = ~np.isfinite(z); z[bad] = np.nanmedian(z); P.append((np.stack([x, y, z[inv.ravel()] + out + p[:, 2]], 1), t))
    return P


# ================================================================ STAR SIGNALS (creature features)
@garment("signal-antennae")
def _():
    S, B_ = [], []
    for s in (1, -1): c, n = head_side(s, .42, 1.0, .008); k = np.linspace(0, 1, 40); q = c + np.stack([s * (.012 * k + .052 * k ** 1.7) + .0045 * np.cos(k * 40) * np.sin(k * np.pi) ** .5, .118 * k, .020 * k + .0045 * np.sin(k * 40) * np.sin(k * np.pi) ** .5], 1); S += [tube(q, .0024, 8)[:2], sphere(c, .0075, 12, 8, (1, .6, 1))]; B_.append(sphere(q[-1] + [s * .003, .010, 0], .0135, 18, 12))
    return [H("springs", S, "silver", 0), H("lights", B_, "glow", 1)], NO


@garment("crystal-crest")
def _():
    P, Q = [], []
    for i, (a, e, h) in enumerate(((0, .86, .086), (.36, .88, .066), (-.36, .88, .066), (.72, .84, .048), (-.72, .84, .048), (.17, .97, .044), (-.17, .97, .044), (1.05, .78, .032), (-1.05, .78, .032))): c, n = on_hair(a, e, .008); P.append(shard(c, n * [1.1, .4, .25] + [0, 1.0, 0], h, h * .135)); Q.append(shard(c + [.006 * np.sign(a + .01), 0, .008], n * [1.8, .4, .7] + [0, .8, 0], h * .42, h * .085, turn_=.9))
    return [H("crystals", P, "crystal", 0), H("roots", Q, "gem", 1)], NO


@garment("finned-ears")
def _():
    F, R_ = [], []
    for s in (1, -1):
        c, n = head_side(s, 1.46, .02, .010); r = [c + np.array([s * .012 * np.cos(a) ** 2 + s * L * np.cos(a) * .9, L * np.sin(a) * 1.0, -L * .42]) for a, L in zip(np.linspace(-.55, 1.15, 6), (.040, .058, .074, .088, .082, .060))]; rows = []
        for q in r: rows.append(np.linspace(c + (q - c) * .04, q, 9) + np.outer(np.sin(np.linspace(0, np.pi, 9)), [0, 0, .008]))
        G_ = np.array(rows); from scipy.interpolate import CubicSpline
        k = np.linspace(0, 5, 41); G_ = CubicSpline(np.arange(6), G_)(k); G_[:, :, :] = c + (G_ - c) * (1 - .10 * np.abs(np.sin(k * np.pi)))[:, None, None]; p = G_.reshape(-1, 3); t = grid_tris(41, 9); F += [(p, t), (p + [0, 0, -.0012], t[:, ::-1])]; R_ += [tube(q, np.linspace(.0032, .0012, 9), 6)[:2] for q in G_[::8]] + [tube(G_[:, -1], .0014, 5)[:2], sphere(c, .011, 14, 9, (.6, 1.1, 1))]
    return [H("fins", F, "wing", 0), H("ribs", R_, "pearl", 1)], NO


@garment("comet-tail")
def _():
    q, k = tail_line(1.05, .34, .36); w = .006 + .030 * np.sin(np.pi * np.clip(k * .92, 0, 1)) ** 1.2; g = np.random.default_rng(9); tn = np.gradient(q, axis=0); tn /= np.linalg.norm(tn, axis=1, keepdims=True); P, K, P2, K2 = [], [], [], []
    for i in range(26):
        ph = i * 2.4; o = np.cross(tn, [0, .3, 1.0]); o /= np.linalg.norm(o, axis=1, keepdims=True); u = np.cross(tn, o); r = w * (.35 + .65 * ((i * .618) % 1)); e = int(40 + 19 * ((i * .381) % 1)); a = ph + k * (2.4 + .8 * np.sin(i)); c = q + o * (np.cos(a) * r)[:, None] + u * (np.sin(a) * r)[:, None]; m = tube(c[:e], .0052 * np.sin(np.pi * np.clip(.10 + .88 * np.linspace(0, 1, e), 0, 1)) ** .7, 6)[:2]; (P if i % 3 else P2).append(m); (K if i % 3 else K2).append(np.repeat(k[:e], 6))
    S, KS = [], []
    for i in range(16): j = int(18 + i * 2.6); d = g.normal(0, 1, 3); d /= np.linalg.norm(d); S += put([PS(.007 + .007 * ((i * .618) % 1), .003, .38, 4)], q[min(j, 59)] + d * (w[min(j, 59)] + .010), (0, 0, 1) if i % 2 else (.4, .2, -1)); KS.append(k[min(j, 59)])
    S += put([PS(.036, .012)], q[-1] + tn[-1] * .012, (.3, 0, 1)); KS.append(1.0); return [T("trail", P, K, "satin", 0), T("streaks", P2, K2, "glow", 1), T("stars", S, KS, "glow", 2)], NO


@garment("crystal-tail")
def _():
    q, k = tail_line(1.0, .30, .34); tn = np.gradient(q, axis=0); tn /= np.linalg.norm(tn, axis=1, keepdims=True); P, K, R_, KR = [], [], [], []
    for n, j in enumerate(range(1, 58, 5)): r = .024 * (1 - .62 * k[j]); P.append(shard(q[j] - tn[j] * r * 1.1, tn[j], r * 2.5, r, 7, .42, .5, n * .4)); K.append(k[j]); R_.append(sphere(q[j] - tn[j] * r * 1.25, r * .42, 10, 7)); KR.append(k[j])
    P.append(shard(q[-1], tn[-1], .070, .013, 6, .6)); K.append(1.0); return [T("crystals", P, K, "gem", 0), T("joints", R_, KR, "gold", 1)], NO


@garment("star-freckles")
def _():
    M = []
    for s in (1, -1):
        for x, y, r in ((.030, 1.604, .0030), (.041, 1.609, .0046), (.052, 1.603, .0032), (.046, 1.596, .0026), (.060, 1.612, .0024), (.036, 1.594, .0020)): p, n = face_at(s * x, y); M.append(through("star", put([PS(r, r * .30)], p + n * .0004, n, roll=x * 90), "gem", 0, p))
    for x, y, r in ((0, 1.6165, .0026), (.0065, 1.610, .0018), (-.0060, 1.6105, .0020)): p, n = face_at(x, y); M.append(through("star", put([PS(r, r * .30)], p + n * .0004, n), "gem", 0, p))
    return M, NO


def drawn(pts, w=.00075, out=.0008, m=22):
    """A fine line laid on the face through (x, y) points."""
    pts = np.array(pts, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; u = np.linspace(0, L[-1], m); return tube(np.array([(lambda q: q[0] + q[1] * out)(face_at(np.interp(v, L, pts[:, 0]), np.interp(v, L, pts[:, 1]))) for v in u]), w, 6)[:2]


@garment("circuit-lines")
def _():
    M = []
    for s in (1, -1):
        A_ = [[(.069, 1.640), (.060, 1.622), (.060, 1.604), (.047, 1.594)], [(.072, 1.628), (.066, 1.616), (.066, 1.590), (.054, 1.578)]]
        for i, q in enumerate(A_): q = [(s * x, y) for x, y in q]; e, n = face_at(*q[-1]); mid = face_at(*q[1])[0]; M += [through("line", [drawn(q)], "glow", 0, mid), through("node", put([sphere((0, 0, .0004), .0024, 12, 8, (1, 1, .4))], e, n), "gem", 1, e)]
    q = [(0, 1.722), (0, 1.702), (.007, 1.694), (0, 1.687), (-.007, 1.694), (0, 1.702)]; c, n = face_at(0, 1.6945); return M + [through("mark", [drawn(q, m=30)], "glow", 0, c), through("node", put([gem((0, 0, 0), .0034, 8, .5)], c, n), "gem", 1, c)], NO


@garment("orbit-brow")
def _():
    p, n = face_at(0, 1.700); g = put([sphere((0, 0, .0010), .0066, 18, 12, (1, 1, .6))], p, n); r = put([orbit(.0118, .0010, .34, -.35, 40, 6)] , p + n * .0036, n); d = []
    for x, y, q in ((.0185, 1.697, .0022), (-.0185, 1.697, .0022), (.0275, 1.694, .0015), (-.0275, 1.694, .0015)): c, m = face_at(x, y); d.append(through("moon", put([gem((0, 0, 0), q, 8, .5)], c, m), "gem", 1, c))
    return [through("planet", g, "gem", 0, p), through("ring", r, "gold", 1, p)] + d, NO


@garment("star-fangs")
def _():
    P = []
    for s in (1, -1): p, n = face_at(s * .0125, 1.5715); e = np.linspace(0, 1, 6)[:, None]; P.append(through("fang", [tube(p + [0, .0006, -.0006] + np.array([0, -.0066, .0006]) * e, .0021 * (1 - e[:, 0] ** 1.5) + .0002, 9)[:2]], "pearl", 0, p)); P.append(through("star", put([PS(.0022, .0008)], p + [0, -.0010, .0022], n), "gem", 1, p))
    return P, NO


# ================================================================ COSMIC CADET
@garment("puffer-spacesuit")
def _():
    sh = Shell(scoop(.074, .030, .020, 1.470), above(.150), arms_to(1.74), offset=quilt(.0190, .0210, .086, apitch=.23), relax=40, bridge=80, thick=.004); on(sh); g = lambda x, y, o=.026: at(x, y, o + .004); q, n = collar(1.468, .0150); ms = [sh.mesh("suit", "satin", 0), finish("neck", *tube(q, .0165, 12, closed=True, flat=.75, up=n)[:2], "vinyl", 1, w="neck")] + [piping("cuff", l, .0115, "vinyl", 1) for l in sh.loops() if l["p"][:, 1].mean() < 1.40]
    r = rocketlet(.036); ms += [W1(1.066, .0170, "vinyl", 1, .0330, .5), sewn("panel", [boxy((.046, .032, .008), g(0, 1.262, .030), .35)], "vinyl", 1), sewn("keys", [sphere(g(-.028 + .0185 * i, 1.274, .039), .0062, 12, 8, (1, 1, .6)) for i in range(4)] + [boxy((.030, .0060, .003), g(0, 1.250, .039), .3)], "glow", 2)]
    return ms + [sewn("badge", put([sphere((0, 0, 0), .020, 20, 10, (1, 1, .14))], g(.074, 1.335, .024), (.5, .1, 1)), "vinyl", 1), sewn("rocket", put(r[0] + r[1], g(.074, 1.335, .028), (.5, .1, 1), roll=-.5), "glow", 2), sewn("clasp", put([boxy((.022, .015, .006), (0, 0, 0), .3)], g(0, 1.066, .040), (0, 0, 1)), "silver", 2)], {"hide": [torso(.18, 1.42), sleeve(-.2, 1.68)]}


@garment("bubble-helmet")
def _():
    c = np.array([0, 1.655, -.012]); a = np.linspace(-1.02, np.pi / 2, 26); g = lathe_([(max(.188 * np.cos(x), .0005), .186 * np.sin(x)) for x in a], 64); y0, r0 = .186 * np.sin(-1.02), .188 * np.cos(-1.02); rim = [tube(np.stack([np.cos(loop(70)) * r, 0 * loop(70) + y0 + d, np.sin(loop(70)) * r], 1), w, 10, closed=True)[:2] for r, d, w in ((r0 + .001, 0, .0105), (r0 + .010, -.016, .0085))]
    L_ = [sphere((s * (r0 + .013), y0 + .002, .006), .0155, 16, 11, (.7, 1, 1)) for s in (1, -1)]; an = [tube(np.array([[r0 + .016, y0, 0], [r0 + .030, y0 + .060, 0], [r0 + .034, y0 + .130, 0]]), np.array([.0026, .0022, .0018]), 7)[:2]]; L_.append(sphere((r0 + .034, y0 + .138, 0), .0095, 14, 10))
    f = lambda P: shift(P, c); return [H("glass", f([g]), "clear", 0), H("rim", f(rim + an), "vinyl", 1), H("lights", f(L_), "glow", 2)], {"hide": []}


@garment("space-puffer-jacket")
def _():
    b = Shell(above(1.075), jacket_open(.006, .012), scoop(.078, .046, .020), arms_to(1.70), offset=quilt(.0215, .0200, .072, apitch=.21), relax=45, bridge=140, thick=.005); on(b); big_ = max(b.loops(), key=lambda l: len(l["p"])); ms = [b.mesh("jacket", "vinyl", 0, extras=IR), piping("edge", big_, .0085, "knit", 1)] + [piping("cuff", l, .0120, "knit", 1) for l in sleeves_of(b)]
    k = [on_front(.013, y, .034) for y in (1.36, 1.27, 1.18, 1.09)]; return ms + [sewn("pull", [boxy((.0050, .0110, .0026), q, .4) for q in k], "silver", 2), sewn("badge", put([sphere((0, 0, 0), .021, 20, 10, (1, 1, .12))] + shift([PS(.014, .004)], (0, 0, .004)), at(.076, 1.310, .033), (.45, 0, 1)), "silver", 2)], {"hide": [sleeve(.05, 1.63), {"y": [1.11, 1.33], "arm": [-9, .05], "back": 1}]}


@garment("mission-tee")
def _():
    b = body(climb(scoop(.092, .036, .020), .104), 1.120, arms=.46, off=.0088, loose=True, fit=.05); on(b); g = lambda x, y: at(x, y, .0112); r = rocketlet(.076); o = [orbit(.047, .0026, .42, -.35, a0=2.7, a1=PI2 + .5)]
    return [b.mesh("tee", "cotton", 0)] + [piping("neck", neckline(b), .0042, "knit", 1)] + [piping("hem", l, .0034, "knit", 1) for l in b.loops() if l["p"][:, 1].mean() < 1.2 or l["arm"].mean() > .3] + [sewn("moon", stuck([disc(.050, .0016, 44)], 0, 1.262, .0045), "satin", 1), sewn("rocket", stuck([(p * [1, 1, .30], t) for p, t in r[0]], 0, 1.262, .0085, -.6), "satin", 2), sewn("fins", stuck([(p * [1, 1, .33], t) for p, t in r[1]] + [(p * [1, 1, .05], t) for p, t in o], 0, 1.262, .0092, -.6), "satin", 0)], {"hide": [torso(1.16, 1.36), sleeve(.05, .34)]}


@garment("flight-trousers")
def _():
    b = pants("trousers", "cotton", 1.050, .085, .0105, flare=.004, baggy=.010, relax=14); on(b); g = lambda x, y, o=.016: at(x, y, o); P, F = [], []
    for s in (1, -1): P += put([boxy((.034, .046, .010), (0, 0, 0), .35)], g(s * .108, .690, .010), (s * .9, 0, 1)); F += put([boxy((.036, .013, .004), (0, .034, .009), .3)], g(s * .108, .690, .010), (s * .9, 0, 1))
    m, f = merge(P), merge(F); kn = lambda q: skin_near(q, 20, soft=.05); return [b.mesh("trousers", "cotton", 0)] + belt(1.042, .0140, "vinyl", 1, .0155) + [piping("cuff", l, .0100, "knit", 1) for l in b.loops() if l["p"][:, 1].mean() < .3] + [finish("pockets", *m, "cotton", 0, torso=False, w=kn(m[0])), finish("flaps", *f, "vinyl", 1, torso=False, w=kn(f[0]))] + pair([piece("stripe", *merge([tube(np.array([on_shin(y, 1.35, .0185)[0] for y in np.linspace(.44, .13, 14)]), .0050, 6, flat=.4)[:2]]), "satin", 2)]), {"hide": [torso(.12, 1.02)]}


@garment("moon-boots")
def _():
    L, ms, ex, r_ = boot("vinyl", 0, .300, .10, .036, (.036, .038), ("leather", 1), .002, .013, cuff=(.0135, "velvet", 1)); R_ = [round_leg(y, .0135, .0155, .75) for y in (.110, .155, .200, .245)]; S = [tube(np.array([on_shin(y, a, .0290)[0] for a in np.linspace(-.8, .8, 14)]), .0048, 7, flat=.5)[:2] for y in (.133, .178, .223)]
    return pair(ms + [piece("rolls", *merge(R_), "vinyl", 0), piece("straps", *merge(S), "glow", 2), piece("star", *on_toe(L, [PS(.017, .006)], .120, .066), "glow", 2)]), ex


@garment("jetpack")
def _():
    y0 = 1.225; z0 = -ray(np.array([0, y0, 0]), np.array([0, 0, -1.0])) - .050; M_, T_, F_ = [], [], []
    for s in (1, -1): x = s * .058; f = lambda P: shift(P, (x, y0, z0)); M_ += f([lathe_([(.0005, -.105), (.030, -.105), (.047, -.080), (.049, .060), (.036, .100), (.014, .122), (.0005, .126)], 30)]); T_ += f([lathe_([(.015, -.104), (.034, -.150), (.030, -.150), (.012, -.108)], 24)] + [lathe_([(.0495, y), (.0520, y + .003), (.0520, y + .012), (.0495, y + .015)], 30) for y in (-.050, .045)] + [sphere((0, .132, 0), .0105, 12, 8)]); F_ += f([lathe_([(.0005, -.125), (.022, -.150), (.026, -.180), (.014, -.225), (.0005, -.262)], 20)])
    M_ += [boxy((.030, .070, .024), (0, y0, z0 + .006), .4)]; st = [tube(gaussian_filter1d(np.array([[s * .066, 1.420, on_front(s * .07, 1.40, .014)[2] - .055], [s * .092, 1.395, .035], [s * .102, 1.330, .070], [s * .118, 1.240, .035], [s * .110, 1.190, -.050], [s * .060, 1.190, z0 + .02]]).repeat(5, 0), 2.5, axis=0, mode="nearest"), .0078, 8, flat=.4)[:2] for s in (1, -1)]; st += put([PS(.024, .008)], (0, y0 + .01, z0 - .019), (0, 0, -1))
    return [finish("tanks", *merge(M_), "vinyl", 0, w="chest"), finish("fittings", *merge(T_ + st), "satin", 1, w="chest"), finish("flames", *merge(F_), "glow", 2, w="chest", sway=np.full(len(merge(F_)[0]), .15))], NO


@garment("cadet-gloves")
def _():
    sh, ms, ex = gloves(1.42, kind="vinyl", off=.0048, trim=("vinyl", 1, .0095)); return ms + pair([arms("rolls", [round_arm(t, .0075, .0092, .7) for t in (1.52, 1.62)], "vinyl", 0), arms("dial", put([sphere((0, 0, 0), .0115, 16, 10, (1, 1, .4))], *on_arm(1.72, 20, .008)), "glow", 1)]), ex


@garment("gravity-belt")
def _():
    p, n = waist_ring(1.062, .0165, .010, 170); c = p[0] + n[0] * .008; B_ = [boxy((.016, .020, .011), p[i] + n[i] * .012 + [0, -.004, 0], .4) for i in (22, 38, 132, 148)]; S = put([PS(.017, .006)], c + n[0] * .007, n[0]) + [sphere(p[i] + n[i] * .023, .0050, 10, 7) for i in (22, 38, 132, 148)]
    return [W("belt", [tube(p, .0140, 10, closed=True, flat=.28, up=n)[:2]] + B_, "vinyl", 0), W("buckle", put([lathe_z(.027, .010)], c, n[0]), "silver", 1), W("lights", S, "glow", 2)], NO


def lathe_z(r, d, n=36):
    """A round-edged disc facing z."""
    p, t = lathe_([(.0005, 0), (r * .86, 0), (r, d * .35), (r * .92, d), (r * .74, d * .8), (.0005, d * .7)], n); return p[:, [0, 2, 1]], np.asarray(t)[:, ::-1]


@garment("mission-headset")
def _():
    p, up, _b = band(.030, .004, .6, lo=-.02); e = [head_side(s, 1.50, .02, .022) for s in (1, -1)]; C, G_ = [], []
    for c, n in e: C += put([lathe_z(.034, .020)], c - n * .006, n); G_ += put(shift([PS(.017, .005)], (0, 0, .018)), c - n * .006, n)
    m0 = e[0][0] + [.004, -.018, .010]; m1 = np.array([.030, 1.558, .166]); k = np.linspace(0, 1, 18)[:, None]; mic = m0 * (1 - k) + m1 * k + np.outer(np.sin(k[:, 0] * np.pi), [.034, -.010, .030]); return [H("band", [tube(p, .0060, 8, flat=.45, up=up)[:2], tube(mic, .0022, 7)[:2]], "vinyl", 0), H("cups", C + [sphere(m1, .0090, 14, 10, (1.2, .9, .9))], "satin", 1), H("stars", G_, "glow", 2)], NO


@garment("bubble-blaster")
def _():
    """A wand that makes planets out of bubbles."""
    r = tube(np.stack([np.cos(loop(40)) * .036, .245 + np.sin(loop(40)) * .036, 0 * loop(40)], 1), .0048, 9, closed=True)[:2]; o = orbit(.056, .0030, .34, -.30); g = np.random.default_rng(5); b_ = [sphere((x, y, z), q, 18, 12) for x, y, z, q in ((.0, .245, .0, .031), (.050, .325, .02, .019), (-.030, .345, -.01, .025), (.020, .395, .015, .013), (-.055, .405, .02, .010), (.062, .385, -.01, .009))]
    return in_hand([("wand", [tube(np.array([[0, -.085, 0], [0, .208, 0]]), .0062, 10)[:2], sphere((0, -.090, 0), .0105, 14, 10), r], "vinyl", 0), ("ring", shift([o], (0, .245, 0)) + [tube(np.array([[0, y, 0], [0, y + .010, 0]]), .0082, 10)[:2] for y in (.060, .085, .110)], "gold", 1), ("bubbles", b_, "crystal", 2)], .006, "rod")


@garment("rocket-bag")
def _():
    b, f = rocketlet(.190); c = (0, -.100, 0); return slung([("body", shift([(p * [1.25, 1, 1.05], t) for p, t in b], c), "vinyl", 0), ("fins", shift([(p * [1.25, 1, 1.05], t) for p, t in f], c), "vinyl", 1), ("window", shift([sphere((0, .0228, .030), .0125, 16, 10, (1, 1, .4))] + [lathe_([(.0005, -.066), (.012, -.070), (.015, -.080), (.008, -.100), (.0005, -.112)], 18)], c), "glow", 2)], .125, .0024, .034, ("silver", 1))


# ================================================================ HOLOGRAM POP
@garment("light-wave-dress")
def _():
    b = body(square(1.318, .076, 1.36), 1.070, off=.0068); sk = skirt("skirt", "vinyl", 1.085, .730, .115, folds=6, fold=.012, rows=26, n=190, zone=0, power=.75, legs=.6, clear=.010, sway=.35, extras=IR); reshape(sk, lambda a, y: (y, 1 + .035 * np.sin((1.085 - y) * 88))); on(b, sk); c = Cloth(sk); d = np.linspace(0, 360, 200)
    ms = [b.mesh("bodice", "vinyl", 0, extras=IR), sk] + [c.lines(f"wave{z}", [(d, v + .030 * np.sin(np.radians(d) * 8)) for v in vs], .0042, "glow", z) for z, vs in ((1, (.30, .74)), (2, (.52, .95)))]; q = [(x, 1.205 + .012 * np.sin(x * 95)) for x in np.linspace(-.105, .105, 44)]
    return ms + [seam(q, .0034, "glow", 1, .0105), seam([(x, y - .022) for x, y in q], .0034, "glow", 2, .0105, "seam2"), W1(1.082, .0095, "vinyl", 0, .0165), piping("neck", neckline(b), .0036, "glow", 1), piping("hem", hem_ring(sk), .0036, "glow", 1)], {"arms": 8, "hide": [torso(.80, 1.28)]}


@garment("prism-corset")
def _():
    b = body(sweetheart(1.312, .030, .035), 1.060, dip=.04, off=.0070, bridge=60); on(b); P = []
    for s in (1, -1):
        for x0, x1 in ((.012, .016), (.050, .042), (.090, .072)): q = np.array([at(s * (x0 + (x1 - x0) * u), 1.315 - .235 * u - (.02 if x0 < .02 else 0), .0095) for u in np.linspace(0, 1, 18)]); q = q[np.isfinite(q).all(1)]; P.append(tube(q, .0030, 6)[:2])
    g = [facet(np.array([[0, 1], [.62, .2], [.38, -1], [-.38, -1], [-.62, .2]]) * r, r * .42) for r in (.017, .012, .009)]; J_ = [x for y, i in ((1.268, 0), (1.222, 1), (1.186, 2)) for x in put([g[i]], at(0, y, .011), (0, 0, 1))]; return [b.mesh("corset", "vinyl", 0, extras=IR), sewn("bones", P, "glow", 1), sewn("prisms", J_, "crystal", 2), sewn("straps", [shoulder_strap(s, .082, r=.0044) for s in (1, -1)], "vinyl", 0)] + [piping("top", neckline(b), .0038, "glow", 1)], {"hide": [torso(1.09, 1.27)]}


@garment("inflatable-skirt")
def _():
    sk = skirt("skirt", "vinyl", 1.055, .775, .105, folds=1, fold=0, rows=54, n=170, zone=0, power=.62, legs=.55, clear=.012, sway=.25, extras=IR); reshape(sk, lambda a, y: (y, 1 + .105 * np.abs(np.sin(np.pi * (1.055 - y) / .056)) ** .6)); on(sk); c = Cloth(sk); return [sk, W1(1.055, .0125, "vinyl", 1, .0165), piping("hem", hem_ring(sk), .0060, "vinyl", 1), c.sew("valve", [(24, .30)], lambda q, m, i: put([lathe_z(.012, .008), sphere((0, 0, .010), .0058, 12, 8)], q + m * .002, m), "satin", 2), c.sew("stars", [(-18, .50), (52, .70), (-62, .72), (110, .50), (160, .72), (210, .50), (258, .70)], lambda q, m, i: put([PS(.024, .008)], q + m * .001, m, roll=i), "glow", 2)], {"arms": 10, "hide": [torso(.83, 1.03)]}


@garment("prism-raincoat")
def _():
    b = Shell(above(1.085), jacket_open(.014, .030, 1.08, 1.46), scoop(.080, .050, .022), arms_to(1.60), offset=lambda x, y, z, a: .0180 + .012 * smooth(.2, 1.2, a), relax=20, bridge=60, thick=.003); sk = open_front(skirt("tails", "crystal", 1.105, .640, .150, folds=5, fold=.016, rows=22, n=220, zone=0, power=.85, clear=.028, legs=.45, sway=.6), 5, 12); on(b, sk); col, e = lapels(b, "crystal", 0, 1.34, .014, .050, .020)
    return [b.mesh("coat", "crystal", 0), sk] + col + bind("edge", sk, 5, 12, .0040, "glow", 1) + [piping("cuff", l, .0060, "glow", 1) for l in sleeves_of(b)] + [W1(1.098, .0100, "vinyl", 1, .0300), finish("rim", *tube(e, .0028, 6)[:2], "glow", 1), buttons([.022] * 3, [1.300, 1.235, 1.165], .0100, .030, "gem", 2)], {"arms": 12, "hide": []}


@garment("hover-platforms")
def _():
    L = Last(off=.0040, toe=.008, point=.003); T_, th = .062, .20; f = lambda p: .046 - p[:, 1] - .046 * smooth(.03, .09, p @ L.d) + .080 * smooth(.118, .146, p @ L.d); p, t = cut_(L, f); s = L.sole(lambda u: T_, wide=.0080, ytop=.004); low = L.sole(lambda u: T_ * .30, wide=.0125, ytop=-.018); st = [(q.p, q.t) if hasattr(q, "p") else q for q in [over_foot(L, u, .0070) for u in (.078,)]]
    ms = [piece("upper", p, t, "vinyl", 0), piece("sole", *s, "crystal", 0), piece("light", *low, "glow", 1), piece("heel", *heel_post(th, T_, .034, .040, L, square=True), "crystal", 0), piece("strap", *merge(st), "vinyl", 0)]; q = np.array([on_shin(.115, k, .0050)[0] for k in loop(40)])
    return pair(ms + [piece("ankle", *tube(q, .0068, 8, closed=True, flat=.5)[:2], "vinyl", 0), piece("stars", *on_toe(L, [PS(.018, .006)], .100, .066), "glow", 2)]), {"heel": th, "lift": lift_of(th, T_), "hide": []}


@garment("laser-visor")
def _():
    from jewels import EAR, worn_morphs
    n, m = 73, 12; u = np.linspace(-1, 1, n); v = np.linspace(-1, 1, m); X = np.repeat(u * .084, m); Y = 1.6335 + np.tile(v, n) * (.0205 - .0065 * np.repeat(np.abs(u) ** 3, m)); Z = .1655 - 5.3 * np.abs(X) ** 2.25 - 0 * Y; q = np.stack([X, Y, Z], 1); t = grid_tris(n, m); t = t if normals(q, t)[:, 2].mean() > 0 else t[:, ::-1]; G_ = q.reshape(n, m, 3); mk = lambda nm, parts, k, z: (lambda g: finish(nm, g[0], g[1], k, z, w="head", morphs=worn_morphs(g[0])))(merge(parts)); S = [tube(np.concatenate([G_[:, -1], G_[::-1, 0]]), .0026, 7, closed=True)[:2]]
    for s in (1, -1): e = G_[-1 if s > 0 else 0].mean(0); S.append(tube(np.array([e, e + [s * .004, .004, -.045], np.array(EAR) * [s, 1, 1] + [s * .002, .002, .004], np.array(EAR) * [s, 1, 1] + [s * .002, -.014, -.014]]), .0040, 8, flat=.6)[:2])
    y = 1.6335; x = np.linspace(-.076, .076, 50); beam = tube(np.stack([x, y + 0 * x, .1672 - 5.3 * np.abs(x) ** 2.25], 1), .0019, 6)[:2]; return [mk("frame", S, "vinyl", 0), mk("beam", [beam], "glow", 1), mk("shield", [(q, t), (q - [0, 0, .0012], t[:, ::-1])], "lens", 2)], NO


@garment("glow-bangles")
def _():
    return [arms(f"ring{z}", [round_arm(t, .0085, .0038, None, 48, .012 * (-1) ** i) for i, t in enumerate(ts)], "glow", z) for z, ts in ((0, (1.62, 1.77)), (1, (1.67, 1.82)), (2, (1.72,)))], NO


@garment("light-line-tights")
def _():
    sh = Shell(below(1.02), legs_only, offset=.0016, relax=1, thick=0); P, Q = [], []
    for a in (.35, 1.75): P.append(tube(np.array([on_shin(y, a + .16 * np.sign(np.sin(y * 32)) * min(1, abs(np.sin(y * 32)) * 4), .0034)[0] for y in np.linspace(.07, .47, 90)]), .0021, 6)[:2])
    for y in (.150, .285, .420): c, d = on_shin(y, .35, .0040); Q += put([PS(.0115, .0030)], c, d)
    m, q = merge(P), merge(Q); return [sh.mesh("tights", "stocking", 0, hem=False)] + pair([piece("lines", *m, "glow", 1, w=skin_near(m[0])), piece("stars", *q, "glow", 1, w=skin_near(q[0]))]), NO


@garment("pixel-heart-bag")
def _():
    s = .0165; rows = ["0110110", "1111111", "1111111", "0111110", "0011100", "0001000"]; P, Q = [], []
    for j, r in enumerate(rows):
        for i, v in enumerate(r):
            if v == "1": (Q if (i, j) in ((1, 1), (2, 1), (1, 2)) else P).append(boxy((s * .49, s * .49, .020), ((i - 3) * s, -.030 - j * s, 0), .12, 16, 10))
    return slung([("pixels", P, "vinyl", 0), ("shine", Q + [boxy((s * .49, s * .49, .020), ((i - 3) * s, -.030 - j * s, 0), .12, 16, 10) for i, j in ((5, 2), (4, 3))], "glow", 1)], .125, .0024, .034, ("vinyl", 0))


@garment("pixel-star-earrings")
def _():
    s = .0052; q = [(0, 3), (0, 2), (-1, 1), (0, 1), (1, 1), (-3, 0), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (3, 0), (-1, -1), (0, -1), (1, -1), (0, -2), (0, -3)]; f = lambda k: [boxy((s * .5, s * .5, .0028), (x * s, -.034 + y * s, 0), .12, 12, 8) for x, y in k]; return ear([("pixels", f([k for k in q if abs(k[0]) + abs(k[1]) > 1]), "vinyl", 0), ("light", f([k for k in q if abs(k[0]) + abs(k[1]) <= 1]) + [tube(np.array([[0, 0, 0], [0, -.018, 0]]), .0007, 5)[:2]], "glow", 1)])


@garment("jelly-star-clips")
def _():
    A_, B_ = [], []
    for i, (a, e, r) in enumerate(((.92, .52, .026), (1.12, .36, .019), (.74, .66, .017), (-.98, .50, .022), (-1.16, .34, .015))): c, n = on_hair(a, e, .024); (A_ if i % 2 == 0 else B_).extend(put([pillow(star2(r), .009, 6)], c, n, roll=i))
    return [H("stars", A_, "crystal", 0), H("more", B_, "glow", 1)], NO


@garment("hologram-fan")
def _():
    n = 11; A_ = np.linspace(-1.12, 1.12, n); P, R_ = [], []
    for i, a in enumerate(A_): d, x = np.array([np.sin(a), np.cos(a), 0]), np.array([np.cos(a), -np.sin(a), 0]); r = np.array([d * .050 - x * .008, d * .050 + x * .008, d * .205 + x * .026, d * .218, d * .205 - x * .026]) + [0, .02, .0016 * (i % 2)]; P.append((np.r_[r, r - [0, 0, .001]], np.array([[0, 1, 2], [0, 2, 3], [0, 3, 4], [5, 7, 6], [5, 8, 7], [5, 9, 8]]))); R_.append(tube(np.array([[0, .02, .003], d * .200 + [0, .02, .003]]), .0016, 5)[:2])
    t = np.linspace(-1.2, 1.2, 50); return in_hand([("leaf", P, "crystal", 0), ("ribs", R_ + [sphere((0, .02, .003), .0075, 12, 8)], "silver", 1), ("lights", [tube(np.stack([np.sin(t) * r, .02 + np.cos(t) * r, 0 * t + .0045], 1), .0021, 6)[:2] for r in (.110, .160, .212)], "glow", 2)], .006, "rod")


# ================================================================ ORBIT COUTURE
def planet_ring(y, R, w, tilt, kind, zone, n=150, flat=.16, name="ring", dz=0.0, sway=.25):
    """A great flat ring round the wearer, held out from the body."""
    a = loop(n); q = np.stack([np.sin(a) * R, y + tilt[0] * np.sin(a) + tilt[1] * np.cos(a), np.cos(a) * R + dz], 1); return finish(name, *tube(q, w, 10, closed=True, flat=flat, up=np.tile([0, 1.0, 0], (n, 1)))[:2], kind, zone, w="hips", sway=np.full(n * 10, sway))


@garment("ringed-planet-gown")
def _():
    b = body(sweetheart(1.305, .028, .03), 1.080, dip=.04, off=.0066, bridge=60); sk = skirt("globe", "satin", 1.085, .530, .245, folds=1, fold=0, rows=40, n=180, zone=0, power=1, legs=.35, clear=.008, sway=.25, extras=IR)
    k = lambda y: np.clip((1.085 - y) / .555, 0, 1); G_ = sk.p; a, u = np.arctan2(G_[:, 0], G_[:, 2]), k(G_[:, 1]); r0 = np.hypot(G_[:, 0], G_[:, 2]); r = np.maximum(r0 * (1 - smooth(0, .3, u)) + smooth(0, .3, u) * 0, .100 + .235 * np.sin(np.pi * np.clip(u * .90 + .06, 0, 1)) ** .75) + .003 * np.sin(u * 60); r = np.maximum(r, np.interp(G_[:, 1], [.5, .95, 1.09], [.16, .165, .10])); sk.p = np.stack([np.sin(a) * r, G_[:, 1], np.cos(a) * r], 1); weld(sk); on(b, sk); c = Cloth(sk); d = np.linspace(0, 360, 220); y = .800
    ms = [b.mesh("bodice", "satin", 0, extras=IR), sk] + [c.lines("bands", [(d, v + .018 * np.sin(np.radians(d) * 3 + v * 9)) for v in (.22, .36, .66, .80)], .0070, "satin", 2, flat=.25)] + [planet_ring(y, .415, .034, (.085, -.045), "satin", 1), planet_ring(y, .463, .0065, (.095, -.050), "gold", 1, flat=1), planet_ring(y, .372, .0045, (.076, -.040), "gold", 1, flat=1)]
    A_ = [tube(np.array([[np.sin(q) * .300, y + .085 * .8 * np.sin(q) - .045 * .8 * np.cos(q), np.cos(q) * .300], [np.sin(q) * .385, y + .085 * .93 * np.sin(q) - .045 * .93 * np.cos(q), np.cos(q) * .385]]), .0028, 6)[:2] for q in np.arange(6) * PI2 / 6 + .3]; ms += [finish("struts", *merge(A_), "gold", 1, w="hips", sway=np.full(len(merge(A_)[0]), .25)), W1(1.082, .0085, "gold", 1, .0150), piping("top", neckline(b), .0034, "gold", 1), piping("hem", hem_ring(sk), .0040, "gold", 1)]
    return ms + [sewn("stars", [q for x, y_, r_ in ((0, 1.252, .013), (.036, 1.225, .008), (-.038, 1.215, .009), (.018, 1.180, .007), (-.020, 1.165, .008), (.058, 1.262, .007), (-.060, 1.265, .007), (.0, 1.125, .010)) for q in put([PS(r_, .0035)], at(x, y_, .0095), (x * 5, 0, 1))], "gem", 2)], {"arms": 26, "hide": [torso(.60, 1.24)]}


@garment("nebula-wrap-top")
def _():
    b = body(one_shoulder(1.332), 1.120, dip=.02, off=.0066); on(b); P = []
    for i in range(5): q = np.array([at(x, 1.150 + .020 * i + (.42 + .06 * i) * (x + .10) * .62 * (1 + .5 * (x > .02) * (x - .02) * 6), .0110) for x in np.linspace(-.105, .098, 30)]); q = q[np.isfinite(q).all(1)]; P.append(tube(gaussian_filter1d(q, 1.5, axis=0, mode="nearest"), .0105 * np.sin(np.linspace(.35, np.pi - .35, len(q))) ** .6, 9, flat=.40, up=np.tile([0, 0, 1.0], (len(q), 1)))[:2])
    p_, r_ = saturn(.0165); c = at(-.050, 1.200, .020); return [b.mesh("top", "satin", 0, extras=IR), sewn("folds", P, "satin", 0)] + edges(b, .0030, "gold", 1) + [sewn("ring", put(r_, c, (-.4, 0, 1)), "gold", 1), sewn("planet", put(p_, c, (-.4, 0, 1)), "pearl", 2)], {"hide": [torso(1.15, 1.27)]}


@garment("planet-hem-skirt")
def _():
    sk = skirt("skirt", "satin", 1.062, .560, .175, folds=8, fold=.018, rows=26, n=180, zone=0, power=.85, legs=.5, clear=.010, sway=.6, extras={"pattern": "stars"}); on(sk); c = Cloth(sk); H1, H2 = [], []
    ms = [sk, W1(1.062, .0110, "gold", 1, .0150), piping("hem", hem_ring(sk), .0070, "satin", 1), c.lines("orbit", [(np.linspace(0, 360, 200), .84 + .030 * np.sin(np.radians(np.linspace(0, 360, 200)) * 3))], .0024, "gold", 1)]; spots = [(k * 40 + 14, .80 + .05 * (-1) ** k) for k in range(9)]; r = lambda i: .020 + .010 * ((i * .618) % 1)
    return ms + [c.sew("planets", spots, lambda q, m, i: put([(p * [1, 1, .55], t) for p, t in saturn(r(i))[0]], q + m * .008, m), "pearl", 2), c.sew("rings", spots, lambda q, m, i: put(saturn(r(i), roll=-.3 + .5 * (i % 2))[1], q + m * .012, m), "gold", 1)], {"arms": 10, "hide": [torso(.66, 1.04)]}


@garment("eclipse-coat")
def _():
    b = Shell(above(1.085), jacket_open(.012, .028, 1.08, 1.46), scoop(.078, .050, .022), arms_to(1.74), offset=lambda x, y, z, a: .0165 + .008 * smooth(.2, 1.2, a) * smooth(1.76, 1.5, a), relax=20, bridge=60, thick=.004); sk = open_front(skirt("tails", "wool", 1.108, .330, .175, folds=6, fold=.020, rows=28, n=220, zone=0, power=.9, clear=.026, legs=.45, sway=.6), 6, 24); on(b, sk); c = Cloth(sk); q, n = collar(1.462, .0230); ks = np.linspace(0, 1, 7); C = np.stack([q * (1 - k) + (q + n * .062 + [0, .062, 0]) * k + n * .012 * np.sin(k * np.pi) for k in ks], 1); a0 = np.arctan2(q[:, 0] - q[:, 0].mean(), q[:, 2] - q[:, 2].mean()); keep = np.argsort(np.where(a0 < 0, a0 + PI2, a0)); C = C[keep][8:-8]; m_ = len(C); p = C.reshape(-1, 3); t = grid_tris(m_, 7); o = p - [0, 0, 0]; o = o * [1, 0, 1]; t = t if (normals(p, t) * o).sum() > 0 else t[:, ::-1]; nn = normals(p, t); w = bone_mix(len(p), chest=.85, neck=.15)
    return [b.mesh("coat", "wool", 0), sk, finish("collar", p, t, "wool", 0, w=w), finish("inside", p - nn * .003, t[:, ::-1], "satin", 1, w=w), finish("rim", *tube(C[:, -1], .0044, 7)[:2], "gold", 1, w="chest")] + bind("edge", sk, 6, 24, .0046, "satin", 1) + [piping("cuff", l, .0085, "satin", 1) for l in sleeves_of(b)] + [W1(1.100, .0110, "satin", 1, .0290), sewn("sun", put([lathe_z(.024, .008)], at(0, 1.100, .040), (0, 0, 1)), "gold", 2), sewn("moon", put([sphere((.006, .003, .010), .019, 22, 12, (1, 1, .28))], at(0, 1.100, .040), (0, 0, 1)), "satin", 0), c.sew("phases", [(d_, v) for d_ in (40, 320, 90, 270, 140, 220) for v in (.45, .62, .79)], lambda q_, m, i: put([cut(moon2d(.020), .004)] if i % 3 != 1 else [sphere((0, 0, 0), .019, 20, 10, (1, 1, .14))], q_ + m * .002, m), "gold", 2)], {"arms": 14, "hide": [sleeve(.05, 1.68), {"y": [.75, 1.33], "arm": [-9, .05], "back": 2}]}


@garment("saturn-hat")
def _():
    M_ = hat_axes((.10, -.10)); c = HAT_C; ms = []; k = dense([(.0005, .118), (.050, .108), (.084, .070), (.096, .020), (.097, -.004)], 26); p, t, g = spun(c, M_, k[:, 0], k[:, 1]); b = dense([(.128, -.002), (.150, .001), (.205, .003), (.212, .000), (.205, -.003), (.150, -.004), (.128, -.002)], 22); q, t2, g2 = spun(c, M_, b[:, 0], b[:, 1], n=120); b3 = dense([(.226, -.001), (.232, .002), (.238, -.001), (.232, -.004), (.226, -.001)], 10); q3, t3, g3 = spun(c, M_, b3[:, 0], b3[:, 1], n=120)
    n0, n2 = g.shape[0], g2.shape[0]; S = []
    for i in range(6): a = i / 6; A_, B_ = g[int(a * n0), -1], g2[int(a * n2), 0]; C_, D_ = g2[int(a * n2), 11], g3[int(a * g3.shape[0]), 0]; S += [tube(np.array([A_, B_]), .0026, 6)[:2], tube(np.array([g2[int(a * n2), g2.shape[1] // 2], g3[int(a * g3.shape[0]), 5]]), .0020, 6)[:2]]
    return [H("planet", [(p, t)], "satin", 0), H("rings", [(q, np.asarray(t2)[:, ::-1]), (q3, np.asarray(t3)[:, ::-1])], "satin", 1), H("struts", S + [sphere(c + M_ @ np.array([0, .122, 0]) if M_.shape == (3, 3) else c + [0, .122, 0], .0085, 12, 8)], "gold", 2)], {"hide": [], "hat": 1.714}


@garment("pocket-planet-bag")
def _():
    r = .058; c = (0, -.080, 0); b = [sphere((0, 0, 0), r, 34, 22)]; bands = [tube(np.stack([np.cos(loop(50)) * np.sqrt(r * r - y * y) * 1.004, 0 * loop(50) + y + .003 * np.sin(loop(50) * 3), np.sin(loop(50)) * np.sqrt(r * r - y * y) * 1.004], 1), .0045, 7, closed=True, flat=.4, up=np.stack([np.cos(loop(50)), 0 * loop(50), np.sin(loop(50))], 1))[:2] for y in (-.030, -.012, .022, .038)]; return slung([("planet", shift(b, c), "satin", 0), ("bands", shift(bands, c), "satin", 1), ("ring", shift([orbit(.096, .0125, .34, -.28, flat=.16), orbit(.080, .0022, .34, -.28), sphere((0, .062, 0), .0085, 12, 8)], c), "gold", 2)], .125, .0022, .036, ("gold", 2))


@garment("orbit-heels")
def _():
    L = Last(off=.0032, point=.016); th, T_ = .54, .008; f = lambda p: .052 - p[:, 1] - .062 * smooth(.03, .10, p @ L.d) + .09 * smooth(.122, .148, p @ L.d); p, t = cut_(L, f); h = heel_post(th, T_, .015, .0050, L); hp = h[0].reshape(-1, 20, 3)[:-1].mean(1); S = [sphere(hp[i], r, 18, 12) for i, r in ((3, .0150), (6, .0110))]; R_ = []
    for i, r in ((3, .0240), (6, .0180)): ax = hp[-1] - hp[0]; ax /= np.linalg.norm(ax); x = np.cross(ax, [0, 0, 1.0]); x /= np.linalg.norm(x); y = np.cross(ax, x); a = loop(36); R_.append(tube(hp[i] + np.outer(np.cos(a) * r, x) + np.outer(np.sin(a) * r, y) + np.outer(np.cos(a) * r * .30, ax), .0020, 6, closed=True)[:2])
    p_, r_ = saturn(.0085); q = np.array([on_shin(.112, k, .0040)[0] for k in loop(40)]); return pair([piece("upper", p, t, "satin", 0), piece("sole", *L.sole(lambda u: T_, wide=.002, ytop=.004), "leather", 1), piece("heel", *h, "gold", 1), piece("planets", *merge(S), "pearl", 2), piece("rings", *merge(R_), "gold", 1), piece("toeplanet", *on_toe(L, p_, .110, .054), "pearl", 2), piece("toering", *on_toe(L, r_, .110, .054), "gold", 1), piece("strap", *tube(q, .0030, 7, closed=True)[:2], "gold", 1)]), {"heel": th, "lift": lift_of(th, T_), "hide": []}


@garment("solar-system-necklace")
def _():
    q, n = ring_points(lambda a: 1.440 - .030 * (np.cos(a) + 1) / 2, 150, off=.0060, zc=-.004); q2, n2 = ring_points(lambda a: 1.440 - .062 * (np.cos(a) + 1) / 2 ** 1, 150, off=.0065, zc=-.004); P, R_ = [], [tube(q, .0015, 6, closed=True)[:2], tube(q2, .0015, 6, closed=True)[:2]]; g = lambda i, k, r, ring=0: (P.extend(shift([sphere((0, 0, 0), r, 16, 11)], (q2 if k else q)[i] + (n2 if k else n)[i] * r * .8)), R_.extend(put([orbit(r * 1.75, r * .14)], (q2 if k else q)[i] + (n2 if k else n)[i] * r * .8, (n2 if k else n)[i])) if ring else None)
    g(0, 1, .0135, 1)
    for i, k, r, o in ((10, 1, .0068, 0), (140, 1, .0074, 0), (20, 1, .0090, 1), (130, 1, .0052, 0), (5, 0, .0050, 0), (145, 0, .0060, 0), (16, 0, .0064, 1), (134, 0, .0044, 0), (30, 1, .0045, 0), (120, 1, .0080, 1)): g(i, k, r, o)
    return [finish("wires", *merge(R_), "gold", 0), finish("planets", *merge(P[::2]), "gem", 1), finish("moons", *merge(P[1::2]), "pearl", 2)], NO


@garment("planet-drop-earrings")
def _():
    p_, r_ = saturn(.0120, at_=(0, -.034, 0)); w = [tube(np.array([[0, 0, 0], [0, -.022, 0]]), .0007, 5)[:2]]; return ear([("planets", p_ + shift([sphere((0, 0, 0), .0048, 12, 8)], (0, -.060, 0)), "gem", 0), ("rings", r_ + w + [tube(np.array([[0, -.045, 0], [0, -.057, 0]]), .0007, 5)[:2], sphere((0, 0, .001), .0032, 10, 7)], "gold", 1)])


@garment("satellite-fascinator")
def _():
    c, n = on_hair(.62, .84, .030); n = n + [0, .25, .25]; n /= np.linalg.norm(n); d = lathe_([(.0005, 0), (.022, .004), (.040, .016), (.048, .030), (.046, .031), (.037, .019), (.020, .007), (.0005, .003)], 34); d = (d[0][:, [0, 2, 1]], np.asarray(d[1])[:, ::-1]); k = [tube(np.array([[0, 0, .004], [0, 0, .044]]), .0020, 6)[:2], tube(np.array([[-.020, 0, -.006], [-.100, 0, -.006]]), .0026, 6)[:2], tube(np.array([[.020, 0, -.006], [.100, 0, -.006]]), .0026, 6)[:2], sphere((0, 0, -.008), .016, 16, 11)]; pn = [boxy((.030, .017, .0022), (s * .076, 0, -.006), .15) for s in (1, -1)]; ln = [tube(np.array([[s * .076 + x, -.017, -.003], [s * .076 + x, .017, -.003]]), .0009, 4)[:2] for s in (1, -1) for x in (-.015, 0, .015)]
    return [H("dish", put([d], c, n), "vinyl", 0), H("metal", put(k + ln, c, n), "gold", 1), H("panels", put(pn, c, n) + put([sphere((0, 0, .046), .0062, 12, 8)], c, n), "gem", 2)], NO


@garment("orbit-cuffs")
def _():
    a = np.linspace(0, 360, 60, endpoint=False); O = []
    for tl, w in ((.10, .0022), (-.12, .0022), (.0, .0040)): q = np.array([on_arm(1.72 + tl * np.sin(np.radians(x + 40)), x, .0110 + (.004 if tl else 0))[0] for x in a]); O.append(tube(q, w, 7, closed=True)[:2])
    P = [sphere(on_arm(1.72 + tl * np.sin(np.radians(x + 40)), x, .0150)[0], r, 14, 10) for tl, x, r in ((.10, 30, .0075), (-.12, 130, .0060), (.10, 230, .0052), (-.12, -20, .0068))]; return pair([arms("rings", O, "gold", 0), arms("moons", P, "gem", 1)]), NO


@garment("milky-gloves")
def _():
    sh, ms, ex = gloves(.36, kind="satin", trim=("gold", 1, .0030)); g = np.random.default_rng(11); S = []
    for i in range(46): u = i / 46; t = .44 + 1.15 * u; x = 70 + 360 * 1.1 * u + g.normal(0, 16); S += put([PS(.0030 + .0050 * g.uniform() ** 2, .0016, .4, 4 + i % 2)], *on_arm(t, x, .0038))
    return ms + pair([arms("stars", S, "gem", 2), arms("bow", put(shift([PS(.021, .006)], (0, 0, .004)), *on_arm(.42, 60, .006)), "gold", 1)]), ex


@garment("pocket-orrery")
def _():
    y = .115; R_ = [tube(np.array([[0, -.075, 0], [0, y, 0]]), .0045, 9)[:2], lathe_([(.0005, -.090), (.024, -.088), (.026, -.080), (.008, -.072), (.0005, -.070)], 24)]; P, Q = [sphere((0, y + .012, 0), .0200, 20, 13)], []
    for i, (r, s, a) in enumerate(((.045, .0075, .6), (.072, .0110, 2.6), (.102, .0090, 4.4), (.128, .0065, 5.6))):
        dip = .30 + .10 * i; k = orbit(r, .0014, dip, .18 * (-1) ** i, 60, 5); R_.append((k[0] + [0, y + .012, 0], k[1])); j = int(a / PI2 * 60) * 5; c = k[0][j:j + 5].mean(0) + [0, y + .012, 0]; Q.append(sphere(c, s, 16, 11)); R_ += shift([orbit(s * 1.7, s * .13)], c) if i in (1, 3) else []
    return in_hand([("brass", R_, "gold", 0), ("sun", P, "glow", 1), ("planets", Q, "gem", 2)], .0045, "rod")
