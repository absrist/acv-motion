# which files outside itself does a packed scene still read (volumes, images, caches, libraries)? run: blender -b --factory-startup --python paths_in_blend.py -- a.blend b.blend …
import bpy, sys, os
for p in sys.argv[sys.argv.index("--") + 1:]:
    bpy.ops.wm.open_mainfile(filepath=p, load_ui=False); X = []
    for v in bpy.data.volumes: X.append(("volume", v.filepath))
    for i in bpy.data.images:
        if i.source in ("SEQUENCE", "MOVIE", "FILE") and not i.packed_file and not i.packed_files and i.filepath: X.append(("image " + i.source, i.filepath))
    for l in bpy.data.libraries: X.append(("library", l.filepath))
    for c in bpy.data.cache_files: X.append(("cache", c.filepath))
    for o in bpy.data.objects:
        for m in o.modifiers:
            if m.type == "FLUID" and m.fluid_type == "DOMAIN": X.append(("fluid cache", m.domain_settings.cache_directory))
    print("PATHS", os.path.basename(p), sorted(set(X)) or "nothing outside", flush=True)
