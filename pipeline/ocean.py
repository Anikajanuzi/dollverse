"""Ocean Kingdom, part one: Sea Folk. Real mermaid tails, fins, corals and pearls grown on the skin.
A tail is a skirt that closes: it hides the legs, the stockings and the shoes, and ends in a fluke that carries her."""
from atelier import *
from jewels import face_at, through
from monster import HT, W1, at, big, cut_, head_side, leg_marks, mirror, skin_line
from ocean_kit import drop2d, fish2d, fluke2d, nautilus, scallop2d, seahorse2d, spire, starfish, wave2d
from spooky import cut

SHELL = lambda r, d=.004: cut(scallop2d(r), d)


def shell3(r, ribs=7, puffed=.30):
    """A small ribbed scallop that bulges towards the viewer, hinge down."""
    a, t = np.meshgrid(np.linspace(-1.25, 1.25, ribs * 6 + 1), np.linspace(.05, 1, 8), indexing="ij"); w = np.cos(a / 1.25 * np.pi * ribs); q = r * t * (1 + .04 * w * t)
    z = r * puffed * np.sin(np.clip(t * .92, 0, 1) * np.pi) ** .7 + .035 * r * w * t; p = np.stack([np.sin(a) * q, np.cos(a) * q - .45 * r, z], -1).reshape(-1, 3); T_ = grid_tris(len(a), 8); T_ = T_ if normals(p, T_)[:, 2].mean() > 0 else T_[:, ::-1]
    return [(p, T_), (p * [1, 1, .15] - [0, 0, .004 * r], T_[:, ::-1]), pillow(np.array([[-.26, -.42], [.26, -.42], [.18, -.62], [-.18, -.62]]) * r, .09 * r, 3)]


def star3(r, h=.24): return [starfish(r, h)]


def conch(r, h, turns=4.5, n=20, m=40):
    """A little conch lying along +x."""
    (p, t), k, u = spire(r, h, turns, n, m, .24, .85); return (p[:, [1, 0, 2]], np.asarray(t)[:, ::-1])


# ================================================================ TAILS
curve = lambda y: .030 * np.exp(-((np.asarray(y) - .46) / .15) ** 2) - .045 * smooth(.40, .06, y)


def tailskin(kind="satin", zone=0, waist=1.070, low=.10, end=.050, clear=.0085, knee=.080, n=150, rows=52, sway=.42, dip=.035, hip=1.0):
    """From the hips the tail narrows to the ankle of the fluke. It moves with the hips alone, so no pose can split it."""
    sk = skirt("tail", kind, waist, low, 0.0, folds=1, fold=0.0, rows=rows, n=n, zone=zone, legs=0.0, clear=clear, sway=sway)
    G = sk.p.reshape(n + 1, rows, 3); r0 = np.hypot(G[..., 0], G[..., 2]).mean(0); y = G[0, :, 1]; top = r0[np.argmin(np.abs(y - .84))]
    want = np.interp(y, [low, .18, .30, .50, .70, .84, 1.2], [end, end * 1.18, knee * .86, knee * 1.22, top * .86, top, top]); k = np.where(y < .86, want / r0, 1.0); k = gaussian_filter1d(k, 1.6, mode="nearest"); a = np.linspace(0, PI2, n + 1); s = smooth(waist, low, y)
    rnd = smooth(.9, .3, y); R_ = np.hypot(G[..., 0], G[..., 2]); R_ = R_ * (1 - rnd) + R_.mean(0) * rnd; G[..., 0] = np.sin(a)[:, None] * R_ * k * hip; G[..., 2] = np.cos(a)[:, None] * R_ * k * (1 + .05 * rnd) + curve(y)
    G[..., 0] += .022 * np.sin(smooth(.75, low, y) * PI2)
    G[..., 1] -= dip * np.cos(a)[:, None] * (1 - smooth(waist, waist - .16, y))
    sk.p = G.reshape(-1, 3); weld(sk); sk.attrs["sway"] = np.tile(sway * s ** 2.2, n + 1); sk.attrs["cov"][:, 0] = sk.p[:, 1]; return sk


