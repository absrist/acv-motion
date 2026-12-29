"""CH12 G, the road before sunrise (30 Dec): the white side line had a 35 cm gap right beside the player, so it looked like a strip of tape cut off. The gaps near the camera (y -3 to 24) are closed, the far ones stay (worn paint).
  blender -b CH12_G_road-before-sunrise_v3.blend -y --python road_line_30dec.py -- <out.blend>"""
import bpy, sys, numpy as np
L = []
for o in bpy.data.objects:
    if o.name.startswith("ACV_dash_edge"):
        v = np.array([tuple(o.matrix_world @ q.co) for q in o.data.vertices]); L.append((v[:, 1].min(), v[:, 1].max(), o))
L.sort(key=lambda r: r[0]); n = 0
for (a0, a1, a), (b0, b1, b) in zip(L, L[1:]):
    if -3.5 < a1 < 24 and b0 - a1 < .5:
        assert b.data.users == 1; inv = b.matrix_world.inverted()
        for q in b.data.vertices:
            w = b.matrix_world @ q.co
            if abs(w.y - b0) < 1e-3: w.y = a1; q.co = inv @ w
        b.data.update(); n += 1; print("FIX", b.name, "began", round(b0, 3), "now", round(a1, 3))
assert n >= 5; bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index("--") + 1], compress=False, copy=True); print("SAVED, not packed:", [i.name for i in bpy.data.images if i.source == "FILE" and i.filepath and not i.packed_file][:3])
