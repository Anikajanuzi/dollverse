"""Ocean Kingdom, part three: Surf Club, Reef Parade and Moon Tide."""
from atelier import *
from monster import HT, W1, at, cut_, head_side, lathe_, leg_marks, mirror
from ocean import SHELL, SHELLS, conch, fin, shell3, star3
from ocean_kit import drop2d, fish2d, fluke2d, scallop2d, seahorse2d, spire, wave2d
from ocean_two import RING, outside, dot, drops, fans, ring_beads, scalloped
from spooky import cut, moon2d

WV = lambda r, d=.004: cut(wave2d(r), d)
FSH = lambda r, d=.005: [pillow(fish2d(r), d, 4)]
hib = lambda r: lambda q, m, i: put(bloom(r, 5, .30, .66, i), q, m)
stam = lambda r: lambda q, m, i: put([tube(np.array([[0, 0, 0], [r * .25, r * .3, r * .7]]), r * .05, 5)[:2], sphere((r * .27, r * .33, r * .75), r * .10, 7, 5)], q, m)


# ================================================================ SURF CLUB
@garment("big-wave-rashguard")
def _():
    b = body(climb(lambda x, y, z, a: 1.448 - y, .100, 1.45), 1.165, arms=1.05, off=.0080, relax=20, loose=True, fit=.03); on(b); g = lambda x, y: at(x, y, .0085); ms = [b.mesh("guard", "vinyl", 0)] + [piping("hem", l, .0036, "satin", 1) for l in b.loops()]
    for k, z in ((0, 1), (1, 2)): ms.append(sewn("wave", [tube(np.array([g(x, 1.235 - .020 * k + .014 * np.sin(x * 42 + k)) for x in np.linspace(-.100, .100, 40)]), .0052 - .0014 * k, 6, flat=.4)[:2]], "satin", z))
    return ms + [sewn("sun", put([pillow(circle(.022, 26)[:, :2], .003, 3)], g(-.030, 1.305), (0, 0, 1)), "satin", 2), sewn("big", put([WV(.034, .004)], g(.018, 1.300) + [0, 0, .002], (0, 0, 1)), "satin", 1)], {"hide": [torso(1.20, 1.40), sleeve(-.1, .96)]}


@garment("beach-day-hoodie")
def _():
    b = body(climb(scoop(.092, .050, .026), .104), 1.140, arms=1.80, off=lambda x, y, z, a: .0130 + .012 * smooth(.2, 1.4, a) * smooth(1.82, 1.6, a), loose=True, fit=.07); on(b); g = lambda x, y: at(x, y, .0150); a = np.linspace(.55, PI2 - .55, 40); v = np.linspace(0, 1, 12); R_ = []
    for k in v: rr = .082 + .042 * np.sin(k * np.pi) + .010 * k; bk = np.maximum(-np.cos(a), 0); R_.append(np.stack([rr * np.sin(a) * 1.05, 1.462 - .010 * k + .030 * np.sin(k * np.pi) - .085 * k * bk ** 1.5, rr * np.cos(a) * .92 - .012 - .050 * bk * np.sin(k * np.pi)], 1))
    P = np.stack(R_, 1).reshape(-1, 3); t = grid_tris(40, 12); o = P * [1, 0, 1]; t = t if (normals(P, t) * o).sum() > 0 else t[:, ::-1]; w = bone_mix(len(P), chest=.9, neck=.1); ms = [b.mesh("hoodie", "knit", 0)] + [piping("rib", l, .0072, "knit", 1) for l in b.loops() if l["p"][:, 1].mean() < 1.20 or l["arm"].mean() > .5]
    return ms + [finish("hood", P, t, "knit", 0, w=w), finish("hoodin", P - normals(P, t) * .003, t[:, ::-1], "knit", 1, w=w), sewn("cords", [tube(np.array([g(s * .024 + .003 * np.sin(u * 5), 1.415 - .10 * u) for u in np.linspace(0, 1, 14)]), .0026, 6)[:2] for s in (1, -1)] + [q for s in (1, -1) for q in put(shell3(.0085), g(s * .022, 1.308), (0, 0, 1))], "satin", 2), sewn("tail", put([cut(fluke2d(.055) - [0, .030], .004)], g(0, 1.240), (0, 0, 1)), "satin", 2)], {"hide": [torso(1.18, 1.36), sleeve(0, 1.72)]}


@garment("hibiscus-board-shorts")
def _():
    b = Shell(below(1.045), above(.640), legs_only, offset=lambda x, y, z, a: .0085 + .014 * smooth(.95, .66, y), relax=14).drape(.03, gravity=.7, frames=16, bend=3, stiff=16); on(b); ms = [b.mesh("shorts", "cotton", 0), W1(1.040, .0125, "satin", 1, .0125)] + [piping("hem", l, .0044, "satin", 1) for l in b.loops() if l["p"][:, 1].mean() < .8]; F, E_ = [], []
    for i, (x, y) in enumerate(((.085, .900), (.060, .720), (-.090, .800), (-.055, .680), (-.075, .960), (.110, .800))): q = at(x, y, .0150); n = (x * 5, 0, 1); F += put(bloom(.030, 5, .25, .66, i), q, n); E_ += stam(.030)(q, n, i)
    return ms + [finish("flowers", *merge(F), "satin", 2, w=skin_near(merge(F)[0], 30, soft=.05)), finish("eyes", *merge(E_), "satin", 1, w=skin_near(merge(E_)[0], 30, soft=.05)), sewn("lace", put(bow(.024, .010, .06), at(0, 1.040, .020), (0, 0, 1)), "satin", 2)], {"hide": [torso(.70, 1.02)]}


@garment("sunset-sarong")
def _():
    sk = skirt("wrap", "cotton", 1.050, .230, .085, folds=7, fold=.014, rows=30, n=190, zone=0, power=.9, legs=.6, clear=.009, sway=.6, lift=lambda a, t: .52 * smooth(.25, 1, t) * np.exp(-(wrap(a + .55) / .50) ** 2)); on(sk); c = Cloth(sk); a = np.linspace(-15, 345, 200)
    return [sk, c.lines("bands", [(np.linspace(0, 360, 240), np.full(240, v)) for v in (.94, .97)], .0030, "satin", 1), c.sew("flowers", [(40, .30), (75, .55), (20, .70), (110, .75), (150, .45), (200, .70), (240, .40), (280, .68), (55, .86)], hib(.040), "satin", 1), c.sew("eyes", [(40, .30), (75, .55), (20, .70), (110, .75), (150, .45), (200, .70), (240, .40), (280, .68), (55, .86)], stam(.040), "satin", 2), W1(1.046, .0130, "cotton", 0, .0150), sewn("knot", put(bow(.050, .030, .15, droop=.4), at(-.070, 1.046, .020), (-.5, 0, 1)), "cotton", 0)], {"arms": 6, "hide": [torso(.76, 1.02)]}


