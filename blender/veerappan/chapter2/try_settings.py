"""frame 1 at full quality (160 samples) and 2 faster ways, all in 1 Blender: blender -b -y <file> --python try_settings.py -- <out prefix> [frame]"""
import bpy, time, sys
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; fr = int(a[1]) if len(a) > 1 else 1
s = bpy.context.scene; c = s.cycles; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices()
for d in p.devices: d.use = d.type != "CPU"
c.device = "GPU"; s.render.use_persistent_data = True; s.render.image_settings.color_depth = "8"; c.denoising_use_gpu = True; s.frame_set(fr)
def r(name): s.render.filepath = out + name + ".png"; t = time.time(); bpy.ops.render.render(write_still=True); print("TRY", name, round(time.time() - t, 1), flush=True)
c.samples = 4; r("warm"); c.samples = 160; r("full"); c.samples = 64; c.transparent_max_bounces = 12; r("fast"); c.volume_biased = True; r("fastmist")
