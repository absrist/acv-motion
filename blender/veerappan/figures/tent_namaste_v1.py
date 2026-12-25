"""CH02_S08, the tent with him in it (PC, 25 Dec 2026). User: "Chapter II, the tent. Rajkumar far off, in white: He's alive. - ok". Script: "And far off, Gopal sees a white shirt. A white dhoti. / He's alive."
Runs on chapter2/ch02_s08_camera-tent_v2.blend: the 2 empty clothes go, he stands at the tent's mouth, turned away from us, palms together. No face.
    blender -b ../chapter2/ch02_s08_camera-tent_v2.blend -y --python tent_namaste_v1.py -- <out.blend | out.png> [w h samples frame]"""
import sys, os, bpy, math, time
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import people3d as PP
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]; RW, RH, SMP, FR = (int(v) for v in (A[1:5] if len(A) > 4 else (1920, 1080, 96, 384))); sc = bpy.context.scene
for o in list(sc.objects):
    if o.name.startswith(("ACV_white", "ACV_hang", "ACV_line")): bpy.data.objects.remove(o)
TX, TY, YAW = 2.15, 13.0, math.radians(-24); RZ = Matrix.Translation((TX, TY, 0)) @ Matrix.Rotation(YAW, 4, "Z"); W = lambda x, y, z: RZ @ Vector((x, y, z))
def ground(x, y): h, p, *_ = bpy.data.objects["ACV_floor"].ray_cast(Vector((x, y, 20)), Vector((0, 0, -1))); return p.z if h else 0.0
p = W(.78, -1.80, 0); f = PP.person("ACV_white_elder", "elder-namaste", 1.68); f.location = (p.x, p.y, ground(p.x, p.y) - .008); base = math.radians(50); PP.look(f, "white")
for fr in range(-10, 401, 10): f.rotation_euler = (math.radians(.9 + .5 * math.sin(fr / 55)), math.radians(.35) * math.sin(fr / 71 + 1), base + math.radians(.9) * math.sin(fr / 90)); f.keyframe_insert("rotation_euler", frame=fr)      # he stands and breathes, a small nod of greeting
col = bpy.data.collections.new("LL_white"); [col.objects.link(o) for o in f.children]
for n, at, e, s in (("ACV_white_soft", W(-2.6, -3.3, 2.3), 42, 1.1), ("ACV_white_rim", W(-1.5, .8, 2.2), 20, .5)):      # only on him: the lantern alone would make him yellow
    l = bpy.data.lights.new(n, "AREA"); l.energy = e; l.size = s; l.color = (.93, .97, 1.0); o = bpy.data.objects.new(n, l); sc.collection.objects.link(o); o.location = at; o.rotation_euler = (Vector((p.x, p.y, 1.1)) - at).to_track_quat("-Z", "Y").to_euler(); o.light_linking.receiver_collection = col
if OUT.endswith(".blend"): bpy.ops.wm.save_as_mainfile(filepath=OUT); print("TENT saved")
else:
    r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = RW, RH, 100; sc.cycles.samples = SMP; sc.cycles.use_denoising = True; r.image_settings.file_format = "PNG"; sc.frame_set(FR); r.filepath = OUT
    if os.environ.get("VEER_GPU") == "1":
        pf = bpy.context.preferences.addons["cycles"].preferences; pf.compute_device_type = "OPTIX"; pf.get_devices(); sc.cycles.device = "GPU"
        for d in pf.devices: d.use = d.type == "OPTIX"
    else: sc.cycles.device = "CPU"
    t = time.time(); bpy.ops.render.render(write_still=True); print("TENT %.1f s" % (time.time() - t))
