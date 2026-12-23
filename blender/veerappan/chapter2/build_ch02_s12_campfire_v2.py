"""CH02-S12 the camp fire (Chapter II, "The Hut"), PC, 2026-12-23.
v2 (user, 23 Dec: "This needs to look more like bonfire and natural"): a messy stack of crooked branches, simulated flames, sparks,
smoke, an ash bed, stones of all sizes, and the tumblers left where people sat, not in a circle.
The flames are a Blender fluid bake, made again on each machine: FIRE_RES (64 test, 128 final), cache in FIRE_CACHE.
FIRE_STILLS=1,200,384 renders several stills: then only 70 sim frames are baked and each still gets its own flames.

"Gopal, who was there, said there was only one captain."  9 people in that camp, by his count (Rediff, 11 Aug 2000): 9 steel tumblers.
8 stand close round the embers, 1 stands apart, by the radio.  Night, close to the ground, mist between the trunks.  No weapons, no faces.
Look: the ambulance road recipe.  The embers are the only warm light; the lone tumbler gets the gloss.
  blender -b --factory-startup --python build_ch02_s12_campfire_v1.py -- <out.blend> [still.png|-] [samples] [still frame]
384 frames: a slow glide past the ring of tumblers that ends on the one set apart."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ch02_common import *
from ch02_common import _tube, _mesh
a = sys.argv[sys.argv.index("--") + 1:]; OUTB = os.path.abspath(a[0]); STILL = a[1] if len(a) > 1 and a[1] != "-" else None
SAMPLES = int(a[2]) if len(a) > 2 else 96; SFS = [int(x) for x in os.environ["FIRE_STILLS"].split(",")] if os.environ.get("FIRE_STILLS") else [int(a[3]) if len(a) > 3 else 1]; SF = SFS[0]; FR = 384; PRE = 36
log = lambda *x: print("[fire]", *x, flush=True); random.seed(11); C.reset(); M = materials()

# ---------------------------------------------------------------- the ground: trodden mud round the fire, leaves further out
rs = np.random.RandomState(3); PH = rs.uniform(0, 6.28, (12, 2)); FQ = rs.uniform(.6, 4.2, (12, 2)) * rs.choice([-1, 1], (12, 2)); AM = .022 / (1 + np.abs(FQ).sum(1) * .3)
def Hf(X, Y):
    r = np.sqrt(X ** 2 + Y ** 2); z = sum(am * np.sin(X * f[0] + p[0]) * np.cos(Y * f[1] + p[1]) for am, f, p in zip(AM, FQ, PH))
    z = z + .005 * np.sin(X * 11.1 + 2 * np.sin(Y * 6.3)) * np.cos(Y * 9.3 + 1.7 * np.sin(X * 5.1)) + .003 * np.sin(X * 23.3 + Y * 17.1) * np.cos(Y * 27.7 - X * 9.9)
    return z * np.clip(r / .5, .25, 1) - .035 * np.exp(-(r / .24) ** 2) + np.clip((r - 6) / 26, 0, 1) ** 1.4 * 3.0
for n_ in M["mud"].node_tree.nodes:
    if n_.type == "BUMP": n_.inputs["Strength"].default_value = .38
near, FIELD = C.terrain("ACV_camp_ground", -4, 4, -4, 5, (640, 720), Hf, M["mud"])
far, FIELD2 = C.terrain("ACV_forest_floor", -70, 70, -40, 100, (480, 480), lambda X, Y: Hf(X, Y) - .06 + .12 * np.clip((np.sqrt(X ** 2 + Y ** 2) + .5 * np.sin(X * 1.7 + 1) * np.cos(Y * 1.3) + .3 * np.sin(X * 3.7 - Y * 2.9) - 2.3) / .8, 0, 1), M["leaves"])
gz = lambda x, y: float(C.ground_z(FIELD, np.array([x]), np.array([y]))[0])

# ---------------------------------------------------------------- the bonfire: crooked branches leaning on each other, ash, stones, embers
char = FB.flat("ACV_char", FB.srgb("#15181a"), rough=.9, coat=(0, .3)); ash = FB.flat("ACV_ash", FB.srgb("#5d6262"), rough=.95, coat=(0, .3))
em = bpy.data.materials.new("ACV_ember"); em.use_nodes = True; N, L = em.node_tree.nodes, em.node_tree.links; B = N["Principled BSDF"]; B.inputs["Base Color"].default_value = (.01, .009, .008, 1); B.inputs["Roughness"].default_value = .95
tc = N.new("ShaderNodeTexCoord"); no = N.new("ShaderNodeTexNoise"); no.noise_dimensions = "4D"; no.inputs["Scale"].default_value = 26; no.inputs["Detail"].default_value = 5; L.new(tc.outputs["Object"], no.inputs["Vector"])
cr = N.new("ShaderNodeValToRGB"); e = cr.color_ramp; e.elements[0].position = .44; e.elements[0].color = (0, 0, 0, 1); e.elements[1].position = .74; e.elements[1].color = (1, .47, .07, 1); k = e.elements.new(.56); k.color = (.62, .15, .008, 1)
L.new(no.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], B.inputs["Emission Color"]); B.inputs["Emission Strength"].default_value = 4.2
for f, w in ((1, 0), (FR, 1.5)): no.inputs["W"].default_value = w; no.inputs["W"].keyframe_insert("default_value", frame=f)

def burnt(src, name, r0=.20, r1=.36):
    """bark that is charred near the fire's heart, with glowing cracks in the hottest part"""
    m = src.copy(); m.name = name; N, L = m.node_tree.nodes, m.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); bc = B.inputs["Base Color"]
    g = N.new("ShaderNodeNewGeometry"); d = N.new("ShaderNodeVectorMath"); d.operation = "DISTANCE"; d.inputs[1].default_value = (0, 0, .15); L.new(g.outputs["Position"], d.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 13; nz.inputs["Detail"].default_value = 6; L.new(g.outputs["Position"], nz.inputs["Vector"])
    ad = N.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = .26; L.new(nz.outputs[0], ad.inputs[0]); L.new(d.outputs["Value"], ad.inputs[2])
    def rng_(a_, b_): q = N.new("ShaderNodeMapRange"); q.inputs["From Min"].default_value = a_ + .13; q.inputs["From Max"].default_value = b_ + .13; q.inputs["To Min"].default_value = 1; q.inputs["To Max"].default_value = 0; L.new(ad.outputs[0], q.inputs["Value"]); return q
    b_ = rng_(r0, r1); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(b_.outputs[0], mx.inputs[0]); mx.inputs[7].default_value = (.010, .0095, .009, 1)
    if bc.links: L.new(bc.links[0].from_socket, mx.inputs[6])
    else: mx.inputs[6].default_value = bc.default_value
    L.new(mx.outputs[2], bc)
    vo = N.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 130; wv = N.new("ShaderNodeTexNoise"); wv.inputs["Scale"].default_value = 30; wm = N.new("ShaderNodeVectorMath"); wm.operation = "SCALE"; wm.inputs["Scale"].default_value = .035; wa = N.new("ShaderNodeVectorMath"); L.new(g.outputs["Position"], wv.inputs["Vector"]); L.new(wv.outputs[1], wm.inputs[0]); L.new(g.outputs["Position"], wa.inputs[0]); L.new(wm.outputs[0], wa.inputs[1]); L.new(wa.outputs[0], vo.inputs["Vector"])
    cr_ = N.new("ShaderNodeMapRange"); cr_.inputs["From Min"].default_value = .0; cr_.inputs["From Max"].default_value = .06; cr_.inputs["To Min"].default_value = 1; cr_.inputs["To Max"].default_value = 0; L.new(vo.outputs["Distance"], cr_.inputs["Value"])
    h = rng_(.04, .15); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; pn = N.new("ShaderNodeTexNoise"); pn.inputs["Scale"].default_value = 24; L.new(g.outputs["Position"], pn.inputs["Vector"]); pr = N.new("ShaderNodeMapRange"); pr.inputs["From Min"].default_value = .50; pr.inputs["From Max"].default_value = .66; L.new(pn.outputs[0], pr.inputs["Value"]); mp = N.new("ShaderNodeMath"); mp.operation = "MULTIPLY"; L.new(cr_.outputs[0], mp.inputs[0]); L.new(pr.outputs[0], mp.inputs[1]); L.new(mp.outputs[0], mu.inputs[0]); L.new(h.outputs[0], mu.inputs[1]); st = N.new("ShaderNodeMath"); st.operation = "MULTIPLY"; st.inputs[1].default_value = 1.5; L.new(mu.outputs[0], st.inputs[0])
    B.inputs["Emission Color"].default_value = (1, .40, .05, 1); L.new(st.outputs[0], B.inputs["Emission Strength"]); return m
FB.desat(M["pole"], .4, .85); wood = burnt(M["pole"], "ACV_ember_wood", .25, .40)

def branch(n, p, q, r0, r1, mat, bend=.10, stubs=2, seg=9, sag=0.0):
    """a real branch: bent, tapering, knotty, with broken ends and stubs of twigs"""
    p, q = Vector(p), Vector(q); d = q - p; ln = d.length; K = max(8, int(ln / .035)); side = d.cross(Vector((0, 0, 1))); side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0)); up = side.cross(d).normalized()
    f1, f2, a1, a2 = R.uniform(0, 6.3), R.uniform(0, 6.3), R.uniform(.5, 1) * bend * ln, R.uniform(.2, .6) * bend * ln; kink = R.uniform(.3, .7); ka = R.uniform(-.8, .8) * bend * ln
    def P(t): env = math.sin(math.pi * min(1, max(0, t))) ** .7; w = a1 * math.sin(t * 4.2 + f1) + a2 * .5 * math.sin(t * 10 + f2) + ka * max(0, 1 - abs(t - kink) / .3); return p + d * t + side * (w * env) + up * ((a2 * math.sin(t * 5.5 + f2) - sag * 4 * t * (1 - t)) * env)
    bm = bmesh.new(); rings = []; knots = [(R.random(), R.uniform(0, 6.3), R.uniform(.15, .40)) for _ in range(3)]
    for i in range(K + 1):
        t = i / K; c = P(t); tn = (P(min(1, t + .01)) - P(max(0, t - .01))).normalized(); s1 = tn.cross(Vector((0, 0, 1))); s1 = s1.normalized() if s1.length > 1e-3 else Vector((1, 0, 0)); u1 = s1.cross(tn); rr = r0 + (r1 - r0) * t; ring = []
        for j in range(seg):
            an = 2 * math.pi * j / seg; kn = 1 + sum(h * math.exp(-((t - kt) * ln / .03) ** 2) * max(0, math.cos(an - ka_)) for kt, ka_, h in knots); rad = rr * kn * (1 + .10 * math.sin(an * 2 + f1 + t * 7) + R.uniform(-.06, .06)); jag = R.uniform(-.9, .9) * rr if i in (0, K) else 0
            ring.append(bm.verts.new(c + (s1 * math.cos(an) + u1 * math.sin(an)) * rad + tn * jag))
        rings.append(ring)
    for x_, y_ in zip(rings, rings[1:]):
        for j in range(seg): bm.faces.new((x_[j], x_[(j + 1) % seg], y_[(j + 1) % seg], y_[j]))
    for ring, fl_ in ((rings[0], True), (rings[-1], False)):
        c = bm.verts.new(sum((v.co for v in ring), Vector()) / seg)
        for j in range(seg): bm.faces.new((ring[(j + 1) % seg], ring[j], c) if fl_ else (ring[j], ring[(j + 1) % seg], c))
    o = FB.new_obj("ACV_wood_" + n, bm, [mat], smooth=True)
    if stubs:
        for i in range(stubs):
            t = R.uniform(.25, .85); b_ = P(t); dr = (side * R.choice((-1, 1)) * R.uniform(.5, 1) + up * R.uniform(.1, .9) + d.normalized() * R.uniform(.2, .8)).normalized(); branch(f"{n}_s{i}", b_, b_ + dr * R.uniform(.03, .11), (r0 + (r1 - r0) * t) * .42, .003, mat, .12, 0, 6)
    return o