def scaled(c, count, rows, v0, v1, kind="sequin", zone=0, every=None, keep=None, wide=.62, long=1.75, lift=.0042, m=3):
    """Overlapping fish scales laid on the tail, each one a small curved plate. every(i, j) picks which rows of plates belong to this colour."""
    D, V_, OUT, T_, base = [], [], [], [], 0; u, w = np.meshgrid(np.linspace(-1, 1, 5), np.linspace(0, 1, m), indexing="ij"); tri = grid_tris(5, m); H_ = (v1 - v0) / rows
    for j in range(rows):
        for i in range(count):
            if every and not every(i, j): continue
            d = (i + .5 * (j % 2)) * 360 / count; v = v0 + j * H_
            if keep and not keep((d + 180) % 360 - 180, v): continue
            D.append(d + u * wide * 360 / count * np.sqrt(np.clip(1 - np.clip(w - .35, 0, 1) ** 2 / .43, .0, 1))); V_.append(np.clip(v + H_ * long * w, 0, 1)); OUT.append(lift * (.10 + w) + lift * .55 * (1 - u ** 2)); T_.append(tri + base); base += 5 * m
    p, nn, k = c.at(np.stack(D).ravel(), np.stack(V_).ravel()); P = p + nn * np.stack(OUT).ravel()[:, None]; t = np.concatenate(T_); g = normals(P, t); t = t if (g * nn).sum() > 0 else t[:, ::-1]; s = c.sk
    return finish("scales", P, t, kind, zone, w=s.w[k], sway=s.attrs["sway"][k], morphs={a: b[k] for a, b in s.morphs.items()})


def fin(root, edge, name="fin", kind="wing", zone=1, rays=9, wave=.010, out=(0, 0, 1.0), sway=(.4, 1.0), ray_kind="pearl", ray_zone=2, rr=.0016, n=None, m=12, curl=None, w="hips", both=True, power=1.0, morphs="none"):
    """A finned sheet between a root line and an edge line, stiffened with rays. Returns [sheet, rays]."""
    mo = {"morphs": {}} if morphs == "none" else {"torso": False} if w == "head" else {}; n = n or rays * 8 + 1; f = lambda q: np.stack([np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(q)), np.asarray(q, float)[:, i]) for i in range(3)], 1); r_, e_ = f(root), gaussian_filter1d(f(edge), n / len(edge) * .30, axis=0, mode="nearest"); u, t = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing="ij"); out = np.asarray(out, float); th = np.cos(u * rays * PI2)
    e_ = e_ + (e_ - r_) * (.045 * np.cos(np.linspace(0, 1, n) * rays * PI2))[:, None]; P = r_[:, None] + (e_ - r_)[:, None] * t[..., None] ** power + out * (wave * th * t ** 1.3)[..., None]
    if curl is not None: P = P + np.asarray(curl(u, t))
    sw = sway[0] + (sway[1] - sway[0]) * t; q = P.reshape(-1, 3); T_ = grid_tris(n, m); T_ = T_ if (normals(q, T_) @ out).mean() > 0 else T_[:, ::-1]; ms = [finish(name, q, T_, kind, zone, w=w, sway=sw.ravel(), uv=np.stack([u.ravel(), t.ravel()], 1) * .3, **mo)]
    if both: ms.append(finish(name + "back", q - normals(q, T_) * .0022, T_[:, ::-1], kind, zone, w=w, sway=sw.ravel(), uv=np.stack([u.ravel(), t.ravel()], 1) * .3, **mo))
    R_, S_ = [], []
    for i in range(rays + 1): j = min(int(i * (n - 1) / rays), n - 1); R_.append(tube(P[j] + out * .0010, rr * (1.5 - .9 * t[0]), 5)[:2]); S_.append(np.repeat(sw[j], 5))
    if ray_kind: ms.append(finish(name + "rays", *merge(R_), ray_kind, ray_zone, w=w, sway=np.concatenate(S_), **mo))
    return ms


