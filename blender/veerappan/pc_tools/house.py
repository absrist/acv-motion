import bpy
from mathutils import Vector
sc = bpy.context.scene; tag = bpy.data.filepath.replace("\\", "/").split("/")[-1][:12]
def curves(ac): return [c for l in ac.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
for coll in (bpy.data.objects, bpy.data.lights, bpy.data.materials):
    for o in coll:
        for y in (o, getattr(o, "node_tree", None)):
            ad = getattr(y, "animation_data", None) if y else None
            if ad and ad.action and not o.name.startswith("cam"):
                for c in curves(ad.action):
                    ch = [f for f in range(1, sc.frame_end) if abs(c.evaluate(f + 1) - c.evaluate(f)) > 1e-4]
                    if ch: print("[h]", tag, o.name, c.data_path[-40:], c.array_index, "moves", ch[0], "to", ch[-1], len(ch), "value", round(c.evaluate(1), 3), round(c.evaluate(sc.frame_end), 3))
for o in bpy.data.objects:
    if o.type == "MESH" and any(w in o.name.lower() for w in ("step", "door", "plinth", "floor", "verand", "deck", "wall")) and "forest" not in o.name:
        b = [o.matrix_world @ Vector(c) for c in o.bound_box]; print("[h]", tag, "BOX", o.name, [round(min(q[i] for q in b), 2) for i in range(3)], [round(max(q[i] for q in b), 2) for i in range(3)], "hidden" if o.hide_render else "")
last = None
for f in range(1, sc.frame_end + 1):
    sc.frame_set(f); p = sc.camera.matrix_world.translation.copy()
    if last and (p - last).length > .5: print("[h]", tag, "camera JUMPS at", f, [round(v, 2) for v in last], [round(v, 2) for v in p])
    if f % 88 == 1: print("[h]", tag, "cam", f, [round(v, 2) for v in p], "lens", round(sc.camera.data.lens, 1))
    last = p
