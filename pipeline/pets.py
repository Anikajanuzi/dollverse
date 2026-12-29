"""The companions. Each is its own file, assets/pets/<id>.glb, so only the chosen one is ever downloaded.
  python3 pipeline/pets.py [ids...]
They sit on y = 0, look along +z and are made of parts that move: base, head, tail, earL/R, eyeL/R, wingL/R.
Coats are painted with ZONES instead of colours (how much of zone 0, 1 and 2 each point takes), so the
player can dye them; noses, eyes and claws keep the colours given here.
`anchors(neck=(x, y, z, radius, tilt), top=(x, y, z, size))` says where collars and crowns go."""
import json
import os
import struct
import sys

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree

import props
from props import THINGS, limb, part, put, ringy, soft, solid
from sets import heart2d, lathe, star2d
from shapes import grid_tris, merge, normals, smooth, sphere, tube

GOLD, NOSE, DARK = "#e8b64c", "#2a1a1c", "#1c1218"
A = np.array
PETS, ANCHORS = {}, {}


def tb(c, r, sides=9, closed=False, **k):
    """A tube with its ends closed: an open one would let the melting step hollow it out."""
    p, t = tube(A(c, float), r, sides, closed, **k)[:2]
    if closed:
        return p, t
    n, i = len(p), np.arange(sides); j = (i + 1) % sides; a, b = p[:sides], p[-sides:]; e = np.r_[np.stack([0 * i + n, i, j], 1), np.stack([0 * i + n + 1, n - sides + j, n - sides + i], 1)]
    q = np.r_[p, [a.mean(0)], [b.mean(0)]]; d = p[-sides:].mean(0) - p[:sides].mean(0) if len(c) < 3 else A(c[1], float) - A(c[0], float)
    f = np.cross(q[e[0, 1]] - q[n], q[e[0, 2]] - q[n]); m = q[e[sides, 1]] - q[n + 1]; 
    if f @ d > 0:
        e[:sides] = e[:sides, ::-1]
    d2 = A(c[-1], float) - A(c[-2], float); f = np.cross(m, q[e[sides, 2]] - q[n + 1])
    if f @ d2 < 0:
        e[sides:] = e[sides:, ::-1]
    return q, np.r_[t, e]


def pet(id):
    def keep(f):
        PETS[id] = f
        return f
    return keep


def anchors(neck, top):
    ANCHORS.update(neck=[float(v) for v in neck], top=[float(v) for v in top])


# ---------------------------------------------------------------- coats
def coat(p, *marks, zone=0):
    """Zone weights: `zone` everywhere, with soft-edged patches (centre, radii, zone)."""
    w = np.zeros((len(p), 3)); w[:, zone] = 1
    for o, r, z in marks:
        k = smooth(1.14, .86, np.linalg.norm((p - A(o)) / np.broadcast_to(r, 3), axis=1))[:, None]; e = np.zeros(3); e[z] = 1; w = w * (1 - k) + e * k
    return w


def both(o, r, z):
    return [((s * o[0], o[1], o[2]), r, z) for s in (1, -1)]


def skin(blobs, *marks, voxel=.0062, rounds=4, zone=0, cls="fur", fluff=None):
    """Melts blobs into one body and paints it. fluff: arguments for locks()."""
    m = soft(blobs, voxel, rounds); w = coat(m[0], *marks, zone=zone); put(m, w, cls)
    if fluff:
        locks(m, w, cls=cls, **fluff)
    return m


def locks(m, w, n=420, L=.030, r=.0085, flow=(0, -1, -.15), lift=.42, seed=1, keep=None, cls="fur", curl=.0, jitter=.28):
    """Overlapping locks of fur, combed along `flow`. keep(p) picks where they grow."""
    p, t = m; g = np.random.default_rng(seed); N = normals(p, t); a = p[t]; area = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1)
    k = g.choice(len(t), n * 9, p=area / area.sum()); u = np.sqrt(g.random((len(k), 1))); v = g.random((len(k), 1)); q = a[k, 0] * (1 - u) + a[k, 1] * u * (1 - v) + a[k, 2] * u * v
    if keep is not None:
        f = keep(q); q, k = q[f], k[f]
    if not len(q):
        return
    gap = np.sqrt(area.sum() / 2 / n) * .72; T = cKDTree(q); alive = np.ones(len(q), bool); chosen = []
    for i in range(len(q)):
        if alive[i]:
            chosen.append(i); alive[T.query_ball_point(q[i], gap)] = False
            if len(chosen) >= n:
                break
    vt = cKDTree(p); P, F, C, o = [], [], [], 0
    fl = flow if callable(flow) else (lambda x: np.tile(A(flow, float), (len(x), 1)))
    qs = q[chosen]; fd = fl(qs); ix = vt.query(qs)[1]
    for i, c in enumerate(qs):
        nn = N[ix[i]]; d = fd[i] + g.normal(0, jitter, 3); d -= nn * (d @ nn); d /= max(np.linalg.norm(d), 1e-6); l = L * g.uniform(.72, 1.2); s = np.linspace(0, 1, 5)[:, None]
        side = np.cross(nn, d); path = c - nn * .16 * l + d * l * s + nn * l * (lift * np.sin(s * 2.3)) + side * curl * l * np.sin(s * 5 + g.random() * 6)
        x = tube(path, r * g.uniform(.8, 1.2) * A([.75, 1.05, .95, .62, .05]), 6, flat=.42, up=np.tile(nn, (5, 1)))
        P.append(x[0]); F.append(x[1] + o); o += len(x[0]); C.append(w[ix[i]] * np.repeat(A([.70, .80, .91, .99, 1.0]), 6)[:, None][:len(x[0])] * g.uniform(.90, 1.0))
    put((np.concatenate(P), np.concatenate(F)), np.concatenate(C), cls)


def strand(P, r, zone=1, n=22, sides=8, flat=.5, cls="fur", k=1.0):
    """One smooth lock of mane or tail through the points P; r is (root, middle, tip)."""
    s = np.linspace(0, 1, n); c = CubicSpline(np.linspace(0, 1, len(P)), A(P, float))(s); rr = np.interp(s, [0, .4, 1], r); q = tb(c, rr, sides, flat=flat); w = np.zeros((len(q[0]), 3)); w[:, zone] = k * np.r_[np.repeat(.80 + .20 * s, sides), .8, 1]
    put(q, w, cls)


def plume(P, wid, zone=1, tipzone=None, n=16, cls="silk", up=(0, 0, 1), ribs=True, notch=0.0):
    """A feather: a gently cupped blade along the points P."""
    s = np.linspace(0, 1, n); c = CubicSpline(np.linspace(0, 1, len(P)), A(P, float))(s) if len(P) > 2 else A(P[0]) * (1 - s)[:, None] + A(P[1]) * s[:, None]
    t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); u = np.tile(A(up, float), (n, 1)); b = np.cross(t, u); b /= np.maximum(np.linalg.norm(b, axis=1, keepdims=True), 1e-6); u = np.cross(b, t)
    prof = wid * np.sin(np.pi * np.clip(s * .93 + .07, 0, 1) ** .62) ** .75; v = np.linspace(-1, 1, 7)
    p = c[:, None] + b[:, None] * (v[None, :, None] * prof[:, None, None]) + u[:, None] * ((-.16 * v ** 2)[None, :, None] * prof[:, None, None]); g = grid_tris(n, 7)
    w = np.zeros((n, 7, 3)); e = smooth(.52, .82, s)[:, None] if tipzone is not None else np.zeros((n, 1)); shade = .86 + .14 * np.abs(v)[None]
    w[..., zone] = (1 - e) * shade
    if tipzone is not None:
        w[..., tipzone] += e * shade
    p = p.reshape(-1, 3); w = w.reshape(-1, 3); th = np.repeat(u, 7, 0) * .0010; put((np.r_[p + th, p - th], np.r_[g, g[:, ::-1] + len(p)]), np.r_[w, w], cls)
    if ribs:
        q = tb(c + u * .0012, np.linspace(.0016, .0004, n), 5); w = np.zeros((len(q[0]), 3)); w[:, zone] = .72; put(q, w, cls)


def zoned(m, zone, cls="sleek", k=1.0):
    w = np.zeros((len(m[0]), 3)); w[:, zone] = k; put(m, w, cls)


# ---------------------------------------------------------------- faces
def eyes(T, x, y, z, r, iris, turn=.0, lash=False, wide=1.0):
    """Big, wet, storybook eyes with a dark rim, a lit lower iris and two sparkles."""
    for s, nm in ((1, "eyeL"), (-1, "eyeR")):
        part(T, nm, (s * x, y, z)); c = A([s * x, y, z]); ax = A([s * np.sin(turn), 0, np.cos(turn)]); sd = A([s * np.cos(turn), 0, -np.sin(turn)])
        def ball(o, rad, col, sc=(1, 1.12, .7), cls="shiny", n=18):
            p, t = sphere((0, 0, 0), rad, n, 12, (sc[0] * wide, sc[1], sc[2])); R = np.stack([sd * s, A([0, 1, 0]), ax], 1); put((p @ R.T + c + sd * s * o[0] * r + A([0, 1, 0]) * o[1] * r + ax * o[2] * r, t), col, cls)
        ball((0, 0, 0), r, DARK); ball((0, -.06, .16), r * .86, iris, (1, 1.10, .70)); lite = "#%02x%02x%02x" % tuple(int(v + (255 - v) * .45) for v in bytes.fromhex(iris[1:])); ball((0, -.26, .34), r * .62, lite, (1, .80, .60)); ball((0, .02, .44), r * .52, "#0c080c", (1, 1.12, .66))
        ball((-.30, .40, .74), r * .24, "#ffffff", (1, 1.1, .5), "glow", 10); ball((.30, -.36, .70), r * .11, "#ffffff", (1, 1, .5), "glow", 8)
        if lash:
            for k in range(3):
                a = .55 + .42 * k; d = sd * np.cos(a) + A([0, 1, 0]) * np.sin(a) * 1.1; b = c + d * r * .98 + ax * r * .1; put(tb([b, b + d * r * .34 + ax * r * .14, b + d * r * .50 + A([0, r * .22, 0]) + ax * r * .1], A([.09, .07, .02]) * r, 5), DARK)


def nose(at, r, col=NOSE, sc=(1.3, .88, .8)):
    put(sphere(at, r, 16, 10, sc), col); put(sphere(A(at) + [-.3 * r, .45 * r, .58 * r], r * .2, 8, 6), "#ffffff", "glow")


def smile(h, y, z, w=.0105, col="#8a4a4a", r=.0017, open_=False, drop=.0065):
    for s in (1, -1):
        a = np.linspace(0, np.pi, 9); put(tb(np.stack([s * w - w * np.cos(a), y - drop * np.sin(a), z - .004 * np.sin(a) - .10 * np.abs(s * w - w * np.cos(a))], 1) + h, r, 6), col)
    if open_:
        o = np.linspace(0, 2 * np.pi, 20)[:-1]; put(solid(np.c_[w * .82 * np.sin(o), w * 1.15 * np.cos(o)], .0035), "#ff7f9c", at=h + [0, y - drop - w * .95, z - .004])


def whiskers(h, x, y, z, L=.075, col="#ffffff"):
    for s in (1, -1):
        for d in (0, -.010):
            put(tb([h + [s * x, y + d, z], h + [s * (x + L * .5), y + .004 + d * 1.7, z - .010], h + [s * (x + L), y - .004 + d * 2.5, z - .030]], A([.0012, .0010, .0003]), 5), col)


def blush(h, x, y, z, r=.011, col="#ff9db4"):
    for s in (1, -1):
        put(sphere(h + [s * x, y, z], r, 12, 8, (1.25, .75, .34)), col, "blush")


def cone_ear(h, root, tip, r, zone=None, inner=None, flat=.55, T=None, nm=None, cls="fur", fuzzy=False):
    """A pointed ear with a soft pink inside. Returns its blob when it melts into the head, or makes a part."""
    k = np.linspace(0, 1, 10); c = A(h) + A(root) * (1 - k)[:, None] + A(tip) * k[:, None]; q = tb(c, r * (1 - k) ** .72 + .004, 16, flat=flat)
    if nm:
        part(T, nm, tuple(c[0])); m = soft([q, sphere(c[0], r * .8, 12, 8, (1, .8, flat))], .0055, 3); put(m, coat(m[0], zone=zone or 0), cls)
    if inner:
        d = c[-1] - c[0]; l = np.linalg.norm(d); a = -np.arctan2(d[0], d[1]); o = A([[-.52 * r, .10 * l], [.52 * r, .10 * l], [.42 * r, .38 * l], [.02 * r, .82 * l], [-.42 * r, .38 * l]]); o = o @ A([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]); put(solid(o, r * .10), inner, "blush", at=c[0] + [0, 0, r * flat * .84])
    return q


