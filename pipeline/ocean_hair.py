"""Ocean Kingdom: hair that has only ever known water."""
import numpy as np
from hair import (C, Style, Mesh, bone_mix, cap, coil, comb, district, fringe, gathered, knot, lock, loose, plait, scalp, smooth, strands, swept_back, tie, wisps)
from geom import sphere, tube


def beads(centres, r, kind="pearl", zone=1):
    """Pearls that ride on the hair; each keeps the sway of the hair beneath it."""
    P, T, S, o = [], [], [], 0
    for c, q in zip(centres, np.broadcast_to(r, len(centres))):
        p, t = sphere(c, q, 9, 6); P.append(p); T.append(t + o); o += len(p); S.append(np.full(len(p), 0.8 * float(smooth(1.50, 1.30, c[1]))))
    p, s = np.concatenate(P), np.concatenate(S)
    return Mesh("tie", p, np.concatenate(T), bone_mix(len(p), head=1 - s, chest=s), material=kind, morphs={"district": district(p)}, attrs={"sway": s, "cov": np.stack([p[:, 1], np.full(len(p), -0.25)], 1)}, extras={"zone": zone, "tri": 1})


def ocean_season(save):
    s = Style()  # hip length, in slow heavy curls like a swell coming in
    loose(s, 0.70, seed=211, wave=0.024, wl=0.205, lvar=0.10, layers=3, spread=0.50, lift=0.014, taper_out=0.08, clump=0.0030)
    for sd in (1, -1):
        for j in (0, 1): s.add(comb(sd, 0.52 - 0.05 * j, n=52, layer=j, seed=221 + sd + 4 * j, q0=0.0, q1=0.52, az=(68, 124), leave=(-0.02, -0.20), back=False, forward=0.032, off=0.010, lift=0.012, fan=(0.078, 0.158), wave=0.020, wl=0.20, lvar=0.12, depth=0.015))
    wisps(s, 31, 0.09); save(s, "siren-curls")

    s = Style(); rng = np.random.default_rng(23)  # a round bob whose edge breaks into foam
    loose(s, 0.105, seed=231, lvar=0.04, az=(74, 181), leave=(0.0, -0.35), end_in=0.006, spread=0.16, lift=0.024, wave=0.006, wl=0.10)
    for row, (el, off, m) in enumerate(((-0.62, 0.042, 30), (-0.86, 0.038, 26), (-0.38, 0.046, 30), (-0.16, 0.044, 30))):
        for i in range(m):
            a = np.radians(62 + 236 * (i + 0.5 * (row % 2)) / m); c = scalp(a, el + rng.uniform(-.05, .05), off + rng.uniform(-0.004, 0.008)); o = c - C; o /= np.linalg.norm(o)
            coil(s, c, o, rng, r0=0.0150, thick=0.0086)
    fringe(s, seed=29, y_end=1.660, sweep=0.08, span=57); save(s, "seafoam-bob")

    s = Style(); d = np.array([-0.35, -0.30, -0.88]); gathered(s, d, off=0.016, lift=0.014, seed=41)  # one thick braid with pearls caught in it
    a0 = scalp(np.arctan2(d[0], d[2]), np.arcsin(d[1] / np.linalg.norm(d)), 0.01); path = np.array([a0, a0 + [-0.03, -0.05, 0.0], [-0.108, 1.488, -0.002], [-0.122, 1.425, 0.096], [-0.112, 1.32, 0.158], [-0.100, 1.20, 0.170], [-0.094, 1.06, 0.148], [-0.092, 0.96, 0.146]])
    end = plait(s, path, turns=6.5, size=1.35, taper=0.42)
    from scipy.interpolate import CubicSpline
    k = np.linspace(0.42, 0.92, 9); q = CubicSpline(np.linspace(0, 1, len(path)), path)(k); q[:, 2] += 0.021 * (1 - 0.35 * k); q[:, 0] += 0.007 * np.where(np.arange(9) % 2, 1, -1)
    wisps(s, 33, 0.11); acc = [beads(q, 0.0056)]
    if end is not None: acc.append(end if isinstance(end, Mesh) else tie(np.asarray(end), np.array([0, -1.0, 0]), 0.0048, 0.0100))
    save(s, "tide-braid", acc)

    s = Style(); up = np.array([0, 0.93, -0.36]); up /= np.linalg.norm(up); gathered(s, up, off=0.011, lift=0.009, seed=51)  # swept up into branches of coral
    c0 = scalp(np.pi, np.arcsin(up[1]), 0.012); knot(s, c0 + up * 0.012, 0.056, up, seed=53, squash=0.55); tips = []

    def branch(p, v, ln, r, depth, key):
        g = np.random.default_rng(key); k = np.linspace(0, 1, 16); side = np.cross(v, [0.1, 0.2, 1.0]); side /= np.linalg.norm(side); q = p + np.outer(k * ln, v) + np.outer(np.sin(k * np.pi) * ln * 0.10 * g.choice([-1, 1]), side)
        s.add(strands(tube(q, r * (1 - 0.34 * k) * np.where(k > 0.93, 0.72, 1), 9), r), 0.05); tips.append((q[-1], r)) if depth == 0 else None
        if depth:
            for i, (at, turn) in enumerate(((0.50, 0.75), (0.74, -0.70), (0.99, 0.30 if key % 2 else -0.30))):
                w = v * np.cos(turn) + side * np.sin(turn) + [0, 0.16, 0]; branch(q[int(at * 15)], w / np.linalg.norm(w), ln * 0.54, r * 0.74, depth - 1, key * 7 + i)
    for i, (x, y, z, ln) in enumerate(((-0.86, 0.62, 0.02, 0.080), (-0.40, 0.95, 0.06, 0.098), (0.06, 1.0, -0.16, 0.104), (0.46, 0.93, 0.05, 0.096), (0.88, 0.58, 0.0, 0.080))):
        v = np.array([x, y, z]); v /= np.linalg.norm(v); branch(c0 + up * 0.016 + v * [0.030, 0.004, 0.02], v, ln * 0.86, 0.0185, 1, 60 + i)
    wisps(s, 35, 0.10); save(s, "coral-updo", [beads([t[0] for t in tips], [t[1] * 0.80 for t in tips]), tie(c0 - up * 0.004, up, 0.0075, 0.050)])

    s = Style()  # a blunt bell on top, long trailing strands underneath
    loose(s, 0.115, seed=241, lvar=0.0, az=(70, 181), leave=(0.02, -0.30), end_in=-0.006, spread=0.20, lift=0.026, clump=0.0008, layers=2)
    for sd in (1, -1):
        s.add(comb(sd, 0.60, n=20, layer=2, off=0.001, lift=0.0, seed=251 + sd, az=(118, 181), q0=0.2, spread=0.30, clump=0.0052, lvar=0.24, wave=0.006, wl=0.20))
        for j in range(3): s.add(comb(sd, (0.50, 0.42, 0.46)[j], n=9, layer=2, off=0.001, lift=0.0, seed=255 + sd + 4 * j, q0=0.10 + 0.14 * j, q1=0.22 + 0.14 * j, az=(84 + 7 * j, 92 + 7 * j), leave=(-0.10, -0.16), back=False, forward=0.026, fan=(0.076 + 0.032 * j, 0.094 + 0.032 * j), wave=0.008, wl=0.17, lvar=0.10, clump=0.001))
    for sd in (1, -1):  # the bell closes in front of the ears, cut straight at the jaw
        for j in range(3): s.add(comb(sd, 0.105 - 0.003 * j, n=44, seed=271 + sd + 4 * j, layer=j, q0=0.0, q1=0.46, az=(62, 108), leave=(0.0, -0.10), back=False, forward=0.012, fan=(0.076, 0.116), clump=0.0008, lift=0.018, lvar=0.0))
    fringe(s, seed=37, y_end=1.660, sweep=0.0, span=56); save(s, "jellyfish-cut")
