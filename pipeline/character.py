"""Exports character.glb (body, head, eyes, lashes, teeth on the shared rig) and the face
make-up masks. Run through build.py."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.interpolate import interp1d
from scipy.ndimage import gaussian_filter1d

from gltfio import Mesh, join, normals, write_glb
from mhbase import (almond, BASE_VT, BI, BONE_NAMES, COV, EYE_C, EYE_R, MOUTH_C, SKIN, V, VM, both, district, district_eye, eye_growth, head_morphs, shape_morphs,
                    smooth, target, triangles)

# front-projection window used by the face shader: x in [-W/2, W/2], y in [Y0, Y0+H]
FACE = {"w": 0.24, "y0": 1.50, "h": 0.24}


def subset(tri):
    ids, inv = np.unique(tri, return_inverse=True)
    return ids, inv.reshape(tri.shape)


def _inside_mouth(tri):
    """Vertices tucked behind the closed lips, found by looking from the front."""
    from scipy.spatial import cKDTree
    c = V[tri]
    dy = c[:, :, 1] - MOUTH_C[1]
    near = (np.hypot(c[:, :, 0] / 0.040, dy / np.where(dy > 0, 0.017, 0.032)) < 1).all(1) & (c[:, :, 2] > -0.02).all(1)
    c = c[near]
    b = np.array([(i, j, 12 - i - j) for i in range(13) for j in range(13 - i)]) / 12
    q = np.einsum("bk,tkd->tbd", b, c).reshape(-1, 3)
    tree = cKDTree(q[:, :2])
    out = np.zeros(len(V), bool)
    for i in np.unique(tri[near]):
        hit = tree.query_ball_point(V[i, :2], 0.0009)
        out[i] = q[hit, 2].max() > V[i, 2] + (0.0022 if V[i, 1] > MOUTH_C[1] - 0.009 else 0.016)
    # a vertex surrounded by lining is lining too
    a, b = np.unique(np.sort(np.concatenate([tri[near][:, [0, 1]], tri[near][:, [1, 2]], tri[near][:, [2, 0]]]), 1), axis=0).T
    for _ in range(2):
        hit, deg = np.zeros(len(V)), np.zeros(len(V))
        for i, j in ((a, b), (b, a)):
            np.add.at(hit, i, out[j]); np.add.at(deg, i, 1)
        out |= hit > 0.55 * np.maximum(deg, 1)
    return out


def build_mesh():
    tri, _ = triangles("body")
    n_all = normals(V, tri)
    headness = SKIN[:, BI["head"]] + SKIN[:, BI["neck"]]
    is_head = headness[tri].mean(1) > 0.5
    D, SM, HM = almond(V, district(V)), shape_morphs(), head_morphs()
    out = []
    for name, sel, extra in (("body", ~is_head, {}), ("face", is_head, HM)):
        ids, t = subset(tri[sel])
        mo = {"district": D[ids], **{k: d[ids] for k, d in SM.items()}, **{k: d[ids] for k, d in extra.items()}}
        cov = COV[ids].copy()
        if name == "face":
            cov[_inside_mouth(tri[sel])[ids], 1] = -1.0  # the skin shader paints these as the mouth's lining
        out.append(Mesh(name, V[ids], t, SKIN[ids], n=n_all[ids], material=name, attrs={"cov": cov}, morphs=mo))
    out += [eye(s, HM) for s in "lr"]
    out.append(lashes(HM))
    out.append(teeth())
    return out


def teeth():
    """A single clean, softly curved upper row, set well behind the lips."""
    u, v = np.meshgrid(np.linspace(-1, 1, 25), np.linspace(0, 1, 6), indexing="ij")
    x = 0.0150 * u
    p = np.stack([x, MOUTH_C[1] + 0.0085 - 0.0072 * v + 0.0016 * u ** 2, MOUTH_C[2] - 0.0115 - 0.012 * u ** 2 - 0.0008 * v], -1).reshape(-1, 3)
    from geom import grid_tris
    return Mesh("teeth", p, grid_tris(25, 6)[:, ::-1], "head", material="teeth", morphs={"district": district(p)})


def eye(s, HM):
    """Smooth ellipsoid with planar UVs (0,0 = pupil) for the iris shader."""
    g = VM[f"helper-{s}-eye"]
    c, half = EYE_C[s], np.ptp(V[g], axis=0) / 2
    nu, nv = 32, 14
    a, b = np.meshgrid(np.linspace(0, 2 * np.pi, nu, endpoint=False), np.linspace(0, 1.75, nv), indexing="ij")
    d = np.stack([np.sin(b) * np.cos(a), np.sin(b) * np.sin(a), np.cos(b)], -1).reshape(-1, 3)
    p = c + d * half
    idx = np.arange(nu * nv).reshape(nu, nv)
    i, j = np.meshgrid(np.arange(nu), np.arange(nv - 1), indexing="ij")
    q = np.stack([idx[i, j], idx[i, j + 1], idx[(i + 1) % nu, j + 1], idx[(i + 1) % nu, j]], -1).reshape(-1, 4)
    t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    m = {"district": district_eye(p, s)}
    m["f_eyeSize"] = (p - c) * eye_growth(0.6 * both("eyes/{}-eye-scale-incr"))
    return Mesh(f"eye_{s}", p, t, "head", uv=(p - c)[:, :2] / EYE_R, n=d, material="eye", morphs=m)


def _lid(ids, xs):
    """Lid contour sampled at normalised x (-1 inner .. 1 outer) for the left eye."""
    p = V[ids]
    p = p[np.argsort(p[:, 0])]
    u = np.linspace(-1, 1, len(p)) * 0 + 2 * (p[:, 0] - p[0, 0]) / np.ptp(p[:, 0]) - 1
    f = interp1d(u, p, axis=0, kind="linear")
    q = f(np.linspace(-1, 1, 80))
    q = gaussian_filter1d(q, 3, axis=0, mode="nearest")
    return interp1d(np.linspace(-1, 1, 80), q, axis=0)(xs)


def lashes(HM):
    up = np.r_[14742:14750, 14760:14763]
    lo = np.r_[14751:14760]
    c = EYE_C["l"]
    P, T, off = [], [], 0

    def add(p, t):
        nonlocal off
        P.append(p); T.append(np.asarray(t) + off); off += len(p)

    def outward(p):
        d = p - c
        return d / np.linalg.norm(d, axis=1, keepdims=True)
    # liner: ribbon hugging the upper lid, thickening into a soft wing
    xs = np.linspace(-0.96, 1, 28)
    e = _lid(up, xs)
    th = (0.0013 + 0.0020 * smooth(-1, 0.9, xs))[:, None]
    o = e + outward(e) * 0.0016 + np.stack([np.zeros(28), th[:, 0], np.zeros(28)], 1)
    wing = smooth(0.8, 1, xs)[:, None]
    o += wing * np.array([0.0055, 0.0032, -0.0016])
    k = np.arange(27)
    add(np.concatenate([e + outward(e) * 0.0004 - [0, 0.0010, 0], o]), np.concatenate([np.stack([k, k + 1, k + 29], 1), np.stack([k, k + 29, k + 28], 1)]))
    # tapered lashes
    for ids, n, L0, L1, sgn in ((up, 45, 0.0052, 0.0140, 1), (lo, 0, 0.0012, 0.0024, -1)):
        for i, x in enumerate(np.linspace(-0.78 if sgn > 0 else -0.4, 0.97, n)):
            r = _lid(ids, np.array([x]))
            o = outward(r)[0]
            m3 = i % 3 - 1  # threes lean together into soft points
            ln = (L0 + (L1 - L0) * smooth(-0.8, 0.8, x)) * (1.0 if m3 == 0 else 0.80)
            lean = np.array([-m3 * 0.30, 0, 0])
            side = np.array([0.00078 if sgn > 0 else 0.00035, 0, 0])
            d0 = o * [0.3, 0.3, 1.0] + [0.25 * x + 0.1, 0.25 * sgn, 0]
            d1 = np.array([0.55 * x + 0.15, 1.1 * sgn, 0.25]) + lean
            pts = [r[0] + o * 0.0014]
            for q in range(3):
                pts.append(pts[-1] + (d0 * (1 - q / 2) + d1 * (q / 2)) / 1.1 * ln / 3)
            w = [1, 0.8, 0.45, 0.0]
            p = np.array([a + s * side * ww for a, ww in zip(pts, w) for s in (-1, 1)])
            add(p, [[2 * a, 2 * a + 1, 2 * a + 3] for a in range(3)] + [[2 * a, 2 * a + 3, 2 * a + 2] for a in range(3)])
    P, T = np.concatenate(P), np.concatenate(T)
    ids = np.r_[up, lo]
    dist = np.linalg.norm(P[:, None] - V[ids][None], axis=2)
    near = np.argsort(dist, 1)[:, :4]
    ww = 1 / (np.take_along_axis(dist, near, 1) + 5e-4) ** 2
    ww /= ww.sum(1, keepdims=True)

    def carry(d):
        return (d[ids][near] * ww[..., None]).sum(1)
    flip = np.array([-1, 1, 1])
    rise = (P - (V[ids][near] * ww[..., None]).sum(1)) * 0.65
    ms = []
    for side in "lr":
        q = P if side == "l" else P * flip
        m = {"district": almond(q, district(q)) + rise * (1 if side == "l" else flip)}  # longer, heavier lashes
        for k in ("blinkL", "blinkR", "wide", "f_eyeSize", "f_eyeTilt"):
            if k == "blinkL" and side == "r" or k == "blinkR" and side == "l":
                continue
            src = "blinkL" if k == "blinkR" else k
            d = carry(HM[src])
            if src == "blinkL":
                d = d + outward(P) * 0.0022  # the lid rolls forward, and the lashes with it
            m[k] = d if side == "l" else d * flip
        ms.append(Mesh("lashes", P if side == "l" else P * flip, T if side == "l" else T[:, ::-1], "head", material="lashes", morphs=m))
    return join("lashes", ms)


# ---------------------------------------------------------------- make-up masks
def face_masks(out, size=1024, ss=2):
    S = size * ss

    def px(x, y):
        return ((np.asarray(x) / FACE["w"] + 0.5) * S, (1 - (np.asarray(y) - FACE["y0"]) / FACE["h"]) * S)

    def poly(pts, blur=0.0):
        im = Image.new("L", (S, S), 0)
        d = ImageDraw.Draw(im)
        for q in pts:
            for sg in (1, -1):
                X, Y = px(q[:, 0] * sg, q[:, 1])
                d.polygon(list(zip(X, Y)), fill=255)
        if blur:
            im = im.filter(ImageFilter.GaussianBlur(blur / FACE["w"] * S))
        return np.asarray(im.resize((size, size), Image.LANCZOS), float) / 255
    gx, gy = np.meshgrid((np.arange(size) + 0.5) / size - 0.5, 1 - (np.arange(size) + 0.5) / size)
    X, Y = gx * FACE["w"], FACE["y0"] + gy * FACE["h"]
    AX = np.abs(X)

    # lips, traced from the vertices that MakeHuman's lip-volume targets move
    m = np.linalg.norm(target("mouth/mouth-upperlip-volume-incr"), axis=1) + np.linalg.norm(target("mouth/mouth-lowerlip-volume-incr"), axis=1)
    L = V[(m > 0.012) & (V[:, 2] > MOUTH_C[2] - 0.03)]
    hw = np.abs(L[:, 0]).max() + 0.0025
    xs = np.linspace(0, 1, 40)
    ax = np.abs(L[:, 0]) / hw
    top = np.array([L[np.abs(ax - x) < 0.14][:, 1].max() if (np.abs(ax - x) < 0.14).any() else np.nan for x in xs])
    bot = np.array([L[np.abs(ax - x) < 0.14][:, 1].min() if (np.abs(ax - x) < 0.14).any() else np.nan for x in xs])
    mid = L[ax > 0.8][:, 1].mean()
    t0, b0 = np.nanmax(top), np.nanmin(bot)
    # smooth cupid's-bow profile fitted to the measured height and width
    up = mid + (t0 - mid) * (1 - xs ** 2.4) ** 0.8 * (0.86 + 0.14 * np.sin(np.clip(xs / 0.42, 0, 1) * np.pi / 2) ** 2)
    dn = mid + (b0 - mid) * (1 - xs ** 2.6) ** 0.7
    lips = poly([np.concatenate([np.stack([xs * hw, up], 1), np.stack([xs * hw, dn], 1)[::-1]])], 0.0004)

    c = EYE_C["l"]
    u, v = (AX - c[0]) / EYE_R, (Y - c[1]) / EYE_R
    vv = v - 0.1 * u
    shadow = np.exp(-(np.maximum(np.hypot(u * 0.82, vv) - 0.42, 0) / 0.42) ** 2) * smooth(-0.05, 0.3, vv)
    wing_u, wing_v = u - 0.75, v - 0.35
    wingd = np.exp(-((wing_u / 0.5) ** 2 + ((wing_v - wing_u * 0.5) / 0.22) ** 2))
    dramatic = np.clip(np.exp(-(np.maximum(np.hypot(u * 0.72, vv) - 0.50, 0) / 0.34) ** 2) * smooth(-0.02, 0.2, vv) + wingd * 0.75, 0, 1)
    inner = smooth(0.008, 0.017, AX)
    shadow, dramatic = shadow * inner, dramatic * inner
    ring = np.exp(-(np.maximum(np.hypot(u * 0.72, v * 1.25) - 0.52, 0) / 0.09) ** 2)
    blush = np.exp(-(((AX - 0.054) / 0.020) ** 2 + ((Y - (MOUTH_C[1] + 0.026 + (AX - 0.054) * 0.5)) / 0.013) ** 2))

    def brow(y0, arch, thick, tail):
        s = np.linspace(0, 1, 40)
        bx = c[0] - 0.0195 + 0.045 * s
        by = c[1] + y0 + 0.0016 * (1 - s) ** 3 + arch * np.sin(np.clip(s / 0.62, 0, 1) * np.pi / 2) - tail * np.maximum(s - 0.55, 0) ** 1.6
        w = thick * np.minimum(1, s / 0.34 + 0.12) * (1 - s ** 2.4 * 0.93)
        return poly([np.concatenate([np.stack([bx, by + w], 1), np.stack([bx, by - w], 1)[::-1]])], 0.0006)
    soft = brow(0.0262, 0.0062, 0.0035, 0.036)
    bold = brow(0.0245, 0.0095, 0.0034, 0.060)
    rng = np.random.default_rng(7)
    fr = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(fr)
    for _ in range(150):
        x, y = rng.normal(0, 0.034), rng.normal(MOUTH_C[1] + 0.044, 0.009)
        if abs(x) > 0.07:
            continue
        a, b = px(x, y)
        r = rng.uniform(0.00035, 0.0009) / FACE["w"] * S
        d.ellipse([a - r, b - r, a + r, b + r], fill=int(rng.uniform(90, 220)))
    freckles = np.asarray(fr.filter(ImageFilter.GaussianBlur(2)).resize((size, size), Image.LANCZOS), float) / 255

    def star(x, y, r, n=4, inner=0.28, rot=0.0):
        a = np.arange(2 * n) * np.pi / n + rot
        q = np.where(np.arange(2 * n) % 2 == 0, r, r * inner)
        return np.stack([x + np.sin(a) * q, y + np.cos(a) * q], 1)
    ex, ey = c[0], c[1]
    stars = poly([star(ex + 0.031, ey - 0.012, 0.0055), star(ex + 0.022, ey - 0.0235, 0.0036), star(ex + 0.036, ey + 0.004, 0.0032),
                  star(ex + 0.010, ey - 0.027, 0.0022), star(ex + 0.041, ey - 0.0085, 0.002)], 0.0002)
    # fairy vine: a curling line of dots from the temple
    s = np.linspace(0, 1, 17)
    cx, cy = ex + 0.034 - 0.030 * s, ey + 0.016 - 0.052 * s + 0.010 * np.sin(s * 9)
    vine = poly([star(a, b, 0.0009 + 0.0016 * (i % 4 == 0), 5, 0.6) for i, (a, b) in enumerate(zip(cx + 0.006, cy))], 0.0002)
    hx, hy = ex + 0.028, ey - 0.022
    a = np.linspace(0, 2 * np.pi, 60)
    heart = np.stack([hx + 0.0062 * np.sin(a) ** 3, hy + 0.0004 * (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a))], 1)
    hearts = poly([heart], 0.0002)
    hearts[:, : size // 2] = 0

    def save(name, r, g, b):
        im = np.stack([r, g, b], -1)
        Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save(f"{out}/{name}.webp", quality=92, method=5)
    save("face_a", lips, shadow, dramatic)
    save("face_b", soft, bold, blush)
    save("face_c", freckles, stars, vine)
    # second make-up bag: butterfly wings, crystals, a moon crown and frost, plus where a second shadow, highlighter and lip centre go
    def dot(x, y, r):
        a = np.linspace(0, 2 * np.pi, 18)[:-1]
        return np.stack([x + np.cos(a) * r, y + np.sin(a) * r], 1)

    def wing(cx, cy, ln, wd, ang, cut=0.0):
        t = np.linspace(0, 1, 26)
        w = wd * np.sin(np.pi * t ** 0.62) * (1 + 0.10 * np.sin(t * 22))
        q = np.concatenate([np.stack([t * ln, w], 1), np.stack([t * ln, -w * 0.8], 1)[::-1]])
        q = (q - [ln / 2, 0]) * (1 - cut) + [ln / 2, 0]
        return np.stack([cx + q[:, 0] * np.cos(ang) - q[:, 1] * np.sin(ang), cy + q[:, 0] * np.sin(ang) + q[:, 1] * np.cos(ang)], 1)
    parts = [(ex + 0.016, ey + 0.010, 0.038, 0.0085, 0.62), (ex + 0.020, ey + 0.001, 0.027, 0.0066, 0.02), (ex + 0.017, ey - 0.009, 0.028, 0.0062, -0.72)]
    butterfly = np.clip(poly([wing(*q) for q in parts], 0.0004) - 0.62 * poly([wing(*q, cut=0.42) for q in parts], 0.0007), 0, 1)
    butterfly = np.maximum(butterfly, poly([dot(ex + 0.030, ey - 0.030, 0.0013), dot(ex + 0.025, ey - 0.035, 0.0009), dot(ex + 0.046, ey + 0.004, 0.0011)], 0.0002))
    th = np.radians(np.linspace(-152, -22, 9))
    crystals = poly([star(ex + 0.0235 * np.cos(t), ey - 0.003 + 0.0225 * np.sin(t), 0.0021 + 0.0017 * k / 8, 4, 0.62) for k, t in enumerate(th)]
                    + [star(ex + 0.030, ey + 0.004 + 0.0085 * k, 0.0040 - 0.0008 * k, 4, 0.62) for k in range(3)], 0.0001)
    a = np.linspace(-2.25, 2.25, 40)
    my = ey + 0.046
    moon = np.clip(poly([dot(0, my, 0.0098)], 0.0002) - poly([dot(0, my + 0.0050, 0.0088)], 0.0002), 0, 1)
    moon = np.maximum(moon, poly([star(0, my + 0.0065, 0.0036)] + [star(0.0165 + 0.011 * k, my - 0.001 - 0.0014 * k * k, 0.0030 - 0.0005 * k) for k in range(4)] + [dot(0.011 + 0.011 * k, my - 0.0006 - 0.0014 * k * k, 0.0007) for k in range(4)], 0.0002))

    def flake(x, y, r):
        out = []
        for k in range(6):
            t = k * np.pi / 3
            d1, n1 = np.array([np.sin(t), np.cos(t)]), np.array([np.cos(t), -np.sin(t)])
            w = r * 0.075
            o = np.array([x, y])
            out.append(np.array([o - n1 * w, o + n1 * w, o + d1 * r + n1 * w * 0.6, o + d1 * r - n1 * w * 0.6]))
            for sg in (1, -1):
                b, e = o + d1 * r * 0.55, o + d1 * r * 0.85 + n1 * sg * r * 0.28
                out.append(np.array([b - d1 * w, b + d1 * w, e + d1 * w * 0.6, e - d1 * w * 0.6]))
        return out
    frost = poly(flake(ex + 0.033, ey - 0.008, 0.0085) + flake(ex + 0.020, ey - 0.026, 0.0055) + flake(ex + 0.040, ey + 0.010, 0.0050) + [dot(ex + q, ey + w, 0.0009) for q, w in ((0.027, -0.020), (0.012, -0.029), (0.043, 0.000), (0.030, 0.006), (0.036, -0.021))], 0.00015)
    outer = smooth(0.0, 0.85, u + 0.25 * v)
    cheekbone = np.exp(-(((AX - 0.055) / 0.017) ** 2 + ((Y - (MOUTH_C[1] + 0.041 + (AX - 0.055) * 0.55)) / 0.0062) ** 2))
    bridge = np.exp(-(X / 0.0036) ** 2) * smooth(MOUTH_C[1] + 0.030, MOUTH_C[1] + 0.040, Y) * smooth(c[1] + 0.012, c[1] - 0.004, Y)
    cupid = np.exp(-((X / 0.0055) ** 2 + ((Y - (t0 + 0.0026)) / 0.0020) ** 2))
    corner = np.exp(-(((AX - (c[0] - 0.019)) / 0.0045) ** 2 + ((Y - c[1] + 0.001) / 0.0045) ** 2))
    glow = np.clip(cheekbone + bridge * 0.7 + cupid * 0.8 + corner * 0.8, 0, 1)
    middle = np.exp(-((X / (hw * 0.46)) ** 2 + ((Y - (t0 + b0) / 2) / ((t0 - b0) * 0.30)) ** 2) ** 1.5)
    save("face_d", hearts, ring, frost)
    save("face_e", butterfly, crystals, moon)
    save("face_f", outer, glow, middle)


def build(out):
    face_masks(out)
    return write_glb(f"{out}/character.glb", build_mesh(), {"face": FACE, "mouth": [0.0, float(MOUTH_C[1])]})