G0 = gz(0, 0)
def on(x, y, dz=0): return (x, y, gz(x, y) + dz)
for i, (t, r_, o_) in enumerate(((.35, .036, .05), (2.55, .042, -.04), (4.75, .032, .03))):           # 3 thick ones on the ground, crossing off centre
    c, s_ = math.cos(t), math.sin(t); branch(f"base{i}", on(-c * .30 - s_ * o_, -s_ * .30 + c * o_, r_ * .9 + i * .022), on(c * R.uniform(.36, .50) - s_ * o_, s_ * R.uniform(.36, .50) + c * o_, r_ * .8 + i * .012), r_, r_ * .72, wood, .05, 1)
for i, t in enumerate((.10, .55, .95, 1.75, 2.15, 2.6, 3.05, 3.6, 3.95, 4.40, 5.0, 5.35, 5.95)):                             # the rest lean in, some fall short, some cross over
    c, s_ = math.cos(t), math.sin(t); foot = R.uniform(.21, .34); over = R.uniform(-.02, .11); top_ = R.uniform(.20, .37); rr = R.uniform(.012, .025)
    branch(f"lean{i}", on(c * foot, s_ * foot, rr * .4), (-c * over + R.uniform(-.035, .035), -s_ * over + R.uniform(-.035, .035), G0 + top_), rr, rr * R.uniform(.45, .7), wood, .09, R.choice((1, 2, 3)))