def fluke(y=.135, span=.34, r=.045, up=.13, low=.012, z0=-.050, bow=.13, kind="wing", zone=1, rays=8, wave=.010, notch=.035, mid=None, **k):
    """Two lobes that sweep out over the floor and turn up at the tips."""
    ms = []
    for s in (1, -1):
        root = np.array([[s * r * 1.02, y + .045, z0], [s * r * .9, y + .01, z0 + .010], [s * r * .5, y - .02, z0 + .012], [0, y - .030, z0 + .012]])
        edge = np.array([[s * span * .52, y + .10 * up / .13, z0 - .01], [s * span * .84, y + up * .86, z0 + bow * .5], [s * span, y + up * .55, z0 + bow], [s * span * .93, y - .02, z0 + bow * 1.2], [s * span * .74, y - .085, z0 + bow * 1.25], [s * span * .50, low, z0 + bow * 1.1], [s * span * .24, low + .002, z0 + bow * .8], [s * .004, low + notch, z0 + bow * .45]])
        ms += fin(root, edge, "fluke", kind, zone, rays, wave, out=(0, .30, .95), curl=lambda u, t: np.stack([0 * u, .030 * np.sin(t * np.pi) * (1 - u), .035 * np.sin(t * np.pi)], -1), **k)
    return ms


def hipfins(y=.86, L=.13, drop=.12, kind="wing", zone=1, rays=5, **k):
    ms = []
    for s in (1, -1):
        r = lambda yy: ray(np.array([0, max(yy, .62), 0]), np.array([s * 1.0, 0, 0])) + .008; root = np.array([[s * r(y + .03), y + .03, .0], [s * r(y - .035) * .99, y - .035, -.004]]); edge = np.array([[s * (r(y) + L * .45), y + .065, -.045], [s * (r(y) + L), y + .02, -.06], [s * (r(y) + L * .86), y - drop * .6, -.05], [s * (r(y) + L * .30), y - drop, -.03]]); ms += fin(root, edge, "sidefin", kind, zone, rays, .006, out=(0, .1, 1.0), sway=(.05, .5), morphs="skin", **k)
    return ms


def veil(a, y0, y1, R, low, zone=1, kind="wing", rays=6, wave=.016, L=None, r=.050, **k):
    """One long trailing fin standing out from the tail at angle a."""
    d = np.array([np.sin(a), 0, np.cos(a)]); sd = np.array([np.cos(a), 0, -np.sin(a)]); q = lambda rr, y, side_=0: d * rr + sd * side_ + np.array([0, y, curve(y)])
    root = np.array([q(r * 1.35, y0), q(r * 1.1, (y0 + y1) / 2), q(r * .8, y1)]); edge = np.array([q(R * .55, y0 - .02), q(R * .92, (y0 * .6 + y1 * .4)), q(R * 1.05, y1 + .06, .02), q(R * .95, low + .03, .03), q(R * .62, low, .02), q(R * .28, low + .012)]); return fin(root, edge, "veil", kind, zone, rays, wave, out=sd, **k)


TAIL = {"arms": 8, "hide": [torso(-1, 1.030)]}
SHELLS = lambda c, n, r, zone=2, v=.035, kind="pearl": c.sew("waist", [(k * 360 / n, v) for k in range(n)], lambda q, m, i: put(shell3(r * (.74 if i % 2 else 1)), q + m * .012, m), kind, zone)


@garment("moonscale-tail")
def _():
    sk = tailskin("satin", 0); on(sk); c = Cloth(sk); pick = lambda i, j: (i * 7 + j * 3) % 11 == 0
    return [sk, scaled(c, 22, 40, .02, .955, "satin", 0, lambda i, j: not pick(i, j)), scaled(c, 22, 40, .02, .955, "gem", 1, pick), W1(1.066, .0075, "pearl", 2, .0130)] + fluke() + hipfins() + [SHELLS(c, 12, .027)], TAIL


