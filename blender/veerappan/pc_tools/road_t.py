import bpy, sys
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; r=sc.render; say=lambda *x: print("[r]",*x,flush=True)
say("frames",sc.frame_start,sc.frame_end,"samples",sc.cycles.samples,"exp",sc.view_settings.exposure,"look",sc.view_settings.look,"cam",sc.camera.name,[round(v,2) for v in sc.camera.location],"vol step",getattr(sc.cycles,"volume_step_rate",None))
for o in bpy.data.objects:
    if o.parent is None and o.name.startswith(("ACV_lorry","ACV_ambulance")): say(o.name,[round(v,2) for v in o.location],[round(v,3) for v in o.rotation_euler],"children",len(o.children_recursive))
r.resolution_x,r.resolution_y,r.resolution_percentage=int(a[1]),int(a[2]),100; sc.cycles.samples=int(a[3]); p=bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type="OPTIX"; p.get_devices(); [setattr(d,"use",d.type=="OPTIX") for d in p.devices]; sc.cycles.device="GPU"; r.image_settings.color_depth="8"
sc.frame_set(int(a[4])); r.filepath=a[0]; bpy.ops.render.render(write_still=True); say("done")
