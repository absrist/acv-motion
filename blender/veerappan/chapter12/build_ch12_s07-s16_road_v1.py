"""CH12 S07 and S16 on the cold open's road (Mac, 27 Dec 2026), built from build_ch12_c-g_road_v1.py. Env SHOT:
  S07 the van from far, 18 s: we lie on the tar, its dashes run away under the lens towards 2 small lights in the mist; the camera rises to standing height and stays. No lorry, nobody, no flash
  S16 the player, 14 s: from straight above into the open, empty well, the 2 spindles turn without a tape and run down; the camera tilts up and back until the empty road in the mist is behind it, then holds 4 s"""
import os, sys
SHOT = os.environ.get("SHOT", "S07"); os.environ.setdefault("FB1_FRAMES", "437" if SHOT == "S07" else "336"); NIGHT = SHOT == "S07"
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "chapter3"))
import ch03_common as Q, ch03_yard as Y, ch03_trees as T
from ch03_common import *
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[road]", *a, flush=True); ON = NIGHT; E = lambda k, d: float(os.environ.get(k, d))
rng = random.Random(18102004); C.reset(); M = P.materials(); AMB = os.path.join(VEER, "ambulance")
road = photo_grey("ACV_road_tar", "asphalt_02", "#2c302f", "#4a4e4b", (.42, .75), .9); soil = photo_grey("ACV_fields_plain", "gravelly_sand", "#3a3d37", "#5a5c53", (.86, .97), .25, nstr=.7); edge = photo_grey("ACV_road_edge", "gravelly_sand", "#4a4b43", "#706f64", (.86, .97), .5, nstr=.7)
# ---------------------------------------------------------------- the land: flat fields, a narrow road along y
RW = 2.6
def H(X, Y): d = np.clip((np.abs(X) - RW - 1.3) / 1.8, 0, 1); return -.05 - d * d * (3 - 2 * d) * (.22 + .10 * np.sin(X * .21 + 1) * np.cos(Y * .17)) + np.clip((np.abs(X) - 60) / 60, 0, 1) * .6
g, FLD = C.terrain("ACV_fields", -130, 130, -40, 330, (260, 370), H, soil); gz = lambda x, y: float(C.ground_z(FLD, np.array([x]), np.array([y]))[0]); C.plane("ACV_road", -RW, RW, -40, 330, 0.0, road, 1, 90)
def strip(name, side, y0=-40, y1=330, n=9250):      # a strip of earth with 2 uneven edges: it eats into the tar a little, and thins out into the field
    ys = np.linspace(y0, y1, n); w = lambda a, b, c: .5 * np.sin(ys * a + c) + .3 * np.sin(ys * b + 2 * c) + .2 * np.sin(ys * 1.7 + c); smo = lambda v: np.convolve(np.pad(v, 4, "edge"), np.ones(9) / 9, "valid"); rag = lambda sd, k: np.interp(ys, np.arange(y0, y1 + 1, k), np.random.RandomState(sd).uniform(-1, 1, len(np.arange(y0, y1 + 1, k)))); xi = RW - .10 + .05 * w(.35, .9, side) + .016 * smo(rag(5 + side, .33)) + .006 * smo(rag(9 + side, .16)); xo = RW + .62 + .16 * w(.22, .6, 3 + side) + .04 * smo(rag(15 + side, .4)) + .012 * smo(rag(19 + side, .18))
    V = [(side * x, y, z) for y, a, b in zip(ys, xi, xo) for x, z in ((a, .0015), (b, .004))]; F = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2)[::side] for k in range(n - 1)]; return K.mesh(name, [tuple(map(float, v)) for v in V], F, edge)
