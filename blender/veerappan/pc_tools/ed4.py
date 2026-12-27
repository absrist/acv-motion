import ast
B="C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/"
def edit(p, reps):
    s=open(B+p,encoding="utf8").read()
    for a,b in reps:
        assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    ast.parse(s); open(B+p,"w",encoding="utf8",newline="\n").write(s); print("ok",p)
# ---- camp
edit("chapter5/build_ch05_camp_v1.py", [
('if not DAY and SHOT not in ("S09",): shelter(-4.35, 2.65, math.radians(38))',
'''def ridge(cx, cy, yaw, w=2.35, l=3.0, hr=1.62, he=.16):      # a cloth over a ridge rope: reads as a shelter from far off
    RZ = Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(yaw, 4, "Z"); W = lambda a, b, c: RZ @ Vector((a, b, c)); g0 = gz(cx, cy); nu, nv = 90, 80; V, F_ = [], []; cloth = solid("ACV_tarp_cloth", "#7d827c", .88); grain(cloth, 420, .35, .0012)
    for j in range(nv + 1):
        for i in range(nu + 1):
            u, v = i / nu, j / nv * 2 - 1; s_ = abs(v); tie = .5 + .5 * math.cos(2 * math.pi * 2 * u); a = (u - .5) * l * (1 - .035 * math.sin(math.pi * s_)); b = v * w / 2 * (1 - .07 * (1 - tie) * s_ ** 3); z = hr - .055 * math.sin(math.pi * u) - (hr - he) * s_ ** .93 - .075 * math.sin(math.pi * s_) + .07 * (1 - tie) * s_ ** 4
            z += (.016 * math.sin(19 * u + 4 * v) + .011 * math.sin(37 * u - 11 * v) + .012 * math.sin(8 * s_ + 6 * u)) * (.25 + s_); V.append(W(a, b, z + g0))
    F_ = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]; o = K.mesh("ACV_tarp", V, F_, cloth); so = o.modifiers.new("t", "SOLIDIFY"); so.thickness = .006
    for i, e_ in enumerate((-1, 1)):
        p, q = W(e_ * (l / 2 + .05), 0, 0), W(e_ * (l / 2 + 1.35), .1 * e_, 0); q.z = gz(q.x, q.y); C.cyl(f"ACV_tentpole_{i}", (p.x, p.y, gz(p.x, p.y) - .1), (p.x + .03, p.y, g0 + hr + .16), .036, M["pole"], seg=10, r2=.028); K.tube(f"ACV_tentrope_{i}", [(p.x, p.y, g0 + hr + .03), tuple((p + q) / 2 + Vector((0, 0, (g0 + hr) / 2 - .05))), tuple(q)], .007, M["jute"], 2)
        for j, t in enumerate((-.5, 0, .5)): a_ = W(t * l * .97, e_ * w / 2 * .99, he + g0 + .01); b_ = W(t * l * 1.02, e_ * (w / 2 + .42), 0); b_.z = gz(b_.x, b_.y) + .02; K.tube(f"ACV_tentrope_{i}{j}", [tuple(a_), tuple(b_)], .006, M["jute"], 2); C.cyl(f"ACV_peg_{i}{j}", (b_.x, b_.y, b_.z - .06), (b_.x, b_.y, b_.z + .12), .015, M["pole"], seg=7)
    P.flat_mat("ACV_mat_a", *W(.2, -.2, 0)[:2], 1.0, 1.9, yaw + math.pi / 2, M, g0 + .012); b_ = W(-.6, .55, 0); P.rolled("ACV_roll_a", b_.x, b_.y, 1.0, .12, yaw - .1, M["mat"], gz(b_.x, b_.y), turns=4)
if not DAY and SHOT not in ("S09",): ridge(E("TX", "-3.75"), E("TY", "2.9"), math.radians(E("TYAW", "-32")))'''),
('l.data.color = (1, .60, .26); parts.append(l)',
 '''l.data.color = (1, .60, .26); l.visible_glossy = False; parts.append(l)
    for k_ in range(4): a_ = math.pi / 4 + k_ * math.pi / 2; parts.append(C.cyl(f"ACV_lantern_bar{k_}_" + n, (.058 * math.cos(a_), .058 * math.sin(a_), -.08), (.052 * math.cos(a_), .052 * math.sin(a_), .10), .0045, char, seg=6))
    parts.append(K.tube("ACV_lantern_bow_" + n, [(.066 * math.cos(t), 0, .085 + .165 * math.sin(t)) for t in np.linspace(0, math.pi, 13)], .0042, char, 2))'''),
('q = lamp("lamp" + "ABC"[i], 0, 0, 0, E("LAMPW", "38"), 1.05); LAMPS.append(q); SPD = 1.45;','q = lamp("lamp" + "ABC"[i], 0, 0, 0, E("LAMPW", "38"), 1.05); LAMPS.append(q); SPD = 1.45; sgn = (-1, -1, 1)[i];'),
('''        for f in range(1, FRAMES + 3, 2):
            t = (f - 1) / 24; y = y0 + SPD * t;''','''        bo = next(c for c in fg.children if c.name.endswith("_body")); Hh = (1.68, 1.72, 1.64)[i]; ids = None; HAND = {}      # the lantern hangs in the free hand: we follow that hand through the whole walk
        for f in range(1, FRAMES + 3, 2):
            bpy.context.scene.frame_set(f); ev = bo.evaluated_get(bpy.context.evaluated_depsgraph_get()); me_ = ev.data; co = np.empty(len(me_.vertices) * 3, np.float32); me_.vertices.foreach_get("co", co); mw = np.array(ev.matrix_world); co = co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
            if ids is None:
                org = np.array(fg.matrix_world.translation) if False else np.array([pth(y0), y0, gf(pth(y0), y0)]); rel = co - org; ok = np.where((rel[:, 2] > .36 * Hh) & (rel[:, 2] < .52 * Hh) & (rel[:, 0] * sgn > .11 * Hh))[0]; ok = ok[np.argsort(rel[ok, 2])]; ids = ok[:max(20, len(ok) // 6)]; print("[camp] hand", i, len(ok), rel[ids].mean(0).round(3), "lowest", rel[ids, 2].min().round(3))
            HAND[f] = co[ids].mean(0)
        for f in range(1, FRAMES + 3, 2):
            t = (f - 1) / 24; y = y0 + SPD * t;'''),
('q.location = (x + n_.x * .33 * sg, y + n_.y * .33 * sg + .10 + .09 * math.sin(a_ + ph), gf(x, y) + .62 + .018 * math.sin(2 * a_)); q.rotation_euler = (.14 * math.sin(a_ + ph), .05 * math.sin(a_ * .5), 0);',
 'h_ = HAND[f]; q.location = (h_[0] + .015 * sgn, h_[1] + .02, h_[2] - .215); q.rotation_euler = (.10 * math.sin(a_ + ph), .04 * math.sin(a_ * .5), 0);'),
('bpy.data.lights["ACV_lantern_light"].energy = E("LANT", "20")','bpy.data.lights["ACV_lantern_light"].energy = E("LANT", "20"); [setattr(o_, "visible_glossy", False) for o_ in bpy.data.objects if o_.type == "LIGHT" and o_.name.startswith("ACV_lantern")]'),
('C.terrain("ACV_ash_bed"','''nz_ = N.new("ShaderNodeTexNoise"); nz_.inputs["Scale"].default_value = 26; nz_.inputs["Detail"].default_value = 7; tc_ = N.new("ShaderNodeTexCoord"); L.new(tc_.outputs["Object"], nz_.inputs["Vector"]); bp_ = N.new("ShaderNodeBump"); bp_.inputs["Strength"].default_value = .75; bp_.inputs["Distance"].default_value = .012; L.new(nz_.outputs[0], bp_.inputs["Height"]); L.new(bp_.outputs[0], B.inputs["Normal"])
if B.inputs["Base Color"].links:
    mr_ = N.new("ShaderNodeMapRange"); mr_.inputs[1].default_value = .35; mr_.inputs[2].default_value = .65; mr_.inputs[3].default_value = .55; mr_.inputs[4].default_value = 1.05; L.new(nz_.outputs[0], mr_.inputs[0]); vm_ = N.new("ShaderNodeVectorMath"); vm_.operation = "SCALE"; L.new(B.inputs["Base Color"].links[0].from_socket, vm_.inputs[0]); L.new(mr_.outputs[0], vm_.inputs["Scale"]); L.new(vm_.outputs[0], B.inputs["Base Color"])
C.terrain("ACV_ash_bed"'''),
])
# ---- village
edit("chapter5/build_ch05_gopinatham_v1.py", [
('for i in range(5): u = -1.8 + i * .9; b(f"niche{i}", (u, -3.26, TZ + .50), (.52, .22, .42), lime, .03); K_ = K.lathe(f"ACV_temple_nd{i}", [(0, .28), (.10, .27), (.20, .20), (.24, .08), (.24, 0)], lime, 20); K_.location = (X + u, Y - 3.26, z + TZ + .70)',
 'for i in range(5): u = -1.8 + i * .9; b(f"niche{i}", (u, -3.12, TZ + .46), (.50, .36, .38), lime, .025); cy(f"nd{i}", (u, -3.31, TZ + .65), (u, -2.93, TZ + .65), .25, lime, seg=28); cy(f"nr{i}", (u, -3.335, TZ + .65), (u, -3.30, TZ + .65), .17, stone, seg=24); b(f"npan{i}", (u, -3.31, TZ + .45), (.26, .03, .24), stone, .01)'),
('FB.srgb("#c79a4a")','FB.srgb("#a98d5c")'),('FB.srgb("#c9994a")','FB.srgb("#b3925a")'),('FB.srgb("#a9823f")','FB.srgb("#937a4e")'),
('C.box("ACV_tap_pad", (PX_ - .22, PY_, g0 + .146), (.86, .80, .012), wetc, .005)',
 '''na = 90; blob = [(PX_ - .20 + (.40 + .05 * math.sin(3 * t + 1) + .035 * math.sin(7 * t) + .02 * math.sin(13 * t + 2)) * math.cos(t) * 1.12, PY_ + (.36 + .05 * math.sin(2 * t) + .03 * math.sin(6 * t + 1) + .02 * math.sin(11 * t)) * math.sin(t), g0 + .1425) for t in np.linspace(0, 2 * math.pi, na, endpoint=False)]; K.mesh("ACV_tap_wetpatch", [(PX_ - .2, PY_, g0 + .1425)] + blob, [(0, 1 + i, 1 + (i + 1) % na) for i in range(na)], wetc, smooth=False)'''),
('if SHOT == "S13": VT += [(6.7, 6.6, 5, 1.0)]','if SHOT == "S13": VT = [v for v in VT if v[:2] != (15.4, 5.0)]'),
('E("AZ", "118")','E("AZ", "90" if SHOT == "S13" else "118")'),
('dt > 4.0 + 2.5 * rn.random(len(X))','dt > (4.0 + 2.5 * rn.random(len(X)) if SHOT != "S16" else 6.5 + 5 * rn.random(len(X)))'),
('E("SKY", ".72")','E("SKY", "1.05" if SHOT == "S16" else ".72")'),
('"S16": ((-5.5, 58.0, 5.5), (-7.5, 63.0, 15.0), (-13.0, 96.0, 5.0), (-19.0, 150.0, 14.0), 32, (-14, 95, 2), 11.0)','"S16": ((-7.6, 50.0, 3.4), (-9.5, 57.0, 25.0), (-11.5, 82.0, 2.2), (-19.0, 150.0, 11.0), 30, (-14, 95, 2), 11.0)'),
])
# ---- farm by day
edit("chapter5/farm_day_v1.py", [
('for m in bpy.data.materials:      # after the rain of July: dry now','''DRY = {"ACV_village_ground": ("gravelly_sand", "#6c6352", "#a99d84", .34), "ACV_lane_dirt": ("dry_ground_01", "#6f6655", "#b3a78d", .40), "ACV_mud_shoulder": ("gravelly_sand", "#5f5747", "#978c75", .34), "ACV_gravel_road": ("gravelly_sand", "#7a7160", "#b9ad95", .40), "ACV_tar": ("asphalt_02", "#4c4d4a", "#7c7c76", .40), "ACV_fields": ("ms_dried_leaves_sticks", "#5b6044", "#9a9b74", .5), "ACV_bund": ("ms_dried_leaves_sticks", "#646650", "#a2a07e", .5), "ACV_sand": ("gravelly_sand", "#8d836f", "#c4b9a2", .5)}
for n, (tx, lo, hi, sc_) in DRY.items():      # the scene was made wet for the night of the kidnap: here every ground is a dry one
    m = bpy.data.materials.get(n)
    if m: m.user_remap(Q.photo_grey(n + "_dry", tx, lo, hi, (.85, 1), sc_, nstr=.55))
    else: print("no", n)
for m in bpy.data.materials:      # after the rain of July: dry now'''),
('''            q.inputs["Coat Weight"].default_value *= .15 if not q.inputs["Coat Weight"].is_linked else 1
            if not q.inputs["Roughness"].is_linked: q.inputs["Roughness"].default_value = max(q.inputs["Roughness"].default_value, .55)''',
'''            for k in ("Coat Weight", "Roughness"): [m.node_tree.links.remove(l) for l in list(q.inputs[k].links)]
            q.inputs["Coat Weight"].default_value = 0; q.inputs["Roughness"].default_value = max(q.inputs["Roughness"].default_value, .82)
            if m.name in ("ACV_tile", "ACV_asbestos", "ACV_wall", "ACV_new_paint") and q.inputs["Base Color"].links: mx = m.node_tree.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (.42, .38, .34, 1) if "tile" in m.name else (.80, .78, .73, 1); m.node_tree.links.new(q.inputs["Base Color"].links[0].from_socket, mx.inputs[6]); m.node_tree.links.new(mx.outputs[2], q.inputs["Base Color"])'''),
('"ACV_fields": (.72, .82, .50), "ACV_bund": (.80, .84, .62)}','}'),
])