for i in range(12): t = R.uniform(0, 6.283); q = R.uniform(.05, .20); t2 = t + R.uniform(1.8, 4.2); branch(f"twig{i}", (math.cos(t) * q, math.sin(t) * q, G0 + R.uniform(.04, .17)), (math.cos(t2) * q * 1.5, math.sin(t2) * q * 1.5, G0 + R.uniform(.03, .22)), R.uniform(.005, .009), .003, wood, .14, 1, 6)
spare = burnt(M["pole"], "ACV_ember_spare", .0, .02)                                                     # not in the fire yet: broken branches lying where they were dropped
for i, (x, y, t, l_, rr) in enumerate(((-.78, -.30, .5, .62, .020), (-.86, -.16, .85, .48, .015), (-.70, -.12, .2, .55, .024), (.92, -.62, 2.3, .40, .013), (.30, 1.18, 2.9, .55, .018))):
    c, s_ = math.cos(t) * l_ / 2, math.sin(t) * l_ / 2; branch(f"spare{i}", on(x - c, y - s_, rr * .8), on(x + c, y + s_, rr * .8 + (.03 if i == 2 else 0)), rr, rr * .6, spare, .10, 2)
def lump(n, x, y, z, s, mat):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=s)
    for v in bm.verts: v.co *= R.uniform(.68, 1.22); v.co.z *= .62
    o = FB.new_obj(n, bm, [mat]); o.location = (x, y, z); o.rotation_euler = (R.uniform(0, 6), R.uniform(0, 6), R.uniform(0, 6)); return o
