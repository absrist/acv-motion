"""the same frame with different render settings, timed: blender -b scene.blend -y --python ab.py -- <out prefix> <frame> "name:attr=val,attr=val" "name2:..."     attr = a cycles setting; the first variant is rendered twice, its first time (loading) isn't counted"""
import bpy, sys, time, os
a = sys.argv[sys.argv.index("--") + 1:]; out, f, VV = a[0], int(a[1]), a[2:]; s = bpy.context.scene; c = s.cycles
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in p.devices]
c.device = "GPU"; s.render.use_persistent_data = True; c.use_denoising = True; c.denoising_use_gpu = True; s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_depth = "16"; c.use_adaptive_sampling = True; s.render.motion_blur_position = "START"
if os.environ.get("OWN") != "1": c.adaptive_threshold = .05
s.render.resolution_percentage = int(os.environ.get("PCT", "100")); base = {}; s.frame_set(f)
def setv(v):
    for k, q in base.items(): setattr(c, k, q)
    n, _, r = v.partition(":")
    for x in [y for y in r.split(",") if y]:
        k, _, q = x.partition("="); base.setdefault(k, getattr(c, k)); old = getattr(c, k); setattr(c, k, (q == "1") if isinstance(old, bool) else type(old)(float(q)))
    return n
n = setv(VV[0]); q = c.samples; c.samples = 1; s.render.filepath = out + "warm.png"; bpy.ops.render.render(write_still=True); c.samples = q
for v in VV:
    n = setv(v); s.render.filepath = f"{out}{n}.png"; t = time.time(); bpy.ops.render.render(write_still=True); print(f"[ab] {os.path.basename(bpy.data.filepath)[:-6]} f{f} {n:10} {time.time() - t:6.1f} s", flush=True)
