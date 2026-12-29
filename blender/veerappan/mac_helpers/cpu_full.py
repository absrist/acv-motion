import bpy,sys
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; r=sc.render; r.resolution_x,r.resolution_y,r.resolution_percentage=1920,1080,100; sc.cycles.samples=24; sc.cycles.device="CPU"; r.threads_mode="FIXED"; r.threads=7; r.use_motion_blur=False; r.image_settings.file_format="PNG"; r.use_persistent_data=True
try: sc.cycles.use_denoising=True; sc.cycles.denoiser="OPENIMAGEDENOISE"
except Exception as e: print(e)
for f in eval(a[1]): sc.frame_set(f); r.filepath=f"{a[0]}/f_{f:04d}.png"; bpy.ops.render.render(write_still=True)
