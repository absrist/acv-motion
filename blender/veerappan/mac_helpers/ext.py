import bpy,os
s=bpy.context.scene; ext=[i.filepath for i in bpy.data.images if i.source in("FILE","SEQUENCE","MOVIE") and i.users and not i.packed_file]; miss=[e for e in ext if not os.path.exists(bpy.path.abspath(e))]
lib=[l.filepath for l in bpy.data.libraries]; fnt=[f.filepath for f in bpy.data.fonts if f.filepath not in("","<builtin>") and not f.packed_file]; vdb=[v.filepath for v in bpy.data.volumes]
print("[ext] %-36s loose images %d missing %d libs %d fonts %d vdb %d caches %d | blur %s %.2f"%(os.path.basename(bpy.data.filepath)[:-6],len(ext),len(miss),len(lib),len(fnt),len(vdb),len(bpy.data.cache_files),s.render.use_motion_blur,s.render.motion_blur_shutter),flush=True)
