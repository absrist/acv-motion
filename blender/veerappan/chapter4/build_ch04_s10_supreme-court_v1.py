"""CH04 S10, the Supreme Court in Delhi, 1 September 2000, early, seen over the lawn (Mac, 26 Dec 2026). A simplified low-poly building after free photos of the real one: few big shapes, the round tower with the white dome (27.6 m), the pillared verandah, the 2 arms.
Empty. 1 lit doorway under the dome, 3 round lamps (off), a clipped hedge, mist. Not in the picture: a flag, an emblem, a statue, the gate, the new block, people.
  blender -b --factory-startup -y --python build_ch04_s10_supreme-court_v1.py -- <out.blend> <still.png> <samples> <frames>     very slow push, 480 frames"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); os.environ.setdefault("FB1_FRAMES", "480"); sys.path.insert(0, os.path.join(VEER, "chapter3"))
import ch03_common as Q, ch03_yard as Y, ch03_trees as T
from ch03_common import *
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[court]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d)); random.seed(1); C.reset(); M = P.materials(); T.FADE = True
SS = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
white = photo_grey("ACV_sc_plaster", "white_plaster_02", "#a9aca4", "#dcddd4", (.8, .96), .22); stone = photo_grey("ACV_sc_stone", "concrete_wall_008", "#4a3f39", "#7d6d63", (.8, .95), .30, nstr=.7); steps = photo_grey("ACV_sc_steps", "concrete_floor_worn_001", "#777a73", "#b6b8ae", (.55, .8), .3)
domem = photo_grey("ACV_sc_dome", "white_plaster_02", "#b9bcb4", "#e4e5dc", (.55, .8), .16); Q.rain(white, .22, .30, .06); dark = solid("ACV_dark_opening", "#141a1a", .6); glass = solid("ACV_sc_window", "#1d2626", .25); wood = Y.grain_wood("ACV_sc_door", "#1d1f1d", "#3f413c", "z")
# ---------------------------------------------------------------- the lawn: 1 calm ground, mown in soft broad stripes, a pale path to the steps
def H(X, Y_): return .05 * Q.fbm(X, Y_, 14, 3, 3) * SS((np.abs(X) - 3.4) / 1.5) * SS((-Y_ - 13) / 4)
lawn = photo_grey("ACV_lawn", "gravelly_sand", "#55655a", "#8b9b8a", (.9, 1), .42, nstr=.35); g, FLD = C.terrain("ACV_lawn", -150, 150, -130, 120, (500, 420), H, lawn); gz = lambda x, y: float(C.ground_z(FLD, np.array([x]), np.array([y]))[0])
N, L = lawn.node_tree.nodes, lawn.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); src = B.inputs["Base Color"].links[0].from_socket; gn = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(gn.outputs["Position"], sp.inputs[0]); sn = N.new("ShaderNodeMath"); sn.operation = "SINE"; ml = N.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = 6.2832 / 5.2; L.new(sp.outputs[0], ml.inputs[0]); L.new(ml.outputs[0], sn.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs[1].default_value = -.5; mr.inputs[2].default_value = .5; mr.inputs[3].default_value = .84; mr.inputs[4].default_value = 1.12; L.new(sn.outputs[0], mr.inputs[0]); cc = N.new("ShaderNodeCombineColor"); [L.new(mr.outputs[0], cc.inputs[i]) for i in range(3)]; mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; L.new(src, mx.inputs[6]); L.new(cc.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], B.inputs["Base Color"])
path = photo_grey("ACV_sc_path", "gravelly_sand", "#7a7a71", "#b0afa4", (.85, .97), .3, nstr=.5); C.box("ACV_path", (0, -52, .035), (3.4, 72, .05), path, .02); C.box("ACV_forecourt", (0, -14.4, .03), (62, 6.6, .08), path, .02)
for s in (-1, 1): C.box("ACV_kerb", (s * 1.78, -55.6, .03), (.16, 72, .10), steps, .02); C.box("ACV_kerb2", (s * 17.0, -17.8, .06), (28, .24, .16), stone, .02)
# ---------------------------------------------------------------- the building, after free photos of the real one (Wikimedia Commons, 26 Dec): a sandstone podium with wide steps, a long verandah of round pillars, 2 arms that open towards us, a round tower with 2 wide dark eaves and a white dome, 27.6 m
ZP = 4.2; bx = lambda n, L_, m_, r=.03: Y.boxes(n, L_, m_, r); XC, ZT = 33.0, 10.9
bx("ACV_sc_podium", [((s * (XC + 11) / 2, 4, ZP / 2), (XC - 11, 17, ZP)) for s in (-1, 1)] + [((0, 6.0, ZP / 2), (22.2, 13, ZP))], stone, .05); bx("ACV_sc_podcap", [((s * (XC + 11) / 2, -4.42, ZP + .42), (XC - 11, .36, .9)) for s in (-1, 1)], stone, .03)
n = 24; bx("ACV_sc_steps", [((0, -.6 - .40 * (n - i) / 2, (i + .5) * ZP / n), (17.6, .40 * (n - i) + .04, ZP / n)) for i in range(n)], steps, .02); bx("ACV_sc_nosing", [((0, -.6 - .40 * (n - i) - .015, (i + 1) * ZP / n - .03), (17.6, .05, .055)) for i in range(n)], stone, 0); bx("ACV_sc_cheek", [((s * 9.9, -5.4, (ZP + .7) / 2), (2.2, 10.4, ZP + .7)) for s in (-1, 1)], stone, .05)
DW, DH = 1.7, 4.3; hall = [((s * (DW + XC) / 2, 3.4, (ZP + ZT) / 2), (XC - DW, .8, ZT - ZP)) for s in (-1, 1)] + [((0, 3.4, (ZP + DH + ZT) / 2), (2 * DW, .8, ZT - ZP - DH))]; bx("ACV_sc_front", hall, white, .02); bx("ACV_sc_backwall", [((0, 11.6, (ZP + ZT) / 2), (2 * XC, .8, ZT - ZP))], white)
bx("ACV_sc_win", [((s * x, 2.98, ZP + 2.7), (1.35, .06, 2.3)) for s in (-1, 1) for x in (6.2, 10.4, 14.6, 18.8, 23.0, 27.2)], glass, 0)
bx("ACV_sc_eave", [((0, 3.6, ZT + .16), (2 * XC + 1.2, 18.4, .32))], white, .04); bx("ACV_sc_eavedark", [((0, 3.9, ZT + .56), (2 * XC + .5, 17.2, .48))], stone, .03); bx("ACV_sc_parapet", [((0, 4.2, ZT + 1.02), (2 * XC, 16.2, .46))], white, .03); bx("ACV_sc_beam", [((0, -3.0, ZT - .22), (2 * XC, 1.0, .5))], white, .03)
cols = [2.6 + 4.2 * i for i in range(8)]
for x in [s * q for q in cols for s in (-1, 1)]: K.lathe("ACV_sc_column", [(0, 0), (.74, 0), (.74, .28), (.60, .40), (.58, .6), (.53, 5.2), (.50, 5.7), (.66, 5.95), (.70, 6.2), (.70, 6.46)], white, seg=32).location = (x, -3.0, ZP)
bx("ACV_sc_doorframe", [((s * (DW + .2), 2.95, ZP + DH / 2), (.40, .26, DH)) for s in (-1, 1)] + [((0, 2.95, ZP + DH + .2), (2 * DW + 1.0, .32, .42))], stone, .03)
for s in (-1, 1): e = bpy.data.objects.new("ACV_leaf", None); C.col().objects.link(e); e.location = (s * DW, 3.7, ZP + .02); e.rotation_euler.z = -s * math.radians(74); q = C.box("ACV_sc_leafdoor", (-s * DW / 2, 0, DH / 2), (DW - .04, .10, DH - .1), wood, .01); q.parent = e
bx("ACV_sc_back", [((0, 9.6, ZP + 3), (14, .3, 6.2))], white); bx("ACV_sc_hallside", [((s * 7, 7.4, ZP + 3), (.3, 7.4, 6.2)) for s in (-1, 1)], white); bx("ACV_sc_backdoor", [((0, 9.42, ZP + 1.5), (1.9, .06, 3.0))], wood, .02)
# the 2 arms: from the ends of the verandah towards us and outwards, 3 rows of small windows, a dark lower storey
def arm(s):
    p0, p1 = Vector((s * (XC - .5), 1.0, 0)), Vector((s * 60.0, -62.0, 0)); d = p1 - p0; Lw = d.length; yaw = math.atan2(d.y, d.x); R = Matrix.Translation((p0 + p1) / 2) @ Matrix.Rotation(yaw, 4, "Z"); f = -s * 1.0; dep = 13.0      # f: the local side that looks at the lawn
    def put(n_, L_, m_, r=.03):
        k = set(bpy.data.objects); Y.boxes(n_, L_, m_, r)
        for o in set(bpy.data.objects) - k: o.matrix_world = R @ o.matrix_world
    o_ = lambda y: -f * y if False else f * y
    put("ACV_sc_armwall", [((0, -f * dep / 2, 7.55), (Lw, dep, 6.7))], white, .04); put("ACV_sc_armlow", [((0, -f * dep / 2, 2.1), (Lw + .3, dep + .5, 4.2))], stone, .04); put("ACV_sc_armcap", [((0, -f * dep / 2, 4.28), (Lw + .5, dep + .8, .20))], white, .02)
    put("ACV_sc_eave", [((0, -f * dep / 2, 11.05), (Lw + 1.6, dep + 2.4, .30))], white, .04); put("ACV_sc_eavedark", [((0, -f * dep / 2, 11.42), (Lw + .9, dep + 1.5, .44))], stone, .03); put("ACV_sc_parapet", [((0, -f * dep / 2, 11.85), (Lw + .4, dep + .9, .42))], white, .03)
    m = int(Lw / 3.6); xs = [-Lw / 2 + 1.9 + (Lw - 3.8) * i / m for i in range(m + 1)]
    put("ACV_sc_win", [((x, f * .03, z), (1.05, .10, h)) for x in xs for z, h in ((9.25, 1.30), (6.15, 1.45))] + [((x, f * .28, 2.05), (1.15, .10, 1.7)) for x in xs], glass, 0); put("ACV_sc_winframe", [((x, f * .06, z + q * (h / 2 + .09)), (1.40, .18, .16)) for x in xs for z, h in ((9.25, 1.30), (6.15, 1.45)) for q in (-1, 1)], white, .02)
for s in (-1, 1): arm(s)
# the round tower over the middle
CY = 5.6; z0 = ZT + 1.2; lt = lambda nm, prof, m_, seg=96: setattr(K.lathe(nm, prof, m_, seg=seg), "location", (0, CY, 0))
bx("ACV_sc_towerbase", [((0, CY, z0 + .75), (15.4, 13.6, 1.9))], stone, .05); bx("ACV_sc_towercap", [((0, CY, z0 + 1.78), (15.8, 14.0, .18))], stone, .03)
lt("ACV_sc_drum", [(6.0, z0 + 1.6), (6.0, 17.6)], white); lt("ACV_sc_ring", [(6.0, 17.5), (6.42, 17.55), (6.42, 18.95), (6.55, 19.0), (6.55, 19.2), (5.7, 19.2)], stone); lt("ACV_sc_winring", [(5.45, 19.1), (5.45, 21.0)], glass)
for i in range(20): a = math.radians(18 * i + 9); o = C.box("ACV_sc_pier", (5.62 * math.sin(a), CY - 5.62 * math.cos(a), 20.05), (.62, .5, 1.85), white, .02, rot_z=a)
lt("ACV_sc_topeave", [(5.4, 20.92), (7.9, 20.72), (7.95, 20.86), (6.3, 21.35), (6.15, 21.4), (6.15, 21.75), (5.75, 21.8)], stone)
RD = 5.72; lt("ACV_sc_domeshell", [(RD, 21.7)] + [(RD * math.cos(t), 21.75 + 5.25 * math.sin(t)) for t in np.linspace(0, math.pi / 2 - .13, 34)], domem); lt("ACV_sc_finial", [(.95, 26.86), (.98, 27.05), (.70, 27.15), (.62, 27.4), (.80, 27.5), (.45, 27.6), (0, 27.62)], stone, 32)
def kiosk(x, y):
    z = z0 + 1.85; bx("ACV_sc_kioskpost", [((x + a * .95, y + b * .95, z + 1.05), (.34, .34, 2.1)) for a in (-1, 1) for b in (-1, 1)], stone, .02); bx("ACV_sc_kioskbase", [((x, y, z + .18), (2.5, 2.5, .5))], stone, .03); bx("ACV_sc_kioskeave", [((x, y, z + 2.22), (3.5, 3.5, .16)), ((x, y, z + 2.42), (2.5, 2.5, .30))], stone, .03)
    o = K.lathe("ACV_sc_kioskdome", [(1.12, 0)] + [(1.12 * math.cos(t), .98 * math.sin(t)) for t in np.linspace(0, math.pi / 2 - .1, 16)] + [(.10, 1.0), (.09, 1.3), (0, 1.32)], domem, seg=40); o.location = (x, y, z + 2.55)
for x, y in ((-6.6, CY - 5.7), (6.6, CY - 5.7), (-6.6, CY + 5.7), (6.6, CY + 5.7)): kiosk(x, y)
log("building")
# ---------------------------------------------------------------- the garden: a clipped hedge, 3 round lamps, few big trees, the rest is mist
hedge = photo_grey("ACV_hedge", "ms_dry_fallen_leaves", "#2e3b32", "#5d6d5f", (.85, 1), 1.1, nstr=1.0); bpy.context.view_layer.update()
def hedge_run(x0, x1, y, h=1.15, w=1.1):
    n, m = int((x1 - x0) / .16), 13; prof = [(-w / 2, 0), (-w / 2, h * .3), (-w / 2, h * .6), (-w / 2 * .98, h * .85), (-w / 2 * .85, h * .97), (-w / 4, h), (0, h * 1.01)]; prof += [(-a, b) for a, b in reversed(prof[:-1])]; X = np.linspace(x0, x1, n + 1); V = []
    for i, x in enumerate(X):
        for j, (a, b) in enumerate(prof): k = .055 * float(Q.fbm(np.array([x * 1.0 + j * 3.7]), np.array([b * 2 + y]), .45, 3, 5)[0]); V.append((x, y + a * (1 + k * 1.6), max(0, b * (1 + k * .8)) - .02))
    F = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n) for j in range(m - 1)] + [tuple(range(m)), tuple(n * m + j for j in reversed(range(m)))]; K.mesh("ACV_hedge", V, F, hedge)
for s in (-1, 1): hedge_run(*sorted((s * 3.0, s * 34)), -27)
post = solid("ACV_lamp_post", "#262c2b", .45); globe = solid("ACV_lamp_globe", "#d9dcd6", .28)
for x, y in ((-11.6, -60), (6.4, -46), (-9.4, -37)):
    Q.tubes("ACV_lamp_post", [([(x, y, 0), (x, y, .25)], .16, .13, 16), ([(x, y, .2), (x, y, 2.75)], .055, .05, 12), ([(x, y, 2.72), (x, y, 2.86)], .13, .15, 16)], post); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=.31); o = FB.new_obj("ACV_lamp_globe", bm, [globe], smooth=True); o.location = (x, y, 3.13)
TP = C.tree_protos(); LF = T.tidy(TP); T.plant("ACV_yard_trees", LF, [(-21, -30, 0, 8.6), (23, -31.5, 1, 8.2), (-24, 34, 0, 19), (25, 36, 1, 20), (-48, 38, 2, 20), (50, 36, 0, 20), (-78, 30, 1, 20), (80, 32, 2, 20)], gz, .2, .05, seed=5); log("garden")
# ---------------------------------------------------------------- early: the sun is not over the trees yet, a big teal-grey sky, mist on the lawn; the doorway is the only warm light
LOW = (.40, .475, .465); SK = E("SKY", ".80"); Q.sky((.075, .14, .15), LOW, SK, .55); Q.sun(E("SUN", "2.1"), 13, 118, 7, (.98, .93, .84))
K.lamp("ACV_door_light", "POINT", (0, 7.0, ZP + 4.4), E("DOOR", "2300"), SODIUM, shadow_soft_size=.5); K.lamp("ACV_door_spill", "SPOT", (0, 6.4, ZP + 3.7), E("SPILL", "9000"), SODIUM, target=(0, -6, 1.6), spot_size=math.radians(62), spot_blend=.8, shadow_soft_size=.6)
log("recolour", RC.recolour(subjects=[], warm=["ACV_door_light", "ACV_door_spill"], sat=.14, support_dim=.95, keep=["ACV_sun", "ACV_lawn", "ACV_hedge"])); P.grey_leaves(.3, .95); Q.green(.5)
for m in bpy.data.materials:
    for q in (m.node_tree.nodes if m.node_tree else []):
        if q.type == "BSDF_PRINCIPLED" and not m.name.startswith(("ACV_sc_dome", "ACV_lamp_globe", "ACV_sc_window")): q.inputs["Coat Weight"].default_value = 0
Q.air([m for m in bpy.data.materials], E("A0", "50"), E("A1", "230"), .93, LOW, SK)
P.mist_cards((-3, -104, 0), (0, 0, 0), ((74, .50, .30, 5.0), (128, .60, .85, 34.0)), (.62, .74, .72))
for m in [m for m in bpy.data.materials if m.name.startswith("ACV_mist_")]:      # no hard line where a sheet meets the lawn: it fades in over the first metres above the ground (the PC's soft_mist_v1 idea; the lawn is flat, so height is enough)
    N, L = m.node_tree.nodes, m.node_tree.links; mx = next(q for q in N if q.type == "MIX_SHADER"); src = mx.inputs[0].links[0].from_socket; ge = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(ge.outputs["Position"], sp.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHERSTEP"; mr.inputs[1].default_value = -.1; mr.inputs[2].default_value = 2.6; L.new(sp.outputs[2], mr.inputs[0]); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; L.new(src, mu.inputs[0]); L.new(mr.outputs[0], mu.inputs[1]); L.new(mu.outputs[0], mx.inputs[0])
C.camera_move("camA", (-6.2, -96, 2.7), (-4.6, -86, 2.7), (.2, 0, 9.2), (.1, 0, 9.4), E("LENS", "33"), frames=FRAMES); sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; sc.frame_set(1); sc.camera.data.dof.use_dof = False; Q.finish(OUTB, STILL, SMP, FR or "start,end", E("EXP", "0"), log)