@garment("betta-tail")
def _():
    sk = tailskin("satin", 0, end=.042); on(sk); c = Cloth(sk); ms = [sk, scaled(c, 26, 48, .02, .955, "satin", 0)]
    for k, a in enumerate((.95, -.95, 1.75, -1.75, 2.55, -2.55, np.pi)): ms += veil(a, .56 - .05 * (k // 2), .13, .33 + .04 * (k // 2), .012, 1, "tulle")
    ms += fluke(span=.30, up=.09, rays=7, kind="tulle"); ms += hipfins(.88, .17, .20, "tulle", rays=7); a = np.linspace(0, 360, 200)
    return ms + [c.lines("pearls", [(a, .10 + .028 * np.cos(np.radians(a) * 6))], .0026, "gold", 2), c.sew("drops", [(k * 60, .145) for k in range(6)] + [(k * 60 + 30, .085) for k in range(6)], lambda q, m, i: put([sphere((0, 0, .002), .0072 if i < 6 else .0050, 10, 8)], q, m), "pearl", 2)], TAIL


def patches(seed, cut_=.18):
    """Large soft islands of colour, like a koi's back."""
    g = np.random.default_rng(seed); A_ = [(g.uniform(-180, 180), g.uniform(.05, .95), g.uniform(26, 52), g.uniform(.05, .13)) for _ in range(26)]
    return lambda d, v: max(np.exp(-(((d - a + 180) % 360 - 180) / w) ** 2 - ((v - b) / h) ** 2) for a, b, w, h in A_) > cut_ + .4


@garment("koi-tail")
def _():
    sk = tailskin("satin", 0); on(sk); c = Cloth(sk); f = patches(6); ms = [sk, scaled(c, 24, 44, .02, .955, "satin", 0, keep=lambda d, v: not f(d, v)), scaled(c, 24, 44, .02, .955, "satin", 1, keep=f)]
    ms += fluke(span=.36, up=.17, rays=9, wave=.014, kind="tulle", zone=0, ray_kind="satin", ray_zone=1) + hipfins(.87, .15, .15, "tulle", 0, 6, ray_kind="satin", ray_zone=1) + veil(np.pi, .84, .55, .24, .50, 0, "tulle", 7, .008, r=.10, ray_kind="satin", ray_zone=1); q, n = ring_points(lambda a: 1.060 - .020 * np.cos(a), 150, off=.0160)
    return ms + [finish("cord", *tube(q, .0060, 8, closed=True)[:2], "satin", 1), sewn("knot", put(bow(.050, .024, .16, droop=.5), q[0] + n[0] * .010, n[0]), "satin", 1), sewn("coin", put([tube(np.array([[0, 0, 0], [0, 0, .0005], [0, 0, .005], [0, 0, .0055]]), np.array([.0005, .016, .016, .0005]), 24)[:2]], q[0] + n[0] * .020, n[0]), "gold", 2)], TAIL


@garment("orca-tail")
def _():
    sk = tailskin("vinyl", 0, end=.044); on(sk); c = Cloth(sk); d, v = np.meshgrid(np.linspace(-1, 1, 21), np.linspace(.0, .985, 40), indexing="ij"); wd = 46 - 14 * np.sin(v * np.pi) + 10 * np.sin(v * 9)
    def sheet(D, V_, kind, zone): p, nn, k = c.at(D.ravel(), V_.ravel()); t = grid_tris(*D.shape); q = p + nn * .0030; t = t if (normals(q, t) * nn).sum() > 0 else t[:, ::-1]; s = c.sk; return finish("patch", q, t, kind, zone, w=s.w[k], sway=s.attrs["sway"][k], morphs={a: b[k] for a, b in s.morphs.items()})
    e, r = np.meshgrid(np.linspace(0, PI2, 30), np.linspace(.01, 1, 6), indexing="ij"); ms = [sk, sheet(d * wd, v, "vinyl", 1)] + [sheet(s * 100 + np.cos(e) * 22 * r * (1 + .3 * np.sin(e)), .26 + np.sin(e) * .055 * r + s * 0 * r, "vinyl", 1) for s in (1, -1)]
    solid = dict(kind="vinyl", zone=0, wave=.0, ray_kind=None, notch=.055); ms += fluke(span=.37, up=.12, rays=4, **solid) + fluke(span=.365, up=.118, rays=4, z0=-.044, **{**solid, "zone": 1}); z0 = -ray(np.array([0, .90, 0]), np.array([0, 0, -1.0])); ms += fin(np.array([[0, .98, z0 + .010], [0, .80, z0 + .012]]), np.array([[0, .985, z0 - .03], [0, .97, z0 - .11], [0, .92, z0 - .17], [0, .875, z0 - .165], [0, .84, z0 - .09], [0, .795, z0 - .01]]), "dorsal", "vinyl", 0, 4, 0, out=(1.0, 0, 0), ray_kind=None, sway=(.03, .2), morphs="skin")
    return ms + hipfins(.80, .15, .16, "vinyl", 0, 4, ray_kind=None) + [W1(1.064, .0085, "silver", 2, .0140), sewn("charm", put(shell3(.026), at(0, 1.050, .020), (0, 0, 1)), "silver", 2)], TAIL


@garment("seahorse-tail")
def _():
    sk = tailskin("satin", 0, low=.330, end=.056, knee=.076, rows=40, dip=.030); on(sk); c = Cloth(sk); k = np.linspace(0, 1, 120); a = -np.pi / 2 - .55 + k * 9.2; R_ = .150 * (1 - k) ** .85 + .020; sp = np.stack([.120 + np.cos(a) * R_ * 1.0, .185 + np.sin(a) * R_, .035 * k + curve(.12)], 1); top = np.array([[.022 * np.sin(smooth(.75, .33, .34) * PI2), .350, curve(.35)], [-.005, .25, curve(.25)], [-.018, .15, curve(.15)]])
    q = np.r_[top, sp]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; u = np.linspace(0, s[-1], 170); q = gaussian_filter1d(np.stack([np.interp(u, s, q[:, i]) for i in range(3)], 1), 3, axis=0, mode="nearest"); kk = u / u[-1]; r = .058 * (1 - kk) ** .75 + .010; sw = .42 * .5 * (1 - .4 * kk)
    P, S = [tube(q, r * (1 + .10 * np.abs(np.sin(kk * 60)) ** 3), 18)[:2]], [np.repeat(sw, 18)]; K, S2 = [], []; tn = np.gradient(q, axis=0); tn /= np.linalg.norm(tn, axis=1, keepdims=True)
    for j in range(10, 168, 7):
        nrm = np.cross(tn[j], [0, 0, 1.0]); nrm /= np.linalg.norm(nrm); nrm = nrm * (1 if j < 0 else 1); e = np.linspace(0, PI2, 22, endpoint=False); b = np.cross(tn[j], nrm); K.append(tube(q[j] + (np.cos(e)[:, None] * nrm + np.sin(e)[:, None] * b) * r[j] * 1.05, .0038 * (1.1 - .6 * kk[j]), 6, closed=True)[:2]); S2.append(np.full(22 * 6, sw[j])); K.append(sphere(q[j] + nrm * r[j] * 1.12, .0072 * (1.15 - .7 * kk[j]), 9, 7)); S2.append(np.full(len(K[-1][0]), sw[j]))
    rings = [(np.linspace(0, 360, 120), np.full(120, v)) for v in np.linspace(.12, .97, 11)]; keel = [((d, d), (.12, .97)) for d in (0, 60, 120, 180, 240, 300)]
    ms = [sk, finish("curl", *merge(P), "satin", 0, w="hips", sway=np.concatenate(S), morphs={}), finish("ridges", *merge(K), "satin", 1, w="hips", sway=np.concatenate(S2), morphs={}), c.lines("rings", rings, .0048, "satin", 1), c.lines("keels", keel, .0040, "satin", 1), c.sew("studs", [(d, v) for v in np.linspace(.12, .97, 11) for d in (0, 60, 120, 180, 240, 300)], lambda q_, m, i: put([sphere((0, 0, .002), .0080, 9, 7)], q_, m), "pearl", 2)]
    z0 = -ray(np.array([0, .92, 0]), np.array([0, 0, -1.0])); return ms + fin(np.array([[0, 1.02, z0 + .006], [0, .80, z0 + .008]]), np.array([[0, 1.045, z0 - .05], [0, 1.00, z0 - .11], [0, .90, z0 - .13], [0, .80, z0 - .09], [0, .77, z0 - .02]]), "dorsal", "wing", 1, 8, .008, out=(1.0, 0, 0), sway=(.03, .3), morphs="skin") + [W1(1.064, .0090, "satin", 1, .0140), SHELLS(c, 6, .026, 2, .02)], TAIL


@garment("octopus-skirt")
def _():
    sk = skirt("cap", "satin", 1.070, .800, .045, folds=8, fold=.010, rows=20, n=160, zone=0, power=1.0, legs=0, clear=.010, sway=.12, lift=lambda a, t: -.075 * t ** 2 * np.abs(np.sin(a * 4)) ** .7); on(sk); c = Cloth(sk); A_, SA, B_, SB = [], [], [], []
    for i in range(8):
        a = (i + .5) * PI2 / 8; d = np.array([np.sin(a), 0, np.cos(a)]); sd = np.array([np.cos(a), 0, -np.sin(a)]); g = 1 if i % 2 else -1; k = np.linspace(0, 1, 80); R0 = np.array([.128, 0, .118]); rad = .02 + .02 * np.sin(k * np.pi) + (.24 + .05 * (i % 3)) * smooth(.40, .92, k); y = .860 * (1 - smooth(-.10, .66, k)) + .040 - .012 * k; tip = smooth(.72, 1, k); ang = tip * 5.4; cr = .085 * smooth(.74, .84, k)
        q = d * R0 * 1.0 + d * rad[:, None] + sd * (g * .035 * np.sin(k * 6.5) * smooth(.15, .6, k))[:, None] + np.outer(y, [0, 1, 0]); L = np.linspace(.085, .012, 80); q = q + d * (np.sin(ang) * L * tip)[:, None] * .9 + np.outer((1 - np.cos(ang)) * L * smooth(0, .3, tip), [0, 1, 0]); q = gaussian_filter1d(q, 1.5, axis=0, mode="nearest"); r = .056 * (1 - k) ** .85 + .0055; q[:, 1] = np.maximum(q[:, 1], r + .002); s_ = .55 * k ** 1.6
        A_.append(tube(q, r, 14)[:2]); SA.append(np.repeat(s_, 14)); tn = np.gradient(q, axis=0); tn /= np.linalg.norm(tn, axis=1, keepdims=True); o = d - tn * (tn @ d)[:, None]; o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-6); w_ = np.cross(tn, o)
        for j in range(16, 78, 3):
            for h in (1, -1): n_ = o[j] * .80 + w_[j] * h * .60; m = put([tube(circle(r[j] * .27, 12), r[j] * .10, 5, closed=True)[:2], sphere((0, 0, 0), r[j] * .18, 7, 5, (1, 1, .5))], q[j] + n_ * r[j] * .98, n_, up=tn[j]); B_ += m; SB += [np.full(len(x[0]), s_[j]) for x in m]
    return [sk, finish("arms", *merge(A_), "satin", 0, w="hips", sway=np.concatenate(SA), morphs={}), finish("suckers", *merge(B_), "pearl", 1, w="hips", sway=np.concatenate(SB), morphs={}), c.sew("spots", scatter(26, .18, .85, 2), lambda q, m, i: put([sphere((0, 0, 0), .010 + .005 * (i % 3), 12, 7, (1, 1, .25))], q, m), "satin", 1), W1(1.064, .0085, "gold", 2, .0150), SHELLS(c, 8, .026, 2, .03, "gold")], {"arms": 14, "hide": [torso(-1, 1.030)]}


# ================================================================ FEATURES
@garment("fin-ears")
def _():
    ms = []
    for s in (1, -1):
        c, n = head_side(s, 1.42, .10, .004); u = np.array([[0, .034, .010], [0, .012, .016], [0, -.012, .014], [0, -.030, .004]]); e = np.array([[s * .040, .098, -.040], [s * .072, .070, -.052], [s * .088, .030, -.056], [s * .080, -.010, -.050], [s * .054, -.044, -.030], [s * .020, -.056, -.006]]); ms += fin(c + u, c + e, "ear", "wing", 0, 6, .005, out=(s * .3, 0, 1.0), sway=(0, .10), w="head", morphs="skin", ray_kind="satin", ray_zone=1, rr=.0018)
        ms.append(H("pearls", [sphere(c + np.array([s * .008, .030 - .020 * j, .014 - .002 * j * j]), .0062 - .0008 * j, 11, 8) for j in range(4)], "pearl", 2))
    return ms, NO


@garment("coral-antlers")
def _():
    g = np.random.default_rng(12); P, T_ = [], []; c, n = head_side(1, .58, .92, .006)

    def grow(p, d, L, r, k):
        e = p + d * L; P.append(tube(np.array([p, (p + e) / 2 + g.normal(0, .06, 3) * L, e]), np.array([r, r * .86, r * .74]), 8)[:2])
        if k == 0: T_.append(sphere(e, r * 1.05, 9, 7)); return
        for j in range(2 if k < 3 else 3): v = d + np.array([g.normal(.15, .55), 0, g.normal(0, .35)]); v[1] = abs(v[1]) * .7 + .35; grow(e, v / np.linalg.norm(v), L * g.uniform(.68, .9), r * .74, k - 1)
    grow(c, np.array([.42, .90, .0]) / np.linalg.norm([.42, .90]), .042, .0072, 3); b = put([sphere((0, 0, 0), .0085, 12, 8, (1, 1, .6))] + [sphere((.012 * np.cos(q), .012 * np.sin(q), -.001), .0042, 8, 6) for q in np.arange(6) * PI2 / 6], c, n)
    return [H("coral", mirror(P), "satin", 0), H("tips", mirror(T_), "satin", 1), H("pearls", mirror(b), "pearl", 2)], NO


@garment("angler-lure")
def _():
    c, n = head_side(1, .0, 1.05, .004); k = np.linspace(0, 1, 40); q = c + np.stack([.030 * np.sin(k * 3.0), .135 * np.sin(k * 2.35), .170 * k ** 1.4], 1); e = q[-1]; S = [sphere(e + [0, -.016, .004], .0165, 18, 13)]; sw = np.repeat(.30 * k ** 2, 8)
    return [finish("stalk", *tube(q, .0040 * (1.35 - .8 * k), 8)[:2], "satin", 0, w="head", torso=False, sway=sw), finish("cap", *merge([sphere(e + [0, -.004, .003], .0100, 12, 8, (1, .7, 1))] + [tube(np.array([e + [0, -.004, .003], e + [np.cos(a) * .012, -.020, .004 + np.sin(a) * .012], e + [np.cos(a) * .009, -.034, .004 + np.sin(a) * .009]]), np.array([.0022, .0015, .0005]), 5)[:2] for a in np.arange(5) * PI2 / 5]), "satin", 0, w="head", torso=False, sway=.30), finish("light", *merge(S), "glow", 1, w="head", torso=False, sway=.30), H("frill", put([tube(np.array([[0, 0, 0], [np.cos(a) * .018, np.sin(a) * .018, .006], [np.cos(a) * .030, np.sin(a) * .030, .002]]), np.array([.0040, .0046, .0008]), 6, flat=.4, up=np.tile([0, 0, 1.0], (3, 1)))[:2] for a in np.arange(7) * PI2 / 7], c, n), "satin", 0)], NO


@garment("axolotl-gills")
def _():
    F, S = [], []
    for j, (el, L, up) in enumerate(((.42, .105, .62), (.20, .115, .16), (-.02, .095, -.28))):
        c, n = head_side(1, 1.38, el, .004); k = np.linspace(0, 1, 30); q = c + np.stack([L * k, L * (up * k + .22 * k ** 2), -.035 * k ** 1.5], 1); S.append(tube(q, .0062 * (1.2 - .85 * k), 9)[:2])
        for i in range(4, 30):
            f = .026 * np.sin(np.pi * (i - 1) / 31) ** .6
            for g in (1, -1): e = np.linspace(0, 1, 5)[:, None]; d = np.array([.45, g * .9, .30 * (i % 2)]); F.append(tube(q[i] + d * f * e + np.array([.006, 0, 0]) * e ** 2, .0024 * (1.1 - .7 * e[:, 0]), 5)[:2])
    return [H("stems", mirror(S), "satin", 0), H("feathers", mirror(F), "feather", 1)], NO


@garment("tide-marks")
def _():
    M = []
    for s in (1, -1):
        for x0, y0, sc in ((.047, 1.606, 1.55), (.060, 1.590, 1.05)):
            a = np.linspace(0, 4.3, 26); r = .0066 * sc * (1 - a / 5.6); pts = [(s * (x0 + np.cos(a_ + 2.6) * r_), y0 + np.sin(a_ + 2.6) * r_) for a_, r_ in zip(a, r)][::-1] + [(s * (x0 - .0066 * sc + .004 * u), y0 + .0030 - .0150 * u * sc) for u in np.linspace(.2, 1, 6)]; q = np.array(skin_line(pts, .0008)); M.append(through("wave", [tube(q, .0016 * np.sin(np.linspace(.35, 2.9, len(q))) ** .5, 6)[:2]], "satin", 0, q[12]))
        for i in range(3): p, n = face_at(s * (.040 + .0075 * i), 1.5985 - .0035 * i + .012 * (i == 9)); M.append(through("dot", [sphere(p + n * .0002, .0013 - .0002 * i, 8, 6)], "satin", 0, p))
    for i, (x, y, r) in enumerate(((0, 1.7010, .0030), (.0095, 1.6990, .0021), (-.0095, 1.6990, .0021), (.0180, 1.6945, .0015), (-.0180, 1.6945, .0015))): p, n = face_at(x, y); M.append(through("dot", put([pillow(drop2d(r * 1.6), r * .5, 4)], p + n * .0003, n), "gem", 1, p))
    return M, NO


@garment("starfish-freckles")
def _():
    M = []
    for i, (x, y, r) in enumerate(((.044, 1.610, .0058), (.057, 1.603, .0040), (.050, 1.596, .0032), (-.044, 1.609, .0050), (-.055, 1.601, .0056), (-.048, 1.595, .0030), (.002, 1.6255, .0036))): p, n = face_at(x, y); M.append(through("star", put(star3(r, .34), p + n * .0002, n, roll=i * .8), "satin", i % 2, p))
    return M, NO


@garment("pearl-tears")
def _():
    M = []
    for s in (1, -1):
        for i in range(7): u = i / 6; x, y = .0230 + .0400 * u, 1.6120 - .0050 * np.sin(u * np.pi) + .0110 * u ** 2; p, n = face_at(s * x, y); r = .0012 + .0012 * np.sin(np.pi * (i + .6) / 7); M.append(through("pearl", [sphere(p + n * r * .4, r, 10, 8)], "pearl", 0, p))
        p, n = face_at(s * .0400, 1.5990); M.append(through("drop", put([gem((0, 0, .0006), .0032, 8, .5)], p, n), "gem", 1, p))
    p, n = face_at(0, 1.6990); M.append(through("shell", put([(q * [1, 1, .7], t) for q, t in shell3(.0070)], p + n * .0004, n), "pearl", 0, p)); return M, NO


@garment("sail-fin")
def _():
    z = lambda y: -ray(np.array([0, y, 0]), np.array([0, 0, -1.0])) - .010; ys = np.linspace(1.375, 1.070, 7); root = np.array([[0, y, z(y)] for y in ys]); e = np.array([[0, 1.470, z(1.37) - .070], [0, 1.480, z(1.37) - .165], [0, 1.400, z(1.3) - .215], [0, 1.290, z(1.3) - .215], [0, 1.180, z(1.2) - .165], [0, 1.080, z(1.1) - .095], [0, 1.030, z(1.08) - .025]]); ms = []
    for s, an in ((1, .55), (-1, -.55), (0, 0)):
        sc = 1.0 if s == 0 else .72; d = e - root; d = d * sc; x = -d[:, 2] * np.sin(an); q = root + np.stack([x, d[:, 1], d[:, 2] * np.cos(an)], 1); ms += fin(root + [s * .010, 0, 0], q + [s * .010, 0, 0], "sail", "wing", 0, 9, .009, out=(1.0, 0, 0), sway=(0, .35), w="chest", ray_kind="satin", ray_zone=1, rr=.0021)
    return ms + [finish("pearls", *merge([sphere([0, y, z(y) + .002], .0085, 12, 9) for y in np.linspace(1.375, 1.070, 13)]), "pearl", 2, w="chest")], NO
