import bpy,sys
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; r=sc.render; r.resolution_x,r.resolution_y,r.resolution_percentage=1920,1080,100; r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=900/1920,1380/1920,1-270/1080,1; sc.cycles.samples=24; sc.cycles.device="CPU"; r.threads_mode="FIXED"; r.threads=7; r.use_motion_blur=False; r.image_settings.file_format="PNG"; r.use_persistent_data=True
c=sc.cycles; print("BB",c.max_bounces,c.transparent_max_bounces,c.volume_bounces); sc.frame_set(1)
for t in (c.transparent_max_bounces,64,200): c.transparent_max_bounces=t; r.filepath=f"{a[0]}/spot_{t}.png"; bpy.ops.render.render(write_still=True)
