"""What is it really? One figure alone, evenly lit: its real colours beside plain clay.  -- OUTPREFIX FRAME ROOT x0 y0 x1 y1 SCALE   (1080p pixels)"""
import bpy, sys
from mathutils import Vector
O, F, ROOT, x0, y0, x1, y1, K = sys.argv[sys.argv.index("--") + 1:]; sc = bpy.context.scene; r = sc.render; x0, y0, x1, y1, K = map(float, (x0, y0, x1, y1, K)); sc.frame_set(int(F))
keep = set(); root = bpy.data.objects[ROOT]
def walk(o): keep.add(o); [walk(c) for c in o.children]
walk(root)
for o in bpy.data.objects:
    if o not in keep and o.type != "CAMERA": o.hide_render = True
w = bpy.data.worlds.new("flat"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .58, .6, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .35; sc.world = w
c = sc.camera; l = bpy.data.lights.new("insp", "AREA"); l.energy = 60; l.size = 1.2; o = bpy.data.objects.new("insp", l); sc.collection.objects.link(o); o.matrix_world = c.matrix_world.copy(); o.location = c.matrix_world.translation + c.matrix_world.to_quaternion() @ Vector((-1.2, 1.0, 0)); d = root.matrix_world.translation + Vector((0, 0, 1.0)) - o.location; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("-Z", "Y")
r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, int(100 * K); r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / 1920, x1 / 1920, 1 - y1 / 1080, 1 - y0 / 1080
r.use_motion_blur = False; r.image_settings.color_depth = "8"; r.image_settings.file_format = "PNG"; sc.cycles.samples = 32; c.data.dof.use_dof = False; sc.view_settings.exposure = 0
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d_, "use", d_.type == "OPTIX") for d_ in p.devices]; sc.cycles.device = "GPU"
r.filepath = O + "_real.png"; bpy.ops.render.render(write_still=True)
sys.path.insert(0, "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/figures"); import clean_folds_v1 as CF
print("CLEANED", sum(CF.clean(q) for q in bpy.data.materials if CF.ours(q)))
r.filepath = O + "_clean.png"; bpy.ops.render.render(write_still=True); print("INSP ok")
raise SystemExit
m = bpy.data.materials.new("clay"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.5, .5, .5, 1); b.inputs["Roughness"].default_value = .9; sc.view_layers[0].material_override = m
r.filepath = O + "_clay.png"; bpy.ops.render.render(write_still=True); print("INSP ok")
