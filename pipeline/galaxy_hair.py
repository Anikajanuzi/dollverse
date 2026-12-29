"""Galaxy World hairstyles, saved through hair.build like every other season."""
import numpy as np
from scipy.interpolate import CubicSpline

from geom import sphere, smooth


def path(keys, n=60): return CubicSpline(np.linspace(0, 1, len(keys)), np.asarray(keys, float))(np.linspace(0, 1, n))


def unit(*d): d = np.array(d, float); return d / np.linalg.norm(d)


def fifth_season(save):
    from hair import Style, cap, comb, fringe, knot, lock, loose, mass, plait, scalp, split_gather, gathered, strands, swept_back, tail, tie, tube, wisps
    at = lambda d, off: scalp(np.arctan2(d[0], d[2]), np.arcsin(d[1]), off)

    s = Style(); acc = []  # two planet buns, each with a ring of hair round it, over long straight lengths
    loose(s, 0.56, seed=301, lvar=0.03, q0=0.24, az=(96, 181), spread=0.26, lift=0.010, clump=0.0014)
    for sg in (1, -1):
        dd = unit(.64 * sg, .77, -.04); split_gather(s, dd, seed=302 + sg); c = at(dd, .046); knot(s, c, .050, dd, seed=19, squash=.95)
        ax = unit(.34 * sg, .86, .40); x = np.cross(ax, [0, 0, 1.0]); x /= np.linalg.norm(x); y = np.cross(ax, x); a = np.linspace(0, 2 * np.pi, 84, endpoint=False)
        for R, w in ((.071, .0092), (.090, .0070)):
            q = c + dd * .006 + np.outer(np.cos(a), x) * R + np.outer(np.sin(a), y) * R; s.add(strands(tube(q, w, 9, closed=True, flat=.42, up=np.tile(ax, (len(a), 1))), w), .05)
        acc.append(tie(c - dd * .034, dd, .0060, .036))
    fringe(s, seed=33, y_end=1.660, span=52, sweep=.04); wisps(s, 31, .12); save(s, "saturn-buns", acc)

    s = Style(); d = unit(0, .93, -.36); gathered(s, d, off=.013, lift=.016, seed=311); c = at(d, .012); acc = [tie(c + d * .012, d, .0080, .021)]  # a tall tail that streams behind her like a comet
    q = path([c, c + [0, .070, -.012], c + [0, .118, -.075], c + [.004, .092, -.165], c + [.012, -.020, -.222], c + [.024, -.190, -.232], c + [.030, -.360, -.262], c + [.022, -.480, -.330]], 70)
    s.add(mass(q, .014, .044, seed=312, wave=.006, wl=.2, tip=.12), smooth(.10, 1, np.tile(np.linspace(0, 1, 70), 45)) * .9)
    rng = np.random.default_rng(313)
    for i in range(9):
        a = i * 2.4; w = np.array([np.cos(a), .35 * np.sin(a), np.sin(a) * .8]) * .040; k = np.linspace(0, 1, 70)[:, None]; s.add(mass(q + w * smooth(.03, .5, k) * (1 + .7 * k), .005, .0095, n=14, seed=314 + i, wave=.010, wl=rng.uniform(.13, .19), curl_phase=a, tip=.1), smooth(.10, 1, np.tile(np.linspace(0, 1, 70), 15)) * 1.0)
    for j in (17, 27): t = q[j + 1] - q[j - 1]; acc.append(tie(q[j], t, .0055, .041))
    fringe(s, seed=35, span=50, sweep=.55, y_end=1.655); wisps(s, 36, .11); save(s, "comet-ponytail", acc)

    s = Style(); s.add(cap(.004)); rng = np.random.default_rng(321)  # long waves that have forgotten which way is down
    for sd in (1, -1): swept_back(s, sd, np.array([.12 * sd, .50, -.86]), off=.018, lift=.026, seed=322 + sd)
    for i in range(39):
        u = -1 + 2 * (i % 13 + .5) / 13; row = i // 13; ph = np.pi + u * 1.62; el = (.70, .30, -.02)[row]; a = scalp(ph, el, .002); o = unit(np.sin(ph), 0, np.cos(ph)); L = (.27, .34, .36)[row] * rng.uniform(.85, 1.12); up = (.10, -.42, -1.05)[row] + rng.uniform(-.10, .10); side = np.array([o[2], 0, -o[0]])
        k = np.linspace(0, 1, 46)[:, None]; g = (o + [0, up, 0]); g /= np.linalg.norm(g); q = a + g * L * k ** .92 + side * .034 * np.sin(k * 7.5 + i * .55) * k + np.array([0, 1.0, 0]) * (.022 * np.sin(k * 7.0 + i * .7) * k + (.15, .15, .17)[row] * k ** 2.6)
        s.add(mass(q, .024, .040, n=26, seed=325 + i, clump=.12, tip=.30, flat=.55, lvar=.08), smooth(.15, 1, np.tile(np.linspace(0, 1, 46), 27)) * 1.0)
    for sd in (1, -1):
        for j in range(3): k = np.linspace(0, 1, 40)[:, None]; a = scalp(np.radians(64 + 9 * j) * sd, .18 - .06 * j, .006); s.add(lock(a + np.array([sd * (.12 + .03 * j), -.02 + .05 * j, .035]) * k + np.array([0, 1, 0]) * (.020 * np.sin(k * 7 + j) + .05 * k ** 2) + np.array([0, 0, 1]) * .016 * np.sin(k * 6 + j * 2), .0070, thick=.55), np.repeat(k[:, 0], 8) * .9)
    fringe(s, seed=37, span=50, sweep=.40, y_end=1.660); save(s, "zero-g-waves")

    s = Style()  # razor bob: short on one side, to the collarbone on the other
    s.add(cap())
    for sd, ln in ((1, .245), (-1, .105)):
        for j in range(3): s.add(comb(sd, ln, n=74, seed=341 + sd + 4 * j, layer=j, off=.012 * (1 - .4 * j), az=(66, 181), leave=(0, -.34), lift=.018, clump=.0008, lvar=.004, spread=.07, end_in=.030 if sd > 0 else .020, taper_out=0.0))
    for j in range(2): s.add(comb(1, .285 - .01 * j, n=48, seed=349 + j, layer=j, q0=0, q1=.40, az=(64, 100), leave=(0, -.12), back=False, forward=.022, fan=(.080, .108), clump=.0008, lift=.016, lvar=.004, taper_out=0.0))
    fringe(s, seed=39, span=58, sweep=-.75, y_end=1.650); save(s, "nova-bob")

    s = Style(); s.add(cap()); acc = []  # plaited loops, two high and two that hang to the shoulders
    for sg in (1, -1):
        dd = unit(.74 * sg, .62, -.26); split_gather(s, dd, seed=361 + sg); c = at(dd, .016)
        up_ = path([c, c + [.030 * sg, .072, -.006], c + [.082 * sg, .104, -.012], c + [.122 * sg, .066, -.016], c + [.106 * sg, .010, -.014], c + [.052 * sg, -.012, -.008], c + [.006 * sg, .002, -.004]], 110); plait(s, up_, turns=8, size=.80, taper=0.0, side_depth=False, end=0, sway=.10)
        dn = path([c, c + [.034 * sg, -.050, -.010], c + [.052 * sg, -.150, -.012], c + [.036 * sg, -.232, -.014], c + [.004 * sg, -.222, -.034], c + [-.010 * sg, -.140, -.046], c + [-.004 * sg, -.030, -.024]], 130); plait(s, dn, turns=10, size=.80, taper=0.0, side_depth=False, end=0, sway=.0)
        acc.append(tie(c + dd * .010, dd, .0085, .024))
    fringe(s, seed=41, span=48, y_end=1.658); wisps(s, 42, .10); save(s, "orbit-loops", acc)
