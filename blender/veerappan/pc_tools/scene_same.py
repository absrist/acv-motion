"""-- NAME a|b   settings line + full small picture + the biggest man at 1080p (same frame and place for old and new: written by the first run)"""
import bpy, sys, os, json
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
sys.path.insert(0, "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/figures"); import clean_folds_v1 as CF
n, w = sys.argv[sys.argv.index("--") + 1:]; O = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/seam/chk/"; sc = bpy.context.scene; r = sc.render
left = [i.name for i in bpy.data.images if i.source in ("FILE", "SEQUENCE") and not i.packed_file and i.users] + [l.filepath for l in bpy.data.libraries]
json.dump(dict(frames=(sc.frame_start, sc.frame_end), res=(r.resolution_x, r.resolution_y, r.resolution_percentage), smp=sc.cycles.samples, thr=round(sc.cycles.adaptive_threshold, 4), blur=(r.use_motion_blur, r.motion_blur_shutter), depth=r.image_settings.color_depth, look=(sc.view_settings.view_transform, sc.view_settings.look, round(sc.view_settings.exposure, 3)), objs=len(bpy.data.objects), mats=len(bpy.data.materials), imgs=len(bpy.data.images), left=left), open(O + f"{n}_{w}.json", "w"))
J = O + n + "_pick.json"
if not os.path.exists(J):
    obs = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and any(CF.ours(s.material) for s in o.material_slots) and len(o.data.polygons) > 60000 and o.users_scene and "rifle" not in o.name]; best = (0,)
    f0, f1 = sc.frame_start, sc.frame_end
    for f in range(f0, f1 + 1, max(1, (f1 - f0) // 16)):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for o in obs:
            e = o.evaluated_get(dg); P = [w2c(sc, sc.camera, e.matrix_world @ Vector(c)) for c in e.bound_box]
            if min(p.z for p in P) < .3: continue
            x0, x1, y0, y1 = min(p.x for p in P), max(p.x for p in P), min(p.y for p in P), max(p.y for p in P); vis = max(0, min(1, x1) - max(0, x0)) * max(0, min(1, y1) - max(0, y0)) / max(1e-9, (x1 - x0) * (y1 - y0)); h = (y1 - y0) * 1080 * vis
            if h > best[0]: best = (h, f, max(0, x0), min(1, x1), max(0, y0), min(1, y1), o.name)
    json.dump(best, open(J, "w"))
h, f, x0, x1, y0, y1, who = (json.load(open(J)) + [0] * 7)[:7]
if not h: f, x0, x1, y0, y1 = (sc.frame_start + sc.frame_end) // 2, .3, .7, .2, .8
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in p.devices]; sc.cycles.device = "GPU"; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .06; sc.cycles.use_denoising = True; sc.cycles.denoising_use_gpu = True; r.use_motion_blur = False; r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "8"; r.use_persistent_data = True
sc.frame_set(int(f)); r.resolution_x, r.resolution_y, r.resolution_percentage = 640, 360, 100; sc.cycles.samples = 24; r.filepath = O + f"{n}_{w}_full.png"; bpy.ops.render.render(write_still=True)
r.resolution_x, r.resolution_y = 1920, 1080; sc.cycles.samples = 48; r.use_border = r.use_crop_to_border = True; mx, my = (x1 - x0) * .05, (y1 - y0) * .03; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = max(0, x0 - mx), min(1, x1 + mx), max(0, y0 - my), min(1, y1 + my); r.filepath = O + f"{n}_{w}_man.png"; bpy.ops.render.render(write_still=True); print("CHK", n, w, who, "frame", f, "height", round(h), "left", left, flush=True)
