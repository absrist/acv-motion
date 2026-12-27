"""CH12 S03, S04, S05: the edge of the village (Mac, 27 Dec 2026). Night, no moonlight, mist, 1 narrow road between big trees, low houses as shapes. Nobody, not even a shadow; no weapon; no place name; nothing red (the tail lights are warm orange). Env SHOT:
  S03 the camera sinks along a big trunk; behind it the van stands with open back doors and a weak light. The light dips twice, as if somebody stepped in, then it's as before | S04 inside: the camera slides sideways behind the 2 empty front seats, the dials are the only light
  S03B its 2nd part ("2 men come out of the dark."): low in the grass at the road's edge, sliding out of it; the light sinks in 2 steps at 72 and 100 (2 men get in) and comes back in 2 steps at 192 and 215
  S05 nearer, locked, mist at the wheels: the light dips and stays dim, the doors close, a thin line is left, 2 tail lights; the camera turns slowly after the van until the mist has it
  SHOT=S03 FB1_RES=1920x1080 blender -b --factory-startup -y --python build_ch12_s03_village-edge_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); SHOT = os.environ.get("SHOT", "S03"); os.environ.setdefault("FB1_FRAMES", {"S03": "576", "S03B": "288", "S04": "528", "S05": "648"}[SHOT]); sys.path[:0] = [HERE, os.path.join(VEER, "chapter9"), os.path.join(VEER, "chapter7"), os.path.join(VEER, "chapter3")]
import ch03_common as Q, ch03_yard as Y, ch03_trees as T
from ch03_common import *
import ch07_cam as MV, van12 as VN, house9 as HS
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[village]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d)); rn = random.Random(12); random.seed(12); C.reset(); M = P.materials(); T.FADE = True; FRAMES = int(os.environ["FB1_FRAMES"]); SS = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
# ---------------------------------------------------------------- the road: straight past the van, then a long bend to the right
ST = .25; pts = [(0.0, -60.0, 0.0)]
while len(pts) < 900: x, y, th = pts[-1]; s = len(pts) * ST - 60; th += ST / 46 * float(SS((s - 5) / 10)) * (1 if th < 1.1 else 0); pts.append((x + ST * math.sin(th), y + ST * math.cos(th), th))
PT = np.array(pts); S_ = np.arange(len(pts)) * ST - 60
def along(s, off=0.0): x, y, th = (float(np.interp(s, S_, PT[:, k])) for k in range(3)); return x + off * math.cos(th), y - off * math.sin(th), th
def road(X, Y_):
    X, Y_ = np.asarray(X, float), np.asarray(Y_, float); d = np.full(X.shape, 1e9)
    for (ax, ay, _), (bx, by, _) in zip(pts[::12][:-1], pts[::12][1:]): t = np.clip(((X - ax) * (bx - ax) + (Y_ - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1); d = np.minimum(d, np.hypot(X - ax - t * (bx - ax), Y_ - ay - t * (by - ay)))
    return d
RW = 1.95
def H(X, Y_): d = road(X, Y_); r = 1 - SS((d - RW) / 1.3); rut = np.exp(-((d - .78) / .24) ** 2); return .20 * Q.fbm(X, Y_, 8, 3, 3) * (1 - r) + .028 * Q.fbm(X, Y_, 1.2, 3, 6) - .06 * r - .035 * rut * r + .16 * np.exp(-((d - RW - 1.5) / .8) ** 2)
earth = photo_grey("ACV_gh_earth", "gravelly_sand", "#4e4c44", "#8a8474", (.86, .98), .32, nstr=.8); HS.ground_mix(earth, "road", .36); FL_ = lambda X, Y_: 1 - SS((road(X, Y_) + .5 * Q.fbm(X, Y_, 1.6, 3, 5) - RW) / .9)
land, FLa = C.terrain("ACV_ve_land", -110, 130, -40, 150, (420, 380), lambda X, Y_: H(X, Y_) - .03, earth); near, FN = C.terrain("ACV_ve_near", -14, 18, -20, 30, (520, 800), H, earth); gz = lambda x, y: float(C.ground_z(FN if -13.9 < x < 17.9 and -19.9 < y < 29.9 else FLa, np.array([x]), np.array([y]))[0]); [HS.set_attr(o, "road", FL_) for o in (land, near)]; log("land")
# ---------------------------------------------------------------- big trees; low houses as shapes in the mist
TP = C.tree_protos(); LF = T.tidy(TP); BIG = [(3.62, -10.6, 0, 14.5), (-5.6, 5.5, 2, 14), (6.4, 6.5, 1, 14), (-6.4, 17.5, 0, 14.5), (5.4, 24, 2, 14), (-1.8, 34, 1, 14), (-7.6, -7.5, 1, 14)]
T.plant("ACV_wood_near", LF, BIG, gz, .15, .08, seed=9); q_ = random.Random(6); far = []
while len(far) < 90:
    x, y = q_.uniform(-85, 100), q_.uniform(14, 120)
    if float(road(np.array([x]), np.array([y]))[0]) < 6 or any(math.hypot(x - a, y - b) < 5 for a, b, *_ in BIG + far) or (-32 < x < -7 and 12 < y < 44): continue
    k = q_.choice((0, 1, 2, 3, 5)); far.append((x, y, gz(x, y) - .25, k, q_.uniform(1.2, 2.0) if k == 5 else q_.uniform(9.5, 13)))
Q.put("ACV_wood_far", TP, far, 5).visible_shadow = False
wl = photo_grey("ACV_ve_wall", "painted_plaster_wall", "#4d524e", "#747a74", (.88, .97), .4, nstr=.4); tl = Q.tiles()
for i, (x, y, yaw, L, D, h, rise) in enumerate(((-13.5, 21, 82, 8.5, 4.6, 2.5, 1.5), (-15.5, 33, 70, 9, 5, 2.6, 1.7), (-24, 25, 95, 8, 5, 2.5, 1.6))): Q.tiled_range(f"ACV_ve_house{i}", x, y, math.radians(yaw), L, D, h, rise, wl, tl, z=gz(x, y) - .1, openings=[(-1.6, .9, .9, 1.0), (.6, 1.0, 0, 2.0)], verandah=1.4)
gm = FB.flat("ACV_gh_grassmat", FB.srgb("#59614f"), rough=.88); GP = Y.grass_protos(gm, 6, 3, (.10, .32), 30, .13); Y.grass("ACV_ve_grass", GP, FN, (-13, -18, 17, 28), int(E("GR", "9000")), lambda x, y: road(x, y) > RW + .55, 4, (.7, 1.5), 4.0, -.3, .3); log("trees, houses, grass")
# ---------------------------------------------------------------- the van, or its cab from inside
VX = -.35; ROT = math.radians(90)
if SHOT != "S04":
    v = VN.van(M, dome=1.0, tail=1.0, items=True); R_ = v["root"]; R_.location = (VX, 0, gz(VX, 0) + .02); R_.rotation_euler.z = ROT; [setattr(o, "location", o.location + Vector((.46, 0, 0))) for o in v["items"]["stretcher"]]; DOME = E("DOME", "46"); dm = v["dome"]; ln = next(n for n in v["lens"].node_tree.nodes if n.type == "EMISSION"); dm.color = (1.0, .70, .40)
    tails = [n for m in bpy.data.materials if m.name.startswith("ACV_lantern_tail") for n in m.node_tree.nodes if n.type == "EMISSION"]; tl_l = []
    for s in (-1, 1): d = bpy.data.lights.new("ACV_lantern_tailglow", "POINT"); d.color = (1.0, .42, .12); d.shadow_soft_size = .06; o = bpy.data.objects.new("ACV_lantern_tailglow", d); C.col().objects.link(o); o.parent = R_; o.visible_glossy = False; o.location = (-3.0, s * .84, 1.12); tl_l.append(d)
    def dim(keys):
        for f, k in keys: dm.energy = DOME * k; dm.keyframe_insert("energy", frame=f); ln.inputs[1].default_value = 7.0 * k; ln.inputs[1].keyframe_insert("default_value", frame=f)
    def tail(keys):
        for f, k in keys:
            for n in tails: n.inputs[1].default_value = 16 * k; n.inputs[1].keyframe_insert("default_value", frame=f)
            for d in tl_l: d.energy = 2.2 * k; d.keyframe_insert("energy", frame=f)
    if SHOT == "S03":      # 2 dips: somebody steps in, twice
        VN.doors(v, .84, .90); tail([(1, 0)]); dim([(1, 1), (318, 1), (330, .34), (344, .42), (362, 1), (402, 1), (413, .30), (428, .40), (448, 1), (FRAMES, 1)])
    elif SHOT == "S03B": VN.doors(v, .84, .90); tail([(1, 0)]); dim([(1, 1), (64, 1), (72, .42), (84, .68), (93, .68), (100, .28), (112, .40), (184, .40), (192, .30), (203, .68), (208, .68), (215, .52), (228, 1), (FRAMES, 1)])
    else:
        # v2 (PC, 27 Dec: on the words): 4 men get in at 425, 440, 455, 470; the doors close 492 to 516; tail lights 530; it drives off from 540
        dim([(1, 1), (96, 1), (110, .26), (124, .42), (418, .42)] + [q for g in (425, 440, 455, 470) for q in ((g - 5, .42), (g, .27), (g + 6, .42))] + [(FRAMES, .40)]); VN.doors(v, .84, .90, 1); SHUT = 488
        for k in range(0, 31, 2): u = float(SS(k / 22)); w = float(SS((k - 6) / 22)); VN.doors(v, .84 * (1 - u) + .004, .90 * (1 - w) + .004, SHUT + k)
        tail([(1, 0), (526, 0), (531, 1), (FRAMES, 1)]); G0 = 540; wh = [o for o in bpy.data.objects if o.parent is R_ and any(k in o.name for k in ("_tyre_", "_rim_", "_hub_"))]; z0 = R_.location.z
        for f in range(G0, FRAMES + 1, 2):
            t = (f - G0) / 24; s = 1.15 * t * t if t < 3.6 else 1.15 * 3.6 ** 2 + 8.28 * (t - 3.6); x, y, th = along(s, VX); R_.location = (x, y, z0 + .006 * math.sin(s * 2.1) * min(1, s)); R_.rotation_euler.z = ROT - th; R_.keyframe_insert("location", frame=f); R_.keyframe_insert("rotation_euler", index=2, frame=f)
            for o in wh: o.rotation_euler.y = s / .42; o.keyframe_insert("rotation_euler", index=1, frame=f)
        END = Vector((x, y, 1.3)); log("the van ends at", tuple(round(c, 1) for c in END))
    log("van")
else:
    # the cab: x = the way we look (the world's y). India: the wheel is on the right
    W = lambda a, b, c: (VX - b, a, c + .02); blk = grain(solid("ACV_cab_dark", "#252a29", .72), 260, .35, .0006); seat = grain(photo_grey("ACV_cab_seat", "painted_plaster_wall", "#3f4744", "#59625e", (.62, .82), 2.0, nstr=.12), 420, .4, .0005); lin_ = grain(solid("ACV_cab_lining", "#565d59", .9), 200, .3, .0006); met = FB.flat("ACV_cab_metal", FB.srgb("#8f9694"), rough=.3, metal=.9, coat=(0, .3))
    def bx(n, c, s, m, r=.02): x, y, z = W(*c); return C.box(n, (x, y, z), (s[1], s[0], s[2]), m, r)
    for b in (.42, -.42):      # 2 plain seats: a cushion, a back that leans, a head piece on 2 rods, 1 seam
        bx("ACV_cab_cushion", (.98, b, 1.02), (.52, .52, .16), seat, .06); bk = bx("ACV_cab_back", (.72, b, 1.36), (.13, .50, .66), seat, .055); bk.rotation_euler.x = math.radians(9); hd = bx("ACV_cab_head", (.655, b, 1.815), (.10, .29, .17), seat, .045); hd.rotation_euler.x = math.radians(7); [C.cyl("ACV_cab_rod", W(.685, b + s * .07, 1.62), W(.660, b + s * .07, 1.76), .006, met, 10) for s in (-1, 1)]
    da = bx("ACV_cab_dash", (1.83, 0, 1.24), (.46, 1.72, .30), blk, .06); bx("ACV_cab_dashtop", (1.92, 0, 1.40), (.36, 1.74, .05), blk, .02); bx("ACV_cab_hood", (1.72, -.42, 1.462), (.22, .40, .035), blk, .015)
    pan = bx("ACV_cab_cluster", (1.665, -.42, 1.345), (.05, .36, .13), blk, .012)
    def dial(b, r, ang):
        em_ = emit("ACV_lantern_dial", "#ffb268", E("DIAL", "1.5")); n = 27; a0, a1 = math.radians(215), math.radians(-35)
        for i in range(n): a = a0 + (a1 - a0) * i / (n - 1); l = .010 if i % 3 else .017; C.cyl("ACV_lantern_tick", W(1.636, b - r * math.cos(a), 1.350 + r * math.sin(a)), W(1.636, b - (r - l) * math.cos(a), 1.350 + (r - l) * math.sin(a)), .0011 if i % 3 else .0019, em_, 6)
        C.cyl("ACV_lantern_needle", W(1.634, b, 1.350), W(1.634, b - r * .82 * math.cos(ang), 1.350 + r * .82 * math.sin(ang)), .0016, em_, 6); C.cyl("ACV_cab_dialhub", W(1.640, b, 1.350), W(1.630, b, 1.350), .008, blk, 16)
    dial(-.33, .050, math.radians(212)); dial(-.50, .050, math.radians(120)); [C.cyl("ACV_cab_knob", W(1.61, b, 1.27), W(1.585, b, 1.27), .013, met, 16) for b in (-.02, .06, .14)]
    ctr = Vector((1.44, -.42, 1.335)); tilt = math.radians(52); ax = Vector((-math.cos(tilt), 0, math.sin(tilt))); e1 = Vector((0, 1, 0)); e2 = ax.cross(e1).normalized(); rim = lambda a, r=.205: ctr + (e1 * math.cos(a) + e2 * math.sin(a)) * r
    K.tube("ACV_cab_wheel", [W(*rim(a)) for a in np.linspace(0, 2 * math.pi, 73)[:-1]], .0135, blk, 5, True); [K.tube("ACV_cab_spoke", [W(*rim(a, r)) for r in (.03, .12, .20)], .010, blk, 4) for a in (math.radians(8), math.radians(172), math.radians(90), math.radians(270))]; C.cyl("ACV_cab_hub", W(*(ctr + ax * .012)), W(*(ctr - ax * .03)), .048, blk, 28); C.cyl("ACV_cab_column", W(*(ctr - ax * .02)), W(*(ctr - ax * .34)), .030, blk, 20)
    K.tube("ACV_cab_gear", [W(1.22, 0, .92), W(1.24, .01, 1.10), W(1.20, .02, 1.26)], .010, met, 4); Y.ell("ACV_cab_gearknob", W(1.198, .02, 1.275), (.024, .024, .027), blk)
    for s in (-1, 1):      # pillars, doors, the frame of the side windows
        K.tube("ACV_cab_pillar", [W(2.10, s * .86, 1.42), W(1.86, s * .845, 1.80), W(1.55, s * .82, 2.25)], .038, lin_, 6); bx("ACV_cab_door", (1.35, s * .92, 1.14), (1.5, .06, .74), lin_, .03); bx("ACV_cab_post", (.66, s * .90, 1.75), (.11, .07, 1.25), lin_, .03); K.tube("ACV_cab_sill", [W(2.05, s * .885, 1.515), W(.70, s * .885, 1.515)], .020, blk, 4); K.tube("ACV_cab_sidetop", [W(1.56, s * .83, 2.25), W(.60, s * .86, 2.28)], .034, lin_, 5)
    bx("ACV_cab_header", (1.52, 0, 2.29), (.12, 1.72, .09), lin_, .03); bx("ACV_cab_roof", (.45, 0, 2.38), (2.3, 1.95, .04), lin_, 0); bx("ACV_cab_floor", (1.0, 0, .87), (2.4, 1.95, .04), blk, 0); mr_ = bx("ACV_cab_mirror", (1.50, .02, 2.13), (.022, .23, .065), blk, .012); C.cyl("ACV_cab_mirrorstem", W(1.505, .02, 2.15), W(1.52, .02, 2.27), .008, blk, 10); [C.cyl("ACV_cab_wiper", W(2.075, b, 1.50), W(1.90, b + .30, 1.735), .005, blk, 8) for b in (-.55, .08)]
    d = bpy.data.lights.new("ACV_lantern_dials", "AREA"); d.shape = "RECTANGLE"; d.size, d.size_y = .30, .08; d.energy = E("DIALW", "1.6"); d.color = (1.0, .66, .36); o = bpy.data.objects.new("ACV_lantern_dials", d); C.col().objects.link(o); o.location = W(1.60, -.42, 1.35); o.rotation_euler = (Vector(W(.6, -.25, 1.6)) - Vector(W(1.60, -.42, 1.35))).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; q_ = P.area("ACV_cab_soft", W(-.35, .55, 2.15), W(1.0, -.1, 1.45), (1.0, .5), E("CABF", "2.2"), (.66, .86, .90)); q_.visible_glossy = False; q_.visible_camera = False; q2 = P.area("ACV_cab_sky", W(1.75, .2, 2.15), W(.9, 0, 1.4), (1.2, .25), E("CABS", "3"), (.66, .86, .90)); q2.visible_camera = False; q2.visible_glossy = False; log("cab")
# ---------------------------------------------------------------- night: a sky a little lighter than the trees, mist, no moon
RC.recolour(subjects=["ACV_ambulance"], warm=["ACV_lantern"], warm_emit=["ACV_lantern"], subject_sat=.18, sat=.14, keep=["ACV_lantern", "ACV_van_glass", "ACV_sun"]); P.grey_leaves(.15, .9)
for m in bpy.data.materials:
    for q in (m.node_tree.nodes if m.node_tree else []):
        if q.type == "BSDF_PRINCIPLED" and m.name.startswith(("ACV_gh", "ACV_ve", "ACV_cab_lining", "ACV_cab_seat", "ACV_van_canvas", "ACV_van_mattress")): q.inputs["Coat Weight"].default_value = 0
if SHOT != "S04": dm.color = (1.0, .70, .40)
sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; LOW, TOP, SK = (.046, .070, .071), (.014, .024, .026), E("SKY", "1.0"); Q.sky(TOP, LOW, SK, .5); s_ = Q.sun(E("SUN", ".55"), 68, -150, 55, (.74, .90, .92)); s_.data.color = (.74, .90, .92); s_.visible_glossy = False      # no moon: the glow of the sky from above, without a hard shadow
Q.air([m for m in bpy.data.materials if not m.name.startswith(("ACV_lantern", "ACV_cab"))], *((9, 58) if SHOT != "S05" else (8, 46)), .97, tuple(c * .96 for c in LOW), SK)
if SHOT == "S05":      # mist at the wheels: 6 soft sheets, they fade in above the ground and out at the top, and drift
    m = bpy.data.materials.new("ACV_mist_low"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o_ = N.new("ShaderNodeOutputMaterial"); mx = N.new("ShaderNodeMixShader"); tr = N.new("ShaderNodeBsdfTransparent"); em = N.new("ShaderNodeEmission"); em.inputs[0].default_value = (*[c * 1.5 for c in LOW], 1); em.inputs[1].default_value = SK; ge = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(ge.outputs["Position"], sp.inputs[0])
    def ramp(a, b, src):
        r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHERSTEP"; r.inputs[1].default_value, r.inputs[2].default_value = a, b; L.new(src, r.inputs[0]); return r.outputs[0]
    def mul(a, b):
        q = N.new("ShaderNodeMath"); q.operation = "MULTIPLY"; L.new(a, q.inputs[0])
        if isinstance(b, float): q.inputs[1].default_value = b
        else: L.new(b, q.inputs[1])
        return q.outputs[0]
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.35, .9, 1.1); L.new(ge.outputs["Position"], mp.inputs[0]); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1; nz.inputs["Detail"].default_value = 3; L.new(mp.outputs[0], nz.inputs["Vector"]); tc = N.new("ShaderNodeTexCoord"); sx = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sx.inputs[0])
    for f, x in ((1, 0.0), (FRAMES, 2.2)): mp.inputs["Location"].default_value = (x, 0, x * .12); mp.inputs["Location"].keyframe_insert("default_value", frame=f)
    if mp.id_data.animation_data: [setattr(k, "interpolation", "LINEAR") for c in K.C.fcurves(mp.id_data) for k in c.keyframe_points] if hasattr(K.C, "fcurves") else None
    al = mul(mul(mul(ramp(.0, .30, sp.outputs[2]), ramp(1.35, .35, sp.outputs[2])), ramp(.30, .72, nz.outputs["Fac"])), mul(ramp(0, .16, sx.outputs[0]), ramp(1, .84, sx.outputs[0]))); oi = N.new("ShaderNodeObjectInfo"); dv = N.new("ShaderNodeMath"); dv.operation = "MULTIPLY"; dv.inputs[1].default_value = .01; L.new(oi.outputs["Object Index"], dv.inputs[0]); al = mul(al, dv.outputs[0])
    vt = N.new("ShaderNodeTexCoord"); vt.object = R_; vs = N.new("ShaderNodeSeparateXYZ"); L.new(vt.outputs["Object"], vs.inputs[0]); inside = None      # v2: no mist inside the van: it lay on its floor
    for k, c, h in ((0, -.05, 2.48), (1, 0, .90), (2, 1.52, .90)):
        q = N.new("ShaderNodeMath"); q.operation = "COMPARE"; q.inputs[1].default_value = c; q.inputs[2].default_value = h; L.new(vs.outputs[k], q.inputs[0]); inside = q.outputs[0] if inside is None else mul(inside, q.outputs[0])
    iv = N.new("ShaderNodeMath"); iv.operation = "SUBTRACT"; iv.inputs[0].default_value = 1; L.new(inside, iv.inputs[1]); al = mul(al, iv.outputs[0]); L.new(al, mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o_.inputs[0]); m.cycles.emission_sampling = "NONE"
    for i, y in enumerate((-3.6, -2.95, -1.4, .4, 2.6, 6.0)): w = 7 + i * 1.5; p_ = K.mesh(f"ACV_mist_low{i}", [(-w, y, -.05), (w, y, -.05), (w, y, 1.4), (-w, y, 1.4)], [(0, 1, 2, 3)], [m]); p_.pass_index = (5, 11, 26, 34, 38, 42)[i]; p_.visible_shadow = False; p_.visible_diffuse = False; p_.visible_glossy = False
    sc.cycles.transparent_max_bounces = 24
# ---------------------------------------------------------------- the moves
g = lambda x, y: gz(x, y)
if SHOT == "S03": MV.path(FRAMES, [(0, (2.42, -12.5, 4.55), (1.55, -2.0, 3.55), (0, -2.5, 1.5), 0, 34), (.46, (2.18, -11.9, 1.75), (.25, -2.0, 1.62), (0, -2.5, 1.5), 0, 34), (1, (1.35, -9.9, 1.58), (-.05, -2.0, 1.55), (VX, -2.5, 1.5), 0, 34)], fstop=2.8, a=.12)
elif SHOT == "S03B": MV.path(FRAMES, [(0, (3.35, -7.7, .50), (.35, -2.0, 1.25), (0, -2.5, 1.4), 0, 32), (1, (1.75, -8.5, .98), (-.05, -2.0, 1.42), (0, -2.5, 1.4), 0, 33)], fstop=2.8, a=.16, clip=.02, even=1)
elif SHOT == "S05": A = (1.85, -8.3, 1.62); MV.path(FRAMES, [(0, A, (.25, -1.0, 1.42), (VX, -2.5, 1.4), 0, 34), (.4, A, (.9, 3.0, 1.42), (VX, 1, 1.4), 0, 34), (1, A, (END.x * .92, END.y, 1.55), tuple(END), 0, 38)], fstop=4.0, a=.34, f0=520)
else: CZ = 1.93; MV.path(FRAMES, [(0, W(-.02, .74, CZ - .02), W(2.6, .30, 1.60), W(1.6, 0, 1.4), 0, 27), (.5, W(-.10, .28, CZ), W(2.6, .06, 1.58), W(1.6, 0, 1.4), 0, 26), (1, W(-.22, -.06, CZ + .02), W(2.6, -.08, 1.57), W(1.6, 0, 1.4), 0, 25)], fstop=5.6, a=.14, clip=.02)
sc.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "1", E("EXP", "1.0"), log)