def paws(xz, r, col=None, zone=0, sc=(1, .72, 1.3)):
    return [sphere((s * x, r * .70, z), r, 14, 10, sc) for s in (1, -1) for x, z in xz]


def toes(x, z, r, y=.010, col="#00000000", n=2):
    for s in (1, -1):
        for k in (np.arange(n) - (n - 1) / 2):
            put(tb([[s * x + k * r * .62, y + r * .55, z + r * .92], [s * x + k * r * .62, y, z + r * 1.10]], .0010, 5), "#a88a88")


def sitting(w=1., h=1., leg=1., hip=1., chest=1.):
    """The melted body of a small animal sitting up; its neck is at (0, .195 h, .02)."""
    b = [sphere((0, .105 * h, -.018), .086 * w, 20, 14, (1, 1.08 * h, 1.04)), sphere((0, .160 * h, .012), .064 * w * chest, 18, 12), sphere((0, .148 * h, .046), .046 * w * chest, 16, 10)]
    for s in (1, -1):
        b += [sphere((s * .061 * w, .057, -.014), .057 * hip, 16, 12, (.8, 1, 1.15)), limb((s * .033 * w, .135 * h, .042), (s * .032 * w, .022, .074), .028 * leg, .021 * leg), sphere((s * .033 * w, .017, .086), .025 * leg, 14, 10, (1, .75, 1.3)), sphere((s * .073 * w, .016, .050), .026 * leg, 14, 10, (1, .75, 1.4))]
    return b


def standing(y, zf, zb, rc, rh, leg=.018, foot=.021, x=.036, belly=.92, hock=.018):
    """The melted body of an animal on four legs."""
    s = np.linspace(0, 1, 16); c = np.stack([0 * s, y + .010 * np.sin(s * np.pi), zb + (zf - zb) * s], 1); r = (rh + (rc - rh) * s) * (1 - (1 - belly) * np.sin(s * np.pi)); b = [tb(c, r, 20), sphere(c[0], rh, 18, 12, (1, 1, .9)), sphere(c[-1], rc, 18, 12, (1, 1.02, .9))]
    for k in (1, -1):
        b += [limb((k * x, y - rc * .2, zf - .004), (k * x, foot * .9, zf + .004), leg * 1.25, leg * .88), sphere((k * x, foot * .72, zf + .014), foot, 14, 10, (1, .72, 1.3))]
        b += [sphere((k * x * .95, y - rh * .15, zb + .006), rh * .74, 14, 10, (.72, 1.08, 1.05)), limb((k * x, y - rh * .5, zb), (k * x, y * .42, zb - hock), leg * 1.35, leg * .95), limb((k * x, y * .42, zb - hock), (k * x, foot * .9, zb - hock * .3), leg * .95, leg * .85), sphere((k * x, foot * .72, zb + .008), foot, 14, 10, (1, .72, 1.3))]
    return b


# ---------------------------------------------------------------- cats
def cat_head(T, h, r, marks=(), iris="#6fbf8f", ear=(.10, .034), wide=1.12, short=False, eye=.0195, nosecol="#ff8fa8", inner="#ffb8cc", fluff=None, muz=1.0, ex=.040):
    b = [sphere(h, r, 24, 16, (wide, .93, .96))]
    for s in (1, -1):
        b += [sphere(h + [s * .045, -.030, .026], .046 * r / .083, 14, 10), sphere(h + [s * .016 * muz, -.032, .066 if not short else .058], .025 * muz, 12, 9, (1.1, .9, 1))]
        b.append(cone_ear(h, (s * .056 * r / .083, .046, -.006), (s * (.056 * r / .083 + .030), .046 + ear[0] * .78, -.004), ear[1], flat=.6))
    skin(b, *marks, voxel=.0058, fluff=fluff)
    for s in (1, -1):
        cone_ear(h, (s * .058 * r / .083, .050, -.002), (s * (.056 * r / .083 + .029), .046 + ear[0] * .74, -.002), ear[1] * .8, inner=inner, flat=.62)
    z = .0885 if not short else .080; nose(h + [0, -.016, z + .004], .0078, nosecol, (1.35, .8, .75)); smile(h, -.029, z + .0035, .0095, "#7a4650"); whiskers(h, .040, -.027, z - .008); blush(h, .058, -.024, .062)
    eyes(T, ex, h[1] + .006, h[2] + .0695 * (r / .083), eye, iris, .22, True)


@pet("persian-kitten")
def _():
    T = "pet"; part(T); m = skin([sphere((0, .088, -.02), .104, 22, 15, (1.10, .86, 1.12)), sphere((0, .145, .026), .078, 18, 12)] + [sphere((s * .040, .018, .092), .028, 14, 9, (1, .78, 1.3)) for s in (1, -1)] + [sphere((s * .092, .040, -.01), .050, 14, 10) for s in (1, -1)], ((0, .145, .10), (.07, .07, .06), 1), fluff=dict(n=520, L=.046, r=.0125, keep=lambda q: (q[:, 1] > .028) & ~((q[:, 2] > .07) & (q[:, 1] < .06)), lift=.34))
    toes(.040, .092, .028); part(T, "tail", (.05, .05, -.10)); s = np.linspace(0, 1, 16); c = np.stack([.06 + .13 * np.sin(s * 2.2), .05 + .10 * s ** 1.6, -.10 + .12 * s], 1); skin([tb(c, .030 + .016 * np.sin(s * np.pi), 14), sphere(c[0], .030, 12, 8), sphere(c[-1], .030, 12, 8)], (c[-1], .06, 1), fluff=dict(n=150, L=.050, r=.013, flow=(.6, .5, .5), lift=.4))
    part(T, "head", (0, .205, .030)); h = A([0, .262, .042]); cat_head(T, h, .086, [((0, h[1] - .034, h[2] + .08), (.045, .028, .04), 1), *both((.086, h[1] + .095, h[2]), .034, 1)], "#5fa8e8", (.075, .032), 1.18, True, .0215, fluff=dict(n=170, L=.038, r=.0105, flow=lambda q: np.c_[np.sign(q[:, 0]) * .9, -.8 + 0 * q[:, 0], -.3 + 0 * q[:, 0]], keep=lambda q: (np.abs(q[:, 0]) > .062) & (q[:, 1] < h[1] + .030) & (q[:, 2] < h[2] + .062), lift=.30), ex=.041)
    part(T, "head"); anchors((0, .196, .040, .066, .35), (0, h[1] + .076, h[2] + .004, .034))


@pet("black-cat")
def _():
    T = "pet"; part(T); skin(sitting(.86, 1.22, .86, .95, .92), ((0, .185, .075), (.022, .026, .05), 1)); toes(.028, .086, .022)
    part(T, "tail", (0, .035, -.085)); s = np.linspace(0, 1, 34); c = np.stack([.10 * np.sin(s * 5.2), .035 + .30 * s ** 1.1, -.085 - .080 * np.sin(s * 2.8)], 1); skin([tb(c, .0165 - .003 * s, 14), sphere(c[-1], .0145, 12, 8), sphere(c[0], .018, 12, 8)], voxel=.0055, rounds=3)
    part(T, "head", (0, .245, .020)); h = A([0, .305, .030]); cat_head(T, h, .078, [], "#f0c040", (.118, .036), 1.10, False, .0195, "#4a3038", "#8a5a78", muz=.9, ex=.037); part(T, "head"); put(solid(np.c_[star2d(.013)], .003), GOLD, "gold", at=h + [0, .046, .062]); anchors((0, .240, .022, .043, .12), (0, h[1] + .070, h[2], .030))


@pet("siamese-cat")
def _():
    T = "pet"; part(T); skin(standing(.150, .070, -.075, .052, .054, .0155, .020, .031, .88) + [limb((0, .165, .075), (0, .225, .100), .040, .032)], *[((s * .031, .015, z), (.034, .062, .05), 1) for s in (1, -1) for z in (.080, -.075)])
    part(T, "tail", (0, .180, -.115)); s = np.linspace(0, 1, 30); c = np.stack([.05 * np.sin(s * 4.5), .180 + .22 * np.sin(s * 1.75), -.115 - .10 * np.sin(s * 2.2) ** 1.0], 1); skin([tb(c, .0135 - .003 * s, 14), sphere(c[-1], .011, 12, 8), sphere(c[0], .016, 12, 8)], voxel=.0052, rounds=3, zone=1)
    part(T, "head", (0, .225, .100)); h = A([0, .275, .118]); cat_head(T, h, .070, [((0, h[1] - .014, h[2] + .075), (.040, .044, .05), 1), *both((.075, h[1] + .095, h[2]), (.05, .062, .05), 1)], "#4aa0f0", (.125, .038), 1.06, False, .0180, "#4a3036", "#d8a0a8", muz=.86, ex=.034); part(T, "head"); anchors((0, .212, .096, .038, .30), (0, h[1] + .062, h[2], .028))


# ---------------------------------------------------------------- dogs
def dog_head(T, h, r, muzzle=(.045, .034), marks=(), iris="#7a4a24", nosecol=NOSE, eye=.0175, ex=.036, ey=.010, wide=1.05, open_=True, extra=(), fluff=None, lash=False, nr=.0125):
    L, mr = muzzle; b = [sphere(h, r, 24, 16, (wide, .98, .97)), limb(h + [0, -.022, r * .60], h + [0, -.030, r * .60 + L], mr * 1.1, mr * .86), *[sphere(h + [s * .036 * r / .085, -.034, .034], .044 * r / .085, 14, 10) for s in (1, -1)], *extra]
    skin(b, *marks, voxel=.0058, fluff=fluff); z = r * .60 + L + mr * .80; nose(h + [0, -.030 + mr * .52, z - .002], nr); smile(h, -.034 - mr * .10, z - .0035, mr * .40, "#6a3a30", .0020, open_, mr * .22); eyes(T, ex, h[1] + ey, h[2] + r * .80, eye, iris, .20, lash); part(T, "head")


def flop(T, h, root, L, r, zone, out=.040, fluff=None, back=.0):
    """Soft hanging ears."""
    for s, nm in ((1, "earL"), (-1, "earR")):
        o = h + A(root) * [s, 1, 1]; part(T, nm, tuple(o)); k = np.linspace(0, 1, 14); c = np.stack([o[0] + s * out * np.sin(k * 2.0), o[1] - L * k ** 1.25 + .014 * np.sin(k * np.pi), o[2] + .018 * np.sin(k * 2) - back * k], 1)
        q = tb(c, r * (.42 + .58 * np.sin(np.clip(k * .84 + .08, 0, 1) * np.pi) ** .8), 14, flat=.40, up=np.tile([s * 1., .25, 0], (14, 1))); skin([q, sphere(c[0], r * .42, 12, 8), sphere(c[-1], r * .42, 12, 8, (.6, 1, 1.1))], zone=zone, rounds=3, fluff=fluff)


def pom(at, r, zone, seed=0, n=26):
    """A clipped puff of curls."""
    g = np.random.default_rng(seed); out = [sphere(at, r * .84, 16, 12)]
    for i in range(n):
        y = 1 - 2 * (i + .5) / n; q = np.sqrt(1 - y * y); a = i * 2.39996; out.append(sphere(A(at) + A([np.cos(a) * q, y, np.sin(a) * q]) * r * .80, r * g.uniform(.23, .32), 9, 7))
    m = soft(out, max(.0050, r * .075), 2); d = np.linalg.norm(m[0] - A(at), axis=1); w = coat(m[0], zone=zone) * np.interp(d, [r * .82, r * 1.02], [.72, 1])[:, None]; put(m, w, "fur")


