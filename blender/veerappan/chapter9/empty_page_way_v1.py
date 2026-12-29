"""IX S08, the empty page: a short way for the camera (Mac, 30 Dec 2026). From the open book close to the little dots, along them, then straight down the page until only empty lines are left.
  blender -b CH09_S08_empty-page_v3.blend -y --python empty_page_way_v1.py -- <out.blend|look> A=40 B=100 S=0 down=.02 up=.015 turn=.35 t=1,110,204,324
A, B = pictures of the old path (start, close to the dots); down = metres down the page, up = metres higher, turn = how far the look turns to the old last picture (0..1), tilt = degrees the look goes down the page, side = metres to the right"""
import bpy, sys, os, numpy as np
from mathutils import Quaternion, Vector
from bpy_extras.object_utils import world_to_camera_view as wcv
out, *R = sys.argv[sys.argv.index("--") + 1:]; P = dict(r.split("=") for r in R); g = lambda k, d: float(P.get(k, d)); sc = bpy.context.scene; cam = sc.camera; N = 324
if out == "look":
    for o in sc.objects: print("[obj]", o.name, o.type, [round(v, 3) for v in o.dimensions], len(o.data.vertices) if o.type == "MESH" else "", [m.name for m in getattr(o.data, "materials", []) if m][:3], "hidden" if o.hide_render else "")
    sys.exit()
def at(f): sc.frame_set(int(f)); m = cam.matrix_world; return m.translation.copy(), m.to_quaternion(), cam.data.lens, cam.data.dof.focus_distance, cam.data.dof.aperture_fstop
a, b, e = at(g("A", 40)), at(g("B", 100)), at(449); dg = bpy.context.evaluated_depsgraph_get()
q = [a[1]]
for r in (b[1], e[1]): q.append(-r if q[-1].dot(r) < 0 else r)
dn = q[1] @ Vector((0, -1, 0)); dn.z = 0; dn.normalize(); rt = q[1] @ Vector((1, 0, 0)); rt.z = 0; rt.normalize()
cq = q[1].slerp(q[2], g("turn", 0)) @ Quaternion((1, 0, 0), -np.radians(g("tilt", 14))); cp = b[0] + dn * g("down", .02) + rt * g("side", 0) + Vector((0, 0, g("up", .015)))
def dist(p, r):
    h, l, *_ = sc.ray_cast(dg, p, r @ Vector((0, 0, -1))); return (l - p).length if h else b[3]
T = [float(x) for x in P.get("t", "1,110,204,324").split(",")]; sm = lambda x: x * x * x * (x * (6 * x - 15) + 10); K = []; soft = g("soft", .5)
fb, fc = dist(b[0], q[1]), dist(cp, cq)
for f in range(1, N + 1):
    u = np.clip((f - T[0]) / (T[1] - T[0]), 0, 1); w = np.clip((f - T[1] + g("over", 20)) / (T[2] - T[1] + g("over", 20)), 0, 1); u = soft * sm(u) + (1 - soft) * (u * u * (3 - 2 * u)); w = soft * sm(w) + (1 - soft) * (w * w * (3 - 2 * w))
    p = a[0].lerp(b[0], u) + (cp - b[0]) * w; r = q[0].slerp(q[1], u).slerp(cq, w) if w > 0 else q[0].slerp(q[1], u); fd = (a[3] * (1 - u) + b[3] * u) * (1 - w) + fc * w; K.append([*p, *r, a[2] * (1 - u) + b[2] * u, fd, (a[4] * (1 - u) + b[4] * u)])
K = np.array(K); cam.animation_data_clear(); cam.data.animation_data_clear(); cam.data.dof.focus_object = None; cam.rotation_mode = "QUATERNION"
for i, k in enumerate(K):
    cam.location = k[:3]; cam.rotation_quaternion = k[3:7]; cam.data.lens = k[7]; cam.data.dof.focus_distance = k[8]; cam.data.dof.aperture_fstop = k[9]
    for o, n in ((cam, "location"), (cam, "rotation_quaternion"), (cam.data, "lens"), (cam.data, "dof.focus_distance"), (cam.data, "dof.aperture_fstop")): o.keyframe_insert(n, frame=i + 1)
for h in (cam, cam.data):
    for l in h.animation_data.action.layers:
        for s in l.strips:
            for bg in s.channelbags:
                for c in bg.fcurves:
                    for p in c.keyframe_points: p.interpolation = "LINEAR"
sc.frame_end = N
print("[way] A-B %.1f cm, B-C %.1f cm, sharp at %.3f -> %.3f -> %.3f" % ((a[0] - b[0]).length * 100, (cp - b[0]).length * 100, a[3], b[3], fc)); sc.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=out, relative_remap=True, compress=True)
