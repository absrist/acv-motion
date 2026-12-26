"""CH04 S05 + S06, the road to Meenyam, 14 August 1992, between 1 and 2 in the afternoon (Mac, 26 Dec 2026). 1 scene, 2 cameras:
  SHOT=S05  we travel along the road at the speed of a car (about 5 m/s) and slow down before the bend. 480 frames
  SHOT=S06  the bend: 5 grey boulders lie across the road. The camera stands still. 192 frames
OUR READING: an earth road. Known: a road cut into a bank of bare earth on the right, the valley on the left, a sharp bend (01 Research, Chapters IV and V - real places v1).
Not in the picture: a car, the lorry, the memorial (2014), painted lines, poles, people, weapons.
  SHOT=S05 blender -b --factory-startup -y --python build_ch04_s05-s06_meenyam-road_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); SHOT = os.environ.get("SHOT", "S05"); os.environ.setdefault("FB1_FRAMES", "480" if SHOT == "S05" else "192")
sys.path.insert(0, os.path.join(VEER, "chapter3"))
import ch03_common as Q, ch03_trees as T
from ch03_common import *
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[meenyam]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d)); random.seed(92)
C.reset(); M = P.materials(); T.FADE = True; SS = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
# ---------------------------------------------------------------- the road's line: soft curves for 118 m, then a tight bend to the right, round the bank
ds = .5; S_ = np.arange(-40, 250, ds); BEND = 112.0
head = .16 * np.sin((S_ + 5) * .047) + .05 * np.sin(S_ * .11 + 1) + math.radians(118) * SS((S_ - BEND) / 27)      # heading, + = right
PXY = np.stack([np.cumsum(np.sin(head)) * ds, np.cumsum(np.cos(head)) * ds], -1); i0 = int(np.argmin(np.abs(S_))); PXY -= PXY[i0]; TAN = np.stack([np.sin(head), np.cos(head)], -1); NRM = np.stack([TAN[:, 1], -TAN[:, 0]], -1)      # NRM = to the right
def at(s, d=0.0): i = (s + 40) / ds; j = int(np.clip(math.floor(i), 0, len(S_) - 2)); u = i - j; p = PXY[j] * (1 - u) + PXY[j + 1] * u + NRM[j] * d; return float(p[0]), float(p[1])
def near_road(X, Y):
    """signed distance to the road (+ = right) and how far along it"""
    X, Y = np.asarray(X, float), np.asarray(Y, float); sh = X.shape; x, y = X.ravel(), Y.ravel(); D, Sx = np.empty(len(x)), np.empty(len(x)); st = 4; A_ = PXY[::st]; B_ = np.roll(A_, -1, 0)[:-1]; A_ = A_[:-1]; AB = B_ - A_; L2 = (AB ** 2).sum(1)
    for i in range(0, len(x), 60000):
        p = np.stack([x[i:i + 60000], y[i:i + 60000]], -1)[:, None, :]; t = np.clip(((p - A_) * AB).sum(2) / L2, 0, 1); q = A_ + AB * t[..., None]; r = p - q; k = (r ** 2).sum(2).argmin(1); o = np.arange(len(k)); r = r[o, k]; ab = AB[k]; D[i:i + 60000] = np.sign(r[:, 0] * ab[:, 1] - r[:, 1] * ab[:, 0]) * np.hypot(r[:, 0], r[:, 1]); Sx[i:i + 60000] = S_[::st][k] + t[o, k] * ds * st
    return D.reshape(sh), Sx.reshape(sh)
HALF = 2.35                                                       # half the road
def land_z(X, Y, d, s, fine=True):
    top = 3.1 + .9 * np.sin(s * .083 + .6) + .5 * np.sin(s * .21); foot = HALF + .75 + .22 * np.sin(s * .37)
    cut = top * SS((d - foot) / 1.75) ** .85; hill = np.clip((d - foot - 1.2) / 70, 0, 1) ** .92 * 40                     # the bank, cut steep, then the hillside
    val = -np.clip((-d - HALF - 1.1) / 75, 0, 1.4) ** .92 * 46 - .5 * SS((-d - HALF - .5) / 1.6)                            # the valley falls away on the left
    z = np.where(d > 0, cut + hill, val) + 1.3 * Q.fbm(X, Y, 24, 2, 6) * SS((np.abs(d) - 6) / 8)
    if fine: z = z + (.34 * Q.fbm(X, Y, 2.6, 3, 11) + .10 * Q.fbm(X, Y, .7, 2, 12)) * SS((d - foot) / .5) * (1 - SS((d - foot - 3.0) / 2.0)) - .30 * np.abs(np.sin(s * 1.25 + 3.2 * Q.fbm(s, 0 * s, 7.0, 3, 14) + .5 * Q.fbm(X, Y, 3.0, 2, 16))) ** 7 * (.15 + .95 * SS(1.4 * Q.fbm(s, 0 * s, 5, 2, 15) + .5)) * SS((d - foot - .2) / .6) * (1 - SS((d - foot - 2.0) / 1.0)) + .14 * Q.fbm(X, Y, 5, 3, 4) * SS((np.abs(d) - 3) / 2)
    rut = -.05 * (np.exp(-((d - .74) / .26) ** 2) + np.exp(-((d + .74) / .26) ** 2)) + .03 * Q.fbm(X, Y, 3.1, 3, 9); return z + rut * (1 - SS((np.abs(d) - 1.9) / .7))
KEEP = {}
def H(X, Y): d, s = near_road(X, Y); KEEP["d"], KEEP["s"] = d, s; return land_z(X, Y, d, s)
x0, x1, y0, y1 = -14, 62, -12, 152
soil = photo_grey("ACV_slope_soil", "ms_dried_leaves_sticks", "#3b3a30", "#6b6654", (.92, 1), .30, nstr=.5); earth = photo_grey("ACV_road_earth", "gravelly_sand", "#6a6250", "#a59b82", (.8, .95), .26, nstr=.55)
near, FN = C.terrain("ACV_road_near", x0, x1, y0, y1, (760, 1640), H, soil); dN, sN = KEEP["d"].ravel(), KEEP["s"].ravel()
land, FL = C.terrain("ACV_slope", -330, 330, -60, 420, (560, 420), lambda X, Y: H(X, Y) - .08 - 6.0 * np.clip(np.minimum(np.minimum(X - x0 - 1, x1 - 1 - X), np.minimum(Y - y0 - 1, y1 - 1 - Y)) / 2, 0, 1), soil)
gz = lambda x, y: float(C.ground_z(FN if x0 + .5 < x < x1 - .5 and y0 + .5 < y < y1 - .5 else FL, np.array([x]), np.array([y]))[0])
# 1 ground, 3 calm zones: pale earth on the road, bare earth on the cut bank, dry leaves on the slopes
v_ = np.empty(len(near.data.vertices) * 3, np.float32); near.data.vertices.foreach_get("co", v_); v_ = v_.reshape(-1, 3).astype(float); wob = .28 * Q.fbm(v_[:, 0], v_[:, 1], 2.4, 3, 21); foot = HALF + .75 + .22 * np.sin(sN * .37); top_ = 3.1 + .9 * np.sin(sN * .083 + .6) + .5 * np.sin(sN * .21)
road = 1 - SS((np.abs(dN) - HALF + .1 + wob) / .7 + .5); bank = SS((dN - foot + .25 + wob) / .5) * (1 - SS((dN - foot - 2.0 + 1.2 * wob) / .9)); rut = np.exp(-((np.abs(dN) - .74) / .26) ** 2)
for n_, a_ in (("road", road), ("bank", bank), ("rut", rut)): near.data.attributes.new(n_, "FLOAT", "POINT").data.foreach_set("value", a_.astype(np.float32))
gm = soil.copy(); gm.name = "ACV_road_ground"; near.data.materials.clear(); near.data.materials.append(gm); N, L = gm.node_tree.nodes, gm.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED")
def layer(stem, dark, light, scale, nstr):
    """a second photo scan inside the same material: its colour and its bumps"""
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3; L.new(tc.outputs["Object"], mp.inputs[0]); o = []
    for kind in ("diff", "nor_gl"):
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(K.TEX, f"{stem}_{kind}_2k.jpg"), check_existing=True); t.projection = "BOX"; t.projection_blend = .2; L.new(mp.outputs[0], t.inputs[0]); o.append(t)
        if kind != "diff": t.image.colorspace_settings.name = "Non-Color"
    im = o[0].image; px = np.empty(im.size[0] * im.size[1] * im.channels, np.float32); im.pixels.foreach_get(px); px = px.reshape(-1, im.channels)[::37, :3]; px = np.where(px <= .04045, px / 12.92, ((px + .055) / 1.055) ** 2.4) @ np.array([.2126, .7152, .0722], np.float32); a, b = np.percentile(px, (3, 97))
    bw = N.new("ShaderNodeRGBToBW"); L.new(o[0].outputs[0], bw.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value, mr.inputs[2].default_value = float(a), float(b); L.new(bw.outputs[0], mr.inputs[0]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*lin(dark), 1); mx.inputs[7].default_value = (*lin(light), 1); L.new(mr.outputs[0], mx.inputs[0]); nm = N.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = nstr; L.new(o[1].outputs[0], nm.inputs["Color"]); return mx.outputs[2], nm.outputs[0]
def over(col, nor, attr, c2, n2):
    at_ = N.new("ShaderNodeAttribute"); at_.attribute_name = attr; m1 = N.new("ShaderNodeMix"); m1.data_type = "RGBA"; L.new(at_.outputs["Fac"], m1.inputs[0]); L.new(col, m1.inputs[6]); L.new(c2, m1.inputs[7]); m2 = N.new("ShaderNodeMix"); m2.data_type = "VECTOR"; L.new(at_.outputs["Fac"], m2.inputs[0]); L.new(nor, m2.inputs[4]); L.new(n2, m2.inputs[5]); return m1.outputs[2], m2.outputs[1]
col, nor = B.inputs["Base Color"].links[0].from_socket, B.inputs["Normal"].links[0].from_socket
col, nor = over(col, nor, "bank", *layer("gravelly_sand", os.environ.get("BANK0", "#4a3628"), os.environ.get("BANK1", "#8a6a50"), .15, 1.0)); col, nor = over(col, nor, "road", *layer("gravelly_sand", "#6e6654", "#aca289", .26, .55))
at_ = N.new("ShaderNodeAttribute"); at_.attribute_name = "rut"; mu = N.new("ShaderNodeMix"); mu.data_type = "RGBA"; mu.blend_type = "MULTIPLY"; mu.inputs[7].default_value = (.70, .70, .68, 1); L.new(at_.outputs["Fac"], mu.inputs[0]); L.new(col, mu.inputs[6]); L.new(mu.outputs[2], B.inputs["Base Color"]); L.new(nor, B.inputs["Normal"]); log("land")
# ---------------------------------------------------------------- the far side of the valley: 2 long ridges in mist
farm = photo_grey("ACV_hills_far", "dry_ground_01", "#30352f", "#565a51", (.9, 1), .012, nstr=.4)
def far(X, Y): return -58 + sum(h * np.exp(-np.abs((X - a) / w) ** 2 - ((Y - b) / l) ** 2) for a, b, h, w, l in ((-430, 380, 175, 170, 420), (-760, 900, 330, 320, 640), (-260, 1150, 230, 300, 330), (260, 1250, 330, 380, 360), (-950, 150, 260, 300, 420))) + 14 * Q.fbm(X, Y, 190, 3, 8)
hills, FH = C.terrain("ACV_hills_far", -1500, 900, -260, 1700, (420, 340), lambda X, Y: np.where((X > -300) & (Y < 400), -90, far(X, Y)), farm)
# ---------------------------------------------------------------- trees: big ones on top of the bank, 4 along the valley edge, round crowns below, all others are shapes in the mist
TP = C.tree_protos(); LF = T.tidy(TP); bark = FB.photo_mat("ACV_bare_bark", FB.pbr_paths("ACV_bark_tamarind", FB.VIL), (.5, .5, 1), rough=(.7, .95), bump=(.7, .006), coat=(0, .3), gain=1.1); [o.data.materials.__setitem__(0, bark) for o in LF]; BR = T.bare(bark)
R_ = lambda L_: [(*at(s, d), k, h) for s, d, k, h in L_]
T.plant("ACV_wood_leafy", LF, R_(((11, 9.5, 0, 9.0), (27, 7.6, 1, 8.6), (40, 11.5, 2, 9.2), (55, 7.4, 0, 8.8), (71, 9.4, 1, 9.4), (87, 7.4, 2, 8.8), (99, 9.6, 0, 9.2), (113, 7.6, 1, 8.6), (37, -5.8, 2, 7.8), (73, -7.6, 1, 7.4), (111, -6.4, 0, 7.8), (131, -6.0, 2, 8.2))), gz, .15, .08, seed=8)
T.plant("ACV_wood_bare", BR, R_(((18, 6.4, 0, 7.0), (47, 6.2, 4, 7.4), (80, 6.4, 2, 7.2), (106, 6.0, 5, 7.0), (24, -4.9, 1, 7.0), (52, -5.0, 3, 7.4), (93, -5.0, 0, 7.0), (119, -5.6, 0, 7.2))), gz, .15, .16, seed=4)
T.plant("ACV_wood_bush", LF, R_([(s, d, 5, h) for s, d, h in ((9, 6.0, 1.7), (21, 5.7, 1.5), (23, 6.9, 2.0), (36, 5.8, 1.8), (51, 5.6, 1.6), (53, 6.8, 2.1), (67, 5.8, 1.8), (76, 5.6, 1.4), (92, 5.8, 1.9), (103, 5.6, 1.7), (110, 5.8, 1.9), (14, -4.6, 1.5), (16, -5.8, 1.9), (33, -4.7, 1.6), (54, -4.6, 1.7), (56.5, -5.6, 2.0), (74, -4.8, 1.6), (95, -4.6, 1.8), (98, -5.6, 1.6), (124, -4.6, 1.7), (126.5, -5.6, 2.0), (139, -4.8, 1.8), (19, -8.5, 2.1), (27, -10.5, 2.4), (30, -7.4, 1.7), (44, -9.0, 2.2), (47, -12.5, 2.5), (60, -8.2, 2.0), (80, -9.5, 2.3), (88, -7.2, 1.8), *(((107, -9.6, 2.2),) if SHOT == "S05" else ()))]), gz, .20, .05, .85, seed=3, feet=False)
rn = np.random.default_rng(31); X_, Y_ = rn.uniform(-328, 250, 17000), rn.uniform(-20, 418, 17000); D_, _s = near_road(X_, Y_); ok = (D_ > 15) | (D_ < -34); X_, Y_, D_ = X_[ok], Y_[ok], D_[ok]; up = []; cell = {}
for x, y, d in zip(X_, Y_, D_):
    c = (int(x // 6.5), int(y // 6.5))
    if c in cell: continue
    cell[c] = 1; k = int(rn.choice((0, 1, 2, 3))); up.append((x, y, gz(x, y) - .3, k, rn.uniform(7.0, 10.0) if d > 0 else rn.uniform(6.0, 8.5)))
Q.put("ACV_wood_line", TP, up, 6); log("trees", len(up))
X_, Y_ = rn.uniform(-1300, 700, 26000), rn.uniform(60, 1650, 26000); ok = (X_ < -310) | (Y_ > 420); X_, Y_ = X_[ok], Y_[ok]; Z_ = np.asarray(C.ground_z(FH, X_, Y_)); ok = Z_ > -85; X_, Y_, Z_ = X_[ok], Y_[ok], Z_[ok]
Q.put("ACV_wood_hills", TP, np.stack([X_, Y_, Z_ - 8, rn.choice((0, 1, 2), len(X_)), rn.uniform(18, 25, len(X_))], -1), 7); log("on the hills", len(X_))
# ---------------------------------------------------------------- the boulders: 5 big worn rocks across the road, a few small ones and earth that came down with them. Only in S06
if SHOT == "S06" or os.environ.get("ROCKS"):
    rock = photo_grey("ACV_boulder", "concrete_wall_006", "#44453f", "#8d8b80", (.86, 1), .42, nstr=1.3); ST = []
    for k in range(6):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1); r = np.random.default_rng(70 + k); cut = r.normal(size=(13, 3)); cut /= np.linalg.norm(cut, axis=1)[:, None]; cd_ = r.uniform(.60, .90, 13); dirs = r.normal(size=(6, 3)); dirs /= np.linalg.norm(dirs, axis=1)[:, None]; am = r.uniform(-.14, .14, 6)
        for v in bm.verts:
            u = np.array(v.co); n_ = u * (1 + float((am * np.clip(dirs @ u, 0, 1) ** 2).sum()))
            for c_, q_ in zip(cut, cd_): n_ = n_ - c_ * max(0.0, float(c_ @ n_) - q_) * .94
            v.co = Vector(n_ * (1 + .012 * math.sin(u[0] * 9 + k) * math.sin(u[1] * 11) * math.sin(u[2] * 8 + 2)))
        me = bpy.data.meshes.new(f"ACV_boulder_{k}"); bm.to_mesh(me); bm.free(); me.materials.append(rock); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); ST.append(me)
    BS = E("ROCK_S", "121")
    for k, (s, d, r, sx, sz, rz) in enumerate(((0, .55, 1.18, 1.18, .84, .4), (-1.3, -1.25, .92, 1.12, .88, 1.9), (.9, 2.15, .98, 1.05, .92, 3.0), (1.9, -.55, .84, 1.2, .95, 4.1), (.6, -2.75, .74, 1.1, .9, 5.2), (-2.7, .9, .30, 1.2, .8, .9), (-2.3, 2.5, .38, 1.1, .8, 2.2), (-3.4, -.6, .17, 1.2, .8, 3.3), (-2.9, -2.2, .24, 1.1, .8, 4.4), (-4.3, 1.7, .14, 1.1, .8, 5.0), (2.8, 1.3, .42, 1.1, .85, 1.1))):
        x, y = at(BS + s, d); o = bpy.data.objects.new(f"ACV_boulder_{k}", ST[k % 6]); C.col().objects.link(o); o.scale = (r * sx, r, r * sz); o.rotation_euler = (random.uniform(-.15, .15), random.uniform(-.15, .15), rz); o.location = (x, y, gz(x, y) + r * sz * .56)
# ---------------------------------------------------------------- midday: a high sun through haze, from the left and the front, a pale teal-grey sky
LOW = (.47, .535, .515); SK = E("SKY", ".62"); Q.sky((.13, .21, .215), LOW, SK, .5); Q.sun(E("SUN", "5.2"), E("ELEV", "38"), E("AZ", "-52" if SHOT == "S05" else "-98"), 1.6, (1.0, .89, .74))
log("recolour", RC.recolour(subjects=[], warm=[], sat=E("SAT", ".20"), support_dim=.95, keep=["ACV_sun"])); P.grey_leaves(.2, .95); Q.green(.5)
Q.air([m for m in bpy.data.materials], E("A0", "14"), E("A1", "900"), E("AM", ".93"), LOW, SK * .98)
for m in bpy.data.materials:      # midday, dry: nothing shines (the clear coat gave white sun patches on the bank and glitter on the leaves)
    if m.node_tree:
        for q in m.node_tree.nodes:
            if q.type == "BSDF_PRINCIPLED": q.inputs["Coat Weight"].default_value = 0; q.inputs["Specular IOR Level"].default_value = .15 if "boulder" not in m.name else .3
for q in farm.node_tree.nodes:
    if q.type == "BSDF_PRINCIPLED": q.inputs["Specular IOR Level"].default_value = 0; q.inputs["Coat Weight"].default_value = 0
# ---------------------------------------------------------------- cameras
sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; cam = C.camera("camA", (0, 0, 2.4), (0, 10, 2), E("LENS", "28" if SHOT == "S05" else "35")); cam.animation_data_clear(); cam.rotation_mode = "QUATERNION"; cam.data.dof.use_dof = False; sc.frame_start, sc.frame_end = 1, FRAMES; qp = None; s = E("S0", "8"); V0 = 5.0 / 24
if SHOT == "S05":
    for f in range(1, FRAMES + 3):                               # steady, then slower and slower over the last 4 s
        u = max(0.0, (f - (FRAMES - 100)) / 100); s += V0 * (1 - .93 * float(SS(u))) if f > 1 else 0; ax, ay = at(s, -.25); bx, by = at(s + 15, .1); z = (gz(ax, ay) + gz(*at(s + 3))) / 2 if f == 1 else z + ((gz(ax, ay) + gz(*at(s + 3))) / 2 - z) * .06
        ca = Vector((ax, ay, z + E("CH", "3.0"))); la = Vector((bx, by, z + .75)); qt = (la - ca).to_track_quat("-Z", "Y"); qt = qt if qp is None or qt.dot(qp) > 0 else -qt; qp = qt; cam.location = ca; cam.rotation_quaternion = qt; cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
    log("from 8 m to", round(s, 1), "m")
else:
    ax, ay = at(E("CS", "106"), E("CD", "-1.5")); bx, by = at(E("ROCK_S", "121") + E("LS", "-.5"), E("LD", ".2")); ca = Vector((ax, ay, gz(ax, ay) + E("CH", "2.5"))); la = Vector((bx, by, gz(bx, by) + E("LZ", ".9"))); cam.location = ca; cam.rotation_quaternion = (la - ca).to_track_quat("-Z", "Y")
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .2; sc.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "start,end", E("EXP", "0"), log)