strip("ACV_road_edge_l", -1); strip("ACV_road_edge_r", 1)
# ---------------------------------------------------------------- the van, on its own left, coming towards us
VY = 72.0
if NIGHT:
    lamps = dict(z=.98, y=.69, r=.085, strength=850.0, spot_deg=58.0, lens_strength=70.0, blend=.6, tilt_deg=3.5)
    van = AV.build_vehicle(os.path.join(AMB, "van_profile.json"), "ACV_ambulance", C.col(), lamps=lamps, mirrors=dict(x=1.62, z=1.6, h=.32, l=.16), lightbar_w=.96); van.rotation_euler.z = math.radians(-90)
    van.location = (1.15, VY, 0)
    for f in []:      # the road is empty first (10.15 PM); from frame 230 the lights come out of the mist, slow down softly, stand at 72 m from frame 630
        u = min(1.0, max(0.0, (f - 230) / 400)); van.location = (1.15, 285 - (285 - VY) * (1 - (1 - u) ** 1.7), 0); van.keyframe_insert("location", frame=f)
    if False: lorry = AV.build_vehicle(os.path.join(AMB, "lorry_profile.json"), "ACV_lorry", C.col(), body_white="#8d918c", tyre_w=.27, track=2.0, dual_rear=True, wheel_r=.56, mirrors=dict(x=2.85, z=2.05, h=.36, l=.18), bevel=.04)
    if False: lorry.location = (E("LOX", "-3.35"), E("LOY", "-1.0"), 0); lorry.rotation_euler.z = math.radians(90); [setattr(o, "visible_shadow", False) for o in bpy.data.objects if "mirror" in o.name.lower()]; log("van, lorry")
else:
    # Chapter I's player (chapter1/s10_play_v1.blend), without its cassette; the lid is open, the 2 spindles stand in the empty well
    src = os.path.join(VEER, "chapter1", "s10_play_v1.blend")
    with bpy.data.libraries.load(src) as (a, b): b.objects = [n for n in a.objects if n == "Recorder" or n.startswith(("cut_well", "Knob", "Lid_", "Rec_", "Grille", "Key_"))]
    for o in b.objects: C.col().objects.link(o); o.animation_data_clear()
    rec = bpy.data.objects["Recorder"]; kids = [o for o in b.objects if o is not rec and o.parent is rec]; hin = bpy.data.objects.new("ACV_player_lid", None); C.col().objects.link(hin); hin.parent = rec; hin.location = (0, .043, .003)
    for o in kids:
        if o.name.startswith("Lid_") and "hinge" not in o.name: o.parent = hin; o.matrix_parent_inverse = Matrix.Identity(4); o.location = o.location - Vector(hin.location)
        elif o.name.startswith("cut_"): o.hide_render = True; o.hide_viewport = False; o.display_type = "WIRE"
    hin.rotation_euler.x = math.radians(-108); spin = FB.flat("ACV_player_spindle", FB.srgb("#9a9f9d"), rough=.4, coat=(0, .3))
    SPIN = []
    for s_ in (-1, 1):
        hb = bpy.data.objects.new("ACV_player_hub", None); C.col().objects.link(hb); hb.parent = rec; hb.location = (s_ * .021, .002, -.006); SPIN.append(hb); q = C.cyl("ACV_player_spindle", (s_ * .021, .002, -.0105), (s_ * .021, .002, -.0015), .0042, spin, seg=20); q.parent = hb; q.location = q.location - hb.location
        for k in range(3): q = C.box("ACV_player_tooth", (s_ * .021 + .0040 * math.cos(k * 2.094), .002 + .0040 * math.sin(k * 2.094), -.005), (.0022, .0022, .007), spin, .0004); q.parent = hb; q.location = q.location - hb.location
    for m_ in {sl.material for o in b.objects for sl in o.material_slots if sl.material}: m_.name = "ACV_player_" + m_.name.replace("ACV_", "")
    for o in b.objects: o.name = "ACV_player_" + o.name
    PX, PY = E("PX", "2.84"), E("PY", "4.35"); rec.location = (PX, PY, .0535); rec.rotation_euler = (math.radians(1.2), math.radians(-1.0), math.radians(17)); rec.scale = (1, 1, 1); log("player")
