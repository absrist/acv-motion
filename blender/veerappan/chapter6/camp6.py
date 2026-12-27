"""The camp of Chapter V as a kit (PC, 26 Dec 2026): folded blankets, a cloth tent, round stones, lumps of ash, a dead or glowing fire bed.
Copied from chapter5/build_ch05_camp_v1.py, made free of its scene.   from camp6 import Camp;  cp = Camp(gz, M, seed)"""
from kit6 import *


def tint(m, name, g):
    n = m.copy(); n.name = name; N, L = n.node_tree.nodes, n.node_tree.links; B = next(q for q in N if q.type == "BSDF_PRINCIPLED"); s = B.inputs["Base Color"]; mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (*g, 1)
    if s.links: L.new(s.links[0].from_socket, mx.inputs[6])
    else: mx.inputs[6].default_value = s.default_value
    L.new(mx.outputs[2], s); return n


class Camp:
    def __init__(s, gz, M, seed=9):
        s.gz, s.M, s.rs = gz, M, random.Random(seed); s.WOOL = [tint(M["jute"], f"ACV_wool_{i}", c) for i, c in enumerate(((.80, .82, .80), (.52, .56, .57), (.66, .66, .62), (.42, .46, .48)))]; s.BAND = [tint(M["jute"], f"ACV_woolband_{i}", c) for i, c in enumerate(((.42, .46, .47), (.80, .84, .84), (.36, .37, .37), (.68, .72, .72)))]; s.stone = Q.photo_grey("ACV_fire_stone", "concrete_wall_006", "#3b3e3b", "#7b7d77", (.6, .9), 1.6, nstr=.9); s.char = solid("ACV_char", "#121416", .92); s.ash = grain(solid("ACV_ash", "#8b8f8c", .97), 120, .5, .004); s.proto = {}

    def round_stone(s, n, x, y, z, r_, seed, flat=.70, stretch=None, mat=None):
        rs = s.rs; r = np.random.default_rng(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1); cut = r.normal(size=(10, 3)); cut /= np.linalg.norm(cut, axis=1)[:, None]; cd_ = r.uniform(.70, .92, 10)
        for v in bm.verts:
            q = np.array(v.co)
            for c_, d_ in zip(cut, cd_): q = q - c_ * max(0.0, float(c_ @ q) - d_) * .93
            v.co = Vector(q) * r_; v.co.z *= flat
        o = FB.new_obj(n, bm, [mat or s.stone], smooth=True); o.location = (x, y, z); o.rotation_euler = (rs.uniform(-.2, .2) * (flat > .5), rs.uniform(-.2, .2) * (flat > .5), rs.uniform(0, 6.28)); o.scale = stretch or (rs.uniform(.95, 1.3), 1, 1); return o

    def lump(s, n, x, y, z, r_, mat, sub=2):
        rs = s.rs; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r_)
        for v in bm.verts: v.co *= rs.uniform(.74, 1.18); v.co.z *= .6
        o = FB.new_obj(n, bm, [mat]); o.location = (x, y, z); o.rotation_euler = [rs.uniform(0, 6) for _ in range(3)]; return o

    def folded(s, n, x, y, rot, k, w=.62, l=.46, h=.135, folds=4, z=None, share=None, mats=None):
        """a wool blanket folded to a soft thick square. share = a name: later ones with this name use the same mesh"""
        rs = s.rs; g = s.gz(x, y) - .004 if z is None else z
        if share and share in s.proto: o = bpy.data.objects.new(n, s.proto[share]); C.col().objects.link(o); o.location = (x, y, g); o.rotation_euler = (rs.uniform(-.02, .02), rs.uniform(-.02, .02), rot); return o
        ph = [rs.uniform(0, 6) for _ in range(8)]; nu, nv, nh = 44, 34, 26; bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); per = [(-1 + 2 * i / nu, -1) for i in range(nu)] + [(1, -1 + 2 * i / nv) for i in range(nv)] + [(1 - 2 * i / nu, 1) for i in range(nu)] + [(-1, 1 - 2 * i / nv) for i in range(nv)]
        def outline(a, b): m = max(abs(a), abs(b)) or 1; q = (abs(a / m) ** 9 + abs(b / m) ** 9) ** (-1 / 9) * m; return a / m * q * w / 2, b / m * q * l / 2
        def lift(X, Y): return .012 * (1 - (2 * X / w) ** 4) * (1 - (2 * Y / l) ** 4) + .0065 * math.sin(X * 11 + ph[0] + 2 * math.sin(Y * 7 + ph[1])) * math.sin(Y * 8 + ph[2]) + .010 * math.sin(X * 4 + ph[3])
        rings = []; tot = len(per)
        for j in range(nh + 1):
            t = j / nh; row = []
            for i, (a, b) in enumerate(per):
                X, Y_ = outline(a, b); big = float(SS((-Y_ / (l / 2) - .80) / .15)); lobe = abs(math.sin(math.pi * folds * t + .5 * math.sin(i / tot * 12.566 + ph[4]))) ** .55; inn = .016 * (1 - lobe) * (1 - big) + .040 * (1 - math.sqrt(max(0, 1 - (2 * t - 1) ** 2))) * (.45 + .55 * big) + .008 * math.sin(i / tot * 31 + 9 * t * folds + ph[5]) * (1 - big) * .6
                d = Vector((X, Y_, 0)).normalized(); row.append(bm.verts.new((X - d.x * inn, Y_ - d.y * inn, h * t + lift(X, Y_) * t)))
            rings.append(row)
        for p, q in zip(rings, rings[1:]): [bm.faces.new((p[i], p[(i + 1) % tot], q[(i + 1) % tot], q[i])) for i in range(tot)]
        prev = rings[-1]
        for s_ in (.90, .78, .64, .50, .36, .22, .10):
            row = []
            for a, b in per: X, Y_ = outline(a, b); X, Y_ = X * s_, Y_ * s_; row.append(bm.verts.new((X, Y_, h + .004 * (1 - s_) + lift(X, Y_))))
            [bm.faces.new((prev[i], prev[(i + 1) % tot], row[(i + 1) % tot], row[i])) for i in range(tot)]; prev = row
        bm.faces.new(prev); bm.normal_update()
        for f in bm.faces:
            c = f.calc_center_median(); f.material_index = int(.075 < c.x + w / 2 < .115 or .135 < c.x + w / 2 < .150)
            for lp in f.loops: v = lp.vert.co; lp[uv].uv = (v.x * .5, (v.y + (v.z if abs(f.normal.z) < .6 else h)) * .5)
        o = FB.new_obj(n, bm, list(mats or (s.WOOL[k], s.BAND[k])), smooth=True); o.location = (x, y, g); o.rotation_euler = (rs.uniform(-.02, .02), rs.uniform(-.02, .02), rot)
        if share: s.proto[share] = o.data
        return o

    def spread(s, n, x, y, rot, k, w=.82, l=1.95, seed=1, share=None):
        """a blanket lying open on its mat, as somebody left it: soft folds, 1 corner turned over, bands near the ends"""
        g = s.gz(x, y) + .012
        if share and share in s.proto: o = bpy.data.objects.new(n, s.proto[share]); C.col().objects.link(o); o.location = (x, y, g); o.rotation_euler = (0, 0, rot); return o
        r = np.random.default_rng(seed); nu, nv = 56, 120; U, V_ = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)); X, Y_ = (U - .5) * w, (V_ - .5) * l; f = Q.fbm(X, Y_, .55, 3, seed) * .055 + np.abs(Q.fbm(X, Y_, .26, 2, seed + 7)) * .040; body = np.exp(-((X / (w * .33)) ** 2)) * np.exp(-(((Y_ + .1) / (l * .40)) ** 2)) * .035; Z = np.maximum(.004, f + body + .012); X = X * (1 - .10 * np.abs(Q.fbm(X, Y_, .8, 2, seed + 3))) + .035 * Q.fbm(X, Y_, 1.2, 2, seed + 11); c = np.clip((Y_ / l + .5 - .80 + .10 * U) / .20, 0, 1); Z = Z + .11 * np.sin(np.pi * np.clip(c, 0, 1)) * (c > 0); Y_ = Y_ - .30 * c ** 1.3 * (c > 0)
        P_ = np.stack([X, Y_, Z], -1).reshape(-1, 3); F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]; o = K.mesh(n, [tuple(p) for p in P_], F, [s.WOOL[k], s.BAND[k]]); me = o.data; uv = me.uv_layers.new(name="UVMap").data
        for p in me.polygons:
            j = p.vertices[0] // (nu + 1); p.material_index = int(6 <= j <= 9 or 12 <= j <= 13 or nv - 10 <= j <= nv - 7)
            for lp in p.loop_indices: v = me.loops[lp].vertex_index; uv[lp].uv = ((v % (nu + 1)) / nu * w * .5, (v // (nu + 1)) / nv * l * .5)
        so = o.modifiers.new("t", "SOLIDIFY"); so.thickness = .010; so.offset = 1; o.location = (x, y, g); o.rotation_euler = (0, 0, rot)
        if share: s.proto[share] = me
        return o

    def ridge(s, cx, cy, yaw, w=2.35, l=3.0, hr=1.62, he=.16):
        """a cloth over a ridge rope: reads as a shelter from far off"""
        gz, M = s.gz, s.M; RZ = Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(yaw, 4, "Z"); W = lambda a, b, c: RZ @ Vector((a, b, c)); g0 = gz(cx, cy); nu, nv = 90, 80; V = []; cloth = bpy.data.materials.get("ACV_tarp_cloth") or grain(solid("ACV_tarp_cloth", "#7d827c", .88), 420, .35, .0012)
        for j in range(nv + 1):
            for i in range(nu + 1):
                u, v = i / nu, j / nv * 2 - 1; s_ = abs(v); tie = .5 + .5 * math.cos(2 * math.pi * 2 * u); a = (u - .5) * l * (1 - .035 * math.sin(math.pi * s_)); b = v * w / 2 * (1 - .07 * (1 - tie) * s_ ** 3); z = hr - .055 * math.sin(math.pi * u) - (hr - he) * s_ ** .93 - .075 * math.sin(math.pi * s_) + .07 * (1 - tie) * s_ ** 4
                z += (.016 * math.sin(19 * u + 4 * v) + .011 * math.sin(37 * u - 11 * v) + .012 * math.sin(8 * s_ + 6 * u)) * (.25 + s_); V.append(W(a, b, z + g0))
        F_ = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]; o = K.mesh("ACV_tarp", V, F_, cloth); so = o.modifiers.new("t", "SOLIDIFY"); so.thickness = .006
        for i, e_ in enumerate((-1, 1)):
            p, q = W(e_ * (l / 2 + .05), 0, 0), W(e_ * (l / 2 + 1.35), .1 * e_, 0); q.z = gz(q.x, q.y); C.cyl(f"ACV_tentpole_{i}", (p.x, p.y, gz(p.x, p.y) - .1), (p.x + .03, p.y, g0 + hr + .16), .036, M["pole"], seg=10, r2=.028); K.tube(f"ACV_tentrope_{i}", [(p.x, p.y, g0 + hr + .03), tuple((p + q) / 2 + Vector((0, 0, (g0 + hr) / 2 - .05))), tuple(q)], .007, M["jute"], 2)
            for j, t in enumerate((-.5, 0, .5)): a_ = W(t * l * .97, e_ * w / 2 * .99, he + g0 + .01); b_ = W(t * l * 1.02, e_ * (w / 2 + .42), 0); b_.z = gz(b_.x, b_.y) + .02; K.tube(f"ACV_tentrope_{i}{j}", [tuple(a_), tuple(b_)], .006, M["jute"], 2); C.cyl(f"ACV_peg_{i}{j}", (b_.x, b_.y, b_.z - .06), (b_.x, b_.y, b_.z + .12), .015, M["pole"], seg=7)

    def ember_mat(s, strength):
        em = bpy.data.materials.new("ACV_ember"); em.use_nodes = True; N, L = em.node_tree.nodes, em.node_tree.links; B = N["Principled BSDF"]; B.inputs["Base Color"].default_value = (.012, .010, .009, 1); B.inputs["Roughness"].default_value = .95; tc = N.new("ShaderNodeTexCoord"); no = N.new("ShaderNodeTexNoise"); no.noise_dimensions = "4D"; no.inputs["Scale"].default_value = 30; no.inputs["Detail"].default_value = 4; L.new(tc.outputs["Object"], no.inputs["Vector"]); cr = N.new("ShaderNodeValToRGB"); e = cr.color_ramp; e.elements[0].position = .47; e.elements[0].color = (0, 0, 0, 1); e.elements[1].position = .78; e.elements[1].color = (1, .30, .035, 1); k = e.elements.new(.60); k.color = (.55, .10, .006, 1); L.new(no.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], B.inputs["Emission Color"]); B.inputs["Emission Strength"].default_value = strength
        for f, w in ((1, 0), (FRAMES, 1.1)): no.inputs["W"].default_value = w; no.inputs["W"].keyframe_insert("default_value", frame=f)
        return em

    def ash_bed(s, H, x0=0.0, y0=0.0, ember=.8, sticks=True, stones=9, n=(230, 34)):
        """the fire's place: pale ash with a black heart, burnt ends, a ring of stones, the last red"""
        rs, gz = s.rs, s.gz; bed = bpy.data.materials.new("ACV_ash_bed"); bed.use_nodes = True; N, L = bed.node_tree.nodes, bed.node_tree.links; B = N["Principled BSDF"]; B.inputs["Roughness"].default_value = .97; g = N.new("ShaderNodeNewGeometry"); sb = N.new("ShaderNodeVectorMath"); sb.operation = "SUBTRACT"; sb.inputs[1].default_value = (x0, y0, gz(x0, y0)); L.new(g.outputs["Position"], sb.inputs[0]); ln_ = N.new("ShaderNodeVectorMath"); ln_.operation = "LENGTH"; L.new(sb.outputs[0], ln_.inputs[0]); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 7; nz.inputs["Detail"].default_value = 9; nz.inputs["Roughness"].default_value = .66; L.new(g.outputs["Position"], nz.inputs["Vector"]); ad = N.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = .55; L.new(nz.outputs[0], ad.inputs[0]); L.new(ln_.outputs["Value"], ad.inputs[2])
        rp = N.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = .33; rp.color_ramp.elements[0].color = (.02, .02, .02, 1); rp.color_ramp.elements[1].position = .50; rp.color_ramp.elements[1].color = (.17, .175, .17, 1); L.new(ad.outputs[0], rp.inputs[0]); L.new(rp.outputs[0], B.inputs["Base Color"]); al = N.new("ShaderNodeMapRange"); al.inputs["From Min"].default_value = .70; al.inputs["From Max"].default_value = .88; al.inputs["To Min"].default_value = .95; al.inputs["To Max"].default_value = 0; L.new(ad.outputs[0], al.inputs["Value"]); L.new(al.outputs[0], B.inputs["Alpha"])
        C.terrain("ACV_ash_bed", x0 - .9, x0 + .9, y0 - .9, y0 + .9, (90, 90), lambda X, Y_: H(X, Y_) + .020 + .045 * np.exp(-(((X - x0) ** 2 + (Y_ - y0) ** 2) / .26 ** 2)), bed); em = s.ember_mat(ember)
        for i in range(n[0]): q = abs(rs.gauss(0, .19)); t = rs.uniform(0, 6.283); x, y = x0 + q * math.cos(t) * 1.12, y0 + q * math.sin(t); s.lump(f"ACV_ashlump_{i}", x, y, gz(x, y) + .016 * math.exp(-(q / .2) ** 2) * rs.uniform(.4, 1.5), rs.uniform(.008, .030), s.ash if rs.random() < .72 else s.char)
        for i in range(n[1]): q = abs(rs.gauss(0, .10)); t = rs.uniform(0, 6.283); x, y = x0 + q * math.cos(t), y0 + q * math.sin(t); s.lump(f"ACV_ember_{i}", x, y, gz(x, y) + .022, rs.uniform(.012, .026), em)
        for i, (t, a, b, r) in enumerate(((.15, .06, .50, .027), (.62, .10, .34, .017), (2.15, .05, .62, .031), (2.75, .13, .40, .019), (4.05, .07, .54, .024), (5.75, .11, .43, .020)) if sticks else ()):
            p, q = Vector((x0 + a * math.cos(t), y0 + a * math.sin(t), 0)), Vector((x0 + b * math.cos(t + .2), y0 + b * math.sin(t + .2), 0)); p.z = gz(p.x, p.y) + .05; q.z = gz(q.x, q.y) + r * .8; m_ = p.lerp(q, .45); C.cyl(f"ACV_burnt_{i}", tuple(p), tuple(m_), r * .8, s.char, seg=9); C.cyl(f"ACV_stick_{i}", tuple(m_), tuple(q), r, s.M["pole"], seg=9, r2=r * .9)
        for i in range(stones): t = i * 6.283 / max(1, stones) + rs.uniform(-.15, .15); q = rs.uniform(.62, .72); x, y = x0 + q * math.cos(t), y0 + q * math.sin(t); r = rs.uniform(.075, .135); s.round_stone(f"ACV_firestone_{i}", x, y, gz(x, y) + r * .30, r, 60 + i)
        return em


def player(loc, rot_z, scale=1.0):
    """the film's cassette player (chapter1/s10_play_v1.blend), open or closed as it stands there. Its origin is the TOP of the body: it needs .052 m (x scale) over what it stands on. Returns the Recorder object"""
    src = os.path.join(VEER, "chapter1", "s10_play_v1.blend")
    with bpy.data.libraries.load(src) as (a, b): b.objects = [n for n in a.objects if n == "Recorder" or n.startswith(("cut_well", "Knob", "Lid_", "Rec_", "Grille", "Key_"))]
    for o in b.objects: C.col().objects.link(o)
    rec = bpy.data.objects["Recorder"]; [setattr(o, "hide_render", True) for o in b.objects if o.name.startswith("cut_well")]; rec.rotation_mode = "XYZ"; rec.location = loc; rec.rotation_euler = (0, 0, rot_z); rec.scale = (scale,) * 3; return rec, b.objects
