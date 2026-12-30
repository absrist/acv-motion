# calm_leaves.py -- OUT.blend [most degrees a picture=42]: small leaves (ACV_leaf_scrap0 to 15) that spin faster get their whole roll scaled down; they still end flat (a whole number of half turns)
import bpy, sys, math
a = sys.argv[sys.argv.index("--") + 1:]; MOST = math.radians(float(a[1]) if len(a) > 1 else 42); n = 0
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if not o.name.startswith("ACV_leaf_scrap") or o.name.endswith("hero") or not o.animation_data: continue
    c = [k for la in o.animation_data.action.layers for st in la.strips for cb in st.channelbags for k in cb.fcurves if k.data_path == "rotation_euler" and k.array_index == 0][0]
    K = c.keyframe_points; v = [p.co[1] for p in K]; st = max(abs(q - p) for p, q in zip(v, v[1:])); tot = v[-1] - v[0]
    if st <= MOST: continue
    new = max(1, math.floor(tot * MOST / st / math.pi)) * math.pi; f = new / tot
    for p, x in zip(K, v): nv = v[0] + (x - v[0]) * f; d = nv - x; p.co[1] = nv; p.handle_left[1] += d; p.handle_right[1] += d
    c.update(); n += 1; print("CALM %s turns %.1f -> %.1f, fastest %.0f -> %.0f deg a picture" % (o.name, tot / 6.2832, new / 6.2832, math.degrees(st), math.degrees(st * f)))
print("CALM leaves changed", n); bpy.ops.wm.save_as_mainfile(filepath=a[0], compress=False, copy=True)
