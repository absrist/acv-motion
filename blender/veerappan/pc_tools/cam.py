# camera of a scene at some frames, and the objects near the middle: blender -b x.blend -y --python cam.py -- frame,frame
import bpy, sys, math
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; print("[cam]",bpy.data.filepath.split("\\")[-1],"frames",sc.frame_start,sc.frame_end,"res",sc.render.resolution_x,sc.render.resolution_y,"exposure",round(sc.view_settings.exposure,2),sc.view_settings.look)
for f in a[0].split(","):
    sc.frame_set(int(f)); c=sc.camera; m=c.matrix_world; d=m.to_quaternion()@__import__("mathutils").Vector((0,0,-1)); print("[cam] f",f,"pos",[round(v,2) for v in m.translation],"looks",[round(v,2) for v in d],"lens",round(c.data.lens,1),"focus",round(c.data.dof.focus_distance,2) if c.data.dof.use_dof else "-","fstop",round(c.data.dof.aperture_fstop,2),"mode",c.rotation_mode)
from collections import Counter
k=Counter(o.name.split(".")[0][:22] for o in bpy.data.objects); print("[cam] objects",dict(k.most_common(46)))
for o in bpy.data.objects:
    if o.type=="LIGHT": print("[cam] light",o.name,o.data.type,round(o.data.energy,2),[round(v,2) for v in o.data.color],"at",[round(v,2) for v in o.matrix_world.translation])
