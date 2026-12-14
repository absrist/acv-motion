"""Run before a background render: GPU on, frames as PNG into a folder.

    blender -b <file.blend> -S "<scene>" --python render_setup.py -- <frames_dir> -a
"""
import bpy, os, sys

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
frames_dir = argv[0]
os.makedirs(frames_dir, exist_ok=True)

cp = bpy.context.preferences.addons["cycles"].preferences
GPU = "METAL" if sys.platform == "darwin" else "OPTIX"   # Mac M5 Pro / PC RTX 3060
cp.compute_device_type = GPU
cp.get_devices()
for d in cp.devices:
    d.use = d.type == GPU
print("GPU:", [d.name for d in cp.devices if d.use], flush=True)

sc = bpy.context.scene
sc.cycles.device = "GPU"
sc.render.use_persistent_data = True          # keep the city loaded between frames
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_depth = "16"
sc.render.filepath = os.path.join(frames_dir, "f_####")
sc.render.use_overwrite = False               # a restart skips frames already on disk
sc.render.use_placeholder = True
print("SCENE", sc.name, sc.frame_start, sc.frame_end, sc.cycles.samples, "->", sc.render.filepath, flush=True)
