import bpy
sc = bpy.context.scene; print("[k] frames", sc.frame_start, sc.frame_end, "res", sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage, "denoise", sc.cycles.use_denoising, sc.cycles.denoiser, "adaptive", sc.cycles.use_adaptive_sampling, round(sc.cycles.adaptive_threshold, 4), "blur", sc.render.use_motion_blur)
for o in bpy.data.objects:
    ad = o.animation_data
    if ad and ad.action:
        for fc in (c for l in ad.action.layers for s in l.strips for b in s.channelbags for c in b.fcurves): print("[k]", o.name, fc.data_path, fc.array_index, fc.extrapolation, [(round(k.co[0], 1), round(k.co[1], 4), k.interpolation) for k in fc.keyframe_points][:6])
        for c in o.constraints: print("[k] constraint", o.name, c.type, getattr(c, "target", None))
print("[k] mist", [(w.name, w.mist_settings.start, w.mist_settings.depth, w.mist_settings.falloff) for w in bpy.data.worlds])
for o in bpy.data.objects:
    if o.type == "CAMERA": print("[k] cam", o.name, [round(v, 3) for v in o.location], [round(v, 4) for v in o.rotation_euler], o.data.lens, o.data.dof.use_dof, round(o.data.dof.focus_distance, 2), o.data.dof.aperture_fstop)