dash = photo_grey("ACV_road_dash", "asphalt_02", "#6c6c66", "#c9c8c2", (.6, .9), .9); rd = random.Random(7)
for k in range(44): y_ = -25 + 7.5 * k; C.plane(f"ACV_dash_{k}", -.06, .06, y_, y_ + 3 - rd.uniform(0, .5), .003, dash, 1, 1)
pole = photo_grey("ACV_pole_grey", "concrete_wall_006", "#4a4d49", "#7a7d77", (.8, .95), .5); tube_m = emit("ACV_tube_light", "#8affe8", 5.0)
for y_, lit in ((38, False), (134, NIGHT)):      # left of the road seen from here = the cold open's side of the poles; every pole 40 m, the rest hidden by the trees and the mist
    px = -4.4; C.box("ACV_pole", (px, y_, 4.2), (.20, .20, 8.6), pole, .02); C.box("ACV_pole_arm", (px, y_, 8.1), (1.5, .10, .10), pole, .01); C.box("ACV_lamp_bracket", (px + .85, y_, 7.38), (1.7, .07, .07), pole, .01); C.box("ACV_lamp_fitting", (px + 1.7, y_, 7.26), (1.22, .13, .07), pole, .01)
    if lit:
        C.box("ACV_tube_light", (px + 1.7, y_, 7.20), (1.16, .06, .06), tube_m, .015); ld = bpy.data.lights.new("ACV_tube", "AREA"); ld.shape = "RECTANGLE"; ld.size = 1.16; ld.size_y = .06; ld.energy = 420; ld.color = (.42, 1.0, .90); lo = bpy.data.objects.new("ACV_tube", ld); C.col().objects.link(lo); lo.location = (px + 1.7, y_, 7.17)
if not NIGHT:      # v2: a worn white line along the tar's edge, up to the horizon: it reads as a road
    y_ = -20.0
    while y_ < 320: l_ = rd.uniform(1.2, 5.5); w_ = rd.uniform(.042, .052); C.plane("ACV_dash_edge", RW - .34 - w_, RW - .34 + w_, y_, y_ + l_, .003, dash, 1, 1); y_ += l_ + rd.choice((.03, .06, .10, .35))
# ---------------------------------------------------------------- few big trees in 2 rows, white bands on the near ones
TP = C.tree_protos(); LF = T.tidy(TP)
near = [(-6.8, 24, 0, 10.5), (7.6, 36, 2, 11.5), (-6.6, 55, 1, 12), (7.0, 88, 0, 12), (-6.6, 100, 2, 12.5), (6.6, 128, 1, 13), (-7.2, 150, 0, 13), (7.0, 172, 2, 13)]
side = [(-22, 58, 4, 11), (25, 66, 1, 12), (-36, 82, 2, 12), (40, 92, 0, 13), (-52, 112, 1, 13), (58, 122, 2, 13)]
T.FADE = not NIGHT      # v2 (PC, 27 Dec): by day no line where the foot meets the trunk
T.plant("ACV_road_trees", LF, near + side, gz, .25, .03, seed=8)
white = photo_grey("ACV_band_white", "white_plaster_02", "#d2d4cd", "#f2f3ee", (.8, .96), .4, nstr=.5)
for m_ in {o.data.materials[0] for o in bpy.data.objects if NIGHT and o.name.startswith(("ACV_road_trees", "ACV_foot_ACV_road_trees"))}:      # the white bands are paint on the bark, 0.75 to 1.35 m above the ground
    N, L_ = m_.node_tree.nodes, m_.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); bc = B.inputs["Base Color"]; ge = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); L_.new(ge.outputs["Position"], sp.inputs[0]); ra = N.new("ShaderNodeValToRGB"); mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0; mr.inputs["From Max"].default_value = 2; L_.new(sp.outputs["Z"], mr.inputs["Value"]); L_.new(mr.outputs[0], ra.inputs[0])
    e = ra.color_ramp; e.elements[0].position = .30; e.elements[0].color = (0, 0, 0, 1); e.elements[1].position = .315; e.elements[1].color = (.8, .8, .8, 1); k = e.elements.new(.60); k.color = (.8, .8, .8, 1); k = e.elements.new(.615); k.color = (0, 0, 0, 1)
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L_.new(ra.outputs[0], mx.inputs[0]); mx.inputs[7].default_value = (.62, .64, .60, 1)
    if bc.links: L_.new(bc.links[0].from_socket, mx.inputs[6])
    else: mx.inputs[6].default_value = bc.default_value
    L_.new(mx.outputs[2], bc)
