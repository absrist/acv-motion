import bpy, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
scn = bpy.context.scene; cam = scn.camera; dg = bpy.context.evaluated_depsgraph_get()
C = cam.matrix_world.translation.copy(); ter = bpy.data.objects["ACV_terrain"]; mi = ter.matrix_world.inverted()
def gz(x, y):
    ok, loc, n, i = ter.ray_cast(mi @ Vector((x, y, 5000)), (mi.to_3x3() @ Vector((0, 0, -1))).normalized(), depsgraph=dg)
    return (ter.matrix_world @ loc).z if ok else None
def seen(p):
    v = p - C; dist = v.length; h, loc, n, i, ob, m = scn.ray_cast(dg, C, v.normalized(), distance=dist - 3.0)
    return not h
fwd = (Vector((-600, -1700, 0)) - C); fwd.z = 0; fwd.normalize(); lef = Vector((-fwd.y, fwd.x, 0))
import os
LIFT = float(os.environ.get('WS_LIFT', '0'))   # the word raised over the roofs by this many m
res = []
for along in range(180, 620, 20):
    for side in range(-300, 301, 20):
        b = C + fwd * along + lef * side; z = gz(b.x, b.y)
        if z is None: continue
        f = Vector((C.x - b.x, C.y - b.y, 0)).normalized(); r = Vector((-f.y, f.x, 0))   # the word's right, as the camera sees it
        half = 30.0; ok = 0; tot = 0; vis = []
        for s in (-1.0, -0.5, 0.0, 0.5, 1.0):
            for hgt in (2.0 + LIFT, 9.0 + LIFT, 16.0 + LIFT):
                p = Vector((b.x, b.y, z + hgt)) + r * (s * half); tot += 1
                cv = world_to_camera_view(scn, cam, p)
                if 0.03 < cv.x < 0.97 and 0.05 < cv.y < 0.95 and seen(p): ok += 1
        if ok >= tot - 1:
            cv = world_to_camera_view(scn, cam, Vector((b.x, b.y, z)))
            res.append((along, side, round(b.x), round(b.y), round(z, 1), round(cv.x * 960), round((1 - cv.y) * 540), ok))
for r_ in res: print("SPOT", r_)
print("N", len(res))