@garment("dolphin-wetsuit-dress")
def _():
    b = body(climb(lambda x, y, z, a: 1.446 - y, .100, 1.45), .860, arms=.55, off=.0058, relax=10); on(b); g = lambda x, y: at(x, y, .0075); P = [sewn("side", [tube(np.array([g(s * (.060 + .030 * np.cos((y - 1.09) / .22 * np.pi * .5) * -1 + .030), y) for y in np.linspace(1.330, .880, 40)]), .0040, 6, flat=.4)[:2] for s in (1, -1)], "satin", 1)]
    d = np.array([[-.95, .06], [-.72, .22], [-.40, .34], [-.12, .36], [.02, .60], [.14, .62], [.18, .34], [.46, .20], [.74, .02], [.98, .16], [1.08, .10], [.98, -.06], [1.02, -.24], [.88, -.20], [.70, -.12], [.40, -.02], [.08, -.06], [-.06, -.30], [-.18, -.30], [-.20, -.06], [-.50, -.06], [-.74, -.02], [-1.0, -.04]]); return [b.mesh("suit", "vinyl", 0)] + [piping("hem", l, .0036, "satin", 1) for l in b.loops()] + P + [sewn("zip", [tube(np.array([g(0, y) for y in np.linspace(1.425, 1.170, 24)]), .0024, 6)[:2]] + put([boxy((.0036, .010, .002), (0, -.010, .003), .4)], g(0, 1.330), (0, 0, 1)), "silver", 2), sewn("dolphin", put([cut(d * .040, .0045)], g(.050, 1.235) + [0, 0, .001], (.3, 0, 1), roll=.35), "satin", 2)], {"hide": [torso(.895, 1.42), sleeve(-.1, .46)]}


@garment("platform-flip-flops")
def _():
    L = Last(off=.0030, toe=.008); th, T_ = .10, .040; S = [piece("sole", *L.sole(lambda u: T_ * .52, wide=.0075, ytop=.003), "vinyl", 0), piece("under", *L.sole(lambda u: T_, wide=.0065, ytop=-.0190), "vinyl", 1)]; k = np.linspace(0, 1, 16); st = []
    for s in (1, -1): q = np.array([toe_at(L, .150 - .080 * u, .060, s * .034 * np.sin(u * 1.6)) + np.array([0, .003, 0]) for u in k]); st.append(tube(q, .0062 * (.8 + .3 * k), 8, flat=.6)[:2])
    st.append(tube(np.array([toe_at(L, .150, .060) + [0, .003, 0], toe_at(L, .157, .040) + [0, .004, .002], toe_at(L, .160, .016)]), .0036, 7)[:2]); c = toe_at(L, .146, .060) + [0, .009, 0]; return pair(S + [piece("straps", *merge(st), "vinyl", 1), piece("flower", *merge(put(bloom(.021, 5, .3, .66), c, L.d * .5 + [0, .85, 0], up=(0, .6, -.8)) + put([sphere((0, 0, .006), .0055, 9, 7)], c, L.d * .5 + [0, .85, 0], up=(0, .6, -.8))), "satin", 2)]), {"heel": th, "lift": lift_of(th, T_), "hide": []}


@garment("puka-shell-choker")
def _():
    on(); q, n = collar(1.486, .0055); k = len(q); D = [];
    for i in range(0, k, 2): t = q[(i + 1) % k] - q[i - 1]; D += put([tube(np.array([[0, 0, -.0016], [0, 0, -.0015], [0, 0, .0015], [0, 0, .0016]]), np.array([.0010, .0050, .0050, .0010]), 9)[:2]], q[i], t)
    c = q[0]; return [finish("shells", *merge(D), "pearl", 0, w="neck"), finish("pendant", *merge(shift([WV(.0145, .004)], c + [0, -.022, .005]) + shift([hoop(.0036, .0009)], c + [0, -.007, .004])), "silver", 1, w="neck")], NO


@garment("sleepy-fish-hat")
def _():
    ms, g0, g, c, ex = brimmed([[.001, .092], [.062, .090], [.096, .070], [.108, .018], [.112, -.004]], [[.112, -.004], [.134, -.026], [.150, -.046]], kind="cotton"); N = lambda i, j: g0[i, j] - c; P, E_ = [], []
    for s in (1, -1): i = (s * 12) % 96; q = g0[i, 15]; n = N(i, 15) * [1, .5, 1]; P += put([pillow(circle(.017, 24)[:, :2], .007, 4)], q + n / np.linalg.norm(n) * .002, n); E_ += put([tube(np.stack([.013 * np.cos(u), -.004 - .006 * np.sin(u), 0 * u + .009], 1), .0020, 6)[:2] for u in [np.linspace(.2, np.pi - .2, 12)]], q + n / np.linalg.norm(n) * .002, n)
    mk = g[0, 6]; E_ += put([tube(np.array([[x, .004 * np.cos(x * 90), .004] for x in np.linspace(-.022, .022, 12)]), .0024, 6)[:2]], g0[0, 22] + [0, 0, .004], (0, .2, 1)); F_ = []
    for s in (1, -1): i = (s * 24) % 96; q = g0[i, 16]; F_ += put(turn([pillow(np.array([[0, .012], [.030, .030], [.050, .020], [.040, .002], [.050, -.016], [.028, -.024], [0, -.012]]) * [s, 1], .005, 4)], 0), q, (0, 0, 1))
    top = g0[48, 12]; F_ += put([pillow(np.array([[-.05, 0], [.04, 0], [.030, .034], [-.010, .046], [-.046, .030]]), .006, 4)], c + [0, .086, -.010], (1, 0, 0)) + put([cut(np.array([[0, .012], [-.046, .040], [-.034, 0], [-.046, -.040], [0, -.012]]), .008)], g0[48, 18] + [0, 0, -.002], (-1, 0, 0)) * 1
    return ms + [H("fins", F_ + [tube(g[:, -1], .0030, 7, closed=True)[:2]], "cotton", 1), H("eyes", P, "cotton", 2), H("lids", E_, "satin", 1)], ex


