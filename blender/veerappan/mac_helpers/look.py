import bpy,sys
from bpy_extras.object_utils import world_to_camera_view as W
s=bpy.context.scene; f=int(sys.argv[sys.argv.index("--")+1]); s.frame_set(f); c=s.camera; d=c.data; r=s.render
print("Q",r.resolution_x,r.resolution_y,r.resolution_percentage,"frames",s.frame_start,s.frame_end,"dof",d.dof.use_dof,"fstop",d.dof.aperture_fstop,"focus",d.dof.focus_object and d.dof.focus_object.name,round(d.dof.focus_distance,3),"lens",round(d.lens,2),"samples",s.cycles.samples,"thr",s.cycles.adaptive_threshold,"view",s.view_settings.view_transform,s.view_settings.look,"comp",s.use_nodes if hasattr(s,'use_nodes') else '',r.film_transparent,[ (m.type) for m in c.constraints])
if d.dof.focus_object: print("Q focus dist",(d.dof.focus_object.matrix_world.translation-c.matrix_world.translation).length)
for o in s.objects:
    if o.type=="MESH" and not o.hide_render:
        p=o.matrix_world@(sum((__import__("mathutils").Vector(b) for b in o.bound_box),__import__("mathutils").Vector())/8); v=W(s,c,p)
        if .25<v.x<.8 and .35<v.y<.9 and v.z>0 and max(o.dimensions)<3: print("Q  %-34s x %.2f top %.2f dist %.2f size %.2f"%(o.name,v.x,1-v.y,v.z,max(o.dimensions)))
