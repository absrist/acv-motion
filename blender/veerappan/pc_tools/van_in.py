import bpy, mathutils
from mathutils import Vector
sc=bpy.context.scene; say=lambda *a: print("[v]",*a,flush=True); say("frames",sc.frame_start,sc.frame_end,"exp",sc.view_settings.exposure)
van=next(o for o in bpy.data.objects if o.name.startswith("ACV_ambulance") and o.parent is None); say(van.name,"anim",bool(van.animation_data))
for f in (1,20,40,48,60,72,84,96,120,200): sc.frame_set(f); say(f,"van",[round(v,2) for v in van.matrix_world.translation],"rot",[round(v,2) for v in van.rotation_euler],"cam",[round(v,2) for v in sc.camera.matrix_world.translation],"lens",round(sc.camera.data.lens,1),{o.name:[round(v,2) for v in o.rotation_euler] for o in bpy.data.objects if "door" in o.name.lower() and o.animation_data and o.type in("EMPTY","MESH")})
sc.frame_set(1); mi=van.matrix_world.inverted(); L=[]
for o in bpy.data.objects:
    if o.type=="MESH" and not o.hide_render and (o.name.startswith("ACV_ambulance") or "in_" in o.name or "bench" in o.name or "stretch" in o.name or "van" in o.name.lower()):
        c=[mi@(o.matrix_world@Vector(v)) for v in o.bound_box]; lo=[min(q[i] for q in c) for i in range(3)]; hi=[max(q[i] for q in c) for i in range(3)]
        L.append((o.name,[round(v,2) for v in lo],[round(v,2) for v in hi]))
for l in sorted(L)[:90]: say(*l)
for o in bpy.data.objects:
    if o.type=="LIGHT": say("light",o.name,o.data.type,round(o.data.energy,1),[round(v,2) for v in o.matrix_world.translation],[round(v,2) for v in o.data.color])
