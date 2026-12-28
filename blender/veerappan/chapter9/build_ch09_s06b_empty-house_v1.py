"""CH09 S06b: "His family turns down the state funeral." The house of S01 on a grey morning, nobody there, the door closed, 1 lamp in the window (PC, 28 Dec 2026).
  Why its own scene: S01 has the gang in front of the house, and 2 of them stood there at the funeral line. Made from build_ch09_s01_field-house_v2.py (same house, same field, same seeds).
  The camera goes back from the yard into the tall crop, the leaves close in on both sides: S01's way in, the other way round
  FB1_RES=1920x1080 blender -b --factory-startup -y --python build_ch09_s06b_empty-house_v1.py -- <out.blend> <still.png> <samples> <frames>      env SKY SUN AZ EL WIN PANE EXP"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); os.environ.setdefault("FB1_FRAMES", "168"); sys.path[:0] = [HERE, os.path.join(VEER, "chapter7"), os.path.join(VEER, "chapter3")]
import ch03_common as Q, ch03_yard as Y, ch03_trees as T
from ch03_common import *
import ch07_cam as MV, house9 as HS
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[field-house]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d)); rn = random.Random(4); random.seed(4); C.reset(); M = P.materials(); T.FADE = True; SS = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); RW = .92      # the rows run along y, 92 cm apart; the camera walks between 2 of them
YF = -12.5      # the crop ends here, then a trodden yard
def H(X, Y_): f = SS((YF + .6 - Y_) / 1.2) * (Y_ > -60); return .05 * Q.fbm(X, Y_, 5, 3, 3) * SS((np.maximum(np.abs(X) - 4.6, np.abs(Y_ - 1) - 4.6)) / 3) + .012 * Q.fbm(X, Y_, .7, 3, 6) + f * .055 * np.cos((X / RW - .5) * 2 * math.pi) + SS((Y_ - 70) / 160) * (26 + 16 * Q.fbm(X, Y_, 120, 3, 2))
earth = photo_grey("ACV_fh_earth", "gravelly_sand", "#4e483c", "#8b806b", (.88, .98), .32, nstr=.8); HS.ground_mix(earth, "yard", .45); YD_ = lambda X, Y_: 1 - SS((np.maximum(np.abs(X) - 5.6, np.abs(Y_ + 4.6) - 6.0) + .9 * Q.fbm(X, Y_, 2.4, 3, 6)) / 1.8)
land, FL = C.terrain("ACV_fh_land", -170, 170, -45, 330, (480, 480), lambda X, Y_: H(X, Y_) - .05, earth); near, FN = C.terrain("ACV_fh_near", -13, 13, -34, 8, (560, 900), H, earth); gz = lambda x, y: float(C.ground_z(FN if abs(x) < 12.9 and -33.9 < y < 7.9 else FL, np.array([x]), np.array([y]))[0]); [HS.set_attr(o, "yard", YD_) for o in (land, near)]
pane = emit("ACV_lantern_pane", "#ffb765", E("PANE", ".72")); N, L = pane.node_tree.nodes, pane.node_tree.links; em_ = next(n for n in N if n.type == "EMISSION"); tc = N.new("ShaderNodeTexCoord"); sx = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["UV"], sx.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.inputs[3].default_value = E("PANE", ".72") * 1.25; mr.inputs[4].default_value = E("PANE", ".72") * .45; L.new(sx.outputs[1], mr.inputs[0]); L.new(mr.outputs[0], em_.inputs[1])
HO = HS.house("ACV_fh", Matrix.Translation((.35, 0, 0)), L=7.6, D=4.2, ph=.42, hw=2.55, pit=.62, vd=1.75, door=(.05, .95, 1.95), wins=((-2.45, .86, 1.0, .85), (2.5, .86, 1.0, .85)), lit=(0,), glow=pane, posts=[-3.68, -1.25, 1.35, 3.68], steps=2, seed=7, over=.5); W = HO["W"]; [setattr(o, "hide_render", True) for o in HO["open"]]; WX = W(-2.45, 0, .42 + 1.35)
ld = bpy.data.lights.new("ACV_lantern_window", "AREA"); ld.shape = "RECTANGLE"; ld.size, ld.size_y = .8, .95; ld.energy = E("WIN", "9"); ld.color = (1, .60, .27); lo = bpy.data.objects.new("ACV_lantern_window", ld); C.col().objects.link(lo); lo.location = (WX[0], .015, WX[2]); lo.rotation_euler = Vector((0, -1, -.35)).to_track_quat("-Z", "Z").to_euler(); lo.visible_camera = False
# plates and tumblers on the verandah floor, in the window's light
plate = [(.0, .004), (.105, .004), (.128, .016), (.140, .020), (.141, .023), (.127, .020), (.104, .009), (.0, .009)]; zf = .42 + .006
for i in range(0): P.lathe(f"ACV_fh_plate_{i}", plate, M["steel"], (*W(-2.05 + rn.uniform(-.006, .006), -1.36 + rn.uniform(-.006, .006), 0)[:2], zf + i * .0125), 56)
for i in range(0): P.lathe(f"ACV_fh_plate_b{i}", plate, M["steel"], (*W(-1.70, -1.44, 0)[:2], zf + i * .0125), 56)
[P.tumbler(i, *W(-1.92 + .10 * i, -1.10 - .03 * i, 0)[:2], M, zf) for i in range(0)]; P.pot("ACV_fh_pot", *W(2.9, -.42, 0)[:2], M, 1.05, .42); log("house")
# ---------------------------------------------------------------- the crop: 6 plants, stalk, 9 to 11 long bent leaves, a loose head
cm = FB.flat("ACV_fh_crop", FB.srgb("#66705c"), rough=.62); N, L = cm.node_tree.nodes, cm.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); ou = next(n for n in N if n.type == "OUTPUT_MATERIAL"); t = N.new("ShaderNodeBsdfTranslucent"); t.inputs[0].default_value = (*lin("#5f6b52"), 1); mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = .30; L.new(B.outputs[0], mx.inputs[1]); L.new(t.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], ou.inputs[0])
def crop(i):
    r = random.Random(60 + i); h = r.uniform(2.0, 2.35); V, F = [], []; n = 9; lx, ly = r.uniform(-.06, .06), r.uniform(-.06, .06); st = lambda z: Vector((lx * (z / h) ** 2, ly * (z / h) ** 2, z))
    for k in range(13):
        z = h * k / 12; c = st(z); q = .0125 * (1 - .55 * k / 12) * (1.18 if k % 2 else 1)
        V += [tuple(c + Vector((q * math.cos(a * math.pi / 3), q * math.sin(a * math.pi / 3), 0))) for a in range(6)]
    F += [(k * 6 + a, k * 6 + (a + 1) % 6, k * 6 + 6 + (a + 1) % 6, k * 6 + 6 + a) for k in range(12) for a in range(6)]; m = r.randint(9, 11); a0 = r.uniform(0, 6.28)
    for j in range(m):
        z = h * (.14 + .78 * j / (m - 1)); an = a0 + math.pi * (j % 2) + r.uniform(-.55, .55); o = Vector((math.cos(an), math.sin(an), 0)); sd = Vector((-o.y, o.x, 0)); Lf = r.uniform(.62, .88) * (1 - .35 * abs(j / (m - 1) - .45)); wd = r.uniform(.026, .036); p = st(z); el = math.radians(r.uniform(58, 70)); dr = math.radians(r.uniform(105, 150)); tw = r.uniform(-.5, .5); nn = 11; k0 = len(V)
        for s in range(nn + 1):
            u = s / nn; e = el - dr * u ** 1.25; d = o * math.cos(e) + Vector((0, 0, math.sin(e))); up = sd.cross(d); w = wd * (min(1, .45 + 3.2 * u) * (1 - u ** 2.6) + .02); sv = (sd * math.cos(tw * u) + up * math.sin(tw * u)); wv = up * (.012 * math.sin(s * 1.9 + j)); V += [tuple(p + sv * w + wv), tuple(p - up * w * .30), tuple(p - sv * w - wv)]; p = p + d * Lf / nn
        F += [(k0 + 3 * s + q, k0 + 3 * s + q + 1, k0 + 3 * s + q + 4, k0 + 3 * s + q + 3) for s in range(nn) for q in range(2)]
    for j in range(26):      # the loose head at the top
        z = h + .24 * j / 26 - .02; an = j * 2.4; c = st(h) + Vector((0, 0, z - h)); q = .10 * (1 - j / 34); e_ = c + Vector((q * math.cos(an), q * math.sin(an), .05)); k0 = len(V); s_ = Vector((-math.sin(an), math.cos(an), 0)) * .0045; V += [tuple(c - s_ * .5), tuple(c + s_ * .5), tuple(e_ + s_ * 1.6), tuple(e_ - s_ * 1.6)]; F.append((k0, k0 + 1, k0 + 2, k0 + 3))
    o = K.mesh(f"ACV_fh_cropplant_{i}", V, F, cm); o.shape_key_add(name="Basis"); sk = o.shape_key_add(name="sway"); co = np.array(V); f = (np.clip(co[:, 2], 0, None) / h) ** 2; q = co.copy(); q[:, 0] += .10 * f; q[:, 1] += .035 * f; q[:, 2] -= .012 * f; sk.data.foreach_set("co", q.astype(np.float32).ravel()); sk.slider_min = -1.5; w1, w2, ph = r.uniform(.8, 1.0), r.uniform(1.7, 2.1), r.uniform(0, 6)
    for fr in range(1, FRAMES + 6, 6): tt = fr / 24; sk.value = .38 * math.sin(w1 * tt + ph) + .16 * math.sin(w2 * tt + 2 * ph) + .22; sk.keyframe_insert("value", frame=fr)
    return o
CP = Y.protos("ACV_fh_crops", [crop(i) for i in range(6)]); pts = []; r_ = random.Random(12)
for i in range(-26, 27):
    x0 = (i + .5) * RW; y = -36.0
    while y < YF:
        y += r_.uniform(.20, .30); x = x0 + r_.gauss(0, .035); lane = i in (-1, 0)
        if y > YF - r_.uniform(0, .5) or r_.random() < .06: continue
        if lane and y < -24.6 or abs(x) < .40 + 1.25 * max(0, (y + 23.0) / 10.5) ** 1.2 and y > -24: continue
        pts.append((x, y, gz(x, y) - .02, r_.randrange(6), r_.uniform(.88, 1.10) * (.94 if abs(i + .5) < 2 else 1)))
for s in (-1, 1):      # the field goes on to both sides of the yard
    for i in range(24):
        x0 = s * (9.2 + i * RW); y = YF
        while y < 16: y += r_.uniform(.24, .36); pts.append((x0 + r_.gauss(0, .04), y, gz(x0, y) - .02, r_.randrange(6), r_.uniform(.88, 1.10)))
Q.put("ACV_fh_field", CP, pts, 3); log("crop", len(pts))
TP = C.tree_protos(); LF = T.tidy(TP); T.plant("ACV_wood_near", LF, [(-7.4, 6.8, 0, 9.5), (6.9, 8.2, 2, 10.5), (12.5, 12, 1, 10)], gz, .15, .08, seed=9); q_ = random.Random(6); far = []
while len(far) < 120:
    x, y = q_.uniform(-110, 110), q_.uniform(26, 150); k = q_.choice((0, 1, 2, 3)); far.append((x, y, gz(x, y) - .25, k, q_.uniform(7.5, 12)))
Q.put("ACV_wood_far", TP, far, 5).visible_shadow = False
RC.recolour(subjects=["ACV_fh_tile"], warm=["ACV_lantern"], warm_emit=["ACV_lantern"], subject_sat=.30, sat=float(os.environ.get("SAT", ".26")), keep=["ACV_sun", "ACV_lantern"]); Q.green(E("GREEN", ".5"))
for m in bpy.data.materials:
    for q in (m.node_tree.nodes if m.node_tree else []):
        if q.type == "BSDF_PRINCIPLED" and m.name.startswith("ACV_fh"): q.inputs["Coat Weight"].default_value = 0
sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; LOW, TOP, SK = (.300, .360, .352), (.120, .165, .172), E("SKY", ".80"); Q.sky(TOP, LOW, SK, .5); s_ = Q.sun(E("SUN", "1.5"), E("EL", "24"), E("AZ", "-122"), 24, (.90, .95, .92)); s_.data.color = (.90, .95, .92); s_.visible_glossy = False
Q.air([m for m in bpy.data.materials if not m.name.startswith(("ACV_lantern", "ACV_star", "ACV_fh_black"))], 13, 120, .95, tuple(v * .96 for v in LOW), SK)
FO = (.35, -.1, 1.4); cam = MV.path(FRAMES, [(0, (-.10, E("Y0", "-13.6"), 1.26), (.16, 0, 1.72), FO, 0, 35), (.5, (-.05, (E("Y0", "-13.6") + E("Y1", "-20.6")) / 2, 1.10), (.02, 0, 1.70), FO, 0, 35), (1, (.02, E("Y1", "-20.6"), .96), (-.16, 0, 1.70), FO, 0, 35)], fstop=E("FST", "2.8"), a=.16, f0=8, hold=E("HOLD", "36"))
sc.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "1", E("EXP", ".78"), log)
