"""Does this scene have tiny black specks from too few transparent bounces? The same picture twice, 32 and 128, same noise, and where they differ (PC, 29 Dec 2026).
  blender -b <scene.blend> -y --python tmax_test.py -- <OUT folder> <picture> [picture ...]        env PCT (50), SMP (24), OLD (32), NEW (128)
Prints 1 line per picture: how many pixels are darker with the old limit. Writes NAME_####_old.png / _new.png when there are any."""
import bpy, sys, os, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; F = [int(x) for x in a[1:]]; os.makedirs(out, exist_ok=True); s = bpy.context.scene; nm = os.path.basename(bpy.data.filepath)[:-6]
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
for d in p.devices: d.use = d.type != "CPU"
c = s.cycles; c.device = "GPU"; c.use_denoising = False; c.use_adaptive_sampling = False; c.samples = int(os.environ.get("SMP", "24")); s.render.use_motion_blur = False; s.render.use_persistent_data = True; s.render.resolution_percentage = int(os.environ.get("PCT", "50"))
im = s.render.image_settings
if hasattr(im, "media_type"): im.media_type = "IMAGE"
im.file_format = "PNG"; im.color_depth = "8"; im.color_mode = "RGB"; own = c.transparent_max_bounces; s.use_nodes = False if hasattr(s, "use_nodes") else None
def shot(n, o): c.transparent_max_bounces = n; s.render.filepath = o; bpy.ops.render.render(write_still=True); i = bpy.data.images.load(o, check_existing=False); w, h = i.size; x = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(x); bpy.data.images.remove(i); return x.reshape(h, w, 4)[::-1, :, :3]
for f in F:
    s.frame_set(f); o1, o2 = f"{out}/{nm}_{f:04d}_old.png", f"{out}/{nm}_{f:04d}_new.png"; A = shot(int(os.environ.get("OLD", "32")), o1); B = shot(int(os.environ.get("NEW", "128")), o2); d = (B - A).max(2); n = int((d > .04).sum()); y, x = np.unravel_index(d.argmax(), d.shape)
    print("[tmax] %-46s picture %4d  own limit %d  pixels darker by over .04: %6d (%.4f %%)  over .15: %5d  worst %.2f at x %.3f y %.3f" % (nm, f, own, n, 100 * n / d.size, int((d > .15).sum()), d.max(), x / d.shape[1], y / d.shape[0]), flush=True)
    if n < 3: os.remove(o1); os.remove(o2)
