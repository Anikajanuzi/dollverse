"""Sculpts the storybook-princess head with one smooth warp.

Each landmark is a spot on the neutral head (picked by its front-view x, y) and where that
spot should go. A thin-plate spline carries everything in between, so the whole face
stays one fair surface. Decimetres, left side; off-centre landmarks are mirrored.
"""
import numpy as np

EYE_AT = np.array([0.312, 6.596, 1.066])  # doll eyeball centre
EYE_RAD = 0.205

# (x, y) on the neutral head -> (dx, dy, dz)
LANDMARKS = [
    # chin and jaw
    (0.00, 5.735, 0.00, -0.095, 0.01), (0.00, 5.840, 0.00, -0.095, 0.050), (0.17, 5.850, -0.030, -0.058, 0.005),
    (0.33, 5.930, -0.050, -0.035, 0.03), (0.45, 6.060, -0.045, -0.025, 0.03),
    # mouth: wide, gently upturned, soft full lips
    (0.00, 6.008, 0.00, -0.060, 0.010), (0.00, 6.045, 0.00, -0.040, 0.004), (0.00, 6.152, 0.00, -0.062, 0.022),
    (0.00, 6.235, 0.00, -0.046, 0.016), (0.09, 6.220, 0.012, -0.044, 0.014), (0.08, 6.052, 0.010, -0.034, 0.002),
    (0.172, 6.105, 0.038, -0.006, -0.022), (0.26, 6.12, 0.02, 0.0, 0.015),
    # nose: slim, straight, small rounded tip
    (0.00, 6.291, 0.00, -0.030, 0.005), (0.00, 6.420, 0.00, -0.055, 0.020), (0.00, 6.522, 0.00, -0.065, 0.030),
    (0.00, 6.635, 0.00, -0.070, 0.055), (0.00, 6.758, 0.00, -0.080, 0.045), (0.163, 6.370, -0.046, -0.040, 0.015),
    (0.075, 6.400, -0.014, -0.050, 0.015), (0.085, 6.560, -0.014, -0.060, 0.045), (0.090, 6.700, -0.012, -0.070, 0.050),
    # brow and forehead
    (0.00, 6.919, 0.00, -0.040, 0.030), (0.20, 6.950, 0.01, -0.015, 0.030), (0.36, 6.960, 0.01, 0.0, 0.035),
    (0.50, 6.900, 0.01, 0.0, 0.040), (0.00, 7.100, 0.0, 0.0, 0.020), (0.30, 7.150, 0.0, 0.01, 0.020), (0.00, 7.350, 0.0, 0.03, 0.0),
    (0.00, 7.600, 0.0, 0.05, 0.0), (0.35, 7.450, 0.0, 0.04, 0.0),
    # cheeks: smooth apple, no hollow
    (0.40, 6.480, 0.00, -0.055, 0.045), (0.30, 6.400, 0.00, -0.045, 0.040), (0.50, 6.560, 0.00, -0.02, 0.040),
    (0.42, 6.250, -0.02, -0.02, 0.050), (0.56, 6.300, -0.035, 0.0, 0.03), (0.62, 6.600, -0.03, 0.0, 0.03), (0.30, 6.230, 0.01, -0.02, 0.030), (0.21, 6.480, -0.01, -0.06, 0.03),
]
# eyelid contour, exact neutral point -> exact doll point
LIDS = [
    ((0.165, 6.712, 1.222), (0.160, 6.560, 1.208)), ((0.211, 6.751, 1.238), (0.208, 6.628, 1.247)), ((0.284, 6.770, 1.253), (0.300, 6.672, 1.270)),
    ((0.351, 6.763, 1.237), (0.392, 6.668, 1.252)), ((0.401, 6.733, 1.199), (0.472, 6.618, 1.178)),
    ((0.211, 6.692, 1.232), (0.215, 6.531, 1.243)), ((0.284, 6.685, 1.245), (0.306, 6.515, 1.257)), ((0.352, 6.691, 1.232), (0.395, 6.536, 1.238)),
    ((0.284, 6.850, 1.262), (0.308, 6.805, 1.296)), ((0.370, 6.830, 1.235), (0.420, 6.790, 1.262)),
    ((0.284, 6.610, 1.233), (0.300, 6.432, 1.262)), ((0.400, 6.625, 1.195), (0.412, 6.455, 1.232)), ((0.200, 6.625, 1.225), (0.202, 6.455, 1.250)),
    # ears lie closer to the head
    ((0.800, 6.560, 0.300), (0.725, 6.545, 0.230)), ((0.720, 6.400, 0.420), (0.680, 6.395, 0.380)),
]


class Sculpt:
    def __init__(self, surface, fixed):
        """surface: neutral head skin points. fixed: points that must not move."""
        a, b = [], []
        for x, y, dx, dy, dz in LANDMARKS:
            near = surface[surface[:, 2] > 0.3]
            d = np.hypot(near[:, 0] - x, near[:, 1] - y)
            k = np.argsort(d)[:12]
            k = k[near[k, 2] > near[k, 2].max() - 0.12]
            w = 1 / (d[k] + 0.004) ** 2
            p = np.array([x, y, (near[k, 2] * w).sum() / w.sum()])
            for s in ((1, -1) if x else (1,)):
                a.append(p * [s, 1, 1])
                b.append((p + [dx, dy, dz]) * [s, 1, 1])
        for p, q in LIDS:
            for s in (1, -1):
                a.append(np.array(p) * [s, 1, 1])
                b.append(np.array(q) * [s, 1, 1])
        a = np.array(a + list(fixed))
        b = np.array(b + list(fixed))
        n = len(a)
        K = np.linalg.norm(a[:, None] - a[None], axis=2)
        P = np.c_[np.ones(n), a]
        M = np.block([[-K + 0.0008 * np.eye(n), P], [P.T, np.zeros((4, 4))]])
        self.a, self.c = a, np.linalg.solve(M, np.r_[b - a, np.zeros((4, 3))])
        self.lo = min(p[1] for p in fixed)

    def __call__(self, p):
        p = np.asarray(p, float)
        n = len(self.a)
        t = np.clip((p[:, 1] - 5.35) / 0.35, 0, 1)
        w = t * t * (3 - 2 * t)
        q = p.copy()
        on = w > 0
        K = np.linalg.norm(p[on][:, None] - self.a[None], axis=2)
        q[on] += (-K @ self.c[:n] + np.c_[np.ones(on.sum()), p[on]] @ self.c[n:]) * w[on, None]
        for s in (1, -1):  # lids rest on the eyeball, never inside it
            c = EYE_AT * [s, 1, 1]
            d = q - c
            r = np.linalg.norm(d, axis=1)
            low = EYE_RAD * 1.035
            f = (d[:, 2] > 0.02) & (r < low) & (r > 1e-6)
            q[f] = c + d[f] * (low / r[f])[:, None]
        return q
