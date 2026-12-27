"""A scene in another length: the camera and everything that moves by keys keep their path, only the clock changes (Mac, 28 Dec 2026). Saves a new file, never over the old one.
blender -b in.blend -y --python retime_scene_v1.py -- <new.blend> <new frames> <new:old,new:old,...> [real=NAME] [poses=1,97,449]
  the pairs say which old picture is on screen at which new picture; between them the pace changes softly. 1:1,576:384 = everything 1.5 times slower
  real=NAME   this material/object keeps its real speed (water rings), only its start moves along
  poses=a,b,c the camera goes softly straight from old place a to b to c (a shorter way); then the pairs count 0..100 along that way"""
import bpy, sys, os
import numpy as np
from mathutils import Quaternion
out, N, M, *R = sys.argv[sys.argv.index("--") + 1:]; N = int(N); O = dict(r.split("=") for r in R); assert not os.path.exists(out), "exists: " + out
sc = bpy.context.scene; cam = sc.camera; n0 = sc.frame_start; assert n0 == 1 and not cam.parent and not cam.constraints
xs, ys = np.array([[float(v) for v in p.split(":")] for p in M.split(",")]).T; f = np.arange(1, N + 1.)
def pchip(xs, ys, x):      # soft, never goes backwards
    h = np.diff(xs); d = np.diff(ys) / h; m = np.zeros(len(xs)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(d)):
        if d[i - 1] * d[i] > 0: w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    k = np.clip(np.searchsorted(xs, x, "right") - 1, 0, len(d) - 1); t = (x - xs[k]) / h[k]
    return ys[k] * (1 + 2 * t) * (1 - t) ** 2 + m[k] * h[k] * t * (1 - t) ** 2 + ys[k + 1] * t * t * (3 - 2 * t) + m[k + 1] * h[k] * t * t * (t - 1)
src = pchip(xs, ys, f); assert (np.diff(src) > -1e-9).all(), "time runs backwards"
def curves(h):
    a = h.animation_data.action if h.animation_data else None; sl = h.animation_data.action_slot if a else None
    return [c for l in a.layers for s in l.strips for b in s.channelbags if b.slot == sl for c in b.fcurves] if a else []
def write(c, v, mode="LINEAR"):
    kp = c.keyframe_points; kp.clear(); kp.add(N); kp.foreach_set("co", np.stack([f, v], 1).ravel())
    for p in kp: p.interpolation = mode
    c.update()
for g in list(bpy.data.materials) + list(bpy.data.node_groups):
    t = getattr(g, "node_tree", g)
    for n in (t.nodes if t else []):
        if n.bl_idname in ("GeometryNodeInputSceneTime",) or (n.bl_idname in ("ShaderNodeTexImage", "GeometryNodeImageTexture") and getattr(n, "image", None) and n.image.source in ("MOVIE", "SEQUENCE")): print("[retime] LOOK: has its own clock:", g.name, n.name)
H = [h for k in ("objects", "cameras", "lights", "materials", "node_groups", "worlds", "shape_keys", "scenes", "curves", "meshes") for o in getattr(bpy.data, k) for h in (o, getattr(o, "node_tree", None)) if h and h.animation_data]; seen = set()
if "poses" in O:
    P = [int(x) for x in O["poses"].split(",")]; fo = cam.data.dof.focus_object if cam.data.dof.use_dof else None; assert not fo or not curves(fo), "the focus object moves"
    A = []
    for q in P: sc.frame_set(q); r = cam.matrix_world.to_quaternion(); r = -r if A and Quaternion(A[-1][3:7]).dot(r) < 0 else r; A.append([*cam.matrix_world.translation, *r, cam.data.lens, cam.data.dof.focus_distance, cam.data.dof.aperture_fstop])
    A = np.array(A); u = src / 100; seg = np.linalg.norm(np.diff(A[:, :3], axis=0), axis=1); z = np.concatenate([[0], np.cumsum(seg)]) / seg.sum()
    def cr(col):      # one soft curve through the places
        m = np.gradient(A[:, col], z) if len(z) > 2 else np.full(2, A[1, col] - A[0, col]); k = np.clip(np.searchsorted(z, u, "right") - 1, 0, len(z) - 2); h = z[k + 1] - z[k]; t = (u - z[k]) / h; a, b = A[k, col], A[k + 1, col]
        return a * (1 + 2 * t) * (1 - t) ** 2 + m[k] * h * t * (1 - t) ** 2 + b * t * t * (3 - 2 * t) + m[k + 1] * h * t * t * (t - 1)
    Z = np.stack([cr(i) for i in range(A.shape[1])], 1); Z[:, 3:7] /= np.linalg.norm(Z[:, 3:7], axis=1, keepdims=True)
    cam.animation_data_clear(); cam.data.animation_data_clear(); cam.rotation_mode = "QUATERNION"; H = [h for h in H if h not in (cam, cam.data)]
    for i in range(N):
        cam.location = Z[i, :3]; cam.rotation_quaternion = Z[i, 3:7]; cam.data.lens = Z[i, 7]; cam.data.dof.focus_distance = Z[i, 8]; cam.data.dof.aperture_fstop = Z[i, 9]
        for o, k in ((cam, "location"), (cam, "rotation_quaternion"), (cam.data, "lens"), (cam.data, "dof.focus_distance"), (cam.data, "dof.aperture_fstop")): o.keyframe_insert(k, frame=i + 1)
    for h in (cam, cam.data):
        for c in curves(h):
            for p in c.keyframe_points: p.interpolation = "LINEAR"
    if H: print("[retime] LOOK: other moving things stay on their own clock:", [h.name for h in H])
else:
    for h in H:
        a = h.animation_data.action
        if h.animation_data.drivers: print("[retime] LOOK: driver on", h.name)
        if not a or (a, h.animation_data.action_slot.handle) in seen: continue
        seen.add((a, h.animation_data.action_slot.handle)); cs = curves(h); real = O.get("real") and O["real"] in (h.name, next((m.name for m in bpy.data.materials if m.node_tree == h), None))
        for c in cs:
            if real:      # real speed: the moment where the value is 0 moves along, the pace stays
                o0, o1 = c.keyframe_points[0].co, c.keyframe_points[-1].co; k = (o1.y - o0.y) / (o1.x - o0.x); z = np.interp(o0.x - o0.y / k, src, f); write(c, (f - z) * k); print(f"[retime] real speed: {O['real']}, its start is now at picture {z:.0f}"); continue
            step = c.data_path.startswith("hide") or all(p.interpolation == "CONSTANT" for p in c.keyframe_points); write(c, np.array([c.evaluate(round(s) if step else s) for s in src]), "CONSTANT" if step else "LINEAR")
        q = sorted((c for c in cs if c.data_path == "rotation_quaternion"), key=lambda c: c.array_index)
        if len(q) == 4:
            w = np.array([[p.co.y for p in c.keyframe_points] for c in q]); w /= np.linalg.norm(w, axis=0)
            for c, v in zip(q, w): write(c, v)
        print("[retime]", h.name, len(cs), "curves")
sc.frame_end = N; sc.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=out, relative_remap=True, compress=True); print("[retime] saved", os.path.basename(out), N)
