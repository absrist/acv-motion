# keys.py: every animated rotation (euler) of the open file whose value jumps by more than 90 degrees between 2 neighbouring keys. "-- fix OUT.blend" makes them continuous and saves a copy.
import bpy, sys, math
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; n = 0
def curves(act):
    if hasattr(act, "layers") and len(act.layers):
        for la in act.layers:
            for st in la.strips:
                for cb in st.channelbags: yield from cb.fcurves
    elif hasattr(act, "fcurves"): yield from act.fcurves
for act in bpy.data.actions:
    for c in curves(act):
        if "rotation_euler" not in c.data_path: continue
        k = c.keyframe_points; off = 0.0; prev = None
        for i, p in enumerate(k):
            v = p.co[1]; 
            if prev is not None:
                d = v + off - prev
                if abs(d) > math.pi / 2:
                    turn = -2 * math.pi * round(d / (2 * math.pi)); n += 1
                    print("JUMP", bpy.path.basename(bpy.data.filepath), act.name, c.data_path, c.array_index, "key", int(k[i - 1].co[0]), "->", int(p.co[0]), "by %.1f deg" % math.degrees(d), "full turn" if turn else "NOT a full turn"); off += turn
            nv = v + off; prev = nv
            if "fix" in a and off: dy = off; p.co[1] = nv; p.handle_left[1] += dy; p.handle_right[1] += dy
        if "fix" in a: c.update()
print("JUMPS", n, bpy.path.basename(bpy.data.filepath))
if "fix" in a: bpy.ops.wm.save_as_mainfile(filepath=a[a.index("fix") + 1], compress=False, copy=True); print("saved", a[a.index("fix") + 1])
