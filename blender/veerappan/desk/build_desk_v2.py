"""The desk in lamplight (PC, v1 26 Dec 2026, v2 27 Dec with 3 more pictures): 1 table, 1 lamp, 10 pictures (env SHOT). In the look of CH02_S01 (the telephone): teal night in the room, 1 warm lamp, light and gloss only on the paper that matters.
  VI_A  a desk in Chennai in the evening: a pile of Tamil magazines (plain covers), a pair of spectacles, 1 lamp      VI_G  the same desk on day 101, in the morning: lamp off, chair pushed in
  VIII_A  the file with its string loose, 4 typed slips dealt 1 by 1 (24 frames each, the picture stands still in between: the edit holds as long as the voice needs)
  VIII_B  the form, the same answer 9 times, the lamp's light moves over it      VIII_C  a small court office: stamp, ink pad, receipt book, a hundred and a fifty, folded
  VIII_G  the list of May 2000: 2 lines come into focus, then the lamp goes out (24 + 24 + 14 frames, holds in the edit)      XII_F  2 stacks of paper, the same height, the camera exactly in the middle
  v2, 4K stills for a slow slide: VI_S37  the magazines close (from VI_A)      VIII_S18  the same kind of file, tied up, a bow on top      BOOK  1 thick book, plain cloth cover, no title (VIII S23, X S14)
  SHOT=VI_A FB1_RES=1920x1080 blender -b --factory-startup -y --python build_desk_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); SHOT = os.environ.get("SHOT", "VI_A"); CLOSE = SHOT == "VI_S37"; SHOT = "VI_A" if CLOSE else SHOT; LEN = {"VIII_S18": 1, "BOOK": 1, "VI_A": 384, "VI_G": 240, "VIII_A": 76 if os.environ.get("SLIPS", "").count(",") == 2 else 100, "VIII_B": 384, "VIII_C": 384, "VIII_G": 72, "XII_F": 480}[SHOT]; os.environ.setdefault("FB1_FRAMES", str(LEN)); sys.path[:0] = [os.path.join(VEER, "figures"), os.path.join(VEER, "chapter2")]
import ch02_mac_common as K, walk3d as W3
from ch02_mac_common import *
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[desk]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d)); rs = random.Random(26); C.reset(); T = .76; TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex"); V3 = Vector
# ---------------------------------------------------------------- materials
desk = photo_grey("ACV_desk_wood", "dark_wooden_planks", "#1f2220", "#57554c", (.42, .68), 2.0, nstr=.40, rot=(0, 0, math.radians(90))); wall = photo_grey("ACV_office_wall", "beige_wall_001", "#4a4f4b", "#868a85", (.88, .97), .8, nstr=.9); dado = photo_grey("ACV_office_dado", "painted_plaster_wall", "#2f3532", "#59605b", (.7, .9), .8, nstr=.6); frame = photo_grey("ACV_window_frame", "dark_wooden_planks", "#2a2f2c", "#666b66", (.7, .88), 2.6)
lampm = grain(solid("ACV_lampshade_paint", "#3d433f", .40, metal=.2), 700, .12, .0002); lampin = solid("ACV_lampshade_inside", "#a8a59c", .5); brass = grain(solid("ACV_lamp_brass", "#8a7a56", .34, metal=.9), 300, .08, .0002); bulb = emit("ACV_lamp_bulb", "#ffb76a", 26.0); iron = solid("ACV_iron", "#23282b", .6, metal=.4); steelc = photo_grey("ACV_cabinet_paint", "painted_concrete", "#414844", "#6e7570", (.45, .7), .7, nstr=.3); pages = grain(solid("ACV_page_edges", "#cfcabb", .85), 900, .30, .0004); board = grain(solid("ACV_file_board", "#a08f72", .82), 320, .35, .0005); cord = grain(solid("ACV_string", "#cdbf9f", .9), 1600, .5, .0004); floor = solid("ACV_floor", "#2c302d", .85); chairm = photo_grey("ACV_chair_wood", "dark_wooden_planks", "#26231f", "#544c42", (.4, .65), 3.0, nstr=.3)
def tex(name, files, rough=.72, bump=.12):      # printed paper; more than 1 picture: they fade into each other, "mix1", "mix2" are keyed
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; B = N["Principled BSDF"]; B.inputs["Roughness"].default_value = rough; B.inputs["Specular IOR Level"].default_value = .3; last = None
    for i, f in enumerate(files):
        im = N.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(os.path.join(TEX, f + ".png"), check_existing=True); im.extension = "EXTEND"
        if last is None: last = im.outputs[0]
        else: mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.name = f"mix{i}"; mx.inputs[0].default_value = 0; L.new(last, mx.inputs[6]); L.new(im.outputs[0], mx.inputs[7]); last = mx.outputs[2]
    L.new(last, B.inputs["Base Color"]); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 700; tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], nz.inputs["Vector"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .0003; L.new(nz.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], B.inputs["Normal"]); return m
def sheet(name, x, y, w, h, rot, mat, z=.0006, curl=.004, seed=0, thick=.00025):      # 1 sheet of paper that lies almost flat: the corners lift a little
    r = random.Random(seed); nu, nv = 36, 40; c = [r.uniform(.3, 1) for _ in range(4)]; V, F_ = [], []
    for j in range(nv + 1):
        for i in range(nu + 1): u, v = i / nu * 2 - 1, j / nv * 2 - 1; q = c[(u > 0) + 2 * (v > 0)] * (abs(u) ** 5 * abs(v) ** 3); V.append((u * w / 2, v * h / 2, curl * (q * 2.4 + .22 * (1 + math.sin(u * 2.1 + r.random() * 0 + seed)) * (1 - abs(v)) * .3)))
    F_ = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]; o = K.mesh(name, V, F_, mat); uv = o.data.uv_layers.new(name="UVMap")
    for p in o.data.polygons:
        for lp in p.loop_indices: k = o.data.loops[lp].vertex_index; uv.data[lp].uv = ((k % (nu + 1)) / nu, (k // (nu + 1)) / nv)
    so = o.modifiers.new("t", "SOLIDIFY"); so.thickness = thick; so.offset = 1; o.location = (x, y, T + z); o.rotation_euler.z = math.radians(rot); return o
def pile(name, x, y, w, h, z0, n, rot, jx, th, mats, seed=0, twist=1.0):      # loose sheets or booklets on top of each other; returns the height
    r = random.Random(seed); z = z0
    for i in range(n): t = r.uniform(*th); C.box(f"{name}_{i}", (x + r.gauss(0, jx), y + r.gauss(0, jx), T + z + t / 2), (w * r.uniform(.985, 1.0), h * r.uniform(.985, 1.0), t * .90), mats[r.randrange(len(mats))], min(.0008, t * .3), math.radians(rot + r.gauss(0, twist))); z += t
    return z
# ---------------------------------------------------------------- the desk and the room
DW, DD = (1.75, .92) if SHOT != "XII_F" else (2.0, .90); C.box("ACV_desk_top", (0, .10, T - .022), (DW, DD, .044), desk, .008); C.box("ACV_desk_front", (0, .10 - DD / 2 + .05, T - .17), (DW - .12, .03, .25), desk, .004); C.box("ACV_floor", (0, .4, -.01), (8, 8, .02), floor, 0); [C.box(f"ACV_desk_leg{i}", (sx * (DW / 2 - .09), .10 + sy * (DD / 2 - .09), (T - .04) / 2), (.08, .08, T - .04), desk, .006) for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))]
YW = {"VI_A": 1.95, "VI_G": 1.95, "VIII_C": 1.75}.get(SHOT, 2.2); WIN = SHOT in ("VI_A", "VI_G", "VIII_C"); WX, WZ, WW, WH = -1.02 if SHOT != "VIII_C" else -1.08, 1.50, .92, 1.05
if WIN:
    for nm, x0, x1, z0, z1 in (("L", -4, WX - WW / 2, 0, 3.2), ("R", WX + WW / 2, 4, 0, 3.2), ("B", WX - WW / 2, WX + WW / 2, 0, WZ - WH / 2), ("T", WX - WW / 2, WX + WW / 2, WZ + WH / 2, 3.2)): C.box(f"ACV_wall_{nm}", ((x0 + x1) / 2, YW + .09, (z0 + z1) / 2), (x1 - x0, .18, z1 - z0), wall, 0)
    for nm, c, s in (("L", (WX - WW / 2 + .025, YW + .03, WZ), (.05, .12, WH)), ("R", (WX + WW / 2 - .025, YW + .03, WZ), (.05, .12, WH)), ("T", (WX, YW + .03, WZ + WH / 2 - .025), (WW, .12, .05)), ("U", (WX, YW + .03, WZ - WH / 2 + .03), (WW, .12, .06)), ("M", (WX, YW + .05, WZ), (.04, .05, WH)), ("S", (WX, YW - .03, WZ - WH / 2 - .005), (WW + .12, .20, .04))): C.box("ACV_window_" + nm, c, s, frame, .003)
    for i in range(7): z = WZ - WH / 2 + .12 + i * .135; C.cyl(f"ACV_window_bar{i}", (WX - WW / 2, YW + .08, z), (WX + WW / 2, YW + .08, z), .007, iron, 10)
    C.box("ACV_window_sky", (WX, YW + .9, WZ + .1), (3.4, .02, 3.0), emit("ACV_window_sky", "#7fd8c8" if SHOT == "VI_A" else "#bfd6d0", .30 if SHOT == "VI_A" else (1.25 if SHOT == "VI_G" else .70)), 0)
else: C.box("ACV_wall_B", (0, YW + .09, 1.6), (8, .18, 3.2), wall, 0)
C.box("ACV_wall_right", (2.7, .4, 1.6), (.1, 5, 3.2), wall, 0); C.box("ACV_wall_left", (-2.7, .4, 1.6), (.1, 5, 3.2), wall, 0); C.box("ACV_dado", (0, YW - .012, .52), (8, .024, 1.04), dado, 0) if not WIN or SHOT == "VIII_C" else None; C.box("ACV_dado_rail", (0, YW - .02, 1.05), (8, .04, .035), frame, .004) if SHOT in ("VIII_C", "XII_F") else None
def chair(x, y, yaw):      # a plain wooden office chair of the time, with a cane back
    R = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(yaw), 4, "Z"); W = lambda a, b, c: tuple(R @ V3((a, b, c))); z_ = math.radians(yaw); cane = grain(solid("ACV_chair_cane", "#8f8468", .8), 200, .5, .001)
    for s_ in (-1, 1): K.tube(f"ACV_chair_post{s_}", [W(s_ * .215, .22, 0), W(s_ * .215, .23, .45), W(s_ * .222, .27, .80), W(s_ * .228, .33, 1.06)], .017, chairm, 4, kind="NURBS"); C.cyl(f"ACV_chair_leg{s_}", W(s_ * .21, -.20, 0), W(s_ * .21, -.20, .44), .018, chairm, 12)
    C.box("ACV_chair_seat", W(0, 0, .455), (.47, .46, .035), chairm, .012, z_); C.box("ACV_chair_top", W(0, .325, 1.03), (.47, .028, .075), chairm, .012, z_); C.box("ACV_chair_low", W(0, .262, .72), (.44, .024, .045), chairm, .008, z_)
    for i in range(15): a = -.19 + i * .0272; C.cyl(f"ACV_cane_v{i}", W(a, .268, .735), W(a, .316, 1.0), .0021, cane, 6)
    for j in range(11): h = .75 + j * .0245; yy = .268 + (h - .735) / .265 * .048; C.cyl(f"ACV_cane_h{j}", W(-.205, yy, h), W(.205, yy, h), .0021, cane, 6)
def cabinet(x, y, w=.62, d=.5, h=1.32):
    C.box("ACV_cabinet", (x, y, h / 2), (w, d, h), steelc, .008)
    for i in range(4): z = .17 + i * .325; C.box(f"ACV_cabinet_d{i}", (x, y - d / 2 - .006, z), (w - .05, .014, .295), steelc, .005); C.box(f"ACV_cabinet_l{i}", (x, y - d / 2 - .016, z + .06), (.085, .006, .04), pages, .001); K.tube(f"ACV_cabinet_h{i}", [(x - .06, y - d / 2 - .012, z - .04), (x - .05, y - d / 2 - .04, z - .04), (x + .05, y - d / 2 - .04, z - .04), (x + .06, y - d / 2 - .012, z - .04)], .006, iron, 3)
log("room")
# ---------------------------------------------------------------- the lamp: a brass foot, a bent neck, a dome shade. The only warm light
def lamp(LX, LY, top, head, aim, on=1.0, power=8.5, spot=112):
    b_ = K.lathe("ACV_lamp_brass_foot", [(0, .034), (.016, .034), (.020, .050), (.016, .060), (.013, .062), (0, .062)], brass, 48); b_.location = (LX, LY, T); b2 = K.lathe("ACV_lamp_brass_base", [(0, .032), (.030, .030), (.074, .024), (.086, .017), (.090, .008), (.090, 0), (0, 0)], brass, 64); b2.location = (LX, LY, T); HEAD, AIM = V3(head), V3(aim); hd = (AIM - HEAD).normalized(); back = HEAD - hd * .078; K.tube("ACV_lamp_brass_neck", [(LX, LY, T + .05), (LX, LY, T + top * .55), (LX + (LX - HEAD.x) * .10, LY + (LY - HEAD.y) * .10, T + top * .90), (LX * .75 + back.x * .25, LY * .75 + back.y * .25, T + top + .055), tuple(back - hd * .03), tuple(back)], .0068, brass, 6, kind="NURBS"); q = hd.to_track_quat("Z", "Y").to_euler()
    sh = K.lathe("ACV_lampshade", [(0, -.082), (.017, -.082), (.021, -.076), (.023, -.046), (.040, -.036), (.068, -.012), (.088, .022), (.098, .058), (.100, .062)], lampm, 64); si = K.lathe("ACV_lampshade_in", [(.0988, .061), (.0865, .022), (.0665, -.010), (.038, -.033), (0, -.036)], lampin, 64)
    for o in (sh, si): o.location = HEAD; o.rotation_euler = q
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.024, segments=24, ring_count=14, location=HEAD + hd * .014); bo = bpy.context.object; bo.data.materials.append(bulb if on else solid("ACV_lamp_bulb_off", "#c9c8c2", .15)); bo.name = "ACV_lamp_bulb"; bo.visible_shadow = False
    s = K.lamp("ACV_lamp_spot", "SPOT", HEAD + hd * .02, power * on, SODIUM, AIM, spot_size=math.radians(spot), spot_blend=.55, shadow_soft_size=.024); s.visible_glossy = True; return s
teal, mor = 1.0, 0
if SHOT in ("VI_A", "VI_G"):
    day = SHOT == "VI_G"; lamp(.50, .32, .34, (.29, .19, T + .345), (-.12, .08, T), on=0.0 if day else 1.0, power=10.5); z = 0; r = random.Random(3); mags = [tex(f"ACV_cover_{k}", [f"cover_{k}"], .42) for k in range(3)]
    for i in range(17):      # the magazines
        t = r.uniform(.0042, .0068); a = 11 + r.gauss(0, 2.3); ox, oy = -.29 + r.gauss(0, .007), .17 + r.gauss(0, .007); C.box(f"ACV_mag_{i}", (ox, oy, T + z + t / 2), (.206, .276, t * .86), pages, .0008, math.radians(a)); o = sheet(f"ACV_mag_cover_{i}", ox, oy, .210, .280, a, mags[i % 3], z + t * .93, .0012, i, .0003); z += t
    # spectacles, folded open: 2 soft rims, a bridge, 2 arms
    gl = V3((.02, -.06, T)); Rg = Matrix.Translation(gl) @ Matrix.Rotation(math.radians(-17), 4, "Z"); rim = solid("ACV_spectacles_rim", "#1b1c1b", .22); lens = bpy.data.materials.new("ACV_spectacles_lens"); lens.use_nodes = True; N, L = lens.node_tree.nodes, lens.node_tree.links; N.clear(); ou = N.new("ShaderNodeOutputMaterial"); t_ = N.new("ShaderNodeBsdfTransparent"); g_ = N.new("ShaderNodeBsdfGlossy"); g_.inputs["Roughness"].default_value = .03; mx = N.new("ShaderNodeMixShader"); fr_ = N.new("ShaderNodeFresnel"); fr_.inputs[0].default_value = 1.5; L.new(fr_.outputs[0], mx.inputs[0]); L.new(t_.outputs[0], mx.inputs[1]); L.new(g_.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], ou.inputs[0])
    tl = math.radians(12); up = lambda a, h: Rg @ V3((a, -h * math.sin(tl), .0035 + h * math.cos(tl)))
    for s_ in (-1, 1):
        pr = []
        for k in range(48): t = k / 48 * 2 * math.pi; ca, sa = math.cos(t), math.sin(t); m_ = (abs(ca) ** 3.0 + abs(sa) ** 3.0) ** (-1 / 3.0); pr.append(tuple(up(s_ * .0345 + .0255 * ca * m_, .0205 + .0190 * sa * m_)))
        K.tube(f"ACV_spectacles_rim{s_}", pr, .0019, rim, 3, True); K.mesh(f"ACV_spectacles_lens{s_}", pr, [tuple(range(48))], lens, smooth=False); K.tube(f"ACV_spectacles_arm{s_}", [tuple(up(s_ * .060, .030)), tuple(Rg @ V3((s_ * .0640, .010, .0300))), tuple(Rg @ V3((s_ * .0625, .075, .0245))), tuple(Rg @ V3((s_ * .0600, .110, .0170))), tuple(Rg @ V3((s_ * .0570, .132, .0030)))], .0018, rim, 4, kind="NURBS")
    K.tube("ACV_spectacles_bridge", [tuple(up(-.0105, .026)), tuple(up(0, .031)), tuple(up(.0105, .026))], .0019, rim, 4, kind="NURBS")
    chair(.06, .74, 180 + (0 if day else 24)) if day else chair(.10, .98, 158); cabinet(1.18, 1.62); teal = 1.0 if not day else 0; mor = 1 if day else 0
    CAM = ((-.20, -1.42, T + .60), (.02, -1.22, T + .50), (.05, .20, T + .125), (.07, .18, T + .125), 40, (.0, .0, T + .03), 5.6) if not day else ((.02, -1.22, T + .50), (.02, -1.15, T + .48), (.07, .18, T + .125), (.07, .18, T + .125), 40, (.0, .0, T + .03), 5.6)
    if CLOSE: CAM = ((-.60, -.36, T + .27), (-.60, -.36, T + .27), (-.23, .15, T + .085), (-.23, .15, T + .085), 46, (-.30, .06, T + .10), 3.2)
if SHOT == "VIII_S18":      # the same kind of file, closed and tied: the case goes on
    lamp(.58, .46, .40, (.38, .34, T + .41), (.04, .08, T), power=11); FC, FR_ = V3((-.03, .10, 0)), Matrix.Rotation(math.radians(9), 3, "Z"); Rf = lambda a, b: FC + FR_ @ V3((a, b, 0)); C.box("ACV_file_board_0", (*Rf(0, 0).xy, T + .0015), (.262, .356, .003), board, .001, math.radians(9)); z = pile("ACV_file_page", *Rf(0, 0).xy, .235, .325, .003, 78, 9, .0024, (.0004, .0011), [pages], 7, .8); C.box("ACV_file_board_1", (*Rf(0, 0).xy, T + z + .0016), (.262, .356, .003), board, .001, math.radians(9.4)); z += .0035; r_ = .0017
    def wrap_(name, L_, along, off):      # 1 turn of cord round the file: up the side, over the top, down
        q = [(-L_ - .002, .001), (-L_ - .0024, z * .5), (-L_ - .001, z - .001), (-L_ + .003, z + .0012), (-L_ * .5, z + .0016), (0, z + .0022), (L_ * .5, z + .0016), (L_ - .003, z + .0012), (L_ + .001, z - .001), (L_ + .0024, z * .5), (L_ + .002, .001)]; K.tube(name, [(*(Rf(a, off) if along else Rf(off, a)).xy, T + h) for a, h in q], r_, cord, 5)
    wrap_("ACV_string_w", .131, True, .012); wrap_("ACV_string_l", .178, False, -.004); k0 = Rf(-.004, .012); zk = T + z + .004; bpy.ops.mesh.primitive_uv_sphere_add(radius=.0044, segments=20, ring_count=12, location=(k0.x, k0.y, zk)); kn = bpy.context.object; kn.name = "ACV_string_knot"; kn.scale = (1.25, .9, .75); kn.data.materials.append(cord)
    for nm, pts in (("loop1", ((0, 0, 0), (.020, .016, .006), (.044, .030, .009), (.058, .018, .006), (.046, .002, .002), (.022, -.002, .002), (0, 0, 0))), ("loop2", ((0, 0, 0), (-.018, .018, .006), (-.040, .036, .008), (-.057, .028, .005), (-.050, .010, .002), (-.024, .001, .002), (0, 0, 0))), ("end1", ((0, 0, 0), (.014, -.018, .003), (.022, -.044, .001), (.040, -.062, .001), (.046, -.088, .001))), ("end2", ((0, 0, 0), (-.012, -.020, .003), (-.026, -.038, .001), (-.026, -.066, .001), (-.042, -.080, .001)))): K.tube("ACV_string_" + nm, [(*(k0 + FR_ @ V3((a, b, 0))).xy, zk - .0015 + h) for a, b, h in pts], r_ * .92, cord, 6, kind="NURBS")
    pile("ACV_loose", -.46, .40, .222, .310, 0, 9, 24, .004, (.0004, .0009), [pages], 12, 4)
    CAM = ((-.10, -.62, T + .43), (-.10, -.62, T + .43), (.015, .10, T + .012), (.015, .10, T + .012), 40, (-.03, .03, T + z), 4.5)
if SHOT == "BOOK":      # 1 thick book, plain cloth, no title, no name
    lamp(.62, .44, .40, (.42, .32, T + .41), (.05, .07, T), power=11.5); cloth = grain(solid("ACV_book_cloth", "#7f6848", .80), 1500, .42, .0005); BC, a0 = V3((.0, .07, 0)), math.radians(-14); RB = Matrix.Rotation(a0, 4, "Z"); W_, H_, D_ = .158, .238, .040; at_ = lambda x, y, z_: BC + RB @ V3((x, y, 0)) + V3((0, 0, T + z_))
    for i, z_ in ((0, .0016), (1, D_ - .0016)): C.box(f"ACV_book_board{i}", tuple(at_(.004, 0, z_)), (W_, H_, .0032), cloth, .0011, a0)
    C.box("ACV_book_page", tuple(at_(.001, 0, D_ / 2)), (W_ - .006, H_ - .008, D_ - .0066), pages, .0006, a0); n_ = 22; out = [(-(math.sin(math.pi * i / n_) * .0095) - W_ / 2 + .004, D_ / 2 - math.cos(math.pi * i / n_) * D_ / 2) for i in range(n_ + 1)]; inn = [(x + .0028, D_ / 2 + (q - D_ / 2) * .90) for x, q in out][::-1]; V = [tuple(at_(x, s_ * H_ / 2, q)) for s_ in (-1, 1) for x, q in out + inn]; N_ = len(out + inn); K.mesh("ACV_book_spine", V, [(i, (i + 1) % N_, N_ + (i + 1) % N_, N_ + i) for i in range(N_)] + [tuple(range(N_))[::-1], tuple(range(N_, 2 * N_))], cloth, smooth=True)
    for s_ in (-1, 1): K.tube(f"ACV_book_band{s_}", [tuple(at_(x, s_ * (H_ / 2 - .001), q)) for x, q in [(a - .0008, b) for a, b in out[2:-2]]], .0014, solid("ACV_book_headband", "#c9bfa4", .7), 4)
    for i in (0, 1): K.tube(f"ACV_book_groove{i}", [tuple(at_(-W_ / 2 + .0135, y, (.0001, D_ - .0001)[i])) for y in (-H_ / 2 + .001, 0, H_ / 2 - .001)], .0011, solid("ACV_book_groove", "#4a3b28", .9), 4)
    CAM = ((.02, -.66, T + .36), (.02, -.66, T + .36), (.02, .09, T + .020), (.02, .09, T + .020), 42, (-.01, .0, T + .03), 4.5)
if SHOT == "VIII_A":
    lamp(.56, .47, .40, (.36, .36, T + .40), (.05, .06, T), power=11); z = .003; C.box("ACV_file_board_0", (-.30, .40, T + .0015), (.262, .356, .003), board, .001, math.radians(14)); z = pile("ACV_file_page", -.30, .40, .235, .325, .003, 46, 14, .0022, (.0004, .0011), [pages], 7, .8); C.box("ACV_file_board_1", (-.298, .402, T + z + .0016), (.262, .356, .003), board, .001, math.radians(15)); z += .0035
    zt = T + z + .0022; Rf = lambda a, b: V3((-.298, .402, 0)) + Matrix.Rotation(math.radians(15), 3, "Z") @ V3((a, b, 0))
    for nm, pts in (("a", ((-.16, .03, .0025), (-.133, .035, .012), (-.131, .036, z), (-.10, .03, None), (-.04, .055, None), (.02, .035, None), (.06, .06, None), (.045, .10, None), (.0, .09, None))), ("b", ((.03, -.21, .0025), (.02, -.182, .012), (.02, -.179, z), (.018, -.14, None), (-.01, -.09, None), (.03, -.05, None), (.085, -.06, None), (.128, -.04, None), (.1345, -.035, z), (.137, -.03, .012), (.17, -.045, .0025), (.21, -.02, .0025), (.24, -.05, .0025)))): K.tube("ACV_string_" + nm, [(*Rf(a, b).xy, zt if h is None else T + h) for a, b, h in pts], .0016, cord, 6, kind="NURBS")      # the string, loose
    PICK = [int(q) for q in os.environ.get("SLIPS", "0,1,2,3").split(",")]; POS = ((-.165, .045, 2.2), (.165, .062, -1.6), (.004, -.100, 1.9)) if len(PICK) == 3 else ((-.165, .045, 2.2), (.165, .062, -1.6), (-.155, -.105, -1.2), (.170, -.092, 2.6))      # SLIPS=0,1,3: only 16, 40 and 20 crore, for the 1:20 version
    for i, ((x, y, a), q) in enumerate(zip(POS, PICK)):
        o = sheet(f"ACV_slip_{i}", x, y, .270, .083, a, tex(f"ACV_slip_{i}", [f"slip_{q}"]), .0009 + i * .0003, .0035, i, .0003); f0 = 3 + i * 24
        for f, (dx, dy, dz, dr) in ((1, (.95, -.62, .012, -38)), (f0, (.95, -.62, .012, -38)), (f0 + 16, (0, 0, 0, 0))):      # dealt from the right, it slides and comes to rest
            o.location = (x + dx, y + dy, T + .0009 + i * .0003 + dz); o.rotation_euler.z = math.radians(a + dr); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        for c in W3.curves(o.animation_data.action):
            for k in c.keyframe_points: k.interpolation = "QUART"; k.easing = "EASE_OUT"
    CAM = ((.0, -.50, T + .60), (.0, -.50, T + .60), (.0, .055, T), (.0, .055, T), 38, (0, .0, T), 8.0)
if SHOT == "VIII_B":
    s = lamp(.60, .50, .40, (.40, .38, T + .42), (.1, .1, T), power=2.0); sheet("ACV_form", .0, .02, .300, .424, -4, tex("ACV_form", ["form_no"]), .0078, .004, 3); pile("ACV_file_page", .004, .022, .300, .424, 0, 6, -3.2, .002, (.0006, .001), [pages], 4, .9); lm = K.lamp("ACV_lamp_move", "SPOT", (-.10, .36, T + .46), 9.0, SODIUM, (.05, .16, T), spot_size=math.radians(46), spot_blend=.85, shadow_soft_size=.03)
    for f, y in ((1, .17), (FRAMES, -.17)): tg = V3((.055, y, T)); lm.location = (.02, y + .22, T + .50); lm.rotation_euler = (tg - lm.location).to_track_quat("-Z", "Y").to_euler(); lm.keyframe_insert("location", frame=f); lm.keyframe_insert("rotation_euler", frame=f)
    CAM = ((-.10, -.34, T + .36), (-.06, -.40, T + .33), (.045, .10, T), (.045, -.045, T), 40, (.06, .05, T), 5.6)
if SHOT == "VIII_C":
    lamp(.52, .36, .36, (.33, .22, T + .36), (.06, .02, T), power=9.5); rub = photo_grey("ACV_stamp_wood", "dark_wooden_planks", "#3a2a1e", "#7a5a40", (.25, .45), 5, nstr=.2); R = lambda x, y, a: Matrix.Translation((x, y, T)) @ Matrix.Rotation(math.radians(a), 4, "Z")
    hdl = K.lathe("ACV_stamp_wood_handle", [(0, .092), (.010, .090), (.0155, .082), (.0165, .072), (.012, .060), (.0085, .050), (.0085, .040), (.013, .032), (.014, .024), (0, .024)], rub, 40); hdl.location = (-.23, .15, T); C.box("ACV_stamp_wood_block", (-.23, .15, T + .0155), (.070, .034, .019), rub, .003, math.radians(24)); C.box("ACV_stamp_rubber", (-.23, .15, T + .003), (.066, .030, .006), solid("ACV_stamp_rubber", "#3b2b2b", .8), .001, math.radians(24))
    tin = grain(solid("ACV_inkpad_tin", "#3f4a4c", .35, metal=.7), 500, .1, .0002); C.box("ACV_inkpad_tin", (-.045, .205, T + .007), (.118, .078, .014), tin, .004, math.radians(-9)); C.box("ACV_inkpad_felt", (-.045, .205, T + .0145), (.102, .062, .003), grain(solid("ACV_inkpad_felt", "#191b26", .75), 900, .5, .0006), .002, math.radians(-9)); lid = C.box("ACV_inkpad_lid", (0, 0, .039), (.118, .010, .078), tin, .004); lid.location = R(-.045, .205, -9) @ V3((0, .050, .046)); lid.rotation_euler = (math.radians(-20), 0, math.radians(-9))
    rec = tex("ACV_receipt", ["receipt"]); nu, nv = 40, 16      # the receipt book, open: 2 halves that bow up to the spine
    for s_ in (-1, 1):
        V, F_ = [], []; hh = lambda u: .003 + .013 * math.sin(math.pi * min(1, u * .92 + .06)) ** .8 * (1 - u * .35)
        for j in range(nv + 1):
            for i in range(nu + 1): u = i / nu; V.append((s_ * u * .205, (j / nv - .5) * .150, hh(u)))
        F_ = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i)[::s_] for j in range(nv) for i in range(nu)]; o = K.mesh(f"ACV_receipt_{s_}", V, F_, rec); uv = o.data.uv_layers.new(name="UVMap")
        for p in o.data.polygons:
            for lp in p.loop_indices: k = o.data.loops[lp].vertex_index; u = (k % (nu + 1)) / nu; uv.data[lp].uv = ((u if s_ > 0 else 1 - u), (k // (nu + 1)) / nv)
        so = o.modifiers.new("t", "SOLIDIFY"); so.thickness = .0095; so.offset = -1; so.use_rim = True; o.matrix_world = R(-.10, -.055, 8); so.material_offset = 0
    C.box("ACV_receipt_cover", (-.10, -.055, T + .0012), (.420, .156, .0022), board, .001, math.radians(8))
    for n, x, y, a, ph in (("100", .245, -.085, -12, .0), ("50", .300, .015, 19, 1.2)):      # folded once, it doesn't lie quite flat any more
        w, h = (.150, .070) if n == "100" else (.143, .070); V, F_ = [], []; nu2, nv2 = 60, 10
        for j in range(nv2 + 1):
            for i in range(nu2 + 1): u = i / nu2 * 2 - 1; V.append((u * w / 2, (j / nv2 - .5) * h, .0006 + .0150 * math.exp(-abs(u) / .42) * (1 - .35 * abs(u)) + .0016 * math.sin(u * 5 + ph)))
        F_ = [(j * (nu2 + 1) + i, j * (nu2 + 1) + i + 1, (j + 1) * (nu2 + 1) + i + 1, (j + 1) * (nu2 + 1) + i) for j in range(nv2) for i in range(nu2)]; o = K.mesh(f"ACV_note_{n}", V, F_, tex(f"ACV_note_{n}", [f"note_{n}"], .62)); uv = o.data.uv_layers.new(name="UVMap")
        for p in o.data.polygons:
            for lp in p.loop_indices: k = o.data.loops[lp].vertex_index; uv.data[lp].uv = ((k % (nu2 + 1)) / nu2, (k // (nu2 + 1)) / nv2)
        o.matrix_world = R(x, y, a)
    chair(-.05, .92, 172); teal = .55; mor = .30
    CAM = ((-.20, -.92, T + .47), (.03, -.76, T + .41), (-.02, .05, T + .02), (.03, .03, T + .01), 40, (.0, -.02, T + .01), 5.6)
if SHOT == "VIII_G":
    s = lamp(.60, .50, .40, (.37, .37, T + .42), (.04, .10, T), power=11); lm = tex("ACV_list", ["list_0", "list_1", "list_2"]); sheet("ACV_list", 0, .02, .300, .424, 3, lm, .0098, .004, 5); pile("ACV_file_page", 0, .02, .300, .424, 0, 7, 2.4, .002, (.0006, .0011), [pages], 9, .9)
    for n, a, b in (("mix1", 1, 24), ("mix2", 25, 48)):
        s_ = lm.node_tree.nodes[n].inputs[0]
        for f, v in ((a, 0), (b, 1)): s_.default_value = v; s_.keyframe_insert("default_value", frame=f)
    for f, v in ((50, 1), (53, .55), (55, .72), (60, .10), (66, 0)): s.data.energy = 11 * v; s.data.keyframe_insert("energy", frame=f)      # the lamp dips, comes back once, is gone
    be = next(n for n in bulb.node_tree.nodes if n.type == "EMISSION").inputs["Strength"]
    for f, v in ((50, 1), (53, .55), (55, .72), (60, .10), (66, 0)): be.default_value = 26 * v; be.keyframe_insert("default_value", frame=f)
    CAM = ((-.05, -.32, T + .36), (-.05, -.32, T + .36), (.0, .115, T), (.0, .115, T), 40, (.0, .13, T), 5.6)
if SHOT == "XII_F":
    lamp(0, .40, .40, (0, .245, T + .420), (0, .10, T), power=13, spot=124); H_ = {}
    for s_ in (-1, 1): H_[s_] = pile(f"ACV_stack{s_}", s_ * .315, .12, .222, .310, 0, 120, s_ * 2.0, .0019, (.0009, .0018), [pages], 11, .85); o = sheet(f"ACV_stack_top{s_}", s_ * .315, .12, .222, .310, s_ * 2.0, pages, H_[s_] + .0005, .0025, 4 + s_)
    log("stacks", {k: round(v, 4) for k, v in H_.items()}); CAM = ((0, -1.62, T + .37), (0, -1.36, T + .33), (0, .2, T + .195), (0, .2, T + .195), 42, (0, .0, T + .1), 5.6)
if SHOT == "VIII_C":      # the clock on the wall: the end of the day, about 10 past 5
    cl = K.lathe("ACV_clock_face", [(0, .012), (.142, .012), (.142, 0), (0, 0)], solid("ACV_clock_face", "#b9b8b0", .6), 64); rg = K.lathe("ACV_clock_ring", [(.140, 0), (.140, .024), (.150, .030), (.160, .024), (.162, 0)], iron, 64); [setattr(o, "location", (.42, YW - .002, 1.72)) or setattr(o, "rotation_euler", (math.radians(90), 0, 0)) for o in (cl, rg)]
    for ln, wd, h in ((.082, .010, (5 + 10 / 60) / 12), (.118, .007, 10 / 60)): a = math.pi / 2 - h * 2 * math.pi; C.cyl(f"ACV_clock_hand{ln}", (.42, YW - .020, 1.72), (.42 + ln * math.cos(a), YW - .020, 1.72 + ln * math.sin(a)), wd / 2, iron, 8)
    for i in range(12): a = i * math.pi / 6; C.cyl(f"ACV_clock_tick{i}", (.42 + .118 * math.cos(a), YW - .016, 1.72 + .118 * math.sin(a)), (.42 + .132 * math.cos(a), YW - .016, 1.72 + .132 * math.sin(a)), .0025, iron, 6)
log("props")
# ---------------------------------------------------------------- light: teal night in the room, pale morning in VI_G
if WIN:
    a_ = K.lamp("ACV_window_moon", "AREA", (WX - .1, YW + .5, WZ + .5), 34 * (teal if not mor else 1.15), CYAN if SHOT == "VI_A" else (.80, .95, .92), (.1, .2, T), shape="RECTANGLE", size=1.0, size_y=.95); a_.visible_camera = False
    if SHOT == "VI_G": a_.data.energy = 95
else: a_ = K.lamp("ACV_window_moon", "AREA", (-1.7, .9, 2.1), 13 * E("TEAL", "1"), CYAN, (0, .1, T), shape="RECTANGLE", size=.9, size_y=.7); a_.visible_camera = False; a_.visible_glossy = SHOT != "XII_F"
if SHOT == "XII_F": a_.location = (0, 1.5, 2.6); a_.rotation_euler = (V3((0, .1, T)) - a_.location).to_track_quat("-Z", "Y").to_euler(); a_.data.energy = 7      # from the middle too: neither side gets more light
f_ = K.lamp("ACV_window_fill", "AREA", (-1.3 if SHOT != "XII_F" else 0, -1.3, 2.2), E("FILL", "2.0") * {"VI_G": 3.5, "XII_F": 3.2, "VIII_C": 2.6, "VI_A": 1.7}.get(SHOT, 1), MOON, (0, .3, T), shape="DISK", size=1.6); f_.visible_glossy = False
C.light("night", key_energy=0.0, world_strength=E("WORLD", ".30") * (2.2 if SHOT == "VI_G" else 1)); bpy.data.objects["ACV_key"].hide_render = True
SUB = {"VIII_S18": ["ACV_file", "ACV_string"], "BOOK": ["ACV_book"], "VI_A": ["ACV_mag", "ACV_cover"], "VI_G": [], "VIII_A": ["ACV_slip"], "VIII_B": ["ACV_form"], "VIII_C": ["ACV_note", "ACV_receipt"], "VIII_G": ["ACV_list"], "XII_F": ["ACV_stack", "ACV_page"]}[SHOT]
log("recolour", RC.recolour(subjects=SUB, warm=["ACV_lamp_spot", "ACV_lamp_move", "ACV_lamp_brass"], warm_emit=["ACV_lamp_bulb"], keep=["ACV_window", "ACV_beam_haze", "ACV_spectacles_lens", "ACV_slip", "ACV_form", "ACV_list", "ACV_note", "ACV_receipt", "ACV_cover", "ACV_page", "ACV_string"] + (["ACV_book", "ACV_file"] if SHOT in ("BOOK", "VIII_S18") else [])))
C.camera_move("cam", *CAM[:5], focus=CAM[5], fstop=CAM[6], frames=FRAMES); bpy.data.cameras["cam"].clip_start = .02; sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; sc.render.use_motion_blur = SHOT == "VIII_A"; sc.render.motion_blur_shutter = .4
K.finish(OUTB, None if os.environ.get("FIG_NOSTILL") else STILL, SMP, FR or "1", E("EXP", "1.0"), log)
