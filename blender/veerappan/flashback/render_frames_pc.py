"""PC copy of render_frames_mac.py (2026-12-21): render chosen frames of the open .blend on the PC GPU (OptiX), skipping
frames already on disk, after pointing image paths saved on the Mac (relative paths up to ~/ACViO) back at S:/ACViO.
Stops before rendering if any image is still missing.
  (VEER_GPU=0 renders on the CPU, e.g. test frames beside a GPU lane)
  blender -b <file.blend> --python render_frames_pc.py -- <out_prefix> <first> <last> [samples] [percent] [step]"""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]
out, f0, f1 = a[0], int(a[1]), int(a[2]); smp = int(a[3]) if len(a) > 3 else 0
pct = int(a[4]) if len(a) > 4 else 100; step = int(a[5]) if len(a) > 5 else 1

fixed, missing = 0, []
for im in bpy.data.images:
    if not im.filepath or im.packed_file: continue
    p = bpy.path.abspath(im.filepath)
    if os.path.exists(p): continue
    q = p.replace("\\", "/"); k = q.find("/ACViO/")
    new = ("S:/ACViO/" + q[k + 7:]) if k >= 0 else None
    if new and os.path.exists(new): im.filepath = new; im.reload(); fixed += 1
    else: missing.append(p)
print("PATHS fixed", fixed, "missing", len(missing), missing[:3], flush=True)
if missing: raise SystemExit("images missing, not rendering")

s = bpy.context.scene
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
for d in p.devices: d.use = d.type == "OPTIX"
s.cycles.device = "CPU" if os.environ.get("VEER_GPU") == "0" else "GPU"; s.render.resolution_percentage = pct; s.render.use_persistent_data = True
s.render.image_settings.color_depth = os.environ.get("VEER_DEPTH", "8")      # 16 = no steps in dark gradients, for shots that are graded afterwards
if os.environ.get("VEER_GPUDENOISE") == "1": s.cycles.use_denoising = True; s.cycles.denoising_use_gpu = True
if smp: s.cycles.samples = smp
if os.environ.get("VEER_NOISE"): s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = float(os.environ["VEER_NOISE"])      # .05 instead of .02 = 28% less time on average (21 to 39%), same flicker, no difference to the eye (5 scenes tested 27 Dec)
s.cycles.transparent_max_bounces = int(os.environ.get("TMAX", max(128, s.cycles.transparent_max_bounces)))      # 32 ends black behind many leaves and mist sheets: tiny black specks in misty trees (found by the Mac, 29 Dec). Same speed
if os.environ.get("VEER_FASTMIST") == "1": s.cycles.volume_biased = True; s.cycles.denoising_use_gpu = True; s.cycles.volume_step_rate = float(os.environ.get("VEER_STEP", s.cycles.volume_step_rate))      # dam v5: same picture in under half the time (tested 23 Dec)
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
bl = os.environ.get("VEER_BLUR") or (open(bpy.data.filepath + ".blur").read().strip() if os.path.exists(bpy.data.filepath + ".blur") else "")      # motion blur: VEER_BLUR=.5, or a small file <name>.blend.blur beside the scene with .5 in it (27 Dec)
if bl: s.render.use_motion_blur = float(bl) > 0; s.render.motion_blur_shutter = float(bl) or .5; s.render.motion_blur_position = "START"; print("BLUR", bl, flush=True)      # START: a thing that jumps on a frame isn't smeared
def whole(p):      # a power cut leaves half a picture: a PNG that doesn't end with IEND is rendered again (27 Dec)
    if not os.path.exists(p) or os.path.getsize(p) < 100: return False
    with open(p, "rb") as h: h.seek(-8, 2); return h.read(4) == b"IEND"
for f in (range(f0, f1 + 1, step) if step > 0 else range(f1, f0 - 1, step)):      # step -1 = from the last frame backwards, to meet the other machine
    if os.environ.get("VEER_STOP") and os.path.exists(os.environ["VEER_STOP"]): print("STOPPED before", f, flush=True); break      # stop switch: ends cleanly between 2 frames
    path = f"{out}{f:04d}.png"
    if whole(path): continue
    s.frame_set(f); s.render.filepath = path; bpy.ops.render.render(write_still=True); print("FRAME", f, flush=True)
print("DONE", flush=True)