@garment("snorkel-mask")
def _():
    from jewels import worn_morphs
    zf = lambda x: .1745 - 2.3 * x ** 2; mk = lambda nm, parts, k, z: (lambda m: finish(nm, m[0], m[1], k, z, w="head", morphs=worn_morphs(m[0])))(merge(parts)); a = np.linspace(0, PI2, 90, endpoint=False); s_ = lambda v, p: np.sign(v) * np.abs(v) ** p; x = .078 * s_(np.cos(a), .62); y = 1.6330 + .030 * s_(np.sin(a), .72) - .009 * np.exp(-(x / .016) ** 2) * (np.sin(a) < 0) * -1; o = np.stack([x, y, zf(x)], 1); u, v = np.meshgrid(np.linspace(-1, 1, 41), np.linspace(0, 1, 9), indexing="ij"); P = np.stack([o * [1, 1, 1] * 1.0 * k + (1 - k) * np.array([0, 1.633, .1745]) for k in np.linspace(.02, 1, 8)], 1); P[..., 2] = zf(P[..., 0]); G_ = P.reshape(-1, 3); t = grid_tris(90, 8, True); t = t if normals(G_, t)[:, 2].mean() > 0 else t[:, ::-1]
    from hair import scalp
    b = np.linspace(.62, PI2 - .62, 60); st = np.array([scalp(np.array([w if w < np.pi else w - PI2]), np.array([.12]), .024)[0] for w in b]); st = np.r_[[[.076, 1.634, zf(.076)]], st[2:-2], [[-.076, 1.634, zf(.076)]]]; st = gaussian_filter1d(st, 1.6, axis=0, mode="nearest"); upv = st - np.array([0, 1.63, .03]); upv[:, 1] = 0; k = np.linspace(0, 1, 40); q0 = scalp(np.array([1.35]), np.array([.10]), .036)[0]; sn = np.stack([q0[0] + .004 + 0 * k, 1.545 + .205 * k, q0[2] + .010 - .030 * k ** 2], 1); cv = np.linspace(0, 1, 12); mouth = np.stack([np.interp(cv, [0, 1], [q0[0] + .004, .030]), 1.545 - .012 * np.sin(cv * np.pi), np.interp(cv, [0, 1], [q0[2] + .010, .165])], 1)
    return [mk("rim", [tube(o, .0066, 9, closed=True)[:2]], "vinyl", 0), mk("glass", [(G_, t)], "lens", 1), H("strap", [tube(st, .0085, 8, flat=.25, up=upv)[:2]], "vinyl", 0), H("snorkel", [tube(np.r_[mouth[::-1][:0], sn], .0082, 11)[:2]], "vinyl", 2), H("tip", [tube(sn[-9:], .0098, 11)[:2]], "vinyl", 0)], NO


@garment("sunrise-surfboard")
def _():
    y0 = 1.10; z0 = -ray(np.array([0, 1.25, 0]), np.array([0, 0, -1.0])) - .050; k = np.linspace(-1, 1, 60); w = .128 * np.clip(1 - np.abs(k) ** 2.6, 0, 1) ** .62 * (1 - .10 * k) + .0008; o = np.r_[np.c_[w, k * .56], np.c_[-w, k * .56][::-1]]; p, t = pillow(o, .014, 7); M = lambda q: np.stack([q[:, 0] * .966 - q[:, 1] * .26, q[:, 0] * .26 + q[:, 1] * .966 + y0, -q[:, 2] + z0 - .05 * (q[:, 1] / .56) ** 2 * 1.0], 1); f = np.asarray(t)[:, ::-1]; on_ = lambda pts, r: (lambda m: (M(m[0]), np.asarray(m[1])[:, ::-1]))(tube(np.array(pts), r, 6, flat=.5)[:2]); W_ = lambda y: np.interp(y, k * .56, w) * .93
    S1 = [on_([[x, y, .0125 * np.clip(1 - (abs(x) / (W_(y) + .001)) ** 2.4, 0, 1) ** .5 + .002] for x in np.linspace(-W_(y), W_(y), 18)], .0085) for y in (.30, .335)] ; S2 = [on_([[x, y, .0125 * np.clip(1 - (abs(x) / (W_(y) + .001)) ** 2.4, 0, 1) ** .5 + .002] for x in np.linspace(-W_(y), W_(y), 18)], .0085) for y in (.265, .230)]; fl = [(M(q), np.asarray(t_)[:, ::-1]) for q, t_ in shift(bloom(.060, 5, .15, .66), (0, -.10, .015))]; fe = [(M(q), np.asarray(t_)[:, ::-1]) for q, t_ in [sphere((0, -.10, .022), .014, 12, 9)]]; fins = [(M(q), np.asarray(t_)[:, ::-1]) for q, t_ in [(np.stack([m[0][:, 2] + x, m[0][:, 1] - .46, m[0][:, 0] + .010], 1), m[1]) for x in (-.035, .035) for m in [cut(np.array([[0, 0], [0, .05], [.05, -.01]]), .005)]]]
    st = [tube(gaussian_filter1d(np.array([[s * .085, 1.432, -.045], [s * .092, 1.420, .030], [s * .080, 1.340, .092], [s * -.010, 1.215, .118], [s * -.090, 1.130, .060], [s * -.100, 1.110, -.040], [s * -.050, 1.120, z0 + .010]]).repeat(6, 0), 3, axis=0, mode="nearest"), .0070, 8, flat=.4)[:2] for s in (1,)]; return [finish("board", M(p), f, "vinyl", 0, w="chest"), finish("stripes", *merge(S1 + fl + [on_(np.c_[o, 0 * o[:, 0]][::2], .0042)]), "satin", 1, w="chest"), finish("more", *merge(S2 + fe + fins), "satin", 2, w="chest"), finish("strap", *merge(st), "satin", 2, w="chest")], NO


@garment("beach-towel-tote")
def _():
    f = [boxy((.075, .062, .026), (0, -.098, 0), .35)]; roll = [tube(np.array([[-.062, -.034, 0], [.062, -.034, 0]]), .022, 16)[:2]]; r2 = [tube(np.stack([.0 * a + x, -.034 + .0225 * np.cos(a), .0225 * np.sin(a)], 1), .0024, 5, closed=True)[:2] for a in [np.linspace(0, PI2, 20, endpoint=False)] for x in (-.045, -.030, .030, .045)]; W_ = shift([cut(wave2d(.030), .004)], (0, -.098, .027)) + [tube(np.array([[x, -.140, .0265] for x in np.linspace(-.070, .070, 6)]), .0030, 5)[:2]]; return slung([("tote", f, "cotton", 0), ("towel", roll, "velvet", 1), ("trim", W_ + r2, "satin", 2)], .10, .0036, .046, ("cotton", 2))


@garment("friendship-cords")
def _():
    M = {0: [], 1: [], 2: []}
    for j, t in enumerate((1.60, 1.66, 1.72, 1.78)): M[j % 3] += [tube(np.array([on_arm(t + .010 * np.sin(np.radians(a) * 9 + s), a, .0045)[0] for a in np.linspace(0, 360, 60, endpoint=False)]), .0017, 5, closed=True)[:2] for s in (0, np.pi)]
    M[2] += put(shell3(.0110), *on_arm(1.66, 60, .008)) + put([cut(fluke2d(.018) - [0, .008], .003)], *on_arm(1.80, 40, .008)); return pair([finish("cord", *merge(M[i]), "satin", i, torso=False, arm=1.7) for i in range(3)]), NO


