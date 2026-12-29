"""Writes the camera's whole path of a scene (place, direction, lens, sharp distance at every picture) to <out>/<scene>.npy  (Mac, 30 Dec 2026)
  blender -b scene.blend -y --python cam_dump.py -- <out folder>"""
import bpy, sys, os, numpy as np
out = sys.argv[sys.argv.index("--") + 1]; sc = bpy.context.scene; cam = sc.camera; n = sc.frame_end - sc.frame_start + 1
def curves(h):
    a = h.animation_data.action if h.animation_data else None; sl = h.animation_data.action_slot if a else None
    return {(c.data_path, c.array_index): c for l in a.layers for s in l.strips for b in s.channelbags if b.slot == sl for c in b.fcurves} if a else {}
simple = not cam.parent and not cam.constraints and not (cam.animation_data and (cam.animation_data.drivers or cam.animation_data.nla_tracks)); A = []; fo = cam.data.dof.focus_object if cam.data.dof.use_dof else None
if simple:
    K, D = curves(cam), curves(cam.data); FO = curves(fo) if fo and not fo.parent and not fo.constraints else {}; qm = cam.rotation_mode == "QUATERNION"; rp = "rotation_quaternion" if qm else "rotation_euler"
    from mathutils import Euler, Quaternion, Vector
    for f in range(sc.frame_start, sc.frame_end + 1):
        g = lambda T, h, p, i, d: T[(p, i)].evaluate(f) if (p, i) in T else d
        l = [g(K, cam, "location", i, cam.location[i]) for i in range(3)]; r = [g(K, cam, rp, i, getattr(cam, rp)[i]) for i in range(4 if qm else 3)]; q = Quaternion(r) if qm else Euler(r, cam.rotation_mode).to_quaternion(); q.normalize()
        fd = g(D, cam.data, "dof.focus_distance", 0, cam.data.dof.focus_distance)
        if fo: p = Vector([g(FO, fo, "location", i, fo.matrix_world.translation[i]) for i in range(3)]); fd = abs((q.inverted() @ (p - Vector(l))).z)
        A.append([f, *l, *q, g(D, cam.data, "lens", 0, cam.data.lens), fd])
else:
    for f in sorted({int(round(x)) for x in np.linspace(sc.frame_start, sc.frame_end, 60)}):
        sc.frame_set(f); m = cam.matrix_world; q = m.to_quaternion(); fd = cam.data.dof.focus_distance if not fo else abs((m.inverted() @ fo.matrix_world.translation).z); A.append([f, *m.translation, *q, cam.data.lens, fd])
np.save(os.path.join(out, os.path.basename(bpy.data.filepath)[:-6] + ".npy"), np.array(A)); print("[cam]", os.path.basename(bpy.data.filepath)[:-6], n, "keys" if simple else "60 moments", flush=True)
