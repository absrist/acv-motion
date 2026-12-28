# what_is_there.py: which object fills a spot of the picture?  blender -b scene.blend -y --python what_is_there.py -- FRAME x y [x y ...]     x, y = parts of the picture (0 to 1, y from the top)
# sends a ray from the camera through the point and names the first 4 things it meets, with their material and distance (29 Dec)
import bpy, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; sc = bpy.context.scene; cam = sc.camera; sc.frame_set(int(a[0])); dg = bpy.context.evaluated_depsgraph_get(); fr = [cam.matrix_world @ v for v in cam.data.view_frame(scene=sc)]; tr, br, bl, tl = fr; o0 = cam.matrix_world.translation
for x, y in zip(map(float, a[1::2]), map(float, a[2::2])):
    p = tl + (tr - tl) * x + (bl - tl) * y; d = (p - o0).normalized(); o = o0.copy(); out = []
    for _ in range(4):
        hit, loc, n, i, ob, m = sc.ray_cast(dg, o, d)
        if not hit: out.append("sky"); break
        me = ob.data; mi = me.polygons[i].material_index if ob.type == "MESH" and i < len(me.polygons) else 0; mt = me.materials[mi].name if ob.type == "MESH" and mi < len(me.materials) and me.materials[mi] else "-"; out.append("%s (%s, %.2f m)" % (ob.name, mt, (loc - o0).length)); o = loc + d * .002
    print("[there] picture %s, %.2f %.2f: " % (a[0], x, y) + " > ".join(out))
