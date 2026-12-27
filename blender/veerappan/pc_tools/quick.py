# small stills of a scene as it is: blender -b x.blend -y --python quick.py -- <prefix> <samples> <w> <h> f,f
import bpy, sys
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; r=sc.render; r.resolution_x,r.resolution_y,r.resolution_percentage=int(a[2]),int(a[3]),100; r.engine="CYCLES"; sc.cycles.samples=int(a[1]); sc.cycles.use_denoising=True; p=bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type="OPTIX"; p.get_devices(); [setattr(d,"use",d.type=="OPTIX") for d in p.devices]; sc.cycles.device="GPU"; r.use_motion_blur=False; r.use_persistent_data=True; r.image_settings.file_format="PNG"; r.image_settings.color_depth="8"
for f in a[4].split(","): sc.frame_set(int(f)); r.filepath=f"{a[0]}_{f}.png"; bpy.ops.render.render(write_still=True)