@pet("poodle")
def _():
    T = "pet"; part(T); skin(sitting(.80, 1.12, .72, .90, .9) + [limb((0, .19, .02), (0, .265, .030), .036, .030)]); pom((0, .165, .012), .088, 1, 1, 46)
    for s in (1, -1):
        pom((s * .027, .050, .080), .031, 1, 2, 20); pom((s * .066, .050, -.012), .042, 1, 3, 22)
    part(T, "tail", (0, .06, -.095)); skin([limb((0, .06, -.09), (0, .165, -.150), .010, .008)], rounds=2); pom((0, .188, -.160), .036, 1, 5, 20)
    part(T, "head", (0, .265, .030)); h = A([0, .322, .040]); dog_head(T, h, .058, (.046, .022), iris="#5a3a8a", eye=.0150, ex=.026, ey=.010, wide=1, open_=False, lash=True, nr=.0105); pom(h + [0, .068, -.010], .060, 1, 6, 34)
    for s, nm in ((1, "earL"), (-1, "earR")):
        o = h + [s * .048, .020, -.004]; part(T, nm, tuple(o)); pom(o + [s * .020, -.030, 0], .034, 1, 7, 20); pom(o + [s * .026, -.076, .002], .032, 1, 8, 20)
    part(T, "head"); anchors((0, .254, .032, .040, .10), (0, h[1] + .122, h[2] - .010, .030))


@pet("chihuahua")
def _():
    T = "pet"; part(T); skin(standing(.110, .050, -.050, .044, .040, .0115, .0155, .026, .86) + [limb((0, .125, .055), (0, .180, .072), .032, .027)], ((0, .110, .100), (.032, .050, .03), 1), *[((s * .026, .010, z), (.024, .026, .04), 1) for s in (1, -1) for z in (.058, -.045)], voxel=.0052)
    part(T, "tail", (0, .125, -.085)); s = np.linspace(0, 1, 16); c = np.stack([.012 * s, .125 + .085 * np.sin(s * 1.9), -.085 - .050 * np.sin(s * 2.6)], 1); skin([tb(c, .0095 - .003 * s, 12), sphere(c[0], .011, 10, 7), sphere(c[-1], .0068, 10, 7)], voxel=.0045, rounds=2)
    part(T, "head", (0, .180, .072)); h = A([0, .238, .080]); dog_head(T, h, .068, (.026, .023), [((0, h[1] - .034, h[2] + .070), (.036, .024, .04), 1), ((0, h[1] + .040, h[2] + .060), (.010, .040, .04), 1)], "#6a3a1c", eye=.0205, ex=.036, ey=.000, wide=1.12, lash=True, nr=.0095)
    for s, nm in ((1, "earL"), (-1, "earR")):
        cone_ear(h, (s * .050, .034, -.010), (s * .108, .124, -.016), .043, T=T, nm=nm, inner="#ffb4b8", flat=.42)
    part(T, "head"); anchors((0, .172, .070, .033, .22), (0, h[1] + .066, h[2], .028))


@pet("golden-puppy")
def _():
    T = "pet"; part(T); skin(sitting(1.04, 1.02, 1.16, 1.06, 1.05), ((0, .135, .095), (.05, .075, .05), 1), *[((s * x, .008, z), (.036, .024, .044), 1) for s in (1, -1) for x, z in ((.034, .092), (.076, .056))], fluff=dict(n=300, L=.036, r=.0100, keep=lambda q: (q[:, 1] > .045) & (q[:, 1] < .205), lift=.26)); toes(.034, .088, .029); toes(.076, .052, .029)
    part(T, "tail", (0, .055, -.095)); s = np.linspace(0, 1, 16); c = np.stack([.10 * s ** 1.3, .055 + .07 * s, -.095 - .070 * np.sin(s * 2.0)], 1); skin([tb(c, .020 - .004 * s, 12), sphere(c[0], .020, 12, 8), sphere(c[-1], .016, 12, 8)], (c[-1], .05, 1), rounds=3, fluff=dict(n=70, L=.050, r=.0105, flow=(.7, -.2, -.6), lift=.3))
    part(T, "head", (0, .205, .030)); h = A([0, .276, .040]); dog_head(T, h, .083, (.036, .037), [((0, h[1] - .036, h[2] + .090), (.052, .042, .07), 1), ((0, h[1] + .040, h[2] + .070), (.012, .050, .05), 1)], "#7a4a20", eye=.0185, ex=.036, ey=.012); flop(T, h, (.066, .048, -.004), .108, .036, 2); part(T, "head"); anchors((0, .200, .032, .055, .20), (0, h[1] + .080, h[2], .034))


@pet("cocker-spaniel")
def _():
    T = "pet"; part(T); skin(sitting(.98, 1.06, 1.08, 1.02, 1.0), ((0, .140, .080), (.055, .075, .06), 1), *[((s * .032, .02, .086), (.036, .060, .044), 1) for s in (1, -1)], fluff=dict(n=300, L=.046, r=.0100, curl=.16, keep=lambda q: (q[:, 1] > .035) & (q[:, 1] < .20) & (q[:, 2] > -.10), lift=.24))
    part(T, "tail", (0, .060, -.095)); skin([limb((0, .06, -.09), (0, .110, -.128), .017, .013)], rounds=2, fluff=dict(n=34, L=.036, r=.009, flow=(0, .6, -.6)))
    part(T, "head", (0, .212, .026)); h = A([0, .284, .036]); dog_head(T, h, .078, (.044, .031), [((0, h[1] - .034, h[2] + .100), (.044, .038, .06), 1), ((0, h[1] + .040, h[2] + .066), (.014, .062, .05), 1)], "#6a3c1c", eye=.0190, ex=.034, ey=.010, open_=False, lash=True)
    flop(T, h, (.064, .026, -.004), .175, .043, 2, .052, fluff=dict(n=95, L=.058, r=.0115, curl=.22, flow=(0, -1, 0), lift=.22)); part(T, "head")
    locks((lambda m: m)(sphere(h + [0, .060, -.004], .036, 18, 12, (1.1, .6, 1.1))), coat(sphere((0, 0, 0), 1, 18, 12)[0], zone=2), n=46, L=.032, r=.009, flow=lambda q: np.c_[q[:, 0] * 20, -.5 + 0 * q[:, 0], q[:, 2] * 8], curl=.2, lift=.3); anchors((0, .206, .030, .050, .16), (0, h[1] + .076, h[2], .032))


@pet("dachshund")
def _():
    T = "pet"; part(T); skin(standing(.084, .120, -.125, .050, .046, .0165, .0205, .032, .95, .010) + [limb((0, .100, .130), (0, .165, .165), .040, .034)], ((0, .085, .180), (.036, .050, .036), 1), *[((s * .034, .010, z), (.030, .034, .05), 1) for s in (1, -1) for z in (.13, -.12)])
    part(T, "tail", (0, .095, -.170)); s = np.linspace(0, 1, 16); c = np.stack([0 * s, .095 + .075 * s ** 1.6, -.165 - .100 * s], 1); skin([tb(c, .014 - .009 * s, 12), sphere(c[0], .016, 10, 7)], voxel=.005, rounds=2)
    part(T, "head", (0, .165, .165)); h = A([0, .210, .180]); dog_head(T, h, .054, (.066, .0215), [((0, h[1] - .036, h[2] + .090), (.030, .022, .07), 1), *both((.021, h[1] + .036, h[2] + .046), (.009, .007, .02), 1)], "#5a3018", eye=.0145, ex=.0245, ey=.010, wide=1.0, nr=.0115, open_=False); flop(T, h, (.044, .026, -.012), .098, .031, 2, .030); part(T, "head"); anchors((0, .154, .158, .042, .55), (0, h[1] + .050, h[2] - .004, .034))


@pet("pomeranian")
def _():
    T = "pet"; part(T); skin(standing(.110, .040, -.045, .070, .064, .0135, .0175, .030, 1.0) + [sphere((0, .150, .040), .070, 18, 12)], ((0, .125, .110), (.055, .060, .05), 1), *[((s * .03, .01, z), (.024, .030, .04), 1) for s in (1, -1) for z in (.048, -.04)], fluff=dict(n=560, L=.052, r=.0120, lift=.62, flow=lambda q: np.c_[q[:, 0] * 4, -.5 + 0 * q[:, 0], -.5 - q[:, 2] * 2], keep=lambda q: q[:, 1] > .062))
    part(T, "tail", (0, .165, -.100)); s = np.linspace(0, 1, 14); c = np.stack([.02 * s, .165 + .085 * np.sin(s * 2.0), -.100 + .030 * np.sin(s * 3 - 1.2)], 1); skin([tb(c, .030 * np.sin(s * 2.6 + .4) ** .6 + .006, 12)], (c[-1], .06, 1), voxel=.007, fluff=dict(n=150, L=.052, r=.0110, flow=lambda q: np.c_[q[:, 0] * 12, .8 + 0 * q[:, 0], (q[:, 2] + .1) * 9], lift=.6))
    part(T, "head", (0, .200, .055)); h = A([0, .238, .070]); dog_head(T, h, .062, (.026, .021), [((0, h[1] - .030, h[2] + .070), (.034, .026, .04), 1)], "#4a2a18", eye=.0160, ex=.028, ey=.004, nr=.0095, fluff=dict(n=170, L=.040, r=.0100, flow=lambda q: np.c_[np.sign(q[:, 0]) * 1.0, .1 + (q[:, 1] - .24) * 8, -.4 + 0 * q[:, 0]], keep=lambda q: (np.hypot(q[:, 0], q[:, 1] - h[1]) > .044) & (q[:, 2] < h[2] + .034), lift=.5))
    for s, nm in ((1, "earL"), (-1, "earR")):
        cone_ear(h, (s * .036, .042, -.004), (s * .052, .092, -.004), .024, T=T, nm=nm, inner="#ffc0c4", flat=.55)
    part(T, "head"); anchors((0, .186, .092, .058, .75), (0, h[1] + .078, h[2] - .002, .024))


# ---------------------------------------------------------------- small friends
@pet("bunny")
def _():
    T = "pet"; part(T); skin([sphere((0, .088, -.030), .088, 22, 15, (1, 1, 1.12)), sphere((0, .125, .030), .060, 18, 12)] + [b for s in (1, -1) for b in (sphere((s * .066, .052, -.030), .056, 16, 12, (.75, 1, 1.2)), sphere((s * .068, .015, .026), .024, 14, 10, (1, .68, 2.1)), limb((s * .026, .10, .056), (s * .024, .020, .084), .022, .017), sphere((s * .024, .014, .090), .019, 12, 9, (1, .78, 1.3)))], ((0, .110, .090), (.042, .062, .05), 1), fluff=dict(n=150, L=.030, r=.0095, keep=lambda q: (q[:, 2] > .02) & (q[:, 1] > .09) & (q[:, 1] < .165), lift=.3))
    part(T, "tail", (0, .070, -.120)); pom((0, .074, -.132), .034, 1, 3, 24)
    part(T, "head", (0, .165, .045)); h = A([0, .215, .056]); skin([sphere(h, .070, 24, 16, (1.02, .98, 1.02))] + [b for s in (1, -1) for b in (sphere(h + [s * .036, -.026, .026], .038, 14, 10), sphere(h + [s * .013, -.022, .060], .020, 12, 9))], ((0, h[1] - .026, h[2] + .074), (.034, .024, .03), 1)); nose(h + [0, -.010, .0795], .0066, "#ff8fa8", (1.4, .85, .8)); smile(h, -.021, .0795, .0080, "#8a5058"); whiskers(h, .030, -.022, .068, .062); blush(h, .048, -.022, .052)
    put(solid(A([[-.0052, .006], [.0052, .006], [.0046, -.007], [-.0046, -.007]]), .0022), "#ffffff", at=h + [0, -.033, .0755]); eyes(T, .038, h[1] + .010, h[2] + .055, .0180, "#a0506a", .40, True)
    for s, nm, tip in ((1, "earL", [(.022, .055, -.008), (.030, .115, -.012), (.040, .150, .012), (.056, .132, .046)]), (-1, "earR", [(-.022, .055, -.008), (-.030, .115, -.014), (-.036, .170, -.020), (-.040, .215, -.020)])):
        P = h + A(tip); part(T, nm, tuple(P[0])); k = np.linspace(0, 1, 18); c = CubicSpline(np.linspace(0, 1, 4), P)(k); w = .010 + .020 * np.sin(np.clip(k * .82 + .10, 0, 1) * np.pi) ** .8; up = np.cross(np.gradient(c, axis=0), [1., 0, 0]); up /= np.linalg.norm(up, axis=1, keepdims=True)
        skin([tb(c, w, 14, flat=.42, up=up), sphere(c[0], .013, 10, 8), sphere(c[-1], .010, 10, 8)], voxel=.005, rounds=3); q = tb(c[2:-1] + (up * -1 if up[3] @ A([0, 0, 1.]) < 0 else up)[2:-1] * (w[2:-1, None] * .30), w[2:-1] * .62, 10, flat=.28, up=up[2:-1]); put(q, "#ffb8c8", "blush")
    part(T, "head"); anchors((0, .160, .050, .044, .30), (0, h[1] + .064, h[2] + .012, .026))


