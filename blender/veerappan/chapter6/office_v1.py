"""Chapters VI and VIII: a government office full of tied files (PC, 26 Dec 2026). SHOT picks the picture:
  OFFICE   VI S23    through the window with its lattice shutters into a room of paper, 1 hanging lamp
  OSHUT    VI S29    the same window from outside: the 2 shutters swing closed, lines of light are left
  SHELF    VIII S30  along a shelf of tied files, then a gap: the one we couldn't find
Nobody, no names, no numbers, no signs on any file.
The window wall runs along x at y = 0, we stand at -y, the room is at +y.
  SHOT=OFFICE FB1_RES=1920x1080 blender -b --factory-startup -y --python office_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
SHOT = os.environ.get("SHOT", "OFFICE"); os.environ.setdefault("FB1_FRAMES", {"OSHUT": "240"}.get(SHOT, "384")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit6 import *
ARGS = K.args(); log = lambda *a: print("[office]", *a, flush=True); random.seed(12); C.reset(); M = P.materials(); rs = random.Random(12); P.R.seed(12)
WX0, WX1, WZ0, WZ1 = -.66, .66, .98, 2.34; RW, RD, RH = 2.7, 4.9, 3.3
out_ = Q.photo_grey("ACV_of_outwall", "painted_plaster_wall", "#4d534f", "#868b83", (.8, .96), .55, nstr=.6); Q.rain(out_, amt=.45, wide=.5, speck=.14); in_ = Q.photo_grey("ACV_of_inwall", "beige_wall_001", "#7b776a", "#aaa695", (.85, .97), .6, nstr=.5); floor = Q.photo_grey("ACV_of_floor", "concrete_floor_worn_001", "#3a3a35", "#6d6c63", (.35, .7), .6, nstr=.4)
wx, wy, wz = (Y.grain_wood(f"ACV_of_wood_{a}", "#2a251e", "#66594a", a, rough=(.4, .7)) for a in "xyz"); sx_, sy_, sz_ = (Y.grain_wood(f"ACV_of_shutter_{a}", "#27433f", "#5d807a", a, rough=(.5, .8)) for a in "xyz"); iron = solid("ACV_of_iron", "#1d2222", .5, .5)
B_ = lambda n, it, m, r=.005: Y.boxes("ACV_of_" + n, it, m, r)
# ---------------------------------------------------------------- the room and its window
Y.wall("ACV_of_outwall", -9, 9, -.02, -.2, 5.2, .16, [(WX0, WX1, WZ0, WZ1)], out_); Y.wall("ACV_of_inwall", -RW, RW, .14, -.1, RH, .14, [(WX0, WX1, WZ0, WZ1)], in_); B_("walls", [((s * (RW + .1), RD / 2 + .2, RH / 2), (.2, RD + .4, RH)) for s in (-1, 1)] + [((0, RD + .32, RH / 2), (2 * RW + .4, .2, RH))], in_, 0); B_("floor", [((0, RD / 2 + .1, -.05), (2 * RW, RD + .4, .1))], floor, 0); B_("ceil", [((0, RD / 2 + .1, RH + .05), (2 * RW + .2, RD + .5, .1))], in_, 0); B_("beam", [((0, y, RH - .09), (2 * RW, .13, .18)) for y in (1.2, 2.5, 3.8)], wx, .006)
B_("plinth", [((0, -.09, .20), (18, .10, .62))], Q.photo_grey("ACV_of_plinth", "concrete_wall_008", "#363b39", "#666b66", (.8, .95), .5, nstr=.9), .01); B_("frame", [((x, .06, (WZ0 + WZ1) / 2), (.075, .30, WZ1 - WZ0)) for x in (WX0 + .02, WX1 - .02)] + [((0, .06, z), (WX1 - WX0, .30, .075)) for z in (WZ1 - .02,)] + [((0, -.04, WZ0 - .02), (WX1 - WX0 + .26, .34, .07))], wz, .006)
hood = B_("hood", [((0, -.40, WZ1 + .30), (WX1 - WX0 + .7, .82, .07))], out_, .008)
def leaf_(s):      # 1 lattice shutter: a frame, 13 slats on edge, a middle rail; its hinge at x = 0
    w, h = (WX1 - WX0) / 2 - .012, WZ1 - WZ0 - .05; e = bpy.data.objects.new(f"ACV_of_leaf{s}", None); C.col().objects.link(e); d = -s; it = [((d * .032, 0, h / 2), (.064, .034, h)), ((d * (w - .032), 0, h / 2), (.064, .034, h))]; a = Y.boxes(f"ACV_of_shutter_st{s}", it, sz_, .004); b = Y.boxes(f"ACV_of_shutter_rl{s}", [((d * w / 2, 0, z), (w - .12, .034, .075)) for z in (.038, h / 2, h - .038)], sx_, .004); V, F = [], []
    n = 22
    for i in range(n):
        z = .10 + (h - .20) * (i + .5) / n
        if abs(z - h / 2) < .055: continue
        t = math.radians(E("SLAT", "61")); k = len(V)
        for x in (d * .062, d * (w - .062)):
            for u, v in ((-.021, -.0035), (.021, -.0035), (.021, .0035), (-.021, .0035)): V.append((x, u * math.cos(t) - v * math.sin(t), z + (u * math.sin(t) + v * math.cos(t)) * -1))
        F += [(k, k + 1, k + 5, k + 4), (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 6), (k + 3, k, k + 4, k + 7), (k, k + 3, k + 2, k + 1), (k + 4, k + 5, k + 6, k + 7)]
    c = K.mesh(f"ACV_of_shutter_sl{s}", V, F, sx_, smooth=False); q = K.tube(f"ACV_of_ring{s}", [(d * (w - .034) + .022 * math.cos(t_), -.024, h * .44 + .022 * math.sin(t_)) for t_ in np.linspace(0, 6.283, 20)[:-1]], .0032, iron, 3, True)
    for o in (a, b, c, q): o.parent = e
    e.location = (s * (WX1 - .012), -.105, WZ0 + .025); e.rotation_mode = "XYZ"; return e
leaves_ = {s: leaf_(s) for s in (-1, 1)}; OPEN = {-1: math.radians(-E("OPL", "118")), 1: math.radians(E("OPR", "104"))}
for s, e in leaves_.items():
    e.rotation_euler.z = OPEN[s]
    if SHOT == "OSHUT":
        f0, f1 = (int(E("S0", "48")) + (16 if s > 0 else 0)), int(E("S1", "134")) + (12 if s > 0 else 0)
        for f in range(1, FRAMES + 1): u = min(1, max(0, (f - f0) / (f1 - f0))); u = u * u * (3 - 2 * u) if u < 1 else 1 - .018 * math.sin((f - f1) * .55) * math.exp(-(f - f1) / 6) * (f - f1 < 26); e.rotation_euler.z = OPEN[s] * (1 - u); e.keyframe_insert("rotation_euler", frame=f)
log("window")
# ---------------------------------------------------------------- files: boards, a block of paper, a tape. 9 originals, hundreds of copies that share them
CV = [grain(solid(f"ACV_file_cover{i}", c, .82), 320, .35, .0005) for i, c in enumerate(("#8a7452", "#6d6a5e", "#7a4f3c", "#5b6b66", "#9a8a68"))]; tape = grain(solid("ACV_file_tape", "#c9bfa4", .9), 1500, .5, .0003); tag = solid("ACV_file_tag", "#cfc8b4", .9)
def paper_edge():
    m = bpy.data.materials.new("ACV_file_paper"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; B = N["Principled BSDF"]; B.inputs["Roughness"].default_value = .92; tc = N.new("ShaderNodeTexCoord"); oi = N.new("ShaderNodeObjectInfo"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (5, 5, 900); ad = N.new("ShaderNodeVectorMath"); cb = N.new("ShaderNodeCombineXYZ"); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 40; L.new(oi.outputs["Random"], mu.inputs[0]); [L.new(mu.outputs[0], cb.inputs[i]) for i in range(3)]; L.new(tc.outputs["Object"], ad.inputs[0]); L.new(cb.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], mp.inputs[0]); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1; n.inputs["Detail"].default_value = 3; L.new(mp.outputs[0], n.inputs["Vector"]); r = N.new("ShaderNodeValToRGB"); e = r.color_ramp; e.elements[0].position = .33; e.elements[0].color = (*lin("#5b513c"), 1); e.elements[1].position = .66; e.elements[1].color = (*lin("#d8cfb6"), 1); L.new(n.outputs[0], r.inputs[0]); hs = N.new("ShaderNodeHueSaturation"); mr = N.new("ShaderNodeMapRange"); mr.inputs[3].default_value = .55; mr.inputs[4].default_value = 1.1; L.new(oi.outputs["Random"], mr.inputs[0]); L.new(mr.outputs[0], hs.inputs["Value"]); L.new(r.outputs[0], hs.inputs["Color"]); L.new(hs.outputs[0], B.inputs["Base Color"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .7; bp.inputs["Distance"].default_value = .0012; L.new(n.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], B.inputs["Normal"]); return m
PAP = paper_edge()
def file_mesh(i):      # lies flat, front = -y, 0 at the bottom middle
    r = random.Random(40 + i); w, d, t = r.uniform(.33, .36), r.uniform(.235, .255), (.024, .034, .045, .058, .072, .030, .050, .040, .064)[i]; V, F, mi = [], [], []
    def bx(c, s, m, yaw=0.0, sk=(0, 0)):
        k = len(V); ca, sa = math.cos(yaw), math.sin(yaw)
        for sz in (-1, 1):
            for sy in (-1, 1):
                for sx in (-1, 1): x, y = sx * s[0] / 2 + sk[0] * sz, sy * s[1] / 2 + sk[1] * sz; V.append((c[0] + x * ca - y * sa, c[1] + x * sa + y * ca, c[2] + sz * s[2] / 2))
        F.extend(tuple(k + j for j in f) for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5))); mi.extend([m] * 6)
    n = max(2, int(t / .012)); z = .0024; tt = (t - .0048) / n; bx((0, 0, .0012), (w, d, .0024), 0)
    for k in range(n): bx((r.gauss(0, .0035), r.gauss(0, .004) + .006, z + tt / 2), (w - .022 + r.uniform(-.012, .004), d - .018 + r.uniform(-.010, .004), tt * .97), 1, r.gauss(0, .010)); z += tt
    bx((r.gauss(0, .002), r.gauss(0, .003), z + .0012), (w, d, .0024), 0, r.gauss(0, .012)); z += .0024; x0 = r.uniform(-.02, .02); bx((x0, -d / 2 - .0012, z / 2), (.013, .0016, z + .003), 2); bx((x0, 0, z + .0008), (.013, d + .002, .0014), 2); zc = z * r.uniform(.42, .60)
    def ribbon(pts, wd):      # a bent piece of tape: pts = [(x, y, z)], as wide as wd along y's outside
        k = len(V)
        for (px, py, pz) in pts: V.append((px, py - wd / 2, pz)); V.append((px, py + wd / 2, pz))
        for q in range(len(pts) - 1): F.append((k + 2 * q, k + 2 * q + 1, k + 2 * q + 3, k + 2 * q + 2)); mi.append(2)
    for sg in (-1, 1):
        a_ = sg * r.uniform(.1, .55); L_ = r.uniform(.016, .023); lp = []
        for q in range(13): u = q / 12 * 2 * math.pi; lx, lz = L_ * (1 - math.cos(u)) / 2 * 1.0, .0052 * math.sin(u) * (1 + .5 * math.sin(u / 2)); lp.append((x0 + sg * (lx * math.cos(a_) - lz * math.sin(a_) * sg), -d / 2 - .0065, zc + lx * math.sin(a_) * sg * .8 + lz * math.cos(a_)))
        ribbon(lp, .009); t2 = r.uniform(.018, .034); ribbon([(x0 + sg * .002, -d / 2 - .004, zc), (x0 + sg * (.006 + .2 * t2), -d / 2 - .007, zc - t2 * .5), (x0 + sg * (.004 + .35 * t2), -d / 2 - .005, zc - t2)], .0075)
    bx((x0, -d / 2 - .0045, zc), (.009, .007, .008), 2, .2)
    if i % 3 == 1: bx((w * .30, -d / 2 - .004, z * .42), (.040, .0008, .055), 3, 0, (.0, .003))
    me = bpy.data.meshes.new(f"ACV_file_{i}"); me.from_pydata(V, [], F); [me.materials.append(q) for q in (CV[i % 5], PAP, tape, tag)]; me.polygons.foreach_set("material_index", mi); me.update(); return me, z
FM = [file_mesh(i) for i in range(9)]
CVA = CV + [PAP, tape, tag]; CVS = [m.copy() for m in CVA]; FMS = [me.copy() for me, _ in FM]      # OFFICE: the files on the shelves without gloss, or the lamp mirrors itself in the edges of their paper as white spots (27 Dec, seen only at full size)
for c_ in FMS:
    for i_, m_ in enumerate(c_.materials):
        if m_ in CVA: c_.materials[i_] = CVS[CVA.index(m_)]
dull = lambda: [setattr(m.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"], "default_value", 0.0) for m in CVS]
def put_file(k, M_, shelf=False): o = bpy.data.objects.new("ACV_file", FMS[k] if shelf and SHOT == "OFFICE" else FM[k][0]); C.col().objects.link(o); o.matrix_world = M_; return o
def rack(nm, M_, w, h, d=.34, ns=6, bays=2, gap=None, seed=1, fill=.93):
    """a wooden rack full of tied files. M_: x right, -y out of the wall. gap = (bay, shelf, place in the bay): there nothing lies"""
    r = random.Random(seed); bw = w / bays; o = Y.boxes(nm + "_up", [((-w / 2 + bw * i, -d / 2, h / 2), (.045, d, h)) for i in range(bays + 1)], wz, .004); o.matrix_world = M_; sh = (h - .10) / ns; o = Y.boxes(nm + "_sh", [((0, -d / 2, .06 + sh * i), (w, d + .01, .028)) for i in range(ns + 1)], wx, .004); o.matrix_world = M_
    for b in range(bays):
        for s in range(ns):
            z0 = .06 + sh * s + .014; free = sh - .045; n = max(1, int((bw - .05) / .375)); step = (bw - .05) / n
            for i in range(n):
                x = -w / 2 + bw * b + .025 + step * (i + .5)
                if gap == (b, s, i): continue
                if r.random() > fill: top = free * r.uniform(.15, .45)
                else: top = free * r.uniform(.68, .98)
                z = 0
                while True:
                    k = r.randrange(9); t = FM[k][1]
                    if z + t > top: break
                    put_file(k, M_ @ Matrix.Translation((x + r.gauss(0, .006), -d / 2 - .018 + r.gauss(0, .012), z0 + z)) @ Matrix.Rotation(r.gauss(0, .035), 4, "Z"), True); z += t + .0006
back = at(0, RD + .20, 0, 0); G_ = (1, 3, 1); rack("ACV_of_rackb", back, 5.2, 2.75, bays=4, gap=(2, 3, 1) if SHOT == "SHELF" else None, seed=3, fill=.97 if SHOT == "SHELF" else .93)
for s in (-1, 1): rack(f"ACV_of_racks{s}", at(s * (RW - .01), 2.55, 0, -s * math.pi / 2), 3.3, 2.75, bays=3, seed=5 + s)
if SHOT == "OFFICE":      # a table under the lamp with 3 low stacks, so the way in has something close
    Y.boxes("ACV_of_table", [((.10, 2.75, .74), (1.5, .85, .04))], wx, .006); Y.boxes("ACV_of_tablelegs", [((.10 + sx * .68, 2.75 + sy * .36, .36), (.06, .06, .72)) for sx in (-1, 1) for sy in (-1, 1)], wz, .005)
    for x, y, n, a in ((-.38, 2.85, 7, .10), (.55, 2.95, 4, -.16), (.18, 2.62, 1, .3)):
        z = .761
        for j in range(n): k = rs.randrange(9); put_file(k, Matrix.Translation((x + rs.gauss(0, .008), y + rs.gauss(0, .008), z)) @ Matrix.Rotation(a + rs.gauss(0, .06), 4, "Z")); z += FM[k][1] + .0006
log("files", sum(o.name.startswith("ACV_file") for o in bpy.data.objects))
# ---------------------------------------------------------------- the lamp under the ceiling: an enamel shade on a cord
LX, LY, LZ = {"SHELF": (.62, 3.72, 2.46)}.get(SHOT, (.08, 2.62, 2.12)); sh = K.lathe("ACV_of_shade", [(.030, .115), (.034, .085), (.070, .070), (.150, .020), (.172, -.004), (.170, -.006), (.146, .014), (.066, .062), (.030, .076)], solid("ACV_of_enamel", "#2f4a45", .22), 48); sh.location = (LX, LY, LZ); bulb("ACV_bulb", (LX, LY, LZ - .006), E("BULB", {"SHELF": "52"}.get(SHOT, "62")), r=.030, strength=30, cord=RH - LZ, soft=.035)
# light outside: a late dusk on the wall, weaker than the lamp
C.light("night", key_energy=E("KEY", {"SHELF": ".0"}.get(SHOT, ".55")), key_rot=(48, 0, -28), world_strength=E("WORLD", ".16"), haze=((0, RD / 2, RH / 2), (2 * RW - .05, RD - .05, RH - .05), E("HAZE", ".016")))
if SHOT != "SHELF":      # leaf shadows on the wall and a branch beside the window: we stand in a garden
    TP, LF = woods(); T.plant("ACV_wood_garden", LF, [(-3.1, -1.0, 5, 2.4), (2.9, -.8, 5, 2.0), (4.6, -1.4, 5, 2.6), (-4.8, -1.5, 5, 2.8)], lambda x, y: 0, .1, .05, .8, seed=6, feet=False); C.plane("ACV_of_ground", -20, 20, -14, -.1, .0, Q.photo_grey("ACV_of_earth", "gravelly_sand", "#3a372d", "#6d6757", (.85, .97), .5, nstr=.7), 1, 1)
if SHOT == "OFFICE": fly([(0, (-1.55, -3.4, 1.46), (-.05, 1.2, 1.58), (0, .1, 1.7)), (.46, (-.34, -.95, 1.60), (.06, 3.0, 1.52), (.05, 2.7, 1.5)), (1, (.30, .98, 1.74), (.05, 5.0, 1.42), (0, 4.9, 1.4))], 28, 4.0, r=.26)
elif SHOT == "OSHUT": fly([(0, (.22, -2.75, 1.62), (.0, 0, 1.66), (0, 0, 1.6))], 40, 5.6)
else:
    gx = -2.6 + 1.3 * 2 + .025 + 1.25 / 3 * 1.5; zz = .06 + 2.65 / 6 * 3 + .19; ks_ = [(0, (-.34, 3.62, zz + .15), (-.02, RD, zz + .02), (-.10, RD - .14, zz)), (.62, (gx - .26, 3.70, zz + .10), (gx - .08, RD, zz), (gx - .1, RD - .14, zz)), (1, (gx + .06, 3.90, zz + .06), (gx + .01, RD, zz - .01), (gx, RD - .12, zz))]; ev_ = evened(ks_, .30); fly(ks_, 38, 3.2, warp=lambda x: ev_(min(1, x / .86)))
wrap({"OSHUT": ["ACV_of_shutter"]}.get(SHOT, ["ACV_file"]), ["ACV_bulb"], ["ACV_bulb", "ACV_beam_haze", "ACV_key"], E("EXP", ".95"), ARGS, log, sat=.12, ssat=.6, sup=.9, warm_emit=["ACV_bulb"], coat=.02, late=dull)