for i in range(150):
    q = abs(R.gauss(0, .115)); t = R.uniform(0, 6.283); x, y = q * math.cos(t), q * math.sin(t); lump(f"ACV_ember_{i}", x, y, gz(x, y) + .008 + .05 * math.exp(-(q / .09) ** 2) * R.random(), R.uniform(.006, .022), em if R.random() < .62 else char)
for i in range(150):
    q = R.uniform(.10, .46); t = R.uniform(0, 6.283); x, y = q * math.cos(t), q * math.sin(t); lump(f"ACV_ash_{i}", x, y, gz(x, y) + .001, R.uniform(.002, .009), ash if R.random() < .5 else char)
bed = bpy.data.materials.new("ACV_ash_bed"); bed.use_nodes = True; N, L = bed.node_tree.nodes, bed.node_tree.links; B = N["Principled BSDF"]; B.inputs["Roughness"].default_value = .97      # pale ash, black in the middle, no drawn edge
g = N.new("ShaderNodeNewGeometry"); ln_ = N.new("ShaderNodeVectorMath"); ln_.operation = "LENGTH"; L.new(g.outputs["Position"], ln_.inputs[0]); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 7; nz.inputs["Detail"].default_value = 9; nz.inputs["Roughness"].default_value = .68; L.new(g.outputs["Position"], nz.inputs["Vector"])
ad = N.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = .62; L.new(nz.outputs[0], ad.inputs[0]); L.new(ln_.outputs["Value"], ad.inputs[2]); rp = N.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = .36; rp.color_ramp.elements[0].color = (.012, .012, .012, 1); rp.color_ramp.elements[1].position = .56; rp.color_ramp.elements[1].color = (.20, .205, .20, 1); L.new(ad.outputs[0], rp.inputs[0]); L.new(rp.outputs[0], B.inputs["Base Color"])
al = N.new("ShaderNodeMapRange"); al.inputs["From Min"].default_value = .60; al.inputs["From Max"].default_value = .74; al.inputs["To Min"].default_value = .92; al.inputs["To Max"].default_value = 0; L.new(ad.outputs[0], al.inputs["Value"]); L.new(al.outputs[0], B.inputs["Alpha"])
C.terrain("ACV_ash_bed", -.7, .7, -.7, .7, (90, 90), lambda X, Y: Hf(X, Y) + .004, bed)
for i, (t, q, s) in enumerate(((.55, .47, .15), (1.05, .43, .21), (1.62, .50, .12), (2.35, .45, .24), (3.02, .49, .14), (3.62, .44, .18), (5.10, .52, .10), (5.75, .47, .17))):           # stones of all sizes, half sunk, a gap where wood was pushed in
    x, y = q * math.cos(t), q * math.sin(t); ms.add_model("Forest Rock", location=(x, y, gz(x, y) - s * .10), rot_z=R.uniform(0, 6.28), scale=s)

