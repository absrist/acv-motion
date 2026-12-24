"""layout picture(s) of a saved scene, Workbench, no shadows: blender -b x.blend --python layout_blend.py -- out_stem frame[,frame]"""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]; sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 960, 540, 100
s = sc.display.shading; s.light = "STUDIO"; s.color_type = "OBJECT"; s.show_shadows = False; s.show_cavity = True; sc.view_settings.view_transform = "Standard"
for o in bpy.data.objects:
    o.color = (.95, .5, .1, 1) if "lamp" in o.name or "bulb" in o.name else (.25, .25, .25, 1) if "road" in o.name else (.45, .55, .45, 1) if any(k in o.name for k in ("forest", "tree", "palm")) else (.7, .7, .7, 1)
    if any(k in o.name for k in ("haze", "mist", "ACV_light_", "outside")): o.hide_render = True
for f in a[1].split(","): sc.frame_set(int(f)); sc.render.filepath = f"{a[0]}_layout_{f}.png"; bpy.ops.render.render(write_still=True)
