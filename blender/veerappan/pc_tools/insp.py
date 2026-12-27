import bpy,sys
sc=bpy.context.scene; print("I",sc.frame_start,sc.frame_end,sc.render.resolution_x,sc.camera.data.lens,"exp",round(sc.view_settings.exposure,2))
for f in (1,150,300,400,500,648):
    sc.frame_set(f); c=sc.camera; m=c.matrix_world; d=-(m.to_3x3().col[2]); print("I cam",f,[round(v,2) for v in m.translation],[round(v,2) for v in d])
sc.frame_set(1)
for o in bpy.data.objects:
    if o.parent is None and not o.name.startswith(("ACV_mist","ACV_dash")): print("I",o.name,o.type,[round(v,2) for v in o.location],[round(v,2) for v in o.dimensions],"ANIM" if o.animation_data else "")
for o in bpy.data.objects:
    if o.type=="LIGHT": print("I LIGHT",o.name,o.data.type,round(o.data.energy,2),[round(v,2) for v in o.matrix_world.translation],o.parent.name if o.parent else "")
for o in bpy.data.objects:
    if "door" in o.name.lower(): print("I DOOR",o.name,[round(v,2) for v in o.matrix_world.translation],"ANIM" if o.animation_data else "")
