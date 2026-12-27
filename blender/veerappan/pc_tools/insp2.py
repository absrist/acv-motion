import bpy,sys
sc=bpy.context.scene; sc.frame_set(1); print("I",sc.frame_start,sc.frame_end,"exp",round(sc.view_settings.exposure,2))
for o in bpy.data.objects:
    if o.type=="LIGHT": print("I LIGHT",o.name,o.data.type,round(o.data.energy,2),[round(v,2) for v in o.matrix_world.translation],o.parent.name if o.parent else "")
    if o.name.startswith(("ACV_cab_back","ACV_cab_head","ACV_cab_mirror","ACV_cab_hub","ACV_cab_cushion","ACV_ambulance_door","ACV_van_","ACV_ambulance_side","ACV_ambulance_win")): print("I",o.name,[round(v,2) for v in o.matrix_world.translation],[round(v,2) for v in o.dimensions])
for f in (1,150,288,528):
    sc.frame_set(f); c=sc.camera; m=c.matrix_world; d=-(m.to_3x3().col[2]); print("I cam",f,[round(v,2) for v in m.translation],[round(v,2) for v in d],round(c.data.lens,1))
