"""What comes nearest to the lens, and when? No rendering, only rays: about 5 s a scene (PC, 27 Dec 2026). Look at that frame at full size: flat stones, leaves like paper and hard edges show there first.
  blender -b scene.blend -y --python close_check_v1.py -- [name]
Prints: CLOSE name  most near stuff at frame N: share of the picture, nearest distance (object), focus distance | start | end"""
import bpy, os, sys
from collections import Counter
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import camera_speed_scene as Q
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; n = a[0] if a else os.path.basename(bpy.data.filepath)[:-6]
Q.hide_soft(); sc = bpy.context.scene; cam = sc.camera; dg = bpy.context.evaluated_depsgraph_get(); NX, NY, W, H = 26, 15, 1920, 1080; R = []; end = int(sc.get("hold", 0)) or sc.frame_end
for f in sorted({1, *range(1, end + 1, max(1, end // 24)), end}):
    sc.frame_set(f); M = cam.matrix_world.copy(); s = cam.data.sensor_width / cam.data.lens / 2; D = []
    for i in range(NX):
        for j in range(NY):
            x, y = (i + .5) / NX * 2 - 1, 1 - (j + .5) / NY * 2; d = (M.to_3x3() @ Vector((x * s, y * s * H / W, -1))).normalized(); hit, loc, no, ix, ob, _ = sc.ray_cast(dg, M.translation + d * cam.data.clip_start, d); D.append(((loc - M.translation).length if hit else 1e9, ob.name if hit else ""))
    d = sorted(D); fd = (sc.objects["cam_focus"].matrix_world.translation - M.translation).length if "cam_focus" in sc.objects else d[len(d) // 2][0]; near = [x for x in D if x[0] < .30 * min(fd, 40)]
    R.append((len(near) / len(D), f, d[0][0], Counter(x[1] for x in near).most_common(1)[0][0] if near else d[0][1], fd))
b = max(R); e0, e1 = R[0], R[-1]
print("CLOSE %-10s most near stuff at frame %3d: %3.0f%% of the picture, nearest %.2f m (%s), focus at %.1f m | start %3.0f%% %.2f m | end %3.0f%% %.2f m" % (n, b[1], b[0] * 100, b[2], b[3][:26], b[4], e0[0] * 100, e0[2], e1[0] * 100, e1[2]), flush=True)
