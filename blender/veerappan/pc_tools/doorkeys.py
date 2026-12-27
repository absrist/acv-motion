import bpy
from mathutils import Vector
sc = bpy.context.scene; print("[d] frames", sc.frame_start, sc.frame_end, "exp", sc.view_settings.exposure, sc.view_settings.look)
def curves(ad): return [c for l in ad.action.layers for s in l.strips for b in s.channelbags for c in b.fcurves] if ad and ad.action else []
for o in bpy.data.objects:
    cs = curves(o.animation_data)
    if cs and any(w in o.name.lower() for w in ("door", "ambulance", "van", "cam")):
        for c in cs:
            v = [k.co[1] for k in c.keyframe_points]
            if max(v) - min(v) > 1e-4:
                # where does it really move
                mv = [f for f in range(1, sc.frame_end) if abs(c.evaluate(f + 1) - c.evaluate(f)) > 2e-3]
                print("[d]", o.name, c.data_path, c.array_index, len(v), "keys, from", round(c.evaluate(1), 3), "to", round(c.evaluate(sc.frame_end), 3), "moves in", (mv[0], mv[-1], len(mv)) if mv else "tiny only", "ranges", [(a, b) for a, b in zip([m for i, m in enumerate(mv) if i == 0 or m - mv[i - 1] > 3], [m for i, m in enumerate(mv) if i == len(mv) - 1 or mv[i + 1] - m > 3])][:8])
for f in (1, 380, 440, 470, 500, 516):
    sc.frame_set(f)
    for o in bpy.data.objects:
        if "door" in o.name.lower() and o.parent and o.animation_data: print("[d]", f, o.name, "rot z", round(o.rotation_euler.z, 3), "at", [round(v, 2) for v in o.matrix_world.translation])
print("[d] children", [(o.name, o.type) for o in bpy.data.objects if any(w in o.name.lower() for w in ("oxy", "bottle", "stretch", "bed", "seat", "dome", "pillow", "wheelbox", "blanket"))][:60])
for o in bpy.data.objects:
    if o.type == "LIGHT": print("[d] LIGHT", o.name, o.data.type, round(o.data.energy, 2), [round(v, 2) for v in o.matrix_world.translation], [round(c, 2) for c in o.data.color])
