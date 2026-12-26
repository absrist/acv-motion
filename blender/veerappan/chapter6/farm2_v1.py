"""VIII S21: the same picture twice, with rifles and without. blender -b INTRO_S04b.blend -y --python farm2.py -- <out_prefix> <frame> <w> <h> <samples>"""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]; pre, fr, w, h, sm = a[0], int(a[1]), int(a[2]), int(a[3]), int(a[4]); sc = bpy.context.scene; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
for d in p.devices: d.use = d.type == "OPTIX"
sc.cycles.device = "GPU"; sc.cycles.samples = sm; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100; sc.frame_set(fr); g = [o for o in bpy.data.objects if "rifle" in o.name.lower() or "gun" in o.name.lower() or "sling" in o.name.lower()]; print("RIFLES", [o.name for o in g], flush=True)
for nm, hide in (("with", False), ("without", True)):
    for o in g: o.hide_render = hide
    sc.render.filepath = f"{pre}_{nm}.png"; bpy.ops.render.render(write_still=True); print("DONE", nm, flush=True)
