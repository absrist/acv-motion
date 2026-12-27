import bpy
sc=bpy.context.scene; sc.frame_set(1)
for o in bpy.data.objects:
    if o.type=="MESH" and max(o.dimensions)>2.5 and not o.name.startswith(("ACV_van","ACV_ambulance_")): print("I",o.name,[round(v,2) for v in o.matrix_world.translation],[round(v,2) for v in o.dimensions],len(o.data.vertices),"hide" if o.hide_render else "",[m.name for m in o.data.materials if m][:2])
r=bpy.data.objects.get("ACV_ambulance"); print("I root",r and [round(v,3) for v in r.matrix_world.translation], r and [round(v,3) for v in r.matrix_world.to_euler()], r and r.rotation_mode)
b=[o for o in bpy.data.objects if o.name.startswith("ACV_ambulance_body")]; print("I body",[(o.name,[(m.name,m.type) for m in o.modifiers],[x.name for x in o.data.materials]) for o in b])
for x,y in ((-.35,-3),(-.35,-5),(2,-4),(4,-3),(6,2.6),(-3,-9),(-.3,-10),(3,-8)):
    h=sc.ray_cast(bpy.context.view_layer.depsgraph,(x,y,.6),(0,0,-1)); print("I ground",x,y,round(h[1].z,3) if h[0] else None,h[4].name if h[0] else "")