T.plant("ACV_road_bushes", LF, [(-4.6, 22, 5, 1.3), (5.0, 33, 5, 1.6), (-5.2, 45, 5, 1.5), (4.9, 62, 5, 1.7), (12, 40, 5, 1.8), (-13, 50, 5, 1.9)], gz, .10, .04, .5, seed=9, feet=False)
# ---------------------------------------------------------------- night: the sky a little lighter than the trees, mist from the ground
CAM, CAM1, LOOK, LOOK1, LENS = ((.95, -17.5, 2.35), (.95, -17.5, 2.35), (.15, 60, 2.6), (.15, 60, 2.6), 40) if NIGHT else ((1.9, .6, 1.15), (2.55, 3.1, .50), (3.45, 12, -.60), (4.15, 12, -1.22), 40)
if NIGHT:
    C.light("night", key_energy=.62, key_rot=(50, 0, 160), world_strength=.135, haze=((0, 60, 4.5), (80, 170, 11), .0042)); P.mist_cards(CAM, LOOK, ((62, .025, .14, 3.0), (100, .040, .28, 8), (130, .062, .50, 13), (190, .092, .95, 30)))
else:
    C.light("dawn", key_energy=E("KEY", "3.2"), key_rot=(62, 0, 168), world_strength=E("WORLD", ".5"), haze=((0, 60, 4.5), (80, 150, 11), .006)); P.mist_cards(CAM, LOOK, ((26, .34, .20, 2.6), (44, .42, .42, 6.0), (74, .52, .62, 11), (120, .66, .97, 28)))
if not NIGHT:
    q = P.area("ACV_player_sky", (PX + .5, PY + 2.2, 1.5), (PX, PY, .05), (1.6, .9), E("RIM", "44")); q.data.color = (.80, .93, .95); q.visible_camera = False; lc = bpy.data.collections.new("ACV_player_only"); [lc.objects.link(o) for o in bpy.data.objects if o.name.startswith("ACV_player_") and o.type == "MESH"]; q.light_linking.receiver_collection = lc      # only the player gets it; the sky's brightest part, mirrored in the player's top
