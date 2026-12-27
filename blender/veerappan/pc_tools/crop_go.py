import bpy, sys      # only the part of the picture round the man, full resolution, few samples
s=bpy.context.scene; r=s.render; r.use_border=True; r.use_crop_to_border=True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = .40,.58,.44,.68
p=bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type="OPTIX"; p.get_devices(); [setattr(d,"use",d.type=="OPTIX") for d in p.devices]; s.cycles.device="GPU"; s.cycles.samples=24; r.use_persistent_data=True
for f in [int(v) for v in sys.argv[sys.argv.index("--")+2].split(",")]: s.frame_set(f); r.filepath=f"{sys.argv[sys.argv.index('--')+1]}{f:04d}.png"; bpy.ops.render.render(write_still=True)
