"""a quick EEVEE look at the light of a saved scene (no Cycles): blender -b x.blend --python light_blend.py -- out.png frame"""
import bpy, sys, time
a = sys.argv[sys.argv.index("--") + 1:]; sc = bpy.context.scene; t = time.time()
sc.render.engine = next(e for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT") if e in [i.identifier for i in type(sc.render).bl_rna.properties["engine"].enum_items] or e == "BLENDER_EEVEE")
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 640, 360, 100; sc.eevee.taa_render_samples = 16; sc.render.use_motion_blur = False
for k, v in (("use_raytracing", False), ("volumetric_tile_size", "8"), ("volumetric_samples", 32)):
    try: setattr(sc.eevee, k, v)
    except Exception as e: print("skip", k, e)
sc.eevee.volumetric_end = 80; sc.frame_set(int(a[1])); sc.render.filepath = a[0]; bpy.ops.render.render(write_still=True); print("LIGHT", a[0], round(time.time() - t, 1), "s", sc.view_settings.view_transform, sc.view_settings.exposure)
