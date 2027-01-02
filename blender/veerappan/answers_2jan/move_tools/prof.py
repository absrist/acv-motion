import bpy, math
from mathutils import Vector
root = next(o for o in bpy.data.objects if o.name.startswith("ACV_car_root")); body = next(o for o in root.children_recursive if o.name.startswith("ACV_car_body")); M = root.matrix_world.inverted() @ body.matrix_world; I = M.inverted(); R = I.to_3x3()
bb = [M @ Vector(c) for c in body.bound_box]; print("[prof] box", [round(min(b[i] for b in bb), 2) for i in range(3)], [round(max(b[i] for b in bb), 2) for i in range(3)])
def at(y, th, xc=-1.15, zc=.55):
    d = Vector((-math.cos(math.radians(th)), 0, math.sin(math.radians(th)))); P = Vector((xc, y, zc)) + d * 4; ok, p, n, _ = body.ray_cast(I @ P, (R @ -d).normalized())
    return (round((M @ p).x, 3), round((M @ p).z, 3)) if ok else None
for y in (0, .25, .45, .55, .62, .70): print("[prof] y", y, {t: at(y, t) for t in range(-20, 100, 10)})
for o in root.children_recursive: print("[prof]", o.name, o.type, [round(v, 2) for v in (root.matrix_world.inverted() @ o.matrix_world).translation])
