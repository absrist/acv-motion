import sys,bpy,math,numpy as np
V="C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/figures"; sys.path.insert(0,V); import people3d as PP, pose3d as PO
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.35,.40,.40,1); w.node_tree.nodes["Background"].inputs[1].default_value=.7
i=0
for how in ("stand_aim","kneel_aim","ready"):
    for rz in (0,90,35): f=PO.cop("c%d"%i,how); f.location=(i*1.05,0,0); f.rotation_euler.z=math.radians(rz); i+=1; print("COP",how,[round(v,2) for v in f["muzzle"]])
me=bpy.data.meshes.new("g"); me.from_pydata([(-3,-4,0),(12,-4,0),(12,6,0),(-3,6,0)],[],[(0,1,2,3)]); g=bpy.data.objects.new("g",me); sc.collection.objects.link(g)
l=bpy.data.lights.new("k","SUN"); l.energy=3; o=bpy.data.objects.new("k",l); o.rotation_euler=(.9,.1,-.5); sc.collection.objects.link(o)
c=bpy.data.cameras.new("c"); c.type="ORTHO"; c.ortho_scale=9.8; co=bpy.data.objects.new("c",c); co.location=(4.2,-6,1.6); co.rotation_euler=(math.radians(83),0,0); sc.collection.objects.link(co); sc.camera=co
sc.render.engine="CYCLES"; sc.cycles.samples=16; sc.render.resolution_x=1900; sc.render.resolution_y=470; sc.render.filepath="C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/am/poses.png"
p=bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type="OPTIX"; p.get_devices(); [setattr(d,"use",True) for d in p.devices]; sc.cycles.device="GPU"; bpy.ops.render.render(write_still=True)
