"""blender -b nokia_scenes_v1.blend -S <scene> --python stills.py -- <out dir> <res %> <samples> <frame,frame>
(-S makes the scene current, which its animation needs)"""
import bpy, os, sys, time
a = sys.argv[sys.argv.index("--") + 1:]
out, pct, spp, frames = a[0], int(a[1]), int(a[2]), a[3]
os.makedirs(out, exist_ok=True)
cp = bpy.context.preferences.addons["cycles"].preferences
cp.compute_device_type = "OPTIX"; cp.get_devices()
for d in cp.devices: d.use = d.type == "OPTIX"
sc = bpy.context.scene
sc.render.resolution_percentage = pct; sc.cycles.samples = spp; sc.cycles.device = "GPU"
sc.render.image_settings.file_format = "PNG"
for f in frames.split(","):
    sc.frame_set(int(f)); t = time.time()
    sc.render.filepath = os.path.join(out, f"{sc.name}_f{int(f):03d}.png")
    bpy.ops.render.render(write_still=True)
    print("STILL", sc.render.filepath, round(time.time() - t, 1), "s", flush=True)