# ---------------------------------------------------------------- 8 tumblers where people sat, 1 apart by the radio
spots = [(.74, .10), (.70, .58), (.16, .86), (-.52, .66), (-.80, .22), (-.62, -.50), (-.50, -.62), (.40, -.70)]      # where people sat: 2 close together, gaps, 1 fallen over
for i, (x, y) in enumerate(spots):
    o = tumbler(i, x, y, M, gz(x, y) - .002)
    if i == 3: o.rotation_euler = (math.radians(92), 0, .9); o.location.z = gz(x, y) + .036
AX, AY = 1.22, .50; ms.add_model("Forest Rock", location=(AX + .02, AY + .06, gz(AX, AY) - .20), rot_z=2.2, scale=.36)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
def top(x, y):                                                     # stand things on whatever is really under them
    ok, p, n, *_ = bpy.context.scene.ray_cast(dg, Vector((x, y, 3)), Vector((0, 0, -1))); return p.z if ok else gz(x, y)
zt = min(top(AX + dx, AY + dy) for dx in (-.03, 0, .03) for dy in (-.03, 0, .03)); lone = tumbler("lone", AX, AY, M, zt)
lone.data.materials.clear(); st = M["steel"].copy(); st.name = "ACV_lamp_lone_steel"; lone.data.materials.append(st)

def radio(x, y, z, rot):
    """a small transistor radio of the time, no brand: body, round speaker of real holes, tuning window with a needle, 2 knobs, handle, aerial"""
    root = bpy.data.objects.new("ACV_radio_root", None); C.col().objects.link(root); P = []
    def b(n, c, s, m_, r=.003): o = C.box("ACV_radio_" + n, c, s, m_, rnd=r); P.append(o); return o
    def t(n, p, q, r, m_): o = C.cyl("ACV_radio_" + n, p, q, r, m_, seg=20); P.append(o); return o
    b("body", (0, 0, .062), (.205, .052, .124), M["black"], .010); b("face", (0, -.0255, .062), (.190, .004, .110), M["grey"], .004); b("window", (.043, -.0285, .092), (.092, .003, .030), M["glass"], .002); b("needle", (.030, -.0302, .092), (.0016, .001, .024), M["steel"], 0)
    for r_ in range(5):
        for k in range(1 if r_ == 0 else r_ * 6): an = 2 * math.pi * k / max(1, r_ * 6); t(f"h{r_}_{k}", (-.052 + math.cos(an) * r_ * .0088, -.0272, .062 + math.sin(an) * r_ * .0088), (-.052 + math.cos(an) * r_ * .0088, -.0290, .062 + math.sin(an) * r_ * .0088), .0030, M["black"])
    for i, kx in enumerate((.024, .066)): t(f"k{i}", (kx, -.027, .040), (kx, -.038, .040), .0125, M["black"])
    V, F, U = [], [], []; _tube([(-.095, 0, .118), (-.09, 0, .150), (0, 0, .160), (.09, 0, .150), (.095, 0, .118)], .005, 8, V, F, U); P.append(_mesh("ACV_radio_handle", V, F, U, M["black"]))
    t("aer1", (.088, .012, .122), (.150, .040, .300), .0028, M["steel"]); t("aer2", (.150, .040, .300), (.196, .061, .432), .0018, M["steel"])
    for o in P: o.parent = root
    root.location = (x, y, z); root.rotation_euler.z = rot; return root
