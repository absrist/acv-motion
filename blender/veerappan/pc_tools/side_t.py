import bpy,sys,math
from mathutils import Vector
S="C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/am/"; sc=bpy.context.scene; sc.frame_set(1); cam=sc.camera; cam.animation_data_clear(); cam.data.animation_data_clear(); [cam.constraints.remove(c) for c in list(cam.constraints)]; cam.parent=None; print("I mode",cam.rotation_mode); cam.rotation_mode="XYZ"; cam.delta_rotation_euler=(0,0,0); cam.delta_location=(0,0,0); cam.data.dof.use_dof=False; print("I shift",cam.data.shift_x,cam.data.shift_y); cam.data.shift_x=cam.data.shift_y=0; sc.render.resolution_x,sc.render.resolution_y=800,450; sc.render.resolution_percentage=100; sc.cycles.samples=24; sc.render.use_motion_blur=False
p=bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type="OPTIX"; p.get_devices(); [setattr(d,"use",True) for d in p.devices]; sc.cycles.device="GPU"; sc.render.image_settings.file_format="PNG"; sc.render.image_settings.color_depth="8"
for o in bpy.data.objects:
    if o.parent and o.parent.name=="ACV_ambulance" or o.name.startswith("ACV_ambulance"):
        if o.type=="MESH" and any(k in o.name.lower() for k in ("win","glass","pane","side","wall")): print("I",o.name,[round(v,2) for v in o.matrix_world.translation],[round(v,2) for v in o.dimensions],[m.name for m in o.data.materials][:3])
for i,(a,b,l) in enumerate([((6.6,-4.9,1.0),(-.3,-3.1,1.30),30),((-6.8,-5.6,1.05),(-.5,-3.1,1.30),30),((5.2,-7.4,.9),(-.3,-3.2,1.30),28),((-5.4,-7.6,1.0),(-.4,-3.2,1.30),28)]):
    cam.location=a; cam.rotation_euler=(Vector(b)-Vector(a)).to_track_quat("-Z","Y").to_euler(); cam.data.lens=l; sc.render.filepath=S+"side%d.png"%i; bpy.ops.render.render(write_still=True)
