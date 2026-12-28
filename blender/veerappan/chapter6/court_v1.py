"""Chapters VIII and IX: 1 empty courtroom (PC, 26 Dec 2026). SHOT picks the picture:
  JUDGE  VIII S10  the empty room from the judge's chair (still, 3 s)
  NINE   VIII S13  along the rail with 9 empty places, 1 by 1; its last frame (all 9) is S17
  DUST   VIII S15  the table for the evidence from straight above: dust, and in it 1 clean shape the size of a cassette
         TAG=1 (29 Dec): the dust is untouched, and an evidence tag with an empty string lies on it: "It never reached the court." (a clean shape says the thing lay there)
  WITNESS VIII S16 the witness box; the camera stands, the sun's windows cross it and leave it
  DOOR   VIII S27  the double door swings shut: a strip of light, thinner, gone
Our own room, not a copy of the real one: no emblem, no flag, no portrait, no names. Nobody in it.
x runs along the room: the judge at +x, the door at -x. The windows are in the +y wall, the 9 places along the -y wall.
  SHOT=NINE FB1_RES=1920x1080 blender -b --factory-startup -y --python court_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
SHOT = os.environ.get("SHOT", "NINE"); os.environ.setdefault("FB1_FRAMES", {"JUDGE": "96", "DOOR": "312", "WITNESS": "312"}.get(SHOT, "384")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit6 import *
ARGS = K.args(); log = lambda *a: print("[court]", *a, flush=True); random.seed(9); C.reset(); M = P.materials(); rs = random.Random(9); P.R.seed(9)
X0, X1, W2, HH = -7.0, 7.0, 4.6, 4.3; WX = (-4.9, -2.3, .3, 2.9); WW, WS, WT = 1.15, 2.05, 3.55; DZ = .42; NINE = [-3.35 + .66 * k for k in range(9)]; YC, YR = -3.98, -3.12
# ---------------------------------------------------------------- materials
lime = Q.photo_grey("ACV_ct_lime", "white_plaster_02", "#8f938c", "#c9cbc2", (.8, .96), .5, nstr=.5); Q.rain(lime, amt=.28, wide=.5, speck=.10); dado = Q.photo_grey("ACV_ct_dado", "painted_plaster_wall", "#3d4743", "#66716b", (.4, .75), .6, nstr=.4); floor = Q.photo_grey("ACV_ct_floor", "concrete_floor_worn_001", "#3b3f3c", "#73766f", (.28, .62), .45, nstr=.4); ceil = Q.photo_grey("ACV_ct_ceiling", "painted_concrete", "#6b706b", "#9da19a", (.85, .97), .5, nstr=.3)
wx, wy, wz = (Y.grain_wood(f"ACV_ct_wood_{a}", "#2b2620", "#6d5f4d", a, rough=(.32, .6)) for a in "xyz"); dx, dy, dz = (Y.grain_wood(f"ACV_ct_dark_{a}", "#1f1c19", "#4b4238", a, rough=(.35, .65)) for a in "xyz"); cx_, cy_, cz_ = (Y.grain_wood(f"ACV_ct_chair_{a}", "#4a3a28", "#9a7d57", a, rough=(.28, .55)) for a in "xyz"); iron = solid("ACV_ct_iron", "#23292a", .5, .5); cane = solid("ACV_ct_cane", "#8d8367", .8)
B_ = lambda n, it, m, r=.006: Y.boxes("ACV_ct_" + n, it, m, r)
# ---------------------------------------------------------------- the room
B_("floor", [((0, 0, -.06), (X1 - X0 + 6, 2 * W2 + .8, .12))], floor, 0); holes = [(x - WW / 2, x + WW / 2, WS, WT) for x in WX]
for n, z0, z1, m, o in (("a", 0, 1.22, dado, .012), ("b", 1.22, HH, lime, 0)): Y.wall("ACV_ct_wallw_" + n, X0, X1, W2 - o, z0, z1, .38 + o, holes, m); B_("walls_" + n, [((0, -W2 - .15 + o, (z0 + z1) / 2), (X1 - X0, .30, z1 - z0)), ((X1 + .15 - o, 0, (z0 + z1) / 2), (.30, 2 * W2 + .6, z1 - z0))], m, 0); DH = 2.62; B_("walld_" + n, [((X0 - .15 + o, s * (W2 + .98) / 2, (z0 + z1) / 2), (.30, W2 - .98 + .3, z1 - z0)) for s in (-1, 1)] + ([((X0 - .15 + o, 0, (DH + HH) / 2), (.30, 1.96, HH - DH))] if n == "b" else []), m, 0)
B_("line", [((0, s * (W2 - .008), 1.23), (X1 - X0, .022, .05)) for s in (-1, 1)] + [((X1 - .008, 0, 1.23), (.022, 2 * W2, .05))] + [((X0 + .008, s * (W2 + .98) / 2, 1.23), (.022, W2 - .98, .05)) for s in (-1, 1)], dx, .003); B_("ceiling", [((0, 0, HH + .06), (X1 - X0 + .6, 2 * W2 + .8, .12))], ceil, 0); B_("beams", [((x, 0, HH - .12), (.17, 2 * W2, .24)) for x in (-5.7, -3.6, -1.2, 1.4, 3.9, 6.0)], dy, .008)
fr = []
for x in WX: fr += [((x + s * (WW / 2 - .035), W2 + .16, (WS + WT) / 2), (.07, .12, WT - WS)) for s in (-1, 1)] + [((x, W2 + .16, z), (WW, .12, .07)) for z in (WS + .035, WT - .035, WS + .95)] + [((x, W2 + .16, (WS + WT) / 2), (.05, .10, WT - WS))]
B_("winframe", fr, wz, .006); B_("winsill", [((x, W2 - .03, WS - .03), (WW + .2, .20, .06)) for x in WX], wx); Q.tubes("ACV_ct_bars", [([(x + d, W2 + .26, WS), (x + d, W2 + .26, WT)], .009, .009, 6) for x in WX for d in np.linspace(-WW / 2 + .14, WW / 2 - .14, 7)], iron)
# 2 fans that stand still
for fx in (-2.4, 1.6):
    C.cyl("ACV_ct_fanrod", (fx, 0, HH), (fx, 0, 3.22), .014, iron, seg=10); o = K.lathe("ACV_ct_fanhub", [(0, 0), (.05, 0), (.13, .035), (.15, .09), (.13, .15), (.05, .19), (0, .20)], dado, 28); o.location = (fx, 0, 3.06); a0 = rs.uniform(0, 2)
    for i in range(3): a = a0 + i * 2.0944; q = C.box("ACV_ct_fanblade", (fx + math.cos(a) * .52, math.sin(a) * .52, 3.13), (.74, .13, .006), dado, .002); q.rotation_euler = (math.radians(10), 0, a)
# ---------------------------------------------------------------- the judge's end
B_("dais", [((5.55, 0, DZ / 2), (2.9, 6.4, DZ)), ((3.95, 0, DZ / 4), (.32, 2.2, DZ / 2))], wy, .012); B_("panelling", [((X1 - .03, -2.5 + .25 * k + .125, DZ + 1.35), (.045, .242, 2.7)) for k in range(20)], dz, .006); B_("cornice", [((X1 - .06, 0, DZ + 2.76), (.12, 5.2, .12)), ((X1 - .05, 0, DZ + 2.62), (.09, 5.08, .06)), ((X1 - .05, 0, DZ + .10), (.09, 5.08, .20))], dy, .01)
DXF = 4.62; B_("deskbody", [((DXF, 0, DZ + .52), (.05, 3.5, 1.04)), ((DXF + .37, 1.74, DZ + .52), (.76, .05, 1.04)), ((DXF + .37, -1.74, DZ + .52), (.76, .05, 1.04))], dy, .004); B_("deskframe", [((DXF - .035, 0, DZ + z), (.03, 3.5, .10)) for z in (.07, .97)] + [((DXF - .035, y, DZ + .52), (.03, .10, .82)) for y in np.linspace(-1.70, 1.70, 6)], wy, .008); B_("deskpanel", [((DXF - .032, y, DZ + .52), (.018, .44, .62)) for y in np.linspace(-1.36, 1.36, 5)], wz, .012); B_("desktop", [((DXF + .40, 0, DZ + 1.065), (.98, 3.78, .05))], wy, .012)
def chair(nm, x, y, z, yaw, hb=.98, w=.44, ms=None):
    a, b, c = ms or (cx_, cy_, cz_); d = .43; it = [((s * (w / 2 - .02), -d / 2 + .02, .22), (.036, .036, .44)) for s in (-1, 1)] + [((s * (w / 2 - .02), d / 2 - .02, hb / 2), (.036, .036, hb)) for s in (-1, 1)]; o1 = Y.boxes(nm + "_z", it, c, .005); o2 = Y.boxes(nm + "_x", [((0, d / 2 - .02, hb - .05), (w - .04, .024, .10)), ((0, d / 2 - .02, hb - .22), (w - .06, .020, .06)), ((0, d / 2 - .02, hb - .35), (w - .06, .020, .06)), ((0, 0, .452), (w, d, .026)), ((0, -d / 2 + .02, .40), (w - .05, .022, .06)), ((0, -d / 2 + .02, .18), (w - .05, .020, .03))], a, .005); o3 = Y.boxes(nm + "_y", [((s * (w / 2 - .02), 0, h_), (.022, d - .05, .04)) for s in (-1, 1) for h_ in (.40, .16)], b, .004)
    for o in (o1, o2, o3): o.matrix_world = at(x, y, z, yaw)
    return o1, o2, o3
JC = at(5.95, 0, DZ, math.radians(-90)); it = [((s * .30, .27, .72), (.06, .06, 1.44)) for s in (-1, 1)] + [((s * .30, -.27, .36), (.06, .06, .72)) for s in (-1, 1)] + [((s * .30, 0, .72), (.075, .60, .045)) for s in (-1, 1)] + [((0, 0, .47), (.60, .58, .07)), ((0, .27, 1.40), (.60, .05, .14)), ((0, .275, .92), (.52, .035, .80))]; q = B_("judgechair", it, dz, .012); q.matrix_world = JC; q = B_("judgepad", [((0, -.01, .52), (.50, .50, .06)), ((0, .245, .93), (.46, .04, .70))], solid("ACV_ct_leather", "#2a1f1b", .42), .02); q.matrix_world = JC
# the table for the evidence, at the foot of the desk
TX, TY, TH = 3.02, .75, .78; TW, TL = .86, 1.52; TAGV = os.environ.get("TAG") == "1"
def table(nm, x, y, w, l, h, m=(None,) * 3, top=None): a, b, c = [q or r for q, r in zip(m, (wx, wy, wz))]; Y.boxes(f"ACV_ct_{nm}_leg", [((x + sx * (w / 2 - .06), y + sy * (l / 2 - .06), (h - .035) / 2), (.065, .065, h - .035)) for sx in (-1, 1) for sy in (-1, 1)], c, .006); Y.boxes(f"ACV_ct_{nm}_rail", [((x + s * (w / 2 - .06), y, h - .10), (.03, l - .14, .12)) for s in (-1, 1)], b, .004); Y.boxes(f"ACV_ct_{nm}_rail2", [((x, y + s * (l / 2 - .06), h - .10), (w - .14, .03, .12)) for s in (-1, 1)], a, .004); return Y.boxes(f"ACV_ct_{nm}_top", [((x, y, h - .018), (w, l, .036))], top or b, .004)
def dust_wood():      # dark polished wood under years of dust; where something lay, the wood is clean
    m = Y.grain_wood("ACV_dusttop", "#1d1512", "#5a4330", "y", rough=(.20, .38), fine=95); N, L = m.node_tree.nodes, m.node_tree.links; B = N["Principled BSDF"]; g = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.vector_type = "TEXTURE"; mp.inputs["Location"].default_value = (TX, TY, TH); mp.inputs["Rotation"].default_value = (0, 0, math.radians(E("CASS", "17"))); L.new(g.outputs["Object"], mp.inputs[0]); sp = N.new("ShaderNodeSeparateXYZ"); L.new(mp.outputs[0], sp.inputs[0])
    def nz(sc, det=6, ro=.6): n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = sc; n.inputs["Detail"].default_value = det; n.inputs["Roughness"].default_value = ro; L.new(g.outputs["Object"], n.inputs["Vector"]); return n.outputs[0]
    def mth(op, a, b, c=None):
        q = N.new("ShaderNodeMath"); q.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            (L.new(v, q.inputs[i]) if hasattr(v, "links") else setattr(q.inputs[i], "default_value", v))
        return q.outputs[0]
    def mrg(v, a, b, c=0.0, d=1.0): r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; L.new(v, r.inputs[0]); [setattr(r.inputs[i + 1], "default_value", q) for i, q in enumerate((a, b, c, d))]; return r.outputs[0]
    hx, hy, cr = (-.5, -.5, .004) if TAGV else (.0545, .0345, .004); wob = mth("MULTIPLY", mth("SUBTRACT", nz(420, 4), .5), .0011); ax = mth("SUBTRACT", mth("ABSOLUTE", sp.outputs[0], None), hx - cr); ay = mth("SUBTRACT", mth("ABSOLUTE", sp.outputs[1], None), hy - cr); d_ = mth("SUBTRACT", mth("SQRT", mth("ADD", mth("POWER", mth("MAXIMUM", ax, 0.0), 2.0), mth("POWER", mth("MAXIMUM", ay, 0.0), 2.0)), None), cr); d_ = mth("ADD", d_, wob); out_ = mrg(d_, -.0002, .0009)
    rim = mth("MULTIPLY", mrg(d_, .0008, .0060, 1.0, 0.0), .16); cov = mth("MINIMUM", mth("ADD", mth("MULTIPLY", mrg(nz(4.5, 8, .66), .25, .70, E("COV0", ".34") if TAGV else .52, E("COV1", ".78") if TAGV else .92), mrg(nz(1500, 4, .75), .30, .66, .55, 1.0)), rim), .97); spk = mrg(nz(260, 2, .5), .70, .78, 0.0, .55); inside = mth("MULTIPLY", mrg(nz(520, 3), .62, .74), .22); cov = mth("MAXIMUM", mth("MULTIPLY", mth("MAXIMUM", cov, spk), out_), mth("MULTIPLY", inside, mth("SUBTRACT", 1.0, out_)))
    col = N.new("ShaderNodeMix"); col.data_type = "RGBA"; s = B.inputs["Base Color"].links[0].from_socket; du = N.new("ShaderNodeMix"); du.data_type = "RGBA"; du.inputs[6].default_value = (*lin("#8d8879"), 1); du.inputs[7].default_value = (*lin("#b9b4a3"), 1); L.new(nz(60, 8, .7), du.inputs[0]); L.new(cov, col.inputs[0]); L.new(s, col.inputs[6]); L.new(du.outputs[2], col.inputs[7]); L.new(col.outputs[2], B.inputs["Base Color"])
    ro = N.new("ShaderNodeMix"); s = B.inputs["Roughness"].links[0].from_socket; L.new(cov, ro.inputs[0]); L.new(s, ro.inputs[2]); ro.inputs[3].default_value = .96; L.new(ro.outputs[0], B.inputs["Roughness"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = E("DBUMP", ".45"); bp.inputs["Distance"].default_value = .0005; L.new(mth("MULTIPLY", cov, mrg(nz(2600, 3, .8), .25, .75, .4, 1.0)), bp.inputs["Height"]); L.new(B.inputs["Normal"].links[0].from_socket, bp.inputs["Normal"]); L.new(bp.outputs[0], B.inputs["Normal"]); return m
def lint():      # a few threads and crumbs in the dust, none where the thing lay
    lm = solid("ACV_dust_lint", "#c9c4b4", .95); runs = []; rl = random.Random(4)
    for i in range(150):
        x, y = TX + rl.uniform(-TW / 2 + .02, TW / 2 - .02), TY + rl.uniform(-TL / 2 + .02, TL / 2 - .02); near = i < 26
        if near: x, y = TX + rl.uniform(-.11, .11), TY + rl.uniform(-.075, .075)
        if math.hypot(x - TX, y - TY) < (.100 if TAGV else .068): continue
        a, l = rl.uniform(0, 6.28), rl.uniform(.004, .016); pts = []
        for k in range(8): pts.append((x, y, TH + .0004 + .0010 * math.sin(math.pi * k / 7))); a += rl.gauss(0, .55); x += math.cos(a) * l / 7; y += math.sin(a) * l / 7
        runs.append((pts, .00011, .00008, 5))
    Q.tubes("ACV_dust_lint", runs, lm)
top = table("evidence", TX, TY, TW, TL, TH, top=dust_wood()); lint(); (__import__("tag6").tag(TX, TY, TH, math.radians(E("CASS", "17")), "tag_cassette.png") if TAGV and SHOT == "DUST" else None); b_ = top.modifiers.get("b"); lawt = table("law", .35, 1.35, 1.15, 2.1, .77)
for i, (x, y, a) in enumerate(((-.62, .85, -86), (-.66, 1.75, -97), (1.30, .95, 93), (1.36, 1.85, 82))): chair(f"ACV_ct_lawchair{i}", x, y, 0, math.radians(a + 180), ms=(wx, wy, wz))
for i, x in enumerate((-5.65, -4.45)):
    for s in (-1, 1): Y.boxes(f"ACV_ct_bench{i}{s}", [((x + d, s * 2.35 + (.55 if s < 0 else 0), .44), (.095, 2.6, .03)) for d in (-.17, -.06, .05, .16)] + [((x - .24, s * 2.35 + (.55 if s < 0 else 0), z), (.026, 2.6, .10)) for z in (.70, .88)], wy, .005); Y.boxes(f"ACV_ct_benchleg{i}{s}", [((x + d, s * 2.35 + (.55 if s < 0 else 0) + t * 1.15, h_ / 2), (.055, .055, h_)) for d, h_ in ((.16, .43), (-.22, .93)) for t in (-1, 1)], wz, .005)
# ---------------------------------------------------------------- the 9 places behind their rail
for k, x in enumerate(NINE): chair(f"ACV_ct_nine{k}", x + rs.uniform(-.015, .015), YC + rs.uniform(-.02, .03), 0, math.radians(180 + rs.uniform(-4, 4)))
def rail(nm, p, q, h=1.0, step=.135, mats=(None, None)):
    p, q = Vector(p), Vector(q); d = q - p; l = d.length; yw = math.atan2(d.y, d.x); R = Matrix.Translation(p) @ Matrix.Rotation(yw, 4, "Z"); o = Y.boxes(nm + "_rail", [((l / 2, 0, h), (l + .06, .085, .055)), ((l / 2, 0, h - .09), (l, .035, .06)), ((l / 2, 0, .13), (l, .035, .06))], mats[0] or wx, .008); o.matrix_world = R; n = int(l / step); pr = [.012, .017, .013, .022, .024, .019, .013, .017, .012]; V, F = [], []
    for i in range(1, n):
        x = l * i / n; b0 = len(V); V += [(x + r_ * math.cos(a), r_ * math.sin(a), .16 + (h - .28) * j / 8) for j, r_ in enumerate(pr) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]; F += [(b0 + j * 8 + a, b0 + j * 8 + (a + 1) % 8, b0 + (j + 1) * 8 + (a + 1) % 8, b0 + (j + 1) * 8 + a) for j in range(8) for a in range(8)]
    o = K.mesh(nm + "_balusters", V, F, mats[1] or wz); o.matrix_world = R
def post(nm, x, y, h, w=.085, z=0.0): Y.boxes(nm, [((x, y, z + h / 2), (w, w, h)), ((x, y, z + h + .015), (w + .04, w + .04, .03))], wz, .008)
xa, xb = NINE[0] - .52, NINE[-1] + .52; RH = .84; rail("ACV_ct_dock", (xa, YR, 0), (xb, YR, 0), RH, .165); rail("ACV_ct_docka", (xa, -W2 + .02, 0), (xa, YR, 0), RH, .165); rail("ACV_ct_dockb", (xb, -W2 + .02, 0), (xb, YR, 0), RH, .165); [post(f"ACV_ct_dockpost{i}", x, YR, RH + .06) for i, x in enumerate((xa, (xa + xb) / 2, xb))]
# ---------------------------------------------------------------- the witness box, a glass of water on its ledge
BX, BY = 3.15, -2.30; h2 = .54; B_("boxfloor", [((BX, BY, .09), (1.2, 1.2, .18))], wx, .01); [post(f"ACV_ct_boxpost{i}", BX + sx * h2, BY + sy * h2, 1.13, z=.18) for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1)))]
rail("ACV_ct_boxa", (BX - h2, BY + h2, .18), (BX + h2, BY + h2, .18), 1.05, .12); rail("ACV_ct_boxb", (BX + h2, BY - h2, .18), (BX + h2, BY + h2, .18), 1.05, .12); rail("ACV_ct_boxc", (BX - h2, BY - h2, .18), (BX - h2, BY + h2, .18), 1.05, .12); B_("boxledge", [((BX, BY + h2 - .02, 1.275), (1.02, .22, .030))], wx, .006)
def glass(x, y, z):      # a plain drinking glass, two thirds water
    g, w = clear("ACV_lit_glass", (.90, .96, .95), .62, .03, 1.6), clear("ACV_lit_water", (.80, .90, .89), .55, .02, 1.3)
    o = K.lathe("ACV_lit_glass", [(0, 0), (.028, 0), (.031, .004), (.0365, .118), (.0350, .118), (.0296, .010), (0, .009)], g, 40); o.location = (x, y, z); q = K.lathe("ACV_lit_water", [(0, .0096), (.0290, .0104), (.0333, .078), (0, .078)], w, 40); q.location = (x, y, z)
glass(BX - .10, BY + h2 - .02, 1.291); log("furniture")
# ---------------------------------------------------------------- the double door and the corridor behind it
wings = []
for s in (-1, 1):
    e = bpy.data.objects.new(f"ACV_ct_wing{s}", None); C.col().objects.link(e); e.location = (X0 - .17, s * .90, 0); w_ = .899; ps = [Y.boxes(f"ACV_ct_wingleaf{s}", [((0, -s * w_ / 2, 1.28), (.045, w_, 2.54))], dz, .004), Y.boxes(f"ACV_ct_wingframe{s}", [((d, -s * w_ / 2, z), (.022, w_ - .02, .13)) for d in (-.03, .03) for z in (.10, 1.0, 1.85, 2.46)] + [((d, -s * y, 1.28), (.022, .11, 2.5)) for d in (-.03, .03) for y in (.065, w_ - .065)], wz, .006), Y.boxes(f"ACV_ct_wingstrip{s}", [((.034 * s, -s * (w_ - .012), 1.28), (.022, .055, 2.5))], wz, .004), K.lathe(f"ACV_ct_knob{s}", [(0, -.06), (.022, -.055), (.028, -.042), (.014, -.03), (.014, .03), (.028, .042), (.022, .055), (0, .06)], solid("ACV_ct_brass", "#8a7446", .28, .9), 20)]; ps[3].rotation_euler.y = math.pi / 2; ps[3].location = (0, -s * (w_ - .09), 1.12)
    for q in ps: q.parent = e
    e.rotation_mode = "XYZ"; wings.append((e, s))
B_("doorframe", [((X0 - .15, s * .945, DH / 2), (.34, .09, DH)) for s in (-1, 1)] + [((X0 - .15, 0, DH - .03), (.34, 1.98, .10))], wz, .01); B_("corridor", [((X0 - 3.6, 0, 1.6), (.2, 12, 3.4)), ((X0 - 1.9, 0, 3.35), (3.6, 12, .1))], lime, 0)
for e, s in wings:
    if SHOT == "DOOR":
        f0, f1 = 40 + (10 if s > 0 else 0), int(E("SHUT", "236")) + (0 if s > 0 else 8); ks = []
        for f in range(1, FRAMES + 1): u = min(1, max(0, (f - f0) / (f1 - f0))); u = 1 - (1 - u) ** 2.2 if u < 1 else 1.0; a = -s * math.radians(E("OPEN", "82")) * (1 - u); e.rotation_euler.z = a; e.keyframe_insert("rotation_euler", frame=f)
# ---------------------------------------------------------------- light
SK = E("SKY", {"DOOR": "0.05"}.get(SHOT, "1.0")); Q.sky((.52, .66, .68), (.74, .80, .78), SK, .5); day = area_data("ACV_window_light", WW, WT - WS, E("WIN", {"DOOR": "1.6"}.get(SHOT, "46")), (.72, .88, .92), 170)
for i, x in enumerate(WX): o = bpy.data.objects.new(f"ACV_window_light{i}", day); C.col().objects.link(o); o.location = (x, W2 + .10, (WS + WT) / 2); o.rotation_euler = (math.radians(-90 + 14), 0, 0); o.rotation_euler = Vector((0, -1, -.28)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False
K.lamp("ACV_fill", "AREA", (0, 0, HH - .3), E("FILL", {"DOOR": "2.5"}.get(SHOT, "14")), (.70, .86, .88), (0, 0, 0), size=8).visible_camera = False; keep = ["ACV_sun", "ACV_beam_haze", "ACV_lit"]; warm = []
if SHOT != "DOOR":
    az, el = {"WITNESS": (-10, 17.5), "DUST": (E("DAZ", "-53.4"), E("DEL", "17.4")), "JUDGE": (-14, 15.5)}.get(SHOT, (-18, 14.5)); su = Q.sun(E("SUN", {"JUDGE": "6"}.get(SHOT, "9")), el, az, .7, (1.0, .84, .62))
    if SHOT == "WITNESS":
        a0, a1 = E("AZ0", "-30"), E("AZ1", "9"); base = lambda a, e_: Vector((math.sin(math.radians(a)) * math.cos(math.radians(e_)), math.cos(math.radians(a)) * math.cos(math.radians(e_)), math.sin(math.radians(e_)))).to_track_quat("Z", "Y").to_euler()
        for f in range(1, FRAMES + 1): u = (f - 1) / (FRAMES - 1); su.rotation_euler = base(a0 + (a1 - a0) * u, 17.0 + 1.5 * math.sin(math.pi * u)); su.keyframe_insert("rotation_euler", frame=f)
else: warm = ["ACV_corridor"]; l = K.lamp("ACV_corridor", "AREA", (X0 - 2.5, 0, 3.0), E("COR", "120"), BULB, (X0 + 1.5, 0, .2), size=1.1); l.visible_camera = l.visible_glossy = False
K.haze((0, 0, HH / 2), (X1 - X0 - .1, 2 * W2 - .1, HH - .1), E("HAZE", ".010"), .55)
# ---------------------------------------------------------------- the camera
if SHOT == "JUDGE": fly([(0, (5.92, .0, DZ + 1.36), (-6, 0, 1.02), None)], 24)
elif SHOT == "NINE": fly([(0, (-5.0, -1.92, 1.36), (-3.85, -4.1, .74), (-3.35, YC, .6)), (.40, (-1.75, -1.66, 1.46), (-1.05, -4.1, .68), (-1.2, YC, .6)), (.68, (.95, -1.02, 1.66), (.05, -4.1, .66), (.0, YC, .6)), (1, (.05, 1.75, 2.42), (-.70, -3.9, .72), (-.7, YC, .6))], 32, 4.0, r=.20, even=1)
elif SHOT == "DUST":
    z0, z1 = TH + E("D0", "1.75"), TH + E("D1", ".295" if TAGV else ".235"); n = FRAMES; cd = bpy.data.cameras.new("cam"); cd.lens = 50; cd.sensor_width = 36; cd.clip_start = .02; cam = bpy.data.objects.new("cam", cd); C.col().objects.link(cam); cam.rotation_mode = "XYZ"
    for f in range(1, n + 1): u = ease((f - 1) / (n - 1), .30); z = math.exp(math.log(z0 - TH) * (1 - u) + math.log(z1 - TH) * u) + TH; cam.location = (TX + .16 * (1 - u) ** 2, TY - .22 * (1 - u) ** 2, z); cam.rotation_euler = (0, 0, math.radians(E("CASS", "17") + 28 * (1 - u) + 1.5)); cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    sc = bpy.context.scene; sc.camera = cam; sc.frame_start, sc.frame_end = 1, n; sc.render.fps = 24; sc.frame_set(1)
elif SHOT == "WITNESS": fly([(0, (1.72, -.35, 1.70), (3.02, -2.06, 1.08), (BX - .10, BY + h2, 1.34))], 38, 3.2)
elif SHOT == "DOOR": fly([(0, (-1.6, .62, 1.50), (-7, -.02, 1.30), (-7, 0, 1.3))], 40, 5.6)
subj = {"NINE": ["ACV_ct_chair"], "WITNESS": ["ACV_ct_wood"], "DUST": ["ACV_dusttop"] + ["ACV_tag"] * TAGV, "DOOR": ["ACV_ct_dark", "ACV_ct_wood"], "JUDGE": ["ACV_ct_chair", "ACV_ct_wood"]}[SHOT]
wrap(subj, warm, keep, E("EXP", {"DOOR": "1.0", "WITNESS": ".95", "NINE": ".75", "JUDGE": ".75", "DUST": ".5"}.get(SHOT, ".55")), ARGS, log, sat=.16, ssat=E("SSAT", ".6"), sup=.95)