@pet("hamster")
def _():
    T = "pet"; part(T); skin([sphere((0, .072, -.010), .074, 22, 15, (1.02, 1.0, 1.0)), sphere((0, .116, .004), .062, 18, 12)] + [b for s in (1, -1) for b in (sphere((s * .034, .012, .034), .017, 12, 9, (1, .62, 1.6)), limb((s * .050, .098, .034), (s * .016, .082, .074), .0135, .0095))], ((0, .070, .060), (.050, .062, .05), 1), voxel=.0052, fluff=dict(n=170, L=.022, r=.0078, keep=lambda q: (q[:, 1] > .03) & (q[:, 1] < .11) & (np.abs(q[:, 0]) > .03), lift=.25))
    seed = lathe([(0, -.020), (.007, -.014), (.0095, -.003), (.0075, .010), (0, .021)], 16); put((seed[0] * [1, 1, .55] + [0, .086, .083], seed[1]), "#3a2c30")
    for k in (-1, 0, 1):
        put(tb([[k * .004, .072, .0875], [k * .0052, .083, .0895], [k * .0030, .100, .0865]], .0010, 5), "#fff4dc")
    part(T, "tail", (0, .040, -.080)); zoned(limb((0, .040, -.076), (0, .046, -.094), .007, .005), 1, "fur"); part(T, "head", (0, .125, .010)); h = A([0, .148, .014]); skin([sphere(h, .060, 24, 16, (1.10, .92, .98))] + [b for s in (1, -1) for b in (sphere(h + [s * .040, -.022, .018], .036, 14, 10), sphere(h + [s * .010, -.014, .050], .016, 12, 9))], ((0, h[1] - .024, h[2] + .056), (.062, .026, .05), 1), ((0, h[1] + .040, h[2] + .03), (.010, .05, .05), 2), voxel=.0052)
    nose(h + [0, -.006, .0650], .0052, "#ff8fa0", (1.3, .85, .8)); smile(h, -.015, .0650, .0062, "#8a5058", .0013); whiskers(h, .024, -.014, .056, .045); blush(h, .046, -.018, .046, .009); eyes(T, .030, h[1] + .008, h[2] + .046, .0140, "#4a2a30", .35, True)
    for s, nm in ((1, "earL"), (-1, "earR")):
        o = h + [s * .044, .040, -.006]; part(T, nm, tuple(o)); zoned(sphere(o + [s * .008, .010, 0], .0185, 14, 10, (1, 1, .45)), 0, "fur"); put(sphere(o + [s * .008, .009, .005], .0125, 12, 8, (1, 1, .40)), "#ffb0bc", "blush")
    part(T, "head"); anchors((0, .110, .012, .058, .10), (0, h[1] + .052, h[2], .024))


@pet("guinea-pig")
def _():
    T = "pet"; part(T); g = lambda q: np.c_[(q[:, 0]) * 9, .25 - (q[:, 1] < .08) * 1.2, -(q[:, 2] + .02) * 5]
    skin([sphere((0, .070, -.040), .070, 22, 15, (1.02, .96, 1.32)), sphere((0, .078, .032), .058, 18, 12)] + [sphere((s * x, .011, z), .015, 12, 8, (1, .62, 1.6)) for s in (1, -1) for x, z in ((.032, .050), (.044, -.060))], ((.050, .100, -.040), (.060, .075, .060), 1), ((-.040, .090, -.110), (.075, .080, .055), 2), voxel=.0056, fluff=dict(n=330, L=.036, r=.0098, flow=g, lift=.40, keep=lambda q: (q[:, 1] > .022) & (q[:, 2] < .045)))
    part(T, "tail", (0, .06, -.13)); zoned(sphere((0, .060, -.128), .010, 10, 7), 2, "fur"); part(T, "head", (0, .085, .048)); h = A([0, .096, .078]); skin([sphere(h, .052, 24, 16, (1.0, .96, 1.18)), sphere(h + [0, -.014, .042], .026, 14, 10, (1.2, .9, 1))] + [sphere(h + [s * .026, -.018, .012], .032, 14, 10) for s in (1, -1)], ((.036, h[1] + .014, h[2]), (.034, .044, .06), 1), ((-.040, h[1] + .010, h[2] - .01), (.034, .044, .055), 2), voxel=.0052)
    nose(h + [0, -.004, .0665], .0062, "#ff9aa8", (1.4, .8, .8)); smile(h, -.015, .0665, .0066, "#8a5058", .0014); whiskers(h, .024, -.014, .052, .045); eyes(T, .036, h[1] + .012, h[2] + .036, .0130, "#3a2028", .62, True)
    for s, nm in ((1, "earL"), (-1, "earR")):
        o = h + [s * .036, .034, -.014]; part(T, nm, tuple(o)); zoned(sphere(o + [s * .012, -.002, .004], .020, 14, 10, (1.0, .72, .32)), 1 if s > 0 else 2, "fur"); put(sphere(o + [s * .013, -.003, .0085], .0135, 12, 8, (1, .70, .28)), "#ffb0b8", "blush")
    part(T, "head"); M = sphere(h + [0, .036, -.004], .022, 14, 10, (1.1, .7, 1)); locks(M, coat(M[0]), n=34, L=.030, r=.0078, flow=lambda q: np.c_[q[:, 0] * 40, .4 + 0 * q[:, 0], (q[:, 2] - h[2]) * 30], lift=.7); anchors((0, .084, .044, .054, 1.15), (0, h[1] + .060, h[2] - .004, .022))


@pet("hedgehog")
def _():
    T = "pet"; part(T); m = skin([sphere((0, .062, .010), .062, 20, 14, (1.05, .90, 1.20))] + [sphere((s * x, .010, z), .013, 12, 8, (1, .66, 1.5)) for s in (1, -1) for x, z in ((.030, .062), (.034, -.030))], voxel=.0055)
    g = np.random.default_rng(3); n = 330; P, F, C, o = [], [], [], 0
    for i in range(n):
        y = 1 - 1.62 * (i + .5) / n; q = np.sqrt(max(0, 1 - y * y)); a = i * 2.39996; d = A([np.cos(a) * q, y, np.sin(a) * q])
        if d[2] > .52 or (d[1] < -.10 and d[2] > .3): continue
        b = A([0, .066, -.022]) + d * [.070, .062, .080]; e = d * [1, 1, 1] + [0, .22, -.42]; e += g.normal(0, .07, 3); e /= np.linalg.norm(e); L = g.uniform(.036, .046); x = tube(np.stack([b - e * .008, b + e * L * .5, b + e * L]), A([.0052, .0042, .0004]), 6); P.append(x[0]); F.append(x[1] + o); o += len(x[0]); w = np.zeros((len(x[0]), 3)); r = np.repeat([0, 1, 2], 6)[:len(x[0])]; w[:, 1] = A([.62, 1, 0])[r]; w[:, 2] = A([0, 0, 1])[r]; C.append(w)
    zoned(sphere((0, .068, -.024), .070, 22, 15, (1.0, .90, 1.14)), 1, "fur", .55); put((np.concatenate(P), np.concatenate(F)), np.concatenate(C), "sleek")
    part(T, "tail", (0, .04, -.10)); zoned(sphere((0, .036, -.102), .009, 10, 7), 0, "fur"); part(T, "head", (0, .066, .058)); h = A([0, .074, .068]); skin([sphere(h, .046, 22, 15, (1.10, .96, 1)), limb(h + [0, -.010, .024], h + [0, -.006, .062], .024, .0105)], voxel=.0046); nose(h + [0, -.003, .0735], .0088, NOSE, (1.1, .95, .9)); smile(h, -.018, .0560, .0070, "#7a4a48", .0015); blush(h, .034, -.012, .036, .0095); eyes(T, .0245, h[1] + .012, h[2] + .036, .0128, "#3a2418", .34, True)
    for s, nm in ((1, "earL"), (-1, "earR")):
        o_ = h + [s * .034, .034, .004]; part(T, nm, tuple(o_)); zoned(sphere(o_ + [s * .005, .008, 0], .0145, 12, 9, (1, 1, .45)), 0, "fur"); put(sphere(o_ + [s * .005, .007, .0045], .0095, 10, 7, (1, 1, .4)), "#ffb0b0", "blush")
    part(T, "head"); anchors((0, .058, .058, .046, 1.0), (0, h[1] + .062, h[2] - .020, .022))


@pet("fox")
def _():
    T = "pet"; part(T); skin(sitting(.90, 1.10, .86, .96, .95), ((0, .150, .085), (.040, .066, .05), 1), *[((s * .030, .018, .086), (.034, .046, .044), 2) for s in (1, -1)], *[((s * .066, .010, .055), (.034, .024, .05), 2) for s in (1, -1)], fluff=dict(n=170, L=.038, r=.0100, keep=lambda q: (q[:, 2] > .02) & (q[:, 1] > .11) & (q[:, 1] < .225), lift=.32))
    part(T, "tail", (.03, .035, -.090)); s = np.linspace(0, 1, 24); c = np.stack([.03 + .150 * np.sin(s * 1.9), .040 + .19 * s ** 1.5, -.090 + .050 * np.sin(s * 3.4 + 2.6)], 1); skin([tb(c, .012 + .040 * np.sin(np.clip(s * .92 + .02, 0, 1) * np.pi) ** .9, 16), sphere(c[-1], .010, 10, 8)], (c[-1], (.075, .075, .08), 1), voxel=.007, fluff=dict(n=210, L=.052, r=.0125, flow=(.35, 1, .1), lift=.36))
    part(T, "head", (0, .222, .024)); h = A([0, .280, .036]); b = [sphere(h, .072, 24, 16, (1.18, .92, .95)), limb(h + [0, -.022, .040], h + [0, -.030, .094], .030, .0135)] + [sphere(h + [s * .052, -.024, .014], .038, 14, 10, (1.1, .9, 1)) for s in (1, -1)]
    skin(b, *both((.046, h[1] - .034, h[2] + .050), (.040, .026, .06), 1), ((0, h[1] - .044, h[2] + .080), (.024, .018, .06), 1), fluff=dict(n=70, L=.036, r=.0095, flow=lambda q: np.c_[np.sign(q[:, 0]) * 1.0, -.55 + 0 * q[:, 0], -.3 + 0 * q[:, 0]], keep=lambda q: (np.abs(q[:, 0]) > .068) & (q[:, 1] < h[1] + .012), lift=.25)); nose(h + [0, -.022, .1065], .0098); smile(h, -.041, .094, .0085, "#5a3028", .0016); eyes(T, .035, h[1] + .008, h[2] + .0575, .0172, "#c87820", .28, True)
    for s, nm in ((1, "earL"), (-1, "earR")):
        o = (s * .050, .040, -.008); t = (s * .074, .140, -.010); cone_ear(h, o, t, .038, T=T, nm=nm, inner="#ffe6dc", flat=.5); e = cone_ear(h, (s * .0665, .108, -.010), (s * .0745, .143, -.010), .0165, flat=.62); zoned(e, 2, "fur")
    part(T, "head"); anchors((0, .216, .024, .046, .14), (0, h[1] + .064, h[2] + .002, .030))