RX, RY = 1.98, .92; radio(RX, RY, gz(RX, RY) - .004, -.42)

def folded(n, x, y, w, l, rot, mat, layers=5):
    """a cotton cloth folded small: soft layers with a rounded fold on one side"""
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); nx, ny = 26, 22; f1 = R.uniform(0, 6)
    for k in range(layers):
        G = [[bm.verts.new((-w / 2 + w * i / nx + .006 * math.sin(j * .5 + k), -l / 2 + l * j / ny + .004 * math.sin(i * .4 + k * 2), .008 + k * .011 + .0035 * math.sin(i * .35 + f1 + k) * math.cos(j * .3 + k) - .012 * (abs(i / nx - .5) * 2) ** 6 * (k / layers))) for i in range(nx + 1)] for j in range(ny + 1)]
        for j in range(ny):
            for i in range(nx):
                f = bm.faces.new((G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]))
                for lp in f.loops: lp[uvl].uv = (lp.vert.co.x * 2, lp.vert.co.y * 2)
    o = FB.new_obj(n, bm, [mat], smooth=True); so = o.modifiers.new("t", "SOLIDIFY"); so.thickness = .008; o.location = (x, y, gz(x, y)); o.rotation_euler.z = rot; return o
folded("ACV_cloth_a", -.98, .42, .24, .20, .5, M["jute"]); folded("ACV_cloth_b", .42, 1.02, .22, .19, 2.2, M["tarp"], 4); rolled("ACV_blanket", -.55, 1.15, .62, .085, 1.1, M["jute"], gz(-.55, 1.15), turns=4)
log("props")

# ---------------------------------------------------------------- the forest: single trunks against the mist, a dark wall beyond
CAM0, CAM1, LK0, LK1 = (-.78, -1.62, .40), (.80, -.44, .235), (.02, .10, .06), (1.30, .56, .12)
def ahead(x, y): return y > -1 and -14 < x < 26 and y < 27
TP = C.tree_protos(); forest(FIELD2, 12000, (-65, 65, -35, 95), lambda x, y: math.hypot(x, y) > 5.5 and not ahead(x, y) and not (y < 0 and abs(x) < 4), seed=5, scale=(6.5, 13.0), TP=TP)
forest(FIELD2, 170, (-14, 26, 3.5, 27), lambda x, y: math.hypot(x, y) > 8.0, seed=21, scale=(6.0, 9.0), kinds=(0, 1, 2, 3, 4), TP=TP)
forest(FIELD2, 60, (-12, 18, 3, 16), lambda x, y: math.hypot(x, y) > 4.2, seed=6, scale=(1.4, 3.2), TP=TP)
for args in (("Dry Grass", 220, (-7, 1.8, 9, 9), 3),):
    try: ms.scatter(args[0], args[1], area=args[2], seed=args[3], lod=1, avoid=[(0, 0, 2.6), (1.6, .8, 1.0)])
    except Exception as x: log("grass skipped", x)
log("forest")

# ---------------------------------------------------------------- light and camera
C.light("night", key_energy=1.5, key_rot=(48, 0, 150), world_strength=.85, haze=((2, 8, 4), (60, 60, 9), .012))
mist_cards((-.2, -1.4, .4), (1.3, 6, .4), ((7.5, .035, .35, 4), (11, .07, .5, 6), (16, .12, .7, 9), (23, .19, .95, 13)))
fire = point("ACV_lantern_flames", (0, 0, G0 + .34), 20.0, .13); fire.data.color = (1.0, .50, .17); low = point("ACV_lantern_embers_low", (.03, -.03, G0 + .07), 2.2, .07); low.data.color = (1.0, .32, .07)
def flick(id_, path, idx, layers):
    id_.keyframe_insert(path, index=idx, frame=1); act = id_.animation_data.action
    try: fc = act.fcurves[-1]
    except AttributeError: fc = act.layers[0].strips[0].channelbag(act.slots[0]).fcurves[-1]
    for sc_, st_, ph in layers: nz = fc.modifiers.new("NOISE"); nz.scale = sc_; nz.strength = st_; nz.phase = ph; nz.depth = 1
