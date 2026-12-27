import sys,bpy,numpy as np
V="C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/figures"; sys.path.insert(0,V); import people3d as PP, walk3d as W
bpy.ops.wm.read_factory_settings(use_empty=True)
for kind in ("man-trousers","leader-olive"):
    me=PP.load(kind); n=len(me.vertices); a=np.empty(n*3,np.float32); me.vertices.foreach_get("co",a); a=a.reshape(-1,3)
    print("KIND",kind,n)
    for z in np.arange(.40,.90,.03):
        s=a[np.abs(a[:,2]-z)<.012]; h,_=np.histogram(s[:,0],bins=np.arange(-.22,.2201,.02)); arm=s[s[:,0]>.11]; al=s[s[:,0]<-.11]
        print("Z %.2f"%z," ".join("%3d"%v for v in h),"| R arm y %.3f..%.3f x %.3f..%.3f"%((arm[:,1].min(),arm[:,1].max(),arm[:,0].min(),arm[:,0].max()) if len(arm) else (0,0,0,0)),"| L y %.3f..%.3f"%((al[:,1].min(),al[:,1].max()) if len(al) else (0,0)))
sc=bpy.context.scene; w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.35,.40,.40,1); w.node_tree.nodes["Background"].inputs[1].default_value=.6
for i,(k,rz) in enumerate((("man-trousers",0),("man-trousers",90),("leader-olive",0),("leader-olive",90),("rifle",0))):
    if k=="rifle": o=bpy.data.objects.new("r",PP.load("rifle")); sc.collection.objects.link(o); o.location=(i*.9,0,.9); print("RIFLE",[tuple(round(v,3) for v in c) for c in (o.bound_box[0],o.bound_box[6])]); continue
    f=PP.person("t%d"%i,k,1.7); f.location=(i*.9,0,0); f.rotation_euler.z=np.radians(rz)
l=bpy.data.lights.new("k","SUN"); l.energy=3; o=bpy.data.objects.new("k",l); o.rotation_euler=(.9,.1,-.5); sc.collection.objects.link(o)
c=bpy.data.cameras.new("c"); c.type="ORTHO"; c.ortho_scale=4.9; co=bpy.data.objects.new("c",c); co.location=(1.9,-6,.95); co.rotation_euler=(np.pi/2,0,0); sc.collection.objects.link(co); sc.camera=co
sc.render.engine="CYCLES"; sc.cycles.samples=16; sc.render.resolution_x=1500; sc.render.resolution_y=640; sc.render.filepath="C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/am/rest.png"
p=bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type="OPTIX"; p.get_devices(); [setattr(d,"use",True) for d in p.devices]; sc.cycles.device="GPU"; bpy.ops.render.render(write_still=True)
