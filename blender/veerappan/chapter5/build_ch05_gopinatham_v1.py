"""CH05, Gopinatham in the morning, 1991 (PC, 26 Dec 2026). 1 village, 4 pictures (env SHOT), and the Ending's temple:
  S12 over the roofs of the new white houses towards the small temple | S13 the tap and the brass pot | S14 the temple's front (the film's last picture has the same angle) | S16 the track that leaves the village, up between 2 long hills
Facts: P. Srinivas built the Mariamman temple and about 40 houses, and helped with water and a road. Which houses are his isn't known: nothing points at one. How the temple looked in 1991 isn't known: our reading.
Not in the picture: the statue (2022), memorials, his photo, people, a power line. Look: low-poly, minimal, real textures, leaves half green, a low gold sun.
  SHOT=S12 FB1_FRAMES=480 FB1_RES=1920x1080 blender -b --factory-startup -y --python build_ch05_gopinatham_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); SHOT = os.environ.get("SHOT", "S12"); os.environ.setdefault("FB1_FRAMES", "480" if SHOT == "S12" else "384"); os.environ.setdefault("FB1_GLOSS", "0.02"); sys.path[:0] = [os.path.join(VEER, "figures"), os.path.join(VEER, "chapter3")]
import ch03_common as Q, ch03_trees as T, walk3d as W3
from ch03_common import *
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[gopi]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d)); random.seed(91)
C.reset(); M = P.materials(); T.FADE = True; SS = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); rs = random.Random(91); P.R.seed(91)
# ---------------------------------------------------------------- land: a flat village, a valley between 2 long hills behind it, a track that goes up the valley
LANE = [(-1.5, -60), (-.5, -20), (.6, 5), (.2, 24), (0, 41)]; TRK = [(0, 38), (-6.5, 44), (-9.5, 56), (-12, 78), (-19, 108), (-17, 145), (-29, 185), (-33, 235), (-52, 290), (-58, 360)]
def curve(pts, n=700): return np.array(Q.spline([(a, b, 0) for a, b in pts], n))[:, :2]
LC, TC = curve(LANE), curve(TRK)
def dist(X, Y, c, step=3):
    c = c[::step]; X, Y = np.asarray(X, float), np.asarray(Y, float); out = np.full(X.shape, 1e9)
    for a, b in c: out = np.minimum(out, (X - a) ** 2 + (Y - b) ** 2)
    return np.sqrt(out)
vx = lambda y: np.interp(y, TC[:, 1], TC[:, 0])
def H(X, Y):
    d = X - vx(np.clip(Y, 40, 360)); up = SS((Y - 58) / 130); hl = 62 * SS((-d - 9) / 95) * (1 + .25 * np.sin(Y * .011)); hr = 78 * SS((d - 11) / 120) * (1 + .22 * np.sin(Y * .013 + 1)); side = 16 * SS((np.abs(X) - 60) / 120) * (1 - up)
    return (hl + hr) * up + side + 20 * SS((Y - 120) / 300) * up + 60 * SS((Y - 330) / 160) + 5 * Q.fbm(X, Y, 90, 3, 5) * SS((Y - 70) / 60) + .10 * Q.fbm(X, Y, 9, 3, 4)
def Hn(X, Y):
    l = dist(X, Y, LC, 9); return H(X, Y) + .035 * Q.fbm(X, Y, 1.4, 3, 7) - .05 * (np.exp(-((l - .72) / .20) ** 2)) + .012 * Q.fbm(X, Y, .4, 2, 8)
soil = photo_grey("ACV_slope_soil", "ms_dried_leaves_sticks", "#4b4838", "#857c62", (.9, 1), .30, nstr=.45); earth = photo_grey("ACV_village_earth", "gravelly_sand", "#6a5f4c", "#ab9c80", (.85, .98), .34, nstr=.6)
land, FL = C.terrain("ACV_land", -230, 230, -70, 470, (575, 675), lambda X, Y: H(X, Y) - .05 - .45 * SS((33 - np.abs(X)) / 3) * SS((60 - Y) / 3) * SS((Y + 33) / 3), soil); near, FN = C.terrain("ACV_village_ground", -34, 34, -34, 62, (560, 800), Hn, earth)
def attr(ob, name, fn): v = np.empty(len(ob.data.vertices) * 3, np.float32); ob.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3).astype(float); ob.data.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", fn(v[:, 0], v[:, 1]).astype(np.float32))
attr(near, "edge", lambda x, y: (1 - SS((np.maximum(np.abs(x) - 22, 0) / 9 + np.maximum(np.maximum(y - 52, -24 - y), 0) / 8))) * np.clip(1.25 + .8 * Q.fbm(x, y, 6, 3, 12), 0, 1))
attr(land, "trk", lambda x, y: (1 - SS((dist(x, y, TC, 4) - .9 - .5 * Q.fbm(x, y, 5, 2, 3)) / 1.0)))
def mixin(mat, name, col):      # a paler track in the same ground
    N, L = mat.node_tree.nodes, mat.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); a = N.new("ShaderNodeAttribute"); a.attribute_name = name; m = N.new("ShaderNodeMix"); m.data_type = "RGBA"; src = B.inputs["Base Color"].links[0].from_socket; L.new(a.outputs["Fac"], m.inputs[0]); L.new(src, m.inputs[6]); m.inputs[7].default_value = (*lin(col), 1); L.new(m.outputs[2], B.inputs["Base Color"])
def ribbon():      # the track itself: a fine strip on the ground, 2 worn wheel lines, soft uneven edges
    S_ = 1500; c = curve(TRK, S_); tn = np.gradient(c, axis=0); tn /= np.linalg.norm(tn, axis=1)[:, None]; nx, ny = tn[:, 1], -tn[:, 0]; nw = 24; W_ = 2.1; V, F_, ed, ru = [], [], [], []; arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    us = np.linspace(-1, 1, nw + 1); X = c[:, 0][:, None] + nx[:, None] * us * W_; Y = c[:, 1][:, None] + ny[:, None] * us * W_; Z = np.maximum(C.ground_z(FL, X.ravel(), Y.ravel()), H(X, Y).ravel() - .05).reshape(X.shape) + .07 - .035 * (np.exp(-((np.abs(us) - .40) / .11) ** 2)) + .02 * Q.fbm(X, Y, .9, 3, 17); wob = .20 * Q.fbm(X, Y, 1.6, 3, 5)
    e_ = np.clip((1 - np.abs(us) + wob) / .34, 0, 1); r_ = np.exp(-((np.abs(us) - .40) / .16) ** 2) * np.clip(.55 + .9 * Q.fbm(X, Y, 2.4, 3, 33), 0, .8); V = list(zip(X.ravel(), Y.ravel(), Z.ravel())); F_ = [(j * (nw + 1) + i, j * (nw + 1) + i + 1, (j + 1) * (nw + 1) + i + 1, (j + 1) * (nw + 1) + i) for j in range(S_ - 1) for i in range(nw)]
    mt = photo_grey("ACV_track_earth", "gravelly_sand", "#6b6250", "#a0937a", (.85, .98), .34, nstr=.6); o = K.mesh("ACV_track", V, F_, mt); o.data.attributes.new("edge", "FLOAT", "POINT").data.foreach_set("value", e_.ravel().astype(np.float32)); o.data.attributes.new("rut", "FLOAT", "POINT").data.foreach_set("value", r_.ravel().astype(np.float32)); mixin(mt, "rut", "#a3967c"); o.visible_shadow = False
    N, L = mt.node_tree.nodes, mt.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); out = next(n for n in N if n.type == "OUTPUT_MATERIAL"); a = N.new("ShaderNodeAttribute"); a.attribute_name = "edge"; tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); L.new(a.outputs["Fac"], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(B.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
mixin(soil, "trk", "#6f6752"); ribbon()
N, L = earth.node_tree.nodes, earth.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); out = next(n for n in N if n.type == "OUTPUT_MATERIAL"); at_ = N.new("ShaderNodeAttribute"); at_.attribute_name = "edge"; tr = N.new("ShaderNodeBsdfTransparent"); m3 = N.new("ShaderNodeMapRange"); m3.interpolation_type = "SMOOTHSTEP"; m3.inputs[1].default_value = .2; m3.inputs[2].default_value = .8; L.new(at_.outputs["Fac"], m3.inputs[0]); mxs = N.new("ShaderNodeMixShader"); L.new(m3.outputs[0], mxs.inputs[0]); L.new(tr.outputs[0], mxs.inputs[1]); L.new(B.outputs[0], mxs.inputs[2]); L.new(mxs.outputs[0], out.inputs["Surface"])
gf = lambda x, y: float(C.ground_z(FL, np.array([x]), np.array([y]))[0]); gn = lambda x, y: float(C.ground_z(FN, np.array([x]), np.array([y]))[0]); gz = lambda x, y: max(gn(x, y), gf(x, y)) if abs(x) < 33 and -33 < y < 61 else gf(x, y); log("land")
# ---------------------------------------------------------------- the new houses: whitewashed, tiled, a small verandah on posts, all alike
wall = photo_grey("ACV_house_wall", "white_plaster_02", "#b9b3a4", "#eeeae0", (.75, .95), .8, nstr=.5); Q.rain(wall, amt=.16, wide=.6, speck=.08); tile = Q.tiles(); wood = solid("ACV_house_wood", "#5d5347", .8); grain(wood, 60, .3, .002); base = photo_grey("ACV_house_plinth", "concrete_wall_006", "#77736a", "#a9a499", (.7, .95), .8, nstr=.5); door = solid("ACV_house_door", "#4f6a68", .6); grain(door, 90, .25, .001)
HS = []
def house(i, x, y, side):
    yaw = math.radians(90 if side < 0 else -90) + rs.uniform(-.03, .03); z = gz(x, y); HS.append((x, y)); Mx = Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, "Z"); W = lambda a, b, c: Mx @ Vector((a, b, c)); C.box(f"ACV_house_{i}_plinth", W(0, -.75, .12), (6.5, 6.3, .50), base, .03, rot_z=yaw); C.box(f"ACV_house_{i}_step", W(-1.1, -4.1, .06), (1.3, .55, .22), base, .03, rot_z=yaw)
    Q.tiled_range(f"ACV_house_{i}", x, y, yaw, 6.0, 4.3, 2.55, 1.15, wall, tile, z=z + .36, over=.45, openings=[(1.75, .72, 1.05, .78)], wood=wood, verandah=1.55); C.box(f"ACV_house_{i}_door", W(-1.1, -2.17, .36 + 1.0), (.92, .07, 2.0), door, .01, rot_z=yaw); C.box(f"ACV_house_{i}_doorframe", W(-1.1, -2.155, .36 + 1.04), (1.10, .05, 2.12), wood, .01, rot_z=yaw)
    for q in (-1, 0, 1): C.cyl(f"ACV_house_{i}_bar{q}", W(1.75 + q * .18, -2.20, .36 + 1.05), W(1.75 + q * .18, -2.20, .36 + 1.83), .012, wood, seg=6)
    C.box(f"ACV_house_{i}_sill", W(1.75, -2.20, .36 + 1.02), (.92, .14, .06), base, .01, rot_z=yaw)
for i, (x, y, s_) in enumerate(((-9.2, -15.5, -1), (-9.0, -5.5, -1), (-9.1, 4.6, -1), (-9.0, 14.8, -1), (-9.2, 25.0, -1), (9.6, -10.5, 1), (9.5, .2, 1), (9.4, 10.4, 1), (9.6, 20.6, 1), (9.4, 30.6, 1), (-24, -9, 1), (-24.2, 2, 1), (-24, 13, 1), (-24, 24, 1), (24.4, -4, -1), (24, 7, -1), (24.2, 18, -1))): house(i, x, y, s_)
log("houses")
# ---------------------------------------------------------------- the small temple: a platform with steps, a porch on 4 pillars, a stepped tower
def temple(X, Y):
    lime = photo_grey("ACV_temple_lime", "white_plaster_02", "#c9c3b4", "#f3efe4", (.7, .95), .7, nstr=.55); Q.rain(lime, amt=.22, wide=.7, speck=.10); stone = photo_grey("ACV_temple_stone", "concrete_wall_008", "#7d7a71", "#b5b0a4", (.7, .95), .7, nstr=.7); dark = solid("ACV_temple_dark", "#0b0c0b", .95); brass = FB.flat("ACV_brass_temple", FB.srgb("#a98d5c"), rough=.3, metal=1.0, coat=(0, .3)); z = gz(X, Y) - .05
    b = lambda n, c, s_, m_, r=.03: C.box("ACV_temple_" + n, (X + c[0], Y + c[1], z + c[2]), s_, m_, r); cy = lambda n, a, e, r0, m_, r1=None, seg=20: C.cyl("ACV_temple_" + n, (X + a[0], Y + a[1], z + a[2]), (X + e[0], Y + e[1], z + e[2]), r0, m_, seg=seg, r2=r1)
    b("plat0", (0, .3, .20), (7.6, 9.0, .40), stone); b("plat1", (0, .5, .52), (7.0, 8.2, .30), lime, .04)
    for k in range(4): b(f"step{k}", (0, -4.25 - .33 * (3 - k), .08 + .16 * k / 1), (2.5, .36 + .0 * k, .17 + .30 * k * .53), stone, .015)
    for s_ in (-1, 1): b(f"stepwall{s_}", (s_ * 1.42, -4.70, .33), (.30, 1.5, .70), lime, .04)
    F = .67; w, d, h = 4.3, 4.3, 2.75; y0 = 1.6      # the inner room, a dark door in its front
    b("room_l", (-(w / 2 + .62) / 2 + .0, y0 - d / 2 + .15, F + h / 2), (w / 2 - .62, .30, h), lime, .01); b("room_r", ((w / 2 + .62) / 2, y0 - d / 2 + .15, F + h / 2), (w / 2 - .62, .30, h), lime, .01); b("room_top", (0, y0 - d / 2 + .15, F + 2.05 + (h - 2.05) / 2), (1.26, .30, h - 2.05), lime, .01)
    for s_ in (-1, 1): b(f"room_side{s_}", (s_ * (w / 2 - .15), y0, F + h / 2), (.30, d, h), lime, .01)
    b("room_back", (0, y0 + d / 2 - .15, F + h / 2), (w, .30, h), lime, .01); b("room_in", (0, y0 + 1.15, F + h / 2), (w - .5, .1, h), dark, 0); b("room_roof", (0, y0, F + h - .05), (w - .1, d - .1, .1), dark, 0); b("sill", (0, y0 - d / 2 + .1, F + .05), (1.3, .5, .10), stone, .01)
    for s_ in (-1, 1): b(f"jamb{s_}", (s_ * .70, y0 - d / 2 - .02, F + 1.05), (.17, .12, 2.12), stone, .015)
    b("lintel", (0, y0 - d / 2 - .02, F + 2.17), (1.75, .14, .22), stone, .015); b("ped", (0, y0 + .55, F + .32), (.62, .52, .64), stone, .03)
    for i, (px, py) in enumerate(((-1.95, -3.0), (1.95, -3.0), (-1.95, -1.15), (1.95, -1.15))):      # the pillars: a square foot, a round shaft, a wide head
        b(f"pf{i}", (px, py, F + .22), (.50, .50, .44), lime, .03); cy(f"ps{i}", (px, py, F + .40), (px, py, F + 2.35), .185, lime, .165, 16); b(f"ph0{i}", (px, py, F + 2.38), (.44, .44, .12), lime, .02); b(f"ph1{i}", (px, py, F + 2.52), (.62, .62, .18), lime, .03)
    b("beam", (0, -2.05, F + 2.70), (4.75, 2.65, .22), lime, .02); TZ = F + 2.83
    for k, (ww, dd, t_) in enumerate(((5.35, 7.45, .13), (5.05, 7.15, .10))): b(f"eave{k}", (0, .30, TZ + .05 + k * .11), (ww, dd, t_), stone if k == 0 else lime, .03)
    b("parapet", (0, -1.95, TZ + .38), (4.6, 2.5, .34), lime, .03)
    for i in range(5): u = -1.8 + i * .9; b(f"niche{i}", (u, -3.12, TZ + .46), (.50, .36, .38), lime, .025); cy(f"nd{i}", (u, -3.31, TZ + .65), (u, -2.93, TZ + .65), .25, lime, seg=28); cy(f"nr{i}", (u, -3.335, TZ + .65), (u, -3.30, TZ + .65), .17, stone, seg=24); b(f"npan{i}", (u, -3.31, TZ + .45), (.26, .03, .24), stone, .01)
    zt = TZ + .22; ts = ((3.90, .78), (3.10, .70), (2.36, .62), (1.70, .52))      # the tower
    for k, (s_, hh) in enumerate(ts):
        b(f"tier{k}", (0, y0, zt + hh / 2), (s_, s_, hh), lime, .02); b(f"ledge{k}", (0, y0, zt + hh - .02), (s_ + .26, s_ + .26, .11), lime, .035); b(f"ledgeb{k}", (0, y0, zt + hh - .12), (s_ + .12, s_ + .12, .07), stone, .015)
        for sx in (-1, 0, 1):
            for sy in (-1, 0, 1):
                if sx == sy == 0: continue
                q = s_ / 2 + .015; wd = .46 * s_ / 3.9 + .14; b(f"kuta{k}{sx}{sy}", (sx * (q - (wd / 2 if sx else 0) * .55), y0 + sy * (q - (wd / 2 if sy else 0) * .55), zt + hh * .40), (wd, wd, hh * .70), lime, .025)
        zt += hh + .03
    dm = K.lathe("ACV_temple_dome", [(0, .92), (.16, .90), (.40, .80), (.60, .58), (.68, .34), (.62, .14), (.66, .08), (.70, .02), (.70, 0)], lime, 32); dm.location = (X, Y + y0, z + zt); kl = K.lathe("ACV_brass_kalasha", [(0, .66), (.02, .60), (.035, .50), (.02, .44), (.06, .40), (.05, .34), (.13, .26), (.16, .18), (.12, .08), (.05, .04), (.09, 0)], brass, 24); kl.location = (X, Y + y0, z + zt + .90)
    bl = K.lathe("ACV_brass_bell", [(0, .20), (.05, .195), (.075, .15), (.085, .08), (.12, .015), (.125, 0), (.11, 0), (.07, .08), (.05, .16), (0, .18)], brass, 24); bl.location = (X, Y - 2.95, z + F + 1.98); cy("bellrope", (0, -2.95, F + 2.16), (0, -2.95, F + 2.62), .008, dark, seg=6); return z + F
TXY = (0.0, 47.5); TF = temple(*TXY); log("temple")
# ---------------------------------------------------------------- the tap: a cement post on a slab, a brass tap, a brass pot, running water
PX_, PY_ = 4.35, 4.9; g0 = gz(PX_, PY_); cem = photo_grey("ACV_tap_cement", "concrete_wall_006", "#7c7a73", "#aaa69b", (.45, .85), 1.1, nstr=.5); wetc = photo_grey("ACV_tap_wet", "concrete_wall_006", "#4c4a45", "#6d6a63", (.12, .34), 1.1, nstr=.35); brass = FB.flat("ACV_brass_pot", FB.srgb("#b3925a"), rough=.24, metal=1.0, coat=(0, .3)); br2 = FB.flat("ACV_brass_tap", FB.srgb("#937a4e"), rough=.32, metal=1.0, coat=(0, .3)); grain(brass, 40, .05, .0015)
C.box("ACV_tap_slab", (PX_ - .25, PY_, g0 + .05), (1.45, 1.15, .18), cem, .03); C.box("ACV_tap_post", (PX_ + .28, PY_, g0 + .55), (.24, .26, 1.0), cem, .03); na = 90; blob = [(PX_ - .20 + (.43 + .05 * math.sin(2 * t + 1) + .016 * math.sin(5 * t)) * math.cos(t) * 1.05, PY_ + (.38 + .04 * math.sin(2 * t + 2) + .016 * math.sin(4 * t + 1)) * math.sin(t), g0 + .1425) for t in np.linspace(0, 2 * math.pi, na, endpoint=False)]; K.mesh("ACV_tap_wetpatch", [(PX_ - .2, PY_, g0 + .1425)] + blob, [(0, 1 + i, 1 + (i + 1) % na) for i in range(na)], wetc, smooth=False)
tx, tz_ = PX_ + .16, g0 + .86; C.cyl("ACV_brass_tap_pipe", (tx + .02, PY_, tz_), (tx - .15, PY_, tz_), .017, br2, seg=16); C.cyl("ACV_brass_tap_body", (tx - .075, PY_, tz_ - .024), (tx - .075, PY_, tz_ + .040), .024, br2, seg=16); C.cyl("ACV_brass_tap_stem", (tx - .075, PY_, tz_ + .04), (tx - .075, PY_, tz_ + .085), .008, br2, seg=10); C.cyl("ACV_brass_tap_key", (tx - .075, PY_ - .042, tz_ + .088), (tx - .075, PY_ + .042, tz_ + .088), .0085, br2, seg=10); C.cyl("ACV_brass_tap_ring", (tx + .008, PY_, tz_), (tx - .004, PY_, tz_), .034, br2, seg=20); K.tube("ACV_brass_tap_spout", [(tx - .13, PY_, tz_), (tx - .175, PY_, tz_ - .004), (tx - .196, PY_, tz_ - .030), (tx - .198, PY_, tz_ - .062)], .0155, br2, 3)
ptx, ptz = tx - .198, g0 + .150; pot = K.lathe("ACV_brass_pot", [(0, .0), (.075, .0), (.10, .012), (.145, .065), (.158, .125), (.142, .180), (.100, .214), (.078, .232), (.074, .250), (.096, .268), (.112, .276), (.110, .280), (.092, .272), (.068, .250), (.070, .230), (.092, .208), (.134, .178)], brass, 48); pot.location = (ptx, PY_, ptz)
wm = bpy.data.materials.new("ACV_water_stream"); wm.use_nodes = True; N, L = wm.node_tree.nodes, wm.node_tree.links; B = N["Principled BSDF"]; B.inputs["Base Color"].default_value = (.92, .96, .96, 1); B.inputs["Roughness"].default_value = .04; B.inputs["Transmission Weight"].default_value = .85; B.inputs["IOR"].default_value = 1.2; tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (3, 3, 1); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 26; L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], nz.inputs["Vector"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .8; bp.inputs["Distance"].default_value = .006; L.new(nz.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], B.inputs["Normal"])
for fr, v in ((1, 0), (FRAMES + 2, 1.9 * (FRAMES + 1) / 24)): mp.inputs["Location"].default_value = (0, 0, v); mp.inputs["Location"].keyframe_insert("default_value", frame=fr)
ws = K.lathe("ACV_water_jet", [(.0088, 0), (.0072, -.10), (.0064, -.22), (.0060, -.34), (.0068, -.44)], wm, 20); ws.location = (ptx, PY_, tz_ - .062); wp = K.lathe("ACV_water_pot", [(0, .196), (.02, .200), (.05, .197), (.10, .198), (.12, .198)], wm, 40); wp.location = (ptx, PY_, ptz + .002)
for c in W3.curves(wm.node_tree.animation_data.action):
    for k in c.keyframe_points: k.interpolation = "LINEAR"
log("tap")
# ---------------------------------------------------------------- trees, palms, grass
TP = C.tree_protos(); LF = T.tidy(TP); SL = .62
for o in LF[:5]: [setattr(v, "co", Vector((v.co.x * SL, v.co.y * SL, v.co.z))) for v in o.data.vertices]
VT = [(-6.4, 42.5, 1, 10.5), (7.4, 41.0, 0, 9.5), (-14.6, 9.6, 2, 8.5), (15.4, 5.0, 1, 9.0), (15.2, 25.8, 2, 9.0), (-15.6, 30.5, 0, 9.5), (-15.2, -10.8, 1, 8.5), (16.0, -16.5, 0, 9.0), (10.8, 50.5, 2, 11.0), (-12.8, 53.0, 0, 11.5), (4.8, 57.5, 1, 11.0), (19.0, 38.0, 0, 10), (-21, 41, 2, 10.5)]
if SHOT == "S12": VT += [(-14.2, -21.5, 0, 9.5)]
if SHOT in ("S14",): VT = [v for v in VT if v[:2] != (7.4, 41.0)] + [(8.2, 44.0, 0, 10.0)]
if SHOT == "S13": VT = [v for v in VT if v[:2] != (15.4, 5.0)]
T.plant("ACV_wood_village", LF, [v for v in VT if v[2] != 5], gz, .15, .08, seed=8)
T.plant("ACV_wood_bush", LF, [(x, y, 5, s) for x, y, s in ((-4.9, 45.2, 1.2), (5.6, 46.0, 1.1), (-5.4, 9.9, .9), (-5.6, -.4, .8), (6.3, 15.6, .9), (6.4, 25.6, 1.0), (-5.5, 20.2, .9), (-13.6, 19.8, 1.5), (14.2, 15.4, 1.5), (6.6, 6.3, .8), (7.0, 53.0, 1.8), (-6.8, 54.0, 1.7), (-6.0, 30.5, 1.0))], gz, .15, .05, .85, seed=3, feet=False)
rn = np.random.default_rng(31); n = int(E("TREES", "26000")); X = np.concatenate([rn.uniform(-225, 225, n), rn.uniform(-90, 90, n // 6)]); Y = np.concatenate([rn.uniform(-60, 465, n), rn.uniform(60, 260, n // 6)]); dt = dist(X, Y, TC, 10); vil = (np.abs(X) < 30) & (Y < 60); keep = (~vil) & (dt > (4.0 + 2.5 * rn.random(len(X)) if SHOT != "S16" else 6.5 + 5 * rn.random(len(X)))) & ((Y > 60) | (np.abs(X) > 34)) & (rn.random(len(X)) < np.where((Y < 66) & (np.abs(X) < 80), .18, .85)) & ~((np.abs(X) < 20) & (Y < -28)); X, Y = X[keep], Y[keep]
KD = rn.choice((0, 1, 2, 3, 4, 5, 5), len(X)); S_ = np.where(KD == 5, rn.uniform(1.5, 3.0, len(X)), rn.uniform(6.0, 11.0, len(X))); Z_ = C.ground_z(FL, X, Y) - .3; tw_ = C.scatter("ACV_wood_far", TP, X.astype(np.float32), Y.astype(np.float32), KD.astype(np.int32), S_.astype(np.float32), rn.uniform(0, 6.283, len(X)).astype(np.float32), z=Z_.astype(np.float32)); log("trees", len(X))
PL = Q.palms(); Q.put("ACV_palm_village", PL, [(x, y, gz(x, y) - .1, k, s) for x, y, k, s in ((-14.8, .2, 0, .85), (15.0, 13.5, 1, .8), (-15.4, 21.5, 2, .85), (17.6, 31.0, 0, .9), (-17.8, 36.0, 1, .85), (13.6, -7.0, 2, .85))], 4)
gm = solid("ACV_leaf_grass", "#7a7d52", .8); gm2 = solid("ACV_leaf_grass_b", "#a0966a", .85); GP = bpy.data.collections.new("ACV_grass_protos"); C.col().children.link(GP)
for k in range(4):
    V, F_, mi = [], [], []
    for i in range(26):
        a = rs.uniform(0, 6.283); h = rs.uniform(.08, .26); w = rs.uniform(.0035, .007); bx, by = rs.gauss(0, .05), rs.gauss(0, .05); lean = rs.uniform(.15, .8); dx, dy = math.cos(a), math.sin(a); b_ = len(V)
        for q in range(5): t = q / 4; o_ = h * lean * t * t; z = h * (t - .22 * lean * t * t); ww = w * (1 - t ** 1.6) + .0004; V += [(bx + dx * o_ - dy * ww, by + dy * o_ + dx * ww, z), (bx + dx * o_ + dy * ww, by + dy * o_ - dx * ww, z)]
        F_ += [(b_ + 2 * q, b_ + 2 * q + 1, b_ + 2 * q + 3, b_ + 2 * q + 2) for q in range(4)]; mi += [int(rs.random() < .4)] * 4
    o = K.mesh(f"ACV_grass_{k}", V, F_, [gm, gm2], smooth=False); [setattr(p, "material_index", m) for p, m in zip(o.data.polygons, mi)]; C.col().objects.unlink(o); GP.objects.link(o)
bpy.context.view_layer.layer_collection.children[GP.name].exclude = True; gx, gy = rn.uniform(-33, 33, 60000), rn.uniform(-33, 61, 60000); dl = np.minimum(dist(gx, gy, LC, 8), dist(gx, gy, TC, 8)); hd = np.full(len(gx), 1e9)
for a, b in HS: hd = np.minimum(hd, np.maximum(np.abs(gx - a) / 4.0, np.abs(gy - b) / 3.7))
ok = (rn.random(len(gx)) < SS((dl - 2.6 + 1.6 * Q.fbm(gx, gy, 3.5, 2, 5)) / 2.6) * (.35 + .65 * np.clip(.5 + Q.fbm(gx, gy, 4, 2, 9), 0, 1))) & (hd > 1) & ~((np.abs(gx - TXY[0]) < 4.0) & (np.abs(gy - TXY[1]) < 5.4)) & ~((np.abs(gx - PX_ + .2) < 1.0) & (np.abs(gy - PY_) < .9)); gx, gy = gx[ok], gy[ok]; C.scatter("ACV_grass", GP, gx.astype(np.float32), gy.astype(np.float32), rn.integers(0, 4, len(gx)).astype(np.int32), rn.uniform(.6, 1.6, len(gx)).astype(np.float32), rn.uniform(0, 6.283, len(gx)).astype(np.float32), z=np.array([gz(a, b) for a, b in zip(gx, gy)], np.float32)); log("grass", len(gx))
# ---------------------------------------------------------------- light: a low gold sun over our right shoulder, thin gold haze in the valley
LOW, TOP, SK = (.80, .66, .47), (.42, .50, .50), E("SKY", "1.05" if SHOT == "S16" else ".72"); Q.sky(TOP, LOW, SK, .45); s = Q.sun(E("SUN", "6.4"), E("ELEV", "30" if SHOT == "S13" else "17"), E("AZ", "166" if SHOT == "S13" else "118"), 1.2, (1.0, .72, .40)); s.visible_glossy = True
log("recolour", RC.recolour(subjects=["ACV_house_wall", "ACV_temple", "ACV_roof_tile", "ACV_brass"], warm=[], sat=.20, support_dim=.95, keep=["ACV_sun", "ACV_water", "ACV_brass"], subject_sat=.55)); P.grey_leaves(.3, .95); Q.green(.5)
AIRC = tuple(v * E("MIST", ".82") for v in (.74, .64, .50)); Q.air([m for m in bpy.data.materials if not m.name.startswith("ACV_water")], E("A0", "35"), E("A1", "430"), E("AM", ".90"), AIRC, SK)
sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; tX, tY = TXY
CAMS = {"S12": ((-6.0, -31.0, 11.0), (-1.6, -14.0, 7.6), (1.0, 12.0, 2.2), (.4, 40.0, 3.4), 30, (0, 30, 2), 11.0), "S13": ((2.15, 1.75, 1.42), (2.75, 2.75, 1.12), (4.25, 5.15, .56), (4.18, 5.0, .52), 34, (ptx, PY_, g0 + .3), 4.0),
        "S14": ((tX - .5, tY - 15.2, 1.75), (tX - .35, tY - 13.4, 1.72), (tX, tY, 3.05), (tX, tY, 3.0), 32, (tX, tY - 3, 2), 8.0), "S16": ((-7.6, 50.0, 3.4), (-9.5, 57.0, 25.0), (-11.5, 82.0, 2.2), (-19.0, 150.0, 11.0), 30, (-14, 95, 2), 11.0)}[SHOT]
C.camera_move("cam", *CAMS[:5], focus=CAMS[5], fstop=CAMS[6], frames=FRAMES); Q.finish(OUTB, None if os.environ.get("FIG_NOSTILL") else STILL, SMP, FR or "1", E("EXP", ".50"), log)
