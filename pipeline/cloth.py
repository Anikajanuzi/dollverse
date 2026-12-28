"""Cloth simulation (Blender) for garments: gathers, folds and drape are the result of
real fabric falling on the doll, then baked into the mesh."""
import os

import numpy as np

_scene = {}


def _bpy():
    """Blender prints progress straight to fd 1; keep the build log readable."""
    import bpy
    if not _scene:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        _scene["ok"] = True
    return bpy


def _object(bpy, name, P, T):
    m = bpy.data.meshes.new(name)
    m.from_pydata([tuple(q) for q in np.asarray(P, float)[:, [0, 2, 1]] * [1, -1, 1]], [], [tuple(map(int, t)) for t in T])
    m.update()
    o = bpy.data.objects.new(name, m)
    bpy.context.scene.collection.objects.link(o)
    return o


def subdivide(A, T, n=1):
    """Midpoint subdivision of every per-vertex column."""
    for _ in range(n):
        e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1)
        u, inv = np.unique(e, axis=0, return_inverse=True)
        inv = inv.ravel()
        k, m = len(A), len(T)
        A = np.concatenate([A, (A[u[:, 0]] + A[u[:, 1]]) / 2])
        ab, bc, ca = inv[:m] + k, inv[m:2 * m] + k, inv[2 * m:] + k
        a, b, c = T.T
        T = np.concatenate([np.stack(x, 1) for x in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca))])
    return A, T


def simulate(P, T, pin, solids=(), extra=0.0, pressure=0.0, gravity=1.0, frames=36, stiff=12.0, bend=0.15, mass=0.18, gap=0.004, quality=6, self_hit=False, damp=2.0):
    """Drape P,T over `solids` [(points, triangles)]. pin: 0..1 per vertex.
    extra: how much larger the pattern is cut than the surface it is sewn to (gathers)."""
    bpy = _bpy()
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc.gravity = (0, 0, -9.81 * gravity)
    for i, (sp, st) in enumerate(solids):
        o = _object(bpy, f"solid{i}", sp, st)
        o.modifiers.new("c", "COLLISION")
        o.collision.thickness_outer = gap
        o.collision.cloth_friction = 6
    o = _object(bpy, "cloth", P, T)
    g = o.vertex_groups.new(name="pin")
    for i in np.where(np.asarray(pin) > 0.01)[0]:
        g.add([int(i)], float(pin[i]), "REPLACE")
    md = o.modifiers.new("cloth", "CLOTH")
    s = md.settings
    s.quality, s.mass, s.air_damping = quality, mass, damp
    s.tension_stiffness = s.compression_stiffness = stiff
    s.shear_stiffness, s.bending_stiffness = stiff * 0.4, bend
    s.vertex_group_mass, s.shrink_min = "pin", -extra
    if pressure:
        s.use_pressure, s.uniform_pressure_force = True, pressure
    c = md.collision_settings
    c.distance_min, c.collision_quality = gap, 3
    c.use_self_collision, c.self_distance_min = self_hit, 0.003
    sc.frame_start, sc.frame_end = 1, frames
    md.point_cache.frame_start, md.point_cache.frame_end = 1, frames
    for f in range(1, frames + 1):
        sc.frame_set(f)
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    q = np.empty(len(P) * 3)
    ev.data.vertices.foreach_get("co", q)
    q = q.reshape(-1, 3)[:, [0, 2, 1]] * [1, 1, -1]
    if not np.isfinite(q).all() or np.abs(q - P).max() > 0.6:
        raise RuntimeError("cloth simulation exploded")
    return q


def soften(P, T, n=2, hold=None):
    """Shrink-free smoothing: keeps folds, removes simulation jitter."""
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    e = np.unique(np.sort(e, 1), axis=0)
    a, b = np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]]
    d = np.maximum(np.bincount(a, minlength=len(P)), 1)[:, None]
    free = 1.0 if hold is None else (1 - np.asarray(hold, float))[:, None]
    P = P.copy()
    for _ in range(n):
        for k in (0.55, -0.57):
            s = np.zeros_like(P)
            np.add.at(s, a, P[b])
            P += (s / d - P) * k * free
    return P