@pet("fawn")
def _():
    T = "pet"; part(T); b = standing(.200, .080, -.085, .055, .056, .0118, .0130, .030, .88, .022) + [limb((0, .215, .090), (0, .300, .130), .038, .027)]; m = soft(b, .0060, 4); g = np.random.default_rng(5); spots = []
    for i in range(70):
        a = g.uniform(-1.2, 1.2); z = g.uniform(-.115, .070); spots.append(((np.sin(a) * .062, .205 + np.cos(a) * .058, z), g.uniform(.0062, .0095), 1))
    w = coat(m[0], ((0, .150, 0), (.040, .022, .13), 1), ((0, .235, .150), (.022, .060, .03), 1), *spots); put(m, w, "fur")
    for s in (1, -1):
        for z in (.094, -.077):
            put(sphere((s * .030, .0085, z), .0125, 12, 8, (1, .72, 1.25)), "#4a3028")
    part(T, "tail", (0, .227, -.135)); skin([limb((0, .227, -.132), (0, .250, -.160), .013, .010)], ((0, .235, -.165), (.03, .02, .02), 1), rounds=2, fluff=dict(n=24, L=.028, r=.008, flow=(0, .6, -.5)))
    part(T, "head", (0, .300, .130)); h = A([0, .347, .146]); skin([sphere(h, .054, 22, 15, (1.02, 1, 1.02)), limb(h + [0, -.016, .032], h + [0, -.028, .078], .031, .0205)], ((0, h[1] - .040, h[2] + .080), (.032, .020, .04), 1), *both((.026, h[1] + .012, h[2] + .046), (.022, .022, .03), 1), *[((s * .018, h[1] + .050, h[2] + .02), .007, 1) for s in (1, -1)]); nose(h + [0, -.019, .0965], .0110, NOSE, (1.25, .85, .75)); smile(h, -.040, .0865, .0075, "#6a4238", .0015); blush(h, .036, -.022, .048, .009); eyes(T, .0300, h[1] + .009, h[2] + .042, .0180, "#4a2a1c", .42, True)
    for s, nm in ((1, "earL"), (-1, "earR")):
        o = h + [s * .040, .034, -.012]; part(T, nm, tuple(o)); k = np.linspace(0, 1, 12); c = o + np.stack([s * .080 * k, .026 * np.sin(k * 1.8), -.006 * k], 1); skin([tb(c, .006 + .020 * np.sin(np.clip(k * .9 + .08, 0, 1) * np.pi), 14, flat=.40, up=np.tile([0, .2, 1.], (12, 1))), sphere(c[0], .011, 10, 8)], voxel=.0048, rounds=2); q = tb(c[2:-1] + [0, 0, .005], (.004 + .013 * np.sin(np.clip(k * .9 + .08, 0, 1) * np.pi))[2:-1], 10, flat=.3, up=np.tile([0, .2, 1.], (9, 1))); put(q, "#ffd0c4", "blush")
    part(T, "head")
    for s in (1, -1):
        zoned(limb(h + [s * .020, .046, -.002], h + [s * .024, .062, -.004], .0070, .0055), 2, "fur")
    anchors((0, .268, .116, .040, .40), (0, h[1] + .052, h[2] + .004, .024))


@pet("squirrel")
def _():
    T = "pet"; part(T); skin([sphere((0, .075, -.004), .062, 20, 14, (1, 1.08, 1.02)), sphere((0, .130, .010), .046, 18, 12)] + [b for s in (1, -1) for b in (sphere((s * .046, .046, .004), .042, 14, 10, (.75, 1, 1.15)), sphere((s * .044, .012, .040), .018, 12, 9, (1, .66, 2.0)), limb((s * .040, .132, .024), (s * .018, .098, .062), .0140, .0105), sphere((s * .016, .096, .066), .0125, 12, 8))], ((0, .092, .055), (.036, .062, .04), 1), voxel=.0052)
    ac = lathe([(0, -.022), (.004, -.019), (.014, -.008), (.0155, .003), (.013, .008), (0, .009)], 18); put((ac[0] + [0, .098, .078], ac[1]), "#c88a4a"); cap = lathe([(0, .004), (.0175, .004), (.0170, .011), (.010, .017), (.002, .019), (.002, .027), (0, .027)], 18); put((cap[0] + [0, .098, .078], cap[1]), "#7a4a2a")
    part(T, "tail", (0, .040, -.055)); s = np.linspace(0, 1, 28); c = CubicSpline(np.linspace(0, 1, 6), A([(0, .035, -.050), (0, .060, -.115), (0, .150, -.125), (0, .235, -.095), (0, .275, -.125), (0, .245, -.165)]))(s); skin([tb(c, .016 + .032 * np.sin(np.clip(s * .86 + .06, 0, 1) * np.pi) ** .7, 16)], (c[-1], .055, 1), voxel=.007, zone=2, fluff=dict(n=250, L=.046, r=.0110, flow=lambda q: np.c_[q[:, 0] * 9, .9 + 0 * q[:, 0], -.3 + 0 * q[:, 0]], lift=.42))
    part(T, "head", (0, .165, .014)); h = A([0, .200, .026]); skin([sphere(h, .050, 22, 15, (1.06, .95, 1.02)), limb(h + [0, -.012, .028], h + [0, -.014, .052], .024, .015)] + [sphere(h + [s * .028, -.016, .018], .027, 14, 10) for s in (1, -1)], ((0, h[1] - .026, h[2] + .056), (.034, .018, .04), 1), *both((.026, h[1] + .010, h[2] + .040), (.022, .022, .03), 1), voxel=.0050); nose(h + [0, -.007, .0665], .0058, "#5a3034"); smile(h, -.018, .0645, .0062, "#7a4a40", .0013); whiskers(h, .022, -.016, .054, .042); blush(h, .038, -.016, .040, .008); eyes(T, .0275, h[1] + .009, h[2] + .040, .0148, "#4a2818", .36, True)
    for s, nm in ((1, "earL"), (-1, "earR")):
        cone_ear(h, (s * .030, .034, -.006), (s * .040, .078, -.008), .019, T=T, nm=nm, inner="#ffd0b8", flat=.55); M = sphere(h + [s * .040, .074, -.008], .008, 10, 7); locks(M, coat(M[0], zone=2), n=9, L=.030, r=.0050, flow=(s * .2, 1, 0), lift=.2)
    part(T, "head"); anchors((0, .160, .018, .047, .12), (0, h[1] + .048, h[2], .022))


# ---------------------------------------------------------------- birds
def beak(at, L, r, col, drop=.3, tip=None):
    k = np.linspace(0, 1, 12); b = A(at) + np.stack([0 * k, -drop * L * k ** 2, L * k], 1); put(tb(b, r * (1 - .90 * k ** 1.2), 12, flat=.75), col)


@pet("swan")
def _():
    T = "pet"; part(T); m = skin([sphere((0, .085, -.010), .085, 24, 16, (.95, .86, 1.45)), sphere((0, .100, .080), .056, 18, 12), sphere((0, .115, -.115), .036, 14, 10, (1, .7, 1.4))], voxel=.0062, cls="sleek", fluff=dict(n=120, L=.034, r=.0110, flow=(0, -.4, -1), lift=.16, keep=lambda q: (q[:, 2] > .02) & (q[:, 1] > .04)))
    part(T, "tail", (0, .120, -.120))
    for i, a in enumerate(np.linspace(-.7, .7, 7)):
        plume([(np.sin(a) * .020, .118, -.115), (np.sin(a) * .050, .150, -.150), (np.sin(a) * .070, .185 - abs(a) * .03, -.185)], .017, 0, 1, up=(0, .5, 1))
    for s, nm in ((1, "wingL"), (-1, "wingR")):
        part(T, nm, (s * .060, .115, .050))
        for row, (n, L, w, y0) in enumerate(((8, .175, .023, .070), (7, .125, .021, .100), (5, .080, .019, .125))):
            for i in range(n):
                u = i / (n - 1); a = .95 - 1.05 * u; b = A([s * (.074 + .006 * row - .010 * u), y0 + .045 * u, .050 - .030 * u]); d = A([s * (.16 + .05 * u), np.sin(.10 + .85 * u) * .9, -np.cos(.10 + .85 * u)]); plume([b, b + d * L * .5 + [s * .012, 0, 0], b + d * L * (.8 + .3 * u)], w, 0, 1 if row == 0 else None, up=(s, .15, 0))
    part(T, "head", (0, .125, .100)); s = np.linspace(0, 1, 36); c = CubicSpline(np.linspace(0, 1, 7), A([(0, .100, .085), (0, .160, .140), (0, .235, .135), (0, .300, .085), (0, .365, .070), (0, .405, .100), (0, .402, .130)]))(s); hd = c[-1] + [0, .002, 0]; skin([tb(c, .030 - .014 * np.minimum(1, s * 1.6), 16), sphere(hd, .0300, 18, 12, (.92, .95, 1.12)), sphere(c[0], .036, 14, 10)], voxel=.0055, cls="sleek"); k = hd + [0, -.004, .026]; beak(k, .046, .0145, "#ff9a4a", .34); put(sphere(k + [0, .007, .004], .0095, 12, 8, (1, .9, 1)), "#2a1a20"); blush(hd, .023, -.008, .012, .007); eyes(T, .0215, hd[1] + .006, hd[2] + .014, .0105, "#3a5a9a", .62, True)
    part(T, "head"); d = c[17] - c[15]; anchors((*c[16], .0215, float(np.arctan2(d[2], d[1]))), (0, hd[1] + .026, hd[2] - .006, .020))


@pet("magical-owl")
def _():
    T = "pet"; part(T); m = skin([sphere((0, .110, 0), .084, 24, 16, (1, 1.22, .92)), sphere((0, .165, .004), .070, 18, 12)], ((0, .095, .070), (.056, .075, .05), 1), voxel=.0060, fluff=None)
    for j in range(7):  # a waistcoat of scalloped feathers
        for i in range(-3, 4):
            a = (i + .5 * (j % 2)) * .27; y = .165 - .020 * j; r = .080 * np.sqrt(max(.05, 1 - ((y - .110) / .104) ** 2)); b = A([np.sin(a) * r, y, np.cos(a) * r * .94]); zoned(sphere(b, .0150, 10, 7, (1, 1.15, .42)), 1 if (i + j) % 2 else 2, "fur", .92)
    for s in (1, -1):
        for k in (-1, 0, 1):
            put(limb((s * .030, .016, .040), (s * .030 + k * .012, .006, .068), .0072, .0050), "#f0a848")
    part(T, "tail", (0, .050, -.065))
    for a in (-.4, -.14, .14, .4):
        plume([(np.sin(a) * .03, .065, -.060), (np.sin(a) * .06, .030, -.098), (np.sin(a) * .08, .008, -.130)], .017, 0, 2, up=(0, 1, -.3))
    for s, nm in ((1, "wingL"), (-1, "wingR")):
        part(T, nm, (s * .072, .165, 0)); zoned(sphere((s * .080, .140, -.004), .040, 16, 11, (.42, 1.1, 1.05)), 0, "fur")
        for i in range(6):
            u = i / 5; b = A([s * .088, .150 - .012 * i, .030 - .014 * i]); plume([b, b + [s * .006, -.050, -.014], b + [-s * .010, -.098 + .008 * i, -.030]], .0165, 0, 2, up=(s, 0, .3))
    part(T, "head", (0, .195, .006)); h = A([0, .232, .010]); skin([sphere(h, .074, 24, 16, (1.12, .90, .95))], *both((.034, h[1] - .002, h[2] + .066), (.038, .042, .04), 1), voxel=.0058)
    for s in (1, -1):
        for a in np.linspace(0, 2 * np.pi, 19)[:-1]:  # rays round the eyes
            c = h + [s * .034, 0, .060]; d = A([np.cos(a), np.sin(a), 0]); q = tb([c + d * .024 + [0, 0, .006], c + d * .037 + [0, 0, .001], c + d * .046 + [0, 0, -.010]], A([.0045, .0050, .0010]), 6); zoned(q, 2 if s * np.cos(a) > -.2 else 1, "fur", .95)
    beak(h + [0, -.012, .070], .018, .0090, "#f0a848", 1.1); eyes(T, .034, h[1] + .002, h[2] + .064, .0245, "#8a5ae0", .12)
    for s, nm in ((1, "earL"), (-1, "earR")):
        o = h + [s * .050, .046, 0]; part(T, nm, tuple(o))
        for k in range(4):
            plume([o + [s * (.002 * k - .004), -.006, .006 - .004 * k], o + [s * (.016 + .006 * k), .030 - .002 * k, 0], o + [s * (.036 + .010 * k), .062 - .010 * k, -.006]], .0100, 0, 2, up=(0, 0, 1), cls="fur")
    part(T, "head"); put(solid(star2d(.0165), .004), "#fff0a8", "glow", at=h + [0, .044, .060])
    for i in range(12):  # stardust in the feathers
        a = i * 2.4; put(solid(star2d(.0042 + .002 * (i % 2)), .0015), "#fff4c0", "glow", at=h + [np.cos(a) * .052, .030 + .024 * np.sin(a * 1.7), .050 - .04 * abs(np.cos(a))])
    anchors((0, .182, .010, .072, .10), (0, h[1] + .060, h[2] - .004, .030))


