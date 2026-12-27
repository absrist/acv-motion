"""CH09 S02b: the bus (PC, 27 Dec 2026). Until now 20.9 seconds of this lay over the ambulance road; user, 27 Dec, 19:22: "consider how I might ask you to change things. So you do them early."
What the voice says (silent test v4, chapter time) and what we see:
  SHOT=STOP    93.8-103.5  "Veerappan's walking, over open fields. / He stops a bus. Nagappa gets on, with the passengers."      they come out of the field onto the road; he walks on, alone, to its middle; the lights grow and stop in front of him
  SHOT=INSIDE  103.5-113.0 "A member of the Assembly told it like this. There's a police inspector on the road ahead."           in the bus, from behind: he stands beside the driver; far ahead, under a tube lamp, 1 outline
  SHOT=PASS    113.0-117.7 "Keep your lights on, Veerappan tells the driver."                                                     from behind the inspector: the bus rolls past him, everything lit, the red outline behind the driver
Source: a member of the Assembly, in the book (pages 100-101) and Rediff: 1.5 km over the fields, a bus stopped, the driver told to keep his lights on when an inspector stood on the road ahead. The inspector does nothing wrong in the picture: he stands under his lamp, the lights are in his eyes.
No face, no badge, no word, nobody is aimed at. 1 second spare at both ends.
  SHOT=STOP blender -b --factory-startup -y --python build_ch09_s02b_bus_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
SHOT = os.environ.get("SHOT", "STOP"); os.environ["FB1_FRAMES"] = {"STOP": "282", "INSIDE": "276", "PASS": "164"}[SHOT]
HERE = os.path.dirname(os.path.abspath(__file__)); V_ = os.path.dirname(HERE); sys.path[:0] = [os.path.join(V_, k) for k in ("chapter9", "chapter6", "chapter7", "figures")]
import jeep6 as J6
from wood6 import *
import bus9 as BU, people3d as PP, seat3d as ST, walk3d as W, ch07_cam as MV
from borrow import borrow
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[bus9]", *a, flush=True); rs = random.Random(25082002); C.reset(); M = P.materials(); sc = bpy.context.scene; STOP, INSIDE, PASS = (SHOT == k for k in ("STOP", "INSIDE", "PASS")); F0, F1 = 24, FRAMES - 24
# ---------------------------------------------------------------- the land: a narrow village road along y, no line on it, open fields with low earth banks
RW = 2.3; BX = .92      # half the road; the bus keeps to its own left (x > 0, it drives towards -y)
road = photo_grey("ACV_road_tar", "asphalt_02", "#2a2e2d", "#464a47", (.42, .75), .9); soil = photo_grey("ACV_fields_plain", "gravelly_sand", "#34372f", "#54564b", (.86, .97), .25, nstr=.7); edge = photo_grey("ACV_road_edge", "gravelly_sand", "#4a4b43", "#706f64", (.86, .97), .5, nstr=.7)
bank = lambda t, p, w=.55, h=.20: h * np.exp(-((((t + p / 2) % p) - p / 2) / w) ** 2)
def H(X, Y):
    d = np.clip((np.abs(X) - RW - .9) / 1.6, 0, 1); fl = d * d * (3 - 2 * d); wob = .5 * np.sin(X * .19 + 1) + .35 * np.sin(X * .43 + Y * .05); return -.05 - fl * (.34 + .05 * np.sin(X * .21 + 1) * np.cos(Y * .17)) + fl * np.maximum(bank(Y + wob * 1.3 + 4, 21.0), bank(np.abs(X) - 9.5 + .4 * np.sin(Y * .13), 23.0)) + np.clip((np.abs(X) - 55) / 60, 0, 1) * .8
Y0, Y1 = (-40, 150) if not INSIDE else (-70, 150)
g, FLD = C.terrain("ACV_fields", -46, 46, Y0, Y1, (300, 560), H, soil); g2, _ = C.terrain("ACV_fields_far", -230, 230, Y0 - 60, 420, (120, 140), lambda X, Y: H(X, Y) - .10 - .5 * ((np.abs(X) < 44) & (Y > Y0) & (Y < Y1)), soil); fld = lambda x, y: float(C.ground_z(FLD, np.array([x]), np.array([y]))[0]); C.plane("ACV_road", -RW, RW, Y0 - 50, 420, 0.0, road, 1, 90); gz = lambda x, y: 0.0 if abs(x) < RW else fld(x, y)
def strip(name, side, y0=Y0, y1=Y1 + 60, n=6400):      # the earth beside the tar: it eats into it a little, and thins out into the field (from build_ch12_c-g_road_v1.py)
    ys = np.linspace(y0, y1, n); w = lambda a, b, c: .5 * np.sin(ys * a + c) + .3 * np.sin(ys * b + 2 * c) + .2 * np.sin(ys * 1.7 + c); smo = lambda v: np.convolve(np.pad(v, 4, "edge"), np.ones(9) / 9, "valid"); rag = lambda sd, k: np.interp(ys, np.arange(y0, y1 + 1, k), np.random.RandomState(sd).uniform(-1, 1, len(np.arange(y0, y1 + 1, k)))); xi = RW - .20 + .11 * w(.35, .9, side) + .030 * smo(rag(5 + side, .33)) + .010 * smo(rag(9 + side, .16)); xo = RW + .55 + .16 * w(.22, .6, 3 + side) + .04 * smo(rag(15 + side, .4))
    return K.mesh(name, [(float(side * x), float(y), z) for y, a, b in zip(ys, xi, xo) for x, z in ((a, .0015), (b, .004))], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2)[::side] for k in range(n - 1)], edge)
strip("ACV_road_edge_l", -1); strip("ACV_road_edge_r", 1)
# ---------------------------------------------------------------- what stands there: few big trees, palms far off in the mist, young crop in rows, the police post with its tube lamp
TP, LF = woods(.56); PALM = Q.palms()
if STOP: trees = [(-11.5, 47, 0, 11), (13.5, 62, 1, 12), (-24, 74, 2, 12), (27, 88, 0, 13), (6.4, 104, 2, 12), (-7.4, 118, 1, 13)]; palms_ = [(-17, 58, 2, 1.0), (-19.5, 61, 0, .9), (21, 52, 1, 1.0), (33, 70, 2, 1.1), (-34, 66, 0, 1.05), (9.5, 92, 0, 1.0), (-13, 96, 1, 1.1)]; bushes = [(-6.6, 13, 1.1), (6.2, 21, 1.3), (-5.4, 34, 1.2), (5.6, 41, 1.4), (-13, 24, 1.5), (16, 30, 1.6)]
else: trees = [(-6.6, 24, 0, 11), (6.9, 38, 2, 12), (-7.0, 55, 1, 12), (7.2, 74, 0, 12), (-6.8, 92, 2, 12), (7.0, 110, 1, 12), (-7.6, -15, 1, 11), (-16, -5, 2, 12), (-21, 8, 0, 12), (6.8, -26, 0, 12), (-7.2, -38, 2, 12), (-29, -14, 1, 13)]; palms_ = [(-26, 13, 1, 1.0), (-30, 1, 0, 1.0), (-34, 20, 2, 1.1), (-23, -20, 2, .95), (18, 60, 0, 1.0), (-19, 71, 1, 1.0), (22, 98, 2, 1.1), (15, -40, 1, 1)]; bushes = [(-5.0, 14, 1.2), (5.2, 27, 1.4), (-5.3, 44, 1.3), (5.0, 60, 1.5), (-5.2, 80, 1.4), (-6.2, 3.5, 1.3), (-9, -9, 1.5), (-12, 2, 1.4)]
if INSIDE: trees += [(s * 4.7, y, k, 11.5) for s, y, k in ((-1, 14, 1), (1, 21, 0), (-1, 31, 2), (1, 47, 1), (-1, 63, 0), (1, 66, 2), (-1, 84, 1), (1, 90, 0), (-1, 104, 2), (1, 116, 1))]
T.plant("ACV_wood_road", LF, trees, gz, .25, .04, seed=8); T.plant("ACV_wood_bush", LF, [(x, y, 5, h) for x, y, h in bushes], gz, .10, .04, .5, seed=9, feet=False); Q.put("ACV_palm_far", PALM, [(x, y, gz(x, y) - .1, k, s) for x, y, k, s in palms_], 5)
GP = tuft_protos(("#6a7156", "#8b8764"), 1, (.10, .34), root=.05); xy = []
for s in (-1, 1):      # rows of young ragi; along the road wild grass
    for x in np.arange(5.0, 30, .62): xy += [(s * (x + rs.gauss(0, .05)), y + rs.uniform(-.10, .10)) for y in np.arange(-16, 42 if STOP else 30, .34 + .010 * x) if rs.random() < .90]
xy += [(s * (RW + .35 + abs(rs.gauss(0, .75))), rs.uniform(-22, 90)) for _ in range(5200) for s in (rs.choice((-1, 1)),)]; tufts("ACV_grass", GP, xy, gz, 12, (.45, 1.15)); log("tufts", len(xy))
pole = photo_grey("ACV_pole_grey", "concrete_wall_006", "#4a4d49", "#7a7d77", (.8, .95), .5); tube_m = emit("ACV_tube_light", "#8affe8", 5.0); post = []
def tube_pole(x, y, h, lit, inward=-1, name="a"):
    C.box("ACV_pole" + name, (x, y, h / 2 - .1), (.18, .18, h + .2), pole, .02); C.box("ACV_lamp_bracket" + name, (x + inward * .62, y, h - .35), (1.25, .06, .06), pole, .01); C.box("ACV_lamp_fitting" + name, (x + inward * 1.05, y, h - .47), (.13, 1.22, .07), pole, .01)
    if lit: C.box("ACV_tube_light" + name, (x + inward * 1.05, y, h - .53), (.06, 1.16, .06), tube_m, .015); q = P.area("ACV_tube" + name, (x + inward * 1.05, y, h - .57), (x + inward * 1.05, y, 0), (.06, 1.16), lit, (.42, 1.0, .90)); q.visible_camera = False; return q
if not STOP: tube_pole(3.95, E("POLEY", "4.75"), 5.6, E("TUBE", "210")); JM = J6.jeep(); J6.put(JM, "ACV_jeep_1", -4.15, -1.1, gz(-4.2, -2.4) + .02, 84)
else: tube_pole(-3.9, 128, 7.4, E("TUBE", "420"), 1)
# ---------------------------------------------------------------- greys first; the bus and the people keep the colours they are given
if INSIDE:      # the white bands painted on the trunks along Indian roads, .75 to 1.35 m over the ground: they flash by in the headlights
    for m_ in {o.data.materials[0] for o in bpy.data.objects if o.name.startswith(("ACV_wood_road", "ACV_foot_ACV_wood_road"))}:
        N, L_ = m_.node_tree.nodes, m_.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); bc = B.inputs["Base Color"]; ge = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); L_.new(ge.outputs["Position"], sp.inputs[0]); ra = N.new("ShaderNodeValToRGB"); mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0; mr.inputs["From Max"].default_value = 2; L_.new(sp.outputs["Z"], mr.inputs["Value"]); L_.new(mr.outputs[0], ra.inputs[0])
        e = ra.color_ramp; e.elements[0].position = .30; e.elements[0].color = (0, 0, 0, 1); e.elements[1].position = .315; e.elements[1].color = (.8, .8, .8, 1); k = e.elements.new(.60); k.color = (.8, .8, .8, 1); k = e.elements.new(.615); k.color = (0, 0, 0, 1); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L_.new(ra.outputs[0], mx.inputs[0]); mx.inputs[7].default_value = (.50, .52, .49, 1)
        if bc.links: L_.new(bc.links[0].from_socket, mx.inputs[6])
        else: mx.inputs[6].default_value = bc.default_value
        L_.new(mx.outputs[2], bc)
log("recolour", RC.recolour(subjects=[], warm=[], warm_emit=[], sat=.12, support_dim=.95, keep=["ACV_tube", "ACV_sun", "ACV_star"])); P.grey_leaves(.2, .9)
# ---------------------------------------------------------------- the bus
IN = E("INSIDE_L", {"STOP": "1.0", "INSIDE": ".34", "PASS": "1.15"}[SHOT]); LMP = E("LAMP", {"STOP": "1.1", "INSIDE": "7.5", "PASS": ".70"}[SHOT]); NS = [(2.39, .50), (2.39, .84), (1.57, .50), (1.57, .84), (.75, .50)]
b = BU.build(people=E("RIDERS", {"STOP": "9", "INSIDE": "15", "PASS": "15"}[SHOT]).__int__(), lamp=LMP, inside=IN, log=log, board=not INSIDE, empty=[] if STOP else NS + [(2.39, -.54), (2.39, -.22)]); R = b.root; R.rotation_euler.z = math.radians(-90); SEC = lambda f: (f - 1) / 24
def runs(v, y_end):      # v(frame) = speed; the place of the bus's nose in every frame, so that it is at y_end in the last one
    s = np.concatenate([[0], np.cumsum([(v(f) + v(f + 1)) / 48 for f in range(1, FRAMES)])]); return s, y_end + s[-1] - s
if STOP:
    HALT = 146; A_ = 3.7; v0 = 12.5; y_stop = E("YSTOP", "6.6"); v = lambda f: min(v0, max(0.0, A_ * (HALT - f) / 24)); S_, YN = runs(v, y_stop)
elif INSIDE: v = lambda f: 8.6 - 3.4 * float(SS((f - 150) / 110)); S_, YN = runs(v, E("YEND", "8.5"))
else: v = lambda f: E("SPEED", "4.2"); S_, YN = runs(v, E("YEND", "-20.3"))
r1 = np.random.default_rng(5); rough = lambda k, a: np.convolve(np.pad(r1.normal(size=FRAMES), k, "edge"), np.hanning(2 * k + 1) / np.hanning(2 * k + 1).sum(), "valid") * a; bz, br, bp = rough(3, .010), rough(5, .55), rough(4, .28)
for f in range(1, FRAMES + 1):
    sp = v(f); k = min(1, sp / 6); pit = bp[f - 1] * k
    if STOP: a = (v(f - 2) - v(f + 2)) * 6 / A_; pit += .75 * float(np.clip(a, 0, 1)) if f < HALT else .75 * math.exp(-(f - HALT) / 7) * math.cos((f - HALT) / 5.2)      # it dips its nose when it brakes, and rocks once
    R.location = (BX, float(YN[f - 1]) + 5.28, bz[f - 1] * k); R.rotation_euler = (math.radians(br[f - 1] * k), math.radians(pit), math.radians(-90)); R.keyframe_insert("location", frame=f); R.keyframe_insert("rotation_euler", frame=f); b.drive(f, float(S_[f - 1]))
log("nose at", [(f, round(float(YN[f - 1]), 1)) for f in (1, 24, 60, 100, 150, 200, FRAMES) if f <= FRAMES])
if STOP:      # close by the lamps would burn everything out: they are strong in the mist and weaker near us
    e0 = [l.data.energy for l in b.beams]; ls = b.lens.inputs[1].default_value
    for f in range(1, FRAMES + 1, 3): q = min(1, max(0, (YN[f - 1] - y_stop) / 55)); k = E("NEAR", ".34") + (1 - E("NEAR", ".34")) * q; [(setattr(l.data, "energy", e * k), l.data.keyframe_insert("energy", frame=f)) for l, e in zip(b.beams, e0)]; b.lens.inputs[1].default_value = ls * (.30 + .70 * q); b.lens.inputs[1].keyframe_insert("default_value", frame=f)
if PASS: b.lens.inputs[1].default_value = E("LENS", "14")
# ---------------------------------------------------------------- the people: the same men as in S01; nobody shows a face
col = bpy.data.collections.new("ACV_people"); C.col().children.link(col); PP.LOOKS["gang_dark"] = ((.16, .17, .15), .80, .42, .0, .85); PP.LOOKS["red_soft"] = (*PP.LOOKS["red"][:3], .03, PP.LOOKS["red"][4]); PP.LOOKS["police"] = ((.30, .33, .27), .80, E("PGAIN", ".62"), .0, .85); PP.LOOKS["pale"] = PP.LOOKS["pale"]
borrow("figures/move_people_v1.py", "standing dark_face stand cap_on walker body co stop only_him", globals())
sc.frame_start, sc.frame_end = 1, FRAMES
def shirt(f, colour, neck=.835):
    """the sitting models wear dark clothes: below the neck this one gets a plain pale shirt (folds come from the mesh)"""
    for o in f.children:
        for sl in o.material_slots:
            m = sl.material; N, L = m.node_tree.nodes, m.node_tree.links; B = next((n for n in N if n.type == "BSDF_PRINCIPLED"), None)
            if not B or not B.inputs["Base Color"].links: continue
            s = B.inputs["Base Color"].links[0].from_socket; tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = neck + .006; mr.inputs[2].default_value = neck - .006; L.new(sp.outputs[2], mr.inputs[0]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(mr.outputs[0], mx.inputs[0]); L.new(s, mx.inputs[6]); mx.inputs[7].default_value = (*colour, 1); L.new(mx.outputs[2], B.inputs["Base Color"])


def in_bus(f, x, y, turn=0.0): f.parent = R; f.location = (x, y, BU.FLOOR); f.rotation_euler = (0, 0, math.radians(-90 + turn)); return f
if STOP:
    men = {}; SP = 1.12
    pv_ = lambda y: E("VX", ".10") - 3.1 * (1 - float(SS((y + 5.2) / 5.6))); pn = lambda y: -2.6 + 5.4 * float(SS((y + 1.2) / 7.0)); pa = lambda y: pn(y - .15) - .30 - .85 * (1 - float(SS((y + 4.6) / 3.8)))      # he: out of the field, then straight up the middle of the road. The other one: along the road, and once the bus stands, through its lights to the door; his guard 1 step behind
    for n, kind, h, lk, y, at, sp_, ph, gun, pth, st in (("veerappan", "leader-tall", 1.80, "red_soft", E("VY", "1.0"), 102, 1.12, .12, True, pv_, 102), ("nagappa", os.environ.get("NKIND", "man-lungi"), 1.70, "pale", -4.0, 1, 1.02, .55, False, pn, 0), ("a", "gang-blanket", 1.70, "gang_dark", -5.25, 1, 1.02, .30, True, pa, 0)):
        f = walker(n, kind, h, lk, pth(y), y, 0, 0, at, sp_, ph, gun, pth); men[n] = f
        if st: stop(f, st)
        for q in (24, 102, 150, 190, 235, 258): sc.frame_set(q); log(n, q, [round(v, 2) for v in f.location[:2]])
    f = walker("b", "gang-lungi", 1.66, "gang_dark", -3.75, -2.7, -3.45, -1.7, 74, SP, .80, True); stop(f, 74); men["b"] = f
    only_him(men["veerappan"], "red_back", (1.2, -2.6, 2.4), E("RED", "3.2")); only_him(men["nagappa"], "pale_back", (1.4, -2.4, 2.4), E("PALE", "2"), colour=(.86, .96, .94))
else:
    vv = PP.person("ACV_veerappan", "leader-tall", 1.80, False, col); PP.look(vv, "red_soft"); vb = stand("v_", "leader-tall", 1.80, "red_soft", 0, 0, 0, False); [bpy.data.objects.remove(o) for o in list(vv.children_recursive) + [vv]]; vv = vb; me_ = body(vv).data; a_ = np.empty(len(me_.vertices) * 3, np.float32); me_.vertices.foreach_get("co", a_); a_ = a_.reshape(-1, 3); w_ = SS((a_[:, 2] - .50) / .16); t_ = np.radians(-E("BEND", "13")) * w_; y_, z_ = a_[:, 1] + .01, a_[:, 2] - .53; a_[:, 1], a_[:, 2] = y_ * np.cos(t_) - z_ * np.sin(t_) - .01, y_ * np.sin(t_) + z_ * np.cos(t_) + .53; me_.vertices.foreach_set("co", a_.ravel()); me_.update()      # he bends a little towards the driver
    VLX, VLY, VT = E("VLX", "3.24"), E("VLY", "-.20"), E("VTURN", "-4"); in_bus(vv, VLX, VLY, VT); only_him(vv, "red_back", (.7, -1.6, 2.35), E("RED", "1.7" if INSIDE else "7"), .5)
    lc = bpy.data.collections.new("LL_not_him"); [lc.objects.link(o) for o in vv.children]; [setattr(q.light_linking, "link_state", "EXCLUDE") for q in lc.collection_objects]; b.inside[0].light_linking.receiver_collection = lc      # the lamp right over his head would burn his red out
    a_ = np.array([v.co for v in body(vv).data.vertices], np.float32); q = (a_[:, 0] > .05) & (a_[:, 1] > .055) & (a_[:, 2] > .74) & (a_[:, 2] < .92); hd = a_[q].mean(0) * 1.80; t_ = math.radians(-90 + VT); hx, hy = VLX + hd[0] * math.cos(t_) - hd[1] * math.sin(t_), VLY + hd[0] * math.sin(t_) + hd[1] * math.cos(t_); log("his hand", [round(float(v), 2) for v in hd], "in the bus", round(hx, 2), round(hy, 2)); gp = Q.tubes("ACV_bus_grip", [([(hx, hy, BU.FLOOR), (hx, hy, 3.06)], .017, .017, 12)], bpy.data.materials["ACV_bus_steel"]); gp.parent = R      # the model's right hand is up at his shoulder: here it holds a steel pole
    nn = ST.man("ACV_nagappa", "leader-tall-sitting", 1.66, "pale", seat=.445, coll=col); in_bus(nn, 2.36, .76, 4); ST.key(nn, 1, lean=9, nod=10, turn=-6); shirt(nn, (.40, .39, .355)); only_him(nn, "pale_back", (.3, -1.0, 1.9), E("PALE", "1.3" if INSIDE else "2"), .5, (1.0, .92, .80))
    ph = 1.3
    for f in range(1, FRAMES + 1, 4):      # he rides standing: the bus rocks, he gives way a little later
        vv.rotation_euler = (math.radians(1.1 * math.sin(f / 24 * 2.1 + ph) + .6 * math.sin(f / 24 * 5.3)), math.radians(1.3 * math.sin(f / 24 * 1.7)), math.radians(-96 + 2.2 * math.sin(f / 24 * .8))); vv.keyframe_insert("rotation_euler", frame=f); ST.key(nn, f, tilt=1.6 * math.sin(f / 24 * 1.6 + 1))
    ins = stand("inspector", "leader-olive", 1.74, "police", E("IX", "3.30"), 0, E("ITURN", "88"), False); import pose3d as PO; ib = body(ins).data; ip, _, _ = PO.pose("leader-olive", dict(drop=(.006, 0, -.004), lean=1, head=(0, 0, 3), Lfoot=(-.060, .012, .064), Rfoot=(.066, -.004, .064), Lknee=(-.2, 1, .1), Rknee=(.2, 1, .1), Ltoe=(-.022, .074, -.052), Rtoe=(.024, .073, -.052), Rhand=(.148, .020, .472), Lhand=(-.148, .026, .472), Relbow=(.6, -.8, 0), Lelbow=(-.6, -.8, 0))); from mathutils.kdtree import KDTree; fu = PP.load("leader-olive"); kd = KDTree(len(fu.vertices)); [kd.insert(v.co, v.index) for v in fu.vertices]; kd.balance(); rd = W.ready("leader-olive", fu, False); assert len(rd.vertices) == len(ib.vertices); ib.vertices.foreach_set("co", ip[np.array([kd.find(v.co)[1] for v in rd.vertices])].ravel()); ib.update()      # his arms hang down: the model's raised hand looked like a phone call
    cap_on(ins, "ACV_inspector"); iz = ins.rotation_euler.z
    for f in range(1, FRAMES + 1, 6): ins.rotation_euler = (math.radians(.35) * math.sin(f / 24 * 1.6), math.radians(.5) * math.sin(f / 24 * .7 + 1), iz + math.radians(1.4) * math.sin(f / 24 * .5)); ins.keyframe_insert("rotation_euler", frame=f)
    only_him(ins, "police_rim", (0, -2.2, 3.4), E("IRIM", "4" if PASS else "1.2"), .7, (.55, 1.0, .92))
    if INSIDE:      # seen through the windscreen he is a dark shape in front of the lit grass, looking across the road as in the next shot: the headlights leave him, his lamp post and his jeep alone
        nb = bpy.data.collections.new("ACV_not_the_beams"); [nb.objects.link(o) for o in bpy.data.objects if o.type == "MESH" and (o.name.startswith(("ACV_inspector", "ACV_pole", "ACV_jeep_1", "ACV_lamp_bracket", "ACV_lamp_fitting")) or (o.parent and o.parent == ins))]
        for co_ in nb.collection_objects: co_.light_linking.link_state = "EXCLUDE"
        for l in b.beams: l.light_linking.receiver_collection = nb
        log("not in the headlights", [o.name for o in nb.objects][:8])
for m in bpy.data.materials:
    if m.name.startswith("PPL_") and m.use_nodes:
        B = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not B: continue
        for k in ("Roughness", "Specular IOR Level", "Coat Weight"):
            i = B.inputs[k]
            if i.links and i.links[0].from_node.type == "MAP_RANGE": q = i.links[0].from_node.inputs; q[3].default_value, q[4].default_value = {"Roughness": (.92, .90), "Specular IOR Level": (.22, 0), "Coat Weight": (0, 0)}[k]
            elif not i.links and k != "Roughness": i.default_value = {"Specular IOR Level": .22, "Coat Weight": 0}[k]
# ---------------------------------------------------------------- the night of Chapter IX: teal at the horizon, soft light, mist by distance (no flat sheets: a bus drives through it)
LOW, TOP_ = (.040, .060, .061), (.011, .020, .022); SK = E("SKY", {"STOP": ".70", "INSIDE": ".38", "PASS": ".70"}[SHOT]); Q.sky(TOP_, LOW, SK, .5); s_ = Q.sun(E("SUN", ".62"), 40, E("AZ", "-140" if STOP else "200"), 30, (.74, .90, .92)); s_.visible_glossy = False
hz = bpy.data.materials.new("ACV_beam_haze"); hz.use_nodes = True; N, L = hz.node_tree.nodes, hz.node_tree.links; N.remove(N["Principled BSDF"]); pv = N.new("ShaderNodeVolumePrincipled"); pv.inputs["Density"].default_value = E("HAZE", ".0060" if not INSIDE else ".0035"); pv.inputs["Anisotropy"].default_value = .6; pv.inputs["Color"].default_value = (.83, .90, .88, 1); L.new(pv.outputs[0], N["Material Output"].inputs["Volume"]); hb = C.box("ACV_beam_haze", (0, 45, 4.4), (70, 175, 10.6), hz, 0.0); hb.visible_shadow = False
Q.air([m for m in bpy.data.materials if not m.name.startswith(("ACV_beam_haze", "ACV_star", "ACV_bus_glass"))], E("A0", "10"), E("A1", "120"), E("AM", ".95"), tuple(v * .96 for v in LOW), SK)
# ---------------------------------------------------------------- the camera
if STOP: MV.path(FRAMES, [(0, (-5.4, -8.3, E("CZ0", "1.30")), (-1.3, 8, 1.15), (-2.2, -2, 1.1), 0, 32), (.45, (-3.0, -7.4, 1.02), (-.30, 10, 1.30), (-.6, 0, 1.1), 0, 32), (1, (-.75, -6.0, .74), (.38, 10, 1.62), (.1, .9, 1.1), 0, 32)], fstop=4.0, a=.18, clip=.05, even=.6)
elif INSIDE:
    cam = MV.path(FRAMES, [(0, (-1.55, .14, 2.06), (4.9, .10, 1.96), (3.2, 0, 2), 0, 31), (.5, (-.35, .15, 2.12), (4.9, .14, 2.00), (3.2, 0, 2), 0, 31), (1, (1.02, .16, 2.20), (5.2, .34, 2.04), (5.6, .5, 2), 0, 31)], fstop=5.6, a=.22, clip=.03, even=.4); cam.parent = R
else: MV.path(FRAMES, [(0, (9.1, .5, 1.42), (.9, 1.7, 1.78), (3.3, 0, 1.4), 0, 34), (.35, (8.8, -.1, 1.42), (.9, .7, 1.80), (2.6, 0, 1.6), 0, 34), (.75, (8.4, -.7, 1.45), (.9, -.9, 1.72), (2.6, 0, 1.6), 0, 34), (1, (8.2, -1.0, 1.45), (.9, -1.6, 1.64), (3.3, 0, 1.4), 0, 34)], fstop=4.0, a=.12, clip=.05)
if INSIDE: next(n for n in bpy.data.materials['ACV_bus_glass'].node_tree.nodes if n.type == 'MATH' and n.operation == 'MULTIPLY_ADD').inputs[1].default_value *= .35
sc.cycles.volume_step_rate = 2.0 if hasattr(sc.cycles, "volume_step_rate") else 1; sc.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "1", E("EXP", {"STOP": ".55", "INSIDE": "1.0", "PASS": ".55"}[SHOT]), log)
