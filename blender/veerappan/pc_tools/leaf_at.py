"""Which leaf card is at this spot of the picture?  (30 Dec)  blender -b scene.blend -y --python leaf_at.py -- FRAME X Y RADIUS [FRAME X Y RADIUS ...]     X, Y, RADIUS in 1080p pixels
For every tree near the camera: the cards (pieces joined to each other) with a corner inside the circle: object, 1 polygon, distance, its box in the picture, users of the tree's mesh"""
import bpy, sys, numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; sc = bpy.context.scene; cam = sc.camera
for f, X, Y, R in zip(*[map(float, a[i::4]) for i in range(4)]):
    sc.frame_set(int(f)); bpy.context.view_layer.update(); tr, br, bl, tl = [np.array(v) for v in cam.data.view_frame(scene=sc)]; I = np.array(cam.matrix_world.inverted()); w, h = tr[0] - tl[0], tl[1] - bl[1]; found = []
    for o in bpy.data.objects:
        if o.type != "MESH" or o.hide_render or len(o.data.polygons) < 60 or not o.visible_get(): continue
        me = o.data; n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get("co", co); M = I @ np.array(o.matrix_world); p = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; z = -p[:, 2]; ok = z > .05
        if not ok.any(): continue
        z_ = np.where(ok, z, 1); q = p[:, :2] / z_[:, None] * -tl[2]; px = (q[:, 0] - tl[0]) / w * 1920; py = (tl[1] - q[:, 1]) / h * 1080; inn = np.where(ok & (np.hypot(px - X, py - Y) < R))[0]
        if not len(inn) or len(inn) > 4000: continue
        s = set(inn.tolist()); vp = {}
        for pl in me.polygons:
            for v in pl.vertices: vp.setdefault(v, []).append(pl.index)
        seen = set()
        for v in s:
            for pi in vp.get(v, ()):
                if pi in seen: continue
                st = [pi]; C = {pi}
                while st and len(C) < 40:
                    for u in me.polygons[st.pop()].vertices:
                        for g in vp[u]:
                            if g not in C: C.add(g); st.append(g)
                seen |= C; vs = sorted({u for g in C for u in me.polygons[g].vertices}); mt = me.materials[me.polygons[pi].material_index]; found.append((round(float(z[vs].min()), 1), o.name, min(C), len(C), [int(px[vs].min()), int(py[vs].min()), int(px[vs].max()), int(py[vs].max())], mt.name if mt else "-", me.users))
    print("AT", int(f), X, Y, "|", len(found), "cards")
    for r in sorted(found)[:14]: print("AT   ", *r)