@pet("phoenix")
def _():
    T = "pet"; part(T); skin([sphere((0, .175, 0), .062, 22, 15, (.92, 1.05, 1.18)), sphere((0, .205, .040), .046, 16, 11)], ((0, .165, .060), (.036, .050, .04), 1), voxel=.0056, fluff=dict(n=150, L=.030, r=.0095, flow=(0, -.7, -.6), lift=.2))
    for s in (1, -1):
        put(limb((s * .024, .130, .004), (s * .026, .018, .010), .0080, .0055), "#e8a040")
        for k in (-1, 0, 1):
            put(limb((s * .026, .012, .010), (s * .026 + k * .014, .005, .040), .0056, .0032), "#e8a040")
        put(limb((s * .026, .012, .010), (s * .026, .005, -.014), .0050, .0030), "#e8a040")
    part(T, "tail", (0, .175, -.065))
    for i, a in enumerate(np.linspace(-.85, .85, 9)):
        e = 1 - .35 * abs(a); x = np.sin(a); plume([(x * .012, .180, -.060), (x * .060, .165, -.150 * e), (x * .140, .075, -.235 * e), (x * .190, .050 + .070 * abs(a), -.330 * e), (x * .185, .085 + .06 * abs(a), -.385 * e)], .021, 0 if i % 2 else 1, 2, n=24, up=(0, 1, .2)); c = A([x * .185, .085 + .06 * abs(a), -.380 * e]); put(sphere(c, .0085, 10, 7, (1, 1.3, 1)), "#ffd860", "glow")
    for s, nm in ((1, "wingL"), (-1, "wingR")):
        part(T, nm, (s * .048, .205, .010))
        for row, (n, L, w) in enumerate(((9, .190, .021), (7, .125, .020), (5, .075, .018))):
            for i in range(n):
                u = i / (n - 1); a = 1.25 - 1.55 * u; b = A([s * (.050 + .085 * (1 - u) * .8), .208 + .060 * (1 - u) * .9, .008 - .006 * row]); d = A([s * np.cos(a), np.sin(a), -.18]); plume([b, b + d * L * .5 + [0, .006, 0], b + d * L * (1 - .25 * u) + [0, .016, 0]], w, [0, 1, 2][row] if row else 0, 2 if row == 0 else None, up=(0, 0, 1))
    part(T, "head", (0, .225, .045)); s = np.linspace(0, 1, 16); c = CubicSpline([0, .5, 1], A([(0, .205, .040), (0, .265, .062), (0, .318, .060)]))(s); h = c[-1] + [0, .010, .006]; skin([tb(c, .038 - .012 * s, 14), sphere(h, .036, 18, 12, (.98, .98, 1.08)), sphere(c[0], .040, 14, 10)], ((0, h[1] - .020, h[2] + .032), (.026, .020, .03), 1), voxel=.0052); beak(h + [0, -.004, .030], .036, .0125, "#f0a030", .7); eyes(T, .0235, h[1] + .006, h[2] + .021, .0135, "#e85a20", .50, True); part(T, "head")
    for i, a in enumerate((-.5, -.2, .1, .4)):
        plume([h + [a * .010, .026, -.006 - .006 * i], h + [a * .040, .070 - .006 * i, -.020 - .012 * i], h + [a * .070, .092 - .012 * i, -.050 - .018 * i]], .0095, 1 if i % 2 else 0, 2, up=(1, 0, .2))
    anchors((0, .268, .062, .034, .10), (0, h[1] + .030, h[2] + .010, .020))


# ---------------------------------------------------------------- ponies
def equine(T, y=.36, L=.150, girth=.085, leg=.019, neck=.18, arch=.05, head=1.0, hoof=.026, feather=False, marks=(), iris="#4a3a8a", cls="sleek"):
    """Returns the head centre. y is the height of the back's middle, legs reach from there to the ground."""
    zf, zb, x = L * .72, -L * .78, girth * .52; s = np.linspace(0, 1, 18); c = np.stack([0 * s, y + .012 * np.cos(s * 2 * np.pi) * .5, zb + (zf - zb) * s], 1); b = [tb(c, girth * (1.0 - .05 * np.sin(s * np.pi)), 22), sphere(c[0], girth * 1.03, 20, 14, (1, 1, .95)), sphere(c[-1], girth * .98, 20, 14, (.96, 1.04, .92))]
    for k in (1, -1):
        b += [limb((k * x, y - girth * .35, zf), (k * x, y * .46, zf + .008), leg * 1.75, leg * 1.08), sphere((k * x, y * .46, zf + .009), leg * 1.16, 12, 9), limb((k * x, y * .46, zf + .008), (k * x, hoof, zf + .002), leg * 1.0, leg * .92)]
        b += [sphere((k * x * .95, y - girth * .10, zb + .004), girth * .78, 16, 11, (.72, 1.15, 1)), limb((k * x, y - girth * .5, zb), (k * x, y * .46, zb - .028), leg * 2.1, leg * 1.12), limb((k * x, y * .46, zb - .028), (k * x, hoof, zb - .010), leg * 1.10, leg * .94)]
    n0, n1 = A([0, y + girth * .30, zf + girth * .10]), A([0, y + girth * .4 + neck, zf + girth * .35 + arch]); k = np.linspace(0, 1, 14); nc = CubicSpline([0, .5, 1], A([n0, (n0 + n1) / 2 + [0, .012, .018 - arch * .3], n1]))(k)
    part(T); m = skin(b + [tb(nc, girth * (.80 - .30 * k), 18), sphere(nc[0], girth * .80, 16, 11), sphere(nc[-1], girth * .50, 14, 10)], *marks, voxel=.0078, cls=cls)
    for kx in (1, -1):
        for z in (zf + .002, zb - .010):
            p, t = lathe([(0, 0), (hoof * 1.05, 0), (hoof * .98, hoof * .55), (hoof * .80, hoof * 1.15), (0, hoof * 1.2)], 18); zoned((p * [1, 1, 1.12] + [kx * x, 0, z + .004], t), 2, "sleek")
            if feather:
                M = tb(A([[kx * x, hoof * 2.3, z], [kx * x, hoof * 1.5, z]]), leg * 1.2, 14); locks(M, coat(M[0], zone=1), n=26, L=.040, r=.0085, flow=(0, -1, 0), lift=.35)
    h = n1 + A([0, .018, .016]) * head; part(T, "head", tuple(nc[-1])); R = .050 * head; mz = h + A([0, -.058, .074]) * head
    skin([sphere(h, R, 22, 15, (.92, 1.04, 1.06)), limb(h + A([0, -.014, .018]) * head, mz, R * .84, R * .62), sphere(mz + A([0, -.002, .006]) * head, R * .64, 16, 11, (1.06, .92, .95)), *[sphere(h + A([s_ * .022, -.022, .006]) * head, R * .62, 14, 10) for s_ in (1, -1)]], (mz + A([0, -.012, .022]) * head, A([.040, .030, .032]) * head, 1), voxel=.0060, cls=cls)
    for s_ in (1, -1):
        put(sphere(mz + A([s_ * .0135, .003, .0345]) * head, .0042 * head, 10, 7, (1, .8, .6)), "#8a5a68"); a = np.linspace(0, np.pi * .5, 7); put(tb(mz + np.stack([s_ * .018 * np.sin(a), -.018 + .010 * (1 - np.cos(a)), .031 - .010 * np.sin(a)], 1) * head, .0014 * head, 5), "#8a4a5a")
    blush(h, .040 * head, -.030 * head, .026 * head, .010 * head); eyes(T, .0365 * head, h[1] + .002, h[2] + .024 * head, .0175 * head, iris, .72, True)
    for s_, nm in ((1, "earL"), (-1, "earR")):
        cone_ear(h, A([s_ * .024, .040, -.010]) * head, A([s_ * .034, .092, -.008]) * head, .0175 * head, T=T, nm=nm, inner="#ffc4d0", flat=.55, cls=cls)
    return h, nc, m, zf, zb


def mane(h, nc, girth, n, L, wave, r, zones=(1,), side=1, fringe=5, seed=2):
    """Locks from the poll to the withers, falling to one side, and a forelock."""
    g = np.random.default_rng(seed)
    for i in range(n):
        u = i / (n - 1); k = (1 - u) * (len(nc) - 1); c = nc[int(k)] if u else h + [0, .030, -.022]; deep = girth * (.50 + .28 * u) if u else 0; back = A([0, .42, -.80]) * deep; o = c + back; l = L * (1 - .25 * abs(u - .5)) * g.uniform(.88, 1.12); sd = side if i % 4 else -side
        P = [o + [0, -.012, .010], o + [sd * .020, .008, -.006], o + [sd * (deep * .9 + .018 + .008 * wave), -.28 * l, .004 - .06 * l], o + [sd * (.060 - .020 * wave), -.66 * l, -.040 - .20 * l], o + [sd * (.060 + .045 * wave), -l, -.030 - .34 * l]]; strand(P, (r * .9, r * 1.25, r * .12), zones[i % len(zones)], flat=.55, k=g.uniform(.86, 1.0))
    for i in range(fringe):
        a = (i - (fringe - 1) / 2) / max(1, fringe / 2); o = h + [a * .010, .046, -.006]; strand([o + [0, -.010, -.010], o + [a * .012, .010, .018], o + [a * .026 + .006 * side, -.012, .040], o + [a * .034 + .016 * side * wave, -.050 - .01 * (i % 2), .046]], (r * .7, r * .9, r * .1), zones[i % len(zones)], flat=.5)


def horsetail(T, at, L, wave, r, n=11, zones=(1,), lift=.05, seed=4):
    part(T, "tail", tuple(at)); g = np.random.default_rng(seed); o = A(at)
    for i in range(n):
        a = i * 2.4; q = np.sqrt((i + .5) / n); dx, dz = np.cos(a) * q * .034, np.sin(a) * q * .024; l = L * g.uniform(.86, 1.08)
        strand([o + [dx * .3, 0, .010], o + [dx * .6, lift, -.040 + dz], o + [dx * 1.4 + .012 * wave, -.32 * l, -.088 + dz], o + [dx * 1.8 - .030 * wave, -.68 * l, -.078 + dz * 1.5], o + [dx * 1.2 + .040 * wave, -l, -.120 + dz * 2]], (r * .8, r * 1.35, r * .12), zones[i % len(zones)], flat=.7, k=g.uniform(.84, 1))


@pet("pony")
def _():
    T = "pet"; h, nc, m, zf, zb = equine(T, .235, .150, .092, .024, .095, .030, 1.18, .030, True, [((.075, .270, -.09), (.05, .07, .085), 1), ((-.080, .210, .02), (.05, .06, .075), 1)], "#5a3a2a"); part(T, "head"); mane(h, nc, .092, 9, .150, .25, .0155, fringe=7); horsetail(T, (0, .285, zb - .080), .235, .3, .0150); anchors((0, .325, .150, .070, .55), (0, h[1] + .060, h[2] - .004, .030))


@pet("unicorn")
def _():
    T = "pet"; h, nc, m, zf, zb = equine(T, .360, .165, .074, .0155, .165, .040, 1.0, .021, False, [], "#7a5ae0"); part(T, "head"); mane(h, nc, .074, 13, .235, 1.0, .0125, (1, 2, 1), fringe=5); horsetail(T, (0, .405, zb - .066), .360, 1.0, .0130, 13, (1, 2, 1), .035)
    part(T, "head"); s = np.linspace(0, 1, 30); d = A([0, .118, .046]); o = h + [0, .042, .020]; put(tb(o + d * s[:, None], .0100 * (1 - s) + .0008, 14), "#fff0c8", "gold"); a = s * 9 * np.pi; r = .0104 * (1 - s) + .0006; put(tb(o + d * s[:, None] + np.stack([np.cos(a) * r, 0 * a, np.sin(a) * r], 1), .0022 * (1 - .7 * s), 7), GOLD, "gold")
    part(T)
    for i in range(9):
        a = i * 2.4; sx = 1 if i % 2 else -1; put(solid(star2d(.0065 + .003 * (i % 3)), .002), "#fff4c8", "glow", at=(sx * .0735, .375 + .030 * np.sin(a), zb + .010 + .030 * np.cos(a * 1.3)))
    anchors((0, .462, .150, .062, .50), (0, h[1] + .046, h[2] - .014, .026))


