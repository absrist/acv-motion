import ast
p="C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/chapter5/build_ch05_camp_v1.py"; s=open(p,encoding="utf8",newline="").read(); nl="\r\n" if "\r\n" in s else "\n"
def r(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b.replace("\n",nl))
r('    if "halo" in q: c_ = q.constraints.new("TRACK_TO");','''    if "halo" in q:      # the glow stands .85 m behind its lantern, seen from the camera: in front of a man it washed out his far leg
        sc.frame_set(1); bpy.context.view_layer.update(); v_ = q.matrix_world.translation - cam.matrix_world.translation; v_.z = 0; q.location = v_.normalized() * E("HALOB", ".85")
    if "halo" in q: c_ = q.constraints.new("TRACK_TO");''')
r('bo = next(c for c in fg.children if c.name.endswith("_body")); ids = None'+nl+'    for f in [1] + list(range(GO, FRAMES + 3, 2)):','''bo = next(c for c in fg.children if c.name.endswith("_body")); ids = None; KY = bo.data.shape_keys
    for f, v in ((1, KY.key_blocks[0].frame), (GO - 14, KY.key_blocks[0].frame)): KY.eval_time = v; KY.keyframe_insert("eval_time", frame=f)      # until then he stands on both feet, then he shifts his weight and goes
    [setattr(k, "interpolation", "LINEAR") for c in W3.curves(KY.animation_data.action) for k in c.keyframe_points]
    for f in [1, GO - 14] + list(range(GO, FRAMES + 3, 2)):''')
ast.parse(s); open(p,"w",encoding="utf8",newline="").write(s); print("ok")
