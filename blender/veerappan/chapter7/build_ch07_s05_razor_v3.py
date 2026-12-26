"""CH07 S05, the beard: a steel bowl of water on a wooden sill, a shaving brush, an old safety razor, a folded towel, a window with a cool Bengaluru morning, 1 warm lamp (Mac, 26 Dec 2026).
The camera starts on the window's reflection in the bowl, the right way up; a slow roll turns the world round and we see that it was only a bowl. No mirror, no face, no open blade. 384 frames.
  FB1_RES=1920x1080 blender -b --factory-startup -y --python build_ch07_s05_razor_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); os.environ.setdefault("FB1_FRAMES", "384"); sys.path[:0] = [HERE, os.path.join(VEER, "chapter3")]
import ch03_common as Q, ch03_yard as Y
from ch03_common import *
import ch07_cam as MV
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[razor]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d)); rn = random.Random(5); random.seed(5); C.reset(); M = P.materials(); SS = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
# ---------------------------------------------------------------- the room: a wooden table against a plastered wall with a window
wood = photo_grey("ACV_sill_wood", "dark_wooden_planks", "#2b251f", "#74685a", (.36, .62), E("WSC", "1.5"), nstr=.5, rot=(0, 0, math.radians(90))); wall = photo_grey("ACV_wash_wall", "painted_plaster_wall", "#5d6663", "#8d9792", (.85, .97), .8, nstr=.5); fr = grain(solid("ACV_window_frame", "#5d6d66", .55), 60, .22, .0006)
YW = .78; WX, WZ, WW, WH = -.02, .77, .90, 1.02
for i in range(3): C.box(f"ACV_sill_plank{i}", (0, -.35 + i * .432, -.018), (3.4, .428, .036), wood, .0025)
Y.wall("ACV_wash_wall", -3, 3, YW + .10, -1, 3.2, .20, [(WX - WW / 2, WX + WW / 2, WZ - WH / 2, WZ + WH / 2)], wall)
for c, s in (((WX - WW / 2 + .022, YW + .05, WZ), (.044, .10, WH)), ((WX + WW / 2 - .022, YW + .05, WZ), (.044, .10, WH)), ((WX, YW + .05, WZ + WH / 2 - .022), (WW, .10, .044)), ((WX, YW + .05, WZ - WH / 2 + .022), (WW, .10, .044)), ((WX, YW + .06, WZ), (.034, .05, WH)), ((WX, YW + .06, WZ + .18), (WW, .05, .030)), ((WX, YW - .02, WZ - WH / 2 - .012), (WW + .14, .16, .026))): C.box("ACV_window_frame", c, s, fr, .003)
iron = solid("ACV_window_iron", "#20272a", .55, metal=.3)
for i in range(1, 8): x = WX - WW / 2 + i * WW / 8; C.cyl(f"ACV_window_bar{i}", (x, YW + .13, WZ - WH / 2), (x, YW + .13, WZ + WH / 2), .0065, iron, 12) if i != 4 else None
# outside: 2 flat roofs, a water tank, a big tree, all pale in the morning mist
out_ = [solid("ACV_out_house", "#7e8b87", .95), solid("ACV_out_house2", "#94a09b", .95), solid("ACV_out_tank", "#4f5a57", .8)]
for x, y, w, d, h, m in ((-5.2, 15, 7, 6, 4.6, 0), (4.6, 20, 9, 7, 5.6, 1), (-11, 27, 9, 7, 7.4, 1), (12, 30, 9, 7, 6.6, 0)): C.box("ACV_out_house", (x, y, h / 2 - 3.2), (w, d, h), out_[m], .05); C.box("ACV_out_parapet", (x, y - d / 2 + .1, h - 3.0), (w, .2, .5), out_[m], .02); C.box("ACV_out_eave", (x, y, h - 3.32), (w + .9, d + .9, .16), out_[m], .02)
C.cyl("ACV_out_tank", (3.6, 19, 2.4), (3.6, 19, 3.9), .75, out_[2], 26); C.cyl("ACV_out_tank_top", (3.6, 19, 3.9), (3.6, 19, 4.1), .75, out_[2], 26, r2=.3)
TP = C.tree_protos(); Q.put("ACV_wood_out", TP, [(-1.6, 24, -3.2, 0, 11), (-3.4, 32, -3.2, 1, 12), (8.6, 38, -3.2, 2, 13), (5.2, 14.5, -3.4, 0, 15.5), (-6.4, 17, -3.4, 2, 15.5)], 4)
# ---------------------------------------------------------------- the bowl: hammered steel, water to 2 cm under the rim
steel = FB.flat("ACV_bowl_steel", FB.srgb("#c0c6c5"), rough=.20, metal=1.0, coat=(0, .3)); grain(steel, 500, .05, .0001); R0 = .150; HB = .074; WL = .054
pr = Q.spline([(.0, .0040), (.060, .0042), (.098, .012), (.126, .032), (.142, .054), (.150, .074)], 40); po = Q.spline([(.1515, .0748), (.1535, .0740), (.1435, .052), (.1275, .030), (.0990, .0095), (.062, .0012), (0, .0012)], 40)
bowl = P.lathe("ACV_bowl", [(0.0001, .0040)] + [(r, z) for r, z in pr[1:]] + [(.1540, .0762), (.1562, .0755), (.1566, .0735), (.1545, .0720)] + [(r, z) for r, z in po[2:]], steel, (0, 0, 0), 160)
rw = float(np.interp(WL, [z for r, z in pr], [r for r, z in pr])) + .0006; water = bpy.data.materials.new("ACV_bowl_water"); water.use_nodes = True; N, L = water.node_tree.nodes, water.node_tree.links; B = N["Principled BSDF"]; B.inputs["Base Color"].default_value = (.010, .017, .018, 1); B.inputs["Roughness"].default_value = .012; B.inputs["IOR"].default_value = E("IOR", "3.4"); B.inputs["Specular IOR Level"].default_value = 1.0
g = N.new("ShaderNodeNewGeometry"); ring = N.new("ShaderNodeVectorMath"); ring.operation = "LENGTH"; sb = N.new("ShaderNodeVectorMath"); sb.operation = "SUBTRACT"; sb.inputs[1].default_value = (.055, .035, WL); L.new(g.outputs["Position"], sb.inputs[0]); L.new(sb.outputs[0], ring.inputs[0])
def math_(op, a, b=None):
    n = N.new("ShaderNodeMath"); n.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        (L.new(v, n.inputs[i]) if hasattr(v, "links") else setattr(n.inputs[i], "default_value", v))
    return n.outputs[0]
val = N.new("ShaderNodeValue"); val.label = "time"      # 1 drop falls at t = 0: a ring runs out and dies
DROP = int(E("DROP", "118")); val.outputs[0].default_value = -10; tm = val.outputs[0]
for f, v in ((1, (1 - DROP) / 24), (FRAMES, (FRAMES - DROP) / 24)): tm.default_value = v; tm.keyframe_insert("default_value", frame=f)
for fc in water.node_tree.animation_data.action.layers[0].strips[0].channelbags[0].fcurves: [setattr(k, "interpolation", "LINEAR") for k in fc.keyframe_points]
d_ = ring.outputs["Value"]; ph = math_("SUBTRACT", d_, math_("MULTIPLY", tm, .085)); wave = math_("MULTIPLY", math_("SINE", math_("MULTIPLY", ph, 420)), math_("EXPONENT", math_("MULTIPLY", math_("POWER", math_("ABSOLUTE", math_("DIVIDE", ph, .030)), 2), -1))); live = math_("MULTIPLY", math_("GREATER_THAN", tm, 0), math_("EXPONENT", math_("MULTIPLY", tm, -.85))); hgt = math_("MULTIPLY", wave, live); nz = N.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = 9; nz.inputs["Detail"].default_value = 1; L.new(g.outputs["Position"], nz.inputs["Vector"]); L.new(math_("MULTIPLY", tm, .35), nz.inputs["W"]); hgt = math_("ADD", hgt, math_("MULTIPLY", nz.outputs[0], .35)); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1; bp.inputs["Distance"].default_value = E("RIP", ".00022"); L.new(hgt, bp.inputs["Height"]); L.new(bp.outputs[0], B.inputs["Normal"])
bm = bmesh.new(); bm.faces.new([bm.verts.new(((rw - .003) * math.cos(a), (rw - .003) * math.sin(a), WL)) for a in np.linspace(0, 2 * math.pi, 161)[:-1]]); FB.new_obj("ACV_bowl_water", bm, [water])      # dead flat: smooth shading over a rim bent the window's bars
bm = bmesh.new(); G_ = [[bm.verts.new((r_ * math.cos(a), r_ * math.sin(a), z_)) for a in np.linspace(0, 2 * math.pi, 161)[:-1]] for r_, z_ in ((rw - .0031, WL), (rw - .0018, WL + .0002), (rw - .0007, WL + .0007), (rw, WL + .0015))]
for p_, q_ in zip(G_, G_[1:]): [bm.faces.new((p_[i], p_[(i + 1) % 160], q_[(i + 1) % 160], q_[i])) for i in range(160)]
FB.new_obj("ACV_bowl_water_edge", bm, [water], smooth=True); log("bowl")
# ---------------------------------------------------------------- brush, razor, towel
ivory = solid("ACV_brush_handle", "#8e8a7c", .28); grain(ivory, 90, .10, .0001); hair = solid("ACV_brush_hair", "#c9c4b4", .85); tip = solid("ACV_brush_hair_dark", "#54524a", .85); BX, BY = E("BX", ".235"), E("BY", ".055")
P.lathe("ACV_brush", [(.0001, 0), (.0150, 0), (.0165, .002), (.0165, .006), (.0125, .012), (.0100, .020), (.0110, .030), (.0142, .038), (.0150, .044), (.0140, .049), (.0118, .052), (.0001, .052)], ivory, (BX, BY, .0003), 64); runs = []; runs2 = []
for i in range(1500):
    a, q = rn.uniform(0, 6.283), math.sqrt(rn.random()); r0, r1 = .0104 * q, .0205 * q; h = .054 * (1 - .22 * q ** 2.4) * rn.uniform(.95, 1.02); pts = [(BX + math.cos(a) * (r0 + (r1 - r0) * t ** .8), BY + math.sin(a) * (r0 + (r1 - r0) * t ** .8), .0505 + h * t) for t in (0, .3, .6, .82, 1)]; runs.append((pts[:4], .00035, .0003, 4)); runs2.append((pts[3:], .0003, .00016, 4))
Q.tubes("ACV_brush_hair", runs, hair); Q.tubes("ACV_brush_tip", runs2, tip)
rs_ = FB.flat("ACV_razor_steel", FB.srgb("#b6bdbc"), rough=.24, metal=1.0, coat=(0, .3)); hd = [P.lathe("ACV_razor_handle", [(.0001, 0), (.0048, 0), (.0056, .0015)] + [(.0056 - .0006 * (k % 2), .004 + k * .0026) for k in range(24)] + [(.0042, .068), (.0036, .074), (.0036, .084), (.0052, .086), (.0001, .087)], rs_, (0, 0, 0), 40)]      # an old safety razor: the blade is closed in under its cap
cap = K.mesh("ACV_razor_cap", [], [], rs_); bpy.data.objects.remove(cap); U = np.linspace(-1, 1, 15); V_, F_ = [], []
for x in (-.0215, -.0205, .0205, .0215):
    for u in U: V_.append((x, .0125 * u * (1 if abs(x) < .021 else .9), .0905 + .0030 * (1 - u * u) - (0 if abs(x) < .021 else .0008)))
n = len(U); F_ = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(3) for i in range(n - 1)]; cp = K.mesh("ACV_razor_cap", V_, F_, rs_); so = cp.modifiers.new("t", "SOLIDIFY"); so.thickness = .0014; so.offset = -1; hd.append(cp); hd.append(C.box("ACV_razor_guard", (0, 0, .0868), (.043, .0215, .0016), rs_, .0005))
for s in (-1, 1): hd += [C.box("ACV_razor_tooth", (-.0195 + i * .0030, s * .0115, .0866), (.0015, .0026, .0012), rs_, .0003) for i in range(14)]
rz = K.group("ACV_razor_all", hd, (E("RX", "-.205"), E("RY", "-.075"), .0062), (90, 0, E("RZ", "-152")))
bpy.context.view_layer.update(); lo = min((o.matrix_world @ v.co).z for o in hd for v in o.data.vertices); rz.location.z += .0004 - lo
tw = solid("ACV_towel", "#a7aea8", .95); grain(tw, 420, .55, .0007)
for i, (dx, dy) in enumerate(((0, 0), (.003, .002), (-.002, .004))): bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=60, y_segments=44, size=.5); [setattr(v, "co", Vector((v.co.x * .21 + dx, v.co.y * .135 + dy, .0065 + i * .0125 + .0022 * math.sin(v.co.x * 9 + i) + .0016 * math.sin(v.co.y * 13 + 2 * i) - .0035 * (abs(v.co.x * 2) ** 12 + abs(v.co.y * 2) ** 12)))) for v in bm.verts]; o = FB.new_obj(f"ACV_towel_{i}", bm, [tw], smooth=True); s = o.modifiers.new("t", "SOLIDIFY"); s.thickness = .0105; s.offset = 0; b = o.modifiers.new("b", "BEVEL"); b.width = .0045; b.segments = 4; o.location = (E("TX", "-.32"), E("TY", ".235"), 0); o.rotation_euler.z = math.radians(9)
log("things")
# ---------------------------------------------------------------- 1 warm lamp from the right, out of the picture; the morning through the window
LP = Vector((E("LX", ".62"), E("LY", ".06"), E("LZ", ".46"))); lm = P.area("ACV_lamp_warm", tuple(LP), (.05, 0, .03), (.10, .10), E("LAMP", "9"), (1.0, .62, .30)); lm.visible_glossy = True
RC.recolour(subjects=["ACV_bowl", "ACV_brush", "ACV_razor"], warm=["ACV_brush"], warm_emit=[], subject_sat=.4, sat=.14, keep=["ACV_sun", "ACV_bowl_water"]); P.grey_leaves(); lm.data.color = (1.0, .56, .24)
for m in bpy.data.materials:
    for q in (m.node_tree.nodes if m.node_tree else []):
        if q.type == "BSDF_PRINCIPLED" and m.name.startswith(("ACV_towel", "ACV_wash", "ACV_out", "ACV_sill", "ACV_brush_hair")): q.inputs["Coat Weight"].default_value = 0
Q.green(.35); Q.sky((.34, .43, .44), (.62, .72, .70), E("SKY", "1.15"), .5); Q.sun(E("SUN", "1.1"), 13, E("AZ", "28"), 6, (.92, .97, .94)); Q.air([m for m in bpy.data.materials if m.name.startswith(("ACV_out", "ACV_leaf", "ACV_bark", "ACV_t"))and not m.name.startswith("ACV_towel")], 8, 42, .86, (.58, .68, .66), E("SKY", "1.15"))
wl = P.area("ACV_window_light", (WX, YW + .02, WZ), (0, -.1, 0), (WW, WH), E("WIN", "7"), (.80, .93, .93)); wl.visible_glossy = False
sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
# start: we look into the water at the window's mirror picture, rolled by 180 so it stands upright; end: over the bowl, brush and razor to the window itself
A0, B0 = (.0, -.150, .200), (.0, .012, WL)
MV.path(FRAMES, [(0, A0, B0, (0, .9, -.75), 180, 42), (.30, (.0, -.165, .205), (.0, .012, WL), (0, .9, -.75), 180, 40), (.62, (.030, -.36, .275), (.008, .02, .045), (0, -.02, .06), 62, 34), (1, (.075, -.66, .300), (-.010, .10, .196), (.0, -.08, .05), 0, 29)], fstop=E("FST", "16"), a=.18, even=E("EVEN", "1")); sc.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "1,200,384", E("EXP", ".1"), log)
