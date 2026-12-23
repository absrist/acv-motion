"""CH02-S12 the camp fire (Chapter II, "The Hut"), PC, 2026-12-23.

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
SAMPLES = int(a[2]) if len(a) > 2 else 96; SF = int(a[3]) if len(a) > 3 else 1; FR = 384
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

# ---------------------------------------------------------------- the fire: 3 real stones, half burnt sticks, embers that breathe
char = FB.flat("ACV_char", FB.srgb("#15181a"), rough=.9, coat=(0, .3)); ash = FB.flat("ACV_ash", FB.srgb("#5d6262"), rough=.95, coat=(0, .3))
em = bpy.data.materials.new("ACV_ember"); em.use_nodes = True; N, L = em.node_tree.nodes, em.node_tree.links; B = N["Principled BSDF"]; B.inputs["Base Color"].default_value = (.01, .009, .008, 1); B.inputs["Roughness"].default_value = .95
tc = N.new("ShaderNodeTexCoord"); no = N.new("ShaderNodeTexNoise"); no.noise_dimensions = "4D"; no.inputs["Scale"].default_value = 26; no.inputs["Detail"].default_value = 5; L.new(tc.outputs["Object"], no.inputs["Vector"])
cr = N.new("ShaderNodeValToRGB"); e = cr.color_ramp; e.elements[0].position = .44; e.elements[0].color = (0, 0, 0, 1); e.elements[1].position = .74; e.elements[1].color = (1, .47, .07, 1); k = e.elements.new(.56); k.color = (.62, .15, .008, 1)
L.new(no.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], B.inputs["Emission Color"]); B.inputs["Emission Strength"].default_value = 4.2
for f, w in ((1, 0), (FR, 1.5)): no.inputs["W"].default_value = w; no.inputs["W"].keyframe_insert("default_value", frame=f)
def lump(n, x, y, z, s, mat):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=s)
    for v in bm.verts: v.co *= R.uniform(.72, 1.18); v.co.z *= .7
    o = FB.new_obj(n, bm, [mat]); o.location = (x, y, z); o.rotation_euler = (R.uniform(0, 6),) * 3; return o
for i in range(120):
    q = abs(R.gauss(0, .10)); t = R.uniform(0, 6.283); x, y = q * math.cos(t), q * math.sin(t); lump(f"ACV_ember_{i}", x, y, gz(x, y) + .012 + .05 * math.exp(-(q / .09) ** 2) * R.random(), R.uniform(.010, .026), em if R.random() < .72 else char)
for i in range(70):
    q = R.uniform(.12, .30); t = R.uniform(0, 6.283); x, y = q * math.cos(t), q * math.sin(t); lump(f"ACV_ash_{i}", x, y, gz(x, y) + .002, R.uniform(.004, .012), ash if R.random() < .6 else char)
def stick(n, p, q, r, mat): p, q = Vector(p), Vector(q); d = q - p; FB.bevel(FB.prism_obj("ACV_wood_" + n, Matrix.Translation((p + q) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(), d.length, r, [mat] * 2, n=9, jit=.14, cap_mi=0, rng=R), .003)
for i, t in enumerate((.3, 1.25, 2.4, 3.3, 4.35, 5.4)):
    c, s_ = math.cos(t), math.sin(t); r0, r1, rr = .055, R.uniform(.34, .52), R.uniform(.014, .023); mid = .17
    stick(f"c{i}", (c * r0, s_ * r0, gz(0, 0) + .055), (c * mid, s_ * mid, gz(c * mid, s_ * mid) + .035), rr * .92, char); stick(f"w{i}", (c * mid * .97, s_ * mid * .97, gz(c * mid, s_ * mid) + .036), (c * r1, s_ * r1, gz(c * r1, s_ * r1) + rr), rr, M["pole"])
for i, (x, y, rz, s) in enumerate(((-.33, .10, 40, .17), (.12, .34, 160, .20), (.30, -.13, 280, .16))): ms.add_model("Forest Rock", location=(x, y, gz(x, y) - .015), rot_z=math.radians(rz), scale=s)

# ---------------------------------------------------------------- 8 tumblers close round it, 1 apart by the radio
ang = [.05, .72, 1.5, 2.35, 3.05, 3.75, 4.45, 5.55]
for i, t in enumerate(ang): q = .60 + R.uniform(-.07, .09); x, y = q * math.cos(t), q * math.sin(t); tumbler(i, x, y, M, gz(x, y) - .002)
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
fire = point("ACV_lantern_embers", (0, 0, .15), 8.0, .12); fire.data.color = (1.0, .40, .11); low = point("ACV_lantern_embers_low", (.03, -.03, .055), 2.0, .07); low.data.color = (1.0, .30, .06)
for lt, amp in ((fire, 1.5), (low, .5)):                             # embers breathe: slow and uneven, never a flicker
    lt.data.keyframe_insert("energy", frame=1); act = lt.data.animation_data.action
    try: fc = act.fcurves[0]
    except AttributeError: fc = act.layers[0].strips[0].channelbag(act.slots[0]).fcurves[0]
    nz = fc.modifiers.new("NOISE"); nz.scale = 34; nz.strength = amp * 2; nz.depth = 1
glow = area("ACV_lantern_reach", (.18, .02, .34), (AX, AY, .10), (.30, .22), 5.0, (1.0, .47, .15)); glow.data.spread = math.radians(70)
area("ACV_sky_rim", (3.2, 3.6, 2.6), (AX, AY, .1), (3, 1.6), 60)       # the sky's cold edge on the steel, from behind
C.camera_move("cam", CAM0, CAM1, LK0, LK1, 32.0, focus=(AX, AY, zt + .05), fstop=5.6, frames=FR)
RC.recolour(subjects=["ACV_tumbler", "ACV_lamp_lone", "ACV_radio"], warm=["ACV_lantern", "ACV_ember"], warm_emit=["ACV_ember"], subject_sat=.4, keep=["ACV_beam_haze", "ACV_mist", "ACV_ember"])
bpy.context.scene.frame_end = FR; bpy.context.scene.frame_set(SF); C.finish(OUTB, STILL, SAMPLES, exposure=1.0, log=log)
