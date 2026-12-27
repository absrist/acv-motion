"""CH02_S08, the tent with him in it, version 2 of the man (PC, 27 Dec 2026). User, 27 Dec 18:12 and 18:19, about all figures: "make the faces turn away from camera, so that we avoid showing the faces", "all i see some rounded face": his head keeps its real outline now and looks away from us, a little bowed over his palms; his fingers are straight. Everything else is the approved scene.
    blender -b ../renders/CH02_S08_tent-in-white_v1.blend -y --python tent_namaste_v2.py -- <out.blend>
Env: HT = head turned (degrees to his left, -34), NOD = head down (8)"""
import sys, os, bpy, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import people3d as PP
OUT = sys.argv[sys.argv.index("--") + 1]; E = lambda k, d: float(os.environ.get(k, d)); D = bpy.data
old = D.objects["ACV_white_elder"]; at = old.location.copy(); act = old.animation_data.action; bodies = list(old.children); homes = {c for c in D.collections if any(b.name in c.objects for b in bodies)}; print("[tent] old man", old.name, [round(v, 3) for v in at], "height", old.get("height"), "in", [c.name for c in homes])
for o in bodies + [old]: o.name = "OLD_" + o.name
f = PP.person("ACV_white_elder", "elder-namaste", 1.68); f.location = at; PP.head_turn(f, E("HT", -34), E("NOD", 8)); PP.look(f, "white"); f.animation_data_create(); f.animation_data.action = act      # the same breathing as before
if hasattr(act, "slots") and len(act.slots): f.animation_data.action_slot = act.slots[0]
for c in homes:
    for o in f.children:
        if o.name not in c.objects: c.objects.link(o)
for o in bodies + [old]: D.objects.remove(o)
miss = [i.name for i in D.images if i.source == "FILE" and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))]; print("[tent] textures missing:", miss); bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("[tent] saved")
