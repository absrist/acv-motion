"""Finished pictures, but something on the people was repaired afterwards (clean_folds, 28 Dec 2026): draws only the area with the people again, same settings, then patch_people_paste_v1.py sets it into the finished pictures.
A tenth of the picture instead of all of it: about 4 times faster than drawing the scene again. Only for changes that stay ON the people (no moved light, no moved shadow).
  blender -b <repaired scene.blend> -y --python patch_people_v1.py -- <folder for the pieces> <first> <last> [step]      pieces on disk are skipped; the place of each piece is in its name: p_0290_x0_y0_x1_y1.png
  env VEER_STOP=<file> stops between 2 pictures, VEER_BLUR=.5, VEER_NOISE=.05 like the render loop"""
import bpy, sys, os, glob
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import clean_folds_v1 as CF
a = sys.argv[sys.argv.index("--") + 1:]; O, f0, f1 = a[0].rstrip("/"), int(a[1]), int(a[2]); st = int(a[3]) if len(a) > 3 else 1; PAD, W, H = 44, 1920, 1080; s = bpy.context.scene; r = s.render; os.makedirs(O, exist_ok=True)
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in p.devices]
s.cycles.device = "GPU"; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; r.use_persistent_data = True; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.color_depth = "16"; s.cycles.use_denoising = True; s.cycles.denoising_use_gpu = True; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = float(os.environ.get("VEER_NOISE", ".05"))
bl = os.environ.get("VEER_BLUR", ".5"); r.use_motion_blur = float(bl) > 0; r.motion_blur_shutter = float(bl) or .5; r.motion_blur_position = "START"; r.use_border = r.use_crop_to_border = True
obs = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and any(CF.ours(m.material) for m in o.material_slots) and o.users_scene]; print("PEOPLE", [o.name for o in obs], "SMP", s.cycles.samples, flush=True); n = 0
for f in range(f0, f1 + 1, st):
    if os.environ.get("VEER_STOP") and os.path.exists(os.environ["VEER_STOP"]): print("STOPPED before", f, flush=True); break
    if any(os.path.getsize(q) > 5000 for q in glob.glob(f"{O}/p_{f:04d}_*.png")): continue
    s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); X, Y = [], []
    for o in obs:
        if not o.visible_get() and o.hide_render: continue
        e = o.evaluated_get(dg); P = [w2c(s, s.camera, e.matrix_world @ Vector(c)) for c in e.bound_box]; P = [q for q in P if q.z > .05]
        if not P or max(q.x for q in P) < 0 or min(q.x for q in P) > 1 or max(q.y for q in P) < 0 or min(q.y for q in P) > 1: continue
        X += [q.x * W for q in P]; Y += [(1 - q.y) * H for q in P]
    if not X: print("NOBODY", f, flush=True); continue
    x0, x1 = max(0, int(min(X)) - PAD) // 8 * 8, min(W, (int(max(X)) + PAD + 7) // 8 * 8); y0, y1 = max(0, int(min(Y)) - PAD) // 8 * 8, min(H, (int(max(Y)) + PAD + 7) // 8 * 8)
    if x1 - x0 < 16 or y1 - y0 < 16: continue
    e_ = 1e-6; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / W + e_, x1 / W + e_, 1 - y1 / H + e_, 1 - y0 / H + e_; t = f"{O}/p_{f:04d}_{x0}_{y0}_{x1}_{y1}.png"; r.filepath = t + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(t + ".tmp.png", t); n += 1; print("PIECE", f, (x0, y0, x1, y1), "%.0f%% of the picture" % (100 * (x1 - x0) * (y1 - y0) / W / H), flush=True)
print("PATCH DONE", n, flush=True)
