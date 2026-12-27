"""Render chosen frames of the open .blend on the Mac GPU (Metal); skips frames already on disk.
  blender -b <file.blend> --python render_frames_mac.py -- <out_prefix> <first> <last> [samples] [percent] [step]"""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]
out, f0, f1 = a[0], int(a[1]), int(a[2]); smp = int(a[3]) if len(a) > 3 else 0
pct = int(a[4]) if len(a) > 4 else 100; step = int(a[5]) if len(a) > 5 else 1
s = bpy.context.scene
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices()
for d in p.devices: d.use = d.type != "CPU"
s.cycles.device = "GPU"; s.render.resolution_percentage = pct; s.render.use_persistent_data = True
s.render.image_settings.color_depth = "8"
if smp: s.cycles.samples = smp
if os.environ.get("VEER_NOISE"): s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = float(os.environ["VEER_NOISE"])      # .05 instead of .02 = 28% less time on average (21 to 39%), same flicker, no difference to the eye (5 scenes tested 27 Dec)
if os.environ.get("VOL_BIASED") == "1": s.cycles.volume_biased = True      # faster mist (PC, 23 Dec: 66 s -> 28 s a frame); compare 1 frame first
if os.environ.get("TMAX"): s.cycles.transparent_max_bounces = int(os.environ["TMAX"])      # leaves: 12 looks like 32 and is faster (Mac, 23 Dec)
if os.environ.get("DN_RGB") == "1": s.cycles.denoising_input_passes = "RGB"      # no grain in strong blur (out of focus), but less texture where it is sharp
if os.environ.get("DUAL"): sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import dual_denoise; dual_denoise.setup(s, *map(int, os.environ["DUAL"].split()))      # "y0 y1": clean blur above, texture below
s.cycles.denoising_use_gpu = os.environ.get("GPU_DN") != "0"      # noise cleaning on the GPU: 2 s a frame less, same picture (0.04 of 255 levels, Mac, 25 Dec). GPU_DN=0 = the old way
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
bl = os.environ.get("VEER_BLUR") or (open(bpy.data.filepath + ".blur").read().strip() if os.path.exists(bpy.data.filepath + ".blur") else "")      # motion blur: VEER_BLUR=.5, or a small file <name>.blend.blur beside the scene with .5 in it (PC, 27 Dec)
if bl: s.render.use_motion_blur = float(bl) > 0; s.render.motion_blur_shutter = float(bl) or .5; s.render.motion_blur_position = "START"; print("BLUR", bl, flush=True)      # START: a thing that jumps on a frame isn't smeared
def whole(p):      # a power cut leaves half a picture: a PNG that doesn't end with IEND is rendered again (27 Dec)
    if not os.path.exists(p) or os.path.getsize(p) < 100: return False
    with open(p, "rb") as h: h.seek(-8, 2); return h.read(4) == b"IEND"
for f in range(f0, f1 + 1, step):
    path = f"{out}{f:04d}.png"
    if whole(path): continue
    s.frame_set(f); s.render.filepath = path; bpy.ops.render.render(write_still=True); print("FRAME", f, flush=True)
print("DONE", flush=True)