@garment("coconut-cooler")
def _():
    p, t = sphere((0, 0, 0), .044, 34, 22); keep = p[:, 1] < .026; T_ = np.asarray(t); T_ = T_[keep[T_].all(1)]; f = shift(bloom(.022, 5, .3, .66), (0, 0, .004)); return in_hand([("nut", [(p + [0, .030, .020], T_), (p * .92 + [0, .030, .020], T_[:, ::-1])], "velvet", 0), ("milk", shift([sphere((0, .0225, 0), .0385, 24, 9, (1, .12, 1))], (0, .030, .020)) + shift([tube(np.stack([.0385 * np.cos(a), 0 * a + .0265, .0385 * np.sin(a)], 1), .0030, 6, closed=True)[:2] for a in [np.linspace(0, PI2, 30, endpoint=False)]], (0, .030, .020)), "pearl", 1), ("extras", [tube(np.array([[.008, .040, .020], [.020, .120, .012], [.036, .128, .012]]), .0030, 7)[:2]] + put(f, (-.022, .064, .034), (-.4, .6, 1)), "satin", 2)], .010, "rod")


@garment("leaping-dolphins")
def _():
    d = np.array([[-.95, .06], [-.72, .22], [-.40, .34], [-.12, .36], [.02, .60], [.14, .62], [.18, .34], [.46, .20], [.74, .02], [.98, .16], [1.08, .10], [.98, -.06], [1.02, -.24], [.88, -.20], [.70, -.12], [.40, -.02], [.08, -.06], [-.06, -.30], [-.18, -.30], [-.20, -.06], [-.50, -.06], [-.74, -.02], [-1.0, -.04]]); return ear([("hoops", shift([hoop(.0165, .0011)], (0, -.0175, 0)), "silver", 0), ("dolphins", shift(turn([cut(d * .0140, .0036)], -.5), (0, -.016, .002)), "satin", 1), ("beads", [sphere((0, -.036, 0), .0036, 10, 8), sphere((0, .0, .001), .0026, 8, 6)], "pearl", 2)])


@garment("zinc-stripes")
def _():
    from jewels import face_at, through
    M = []
    for j, (y, w) in enumerate(((1.6140, .0040), (1.6055, .0040))):
        for s in (1, -1): q = [face_at(s * x, y - .03 * (x - .040)) for x in np.linspace(.034, .058, 9)]; M.append(through("zinc", [tube(np.array([p + n * .0004 for p, n in q]), .0030 * np.sin(np.linspace(.5, np.pi - .5, 9)) ** .4, 7, flat=.28, up=np.array([n for p, n in q]))[:2]], "satin", j, q[4][0]))
    return M, NO


# ================================================================ REEF PARADE
@garment("clownfish-dress")
def _():
    b = body(climb(scoop(.092, .046, .024), .108), 1.080, sleeve_at=.108, off=.0068); sk = skirt("skirt", "satin", 1.095, .700, .200, folds=9, fold=.018, rows=24, n=180, zone=0, power=.68, legs=.45, clear=.010, sway=.7); on(b, sk); c = Cloth(sk); W_ = lambda v0, r, z: c.lines("band", [(np.linspace(0, 360, 240), v0 + .030 * np.sin(np.radians(np.linspace(0, 360, 240)) * 6))], r, "satin", z, flat=.22, out=.0045)
    ms = [b.mesh("bodice", "satin", 0), sk, W_(.42, .0190, 1), W_(.80, .0190, 1), W_(.350, .0050, 2), W_(.490, .0050, 2), W_(.730, .0050, 2), W_(.870, .0050, 2), ruffle("fin", hem_ring(sk), .034, kind="satin", zone=2, flare=.6, amp=.009, freq=.42), W1(1.088, .0125, "satin", 2, .0160)] + puff(-.22, .40, .036, "satin", 0, trim="satin", neck=.108) + [piping("neck", neckline(b), .0040, "satin", 2)]
    q, n = ring_points(lambda a: 1.215 + .010 * np.cos(a * 2), 150, off=.0110); ms.append(RING(q, .0170, "satin", 1, flat=.16, up=n)); bk = [(x * [1, 1, 1] + [0, 1.090, -ray(np.array([0, 1.09, 0]), np.array([0, 0, -1.0])) - .022], t) for x, t in bow(.105, .062, .20, droop=.3)]; return ms + [sewn("tailbow", bk, "satin", 2)], {"arms": 14, "hide": [torso(.78, 1.36)]}


@garment("angelfish-top")
def _():
    b = body(climb(square(1.310, .088, 1.35), .106), 1.110, off=.0076, arms=.10, relax=22, loose=True, fit=.01); on(b); ms = [b.mesh("top", "satin", 0)] + [piping("edge", l, .0032, "satin", 2) for l in b.loops()]
    for s in (1, -1):
        r = np.array([on_arm(t, 0, .010)[0] * [s, 1, 1] for t in np.linspace(-.18, .30, 5)]); e = r + np.array([[s * .010, .070, -.010], [s * .060, .125, -.030], [s * .130, .105, -.045], [s * .150, .020, -.045], [s * .085, -.040, -.020]]); ms += fin(r, e, "sleeve", "tulle", 1, 7, .010, out=(0, .3, 1.0), sway=(.02, .35), w="upperArm" + ("L" if s > 0 else "R"), ray_kind="satin", ray_zone=2, rr=.0020)
    return ms + [sewn("stripes", [tube(np.array([at(x, y0 + .010 * np.cos(x * 30), .0085) for x in np.linspace(-.102, .102, 30)]), .0065, 7, flat=.3)[:2] for y0 in (1.265, 1.215, 1.165)], "satin", 1)], {"hide": [torso(1.13, 1.28)]}


@garment("pufferfish-skirt")
def _():
    sk = skirt("puff", "satin", 1.070, .720, .215, folds=10, fold=.010, rows=30, n=180, zone=0, power=.50, legs=.45, clear=.010, sway=.5); reshape(sk, lambda a, y: (y, 1 - .34 * smooth(.845, .720, y) ** 1.5)); on(sk); c = Cloth(sk); g = [(i * 360 / 14 + (j % 2) * 13, .14 + .115 * j) for j in range(7) for i in range(14)]; spike = lambda q, m, i: put([tube(np.array([[0, 0, -.002], [0, 0, .008], [0, .001, .030]]), np.array([.0085, .0050, .0006]), 7)[:2]], q, m); lo = Cloth(sk); u, v = np.meshgrid(np.linspace(0, 360, 181), np.linspace(.72, .995, 9), indexing="ij"); p, nn, k = c.at(u.ravel(), (v + .035 * np.sin(np.radians(u) * 5) * (1 - (v - .72) / .275)).ravel()); q = p + nn * .0030; t = grid_tris(181, 9); t = t if (normals(q, t) * nn).sum() > 0 else t[:, ::-1]
    face = lambda s: put([sphere((0, 0, 0), .030, 18, 12, (1, 1, .4))], *c.at(s * 21, .34)[:2]); f2 = lambda s: put([sphere((0, 0, .008), .018, 14, 10, (1, 1, .4))], *c.at(s * 20, .335)[:2]); K = lambda s: np.full(1, 0); tie = lambda nm, P, kind, z, d: c.sew(nm, d, P, kind, z)
    return [sk, finish("belly", q, t, "satin", 1, w=sk.w[k], sway=sk.attrs["sway"][k], morphs={a: b[k] for a, b in sk.morphs.items()}), c.sew("spikes", [x for x in g if not (abs(wrap(np.radians(x[0]))) < .62 and x[1] < .60)], spike, "satin", 1), tie("whites", lambda q, m, i: put([sphere((0, 0, 0), .031, 18, 12, (1, 1, .42))], q, m), "pearl", 1, [(20, .34), (-20, .34)]), tie("pupils", lambda q, m, i: put([sphere((0, .002, .008), .019, 14, 10, (1, 1, .42))], q, m), "vinyl", 2, [(19, .345), (-19, .345)]), tie("mouth", lambda q, m, i: put([tube(np.stack([.016 * np.cos(e), .010 * np.sin(e), 0 * e + .003], 1), .0050, 7, closed=True)[:2] for e in [np.linspace(0, PI2, 22, endpoint=False)]], q, m), "satin", 1, [(0, .50)]), W1(1.064, .0120, "satin", 2, .0165)] + fin_pair(c), {"arms": 14, "hide": [torso(.80, 1.03)]}


