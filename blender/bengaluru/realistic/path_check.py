"""How close does a flying camera come to houses, trees and lamps? A soft curve through 3 points, 61 steps, 160 rays each. Points: x,y,height over the scene level.
  blender -b --factory-startup --python path_check.py -- <scene.blend> <name> "x,y,h" "x,y,h" "x,y,h"      (height leads a little: t ** .75)"""
import bpy, sys, math, numpy as np
from mathutils import Vector
f, name, *P = sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=f); sc=bpy.context.scene; L=sc.get("ul_lvl",1.0); dg=bpy.context.evaluated_depsgraph_get(); P=np.array([[float(v) for v in p.split(",")] for p in P])
def path(t):   # a soft curve through the 3 points (quadratic), eased in and out
    t=t*t*(3-2*t); a,b,c=P; q=lambda t: a*(1-t)*(1-2*t)+b*4*t*(1-t)+c*t*(2*t-1); r=q(t); r[2]=q(t**.75)[2]; return r
gs=[Vector((math.cos(i*2.39996)*math.sqrt(1-(1-2*(i+.5)/160)**2), math.sin(i*2.39996)*math.sqrt(1-(1-2*(i+.5)/160)**2), 1-2*(i+.5)/160)) for i in range(160)]; worst=(1e9,)
for k in range(61):
    p=path(k/60); o=Vector((p[0],p[1],p[2]+L)); best=(1e9,"")
    for d in gs:
        h,loc,_,_,ob,_=sc.ray_cast(dg,o,d,distance=60)
        if h and (loc-o).length<best[0]: best=((loc-o).length,ob.name)
    if best[0]<worst[0]: worst=(best[0],best[1],round(k/60,2),p.round(1).tolist())
    if best[0]<3: print("CLEAR",name,"t",round(k/60,2),p.round(1).tolist(),"nearest",round(best[0],2),best[1])
print("CLEAR",name,"closest on the whole way",worst)
