import bpy,os
for i in bpy.data.images:
    if i.source in ("FILE","SEQUENCE","TILED"): print("IMG",i.name,"packed" if i.packed_file or i.packed_files else i.filepath, "" if (i.packed_file or i.packed_files or os.path.exists(bpy.path.abspath(i.filepath))) else "MISSING")
print("IMGN",len(bpy.data.images),"LIBS",len(bpy.data.libraries),"FR",bpy.context.scene.frame_start,bpy.context.scene.frame_end,"cam",bpy.context.scene.camera.name,"fst",bpy.context.scene.camera.data.dof.aperture_fstop,"res",bpy.context.scene.render.resolution_x,bpy.context.scene.cycles.samples)