flick(fire.data, "energy", -1, ((5, 5, 1), (13, 7, 20))); flick(low.data, "energy", -1, ((30, 1.0, 5),))      # flames move the light quickly, embers slowly
flick(fire, "location", 0, ((9, .05, 3),)); flick(fire, "location", 2, ((7, .07, 8),))
glow = area("ACV_lantern_reach", (.18, .02, .34), (AX, AY, .10), (.30, .22), 5.0, (1.0, .47, .15)); glow.data.spread = math.radians(70)
area("ACV_sky_rim", (3.2, 3.6, 2.6), (AX, AY, .1), (3, 1.6), 60)       # the sky's cold edge on the steel, from behind
C.camera_move("cam", CAM0, CAM1, LK0, LK1, 32.0, focus=(AX, AY, zt + .05), fstop=5.6, frames=FR)
RC.recolour(subjects=["ACV_tumbler", "ACV_lamp_lone", "ACV_radio"], warm=["ACV_lantern", "ACV_ember"], warm_emit=["ACV_ember"], subject_sat=.4, keep=["ACV_beam_haze", "ACV_mist", "ACV_ember", "ACV_ash"])

# ---------------------------------------------------------------- the flames: a small gas simulation, sparks, a little smoke
sc = bpy.context.scene; RES = int(os.environ.get("FIRE_RES", "64")); LONG = len(SFS) == 1 and STILL is None; NSIM = FR + PRE if LONG else PRE + 14
CACHE = os.environ.get("FIRE_CACHE", os.path.join(os.path.dirname(OUTB), "fire_cache")); os.makedirs(CACHE, exist_ok=True)
dom = C.box("ACV_fire_domain", (0, 0, G0 + .47), (.72, .72, 1.02), char, rnd=0); md = dom.modifiers.new("Fluid", "FLUID"); md.fluid_type = "DOMAIN"; ds = md.domain_settings; ds.domain_type = "GAS"
ds.resolution_max = RES; ds.cache_type = "ALL"; ds.cache_directory = CACHE; ds.cache_frame_start = 1; ds.cache_frame_end = NSIM; ds.use_noise = RES >= 96
for k_, v_ in dict(vorticity=.32, alpha=.6, beta=.95, burning_rate=float(os.environ.get("FIRE_BURN", "1.35")), flame_smoke=.30, flame_vorticity=.9, flame_max_temp=1.9, flame_ignition=1.25, use_dissolve_smoke=True, dissolve_speed=38, time_scale=1.0).items(): setattr(ds, k_, v_)
for i, (x, y, z_, rr) in enumerate(((.0, .0, .10, .060), (.09, .05, .08, .042), (-.08, .06, .09, .045), (.03, -.10, .07, .040), (-.09, -.05, .06, .032), (.05, .02, .20, .028))):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rr); o = FB.new_obj(f"ACV_fire_source_{i}", bm, [char]); o.location = (x, y, G0 + z_); o.hide_render = True
    f_ = o.modifiers.new("Fluid", "FLUID"); f_.fluid_type = "FLOW"; fs = f_.flow_settings; fs.flow_type = "FIRE"; fs.flow_behavior = "INFLOW"; fs.fuel_amount = 1.0; fs.surface_distance = .6
    fs.use_texture = False; fs.fuel_amount = .8; fs.keyframe_insert("fuel_amount", frame=1)
    for f in range(8, NSIM, 9): fs.fuel_amount = R.uniform(.25, .95); fs.keyframe_insert("fuel_amount", frame=f)                # the fire breathes: tongues come and go