def fin_pair(c):
    ms = []
    for s in (1, -1): p, m, k = c.at(s * 82, .40); r = p + np.array([[0, .035, 0], [0, -.035, 0]]); e = p + np.array([[s * .050, .070, -.01], [s * .100, .040, -.02], [s * .105, -.020, -.02], [s * .060, -.060, -.01]]); ms += fin(r, e, "sidefin", "satin", 1, 5, .007, out=(0, 0, 1.0), sway=(.1, .5), ray_kind=None)
    return ms


@garment("anemone-stole")
def _():
    ms, lp = bardot(1.362, .07, frill=False, kind="satin", zone=0); P, K = [], []; g = np.random.default_rng(4); n = len(lp["p"]); W_, W2 = [], []
    for j in range(620):
        i = int(g.integers(n)); d = lp["n"][i] + np.array([g.normal(0, .35), g.uniform(-.9, 1.0), g.normal(0, .35)]); d /= np.linalg.norm(d); b = lp["p"][i] + lp["n"][i] * .008 + [0, g.uniform(-.030, .016), 0]; L = g.uniform(.026, .044); k = np.linspace(0, 1, 5)[:, None]; q = b + d * L * k + np.array([0, .010, 0]) * k ** 2; m = tube(q, .0044 * (1.15 - .4 * k[:, 0]), 5)[:2]; P.append(m); W_.append(np.repeat(lp["w"][i][None], len(m[0]), 0)); e = sphere(q[-1], .0052, 7, 5); K.append(e); W2.append(np.repeat(lp["w"][i][None], len(e[0]), 0))
    return ms + [finish("arms", *merge(P), "satin", 0, w=np.concatenate(W_), sway=.12, arm=-.25), finish("tips", *merge(K), "satin", 1, w=np.concatenate(W2), sway=.12, arm=-.25)], {"hide": []}


@garment("lobster-mitts")
def _():
    L = J("handL"); M_ = J("middle1L"); ax = (M_ - L) / np.linalg.norm(M_ - L); up = np.array([0, 1.0, 0]) - ax * ax[1]; up /= np.linalg.norm(up); P, K = [], []; claw = np.array([[0, -.020], [.020, -.034], [.052, -.036], [.086, -.022], [.108, .004], [.078, -.004], [.056, -.002], [.050, .006], [.060, .014], [.082, .014], [.104, .012], [.086, .034], [.056, .044], [.024, .036], [0, .020]]) * 1.15; o = np.stack([claw[:, 1], claw[:, 0]], 1)
    from scipy.interpolate import CubicSpline
    p, t = cut(o, .040); r = np.hypot(*(p[:, :2] - o.mean(0)).T); p[:, 2] *= 1.0 - .35 * smooth(.02, .07, r); P += put([(p, t)], L - ax * .004, np.cross(up, ax) * -1 if False else up, up=ax); P += put([pillow(o * 1.02, .026, 6)], L - ax * .004, up, up=ax); K += [sphere(L + ax * (.020 + .022 * i) + up * .024, .0050, 9, 7) for i in range(3)]; sh = Shell(lambda x, y, z, a: a - 1.40, lambda x, y, z, a: 2.02 - a, offset=.0075, relax=6, thick=.002); m = merge(P); m2 = merge(K); wh = bone_mix(len(m[0]), handL=1); return [sh.mesh("cuffs", "vinyl", 0)] + [piping("edge", l, .0070, "vinyl", 1) for l in sh.loops() if l["arm"].mean() < 1.7] + pair([finish("claws", *m, "vinyl", 0, torso=False, arm=2.0, w=wh), finish("dots", *m2, "pearl", 1, torso=False, arm=2.0, w=bone_mix(len(m2[0]), handL=1))]), {"hide": [sleeve(1.5, 9)]}


@garment("crab-clip")
def _():
    c, n = on_hair(.74, .60, .028); B_ = [sphere((0, 0, .006), .024, 20, 13, (1.25, .85, .50))]
    for s in (1, -1):
        B_ += [tube(np.array([[s * .020, -.004 - .004 * i, .004], [s * (.034 + .002 * i), -.002 - .012 * i, .008], [s * (.040 + .001 * i), -.014 - .012 * i, 0]]), .0022, 6)[:2] for i in range(3)] + [tube(np.array([[s * .022, .010, .006], [s * .036, .018, .008], [s * .036, .028, .008]]), .0030, 6)[:2]] + shift(turn([pillow(np.array([[-.008, 0], [.008, 0], [.013, .014], [.007, .024], [.002, .012], [-.006, .024], [-.012, .012]]), .005, 4)], s * -.15), (s * .037, .028, .008)) + [tube(np.array([[s * .009, .014, .008], [s * .010, .028, .010]]), .0018, 5)[:2]]
    E_ = [sphere((s * .010, .031, .011), .0062, 11, 8) for s in (1, -1)]; D = [sphere((s * .0105, .0325, .0160), .0028, 8, 6) for s in (1, -1)] + [tube(np.stack([.008 * np.cos(u), -.002 - .005 * np.sin(u), 0 * u + .0185], 1), .0012, 5)[:2] for u in [np.linspace(.3, np.pi - .3, 10)]]; return [H("crab", put(B_, c, n, roll=-.3), "vinyl", 0), H("eyes", put(E_, c, n, roll=-.3), "pearl", 1), H("dots", put(D, c, n, roll=-.3), "vinyl", 2)], NO


