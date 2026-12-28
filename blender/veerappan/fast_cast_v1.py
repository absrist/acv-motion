"""Rays into a scene, fast also with 100,000 plants (Mac, 28 Dec 2026). scene.ray_cast asks every plant for every ray: 15 minutes instead of 1 in the tea hills.
Here the list of all things is made once; for a ray only those are asked whose ball lies on its way, the nearest first. The same answer as scene.ray_cast (tested in close_check_v1).
  R = Caster(); R.frame(f); hit distance, name = R.ray(origin, direction, longest)      (nothing hit: 1e9, "")"""
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
MOVES = {"ARMATURE", "MESH_DEFORM", "LATTICE", "HOOK", "MESH_CACHE", "MESH_SEQUENCE_CACHE", "SURFACE_DEFORM", "CLOTH", "NODES", "SHRINKWRAP", "DISPLACE", "WAVE", "CAST", "SIMPLE_DEFORM", "BUILD", "CURVE", "SOFT_BODY"}
def tree(me):
    bm = bmesh.new(); bm.from_mesh(me); t = BVHTree.FromBMesh(bm); bm.free(); return t
def ball(me):
    n = len(me.vertices)
    if not n: return None
    v = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); c = (v.min(0) + v.max(0)) / 2; return c, float(np.sqrt(((v - c) ** 2).sum(1).max()))
class Caster:
    def __init__(s):
        s.sc = bpy.context.scene; s.T, s.B = {}, {}; a, b = s.sc.frame_start, s.sc.frame_end; s.dg = bpy.context.evaluated_depsgraph_get(); K = []
        s.free = {o.name for o in bpy.data.objects if (o.data and getattr(o.data, "shape_keys", None)) or any(m.type in MOVES and m.show_viewport for m in o.modifiers)}
        for f in (b, (a + b) // 2, a): s.sc.frame_set(f); s.scatter(); K.append(s.MM)
        s.still = all(len(k) == len(K[0]) and bool(np.allclose(k, K[0], atol=1e-5)) for k in K)
    def scatter(s):                                 # everything that is set out by instances (plants, stones, bricks): place of each, shape of each kind
        N, M, s.G = [], [], {}
        for i in s.dg.object_instances:
            if i.is_instance and i.show_self and i.object.type == "MESH" and i.object.data:
                o = i.object; k = "i:" + o.name + ":" + o.data.name + ":%d" % len(o.data.vertices)
                if k not in s.G: s.G[k] = []; s.shape(k, o)
                s.G[k].append(len(N)); N.append((k, o.name)); M.append([x for r in i.matrix_world for x in r])
        s.N = N; s.MM = np.array(M, np.float64).reshape(-1, 4, 4); s.sway = {k for k, l in s.G.items() if N[l[0]][1] in s.free}; s.G = {k: np.array(l) for k, l in s.G.items()}; s.SC, s.SR = np.zeros((len(N), 3)), np.zeros(len(N)); [s.place(k) for k in s.G]
    def shape(s, k, o):
        if k in s.B and o.name not in s.free: return
        s.B[k] = ball(o.data); s.T[k] = tree(o.data) if s.B[k] and len(o.data.polygons) else None
    def place(s, k):                                # balls of all things of 1 kind
        l = s.G[k]
        if s.T[k] is None: s.SR[l] = -1; s.SC[l] = 1e12; return
        c, r = s.B[k]; m = s.MM[l]; s.SC[l] = m[:, :3, :3] @ c + m[:, :3, 3]; s.SR[l] = r * np.sqrt((m[:, :3, :3] ** 2).sum(1)).max(1)
    def swaying(s):                                 # plants that move in the wind stand still in place but not in shape
        todo = set(s.sway)
        for i in s.dg.object_instances:
            if not todo: break
            if i.is_instance and i.show_self and i.object.name in s.free and i.object.type == "MESH":
                k = "i:" + i.object.name + ":" + i.object.data.name + ":%d" % len(i.object.data.vertices)
                if k in todo: todo.discard(k); s.shape(k, i.object); s.place(k)
        return not todo
    def frame(s, f):
        s.sc.frame_set(f); out = []
        if not s.still or (s.sway and not s.swaying()): s.scatter()
        for q in s.sc.objects:
            if q.type not in {"MESH", "CURVE", "FONT", "SURFACE"} or not q.visible_get(): continue
            o = q.evaluated_get(s.dg); k = "o:" + o.name; M = o.matrix_world.copy()
            if o.name in s.free: s.T[k] = o; P = [Vector(x) for x in o.bound_box]; c = sum(P, Vector()) / 8; r = max((x - c).length for x in P); out.append((M @ c, r * max(abs(x) for x in M.to_scale()), M, k, o.name)); continue
            if k not in s.B:
                me = o.to_mesh(); s.B[k] = ball(me) if me else None; s.T[k] = tree(me) if s.B[k] and len(me.polygons) else None; o.to_mesh_clear()
            if s.T[k] is not None: c, r = s.B[k]; out.append((M @ Vector(c.tolist()), r * max(abs(x) for x in M.to_scale()), M, s.T[k], o.name))
        s.A = out; s.W = (None, None); s.C = np.vstack([s.SC, np.array([o[0] for o in out], np.float64).reshape(-1, 3)]).astype(np.float32); s.R = np.concatenate([s.SR, np.array([o[1] for o in out])]); s.R = np.where(s.R < 0, 0, s.R * 1.001 + .003).astype(np.float32); s.I = {}      # balls a little larger: rounding never loses a hit
    def now(s, T):                                  # people and cloth: their shape of this moment, made only when a ray comes near
        if not isinstance(T, str): return T
        if not isinstance(s.T[T], BVHTree): o = s.T[T]; me = o.to_mesh(); s.T[T] = tree(me); o.to_mesh_clear()
        return s.T[T]
    def ray(s, o, d, far=1e9):
        d = d.normalized(); w = (round(o.x, 4), round(o.y, 4), round(o.z, 4)) if far < 100 else None      # a short ray: only what is near this place, looked up once
        if w is not None and s.W[0] != (w, far): L = s.C - np.array(o, np.float32); s.W = ((w, far), np.where((L ** 2).sum(1) < np.maximum(0, s.R + far + .01) ** 2)[0])
        z = s.W[1] if w is not None else None; Cz, Rz = (s.C, s.R) if z is None else (s.C[z], s.R[z]); L = Cz - np.array(o, np.float32); t = L @ np.array(d, np.float32); h = Rz * Rz - (np.einsum("ij,ij->i", L, L) - t * t); q = np.where((h > 0) & (t + Rz > 0) & (t - Rz < far))[0]; best, name = far, ""
        h, t = h[q], t[q]; q = q if z is None else z[q]
        if not len(q): return 1e9, ""
        e = np.maximum(0, t - np.sqrt(h))
        for j in np.argsort(e):
            if e[j] >= best: break
            k = int(q[j]); m = k - len(s.N)
            if m >= 0: _, _, M, T, nm = s.A[m]; T = s.now(T)
            else: key, nm = s.N[k]; T = s.T[key]; M = Matrix(s.MM[k].tolist())
            V = s.I.get(k) or s.I.setdefault(k, (M.inverted_safe(), M)); lo = V[0] @ o; ld = (V[0].to_3x3() @ d).normalized(); loc = T.ray_cast(lo, ld)[0]
            if loc is not None:
                l = (M @ loc - o).length
                if l < best: best, name = l, nm
        return (best, name) if name else (1e9, "")
