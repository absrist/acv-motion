import bpy, sys, math, numpy as np
from mathutils import Vector
S="C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/am/"
src=open(S+"elbow2.py").read().split("import bmesh")[0]; exec(src)
f=PO.cop("ACV_wheel","wheel",height=1.7,look="police",coll=col,gun=False,hat=False); o=next(q for q in bpy.data.objects if q.name=="ACV_wheel_body")
m=bpy.data.materials.new("g"); m.use_nodes=True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.5,.5,.5,1); o.data.materials.clear(); o.data.materials.append(m)
[o.modifiers.remove(k) for k in list(o.modifiers)]
sc=bpy.context.scene; [bpy.data.objects.remove(q) for q in list(bpy.data.objects) if q.name in ("Cube","Light","Camera")]
s=bpy.data.objects.new("s",bpy.data.lights.new("s","SUN")); s.data.energy=3; s.rotation_euler=(.7,.3,0); col.objects.link(s); w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.3,.3,.3,1)
c=bpy.data.objects.new("c",bpy.data.cameras.new("c")); col.objects.link(c); sc.camera=c; c.data.lens=70; sc.render.engine="CYCLES"; sc.cycles.samples=16; sc.cycles.use_denoising=True; sc.cycles.device="CPU"; sc.render.resolution_x,sc.render.resolution_y=560,560; sc.view_settings.view_transform="Standard"
t=Vector((.05,.15,1.05))
for n,p in (("back",(-.35,-2.2,1.35)),("right",(2.3,-.2,1.2)),("top",(.9,-1.2,2.6))):
    c.location=p; c.rotation_euler=(t-Vector(p)).to_track_quat("-Z","Y").to_euler(); sc.render.filepath=S+f"EL_{n}.png"; bpy.ops.render.render(write_still=True)
