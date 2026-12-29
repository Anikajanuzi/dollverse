"""Shapes Ocean Kingdom uses again and again: conch spires, clams, corals, starfish, seahorses.
Outlines (…2d) serve rooms, toys and clothes alike; the rest needs the room toolkit."""
import numpy as np

from shapes import grid_tris


# ---------------------------------------------------------------- outlines
def fluke2d(r):
    """A mermaid's tail fin, root at the origin, spreading upwards."""
    h = np.array([[.07, 0], [.12, .16], [.30, .36], [.58, .52], [.95, .60], [.86, .74], [.62, .86], [.40, .84], [.18, .70], [0, .50]])
    return np.r_[h, (h[:-1] * [-1, 1])[::-1]] * r


def scallop2d(r, ribs=7):
    a = np.linspace(-1.25, 1.25, ribs * 6 + 1); q = r * (1 + .06 * np.abs(np.cos((a / 2.5 + .5) * np.pi * ribs + np.pi / 2)))
    return np.r_[[[.16 * r, -.12 * r], [.20 * r, .06 * r]], np.stack([np.sin(a) * q, np.cos(a) * q + .06 * r], 1)[::-1], [[-.20 * r, .06 * r], [-.16 * r, -.12 * r]]]


def starfish2d(r, n=5, waist=.42):
    a = np.linspace(0, 2 * np.pi, n * 10, endpoint=False); k = np.abs(np.cos(a * n / 2)); q = r * (waist + (1 - waist) * k ** 2.2)
    return np.stack([np.sin(a) * q, np.cos(a) * q], 1)


def wave2d(r):
    """One wave about to break: a tall back, a curling crest and a foot that runs out in front."""
    a, b = np.radians(np.linspace(205, 12, 26)), np.radians(np.linspace(18, 262, 28)); k = np.linspace(1, .66, 28)
    return np.r_[[[-1.25, -.74]], np.c_[np.cos(a), np.sin(a)], np.c_[.30 + np.cos(b) * .64, -.06 + np.sin(b) * .64], [[.62, -.66], [1.25, -.74]]] * r


def seahorse2d(r):
    p = np.array([[.02, 1.0], [.16, .98], [.26, .88], [.30, .78], [.52, .70], [.54, .62], [.30, .62], [.20, .54], [.22, .40], [.32, .22], [.34, .02], [.24, -.18], [.10, -.36], [.04, -.54], [.10, -.70], [.24, -.72], [.28, -.60], [.20, -.54], [.17, -.60], [.13, -.60], [.13, -.52], [.22, -.44], [.36, -.50], [.40, -.70], [.28, -.86], [.06, -.88], [-.10, -.74], [-.12, -.50], [-.08, -.28], [-.12, -.08], [-.30, .06], [-.36, .20], [-.18, .22], [-.10, .34], [-.08, .52], [-.16, .66], [-.14, .84], [-.08, .92], [-.10, 1.06]])
    return p * r


def fish2d(r):
    a = np.linspace(.42, 2 * np.pi - .42, 26); b = np.stack([np.cos(a) * .62 - .12, np.sin(a) * .40], 1) * [-1, 1]
    return np.r_[b[::-1], [[-.0 - .72 - .30, -.42], [-.88, 0], [-1.02, .42]]][:, :2] * r


def drop2d(r, n=28):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); return np.stack([np.sin(a) * r * .62 * np.sin(a / 2) ** .8, -np.cos(a) * -r], 1) * [1, 1]


# ---------------------------------------------------------------- solids (points, triangles)
def spire(R, H, turns=5.0, n=56, m=80, deep=.20, power=.9, r1=.0, twist=1):
    """A conch standing on its mouth: whorls wind up to a point. Returns the mesh and how deep each vertex lies in a groove."""
    a, t = np.meshgrid(np.linspace(0, 2 * np.pi, n, endpoint=False), np.linspace(0, 1, m), indexing="ij"); f = (t * turns + twist * a / (2 * np.pi)) % 1
    k = np.sin(f * np.pi) ** .55; r = (R - r1) * (1 - t) ** power + r1; r = r * (1 - deep + deep * k)
    return (np.stack([np.sin(a) * r, t * H, np.cos(a) * r], -1).reshape(-1, 3), grid_tris(n, m, True)), k.ravel(), t.ravel()


def nautilus(r, w=.42, turns=2.4, n=150, sides=16):
    """A coiled shell standing upright, mouth to the front at the right."""
    u = np.linspace(0, 1, n); a = u * turns * 2 * np.pi; q = r * np.exp((u - 1) * 2.3); c = np.stack([np.cos(a) * q * .62, np.sin(a) * q * .62, 0 * a], 1); th = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    P = c[:, None] + np.stack([np.cos(a)[:, None] * np.cos(th) * q[:, None] * .44, np.sin(a)[:, None] * np.cos(th) * q[:, None] * .44, np.sin(th)[None] * q[:, None] * w], -1)
    return (P.reshape(-1, 3), grid_tris(n, sides + 1) if False else np.concatenate([[[i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides], [i * sides + j, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j]] for i in range(n - 1) for j in range(sides)])), np.repeat(u, sides)


def valve(R, waves=5, dish=.30, lip=.16, n=160, m=22, spread=1.45):
    """Half a giant clam lying open side up: hinge at the back (z < 0), a deep wavy lip in front."""
    a, t = np.meshgrid(np.linspace(-spread, spread, n), np.linspace(0, 1, m), indexing="ij"); w = np.cos(a / spread * np.pi * waves)
    r = R * t * (1 + .06 * w * t ** 2) * (1 - .12 * np.abs(a / spread) ** 4); y = dish * R * t ** 2.4 + lip * R * w * t ** 3
    return (np.stack([np.sin(a) * r * 1.18, y, np.cos(a) * r * 1.0 - .42 * R], -1).reshape(-1, 3), grid_tris(n, m)), t.ravel(), w.ravel()


def starfish(r, h=.22, n=5):
    """A plump starfish lying in the xy plane."""
    rings = 7; o = starfish2d(1.0, n); P = [[0, 0, h * r]]; m = len(o)
    for j in range(1, rings + 1):
        k = j / rings; P += [[x * r * k, y * r * k, h * r * (1 - k ** 2) ** .5] for x, y in o]
    P += [[x * r * k, y * r * k, -h * .3 * r * (1 - k)] for k in (.5,) for x, y in o] + [[0, 0, -h * .3 * r]]; T = [[0, 1 + i, 1 + (i + 1) % m] for i in range(m)]
    for j in range(rings):
        a, b = 1 + j * m, 1 + (j + 1) * m; T += [t for i in range(m) for t in ([a + i, b + i, b + (i + 1) % m], [a + i, b + (i + 1) % m, a + (i + 1) % m])]
    e = 1 + rings * m; T += [[e + i, len(P) - 1, e + (i + 1) % m] for i in range(m)]
    return np.array(P, float), np.array(T)[:, ::-1] if False else np.array(T)
