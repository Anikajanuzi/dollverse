"""Cut-outs that Monster Academy uses again and again, for its rooms, toys and clothes."""
import numpy as np


def clip_ears(o):
    """Triangles of a counter-clockwise outline of any shape."""
    turn = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    left, out = list(range(len(o))), []
    while len(left) > 3:
        best = None
        for i in range(len(left)):
            a, b, c = left[i - 1], left[i], left[(i + 1) % len(left)]
            if turn(o[a], o[b], o[c]) <= 1e-14:
                continue
            q = o[[k for k in left if k not in (a, b, c)]]
            if any(turn(o[a], o[b], p) >= 0 and turn(o[b], o[c], p) >= 0 and turn(o[c], o[a], p) >= 0 for p in q):
                continue
            best = i; break
        if best is None:  # a sliver: any corner will do
            best = int(np.argmin([abs(turn(o[left[i - 1]], o[left[i]], o[left[(i + 1) % len(left)]])) for i in range(len(left))]))
        out.append((left[best - 1], left[best], left[(best + 1) % len(left)])); left.pop(best)
    return np.array(out + [tuple(left)])


def cut(o, depth):
    """Like slab, for outlines of any shape."""
    o = np.asarray(o, float)[:, :2]; n = len(o)
    if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) < 0:
        o = o[::-1]
    t = clip_ears(o)
    k = np.arange(n); q = (k + 1) % n; f, r = np.c_[o, np.full(n, depth / 2)], np.c_[o, np.full(n, -depth / 2)]
    return np.r_[f, r, f, r], np.r_[t, t[:, ::-1] + n, np.stack([k + 2 * n, k + 3 * n, q + 3 * n], 1), np.stack([k + 2 * n, q + 3 * n, q + 2 * n], 1)]


def bat2d(r):
    h = np.array([[0, .20], [.05, .21], [.11, .36], [.16, .17], [.26, .11], [.40, .20], [.52, .38], [.76, .40], [1, .26], [.93, .08], [.87, -.10], [.74, .00], [.62, -.18], [.47, -.05], [.32, -.24], [.17, -.10], [.07, -.24]])
    return np.r_[h, (h[1:] * [-1, 1])[::-1]] * r


def coffin2d(w, h):
    """Head up, feet down, standing on y = 0."""
    return np.array([[-w * .27, 0], [w * .27, 0], [w * .5, h * .70], [w * .30, h], [-w * .30, h], [-w * .5, h * .70]])


def ghost2d(r, n=9):
    a = np.linspace(0, np.pi, 18); top = np.c_[np.cos(a) * r, np.sin(a) * r]; x = np.linspace(-r, r, n * 4); return np.r_[top, np.c_[x, -1.05 * r - .16 * r * np.cos(x / r * np.pi * 2.5)]]


def moon2d(r, bite=.72):
    a = np.linspace(-2.25, 2.25, 26); o = np.c_[-np.cos(a), np.sin(a)] * r; b = np.linspace(2.25, -2.25, 26); c = r * .32; i = np.c_[c - np.cos(b) * r * bite * 1.0, np.sin(b) * r * (np.sin(2.25) / np.sin(2.25)) * .86]; return np.r_[o, i[2:-2]]
