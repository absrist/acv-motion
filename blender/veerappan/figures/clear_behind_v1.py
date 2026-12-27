"""A man's outline stands free: moves the far trees that seem to grow out of his head to the side (PC, 27 Dec 2026).
    blender -b <scene.blend> -y --python clear_behind_v1.py -- <out.blend> <root of the man, e.g. ACV_veerappan> <frame,frame,...>
Looks from the camera past his head (above it and a little to both sides); every scattered tree that is hit behind him and nearer than FAR metres is moved. The trees are points of a scatter object (geometry nodes): the point is moved, never deleted, so all other trees keep their number and their shape.
Env: UP = how far above the head to look in metres (.9), SIDE = to both sides (.16), FAR = 32, MOVE = "x,y" in metres added to the point (default: 60 m behind the camera, out of the picture), DRY=1 only says what it finds."""
import bpy, sys, os
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; OUT, WHO, FR = a[0], a[1], [int(x) for x in a[2].split(",")]; E = lambda k, d: float(os.environ.get(k, d)); UP, SIDE, FAR = E("UP", .9), E("SIDE", .16), E("FAR", 32); s = bpy.context.scene; v = bpy.data.objects[WHO]; own = {v.name} | {c.name for c in v.children_recursive}; hits = {}
for f in FR:
    s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); C = s.camera.matrix_world.translation.copy(); top = v.matrix_world.translation + Vector((0, 0, float(v.get("height") or 1.75))); far = (top - C).length; side = (top - C).cross(Vector((0, 0, 1))).normalized(); ahead = (top - C).normalized()
    for i in range(-4, 5):
        for j in range(1, 10):
            d = (top + side * (SIDE * i / 4) + Vector((0, 0, UP * j / 9)) - C).normalized(); o = C.copy()
            for _ in range(40):
                ok, loc, _n, face, ob, M = s.ray_cast(dg, o, d)
                if not ok: break
                o = loc + d * .002; r = (loc - C).length
                if ob.name in own or r < far + .4 or any(k in ob.name.lower() for k in ("ground", "earth", "sky", "air", "mist", "haze", "terrain", "floor")): continue
                k = (ob.name, round(M.translation.x, 2), round(M.translation.y, 2)); hits.setdefault(k, []).append((f, round(r, 1)))
                if r > FAR: break
for k, h in sorted(hits.items(), key=lambda x: x[1][0][1]): print("[clear]", k, "rays", len(h), "frames", sorted({x[0] for x in h}), "at", min(x[1] for x in h), "m")
near = [k for k, h in hits.items() if min(x[1] for x in h) <= FAR]; mv = os.environ.get("MOVE"); mv = Vector([float(x) for x in mv.split(",")] + [0]) if mv else Vector((-ahead.x, -ahead.y, 0)).normalized() * 60
if os.environ.get("DRY") != "1":
    for k in near:
        best = None
        for ob in bpy.data.objects:
            if ob.type != "MESH" or not any(m.type == "NODES" for m in ob.modifiers): continue
            for p in ob.data.vertices:
                w = ob.matrix_world @ p.co; q = ((w.x - k[1]) ** 2 + (w.y - k[2]) ** 2) ** .5
                if best is None or q < best[0]: best = (q, ob, p)
        if best is None or best[0] > .05: print("[clear] no point found for", k, best and best[0]); continue
        _, ob, p = best; p.co = ob.matrix_world.inverted() @ (ob.matrix_world @ p.co + mv); print("[clear] moved", k, "point", p.index, "of", ob.name, "by", [round(x, 1) for x in mv])
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("[clear] saved", OUT)