@garment("urchin-bag")
def _():
    g = np.random.default_rng(1); c = np.array([0, -.078, 0]); S = [];
    for i in range(170): z = 1 - 2 * (i + .5) / 170; a = i * 2.39996; d = np.array([np.cos(a) * (1 - z * z) ** .5, z, np.sin(a) * (1 - z * z) ** .5]); S.append(tube(np.array([c + d * .040, c + d * .070 * g.uniform(.9, 1.1)]), np.array([.0030, .0005]), 5)[:2])
    return slung([("urchin", [sphere(c, .043, 24, 16)], "velvet", 0), ("spines", S, "vinyl", 1), ("clasp", [tube(np.stack([.012 * np.cos(a), -.030 + .012 * np.sin(a), 0 * a], 1), .0028, 6, closed=True)[:2] for a in [np.linspace(0, PI2, 22, endpoint=False)]] + [sphere((0, -.018, 0), .0060, 10, 8)], "gold", 2)], .13, .0020, .034, ("gold", 2))


@garment("seahorse-earrings")
def _():
    from ocean_kit import seahorse2d as sh
    p, t = cut(sh(.0185), .0050); q = [(p + [0, -.030, 0], t)]; return ear([("seahorses", q, "satin", 0), ("fins", [tube(np.array([[-.004, -.026 + .002 * i, .003], [-.0065, -.026 + .0025 * i, .003]]), .0009, 5)[:2] for i in range(-1, 3)] + [hoop(.0028, .0009)], "gold", 1), ("eyes", [sphere((.0035, -.0148, .0028), .0011, 7, 5), sphere((.0035, -.0148, -.0028), .0011, 7, 5)], "vinyl", 2)])


@garment("finned-boots")
def _():
    L, ms, ex, r_ = boot("vinyl", 0, .300, .20, .026, (.032, .034), ("vinyl", 1), .004, .008, cuff=(.0060, "vinyl", 1)); F = []
    for a, h in ((np.pi / 2, .10), (np.pi, .11)):
        q = [on_shin(y, a, .010)[0] for y in np.linspace(.275, .140, 6)]; d = on_shin(.20, a, 0)[1]; r = np.array(q); e = r + d * np.array([.020, .055, .068, .058, .040, .012])[:, None] + np.array([[0, .050, 0], [0, .045, 0], [0, .020, 0], [0, 0, 0], [0, -.012, 0], [0, -.010, 0]]); side_ = np.cross(d, [0, 1.0, 0]); F += [(m.p, m.t) for m in fin(r, e, "f", "vinyl", 1, 6, .004, out=side_, ray_kind=None)]
    st = [tube(np.array([on_shin(y, e_, .0095)[0] for e_ in np.linspace(0, PI2, 44, endpoint=False)]), .0060, 7, closed=True, flat=.35)[:2] for y in (.13, .19, .25)]; return pair(ms + [piece("fins", *merge(F), "satin", 2), piece("stripes", *merge(st), "satin", 2)]), ex


@garment("coral-fan-prop")
def _():
    g = np.random.default_rng(9); P, K = [], []

    def grow(p, a, L, r, k):
        e = p + np.array([np.sin(a) * L, np.cos(a) * L, 0]); P.append(tube(np.array([p, (p + e) / 2 + [g.normal(0, .05) * L, 0, 0], e]), np.array([r, r * .86, r * .74]), 6)[:2])
        if k == 0: K.append(sphere(e, r * 1.25, 7, 5)); return
        for s in ((-1, 0, 1) if k == 5 else (-1, 1)): grow(e, a + s * g.uniform(.26, .48), L * g.uniform(.76, .9), r * .74, k - 1)
    grow(np.array([0, .030, 0]), 0, .038, .0048, 5); return in_hand([("fan", P, "satin", 0), ("tips", K, "satin", 1), ("handle", [tube(np.array([[0, -.055, 0], [0, .036, 0]]), .0058, 9)[:2]] + shift(shell3(.017), (0, .036, .006)), "gold", 2)], .006, "rod")


@garment("goldfish-bowl-hat")
def _():
    M = np.eye(3); c = np.array([0, 1.7180, .020]); p, t = sphere((0, .110, 0), .100, 40, 26, (1, .88, 1)); T_ = np.asarray(t); keep = (p[:, 1] < .172); T1 = T_[keep[T_].all(1)]; w_p, w_t = sphere((0, .106, 0), .092, 36, 22, (1, .86, 1)); wk = w_p[:, 1] < .135; q = w_p.copy(); q[~wk, 1] = .135; a = np.linspace(0, PI2, 44, endpoint=False); rim = tube(np.stack([.0720 * np.sin(a), 0 * a + .1735, .0720 * np.cos(a)], 1), .0050, 8, closed=True)[:2]; base = [tube(np.stack([r * np.sin(a), 0 * a + y, r * 1.06 * np.cos(a)], 1), w, 8, closed=True)[:2] for r, y, w in ((.092, .024, .010), (.104, .006, .008))]
    F = [];
    for x, y, z, r, s in ((.012, .100, .030, .034, 1), (-.036, .085, -.010, .022, -1)): F += [(m[0] * [s, 1, 1] + [x, y, z], np.asarray(m[1])[:, ::s]) for m in [pillow(fish2d(r), r * .30, 5)]]
    W_ = [tube(np.stack([x + .008 * np.sin(k * 7), .045 + .070 * k, z + 0 * k], 1), .0040 * (1.2 - k), 5, flat=.4)[:2] for x, z in ((.050, -.02), (.058, .006), (-.055, .020), (-.048, -.030)) for k in [np.linspace(0, 1, 10)]] + [sphere((g_x, .040, g_z), .0075, 7, 5) for g_x, g_z in [(np.cos(i * 2.4) * .062 * (i / 26) ** .5, np.sin(i * 2.4) * .062 * (i / 26) ** .5) for i in range(26)]]
    mv = lambda Q: [(np.asarray(x) + c, t_) for x, t_ in Q]; return [H("bowl", mv([(p, T1)]), "clear", 0), H("rim", mv([rim] + base), "satin", 0), H("fish", mv(F), "satin", 1), H("weeds", mv(W_), "satin", 2)], {"hide": [], "hat": 1.755}


