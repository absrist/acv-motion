import ast,re
p="C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/chapter5/build_ch05_camp_v1.py"; s=open(p,encoding="utf8",newline="").read(); nl="\r\n" if "\r\n" in s else "\n"
i=s.index('    q = lamp("lampA", 0, 0, 0, E("LAMPW", "55"), 1.7)'); j=s.index('if SHOT == "S09":',i); old=s[i:j]; assert old.count(nl)==3,old.count(nl)
new='''    # 26 Dec: a lantern alone hung in the air, so a man holds it. He stands still with it, then he walks off, deeper into the trees
    import people3d as PP, walk3d as W3
    q = lamp("lampA", 0, 0, 0, E("LAMPW", "55"), 1.7); LAMPS.append(q); GO = int(E("GO", "205")); x0, y0, sl, Hh, SPD = E("MX", "4.75"), E("MY", "12.6"), E("MSL", ".20"), 1.70, E("MSPD", "1.0"); pth = lambda y: x0 + sl * (y - y0)
    col = bpy.data.collections.get("ACV_people") or bpy.data.collections.new("ACV_people"); col.name in C.col().children or C.col().children.link(col)
    fg = PP.person("ACV_fig_0", "man-trousers", Hh, False, col); fg.location = (x0, y0, gf(x0, y0) - .012); PP.look(fg, "guard"); W3.walk(fg, frames=(GO, FRAMES + 2), phase=0.0, speed=SPD, ground=lambda x, y: gf(x, y), path=pth); bo = next(c for c in fg.children if c.name.endswith("_body")); ids = None
    for f in [1] + list(range(GO, FRAMES + 3, 2)):      # the lantern hangs in his right hand: we follow that hand
        bpy.context.scene.frame_set(f); ev = bo.evaluated_get(bpy.context.evaluated_depsgraph_get()); me_ = ev.data; co = np.empty(len(me_.vertices) * 3, np.float32); me_.vertices.foreach_get("co", co); mw = np.array(ev.matrix_world); co = co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
        if ids is None:
            rel = co - np.array([x0, y0, gf(x0, y0)]); ok = np.where((rel[:, 2] > .36 * Hh) & (rel[:, 2] < .52 * Hh) & (rel[:, 0] > .11 * Hh))[0]; ok = ok[np.argsort(rel[ok, 2])]; ids = ok[:max(20, len(ok) // 6)]; print("[camp] hand", len(ok), rel[ids].mean(0).round(3))
        h_ = co[ids].mean(0); a_ = max(0, f - GO) / 24 * 5.2; sw = min(1, max(0, f - GO) / 24); q.location = (h_[0] + .03, h_[1] + .02, h_[2] - .215); q.rotation_euler = (.09 * math.sin(a_) * sw, .03 * math.sin(a_ * .5) * sw, 0); q.keyframe_insert("location", frame=f); q.keyframe_insert("rotation_euler", frame=f)
'''.replace("\n",nl)
s=s[:i].rstrip(" ")+new+s[j:]; ast.parse(s); open(p,"w",encoding="utf8",newline="").write(s); print("ok")
