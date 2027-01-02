# what stands close to a walking line?  blender -b X.blend --python near_path.py -- x0 y0 x1 y1 radius
import bpy, sys
from mathutils import Vector
a=[float(v) for v in sys.argv[sys.argv.index("--")+1:]]; p0,p1=Vector((a[0],a[1],0)),Vector((a[2],a[3],0)); R=a[4]; d=(p1-p0); L=d.length; d.normalize(); sc=bpy.context.scene; out=[]
for o in sc.objects:
    if o.type!="MESH" or o.hide_render or o.name.startswith(("ACV_forest_floor","ACV_camp_ground","ACV_mist","ACV_nagappa")): continue
    vs=o.data.vertices; n=len(vs)
    if not n: continue
    st=max(1,n//4000); best=9; hi=0; M=o.matrix_world
    for i in range(0,n,st):
        q=M@vs[i].co
        if q.z>2.0: continue
        t=max(0,min(L,(Vector((q.x,q.y,0))-p0).dot(d))); r=(Vector((q.x,q.y,0))-(p0+d*t)).length
        if r<best: best=r; at=(round(q.x,2),round(q.y,2),round(q.z,2),round(t,1))
        if r<R: hi=max(hi,q.z)
    if best<R: out.append((round(best,2),o.name,at,"top",round(hi,2)))
for r in sorted(out)[:40]: print("NEAR",*r)
