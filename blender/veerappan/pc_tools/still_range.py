# in which frames does nothing at all move? compares every object, light, shape key and material value with the frame before.  blender -b x.blend -y --python still_range.py -- first last
import bpy, sys
a = [int(v) for v in sys.argv[sys.argv.index("--") + 1:]]; sc = bpy.context.scene; cur = []
def curves(ac): return [c for l in ac.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
used = set()
for coll in (bpy.data.objects, bpy.data.lights, bpy.data.cameras, bpy.data.materials, bpy.data.node_groups, bpy.data.shape_keys, bpy.data.worlds, bpy.data.meshes, bpy.data.armatures):
    for x in coll:
        for y in (x, getattr(x, "node_tree", None)):
            ad = getattr(y, "animation_data", None) if y else None
            if ad and ad.action: used.add(ad.action)
            if ad and ad.drivers: print("[s] DRIVERS on", x.name, len(ad.drivers))
C = [(ac.name, c) for ac in used for c in curves(ac)]; print("[s]", len(C), "curves in", len(used), "actions"); mv = {}
for n, c in C:
    v0 = c.evaluate(a[0])
    for f in range(a[0] + 1, a[1] + 1):
        v1 = c.evaluate(f)
        if abs(v1 - v0) > 1e-5: mv.setdefault(f, set()).add(n)
        v0 = v1
rng = []; 
for f in range(a[0] + 1, a[1] + 1):
    if f not in mv:
        if rng and rng[-1][1] == f - 1: rng[-1][1] = f
        else: rng.append([f, f])
print("[s] nothing moves in", [tuple(r) for r in rng if r[1] - r[0] > 3])
who = {}
for f in mv:
    for n in mv[f]: who.setdefault(n, []).append(f)
for n in sorted(who): print("[s]", n, min(who[n]), "to", max(who[n]), len(who[n]))
print("[s] volumes/vdb", len(bpy.data.volumes), "simulations", [o.name for o in bpy.data.objects if any(m.type in ("NODES", "FLUID", "CLOTH", "PARTICLE_SYSTEM") for m in o.modifiers)][:5], "seed animated", any(c.data_path == "cycles.seed" for ac in bpy.data.actions for c in curves(ac)))