@pet("pegasus")
def _():
    T = "pet"; h, nc, m, zf, zb = equine(T, .320, .155, .080, .0175, .135, .038, 1.05, .024, True, [((0, .32, zb0), (.10, .05, .03), 1) for zb0 in (-.21,)], "#3a7ad0"); part(T, "head"); mane(h, nc, .080, 10, .150, -.7, .0140, (1, 1, 2), side=-1, fringe=5, seed=6); horsetail(T, (0, .365, zb - .070), .270, .6, .0145, 12, (1, 1, 2), .060)
    for s, nm in ((1, "wingL"), (-1, "wingR")):
        o = A([s * .060, .385, .050]); part(T, nm, tuple(o)); arm = CubicSpline([0, .4, 1], A([o, o + [s * .060, .105, -.020], o + [s * .150, .165, -.075]])); k = np.linspace(0, 1, 14); q = tb(arm(k), .021 - .011 * k, 12); zoned(q, 0, "sleek")
        for row, (n, L, w) in enumerate(((11, .235, .024), (9, .150, .022), (7, .085, .020))):
            for i in range(n):
                u = i / (n - 1); b = arm(1 - u * .95) + [s * .003 * row, .002, .006 * row]; a = .75 - 2.05 * u; d = A([s * np.cos(a) * .80, np.sin(a), -.55 - .25 * u]); d /= np.linalg.norm(d); l = L * (1 - .34 * u); plume([b, b + d * l * .5 + [0, .008, 0], b + d * l], w, 0 if row != 1 else 1, 2 if row == 0 else None, up=(s * .25, .1, 1))
    anchors((0, .418, .146, .052, .55), (0, h[1] + .052, h[2] - .004, .028))


# ---------------------------------------------------------------- magic
def panel(outline, centre, cup=.012, zone=1, edge=2, n=8, cls="silk", nrm=(0, 0, 1), veins=()):
    """A thin membrane, darker at the rim: dragon wings, petals and butterfly wings."""
    O = A(outline, float); c = A(centre, float); s = np.linspace(0, 1, n); P = np.concatenate([c + (O - c) * k + A(nrm) * cup * (1 - k * k) for k in s]); m = len(O); g = []
    for j in range(n - 1):
        k = np.arange(m); kk = (k + 1) % m; g += [np.stack([j * m + k, (j + 1) * m + k, (j + 1) * m + kk], 1), np.stack([j * m + k, (j + 1) * m + kk, j * m + kk], 1)]
    w = np.zeros((len(P), 3)); e = np.repeat(smooth(.70, .93, s), m); w[:, zone] = 1 - e; w[:, edge] += e; T_ = np.concatenate(g); th = A(nrm) * .0009; put((np.r_[P + th, P - th], np.r_[T_, T_[:, ::-1] + len(P)]), np.r_[w, w], cls)
    for v in veins:
        a = A(v, float); L = np.linspace(0, 1, 12)[:, None]; r = np.linalg.norm(a - c); q = c + (a - c) * L + A(nrm) * (cup * (1 - L ** 2) + .0014); t = tb(q, np.linspace(.0020, .0007, 12), 5); zoned(t, edge, cls)


def wing_outline(P, n=60):
    s = np.linspace(0, 1, len(P) + 1); return CubicSpline(s, A(list(P) + [P[0]], float), bc_type="periodic")(np.linspace(0, 1, n, endpoint=False))


@pet("baby-dragon")
def _():
    T = "pet"; part(T); m = skin([sphere((0, .098, -.012), .088, 22, 15, (1, 1.10, 1)), sphere((0, .165, .004), .058, 18, 12)] + [b for s in (1, -1) for b in (sphere((s * .064, .052, .000), .052, 16, 12, (.8, 1, 1.15)), sphere((s * .070, .018, .056), .030, 14, 10, (1, .72, 1.4)), limb((s * .054, .155, .030), (s * .046, .100, .080), .021, .016), sphere((s * .044, .096, .086), .019, 12, 9))], voxel=.0062, cls="sleek")
    for j in range(7):  # belly plates
        y = .178 - .0215 * j; r = .098 * np.sqrt(max(.03, 1 - ((y - .098) / .100) ** 2)); a = np.linspace(-.52 - .03 * j * (j < 5), .52 + .03 * j * (j < 5), 14); c = np.stack([np.sin(a) * r * .92, y - .004 * np.cos(a * 3), -.012 + np.cos(a) * r * .97 + .001], 1); zoned(tb(c, .0125 * np.cos(a * 1.55) ** .4 + .001, 10, flat=.40, up=c - [0, .098, -.012]), 1, "sleek")
    for s in (1, -1):
        for k in (-1, 0, 1):
            put(sphere((s * .070 + k * .013, .012, .094), .0068, 8, 6, (.8, .8, 1.4)), "#fff4e0"); put(sphere((s * .044 + k * .008, .092, .103), .0042, 8, 6, (.8, .9, 1.4)), "#fff4e0")
    part(T, "tail", (0, .040, -.080)); s = np.linspace(0, 1, 26); c = np.stack([.150 * np.sin(s * 2.0), .040 - .012 * np.sin(s * np.pi) + .120 * s ** 2.4, -.080 - .085 * np.sin(s * 2.7)], 1); skin([tb(c, .040 * (1 - s) ** .8 + .007, 16), sphere(c[0], .042, 14, 10)], voxel=.0062, cls="sleek", rounds=3); o = heart2d(.030); p, t = solid(o, .008); zoned((p + c[-1] + [0, .018, 0], t), 2, "sleek")
    for i in range(3, 20, 4):
        q = c[i] + [0, .034 * (1 - s[i]) + .006, 0]; zoned(tb([q, q + [0, .016, -.006]], A([.0085, .0010]), 8, flat=.6), 2, "sleek")
    part(T)
    for y, z, r in ((.175, -.058, .013), (.140, -.092, .015), (.100, -.106, .016)):
        zoned(tb([(0, y, z + .008), (0, y + .010, z - .016), (0, y + .020, z - .030)], A([r, r * .6, .001]), 9, flat=.55, up=np.tile([1., 0, 0], (3, 1))), 2, "sleek")
    for s_, nm in ((1, "wingL"), (-1, "wingR")):
        o = A([s_ * .040, .165, -.050]); part(T, nm, tuple(o)); f = lambda x, y, z=0: o + [s_ * x, y, -.030 * x / .1 + z]; tips = [f(.075, .135), f(.165, .120), f(.190, .030), f(.120, -.035)]; out = []
        for a, b in zip([tips[0]] + tips, tips + [o]):
            k = np.linspace(0, 1, 9)[:-1, None]; mid = o + ((a + b) / 2 - o) * .82; out += list(a * (1 - k) ** 2 + 2 * k * (1 - k) * mid + b * k ** 2) if not np.allclose(a, b) else []
        out += list(o * (1 - np.linspace(0, 1, 8)[:-1, None]) + tips[0] * np.linspace(0, 1, 8)[:-1, None]); panel(out, o + (tips[1] - o) * .42, .010, 1, 1, cls="silk", nrm=(0, .1, .99))
        for e in tips:
            zoned(tb([o, (o + e) / 2 + [0, .006, .004], e], A([.0085, .0055, .0022]), 8), 0, "sleek")
        zoned(tb([tips[0], tips[0] + [s_ * .004, .020, .004]], A([.0050, .0006]), 7), 2, "sleek")
    part(T, "head", (0, .200, .010)); h = A([0, .262, .026]); skin([sphere(h, .076, 24, 16, (1.08, .95, .98)), limb(h + [0, -.022, .040], h + [0, -.026, .076], .044, .036), *[sphere(h + [s_ * .040, -.024, .022], .042, 14, 10) for s_ in (1, -1)], *[sphere(h + [s_ * .015, -.004, .102], .0105, 10, 8) for s_ in (1, -1)]], ((0, h[1] - .052, h[2] + .070), (.050, .026, .07), 1), cls="sleek")
    for s_ in (1, -1):
        put(sphere(h + [s_ * .015, -.003, .1105], .0036, 8, 6), "#5a2a48"); q = np.linspace(0, 1, 14); c = h + np.stack([s_ * (.034 + .030 * q), .056 + .066 * q, -.018 - .040 * q ** 1.5], 1); zoned(tb(c, .0125 * (1 - q) + .0015, 12), 2, "sleek")
        zoned(tb([h + [s_ * .070, .010, -.010], h + [s_ * .100, .026, -.020], h + [s_ * .122, .022, -.034]], A([.018, .015, .002]), 12, flat=.35), 1, "sleek"); put(tb([h + [s_ * .012, -.040, .1065], h + [s_ * .012, -.049, .1080]], A([.0036, .0006]), 7), "#ffffff")
    a = np.linspace(-1, 1, 15); put(tb(h + np.stack([.034 * a, -.036 + .010 * a ** 2, .1075 - .018 * a ** 2], 1), .0017, 6), "#7a3a58"); blush(h, .058, -.026, .056); eyes(T, .0400, h[1] + .012, h[2] + .0610, .0215, "#f0a020", .24, True); part(T, "head"); anchors((0, .204, .010, .054, .10), (0, h[1] + .070, h[2] + .004, .030))


def bigwings(T, at, scale, lower=True, spots=True):
    """Two pairs of butterfly wings, spread towards the viewer."""
    for s, nm in ((1, "wingL"), (-1, "wingR")):
        o = A(at) + [s * .010, 0, 0]; part(T, nm, tuple(o)); f = lambda pts: wing_outline([o + A([s * x, y, -.10 * x]) * scale for x, y in pts]); mid = lambda x, y, z=0: o + A([s * x, y, -.10 * x + z]) * scale
        up = f([(.0, .0), (.030, .070), (.090, .140), (.150, .165), (.172, .130), (.160, .080), (.125, .030), (.060, .0)]); panel(up, mid(.085, .070), .004, 0, 2, 10, veins=[up[i] for i in (10, 17, 24, 31, 38, 45)])
        if lower:
            lo = f([(.0, -.004), (.060, .000), (.115, -.010), (.128, -.050), (.105, -.088), (.090, -.135), (.074, -.092), (.036, -.060)]); panel(lo, mid(.070, -.040), .004, 1, 2, 10, veins=[lo[i] for i in (14, 22, 30, 38, 46)])
        if spots:
            for x, y, r in ((.128, .118, .017), (.120, .078, .011), (.086, -.045, .015)):
                q = sphere((0, 0, 0), r * scale, 18, 8, (1, 1, .10)); zoned((q[0] + mid(x, y, .012), q[1]), 2, "silk"); q = sphere((0, 0, 0), r * scale * .60, 16, 8, (1, 1, .14)); zoned((q[0] + mid(x, y, .0135), q[1]), 1 if y > 0 else 0, "silk"); put(sphere(mid(x - .003, y + .004, .017), r * scale * .2, 8, 6, (1, 1, .4)), "#ffffff", "glow")


@pet("butterfly")
def _():
    T = "pet"; bigwings(T, (0, .110, -.012), 1.22); part(T); s = np.linspace(0, 1, 14); c = np.stack([0 * s, .125 - .090 * s, -.006 - .018 * s], 1); skin([tb(c, .0150 * np.sin(np.clip(s * .84 + .14, 0, 1) * np.pi) ** .6 + .002, 12), sphere((0, .124, 0), .0175, 14, 10)], voxel=.0040, rounds=2, zone=2)
    for k in range(3):
        zoned(ringy(.0128 - .0012 * k, 0, .0020, 20, 6) if False else (ringy(.0128 - .0016 * k, .092 - .018 * k, .0020, 20, 6)[0] + [0, 0, -.013 - .003 * k], ringy(.01, 0, .002, 20, 6)[1]), 1, "fur")
    part(T, "tail", (0, .04, -.02)); zoned(sphere((0, .036, -.024), .005, 8, 6), 2, "fur"); M = sphere((0, .136, .002), .0175, 14, 10); part(T); locks(M, coat(M[0], zone=1), n=40, L=.018, r=.0050, flow=(0, -.6, .2), lift=.6)
    part(T, "head", (0, .142, .004)); h = A([0, .160, .010]); M = sphere(h, .0290, 20, 14, (1.12, 1, 1)); put(M, np.tile([.32, .55, .0], (len(M[0]), 1)), "fur"); smile(h, -.0105, .0280, .0050, "#5a3060", .0011); blush(h, .0195, -.008, .0200, .0048)
    for s_ in (1, -1):
        q = np.linspace(0, 1, 16); c = h + np.stack([s_ * (.010 + .030 * q ** 1.4), .022 + .050 * np.sin(q * 1.5), .006 + .010 * q], 1); zoned(tb(c, .0013, 6), 2, "fur"); put(sphere(c[-1], .0042, 10, 7), "#ffe9a0", "glow")
    eyes(T, .0135, h[1] + .003, h[2] + .0220, .0100, "#7a50c8", .30, True); part(T, "head"); anchors((0, .141, .004, .0190, .0), (0, h[1] + .025, h[2], .013))


