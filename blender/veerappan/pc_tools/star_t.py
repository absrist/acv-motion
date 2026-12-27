import bpy,sys
S="C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/am/"; sc=bpy.context.scene; print("VT",sc.view_settings.view_transform,sc.view_settings.look,round(sc.view_settings.exposure,2)); sc.render.use_border=True; sc.render.use_crop_to_border=True; W,H=1920,1080; x0,x1,y0,y1=520,740,650,840; sc.render.border_min_x,sc.render.border_max_x=x0/W,x1/W; sc.render.border_min_y,sc.render.border_max_y=1-y1/H,1-y0/H; sc.cycles.samples=48
p=bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type="OPTIX"; p.get_devices(); [setattr(d,"use",True) for d in p.devices]; sc.cycles.device="GPU"
stars=[m for m in bpy.data.materials if m.name.startswith("ACV_flash_star")]; glows=[m for m in bpy.data.materials if m.name.startswith("ACV_flash_glow")]
for i,(c,s,g) in enumerate([((1,.13,.04),1.0,.85),((1,.06,.02),1.0,.55),((1,.10,.02),.45,.55),((1,.20,.03),1.2,.45),((1,.05,.015),.6,.35)]):
    for m in stars: e=next(n for n in m.node_tree.nodes if n.type=="EMISSION"); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=s
    for m in glows:
        for n in m.node_tree.nodes:
            if n.type=="MATH" and n.operation=="MULTIPLY" and not n.inputs[1].is_linked: n.inputs[1].default_value=g
    sc.render.filepath=S+"star%d.png"%i; bpy.ops.render.render(write_still=True)
