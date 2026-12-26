"""CH05, the camp nobody is in (PC, 26 Dec 2026). 1 clearing in the forest, 6 pictures (env SHOT):
  S01 the camp at night, from the trees down to the dead fire | S02 the blanket thrown back, and the gap between 2 trees | S08 before dawn, 1 lantern far off, then it goes
  S09 the search: 3 lanterns between the trunks, away from us | S10 the rope by the ash (ROPE=tied or open) | S21 the same place by day, empty
Facts: 27 to 28 September 2000, new moon, so no moon and many stars. Where the camp was isn't known; the number of blankets is our reading. Nobody in the picture, no weapons.
Look: low-poly, minimal, real textures. Night grey, day half green. 1 warm light a shot.
  SHOT=S01 FB1_FRAMES=384 FB1_RES=1920x1080 blender -b --factory-startup -y --python build_ch05_camp_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); os.environ.setdefault("FB1_FRAMES", "384"); os.environ.setdefault("FB1_GLOSS", "0.02"); sys.path[:0] = [os.path.join(VEER, "chapter3")]
import ch03_common as Q, ch03_trees as T
from ch03_common import *
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[camp]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d)); SHOT = os.environ.get("SHOT", "S01"); DAY = SHOT == "S21"; DAWN = SHOT == "S08"; random.seed(27); P.R.seed(27)
C.reset(); M = P.materials(); T.FADE = True; SS = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); rs = random.Random(9)
# ---------------------------------------------------------------- the ground: trodden earth in the middle, dry leaves under the trees
RAD = lambda X, Y: np.sqrt((np.asarray(X, float) / 1.25) ** 2 + (np.asarray(Y, float) - .6) ** 2)
def H(X, Y):
    r = RAD(X, Y); return .10 * Q.fbm(X, Y, 5, 3, 4) * SS((r - 2) / 3) + .018 * Q.fbm(X, Y, .9, 3, 8) + .5 * Q.fbm(X, Y, 19, 2, 6) * SS((r - 6) / 9) + np.clip((r - 14) / 60, 0, 1) ** 1.2 * 13 - .05 * np.exp(-((X ** 2 + Y ** 2) / .30 ** 2))
earth = photo_grey("ACV_camp_earth", "gravelly_sand", "#4a463c", "#837b6d", (.82, .97), .42, nstr=.7); soil = photo_grey("ACV_slope_soil", "ms_dried_leaves_sticks", "#33342c", "#6b6756", (.9, 1), .42, nstr=.55)
floor, FL = C.terrain("ACV_forest_floor", -70, 70, -34, 100, (700, 670), H, soil); near, FN = C.terrain("ACV_camp_ground", -8, 8, -7, 8, (400, 375), lambda X, Y: H(X, Y) + .012, earth)
v_ = np.empty(len(near.data.vertices) * 3, np.float32); near.data.vertices.foreach_get("co", v_); v_ = v_.reshape(-1, 3).astype(float); r_ = RAD(v_[:, 0], v_[:, 1]) + .55 * Q.fbm(v_[:, 0], v_[:, 1], 2.4, 3, 21)
near.data.attributes.new("edge", "FLOAT", "POINT").data.foreach_set("value", (1 - SS((r_ - 3.3) / 1.7)).astype(np.float32))
N, L = earth.node_tree.nodes, earth.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
at_ = N.new("ShaderNodeAttribute"); at_.attribute_name = "edge"; tr = N.new("ShaderNodeBsdfTransparent"); ns = N.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 6; ns.inputs["Detail"].default_value = 5; tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], ns.inputs["Vector"])
ad = N.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 1.5; ad.inputs[2].default_value = -.75; L.new(ns.outputs[0], ad.inputs[0]); a2 = N.new("ShaderNodeMath"); L.new(at_.outputs["Fac"], a2.inputs[0]); L.new(ad.outputs[0], a2.inputs[1])
m3 = N.new("ShaderNodeMapRange"); m3.interpolation_type = "SMOOTHSTEP"; m3.inputs[1].default_value = .25; m3.inputs[2].default_value = .75; L.new(a2.outputs[0], m3.inputs[0]); mxs = N.new("ShaderNodeMixShader"); L.new(m3.outputs[0], mxs.inputs[0]); L.new(tr.outputs[0], mxs.inputs[1]); L.new(B.outputs[0], mxs.inputs[2]); L.new(mxs.outputs[0], out.inputs["Surface"])
gf = lambda x, y: float(C.ground_z(FL, np.array([x]), np.array([y]))[0]); gn = lambda x, y: float(C.ground_z(FN, np.array([x]), np.array([y]))[0]); gz = lambda x, y: gn(x, y) if abs(x) < 7.9 and -6.9 < y < 7.9 and RAD(x, y) < 3.6 else gf(x, y); log("land")
# ---------------------------------------------------------------- the dead fire: ash, black ends of branches, a few stones, the last red
def tint(m, name, g):
    n = m.copy(); n.name = name; N, L = n.node_tree.nodes, n.node_tree.links; B = next(q for q in N if q.type == "BSDF_PRINCIPLED"); s = B.inputs["Base Color"]; mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (*g, 1)
    if s.links: L.new(s.links[0].from_socket, mx.inputs[6])
    else: mx.inputs[6].default_value = s.default_value
    L.new(mx.outputs[2], s); return n
def round_stone(n, x, y, z, s, mat, seed):
    r = np.random.default_rng(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1); cut = r.normal(size=(10, 3)); cut /= np.linalg.norm(cut, axis=1)[:, None]; cd_ = r.uniform(.70, .92, 10)
    for v in bm.verts:
        q = np.array(v.co)
        for c_, d_ in zip(cut, cd_): q = q - c_ * max(0.0, float(c_ @ q) - d_) * .93
        v.co = Vector(q) * s; v.co.z *= .70
    o = FB.new_obj(n, bm, [mat], smooth=True); o.location = (x, y, z); o.rotation_euler = (rs.uniform(-.2, .2), rs.uniform(-.2, .2), rs.uniform(0, 6.28)); o.scale = (rs.uniform(.95, 1.3), 1, 1); return o
def lump(n, x, y, z, s, mat, sub=2):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=s)
    for v in bm.verts: v.co *= rs.uniform(.74, 1.18); v.co.z *= .6
    o = FB.new_obj(n, bm, [mat]); o.location = (x, y, z); o.rotation_euler = [rs.uniform(0, 6) for _ in range(3)]; return o
char = solid("ACV_char", "#121416", .92); ashm = solid("ACV_ash", "#8b8f8c", .97); grain(ashm, 120, .5, .004); stone = photo_grey("ACV_fire_stone", "concrete_wall_006", "#3b3e3b", "#7b7d77", (.6, .9), 1.6, nstr=.9)
em = bpy.data.materials.new("ACV_ember"); em.use_nodes = True; N, L = em.node_tree.nodes, em.node_tree.links; B = N["Principled BSDF"]; B.inputs["Base Color"].default_value = (.012, .010, .009, 1); B.inputs["Roughness"].default_value = .95
tc = N.new("ShaderNodeTexCoord"); no = N.new("ShaderNodeTexNoise"); no.noise_dimensions = "4D"; no.inputs["Scale"].default_value = 30; no.inputs["Detail"].default_value = 4; L.new(tc.outputs["Object"], no.inputs["Vector"]); cr = N.new("ShaderNodeValToRGB"); e = cr.color_ramp; e.elements[0].position = .47; e.elements[0].color = (0, 0, 0, 1); e.elements[1].position = .78; e.elements[1].color = (1, .30, .035, 1); k = e.elements.new(.60); k.color = (.55, .10, .006, 1)
L.new(no.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], B.inputs["Emission Color"]); EMB = {"S01": 3.2, "S02": 2.6, "S08": .8, "S10": .5, "S21": 0, "S09": 0}[SHOT]; B.inputs["Emission Strength"].default_value = EMB
for f, w in ((1, 0), (FRAMES, 1.1)): no.inputs["W"].default_value = w; no.inputs["W"].keyframe_insert("default_value", frame=f)
bed = bpy.data.materials.new("ACV_ash_bed"); bed.use_nodes = True; N, L = bed.node_tree.nodes, bed.node_tree.links; B = N["Principled BSDF"]; B.inputs["Roughness"].default_value = .97      # pale ash with a black heart, no drawn edge
g = N.new("ShaderNodeNewGeometry"); ln_ = N.new("ShaderNodeVectorMath"); ln_.operation = "LENGTH"; L.new(g.outputs["Position"], ln_.inputs[0]); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 7; nz.inputs["Detail"].default_value = 9; nz.inputs["Roughness"].default_value = .66; L.new(g.outputs["Position"], nz.inputs["Vector"]); ad = N.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = .55; L.new(nz.outputs[0], ad.inputs[0]); L.new(ln_.outputs["Value"], ad.inputs[2])
rp = N.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = .33; rp.color_ramp.elements[0].color = (.02, .02, .02, 1); rp.color_ramp.elements[1].position = .50; rp.color_ramp.elements[1].color = (.17, .175, .17, 1); L.new(ad.outputs[0], rp.inputs[0]); L.new(rp.outputs[0], B.inputs["Base Color"]); al = N.new("ShaderNodeMapRange"); al.inputs["From Min"].default_value = .70; al.inputs["From Max"].default_value = .88; al.inputs["To Min"].default_value = .95; al.inputs["To Max"].default_value = 0; L.new(ad.outputs[0], al.inputs["Value"]); L.new(al.outputs[0], B.inputs["Alpha"])
nz_ = N.new("ShaderNodeTexNoise"); nz_.inputs["Scale"].default_value = 26; nz_.inputs["Detail"].default_value = 7; tc_ = N.new("ShaderNodeTexCoord"); L.new(tc_.outputs["Object"], nz_.inputs["Vector"]); bp_ = N.new("ShaderNodeBump"); bp_.inputs["Strength"].default_value = .75; bp_.inputs["Distance"].default_value = .012; L.new(nz_.outputs[0], bp_.inputs["Height"]); L.new(bp_.outputs[0], B.inputs["Normal"])
if B.inputs["Base Color"].links:
    mr_ = N.new("ShaderNodeMapRange"); mr_.inputs[1].default_value = .35; mr_.inputs[2].default_value = .65; mr_.inputs[3].default_value = .55; mr_.inputs[4].default_value = 1.05; L.new(nz_.outputs[0], mr_.inputs[0]); vm_ = N.new("ShaderNodeVectorMath"); vm_.operation = "SCALE"; L.new(B.inputs["Base Color"].links[0].from_socket, vm_.inputs[0]); L.new(mr_.outputs[0], vm_.inputs["Scale"]); L.new(vm_.outputs[0], B.inputs["Base Color"])
C.terrain("ACV_ash_bed", -.9, .9, -.9, .9, (90, 90), lambda X, Y: H(X, Y) + .020 + .045 * np.exp(-((X ** 2 + Y ** 2) / .26 ** 2)), bed)
for i in range(230): q = abs(rs.gauss(0, .19)); t = rs.uniform(0, 6.283); x, y = q * math.cos(t) * 1.12, q * math.sin(t); lump(f"ACV_ashlump_{i}", x, y, gz(x, y) + .016 * math.exp(-(q / .2) ** 2) * rs.uniform(.4, 1.5), rs.uniform(.008, .030), ashm if rs.random() < .72 else char)
for i in range(34): q = abs(rs.gauss(0, .10)); t = rs.uniform(0, 6.283); x, y = q * math.cos(t), q * math.sin(t); lump(f"ACV_ember_{i}", x, y, gz(x, y) + .022, rs.uniform(.012, .026), em)
for i, (t, a, b, r) in enumerate(((.15, .06, .50, .027), (.62, .10, .34, .017), (2.15, .05, .62, .031), (2.75, .13, .40, .019), (4.05, .07, .54, .024), (5.75, .11, .43, .020))):
    p, q = Vector((a * math.cos(t), a * math.sin(t), 0)), Vector((b * math.cos(t + .2), b * math.sin(t + .2), 0)); p.z = gz(p.x, p.y) + .05; q.z = gz(q.x, q.y) + r * .8; m_ = p.lerp(q, .45); C.cyl(f"ACV_burnt_{i}", tuple(p), tuple(m_), r * .8, char, seg=9); C.cyl(f"ACV_stick_{i}", tuple(m_), tuple(q), r, M["pole"], seg=9, r2=r * .9)
for i in range(9): t = i * .698 + rs.uniform(-.15, .15); q = rs.uniform(.62, .72); x, y = q * math.cos(t), q * math.sin(t); s = rs.uniform(.075, .135); round_stone(f"ACV_firestone_{i}", x, y, gz(x, y) + s * .30, s, stone, 60 + i)
if EMB > .6: g_ = P.point("ACV_lantern_embers", (0, 0, gz(0, 0) + .13), E("EMBL", {"S01": "5.5", "S02": "5", "S08": "1.2"}.get(SHOT, "1")), .12); g_.data.color = (1.0, .34, .08)
# ---------------------------------------------------------------- blankets: folded in layers with soft round folds, a plain band near the ends
WOOL = [tint(M["jute"], f"ACV_wool_{i}", c) for i, c in enumerate(((.80, .82, .80), (.52, .56, .57), (.66, .66, .62), (.42, .46, .48)))]; BAND = [tint(M["jute"], f"ACV_woolband_{i}", c) for i, c in enumerate(((.42, .46, .47), (.80, .84, .84), (.36, .37, .37), (.68, .72, .72)))]
def folded(n, x, y, rot, k, w=.62, l=.46, h=.135, folds=4):
    """a wool blanket folded to a soft thick square: one long side is the big round fold, the other sides show the layers; the top is a little puffed and lies crooked"""
    ph = [rs.uniform(0, 6) for _ in range(8)]; nu, nv, nh = 44, 34, 26; bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); per = []
    for i in range(nu): per.append((-1 + 2 * i / nu, -1))
    for i in range(nv): per.append((1, -1 + 2 * i / nv))
    for i in range(nu): per.append((1 - 2 * i / nu, 1))
    for i in range(nv): per.append((-1, 1 - 2 * i / nv))
    def outline(a, b):
        m = max(abs(a), abs(b)) or 1; q = (abs(a / m) ** 9 + abs(b / m) ** 9) ** (-1 / 9) * m; return a / m * q * w / 2, b / m * q * l / 2
    def lift(X, Y): return .012 * (1 - (2 * X / w) ** 4) * (1 - (2 * Y / l) ** 4) + .0065 * math.sin(X * 11 + ph[0] + 2 * math.sin(Y * 7 + ph[1])) * math.sin(Y * 8 + ph[2]) + .010 * math.sin(X * 4 + ph[3])
    rings = []; tot = len(per)
    for j in range(nh + 1):
        t = j / nh; row = []
        for i, (a, b) in enumerate(per):
            X, Y = outline(a, b); big = float(SS((-Y / (l / 2) - .80) / .15)); lobe = abs(math.sin(math.pi * folds * t + .5 * math.sin(i / tot * 12.566 + ph[4]))) ** .55; inn = .016 * (1 - lobe) * (1 - big) + .040 * (1 - math.sqrt(max(0, 1 - (2 * t - 1) ** 2))) * (.45 + .55 * big) + .008 * math.sin(i / tot * 31 + 9 * t * folds + ph[5]) * (1 - big) * .6
            d = Vector((X, Y, 0)); d = d.normalized(); row.append(bm.verts.new((X - d.x * inn, Y - d.y * inn, h * t + lift(X, Y) * t)))
        rings.append(row)
    for p, q in zip(rings, rings[1:]):
        for i in range(tot): bm.faces.new((p[i], p[(i + 1) % tot], q[(i + 1) % tot], q[i]))
    prev = rings[-1]
    for s_ in (.90, .78, .64, .50, .36, .22, .10):
        row = []
        for a, b in per: X, Y = outline(a, b); X, Y = X * s_, Y * s_; row.append(bm.verts.new((X, Y, h + .004 * (1 - s_) + lift(X, Y))))
        for i in range(tot): bm.faces.new((prev[i], prev[(i + 1) % tot], row[(i + 1) % tot], row[i]))
        prev = row
    bm.faces.new(prev); bm.normal_update()
    for f in bm.faces:
        c = f.calc_center_median(); f.material_index = int(.075 < c.x + w / 2 < .115 or .135 < c.x + w / 2 < .150)
        for lp in f.loops: v = lp.vert.co; lp[uv].uv = (v.x * .5, (v.y + (v.z if abs(f.normal.z) < .6 else h)) * .5)
    o = FB.new_obj(n, bm, [WOOL[k], BAND[k]], smooth=True); o.location = (x, y, gz(x, y) - .004); o.rotation_euler = (rs.uniform(-.02, .02), rs.uniform(-.02, .02), rot); return o
BX, BY = (1.95, .55) if SHOT != "S10" else (2.35, 1.25)
if not DAY and SHOT != "S09":
    for i, (x, y, rot, k) in enumerate(((-1.75, .35, .25, 0), (-1.15, 1.95, -.35, 1), (.55, 2.25, .18, 2), (-1.35, -1.25, .75, 3), (3.15, 2.15, -.5, 0))): folded(f"ACV_blanket_{i}", x, y, rot, k)
    th = Q.thrown_sheet("ACV_blanket_open", tint(M["jute"], "ACV_wool_open", (.95, .97, .95)), w=1.30, l=1.95, squeeze=(E("SQX", ".90"), E("SQY", ".86")), seed=int(E("BSEED", "5")), n=74, frames=64, waves=(2.1, 1.9), bend=.35, thick=.010, pull=.09); th.location = (BX, BY, gz(BX, BY) + .012); th.rotation_euler.z = math.radians(E("BROT", "-34")); me = th.data
    if not me.uv_layers: me.uv_layers.new(name="UVMap")
    nw = 74; me.materials.append(BAND[2]); hh = int(nw * 1.95 / 1.30)
    for p in me.polygons:
        q = [(v % nw, v // nw) for v in p.vertices]; p.material_index = int(all(9 <= j <= 13 or 16 <= j <= 18 or hh - 14 <= j <= hh - 10 for i, j in q))
        for lp in p.loop_indices: i, j = me.loops[lp].vertex_index % nw, me.loops[lp].vertex_index // nw; me.uv_layers[0].data[lp].uv = (i / nw * .65, j / hh * .98)
# ---------------------------------------------------------------- the shelter: a tarpaulin over 2 poles, its back edge tied down low
def shelter(cx, cy, yaw, w=3.3, d=2.5, hf=1.85, hb=.30):
    RZ = Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(yaw, 4, "Z"); W = lambda a, b, c: RZ @ Vector((a, b, c)); nu, nv = 84, 60; V, F_, U = [], [], []; g0 = gz(cx, cy)
    for j in range(nv + 1):
        for i in range(nu + 1):
            u, v = i / nu, j / nv; tie = math.cos(math.pi * 2 * u) * .5 + .5; x = (u - .5) * w * (1 - .05 * math.sin(math.pi * v)); z = hf + (hb - hf) * v ** .86 - .17 * math.sin(math.pi * v) * (.75 + .5 * (1 - tie)) - .13 * (1 - tie) * (1 - v) ** 2 - .07 * (1 - tie) * v ** 3
            z += .014 * math.sin(26 * u + 5 * v) * (.4 + v) + .010 * math.sin(41 * u - 9 * v) + .018 * math.sin(9 * v + 7 * u); V.append(W(x, -d / 2 + d * v + .06 * (1 - tie) * (1 - v) - .05 * (1 - tie) * v, z + g0))
    for j in range(nv):
        for i in range(nu): k = j * (nu + 1) + i; F_.append((k, k + 1, k + nu + 2, k + nu + 1))
    o = K.mesh("ACV_tarp", V, F_, M["tarp"]); uv = o.data.uv_layers.new(name="UVMap"); [setattr(uv.data[lp], "uv", ((o.data.loops[lp].vertex_index % (nu + 1)) / nu * w, (o.data.loops[lp].vertex_index // (nu + 1)) / nv * d)) for p in o.data.polygons for lp in p.loop_indices]; so = o.modifiers.new("t", "SOLIDIFY"); so.thickness = .006
    for i, a in enumerate((-w / 2 + .02, w / 2 - .02)):
        p = W(a, -d / 2 - .02, 0); C.cyl(f"ACV_tentpole_{i}", (p.x, p.y, gz(p.x, p.y) - .1), (p.x + .05 * (i - .5), p.y, g0 + hf + .16), .040, M["pole"], seg=10, r2=.032); q = W(a * 1.42, -d / 2 - 1.15, 0); q.z = gz(q.x, q.y); K.tube(f"ACV_tentrope_{i}", [(p.x, p.y, g0 + hf + .03), tuple((p + q) / 2 + Vector((0, 0, (g0 + hf) / 2 - .06))), tuple(q)], .007, M["jute"], 2); C.cyl(f"ACV_peg_{i}", (q.x, q.y, q.z - .05), (q.x + .02, q.y - .03, q.z + .17), .018, M["pole"], seg=7)
    for i, a in enumerate((-w / 2, 0, w / 2)): q = W(a, d / 2 + .45, 0); q.z = gz(q.x, q.y); e_ = W(a, d / 2 - .02, hb + g0); K.tube(f"ACV_tentrope_b{i}", [tuple(e_), tuple(q)], .007, M["jute"], 2)
    P.flat_mat("ACV_mat_a", *W(-.45, .1, 0)[:2], 1.5, 1.9, yaw, M, g0 + .012); b_ = W(.85, .75, 0); P.rolled("ACV_roll_a", b_.x, b_.y, 1.0, .12, yaw + math.pi / 2 - .1, M["mat"], gz(b_.x, b_.y), turns=4); b_ = W(-.2, .85, 0); P.rolled("ACV_roll_b", b_.x, b_.y, 1.05, .11, yaw + math.pi / 2 + .08, WOOL[1], gz(b_.x, b_.y) + .03, turns=4)
def ridge(cx, cy, yaw, w=2.35, l=3.0, hr=1.62, he=.16):      # a cloth over a ridge rope: reads as a shelter from far off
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
if not DAY and SHOT not in ("S09",): ridge(E("TX", "-3.75"), E("TY", "2.9"), math.radians(E("TYAW", "-32")))
log("camp")
# ---------------------------------------------------------------- the trees: big and dark round the clearing, a gap behind the open blanket
TP = C.tree_protos(); LF = T.tidy(TP); SL = E("SLIM", ".56")
for o in LF[:5]: [setattr(v, "co", Vector((v.co.x * SL, v.co.y * SL, v.co.z))) for v in o.data.vertices]
GAPX, GAPY = 3.65, 7.6
RING = [(-7.6, -2.6, 0, 11.5), (-6.6, 5.6, 1, 11.0), (-3.4, 8.2, 2, 10.5), (.4, 9.0, 0, 11.5), (2.35, 7.5, 1, 12.0), (5.15, 7.9, 2, 12.5), (7.6, 5.0, 0, 11.0), (8.4, .6, 1, 11.5), (7.0, -4.2, 2, 11.0), (-9.6, 2.0, 2, 12.0), (-8.8, 9.0, 0, 12.0), (8.9, 10.2, 1, 12.0), (10.8, 5.8, 0, 12.5), (-1.4, 12.6, 1, 11.0), (-6.0, 13.5, 2, 11.5)]
if SHOT == "S01": RING += [(-3.6, -8.6, 1, 11.0), (4.6, -9.0, 0, 11.5)]
if SHOT == "S09": RING = [(x, y, k, s) for x, y, k, s in RING if y > 7 or abs(x) > 9] + [(-2.6, 1.8, 0, 11.0), (2.4, 2.8, 1, 12.0), (-5.4, 4.6, 2, 11.0), (5.6, 5.4, 0, 11.5), (-.8, 6.2, 2, 11.5), (3.4, 9.8, 1, 11.0), (7.8, 2.4, 2, 12.0), (-3.8, 10.4, 0, 11.5)]
T.plant("ACV_wood_ring", LF, RING, gf, .15, .10, seed=8)
gap = lambda x, y: abs(x - (GAPX + (y - GAPY) * .30)) < 1.35 + .02 * (y - 7) and y > 5
bush = [(-5.6, 7.2, 2.0), (-1.6, 8.6, 1.7), (1.4, 9.4, 1.8), (6.3, 6.6, 2.0), (7.6, 2.6, 1.7), (-7.3, .6, 1.9), (-8.2, 4.6, 2.2), (7.9, -2.0, 1.5), (-6.8, -4.4, 1.6), (6.2, 8.8, 2.2), (-4.6, 10.0, 2.3), (9.4, 3.8, 2.2)]
T.plant("ACV_wood_bush", LF, [(x, y, 5, s) for x, y, s in bush], gf, .20, .05, .85, seed=3, feet=False)
rn = np.random.default_rng(31); up = []
while len(up) < 900:
    x, y = rn.uniform(-62, 62), rn.uniform(-30, 92); r = math.hypot(x, y)
    if r < 14.5 or (y < -4 and abs(x) < 7) or gap(x, y) and y < 60: continue
    k = int(rn.choice((0, 1, 2, 3, 5, 5))); up.append((x, y, gf(x, y) - .25, k, rn.uniform(1.4, 2.4) if k == 5 else rn.uniform(7.0, 12.0)))
fw = Q.put("ACV_wood_far", TP, up, 6); fw.visible_shadow = False
for o in bpy.data.objects:
    if o.name.startswith(("ACV_wood_ring", "ACV_foot_ACV_wood_ring")) and (o.matrix_world.translation.y < 2.5 or DAY): o.visible_shadow = False
log("trees", len(up))
gm = solid("ACV_leaf_grass", "#6f7a52" if DAY else "#4d5449", .8); gm2 = solid("ACV_leaf_grass_b", "#8f8a62" if DAY else "#5a5a4c", .85); GP = bpy.data.collections.new("ACV_grass_protos"); C.col().children.link(GP)
for k in range(6):      # 0 to 3 stand, 4 and 5 lie flat
    lay = k > 3; V, F_, mi = [], [], []
    for i in range(26):
        a = rs.uniform(0, 6.283); h = rs.uniform(.10, .30) * (1.1 if lay else 1); w = rs.uniform(.0035, .007); bx, by = rs.gauss(0, .045), rs.gauss(0, .045); lean = rs.uniform(.15, .75); a = rs.gauss(.4, .5) if lay else a; dx, dy = math.cos(a), math.sin(a); base = len(V)
        for q in range(5):
            t = q / 4; out_ = h * (t * .97 if lay else lean * t * t); z = (.012 + .030 * math.sin(t * 3.1) if lay else h * (t - .22 * lean * t * t)); ww = w * (1 - t ** 1.6) + .0004; V += [(bx + dx * out_ - dy * ww, by + dy * out_ + dx * ww, z), (bx + dx * out_ + dy * ww, by + dy * out_ - dx * ww, z)]
        F_ += [(base + 2 * q, base + 2 * q + 1, base + 2 * q + 3, base + 2 * q + 2) for q in range(4)]; mi += [int(rs.random() < .4)] * 4
    o = K.mesh(f"ACV_grass_{k}", V, F_, [gm, gm2], smooth=False); [setattr(p, "material_index", m) for p, m in zip(o.data.polygons, mi)]; C.col().objects.unlink(o); GP.objects.link(o)
bpy.context.view_layer.layer_collection.children[GP.name].exclude = True
if SHOT != "S10":
    BED = [(-1.9, 1.2, .5, 1.0, .25), (.4, 2.7, .5, 1.0, 1.3), (2.6, 1.6, .5, 1.0, -.5), (2.5, -.5, .5, 1.0, 1.1), (-4.35, 2.65, 1.65, 1.25, .66)] if DAY else [(-4.35, 2.65, 1.5, 1.1, .66)]; gr = []
    def inbed(x, y): return any(abs((x - a) * math.cos(r) + (y - b) * math.sin(r)) < w and abs(-(x - a) * math.sin(r) + (y - b) * math.cos(r)) < l for a, b, w, l, r in BED)
    for i in range(E("GRASS", "26000").__int__()):
        x, y = rs.uniform(-13, 13), rs.uniform(-9, 15); r = float(RAD(x, y)) + .8 * float(Q.fbm(x, y, 2.2, 2, 5)); dn = float(SS((r - (1.5 if DAY else 3.1)) / 2.2)) * (.55 + .45 * float(Q.fbm(x, y, 1.3, 2, 8)))
        fl = inbed(x, y)
        if fl and DAY: gr.append((x, y, gz(x, y), rs.choice((4, 5)), rs.uniform(.8, 1.2)))
        elif not fl and rs.random() < dn: gr.append((x, y, gz(x, y) - .005, rs.randrange(4), rs.uniform(.55, 1.35)))
    Q.put("ACV_grass", GP, gr, 12); log("grass", len(gr))
# ---------------------------------------------------------------- rope and lanterns
def strands(name, path, r, mat, turns=26):
    """a real laid rope: 3 strands twisted round each other"""
    p = np.array(Q.spline(path, 900)); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); a = np.cross(d, (0, 0, 1.0)); a /= np.linalg.norm(a, axis=1)[:, None] + 1e-9; b = np.cross(a, d); runs = []
    for k in range(3): w = s * turns + k * 2.0944; runs.append(([tuple(q) for q in p + (a * np.cos(w)[:, None] + b * np.sin(w)[:, None]) * r * .56], r * .62, r * .62, 7))
    return Q.tubes(name, runs, mat)
def lamp(n, x, y, z, power=40, halo=1.1):
    """a hurricane lantern far away: a warm core, a cap, and its glow in the mist. Moves with its empty"""
    root = bpy.data.objects.new(n, None); C.col().objects.link(root); core = emit("ACV_lantern_core", "#ffb35c", 60) if "ACV_lantern_core" not in bpy.data.materials else bpy.data.materials["ACV_lantern_core"]; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=.030); o = FB.new_obj("ACV_lantern_glow_" + n, bm, [core], smooth=True); o.scale = (.7, .7, 1.2); o.visible_shadow = False
    parts = [o, C.cyl("ACV_lantern_tank_" + n, (0, 0, -.13), (0, 0, -.07), .075, char, seg=12), C.cyl("ACV_lantern_cap_" + n, (0, 0, .085), (0, 0, .15), .062, char, seg=12, r2=.025)]; l = P.point("ACV_lantern_light_" + n, (0, 0, 0), power, .05); l.data.color = (1, .60, .26); l.visible_glossy = False; parts.append(l)
    for k_ in range(4): a_ = math.pi / 4 + k_ * math.pi / 2; parts.append(C.cyl(f"ACV_lantern_bar{k_}_" + n, (.058 * math.cos(a_), .058 * math.sin(a_), -.08), (.052 * math.cos(a_), .052 * math.sin(a_), .10), .0045, char, seg=6))
    parts.append(K.tube("ACV_lantern_bow_" + n, [(.066 * math.cos(t), 0, .085 + .165 * math.sin(t)) for t in np.linspace(0, math.pi, 13)], .0042, char, 2))
    m = bpy.data.materials.get("ACV_lantern_halo")
    if not m:
        m = bpy.data.materials.new("ACV_lantern_halo"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); ou = N.new("ShaderNodeOutputMaterial"); ad = N.new("ShaderNodeAddShader"); t = N.new("ShaderNodeBsdfTransparent"); em_ = N.new("ShaderNodeEmission"); em_.inputs[0].default_value = (1, .52, .19, 1); tc = N.new("ShaderNodeTexCoord"); gr = N.new("ShaderNodeVectorMath"); gr.operation = "LENGTH"; L.new(tc.outputs["Object"], gr.inputs[0])
        mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0; mr.inputs[2].default_value = 1; mr.inputs[3].default_value = 1; mr.inputs[4].default_value = 0; L.new(gr.outputs["Value"], mr.inputs[0]); pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 4.2; L.new(mr.outputs[0], pw.inputs[0]); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = E("HALO", ".55"); L.new(pw.outputs[0], mu.inputs[0]); L.new(mu.outputs[0], em_.inputs[1]); L.new(t.outputs[0], ad.inputs[0]); L.new(em_.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], ou.inputs[0]); m.cycles.emission_sampling = "NONE"
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=1); hq = FB.new_obj("ACV_lantern_halo_" + n, bm, [m]); hq.scale = (halo,) * 3; hq.visible_shadow = hq.visible_diffuse = hq.visible_glossy = False; hq["halo"] = 1; parts.append(hq)
    for q in parts: q.parent = root
    root.location = (x, y, z); return root
LAMPS = []; LIN = lambda ob: [setattr(k, "interpolation", "LINEAR") for c in __import__("walk3d").curves(ob.animation_data.action) for k in c.keyframe_points]
sys.path.insert(0, os.path.join(VEER, "figures"))
if SHOT == "S08":
    # 26 Dec: a lantern alone hung in the air, so a man holds it. He stands still with it, then he walks off, deeper into the trees
    import people3d as PP, walk3d as W3
    q = lamp("lampA", 0, 0, 0, E("LAMPW", "55"), 1.7); LAMPS.append(q); GO = int(E("GO", "205")); x0, y0, sl, Hh, SPD = E("MX", "4.75"), E("MY", "12.6"), E("MSL", ".20"), 1.70, E("MSPD", "1.0"); pth = lambda y: x0 + sl * (y - y0)
    col = bpy.data.collections.get("ACV_people") or bpy.data.collections.new("ACV_people"); col.name in C.col().children or C.col().children.link(col)
    fg = PP.person("ACV_fig_0", "man-trousers", Hh, False, col); fg.location = (x0, y0, gf(x0, y0) - .012); PP.look(fg, "guard"); W3.walk(fg, frames=(GO, FRAMES + 2), phase=0.0, speed=SPD, ground=lambda x, y: gf(x, y), path=pth); bo = next(c for c in fg.children if c.name.endswith("_body")); ids = None; KY = bo.data.shape_keys
    for f, v in ((1, KY.key_blocks[0].frame), (GO - 14, KY.key_blocks[0].frame)): KY.eval_time = v; KY.keyframe_insert("eval_time", frame=f)      # until then he stands on both feet, then he shifts his weight and goes
    [setattr(k, "interpolation", "LINEAR") for c in W3.curves(KY.animation_data.action) for k in c.keyframe_points]
    for f in [1, GO - 14] + list(range(GO, FRAMES + 3, 2)):      # the lantern hangs in his right hand: we follow that hand
        bpy.context.scene.frame_set(f); ev = bo.evaluated_get(bpy.context.evaluated_depsgraph_get()); me_ = ev.data; co = np.empty(len(me_.vertices) * 3, np.float32); me_.vertices.foreach_get("co", co); mw = np.array(ev.matrix_world); co = co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
        if ids is None:
            rel = co - np.array([x0, y0, gf(x0, y0)]); ok = np.where((rel[:, 2] > .36 * Hh) & (rel[:, 2] < .52 * Hh) & (rel[:, 0] > .11 * Hh))[0]; ok = ok[np.argsort(rel[ok, 2])]; ids = ok[:max(20, len(ok) // 6)]; print("[camp] hand", len(ok), rel[ids].mean(0).round(3))
        h_ = co[ids].mean(0); a_ = max(0, f - GO) / 24 * 5.2; sw = min(1, max(0, f - GO) / 24); q.location = (h_[0] + .03, h_[1] + .02, h_[2] - .215); q.rotation_euler = (.09 * math.sin(a_) * sw, .03 * math.sin(a_ * .5) * sw, 0); q.keyframe_insert("location", frame=f); q.keyframe_insert("rotation_euler", frame=f)
if SHOT == "S09":
    for i, (x0, y0, vx, vy, ph) in enumerate(((-1.9, 4.4, -.02, 1.55, 0), (.7, 6.4, .26, 1.70, 2.1), (3.9, 3.8, .52, 1.62, 4.0))):
        import people3d as PP, walk3d as W3
        q = lamp("lamp" + "ABC"[i], 0, 0, 0, E("LAMPW", "38"), 1.05); LAMPS.append(q); SPD = 1.45; sgn = (-1, -1, 1)[i]; sl = vx / vy; pth = (lambda y, x0=x0, y0=y0, sl=sl, ph=ph: x0 + sl * (y - y0) + .22 * math.sin((y - y0) * .55 + ph)); sg = (1, -1, 1)[i]
        col = bpy.data.collections.get("ACV_people") or bpy.data.collections.new("ACV_people"); col.name in C.col().children or C.col().children.link(col)
        fg = PP.person(f"ACV_fig_{i}", ("gang-lungi", "man-trousers", "gang-lungi")[i], (1.68, 1.72, 1.64)[i], bool(i == 2), col); fg.location = (pth(y0), y0, gf(pth(y0), y0) - .012); PP.look(fg, "guard"); W3.walk(fg, frames=(1, FRAMES + 2), phase=(.1, .55, .8)[i], speed=SPD, ground=lambda x, y: gf(x, y), path=pth, cycle=(22, 23, 21.4)[i])
        bo = next(c for c in fg.children if c.name.endswith("_body")); Hh = (1.68, 1.72, 1.64)[i]; ids = None; HAND = {}      # the lantern hangs in the free hand: we follow that hand through the whole walk
        for f in range(1, FRAMES + 3, 2):
            bpy.context.scene.frame_set(f); ev = bo.evaluated_get(bpy.context.evaluated_depsgraph_get()); me_ = ev.data; co = np.empty(len(me_.vertices) * 3, np.float32); me_.vertices.foreach_get("co", co); mw = np.array(ev.matrix_world); co = co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
            if ids is None:
                org = np.array(fg.matrix_world.translation) if False else np.array([pth(y0), y0, gf(pth(y0), y0)]); rel = co - org; ok = np.where((rel[:, 2] > .36 * Hh) & (rel[:, 2] < .52 * Hh) & (rel[:, 0] * sgn > .11 * Hh))[0]; ok = ok[np.argsort(rel[ok, 2])]; ids = ok[:max(20, len(ok) // 6)]; print("[camp] hand", i, len(ok), rel[ids].mean(0).round(3), "lowest", rel[ids, 2].min().round(3))
            HAND[f] = co[ids].mean(0)
        for f in range(1, FRAMES + 3, 2):
            t = (f - 1) / 24; y = y0 + SPD * t; x = pth(y); n_ = Vector((1, -sl, 0)).normalized(); a_ = 2 * math.pi * t / ((22, 23, 21.4)[i] / 24); h_ = HAND[f]; q.location = (h_[0] + .015 * sgn, h_[1] + .02, h_[2] - .215); q.rotation_euler = (.10 * math.sin(a_ + ph), .04 * math.sin(a_ * .5), 0); q.keyframe_insert("location", frame=f); q.keyframe_insert("rotation_euler", frame=f)
if SHOT == "S10":
    rope = tint(M["jute"], "ACV_rope_hero", (1.25, 1.20, 1.08)); RX, RY = 1.32, -.42; g0 = gz(RX, RY); r_ = .0135; z_ = lambda x, y, d=0: gz(x, y) + r_ * 1.05 + d
    if os.environ.get("ROPE", "tied") == "tied":      # a hank: 6 long loops side by side, and the end wound tight round their middle
        pth = []; n_ = 6
        for i in range(n_ * 24 + 1):
            t = i / 24 * 2 * math.pi; lay = i / (n_ * 24); u = .30 * math.cos(t) * (1 - .10 * math.sin(lay * 9)); pinch = .20 + .80 * min(1, abs(u) / .22) ** 1.4; v = .088 * math.sin(t) * pinch * (.55 + .45 * lay) + .012 * math.sin(lay * 17); x, y = RX + u * math.cos(.35) - v * math.sin(.35), RY + u * math.sin(.35) + v * math.cos(.35); pth.append((x, y, z_(x, y, .010 + .050 * lay * (1.3 - .5 * min(1, abs(u) / .22)))))
        strands("ACV_rope_hank", pth, r_, rope, 95); w = []
        for i in range(8 * 14 + 1):
            t = i / 14 * 2 * math.pi; u = -.095 + .19 * i / (8 * 14); v, h = .060 * math.cos(t), .046 + .050 * math.sin(t); x, y = RX + u * math.cos(.35) - v * math.sin(.35), RY + u * math.sin(.35) + v * math.cos(.35); w.append((x, y, g0 + max(.012, h)))
        w += [(RX + .20, RY + .19, g0 + .03), (RX + .33, RY + .22, z_(RX + .33, RY + .22)), (RX + .44, RY + .16, z_(RX + .44, RY + .16))]; strands("ACV_rope_wrap", w, r_, rope, 95)
    else:      # let go: it lies the way it fell, 2 loose loops and a long end
        pth = [(-.46, .16), (-.30, .22), (-.12, .16), (.02, .02), (.16, -.12), (.32, -.12), (.40, .02), (.32, .16), (.14, .20), (-.04, .12), (-.12, -.04), (-.04, -.18), (.14, -.24), (.34, -.26), (.52, -.18), (.60, -.02), (.72, .06), (.90, .02)]; q3 = Q.spline([(a, b, 0) for a, b in pth], 200); hz_ = []
        for i, (a, b, _) in enumerate(q3): c = sum(1 for (a1, b1, _) in q3[:max(0, i - 14)] if math.hypot(a - a1, b - b1) < r_ * 2.0); hz_.append(min(1, c))
        hz_ = np.convolve(np.pad(np.array(hz_, float), 7, "edge"), np.hanning(15) / np.hanning(15).sum(), "valid"); strands("ACV_rope_open", [(RX + a, RY + b, z_(RX + a, RY + b, min(1, h * 1.6) * r_ * 2.3)) for (a, b, _), h in zip(q3, hz_)], r_, rope, 95)
    LX, LY = E("LX", "1.84"), E("LY", "-.17"); FB.lantern((LX, LY, gz(LX, LY) + .002)); P.point_flame(); bpy.data.lights["ACV_lantern_light"].energy = E("LANT", "20"); [setattr(o_, "visible_glossy", False) for o_ in bpy.data.objects if o_.type == "LIGHT" and o_.name.startswith("ACV_lantern")]
for q in LAMPS: LIN(q)
# ---------------------------------------------------------------- light
if DAY: LOW, TOP, SK, SN = (.66, .74, .72), (.46, .55, .55), E("SKY", "1.0"), E("SUN", "3.4")
elif DAWN: LOW, TOP, SK, SN = (.060, .090, .094), (.026, .044, .049), E("SKY", ".85"), E("SUN", "1.3")
else: LOW, TOP, SK, SN = (.028, .0415, .0405), (.0085, .015, .0162), E("SKY", ".90"), E("SUN", ".95")
Q.sky(TOP, LOW, SK, .60); s = Q.sun(SN, 52 if not DAY else 58, E("AZ", "262" if not DAY else "120"), 38 if not DAY else 60, (.80, .95, .93)); s.visible_glossy = False
if not DAY:
    star = emit("ACV_star", "#dfeaff", 1.7 if not DAWN else .9); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); sm = bpy.data.meshes.new("ACV_star"); bm.to_mesh(sm); bm.free(); sm.materials.append(star)
    for i in range(900 if SHOT == "S01" else 0):      # only where the sky is open: 1 lonely star between trunks looks like a fault
        a, e_ = math.radians(rs.uniform(-70, 70)), math.radians(rs.uniform(13, 60)); o = bpy.data.objects.new(f"ACV_star_{i}", sm); C.col().objects.link(o); o.location = (900 * math.sin(a) * math.cos(e_), 900 * math.cos(a) * math.cos(e_), 900 * math.sin(e_)); o.scale = (rs.choice((.26, .30, .34, .34, .42, .55, .80)),) * 3; o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
log("recolour", RC.recolour(subjects=["ACV_rope"] if SHOT == "S10" else ["ACV_blanket_open"] if SHOT == "S02" else [], warm=["ACV_lantern", "ACV_ember"], warm_emit=["ACV_ember"], sat=.14, support_dim=.95, keep=["ACV_star", "ACV_sun", "ACV_ember", "ACV_ash", "ACV_lantern", "PPL_"], subject_sat=.35)); P.grey_leaves(.2, .95)
if DAY: Q.green(.5)
A0, A1 = (E("A0", "9"), E("A1", "46")) if not DAY else (E("A0", "10"), E("A1", "70")); AIRC = tuple(v * E("MIST", ".95" if not DAY else ".80") for v in LOW); Q.air([m for m in bpy.data.materials if not m.name.startswith(("ACV_star", "ACV_ember", "ACV_lantern", "ACV_flame"))], A0, A1, E("AM", ".94"), AIRC, SK)
# ---------------------------------------------------------------- cameras
sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; Z = lambda x, y, h: (x, y, gz(x, y) + h)
CAMS = {"S01": ((-1.5, -10.4, 3.3), (-.35, -5.7, 1.85), (.8, 4.0, 9.4), (.45, 1.6, .50), 27, (.3, .8, .2), 5.6),
        "S02": ((1.05, -2.75, .74), (1.55, -1.62, .62), (2.75, 4.0, .42), (3.05, 5.0, .62), 30, (BX, BY + .3, .1), 4.0),
        "S08": ((.55, -3.0, 1.12), (.15, -2.75, 1.10), (2.75, 5.0, .62), (2.95, 5.6, .72), 32, (3.2, 7.0, .6), 5.6),
        "S09": ((-1.0, -4.8, 1.35), (.9, -3.9, 1.30), (.5, 6.0, 1.15), (2.0, 9.0, 1.25), 32, (1.0, 5.0, 1.0), 5.6),
        "S10": ((.98, -1.95, .66), (1.14, -1.55, .55), (1.30, -.20, .05), (1.40, -.22, .06), 38, (1.35, -.42, .05), 5.6),
        "S21": ((-1.0, -6.4, 1.85), (-.75, -5.6, 1.70), (.25, 2.2, .35), (.25, 2.2, .35), 28, (.3, .8, .1), 5.6)}[SHOT]
cam = C.camera_move("cam", *CAMS[:5], focus=CAMS[5], fstop=CAMS[6], frames=FRAMES)
for f in (1, FRAMES // 2, FRAMES):      # the glow of a lantern always faces us
    pass
for q in bpy.data.objects:
    if "halo" in q:      # the glow stands .85 m behind its lantern, seen from the camera: in front of a man it washed out his far leg
        sc.frame_set(1); bpy.context.view_layer.update(); v_ = q.matrix_world.translation - cam.matrix_world.translation; v_.z = 0; q.location = v_.normalized() * E("HALOB", ".85")
    if "halo" in q: c_ = q.constraints.new("TRACK_TO"); c_.target = cam; c_.track_axis = "TRACK_Z"; c_.up_axis = "UP_Y"
sc.render.use_motion_blur = SHOT == "S09"; sc.render.motion_blur_shutter = .3; sc.frame_set(1); Q.finish(OUTB, None if os.environ.get("FIG_NOSTILL") else STILL, SMP, FR or "1", E("EXP", "1.25" if not DAY else ".25"), log)
