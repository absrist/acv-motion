"""INTRO_S04b, the old house on the kidnap night with people inside (PC, 25 Dec 2026). User: "What about the farm's night (kidnap night), outside houses, can we show these people moving inside the farm house?"
From the yard, in the rain: men with rifles walk past the lit window and the door, the red man stands in the doorway with his back to us, the gold man is in the hall and doesn't know yet. No faces, no count ("How many? Nobody agrees").
    blender -b ../kidnap/farm/farm_v1.blend -y --python farm_people_v1.py -- <out.png | folder/> <w> <h> <samples> <first> <last> <step> [cam]          VEER_GPU=1 for the graphics chip
The rain, the grain and the 2 tones come after it, as in farm_motion.py."""
import sys, os, bpy, math, time
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import people3d as PP, walk3d as W, dhoti3d as DH
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]; RW, RH, SMP, F0, F1, ST = (int(v) for v in A[1:7]); CAM = A[7] if len(A) > 7 else "D"; sc = bpy.context.scene; t0 = time.time()
CX, CY, ROT, BW, BD = (-3.0, 12.6, math.atan2(5.0, 31.0), 14.0, 9.0); VD, PL = 2.4, .45; cr, sr = math.cos(ROT), math.sin(ROT)
def M(x, y, z=0.0): y += VD / 2; return Vector((CX + x * cr - y * sr, CY + x * sr + y * cr, z))      # inside the main block: x along the front, y to the back, door at x = 0, front wall at y = -3.3
col = bpy.data.collections.new("ACV_people"); sc.collection.children.link(col)
def man(n, kind, h, lk, x, y, turn, z=PL, gun=False, mir=False): f = PP.person("ACV_in_" + n, kind, h, mir, col); f.location = M(x, y, z); f.rotation_euler.z = ROT + math.radians(turn); PP.look(f, lk); PP.rifle(f, coll=col) if gun else None; return f
def go(f, phase, speed=.62): p = f.location.copy(); W.walk(f, start=(p.x, p.y), frames=(-60, 420), phase=phase, speed=speed); f.location.z = p.z      # starts at frame -60, so he is on his way already
def still(f, pose):      # standing: 1 pose of a walk with tiny steps
    o = next(c for c in f.children if c.name.endswith("_body")); src = W.ready(f["kind"], o.data, False); P = W.bake(f["kind"], src, "bones", .13); me = src.copy(); me.vertices.foreach_set("co", P[pose].ravel()); me.update(); o.data = me
def breathe(f, deg=.7, ph=0.0, base=None):
    b = f.rotation_euler.copy()
    for fr in range(-10, 421, 10): f.rotation_euler = (b.x + math.radians(.22) * math.sin(fr / 41 + ph), b.y + math.radians(.35) * math.sin(fr / 67 + ph * 2), b.z + math.radians(deg) * math.sin(fr / 83 + ph)); f.keyframe_insert("rotation_euler", frame=fr)
lead = man("leader", "leader-tall", 1.80, "red", .10, -3.50, -6); still(lead, 2); breathe(lead, .8)
for o_ in lead.children:      # the bulbs are strong and orange here: his red a good deal deeper, or it turns orange
    for sl in o_.material_slots:
        for n in sl.material.node_tree.nodes:
            if n.type == "MIX" and n.blend_type == "MULTIPLY" and abs(n.inputs[7].default_value[0] - n.inputs[7].default_value[1]) < 1e-6 and n.inputs[7].default_value[0] > 1.5: n.inputs[7].default_value = tuple(v * float(os.environ.get("FIG_RED", ".30")) for v in n.inputs[7].default_value[:3]) + (1,)
star = man("star", "elder-white-dhoti", 1.68, "gold", -2.02, .85, -30); DH.stand(star, 8); breathe(star, .6, 1.3)
g1 = man("a", "leader-olive", 1.69, "guard", 3.9, -1.75, 90, gun=True); go(g1, .1)            # from right to left, past the door and the window
g2 = man("b", "gang-blanket", 1.66, "guard", 6.2, -2.05, 90, gun=True); go(g2, .55)
g3 = man("c", "gang-lungi", 1.70, "guard", -7.4, -1.55, -90, gun=True, mir=True); go(g3, .3)   # the other way
g4 = man("d", "gang-blanket", 1.68, "guard", -2.35, -5.0, -14, gun=True); still(g4, 2); breathe(g4, .9, 2.1)      # keeps watch on the verandah
CAMS = dict(C=dict(at=M(1.9, -17.2, 2.15), look=M(-1.25, -3.3, 1.55), lens=52), D=dict(at=M(-7.6, -13.4, 1.75), look=M(-1.7, -3.3, 1.55), lens=48))
q = CAMS[CAM]; cd = bpy.data.cameras.new("ACV_cam_people"); co = bpy.data.objects.new("ACV_cam_people", cd); sc.collection.objects.link(co); co.location = q["at"]; co.rotation_euler = (q["look"] - q["at"]).to_track_quat("-Z", "Y").to_euler(); cd.lens = q["lens"]; cd.dof.use_dof = True; cd.dof.focus_distance = (q["look"] - q["at"]).length; cd.dof.aperture_fstop = 2.0; sc.camera = co
r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = RW, RH, 100; sc.cycles.samples = SMP; sc.cycles.use_denoising = True; r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "16"; r.use_persistent_data = True
if os.environ.get("VEER_GPU") == "1":
    pf = bpy.context.preferences.addons["cycles"].preferences; pf.compute_device_type = "METAL" if sys.platform == "darwin" else "OPTIX"; pf.get_devices()
    for d in pf.devices: d.use = d.type == pf.compute_device_type
    sc.cycles.device = "GPU"; sc.cycles.denoising_use_gpu = True
else: sc.cycles.device = "CPU"
print("PEOPLE built in %.0f s" % (time.time() - t0), flush=True)
if OUT.endswith(".blend"): bpy.ops.wm.save_as_mainfile(filepath=OUT)
else:
    for f in range(F0, F1 + 1, ST):
        sc.frame_set(f); r.filepath = OUT if OUT.endswith(".png") else os.path.join(OUT, "f_%04d.png" % f); t1 = time.time(); bpy.ops.render.render(write_still=True); print("PEOPLE frame", f, "%.1f s" % (time.time() - t1), flush=True)
