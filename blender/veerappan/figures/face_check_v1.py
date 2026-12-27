"""Is a face turned to the camera? (PC, 27 Dec 2026. User, 18:12: "Also make the faces turn away from camera, so that we avoid showing the faces.")
Every figure of people3d.py carries the attribute "noface" = the plain front of the head. For every figure and frame: how much of that front does the camera see (its own hair, shoulders and hat counted, other people, doors and mist not), how far is the face turned away (0 = straight into the lens, 180 = we see the back of the head), how big is the head in a 1080p picture.
    blender -b <file.blend> -y --python face_check_v1.py -- [every n-th frame, default 24] [first] [last]
TURN = turned away less than 112 degrees, more than 12 % of the front visible and the head taller than 14 pixels."""
import bpy, sys, math
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; sc = bpy.context.scene; ST = int(A[0]) if A else 24; F0 = int(A[1]) if len(A) > 1 else sc.frame_start; F1 = int(A[2]) if len(A) > 2 else sc.frame_end; fr = sorted(set(list(range(F0, F1 + 1, ST)) + [F1])); rs = np.random.RandomState(1); best = {}; bad = lambda v, a, h: v > 12 and a < 112 and h > 14
men = [o for o in bpy.data.objects if o.type == "MESH" and o.data.attributes.get("noface") and not o.hide_render]; cache = {}
for o in men:
    w = np.empty(len(o.data.vertices), np.float32); o.data.attributes["noface"].data.foreach_get("value", w); ix = np.where(w > .6)[0]; a = np.empty(len(w) * 3, np.float32); o.data.vertices.foreach_get("co", a); a = a.reshape(-1, 3)
    if len(ix): c = a[ix].mean(0); near = np.where((w < .05) & (a[:, 2] > a[ix, 2].min() + .03 * (a[ix, 2].max() - a[ix, 2].min())) & (np.linalg.norm(a - c, axis=1) < 1.35 * np.linalg.norm(a[ix] - c, axis=1).max()))[0]
    cache[o.name] = (rs.choice(ix, min(70, len(ix)), replace=False), len(w), rs.choice(near, min(70, len(near)), replace=False) if len(near) else None) if len(ix) else None      # the front of the head, and the hair behind it
for f in fr:
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cam = sc.camera; C = cam.matrix_world.translation
    for o in men:
        if not cache[o.name] or o.hide_render or o.hide_viewport or any(c.hide_render for c in o.users_collection): continue
        e = o.evaluated_get(dg); me = e.data; ix, n, hx = cache[o.name]
        if len(me.vertices) != n: continue      # a modifier changed the number of points
        M = e.matrix_world; Mi = M.inverted(); P = [me.vertices[int(i)].co.copy() for i in ix]; W = [M @ p for p in P]; mid = sum(W, Vector()) / len(W); q = w2c(sc, cam, mid); inside = q.z > 0 and -.03 < q.x < 1.03 and -.03 < q.y < 1.03
        if not inside: continue
        hair = sum(((M @ me.vertices[int(i)].co) for i in hx), Vector()) / len(hx) if hx is not None else mid; face = (mid - hair); face.z = 0; face = face.normalized()      # from the hair to the front: where he looks
        if face.length < .1: continue
        to = (C - mid).normalized(); ang = math.degrees(math.acos(max(-1, min(1, face.dot(to))))); Cl = Mi @ C; seen = 0
        for p in P:
            d = p - Cl; L = d.length; hit, loc, _, _ = e.ray_cast(Cl, d / L, distance=L + .01); seen += (not hit) or (loc - p).length < .006
        hs = .235 / max(.1, (mid - C).length) * cam.data.lens / 36 * 1920 if cam.data.type != "ORTHO" else 0; v = 100 * seen / len(P); b = best.get(o.name)
        if not b or bad(v, ang, hs) * hs * v > bad(*b[:3]) * b[2] * b[0] or (not bad(*b[:3]) and (180 - ang) * hs > (180 - b[1]) * b[2]): best[o.name] = (v, ang, hs, f, q.x, 1 - q.y)
print(f"[face] {bpy.data.filepath.split('/')[-1].split(chr(92))[-1]}: {len(men)} figures, frames {fr[0]}-{fr[-1]} every {ST}")
for k, (v, a, h, f, x, y) in sorted(best.items(), key=lambda t: -t[1][0] * t[1][2]): print(f"[face]   {'TURN' if bad(v, a, h) else 'ok  '} {k:34s} front seen {v:3.0f} %  turned away {a:3.0f} deg  head {h:4.0f} px  worst at frame {f:4d}  at {x * 1920:.0f},{y * 1080:.0f}")
