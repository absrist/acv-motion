"""what is in a scene, as numbers that can be compared: blender -b x.blend -y --python whatchanged.py -- out.json"""
import bpy, sys, json, hashlib, numpy as np
o = sys.argv[sys.argv.index("--") + 1]; sc = bpy.context.scene; h = lambda a: hashlib.md5(np.ascontiguousarray(a).tobytes()).hexdigest()[:10]; D = {"scene": [sc.frame_start, sc.frame_end, sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples, sc.render.use_motion_blur, round(sc.render.motion_blur_shutter, 3), sc.render.image_settings.color_depth, round(sc.view_settings.exposure, 4), sc.camera.name], "unpacked": [i.name for i in bpy.data.images if i.source in ("FILE", "SEQUENCE", "MOVIE", "TILED") and not i.packed_file and i.users and i.filepath], "vol": [v.name for v in bpy.data.volumes], "lib": [l.name for l in bpy.data.libraries]}
for ob in bpy.data.objects: D["ob:" + ob.name] = [ob.type, ob.hide_render, h(np.array(ob.matrix_basis, np.float32)), ob.parent.name if ob.parent else None]
for m in bpy.data.meshes:
    a = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", a); D["me:" + m.name] = [len(m.vertices), len(m.polygons), h(a)]
    if m.shape_keys:
        for k in m.shape_keys.key_blocks: b = np.empty(len(m.vertices) * 3, np.float32); k.data.foreach_get("co", b); D["key:" + m.name + ":" + k.name] = h(b)
cu = lambda ac: ac.fcurves if hasattr(ac, "fcurves") and not hasattr(ac, "layers") else [c for l in ac.layers for st in l.strips for cb in st.channelbags for c in cb.fcurves]
for ac in bpy.data.actions: D["ac:" + ac.name] = [[c.data_path, c.array_index, len(c.keyframe_points), h(np.array([tuple(p.co) for p in c.keyframe_points], np.float32))] for c in cu(ac)]
for l in bpy.data.lights: D["li:" + l.name] = [l.type, round(l.energy, 5), [round(v, 5) for v in l.color]]
json.dump(D, open(o, "w")); print("[wc]", D["scene"], "unpacked", D["unpacked"], "vol", D["vol"], "lib", D["lib"], len(D))
