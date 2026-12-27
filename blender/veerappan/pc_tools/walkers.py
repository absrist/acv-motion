"""who walks in this scene, and how large he gets: blender -b x.blend -y --python walkers.py"""
import bpy, os
from bpy_extras.object_utils import world_to_camera_view as wv
from mathutils import Vector
sc = bpy.context.scene; nm = os.path.basename(bpy.data.filepath)[:-6]; roots = [o for o in bpy.data.objects if "kind" in o.keys() and "height" in o.keys()]; big = {}
F = list(range(sc.frame_start, sc.frame_end + 1, max(1, (sc.frame_end - sc.frame_start) // 24)))
for f in F:
    sc.frame_set(f)
    for r in roots:
        if r.hide_render: continue
        a, b = r.matrix_world.translation.copy(), r.matrix_world @ Vector((0, 0, 1)) * 1; up = (r.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized() * float(r["height"]); p, q = wv(sc, sc.camera, a), wv(sc, sc.camera, a + up)
        if min(p.z, q.z) <= .05: continue
        m = wv(sc, sc.camera, a + up * .5); h = abs(p.y - q.y) * 1080
        if -.1 < m.x < 1.1 and -.3 < m.y < 1.4 and h > big.get(r.name, (0, 0))[0]: big[r.name] = (h, f)
n = 0
for r in roots:
    body = next((c for c in r.children if c.name.endswith("_body")), None); w = bool(body and body.data.shape_keys and body.data.shape_keys.animation_data and body.data.shape_keys.animation_data.action and len(body.data.shape_keys.key_blocks) > 20)
    if r.name in big: n += 1; print(f"[w] {nm:38s} {r.name:24s} {r['kind']:20s} {'WALKS' if w else 'stands':6s} {big[r.name][0]:6.0f} px at {big[r.name][1]}")
if not n: print(f"[w] {nm:38s} nobody")
