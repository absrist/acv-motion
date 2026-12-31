import bpy, mathutils, sys
a=sys.argv[sys.argv.index("--")+1:]; out=a[0]
s=bpy.context.scene; c=s.camera; d=c.data.dof; o=bpy.data.objects["ACV_press_sheet"]
p=bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type="METAL"; p.get_devices()
for v in p.devices: v.use=v.type=="METAL"
s.cycles.device="GPU"; s.cycles.samples=64; s.cycles.use_denoising=True; s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=1920,1080,100
s.render.image_settings.file_format="PNG"
for f,k,fs in ((384,.18,5.6),(384,.30,8.0),(1,.30,8.0)):
    s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); inv=c.evaluated_get(dg).matrix_world.inverted()
    vs=[o.matrix_world@v.co for v in o.evaluated_get(dg).data.vertices]; y0=min(v.y for v in vs); y1=max(v.y for v in vs); yk=y0+k*(y1-y0)
    band=[-(inv@v).z for v in vs if abs(v.y-yk)<.02]; z=sum(band)/len(band)
    ad=c.data.animation_data
    if ad: c.data.animation_data_clear()
    d.focus_distance=z; d.aperture_fstop=fs
    s.render.filepath="%s/f%04d_k%d_f%s.png"%(out,f,k*100,fs); bpy.ops.render.render(write_still=True); print("DONE",f,k,fs,"focus %.3f"%z,flush=True)