@garment("shoal-necklace")
def _():
    p, n = necklace(.095, .0024, "gold", 120, .0050); A_, B_ = [], []
    for i in range(-26, 27, 4): k = i % 120; r = .0135 - .00018 * abs(i); f = put(FSH(r, .0034), p[k] + n[k] * .004 + [0, -.010, 0], n[k], roll=-.02 * i); (A_ if (i // 4) % 2 else B_).extend(f)
    return [finish("chain", *merge(chain(p, n, .0010, .0055)), "gold", 0), finish("fish", *merge(A_), "gem", 1), finish("fish2", *merge(B_), "gem", 2)], NO


@garment("reef-stripe-tights")
def _():
    sh = Shell(below(1.00), legs_only, offset=.0026, relax=3, thick=.001); return [sh.mesh("tights", "knit", 0)] + [Shell(below(y + .034), above(y), legs_only, offset=.0058, relax=1, thick=.001).mesh("stripe", "knit", 1) for y in np.arange(.11, .92, .085)], {"hide": [torso(-1, .97)]}


@garment("butterflyfish-wings")
def _():
    return wings([[[0, 0], [.06, .12], [.16, .27], [.24, .36], [.27, .30], [.33, .22], [.35, .10], [.27, .02], [.13, -.03]], [[0, 0], [.13, -.04], [.25, -.03], [.28, -.13], [.22, -.23], [.16, -.30], [.11, -.18], [.05, -.10]]], "wing", 0, ("satin", 1, .0050), [(0, .22, .17, .030), (0, .30, .10, .014), (1, .19, -.13, .022)], beat=.30, veins=10)


# ================================================================ MOON TIDE
def ripples(c, vs, r=.0024, kind="silver", zone=2, n=9, amp=.022): return c.lines("ripples", [(np.linspace(0, 360, 280), v + amp * np.sin(np.radians(np.linspace(0, 360, 280)) * n + i * 1.3)) for i, v in enumerate(vs)], r, kind, zone)


@garment("moon-tide-gown")
def _():
    b = body(vv := climb(vee(1.200, .30, .008), .104, 1.36), 1.080, off=.0074, arms=.14, relax=22, loose=True, fit=.01); a_ = skirt("under", "satin", 1.095, .014, .270, folds=9, fold=.030, power=1.25, rows=34, n=190, zone=0, legs=.28, clear=.008, sway=.9); o = skirt("over", "tulle", 1.098, .090, .330, folds=9, fold=.030, power=1.15, rows=30, n=190, zone=1, legs=.28, clear=.013, sway=1.1, lift=lambda a, t: .16 * t ** 1.4 * np.abs(np.cos(a * 1.5)) ** 1.5); outside(o, a_, .006); on(b, a_); c, d = Cloth(a_), Cloth(o)
    foam = c.sew("foam", [(np.random.default_rng(k).uniform(0, 360), .90 + .095 * np.random.default_rng(k + 999).random() ** .6) for k in range(300)], lambda q, m, i: [sphere(q + m * .002, .0050 + .0055 * ((i * .381) % 1), 8, 6)], "pearl", 2); ms = [b.mesh("bodice", "satin", 0), a_, o, foam, ripples(c, (.46, .58, .69, .79, .87)), W1(1.094, .0080, "pearl", 2, .0190)] + edges(b, .0028, "silver", 2); ms += [sewn("moon", put([cut(moon2d(.032), .005)], at(0, 1.092, .036), (0, 0, 1), roll=np.pi / 2), "silver", 2), d.sew("stars", scatter(40, .12, .92, 4, 1.4), stars(.0095), "gem", 2), fronts([s * (.022 + .011 * k) for s in (1, -1) for k in range(5)], [1.235 + .034 * k for _ in (1, -1) for k in range(5)], lambda q: [sphere((0, 0, 0), .0042, 8, 6)], "pearl", 2)]; return ms, {"arms": 18, "hide": [torso(.08, 1.18)]}


@garment("foam-cape")
def _():
    ms, _c = cape(.10, .30, "tulle", 0, 50, ("pearl", .0040)); m = ms[0]; G_ = m.p.reshape(80, 30, 3); W_ = m.w.reshape(80, 30, -1); S_ = np.asarray(m.attrs["sway"]).reshape(80, 30); g = np.random.default_rng(6); P, w, s = [], [], []
    for j in range(420): i = int(g.integers(80)); k = int(29 - 6 * g.random() ** 2.2); r = g.uniform(.0050, .0130); e = sphere(G_[i, k] + g.normal(0, .005, 3), r, 8, 6); P.append(e); w.append(np.repeat(W_[i, k][None], len(e[0]), 0)); s.append(np.full(len(e[0]), S_[i, k]))
    for j in range(5): k = 8 + 4 * j; q = tube(G_[:, k] + [0, 0, 0] + np.outer(.012 * np.sin(np.arange(80) * .5 + j), [0, 1, 0]), .0024, 5)[:2]; P.append(q); w.append(np.repeat(W_[:, k], 5, 0)); s.append(np.repeat(S_[:, k], 5))
    return ms + [finish("foam", *merge(P), "pearl", 1, w=np.concatenate(w), sway=np.concatenate(s), morphs={}), sewn("clasp", put([cut(moon2d(.026), .005)], [0, 1.408, at(0, 1.405, .026)[2]], (0, 0, 1), roll=np.pi / 2) + [tube(np.array([[g_ * .010, 1.410, at(0, 1.405, .024)[2]], [g_ * .045, 1.425, at(.04, 1.42, .014)[2]], [g_ * .080, 1.448, at(.075, 1.43, .010)[2]]]), .0022, 6)[:2] for g_ in (1, -1)], "silver", 2, w="chest")], {"hide": []}


@garment("breaking-wave-top")
def _():
    b = body(one_shoulder(1.312), 1.090, dip=.03, off=.0064); on(b); ms = [b.mesh("top", "satin", 0)] + edges(b, .0026, "silver", 2); W_ = []
    for k in range(5): W_.append(tube(np.array([at(x, 1.120 + .032 * k + .42 * max(x + .02, 0) * (k / 5) + .010 * np.sin(x * 34 + k), .0095) for x in np.linspace(-.098, .100, 34)]), .0085 - .0008 * k, 8, flat=.4)[:2])
    s = [g for i, (x, y, r) in enumerate(((.105, 1.420, .060), (.078, 1.392, .044), (.112, 1.372, .038))) for g in put([cut(wave2d(r), .008)], at(x, y, .016 + .006 * i), (.5, .3, 1), roll=.2 * i)]; return ms + [sewn("waves", W_, "satin", 1), sewn("crest", s, "satin", 1), sewn("foam", [sphere(at(.050 + .017 * np.cos(i * 2.4) + .010 * (i % 4), 1.365 + .045 * ((i * .618) % 1), .022), .0040 + .003 * ((i * .381) % 1), 8, 6) for i in range(22)], "pearl", 2)], {"hide": [torso(1.12, 1.25)]}


@garment("rolling-tide-skirt")
def _():
    spec = ((.060, .260), (.260, .262), (.460, .250), (.660, .222), (.840, .165)); T_ = [skirt(f"w{i}", "satin", 1.068, y, f, folds=11, fold=.018, rows=26 - 3 * i, n=180, zone=i % 2, power=.8, legs=.28, clear=.008 + .0045 * i, sway=.9, seed=0, lift=lambda a, t, i=i: .045 * t ** 2 * np.sin(a * 3 + i * 1.6)) for i, (y, f) in enumerate(spec)]; on(*T_); return T_ + [piping("foam", hem_ring(t), .0052, "pearl", 2) for t in T_] + [W1(1.062, .0090, "silver", 2, .0275)], {"arms": 16, "hide": [torso(.12, 1.03)]}


@garment("tide-tiara")
def _():
    P, a, p, top, out, ax = crown_of(lambda a: .010 + .012 * np.exp(-(a / .8) ** 2), arc=1.35, wire=.0026); W_, S = [], []; n = len(p)
    for i, r in ((48, .038), (36, .029), (60, .029), (26, .021), (70, .021), (17, .015), (79, .015)):
        s = 1 if i <= 48 else -1; W_ += put([cut(wave2d(r) * [s, 1], .0042)], top[i] + ax * r * .28, out[i], up=ax); S.append(sphere(top[i] + ax * (r * 1.45), .0032 + r * .06, 10, 8))
    return [H("band", P, "silver", 0), H("waves", W_, "vinyl", 1), H("foam", S + [sphere(p[i] + out[i] * .003, .0032, 8, 6) for i in range(4, n - 3, 4)], "pearl", 2)], NO


@garment("moon-phase-choker")
def _():
    on(); q, n = collar(1.488, .0045); M_, D = [], []; k = len(q)
    for j, i in enumerate((-12, -8, -4, 0, 4, 8, 12)):
        c = q[i % k] + n[i % k] * .003 + [0, -.0075, 0]; r = .0085 if j == 3 else .0066
        M_ += put([pillow(circle(r, 26)[:, :2], .0022, 4)], c, n[i % k]) if j == 3 else put([cut(moon2d(r) * [1 if j < 3 else -1, 1], .0030)], c, n[i % k])
    return [finish("chain", *tube(q, .0018, 6, closed=True)[:2], "silver", 0, w="neck"), finish("moons", *merge(M_), "pearl", 1, w="neck"), finish("drop", *merge(shift([pillow(drop2d(.010), .005, 5)], q[0] + [0, -.032, .005])), "gem", 1, w="neck")], NO


@garment("moonrise-drops")
def _():
    return ear([("moons", shift([cut(moon2d(.0125), .0026)], (0, -.016, 0)), "pearl", 0), ("drops", shift([pillow(drop2d(.0095), .0050, 5)], (.002, -.036, .001)) + [tube(np.array([[.002, -.016, 0], [.002, -.028, .001]]), .0006, 4)[:2]], "gem", 1), ("stars", [sphere((0, 0, .001), .0030, 9, 7)], "pearl", 1)])


@garment("water-slippers")
def _():
    L, ms, ex = pump("crystal", 0, th=.42, T=.005, r=(.015, .0060), point=.010); q = [np.array([on_shin(.088 + .030 * u + .012 * np.sin(e * 3 + u * 2), e, .0048)[0] for e in np.linspace(0, PI2, 60, endpoint=False)]) for u in (0, 1)]; return pair(ms + [piece("ripple", *merge([tube(x, .0026, 6, closed=True)[:2] for x in q]), "silver", 1), piece("wave", *on_toe(L, [cut(wave2d(.021), .005)] + [sphere((.014 * np.cos(i * 1.3) - .004, -.010 + .004 * np.sin(i * 2), .004), .0028, 7, 5) for i in range(5)], .110, .052), "pearl", 2)]), ex


@garment("tide-wings")
def _():
    return wings([[[0, 0], [.05, .13], [.13, .27], [.25, .37], [.38, .40], [.45, .33], [.41, .27], [.35, .29], [.33, .24], [.38, .15], [.30, .06], [.16, -.01]], [[0, 0], [.14, -.02], [.27, .00], [.35, -.05], [.33, -.12], [.27, -.10], [.27, -.17], [.19, -.24], [.10, -.15], [.04, -.08]]], "wing", 0, ("silver", 1, .0034), [(0, .20, .20, .012), (0, .27, .27, .008), (0, .14, .10, .009), (1, .16, -.10, .010), (1, .22, -.07, .007)], beat=.42, veins=9)


@garment("bottled-moon")
def _():
    J_ = lathe_([(.0005, -.118), (.030, -.118), (.040, -.104), (.043, -.085), (.036, -.062), (.018, -.046), (.013, -.040), (.013, -.026), (.016, -.024)], 34); return slung([("bottle", [J_], "crystal", 0), ("moon", shift([cut(moon2d(.022), .010)], (0, -.084, 0)) + [sphere((np.cos(i * 2.4) * .026, -.108 + .040 * ((i * .618) % 1), np.sin(i * 2.4) * .026), .0024, 7, 5) for i in range(12)], "glow", 1), ("cork", [lathe_([(.0005, -.028), (.0115, -.028), (.0130, -.010), (.0005, -.008)], 20)] + [tube(np.stack([.0165 * np.cos(a), 0 * a - .042, .0165 * np.sin(a)], 1), .0022, 6, closed=True)[:2] for a in [np.linspace(0, PI2, 24, endpoint=False)]], "silver", 2)], .13, .0018, .030, ("silver", 2))


@garment("moonwater-lantern")
def _():
    a = np.arange(6) * PI2 / 6; c = np.array([0, -.105, 0]); B_ = [tube(np.array([c + [np.cos(x) * .012, .058, np.sin(x) * .012], c + [np.cos(x) * .040, .030, np.sin(x) * .040], c + [np.cos(x) * .040, -.030, np.sin(x) * .040], c + [np.cos(x) * .020, -.050, np.sin(x) * .020]]), .0024, 6)[:2] for x in a] + [tube(c + np.stack([r * np.cos(e), 0 * e + y, r * np.sin(e)], 1), .0026, 6, closed=True)[:2] for e in [np.linspace(0, PI2, 30, endpoint=False)] for r, y in ((.040, .030), (.040, -.030), (.020, -.050), (.012, .058))] + [tube(np.array([[0, .010, 0], [0, -.012, .002], [0, -.045, 0]]), .0024, 6)[:2], tube(np.stack([.014 * np.cos(e), .010 + .014 * np.sin(e) - .0, 0 * e], 1), .0028, 6, closed=True)[:2] if False else sphere((0, .012, 0), .0045, 8, 6)]; W_ = [sphere(c, .032, 22, 15, (1, .85, 1))]; D = shift([cut(moon2d(.016), .006)], c + [0, 0, .034]) + [sphere(c + [np.cos(i * 2.4) * .034, -.062 - .010 * (i % 3), np.sin(i * 2.4) * .012], .0036, 8, 6) for i in range(6)]
    return in_hand([("frame", B_, "silver", 0), ("water", W_, "glow", 1), ("moon", D, "pearl", 2)], .005, "rod")


@garment("sea-foam-gloves")
def _():
    sh, ms, ex = gloves(.80, kind="tulle", trim=("pearl", 1, .0030)); g = np.random.default_rng(3); P = [sphere(on_arm(.80 + .55 * g.random() ** 2.4, g.uniform(0, 360), .0035)[0], g.uniform(.0022, .0062), 7, 5) for _ in range(120)]; return ms + pair([finish("foam", *merge(P), "pearl", 1, torso=False, arm=1.0)]), {"hide": []}
