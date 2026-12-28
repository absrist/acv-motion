"""Full render of a finished .blend, 1 frame after the other. Can be stopped and started again: frames on disk are skipped (Mac, 25 Dec 2026).
  blender -b -y scene.blend --python render_frames.py -- <frames folder> <samples> [step] [width height]
  RF_START=211 and RF_END=288: only from and to that frame; RF_ONLY=1,200 renders only those frames
  <samples> 0 = the file's own; VEER_NOISE=own = the file's own limit; VEER_BLUR=file = motion blur as saved in the file (all 3 for the PC's scenes, 27 Dec)"""
import bpy, os, sys, time
a = sys.argv[sys.argv.index("--") + 1:]; out, smp, step = a[0], int(a[1]), int(a[2]) if len(a) > 2 else 1; W, H = (int(a[3]), int(a[4])) if len(a) > 4 else (1920, 1080); os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; r.use_persistent_data = True; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.color_depth = "16"; r.image_settings.compression = 30
sc.cycles.transparent_max_bounces = max(sc.cycles.transparent_max_bounces, 128)      # with 32, tiny black specks stood in misty trees: too many leaves and mist sheets behind each other (Mac, 29 Dec)
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL" if sys.platform == "darwin" else "OPTIX"; p.get_devices(); [setattr(d, "use", d.type != "CPU") for d in p.devices]; sc.cycles.device = "GPU"; sc.cycles.samples = smp or sc.cycles.samples; sc.cycles.denoising_use_gpu = True
if os.environ.get("VEER_NOISE") != "own": sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = float(os.environ.get("VEER_NOISE", ".05"))      # .05 instead of .02: 28% less time, the same flicker (PC, 27 Dec)
bl = os.environ.get("VEER_BLUR") or (open(bpy.data.filepath + ".blur").read().strip() if os.path.exists(bpy.data.filepath + ".blur") else "") or (".5" if step == 1 and not os.environ.get("RF_ONLY") else "0")      # motion blur is on for every full render (PC, 27 Dec); VEER_BLUR=0 or <scene>.blend.blur with 0 in it turns it off
if bl == "file": bl = str(r.motion_blur_shutter if r.use_motion_blur else 0)
r.use_motion_blur = float(bl) > 0; r.motion_blur_shutter = float(bl) or .5; r.motion_blur_position = "START"; print("BLUR", bl, flush=True)      # START: a thing that jumps on a frame isn't smeared
def whole(p):      # a power cut can leave half a picture: a PNG without its end is rendered again
    if not os.path.exists(p) or os.path.getsize(p) < 100: return False
    with open(p, "rb") as h: h.seek(-8, 2); return h.read(4) == b"IEND"
print("SET samples", sc.cycles.samples, "limit", round(sc.cycles.adaptive_threshold, 4) if sc.cycles.use_adaptive_sampling else "off", "fps", r.fps, "frames", sc.frame_start, sc.frame_end, "missing", [i.name for i in bpy.data.images if i.source == "FILE" and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath)) and i.users][:5], flush=True)
todo = [f for f in (list(map(int, os.environ["RF_ONLY"].split(","))) if os.environ.get("RF_ONLY") else range(int(os.environ.get("RF_START", sc.frame_start)), int(os.environ.get("RF_END", sc.frame_end)) + 1, step)) if not whole(f"{out}/f_{f:04d}.png")]; print("START", len(todo), "frames", flush=True); t0 = time.time()
for i, f in enumerate(todo):
    t = time.time(); sc.frame_set(f); tmp = f"{out}/_tmp_{f:04d}.png"; r.filepath = tmp; bpy.ops.render.render(write_still=True); os.replace(tmp, f"{out}/f_{f:04d}.png")
    print(f"FRAME {f} {time.time() - t:.1f}s, left {(time.time() - t0) / (i + 1) * (len(todo) - i - 1) / 3600:.2f} h", flush=True)
print("ALL DONE", round((time.time() - t0) / 3600, 2), "h", flush=True)
