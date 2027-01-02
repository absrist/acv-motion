# whatis.py -- frame x y [x y ...]   which object stands at these pixels (1920x1080) of the camera picture
import bpy, sys
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; f=int(a[0]); sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); cam=sc.camera.evaluated_get(dg); fr=cam.data.view_frame(scene=sc); m=cam.matrix_world
tl,tr,br,bl=None,None,None,None
xs=[v.x for v in fr]; ys=[v.y for v in fr]; z=fr[0].z
for i in range(1,len(a),2):
    x,y=float(a[i]),float(a[i+1]); p=Vector((min(xs)+(max(xs)-min(xs))*x/1920, max(ys)-(max(ys)-min(ys))*y/1080, z)); o=m.translation.copy(); d=((m@p)-o).normalized(); out=[]
    for k in range(6):
        ok,loc,n,idx,ob,mat=sc.ray_cast(dg,o+d*.001,d)
        if not ok: out.append("sky"); break
        ms=ob.data.materials[ob.evaluated_get(dg).data.polygons[idx].material_index].name if ob.type=="MESH" and len(ob.data.materials) and idx<len(ob.evaluated_get(dg).data.polygons) else "?"
        out.append("%s (%s) at %.2f m [%.2f %.2f %.2f]"%(ob.name,ms,(loc-m.translation).length,*loc)); o=loc+d*.002
    print("WHAT",f,x,y," | ".join(out))
