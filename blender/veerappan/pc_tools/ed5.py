import ast
B="C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/"
def edit(p, reps):
    s=open(B+p,encoding="utf8").read()
    for a,b in reps:
        assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    ast.parse(s); open(B+p,"w",encoding="utf8",newline="\n").write(s); print("ok",p)
edit("chapter5/build_ch05_camp_v1.py", [
('for i in range(900 if not DAWN else 110):','for i in range(900 if SHOT == "S01" else 0):      # only where the sky is open: 1 lonely star between trunks looks like a fault'),
('math.radians(rs.uniform(5, 60)); o = bpy','math.radians(rs.uniform(13, 60)); o = bpy')])
edit("chapter5/build_ch05_gopinatham_v1.py", [
('E("AZ", "90" if SHOT == "S13" else "118")','E("AZ", "140" if SHOT == "S13" else "118")'),
('E("ELEV", "17")','E("ELEV", "34" if SHOT == "S13" else "17")'),
('(.40 + .05 * math.sin(3 * t + 1) + .035 * math.sin(7 * t) + .02 * math.sin(13 * t + 2)) * math.cos(t) * 1.12, PY_ + (.36 + .05 * math.sin(2 * t) + .03 * math.sin(6 * t + 1) + .02 * math.sin(11 * t)) * math.sin(t)','(.43 + .05 * math.sin(2 * t + 1) + .016 * math.sin(5 * t)) * math.cos(t) * 1.05, PY_ + (.38 + .04 * math.sin(2 * t + 2) + .016 * math.sin(4 * t + 1)) * math.sin(t)'),
('"#3e3d39", "#5d5b55", (.08, .30)','"#4c4a45", "#6d6a63", (.12, .34)'),
('mixin(soil, "trk", "#c4b492")','''def ribbon():      # the track itself: a fine strip on the ground, 2 worn wheel lines, soft uneven edges
    S_ = 1500; c = curve(TRK, S_); tn = np.gradient(c, axis=0); tn /= np.linalg.norm(tn, axis=1)[:, None]; nx, ny = tn[:, 1], -tn[:, 0]; nw = 24; W_ = 2.1; V, F_, ed, ru = [], [], [], []; arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    us = np.linspace(-1, 1, nw + 1); X = c[:, 0][:, None] + nx[:, None] * us * W_; Y = c[:, 1][:, None] + ny[:, None] * us * W_; Z = np.maximum(C.ground_z(FL, X.ravel(), Y.ravel()), H(X, Y).ravel() - .05).reshape(X.shape) + .07 - .035 * (np.exp(-((np.abs(us) - .40) / .11) ** 2)) + .02 * Q.fbm(X, Y, .9, 3, 17); wob = .20 * Q.fbm(X, Y, 1.6, 3, 5)
    e_ = np.clip((1 - np.abs(us) + wob) / .34, 0, 1); r_ = np.exp(-((np.abs(us) - .40) / .14) ** 2) * np.ones_like(X); V = list(zip(X.ravel(), Y.ravel(), Z.ravel())); F_ = [(j * (nw + 1) + i, j * (nw + 1) + i + 1, (j + 1) * (nw + 1) + i + 1, (j + 1) * (nw + 1) + i) for j in range(S_ - 1) for i in range(nw)]
    mt = photo_grey("ACV_track_earth", "gravelly_sand", "#7a6f5a", "#b7a98c", (.85, .98), .34, nstr=.6); o = K.mesh("ACV_track", V, F_, mt); o.data.attributes.new("edge", "FLOAT", "POINT").data.foreach_set("value", e_.ravel().astype(np.float32)); o.data.attributes.new("rut", "FLOAT", "POINT").data.foreach_set("value", r_.ravel().astype(np.float32)); mixin(mt, "rut", "#c9bb9d"); o.visible_shadow = False
    N, L = mt.node_tree.nodes, mt.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); out = next(n for n in N if n.type == "OUTPUT_MATERIAL"); a = N.new("ShaderNodeAttribute"); a.attribute_name = "edge"; tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); L.new(a.outputs["Fac"], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(B.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
mixin(soil, "trk", "#6f6752"); ribbon()'''),
])
edit("chapter5/farm_day_v1.py", [
('"#6c6352", "#a99d84", .34), "ACV_lane','"#5f5c54", "#97938a", .34), "ACV_lane'),('"#6f6655", "#b3a78d"','"#66635b", "#a5a196"'),('"#5f5747", "#978c75"','"#54524a", "#8a867c"'),('"#7a7160", "#b9ad95"','"#6c6a62", "#a8a59b"'),('"#5b6044", "#9a9b74"','"#4f5440", "#868a68"'),('"#646650", "#a2a07e"','"#585b49", "#8e8f73"'),('"#8d836f", "#c4b9a2"','"#7d7a71", "#b4b0a6"'),
('d.color = (1.0, .74, .44)','d.color = (1.0, .80, .55)'),('LOW, TOP, SK = (.86, .74, .55), (.46, .55, .56)','LOW, TOP, SK = (.74, .70, .60), (.42, .53, .55)'),('(.78, .68, .53)','(.70, .66, .57)')])
