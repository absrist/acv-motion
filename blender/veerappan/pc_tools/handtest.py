import sys,bpy,math
from mathutils import Vector
V="C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/figures"; sys.path.insert(0,V); import people3d as PP, pose3d as PO
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.35,.40,.40,1); w.node_tree.nodes["Background"].inputs[1].default_value=1.2
D=Vector((0,0,-.232)); VAR=[None]
for i,v in enumerate(VAR):
    ex={} if v is None else dict(Lhand=PO.at(*v[0])+D,Lgrip=v[1])
    for j,rz in enumerate((-25,60,-60,20)): f=PO.cop("c%d%d"%(i,j),"kneel_aim",extra=ex); f.location=(j*1.05,0,0); f.rotation_euler.z=math.radians(rz)
l=bpy.data.lights.new("k","SUN"); l.energy=3; o=bpy.data.objects.new("k",l); o.rotation_euler=(.9,.1,-.5); sc.collection.objects.link(o)
c=bpy.data.cameras.new("c"); c.type="ORTHO"; c.ortho_scale=4.3; co=bpy.data.objects.new("c",c); co.location=(1.6,-6,1.55); co.rotation_euler=(math.radians(83),0,0); sc.collection.objects.link(co); sc.camera=co
sc.render.engine="CYCLES"; sc.cycles.samples=16; sc.render.resolution_x=1900; sc.render.resolution_y=720; sc.render.filepath=S0="C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/am/hands.png"
p=bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type="OPTIX"; p.get_devices(); [setattr(d,"use",True) for d in p.devices]; sc.cycles.device="GPU"; bpy.ops.render.render(write_still=True)
