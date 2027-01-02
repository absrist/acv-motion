# Shots 4.4 and 4.9, 100 Feet Road (run inside render_still.py with UL_BLOCK=street_block.py, scene = UL_PLACE=onekm). Mac, 3 Jan 2027.
# Textured vehicles (kit v2) with every wheel on the road, two-wheelers in red, wet road after rain, painted houses, and shops, window frames, AC units and pipes near the camera.
# Env: ST_WET (0 = dry, .8), ST_FRONTS = how far from the camera the houses get detail (m), ST_ALL=1 = all walls around ST_EYE, for a camera that flies through; ST_EYE = x,y of the camera (the same for every view of one shot, so nothing changes between stills)
HERE = os.path.dirname(os.path.abspath(__file__)); WET = float(E("ST_WET", ".8")); EYE = tuple(float(v) for v in E("ST_EYE", "-5258,1900").split(","))
if WET > 0:      # mirror puddles only on roads; open ground is damp, never a sheet of water (user, 2 Jan: "sunk in a river")
    _t = open(os.path.join(HERE, "night_block.py")).read(); _t = _t[_t.index("# ---- everything is wet"):_t.index("WATP = ")]; a_ = 'wet("UL_ground", .5, .12, .6, .1, .5, .66)'; assert a_ in _t; exec(_t.replace(a_, 'wet("UL_ground", .66, .5, .85, .1, .5, .66)').replace('wet("UL_roof", .55, .05, .5,', 'wet("UL_roof", .72, .16, .6,'))
if WET > 0: [wet(k, .62, .18, .5, 1.2) for k in ("UL_kerb", "UL_kerb_black", "UL_kerb_white", "UL_kerb_yellow")]
# ---- all houses get a light colour, a third stays white ----
_o = bpy.data.objects["UL_buildings"].data; nf = len(_o.polygons); bid = np.empty(nf, np.float32); _o.attributes["bid"].data.foreach_get("value", bid); at_ = _o.attributes["bcol"]; kk = "vector" if at_.data_type == "FLOAT_VECTOR" else "color"; n3 = 3 if kk == "vector" else 4; v = np.empty(nf * n3, np.float32); at_.data.foreach_get(kk, v); v = v.reshape(nf, n3)
hx_ = lambda h: [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))]; PNT = np.array([hx_(h) for h in ("#E9DCC0", "#E3C4AE", "#C4D2D6", "#CFD9C4", "#E4D79C", "#D2C0AC", "#EDE9E0", "#D9D4CA", "#E6B79B", "#B9C7CF")], np.float32)
ub, inv = np.unique(bid, return_inverse=True); rp_ = np.random.default_rng(44); pick = rp_.integers(0, len(PNT), len(ub)); keep = rp_.random(len(ub)) < .34; k_ = np.where(keep, 0., .7)[inv][:, None]; v[:, :3] = v[:, :3] * (1 - k_) + PNT[pick[inv]] * k_; at_.data.foreach_set(kk, v.astype(np.float32).ravel())
# ---- vehicles ----
RED2 = [("#C9281E", .5), ("#E0301F", .5)]; exec(open(os.path.join(HERE, "kit2.py")).read()); k2_swap(NIGHT, WET, pal={"scooter": RED2, "motorbike": RED2} if float(E("ST_RED", ".85")) > 0 else None); k2_settle()
if float(E("ST_RED", ".85")) > 0:      # from the air you mostly see the rider, so jacket and helmet go red too: 612 of the 900 must be easy to see
    for kd in ("scooter", "motorbike"):
        for me in K2[kd]:
            z = np.array([q.co.z for q in me.vertices], np.float32); w_ = np.clip((z - .84) / .1, 0, 1) * (1 - np.clip((z - 1.33) / .03, 0, 1) * (1 - np.clip((z - 1.40) / .03, 0, 1))); (me.attributes.get("redf") or me.attributes.new("redf", "FLOAT", "POINT")).data.foreach_set("value", w_)
            for m in me.materials:
                if not m or not m.node_tree or "ST_red" in m.node_tree.nodes: continue
                t = m.node_tree; pb = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); i_ = pb.inputs["Base Color"]
                if not i_.links: continue
                src = i_.links[0].from_socket; A_ = t.nodes.new("ShaderNodeAttribute"); A_.attribute_name = "redf"; A_.name = "ST_red"; lum = t.nodes.new("ShaderNodeRGBToBW"); t.links.new(src, lum.inputs[0]); mr_ = t.nodes.new("ShaderNodeMapRange"); t.links.new(lum.outputs[0], mr_.inputs[0]); mr_.inputs[1].default_value, mr_.inputs[2].default_value, mr_.inputs[3].default_value, mr_.inputs[4].default_value = 0., .25, .45, 1.25; rd_ = t.nodes.new("ShaderNodeMix"); rd_.data_type = "RGBA"; rd_.blend_type = "MULTIPLY"; rd_.inputs[0].default_value = 1.; rd_.inputs[6].default_value = (*_k2l("#D8281C"), 1); t.links.new(mr_.outputs[0], rd_.inputs[7])
                f_ = t.nodes.new("ShaderNodeMath"); f_.operation = "MULTIPLY"; f_.inputs[1].default_value = float(E("ST_RED", ".85")); t.links.new(A_.outputs["Fac"], f_.inputs[0]); mx_ = t.nodes.new("ShaderNodeMix"); mx_.data_type = "RGBA"; t.links.new(f_.outputs[0], mx_.inputs[0]); t.links.new(src, mx_.inputs[6]); t.links.new(rd_.outputs[2], mx_.inputs[7]); t.links.new(mx_.outputs[2], i_)
# ---- detail on the houses; shops only on walls that face the road ----
c_ = np.array([q.co[:2] for n_ in ("UL_lane_1", "UL_lane_-1") for q in bpy.data.objects[n_].data.vertices]); c_ = c_[c_[:, 1].argsort()]; yb = np.arange(c_[0, 1], c_[-1, 1], 8.); xb = np.array([c_[np.abs(c_[:, 1] - y) < 9][:, 0].mean() for y in yb])
def _shop(m_, n_): dx = float(np.interp(m_[1], yb, xb)) - float(m_[0]); return 12 < abs(dx) < 36 and float(n_[0]) * np.sign(dx) > .8
if float(E("ST_FRONTS", "260")) > 0: exec(open(os.path.join(HERE, "fronts.py")).read()); fronts(EYE, float(E("ST_FRONTS", "260")), _shop, allsides=E("ST_ALL", "0") == "1")
