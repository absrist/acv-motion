"""the finished board scene with a real photo in the frame: blender -b CH06_S05_police-board_v1.blend -y --python board_real.py -- <out prefix> NAME[:label] ... ; env FR=192,280 COAT ROUGH CURL SMP"""
import bpy, sys, os, math
a = sys.argv[sys.argv.index("--") + 1:]; D = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/people/prints/"; E = lambda k, d: float(os.environ.get(k, d)); s = bpy.context.scene
p = bpy.data.objects["ACV_sub_photo"]; lb = bpy.data.objects["ACV_sub_label"]; print("photo mats", [m.name for m in p.data.materials], [m.name for m in lb.data.materials])
pm, lm = p.data.materials[0], lb.data.materials[0]; ti = lambda m: next(n for n in m.node_tree.nodes if n.type == "TEX_IMAGE"); bs = pm.node_tree.nodes["Principled BSDF"]
c = E("CURL", ".45"); n = 28; me = p.data; vs = me.vertices; nx = len(vs) // n; H = .133; a0, a1 = math.radians(1), math.radians(27 * c); ys, zs = [0.0], [0.0]
for i in range(n - 1): t = a0 + (a1 - a0) * (i + .5) / (n - 1); ys.append(ys[-1] - math.sin(t) * H / (n - 1)); zs.append(zs[-1] - math.cos(t) * H / (n - 1))
for j in range(n):
    for i in range(nx): u, v = i / (nx - 1), j / (n - 1); k = round((1 - v) * (n - 1)); vs[j * nx + i].co = ((u - .5) * .092 + .0012, -.0022 + ys[k] - .0025 * (2 * u - 1) ** 2 * (1 - v), H / 2 + zs[k])
bs.inputs["Coat Weight"].default_value = E("COAT", ".35"); bs.inputs["Roughness"].default_value = E("ROUGH", ".55")
P = bpy.context.preferences.addons["cycles"].preferences; P.compute_device_type = "OPTIX"; P.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in P.devices]; s.cycles.device = "GPU"; s.cycles.samples = int(E("SMP", "48")); s.cycles.use_denoising = True; s.render.use_motion_blur = False; s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_depth = "8"; s.render.resolution_percentage = 100; s.render.use_persistent_data = True
for q in a[1:]:
    nm, _, l = q.partition(":"); im = bpy.data.images.load(D + nm + ".png"); im.colorspace_settings.name = ti(pm).image.colorspace_settings.name; ti(pm).image = im
    if l: i2 = bpy.data.images.load(D + "label_" + l + ".png"); ti(lm).image = i2
    for f in os.environ.get("FR", "280").split(","): s.frame_set(int(f)); s.render.filepath = f"{a[0]}{nm}_{int(f):04d}.png"; bpy.ops.render.render(write_still=True)