fm = bpy.data.materials.new("ACV_fire_volume"); fm.use_nodes = True; N, L = fm.node_tree.nodes, fm.node_tree.links; N.remove(N["Principled BSDF"]); pv = N.new("ShaderNodeVolumePrincipled"); L.new(pv.outputs[0], N["Material Output"].inputs["Volume"])
at = N.new("ShaderNodeAttribute"); at.attribute_name = "flame"; rp = N.new("ShaderNodeValToRGB"); e = rp.color_ramp; e.elements[0].position = .08; e.elements[0].color = (.55, .10, .006, 1); e.elements[1].position = .85; e.elements[1].color = (1, .52, .11, 1); k = e.elements.new(.42); k.color = (1, .30, .022, 1); L.new(at.outputs["Fac"], rp.inputs[0]); L.new(rp.outputs[0], pv.inputs["Emission Color"])
pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 1.35; L.new(at.outputs["Fac"], pw.inputs[0]); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = float(os.environ.get("FIRE_GAIN", "17")); L.new(pw.outputs[0], mu.inputs[0]); L.new(mu.outputs[0], pv.inputs["Emission Strength"])
dn = N.new("ShaderNodeAttribute"); dn.attribute_name = "density"; m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = .55; L.new(dn.outputs["Fac"], m2.inputs[0]); L.new(m2.outputs[0], pv.inputs["Density"]); pv.inputs["Density Attribute"].default_value = ""; pv.inputs["Color"].default_value = (.30, .32, .32, 1)
dom.data.materials.clear(); dom.data.materials.append(fm)
spark = bpy.data.materials.new("ACV_ember_spark"); spark.use_nodes = True; B = spark.node_tree.nodes["Principled BSDF"]; B.inputs["Emission Color"].default_value = (1, .42, .06, 1); B.inputs["Emission Strength"].default_value = 26
for i in range(46):                                                # sparks: thin, quick, drifting, gone after about a second
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=.0011, radius2=.0005, depth=R.uniform(.008, .020)); o = FB.new_obj(f"ACV_ember_spark_{i}", bm, [spark]); f = R.randint(-40, 24)
    while f < FR:
        life = R.randint(22, 46); x, y = R.gauss(0, .06), R.gauss(0, .06); vx, vy, vz = R.gauss(.004, .16) / 24, R.gauss(0, .16) / 24, R.uniform(.55, 1.25) / 24; w = R.uniform(.004, .016); ph = R.uniform(0, 6.3); last = None
        for q in range(0, life + 1, 2):
            po = Vector((x + vx * q + w * math.sin(q * .35 + ph), y + vy * q + w * math.cos(q * .29 + ph), G0 + .22 + vz * q * (1 - q / life * .35))); o.location = po; o.keyframe_insert("location", frame=f + q)
            if last is not None: o.rotation_euler = (po - last).to_track_quat("Z", "Y").to_euler(); o.keyframe_insert("rotation_euler", frame=f + q)
            o.scale = (1, 1, 1) if 0 < q < life else (0, 0, 0); o.keyframe_insert("scale", frame=f + q); last = po
        f += life + R.randint(2, 46)
sc.frame_start, sc.frame_end = 1, NSIM; sc.frame_set(1); bpy.context.view_layer.update(); bpy.ops.object.select_all(action="DESELECT"); dom.select_set(True); bpy.context.view_layer.objects.active = dom
import time; t0 = time.time(); bpy.ops.wm.save_as_mainfile(filepath=OUTB); bpy.ops.fluid.bake_all(); log("flames baked", RES, NSIM, "frames", round(time.time() - t0), "s")
sc.frame_start, sc.frame_end = 1, FR
if LONG: ds.cache_frame_offset = -PRE; sc.frame_set(SF); C.finish(OUTB, STILL, SAMPLES, exposure=1.0, log=log)
else:
    C.finish(OUTB, None, SAMPLES, exposure=1.0, log=log)
    gdev = "METAL" if sys.platform == "darwin" else "OPTIX"; cp = bpy.context.preferences.addons["cycles"].preferences; cp.compute_device_type = gdev; cp.get_devices()
    for d in cp.devices: d.use = d.type == gdev
    sc.cycles.device = "GPU"; sc.render.image_settings.color_depth = "8"; sc.cycles.volume_step_rate = 1.0
    for i, f in enumerate(SFS):
        want = PRE + 5 * i; ds.cache_frame_offset = f - want; sc.frame_set(f - 1); sc.frame_set(f); sc.render.filepath = STILL.replace(".png", f"_{f}.png"); bpy.ops.render.render(write_still=True); log("still", f, "sim", want)
