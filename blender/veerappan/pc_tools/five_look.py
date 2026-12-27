"""blender -b scene.blend -y --python look.py -- <out prefix> <w> <h> <samples> name:px,py,pz:lx,ly,lz:lens ...   (processor, or VEER_GPU=1)"""
import bpy, sys, os, time
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; pre, w, h, sm = a[0], int(a[1]), int(a[2]), int(a[3]); sc = bpy.context.scene
if os.environ.get("VEER_GPU") == "1":
    p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
    for d in p.devices: d.use = d.type == "OPTIX"
    sc.cycles.device = "GPU"
else: sc.cycles.device = "CPU"; sc.render.threads_mode = "FIXED"; sc.render.threads = 11
sc.cycles.samples = sm; sc.cycles.use_denoising = True; r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.use_persistent_data = True; sc.render.use_motion_blur = False; r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "8"
cd = bpy.data.cameras.new("LOOKCAM"); co = bpy.data.objects.new("LOOKCAM", cd); sc.collection.objects.link(co); sc.camera = co; cd.clip_end = 3000
for s in a[4:]:
    n, p_, l_, le = s.split(":")[:4]; P = Vector(map(float, p_.split(","))); L = Vector(map(float, l_.split(","))); co.location = P; co.rotation_euler = (L - P).to_track_quat("-Z", "Y").to_euler()
    if le.startswith("o"): cd.type = "ORTHO"; cd.ortho_scale = float(le[1:])
    else: cd.type = "PERSP"; cd.lens = float(le)
    r.filepath = f"{pre}_{n}.png"; t = time.time(); bpy.ops.render.render(write_still=True); print("LOOK", n, "%.1f s" % (time.time() - t), flush=True)
