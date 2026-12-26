"""CH04 S13, the photo: inside the camp tent (Chapter II's S08 sheet over a rope), night, a lantern. A folded shawl on a mat, a small wooden frame lies FACE DOWN on it (Mac, 26 Dec 2026).
We never see who is in it. Nobody, no writing. Very slow push, 384 frames.
  blender -b --factory-startup -y --python build_ch04_s13_photo_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); os.environ.setdefault("FB1_FRAMES", "384"); sys.path.insert(0, os.path.join(VEER, "chapter3"))
import ch03_common as Q, ch03_yard as Y
from ch03_common import *
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[photo]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d)); random.seed(13); rn = random.Random(13); C.reset(); M = P.materials()
def Hf(X, Y_): return .012 * Q.fbm(X, Y_, 1.1, 4, 3) + .05 * Q.fbm(X, Y_, 5, 2, 4) * np.clip(np.hypot(X, Y_) - 1.5, 0, 1)
g, FN = C.terrain("ACV_forest_floor", -14, 14, -10, 18, (420, 420), Hf, M["leaves"])
# the mat: woven reed, box weave drawn by 2 crossing waves
mat = M["mat"]; P.flat_mat("ACV_mat_tent", 0, .10, 1.9, 1.35, .03, M, .012); ZM = .036
# the tent: Chapter II's sheet, its long side behind us and in front of us
sheet = bpy.data.materials.new("ACV_sheet"); sheet.use_nodes = True; N, L = sheet.node_tree.nodes, sheet.node_tree.links; B = N["Principled BSDF"]; B.inputs["Base Color"].default_value = (.42, .52, .55, 1); B.inputs["Roughness"].default_value = .5; tl = N.new("ShaderNodeBsdfTranslucent"); tl.inputs["Color"].default_value = (.55, .60, .58, 1); mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = .35; L.new(B.outputs[0], mx.inputs[1]); L.new(tl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N["Material Output"].inputs["Surface"])
nu, nv = 110, 90; V, F = [], []
for j in range(nv + 1):
    for i in range(nu + 1):
        s = -1 + 2 * i / nu; x = -1.9 + 3.8 * j / nv; a = abs(s); tie = .5 + .5 * math.cos(2 * math.pi * x / 1.27); y = s * 1.62 * (1 - .07 * (1 - tie) * a); z = 1.92 - 1.62 * a ** .92 - .16 * math.sin(math.pi * a) * (.75 + .25 * tie) + .10 * (1 - tie) * a ** 3 + .014 * math.sin(17 * x + 6 * s) * a + .010 * math.sin(29 * a + 5 * x); V.append((x, y, z))
for j in range(nv):
    for i in range(nu): k = j * (nu + 1) + i; F.append((k, k + 1, k + nu + 2, k + nu + 1))
K.mesh("ACV_sheet", V, F, sheet)
# ---------------------------------------------------------------- the shawl: 1 cloth folded 4 times on itself (a real folded path), a broad pale field, a dark border with 2 thin lines, fringe at its ends
wool = photo_grey("ACV_shawl", "painted_plaster_wall", "#8d8f88", "#c0c1b7", (.9, 1), 1.6, nstr=.15); N, L = wool.node_tree.nodes, wool.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); uv = N.new("ShaderNodeUVMap"); uv.uv_map = "UVMap"; sp = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs[0], sp.inputs[0])
src = B.inputs["Base Color"].links[0].from_socket
def band(a, b, col):      # a stripe between u = a and b (metres from the edge)
    global src
    c1 = N.new("ShaderNodeMath"); c1.operation = "GREATER_THAN"; c1.inputs[1].default_value = a; L.new(sp.outputs[0], c1.inputs[0]); c2 = N.new("ShaderNodeMath"); c2.operation = "LESS_THAN"; c2.inputs[1].default_value = b; L.new(sp.outputs[0], c2.inputs[0]); m = N.new("ShaderNodeMath"); m.operation = "MULTIPLY"; L.new(c1.outputs[0], m.inputs[0]); L.new(c2.outputs[0], m.inputs[1]); q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; q.inputs[7].default_value = (*lin(col), 1); L.new(m.outputs[0], q.inputs[0]); L.new(src, q.inputs[6]); src = q.outputs[2]
band(.028, .062, "#4b5550"); band(.070, .075, "#4b5550"); band(.082, .085, "#4b5550"); L.new(src, B.inputs["Base Color"])
wv = []      # the weave: 2 fine waves as bumps
for ax in (0, 1): m = N.new("ShaderNodeMath"); m.operation = "MULTIPLY"; m.inputs[1].default_value = 2 * math.pi / .0022; L.new(sp.outputs[ax], m.inputs[0]); s_ = N.new("ShaderNodeMath"); s_.operation = "SINE"; L.new(m.outputs[0], s_.inputs[0]); wv.append(s_)
pr = N.new("ShaderNodeMath"); pr.operation = "MULTIPLY"; L.new(wv[0].outputs[0], pr.inputs[0]); L.new(wv[1].outputs[0], pr.inputs[1]); fz = N.new("ShaderNodeTexNoise"); fz.inputs["Scale"].default_value = 260; fz.inputs["Detail"].default_value = 3; tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], fz.inputs["Vector"]); ad = N.new("ShaderNodeMath"); ad.operation = "ADD"; L.new(pr.outputs[0], ad.inputs[0]); L.new(fz.outputs[0], ad.inputs[1]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .55; bp.inputs["Distance"].default_value = .0007; L.new(ad.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], B.inputs["Normal"]); B.inputs["Sheen Weight"].default_value = .25
SW, SL, TH = .56, .38, .013; path = []; lay = 5
for k in range(lay):      # layers from the floor up; each turn is a soft half round
    z = TH * (k + .5); rng_ = np.linspace(-1, 1, 40); ys = rng_ if k % 2 == 0 else -rng_; inset = .006 * k
    path += [(y * (SL / 2 - TH - inset), z) for y in ys]
    if k < lay - 1: e = 1 if k % 2 == 0 else -1; path += [(e * (SL / 2 - TH - inset + TH * .75 * math.cos(t)), z + TH / 2 + TH / 2 * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, 9)[1:-1]]
P_ = np.array(path); acc = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P_, axis=0).T))]); nx = 110; bm = bmesh.new(); ul = bm.loops.layers.uv.new("UVMap"); G = []
hum = lambda x, y, z: z * (1 + .22 * float(Q.fbm(np.array([x]), np.array([y]), .30, 2, 6)[0])) + .0035 * float(Q.fbm(np.array([x + 3]), np.array([y]), .10, 2, 7)[0]) * z / .06 + .012 * max(0, (abs(x) / (SW / 2) - .72) / .28) ** 2 * (-z / .06)
for q, (y, z) in enumerate(P_):
    row = []
    for i in range(nx + 1): x = -SW / 2 + SW * i / nx; dx = .004 * math.sin(q * .16 + z * 90) * (abs(x) / (SW / 2)) ** 3; row.append(bm.verts.new((x + dx + .010 * math.sin(z * 210) * (1 if x > 0 else -1) * (abs(x) / (SW / 2)) ** 6, y + .003 * math.sin(x * 14 + z * 60), hum(x, y, z))))
    G.append(row)
for q in range(len(G) - 1):
    for i in range(nx):
        f = bm.faces.new((G[q][i], G[q][i + 1], G[q + 1][i + 1], G[q + 1][i])); f.smooth = True
        for lp, (a, b) in zip(f.loops, ((i, q), (i + 1, q), (i + 1, q + 1), (i, q + 1))): u = SW * a / nx; lp[ul].uv = (min(u, SW - u), acc[b])
sh = FB.new_obj("ACV_shawl", bm, [wool], smooth=True); so = sh.modifiers.new("t", "SOLIDIFY"); so.thickness = .0045; so.offset = 0; TZ = ZM + TH * lay
runs = []
for sd in (-1, 1):
    for k in range(lay):
        z = TH * (k + .5)
        for t in np.linspace(-1, 1, 44):
            y = t * (SL / 2 - TH - .006 * k) + rn.gauss(0, .001); x = sd * (SW / 2 + .001); l_ = rn.uniform(.026, .040); a = rn.gauss(0, .30); z0 = hum(x, y, z); pts = [(x + sd * l_ * u, y + math.sin(a) * l_ * u * u, max(.0016, z0 - (z0 - .002) * min(1, (u * 1.5) ** 1.7) if k < 2 else z0 - .022 * u ** 1.6)) for u in np.linspace(0, 1, 6)]; runs.append((pts, .0011, .0006, 5))
fr = Q.tubes("ACV_shawl_fringe", runs, solid("ACV_shawl_thread", "#a3a59c", .95)); yaw = math.radians(-14)
for o in (sh, fr): o.location = (0, 0, ZM); o.rotation_euler.z = yaw
# ---------------------------------------------------------------- the frame, face down: 4 bars, a grey-brown board, 6 small clips, a stand folded flat, a ring
wx = Y.grain_wood("ACV_frame_wood_x", "#2f2a24", "#75695b", "x", rough=(.35, .6)); wy = Y.grain_wood("ACV_frame_wood_y", "#2f2a24", "#75695b", "y", rough=(.35, .6)); brd = solid("ACV_frame_board", "#7f776a", .85); grain(brd, 160, .30, .0004); steel = FB.flat("ACV_frame_steel", FB.srgb("#a7acaa"), rough=.3, metal=1.0, coat=(0, .3)); FW, FL, BR, FT = .158, .206, .021, .016; p = []
def mitre(ax, s):      # 1 bar with 45 degree ends, a rounded inner step
    L_ = (FW if ax == "x" else FL) / 2; W_ = (FL if ax == "x" else FW) / 2; o = [(-L_, s * W_), (L_, s * W_), (L_ - BR, s * (W_ - BR)), (-L_ + BR, s * (W_ - BR))]; o = o if ax == "x" else [(b, a) for a, b in o]; v = [(a, b, z) for z in (0, FT) for a, b in o]; f = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]; return K.mesh("ACV_frame_bar", v, f, wx if ax == "x" else wy, smooth=False, bevel=.0016)
p += [mitre(a, s) for a in "xy" for s in (-1, 1)]; p.append(C.box("ACV_frame_board", (0, 0, FT - .0065), (FW - 2 * BR + .002, FL - 2 * BR + .002, .0025), brd, rnd=0))
for x, y, a in ((-.056, .045, 0), (-.056, -.045, 0), (.056, .045, 0), (.056, -.045, 0), (0, .080, 90), (0, -.080, 90)): q = C.box("ACV_frame_clip", (x, y, FT - .0035), (.017, .0065, .0009), steel, rnd=.0003, rot_z=math.radians(a + rn.uniform(-14, 14))); p.append(q); p.append(C.cyl("ACV_frame_pin", (x * 1.06, y * 1.03, FT - .0035), (x * 1.06, y * 1.03, FT - .0018), .0017, steel, seg=14))
st = K.mesh("ACV_frame_stand", [(x, y, z) for z in (0, .0028) for x, y in ((-.014, .052), (.014, .052), (.024, -.082), (-.024, -.082))], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], brd, smooth=False, bevel=.0008); st.location = (0, .006, FT - .0042); st.rotation_euler.x = math.radians(-1.2); p.append(st); p.append(C.box("ACV_frame_hinge", (0, .058, FT - .0012), (.026, .010, .0012), steel, rnd=.0003)); p.append(K.tube("ACV_frame_ring", [(.0065 * math.cos(a), .082 + .0065 * math.sin(a), FT - .001 + .0012 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], .0008, steel, 2, True))
bpy.context.view_layer.update(); hz = max(hum(x, y, TH * (lay - .5)) for x in np.linspace(-.12, .12, 7) for y in np.linspace(-.10, .10, 7)); K.group("ACV_frame", p, (.030, -.012, ZM + hz + .0008), (.8, -1.1, 21))
# the lantern on the mat, behind
LX, LY = E("LX", "-.34"), E("LY", ".34"); FB.lantern((LX, LY, ZM)); P.point_flame(30); Lg = bpy.data.lights["ACV_lantern_light"]; Lg.shadow_soft_size = .025; bpy.data.objects["ACV_lantern_light"].visible_glossy = False; fill = P.point("ACV_lantern_fill", (LX, LY - .02, ZM + .19), 1, .05); fill.visible_camera = fill.visible_glossy = fill.visible_transmission = False
P.rolled("ACV_roll_tent", .62, .62, .62, .075, 1.75, M["jute"], ZM - .01, turns=4); P.tumbler(0, .47, .28, M, ZM); log("things")
RC.recolour(subjects=["ACV_frame", "ACV_lantern", "ACV_tumbler"], warm=["ACV_lantern"], warm_emit=["ACV_lantern", "ACV_flame"], subject_sat=.45, sat=.14, keep=["ACV_sheet", "ACV_sun"]); P.grey_leaves()
for m in bpy.data.materials:
    for q in (m.node_tree.nodes if m.node_tree else []):
        if q.type == "BSDF_PRINCIPLED" and m.name.startswith(("ACV_shawl", "ACV_reed", "ACV_sheet", "ACV_jute", "ACV_frame_board")): q.inputs["Coat Weight"].default_value = 0
Q.sky((.010, .018, .020), (.045, .066, .066), E("SKY", ".55"), .5); m_ = Q.sun(E("MOON", ".55"), 48, 160, 20, (.78, .95, .95)); a = P.area("ACV_night_fill", (.9, -1.3, 1.2), (0, 0, 0), (1.2, .8), E("NF", "5")); a.data.color = (.74, .92, .92); a.visible_camera = a.visible_glossy = False
flick = lambda f: 1 + .035 * math.sin(f * .31) + .025 * math.sin(f * .173 + 1) + .02 * math.sin(f * .57 + 2)
for f in range(1, FRAMES + 3, 3):
    for o, e in ((Lg, E("LAMP", "10")), (fill.data, E("FILL", "5.5"))): o.energy = e * flick(f); o.keyframe_insert("energy", frame=f)
sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
cam = C.camera_move("camA", (.26, -.92, .74), (.20, -.72, .60), (-.07, .10, .08), (-.045, .065, .08), 46, focus=(.03, -.012, TZ + .015), fstop=5.6, frames=FRAMES); sc.camera.data.clip_start = .02; sc.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "start,end", E("EXP", ".2"), log)