@pet("moonpetal-sprite")
def _():
    T = "pet"; part(T); m = skin([sphere((0, .080, 0), .054, 20, 14, (1, 1.06, .95)), sphere((0, .118, .004), .040, 16, 11)] + [b for s in (1, -1) for b in (sphere((s * .024, .026, .020), .017, 12, 9, (1, 1.1, 1.2)), limb((s * .036, .108, .022), (s * .030, .078, .050), .0115, .0090))], ((0, .080, .050), (.032, .044, .03), 1), voxel=.0050, fluff=dict(n=170, L=.026, r=.0080, lift=.42, keep=lambda q: q[:, 1] > .05))
    for i in range(9):  # a collar of petals
        a = i * 2 * np.pi / 9; d = A([np.sin(a), 0, np.cos(a)]); b = A([0, .128, .004]) + d * .030; plume([b, b + d * .022 + [0, -.004, 0], b + d * .038 + [0, -.022, 0]], .0135, 2, 1, up=(d[0] * .3, 1, d[2] * .3), n=10)
    put(sphere((0, .080, .062), .0115, 14, 10), "#fff0b0", "glow")
    part(T, "tail", (0, .060, -.045)); s = np.linspace(0, 1, 22); c = np.stack([.05 * np.sin(s * 3.2), .060 - .075 * s + .10 * s ** 3, -.045 - .095 * s], 1); skin([tb(c, .008 + .021 * np.sin(np.clip(s * .9 + .04, 0, 1) * np.pi), 14)], (c[-1], .04, 1), voxel=.0052, fluff=dict(n=70, L=.034, r=.0085, flow=(0, .2, -1), lift=.35)); put(sphere(c[-1] + [0, .006, -.012], .0085, 12, 8), "#fff0b0", "glow")
    bigwings(T, (0, .115, -.030), .86, True, True); part(T, "head", (0, .145, .006)); h = A([0, .188, .014]); skin([sphere(h, .056, 22, 15, (1.14, .92, .96)), limb(h + [0, -.014, .036], h + [0, -.016, .052], .022, .0135)] + [sphere(h + [s_ * .034, -.018, .014], .031, 14, 10) for s_ in (1, -1)], ((0, h[1] - .022, h[2] + .050), (.044, .022, .04), 1), voxel=.0050); nose(h + [0, -.010, .0655], .0048, "#c86a9a"); smile(h, -.020, .0625, .0062, "#8a4a70", .0013); blush(h, .042, -.018, .042, .0095, "#ff9ad0"); eyes(T, .0310, h[1] + .006, h[2] + .0430, .0185, "#40b8c8", .28, True)
    for s_, nm in ((1, "earL"), (-1, "earR")):  # ears like leaves
        o = h + [s_ * .042, .026, -.006]; part(T, nm, tuple(o)); k = np.linspace(0, 1, 14); c = o + np.stack([s_ * .105 * k, .050 * np.sin(k * 2.0), -.022 * k], 1); up = np.tile([0, .25, 1.], (14, 1)); skin([tb(c, .005 + .021 * np.sin(np.clip(k * .88 + .08, 0, 1) * np.pi) ** .9, 14, flat=.36, up=up), sphere(c[0], .012, 10, 8)], (c[-1], .040, 2), voxel=.0048, rounds=2); put(tb(c[2:-1] + [0, 0, .0052], (.003 + .013 * np.sin(np.clip(k * .88 + .08, 0, 1) * np.pi))[2:-1], 10, flat=.28, up=up[2:-1]), "#ffc0dc", "blush")
    part(T, "head")
    for s_ in (1, -1):
        q = np.linspace(0, 1, 18); c = h + np.stack([s_ * (.014 + .040 * q ** 1.3), .044 + .070 * np.sin(q * 1.7), .010 + .020 * q], 1); zoned(tb(c, .0020 - .0008 * q, 7), 2, "fur"); put(sphere(c[-1], .0082, 12, 8), "#fff0b0", "glow")
        for i in range(4, 17, 2):
            zoned(tb([c[i], c[i] + [s_ * .008, .006, .002]], A([.0014, .0004]), 5), 2, "fur"); zoned(tb([c[i], c[i] + [-s_ * .006, .008, .002]], A([.0014, .0004]), 5), 2, "fur")
    anchors((0, .140, .006, .034, .05), (0, h[1] + .050, h[2], .022))


# ---------------------------------------------------------------- collars and crowns: made for a neck (or head) of radius 1 at the origin
CHARMS = {}


def charm(id):
    def keep(f):
        CHARMS[id] = f
        return f
    return keep


def band(th=.13, wid=1.8, zone=0, cls="sleek"):
    a = np.linspace(0, 2 * np.pi, 56, endpoint=False); c = np.stack([np.sin(a), 0 * a, np.cos(a)], 1) * 1.06; zoned(tb(c, th, 10, True, flat=1 / wid, up=c), zone, cls)


@charm("bell-collar")
def _():
    part("pet"); band(); put(sphere((0, -.36, 1.18), .27, 20, 14), GOLD, "gold"); put((ringy(.272, 0, .030, 30, 7)[0] + [0, -.36, 1.18], ringy(.2, 0, .03, 30, 7)[1]), "#c08a28", "gold"); put(sphere((0, -.50, 1.40), .050, 10, 7), "#4a3010"); put((ringy(.075, 0, .026, 18, 6)[0][:, [0, 2, 1]] + [0, -.08, 1.20], ringy(.1, 0, .02, 18, 6)[1][:, ::-1]), GOLD, "gold")


def ribbon_bow(at, w, zone=0, tails=True, cls="silk2"):
    at = A(at, float)
    for s in (1, -1):
        k = np.linspace(0, 1, 26); a = k * 2 * np.pi; c = np.stack([s * w * .50 * (1 - np.cos(a)) , w * .30 * np.sin(a) * (.25 + .75 * (1 - np.cos(a)) / 2), w * .10 * (1 - np.cos(a))], 1); q = tb(c, w * .16, 8, True, flat=.14, up=np.tile([0, 0, 1.], (26, 1))); 
        # a loop is a broad band standing towards the viewer
        W = w * .26; P = np.concatenate([c + [0, 0, -W * .5], c + [0, 0, W * .5]]); n = 26; i = np.arange(n); j = (i + 1) % n; F = np.concatenate([np.stack([i, j, j + n], 1), np.stack([i, j + n, i + n], 1)]); zoned((np.r_[P + at, P + at], np.r_[F, F[:, ::-1] + 2 * n]), zone, cls); f = solid(np.c_[c[:, 0], c[:, 1]] * .97, w * .10); zoned((f[0] + at, f[1]), zone, cls, .92)
        if tails:
            k = np.linspace(0, 1, 12); c = np.stack([s * w * (.05 + .42 * k), -w * .95 * k ** .9, w * (.06 + .05 * np.sin(k * 5))], 1); zoned(tb(c + at, w * (.10 + .10 * k), 8, flat=.18, up=np.tile([0, 0, 1.], (12, 1))), zone, cls)
    zoned(sphere(at + [0, 0, w * .10], w * .17, 14, 10, (1, 1.1, .8)), zone, cls, .9)


@charm("ribbon-bow")
def _():
    part("pet"); band(.10, 2.2, cls="silk2"); ribbon_bow((0, -.10, 1.16), 1.05)


@charm("pearl-strand")
def _():
    part("pet")
    for i in range(22):
        a = i * 2 * np.pi / 22; put(sphere((np.sin(a) * 1.10, -.10 * max(0, np.cos(a)), np.cos(a) * 1.10), .145 + .035 * max(0, np.cos(a)), 14, 10), "#fff6ee", "pearl")
    zoned(solid(heart2d(.25), .10)[0:2] if False else (solid(heart2d(.25), .10)[0] + [0, -.42, 1.26], solid(heart2d(.25), .10)[1]), 0, "gem")


@charm("bandana")
def _():
    part("pet"); band(.12, 2.0, cls="silk2"); u = np.linspace(-1, 1, 25); v = np.linspace(0, 1, 14); U, V = np.meshgrid(u, v, indexing="ij"); a = U * 1.15 * (1 - V * .94); r = 1.12 + .16 * np.sin(V * 2.4) + .05 * np.cos(U * 9) * V * (1 - V); P = np.stack([np.sin(a) * r, .06 - 1.05 * V * (1 - .0 * U ** 2), np.cos(a) * r], -1).reshape(-1, 3); g = grid_tris(25, 14); zoned((np.r_[P, P * [1, 1, .985]], np.r_[g, g[:, ::-1] + len(P)]), 0, "silk2")
    for i, (x, y) in enumerate(((-.48, -.16), (0, -.20), (.48, -.16), (-.24, -.44), (.24, -.44), (0, -.68))):
        r = 1.12 + .16 * np.sin((.06 - y) / 1.05 * 2.4) + .03; a = x / 1.1; put((lambda q: (q[0] * [1, 1, .3] + [np.sin(a) * r, y, np.cos(a) * r], q[1]))(sphere((0, 0, 0), .075, 12, 8)), "#fffaf4")


@charm("daisy-chain")
def _():
    part("pet"); a = np.linspace(0, 2 * np.pi, 60, endpoint=False); put(tb(np.stack([np.sin(a) * 1.08, .04 * np.sin(a * 9), np.cos(a) * 1.08], 1), .050, 7, True), "#6fae62")
    for i in range(11):
        b = i * 2 * np.pi / 11; o = A([np.sin(b) * 1.14, 0, np.cos(b) * 1.14]); d = A([np.sin(b), 0, np.cos(b)]); sd = A([np.cos(b), 0, -np.sin(b)])
        for k in range(8):
            t = k * np.pi / 4; e = sd * np.cos(t) + A([0, 1, 0]) * np.sin(t); q = limb(o + e * .09 + d * .04, o + e * .23 + d * .02, .070, .080, 4); zoned(q, 0, "sleek")
        put(sphere(o + d * .07, .095, 12, 8), "#ffc93a")


@charm("bow-tie")
def _():
    part("pet"); band(.08, 2.0, cls="silk2"); ribbon_bow((0, -.05, 1.14), .92, tails=False); put(sphere((0, -.05, 1.36), .075, 12, 8), GOLD, "gold")


@charm("tiny-crown")
def _():
    part("top"); a = np.linspace(0, 2 * np.pi, 48, endpoint=False); P = lambda y, r: np.stack([np.sin(a) * r, 0 * a + y, np.cos(a) * r], 1); put(tb(P(.06, .92), .085, 8, True), GOLD, "gold"); put(tb(P(.30, .95), .045, 8, True), GOLD, "gold")
    for i in range(8):
        b = i * 2 * np.pi / 8; q = A([np.sin(b), 0, np.cos(b)]); hh = 1.02 if i % 2 == 0 else .74; put(tb([q * .94 + [0, .10, 0], q * 1.00 + [0, hh * .6, 0], q * 1.08 + [0, hh, 0]], A([.105, .070, .025]), 8), GOLD, "gold"); m = sphere(q * 1.08 + [0, hh + .05, 0], .105, 12, 8); (zoned(m, 0, "gem") if i % 2 == 0 else put(m, "#fff6ee", "pearl")); zoned(sphere(q * 1.0 + [0, .18, 0], .068, 10, 7), 0, "gem")


@charm("head-bow")
def _():
    part("top"); ribbon_bow((0, .30, .10), 1.05, tails=False); put(sphere((0, .30, .30), .11, 12, 8), "#fff6ee", "pearl")


# ---------------------------------------------------------------- writing the files
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "public", "assets", "pets")


def export(name, extras):
    """Same layout as the toys (props.export), one creature per file, with its anchors on the root node."""
    os.makedirs(OUT, exist_ok=True); was = props.OUT; props.OUT = OUT; props.export(name); props.OUT = was
    src, dst = f"{OUT}/{name}-things.glb", f"{OUT}/{name}.glb"; raw = open(src, "rb").read(); n = struct.unpack("<I", raw[12:16])[0]; j = json.loads(raw[20:20 + n]); rest = raw[20 + n:]
    for i in j["scenes"][0]["nodes"]:
        j["nodes"][i]["extras"] = {**j["nodes"][i].get("extras", {}), **extras}
    js = json.dumps(j).encode(); js += b" " * (-len(js) % 4); open(dst, "wb").write(struct.pack("<4sII", b"glTF", 2, 20 + len(js) + len(rest)) + struct.pack("<I4s", len(js), b"JSON") + js + rest); os.remove(src)


if __name__ == "__main__":
    want = sys.argv[1:]
    for n, f in {**PETS, **{f"charm-{k}": v for k, v in CHARMS.items()}}.items():
        if want and n not in want:
            continue
        THINGS.clear(); ANCHORS.clear(); f(); export(n, dict(ANCHORS))