for o in [o for o in bpy.data.objects if o.name.startswith("ACV_mist_")]: o.location.z = .60 if NIGHT else 0
for m_ in [m for m in bpy.data.materials if m.name.startswith("ACV_mist_")]:      # fades in above the ground: no steps
    N, L_ = m_.node_tree.nodes, m_.node_tree.links; mx = next(q for q in N if q.type == "MIX_SHADER"); src_ = mx.inputs[0].links[0].from_socket; ge = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); L_.new(ge.outputs["Position"], sp.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHERSTEP"; mr.inputs[1].default_value = -.1; mr.inputs[2].default_value = 1.6; L_.new(sp.outputs[2], mr.inputs[0])
    mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; L_.new(src_, mu.inputs[0]); L_.new(mr.outputs[0], mu.inputs[1]); L_.new(mu.outputs[0], mx.inputs[0])
log("recolour", RC.recolour(subjects=["ACV_ambulance", "ACV_player"], warm=["ACV_ambulance"], warm_emit=["ACV_ambulance"], subject_sat=.2, keep=["ACV_tube", "ACV_beam_haze", "ACV_mist", "ACV_key", "ACV_sky"])); P.grey_leaves()
sys.path.insert(0, os.path.join(VEER, "chapter7")); import ch07_cam as MV
if NIGHT: MV.path(FRAMES, [(0, (-.32, -9.0, .085), (.55, 40, 1.25), (0, -6.9, .01), 0, 38), (.30, (-.30, -9.3, .16), (.60, 45, 1.7), (.1, 6, .0), 0, 38), (1, (.35, -11.0, 2.05), (.55, 60, 2.7), (1.15, VY, 1.0), 0, 40)], fstop=5.6, a=.16, clip=.02, hold=60)
else:
    for f in range(1, FRAMES + 1, 2):      # the motor runs without a tape, then runs down: 1 turn in 1.5 s, still from about frame 200
        u = min(1, f / 200); an = 2 * math.pi * (200 / 36) * (u - u ** 4 / 4)
        for k, h_ in enumerate(SPIN): h_.rotation_euler.z = -an + k * .7; h_.keyframe_insert("rotation_euler", frame=f)
    MV.path(FRAMES, [(0, (PX + .012, PY - .055, .235), (PX + .004, PY + .004, .05), (PX, PY, .05), 0, 45), (.30, (PX - .01, PY - .12, .28), (PX, PY + .02, .05), (PX, PY, .05), 0, 42), (.70, (PX - .20, PY - .62, .29), (PX - .02, PY + .22, .085), (PX, PY, .07), 0, 36), (1, (PX - .28, PY - .96, .27), (PX - .06, PY + .80, .115), (PX, PY, .07), 0, 35)], fstop=3.2, a=.24, clip=.01, hold=96, even=E("EVEN", "1"))
if False:      # the van and its lights are not there before frame 230; the lights grow out of the mist over 100 frames
    vs = [o for o in bpy.data.objects if o.name.startswith("ACV_ambulance")] + list(van.children_recursive); SS = lambda t: min(1, max(0, t)) ** 2 * (3 - 2 * min(1, max(0, t)))
    for o in set(vs):
        for f, h in ((1, True), (229, True), (230, False)): o.hide_render = h; o.keyframe_insert("hide_render", frame=f)
        if o.type == "LIGHT":
            e = o.data.energy
            for f in range(226, 341, 6): o.data.energy = e * SS((f - 230) / 100); o.data.keyframe_insert("energy", frame=f)
    ems = {n for o in vs if o.type == "MESH" for sl in o.material_slots if sl.material and sl.material.node_tree for n in sl.material.node_tree.nodes if n.type == "EMISSION"}; log("lens emitters", len(ems))
    for n in ems:
        e = n.inputs[1].default_value
        for f in range(226, 341, 6): n.inputs[1].default_value = e * SS((f - 230) / 100); n.inputs[1].keyframe_insert("default_value", frame=f)
if NIGHT:      # v2 (PC, 27 Dec): the lights go out in the last frame, on "Then the men in the van fired"
    vs = set([o for o in bpy.data.objects if o.name.startswith(("ACV_ambulance", "ACV_beam", "ACV_tube"))] + list(van.children_recursive)); pr = []
    for o in vs:
        if o.type == "LIGHT": pr.append((o.data, "energy"))
        elif o.type == "MESH": pr += [(n.inputs[1], "default_value") for sl in o.material_slots if sl.material and sl.material.node_tree for n in sl.material.node_tree.nodes if n.type == "EMISSION"]
    for d, a in {(id(d), a): (d, a) for d, a in pr}.values():
        v0 = getattr(d, a); [(setattr(d, a, v), d.keyframe_insert(a, frame=f)) for f, v in ((1, v0), (FRAMES - 1, v0), (FRAMES, 0.0))]
    log("lamps that go out", len(pr), [o.name for o in bpy.data.objects if o.name.startswith("ACV_beam")][:4])
bpy.context.scene.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "start,end", E("EXP", ".9" if NIGHT else ".38"), log)
