"""3 small faults found by looking at 42 waiting close-ups in full size (30 Dec):
  TAGS    office_v1's files (VI S23, VIII S30): the paper tags were taller than their own file and cut through the cover of the next one. Now each stays inside its file's height, just in front of the covers
  AERIAL  the television of the Ending (S07): the aerial's foot hung 2 cm above a slope of the housing. Now it stands on the flat top, tilted like the top
  blender -b OLD.blend -y --python small_faults_30dec.py -- <out.blend> TAGS|AERIAL"""
import bpy, sys, math
import numpy as np
from mathutils import Matrix, Vector
out, what = sys.argv[sys.argv.index("--") + 1:][:2]
if what == "TAGS":
    n = 0
    for me in bpy.data.meshes:
        if not me.name.startswith("ACV_file_") or not me.users: continue
        names = [m.name if m else "" for m in me.materials]; co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); by = {}
        for p in me.polygons: by.setdefault(p.material_index, set()).update(p.vertices)
        t = sorted(by.get(3, ())); c = sorted(by.get(0, ()))
        if not t: continue
        assert len(t) == 8 and len(c) == 16, (me.name, len(t), len(c), names); T, C = co[t], co[c]; z = C[:, 2].max(); h = min(.055, z * .90); old = (T[:, 2].min(), T[:, 2].max()); y = C[:, 1].min() - .0014
        up = T[:, 2] > T[:, 2].mean(); fr = np.array([T[k, 1] < T[up == up[k], 1].mean() for k in range(8)]); T[:, 2] = np.where(up, z * .5 + h / 2, z * .5 - h / 2); T[:, 1] = np.where(fr, y - .0004, y + .0004); co[t] = T; me.vertices.foreach_set("co", co.ravel()); me.update(); n += 1; print("FIX", me.name, "file", round(z, 4), "tag was", [round(float(q), 4) for q in old], "now", round(z * .5 - h / 2, 4), round(z * .5 + h / 2, 4), names[3])
    assert n
else:
    O = bpy.data.objects; M = Matrix.Translation((.16, .14, 1.0478)) @ Matrix.Rotation(math.atan(.0066 / .1), 4, "Y") @ Matrix.Translation((-.16, -.04, -1.052))
    for k in ("ACV_tv_aerial_foot", "ACV_tv_aerial-1", "ACV_tv_aerial1"): assert not O[k].parent and not O[k].animation_data; O[k].matrix_world = M @ O[k].matrix_world
    bpy.context.view_layer.update(); print("FIX foot", [round(v, 4) for v in O["ACV_tv_aerial_foot"].matrix_world.translation])
bpy.ops.wm.save_as_mainfile(filepath=out, compress=False); print("SAVED", out)
