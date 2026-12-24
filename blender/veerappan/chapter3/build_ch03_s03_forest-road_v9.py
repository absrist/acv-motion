"""CH03_S03_forest-road v9 (24 Dec, the PC's 21:19 note on v8: the slopes' ground was pulled into streaks). The leaves are laid along the slope now, and on the right, where we look almost along the ground, they are stretched the way we look, so they read round. The rest is v8. v8: the ground is a forest floor now: 1 calm scan of dry leaves and earth, darker under the trees, low bushes in 4 groups, trees on the left slope down to the road and out of the frame, no ring on the trunks. The road, light, mist and move are v7's.
Palar to Gopinatham, 9 April 1993. The stretch is OUR READING (about 4 km past Palar bridge). No bus, no blast, no wreck. 20 s."""
import os, sys
os.environ.setdefault("FB1_FRAMES", "480")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch03_common as Q, ch03_trees as T
from ch03_common import *
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[road]", *a, flush=True)
C.reset(); M = P.materials(); E = lambda k, d: float(os.environ.get(k, d))
T.FADE = True; soil = photo_grey("ACV_slope_soil", "ms_dried_leaves_sticks", "#25271f", "#76705c", (.93, 1), .42, nstr=.9)
bark = FB.photo_mat("ACV_bare_bark", FB.pbr_paths("ACV_bark_tamarind", FB.VIL), (.5, .5, 1), rough=(.7, .95), bump=(.7, .006), coat=(0, .3), gain=1.2)
cx = lambda y: 5.5 * np.sin(np.asarray(y, float) * .017 + .35) - 5.5 * math.sin(.35) + 2.2 * np.sin(np.asarray(y, float) * .041)
WL = -20.0; HW = 118.0; xr = lambda Y: 215 + .10 * np.asarray(Y, float) - np.clip(np.asarray(Y, float) - 700, 0, None) ** 2 * .0007
def planes(X, Y, f, c, rot=.42):
    """any land as big flat planes: its height only at the corners of a triangle net (c metres), straight in between"""
    X, Y = np.asarray(X, float), np.asarray(Y, float); a, b = math.cos(rot), math.sin(rot); U, V = (X * a + Y * b) / c, (-X * b + Y * a) / c; i, j = np.floor(U), np.floor(V); u, v = U - i, V - j; odd = (i + j) % 2 == 1
    def g(p, q): du, dv = .30 * np.sin(p * 12.9 + q * 78.2), .30 * np.sin(p * 39.3 + q * 11.1); s, t = (p + du * .0) * c, (q + dv * .0) * c; return f(s * a - t * b, s * b + t * a) + .10 * c * du * np.where(True, 1, 0)
    A, B, D, F_ = g(i, j), g(i + 1, j), g(i, j + 1), g(i + 1, j + 1); u2 = np.where(odd, 1 - u, u); A, B, D, F_ = np.where(odd, B, A), np.where(odd, A, B), np.where(odd, F_, D), np.where(odd, D, F_)
    return np.where(u2 + v < 1, A + (B - A) * u2 + (D - A) * v, F_ + (D - F_) * (1 - u2) + (B - F_) * (1 - v))
def base(X, Y):
    d = X - cx(Y); up = np.clip((-d - 3.0) / 160, 0, 1) ** .95 * 80 + 1.6 * np.clip((-d - 3.0) / 3.0, 0, 1); dn = -np.clip((d - 3.6) / 46, 0, 1) ** .95 * 15; near_ = xr(Y) - HW
    dn = dn - 5.3 * np.clip((d - 46) / np.maximum(near_ - cx(Y) - 46, 8), 0, 1.7) ** 1.1; return up + dn + 1.1 * Q.fbm(X, Y, 26, 2, 3) * np.clip((np.abs(d) - 4) / 8, 0, 1) * (1 - .85 * np.clip((d - 42) / 35, 0, 1))
def H(X, Y):
    d = X - cx(Y); w = np.clip((np.abs(d) - 2.9) / 2.6, 0, 1); w = w * w * (3 - 2 * w); f = planes(X, Y, base, 7.5); f = f + (planes(X, Y, base, 17, .9) - f) * np.clip((np.abs(d) - 16) / 10, 0, 1)
    sh = np.clip((np.abs(base(X, Y) - WL) - 1.2) / 2.5, 0, 1); f = base(X, Y) * (1 - sh) + f * sh      # a clean shoreline
    n_ = np.clip((np.abs(d) - 6.5) / 4, 0, 1); f = base(X, Y) * (1 - n_) + f * n_
    return f * w + (1 - w) * (-.06 * (np.exp(-((d - .85) / .30) ** 2) + np.exp(-((d + .85) / .30) ** 2)) + .03 * Q.fbm(X, Y, 5, 2, 5))
near, FN = C.terrain("ACV_road_near", -22, 26, -8, 345, (380, 1900), H, soil); land, FL = C.terrain("ACV_slope", -260, 330, -20, 620, (590, 640), lambda X, Y: H(X, Y) - .06 - 1.2 * np.clip(np.minimum(np.minimum(X + 21, 25 - X), 343 - Y) / 2.0, 0, 1), soil)
bg = soil.copy(); bg.name = "ACV_road_blend"; near.data.materials.clear(); near.data.materials.append(bg); a = near.data.attributes.new("edge", "FLOAT", "POINT"); co = np.empty(len(near.data.vertices) * 3, np.float32); near.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)      # the pale road fades into the slope's soil: one clean, slightly wavy edge
dd = np.abs(co[:, 0] - cx(co[:, 1])); a.data.foreach_set("value", np.clip((dd - 2.2 - .22 * np.sin(co[:, 1] * .9) * np.sin(co[:, 1] * .31)) / .8, 0, 1).astype(np.float32))
N, L = bg.node_tree.nodes, bg.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); src = B.inputs["Base Color"].links[0].from_socket; at = N.new("ShaderNodeAttribute"); at.attribute_name = "edge"; mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; br = N.new("ShaderNodeMix"); br.data_type = "RGBA"; br.inputs[6].default_value = (.150, .152, .118, 1); br.inputs[7].default_value = (.45, .43, .33, 1); mp_ = N.new("ShaderNodeMapping"); mp_.inputs["Scale"].default_value = (.24,) * 3; L.new(N.new("ShaderNodeTexCoord").outputs["Object"], mp_.inputs[0])
def tex_(kind):      # the road keeps its sand scan
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(K.TEX, f"gravelly_sand_{kind}_2k.jpg"), check_existing=True); t.projection = "BOX"; t.projection_blend = .2; L.new(mp_.outputs[0], t.inputs[0]); return t
gd, gn = tex_("diff"), tex_("nor_gl"); gn.image.colorspace_settings.name = "Non-Color"; bw_ = N.new("ShaderNodeRGBToBW"); L.new(gd.outputs[0], bw_.inputs[0]); mr_ = N.new("ShaderNodeMapRange"); px = np.empty(gd.image.size[0] * gd.image.size[1] * gd.image.channels, np.float32); gd.image.pixels.foreach_get(px); px = px.reshape(-1, gd.image.channels)[::37, :3]; px = np.where(px <= .04045, px / 12.92, ((px + .055) / 1.055) ** 2.4) @ np.array([.2126, .7152, .0722], np.float32); mr_.inputs["From Min"].default_value, mr_.inputs["From Max"].default_value = (float(q) for q in np.percentile(px, (3, 97))); L.new(bw_.outputs[0], mr_.inputs[0]); L.new(mr_.outputs[0], br.inputs[0])
nm_ = N.new("ShaderNodeNormalMap"); nm_.inputs["Strength"].default_value = 1.2; L.new(gn.outputs[0], nm_.inputs["Color"]); mn = N.new("ShaderNodeMix"); mn.data_type = "VECTOR"; L.new(at.outputs["Fac"], mn.inputs[0]); L.new(nm_.outputs[0], mn.inputs[4]); L.new(B.inputs["Normal"].links[0].from_socket, mn.inputs[5]); L.new(mn.outputs[1], B.inputs["Normal"])
L.new(at.outputs["Fac"], mx.inputs[0]); L.new(br.outputs[2], mx.inputs[6]); L.new(src, mx.inputs[7]); L.new(mx.outputs[2], B.inputs["Base Color"])
# the ground scan's own map: across = metres along the slope (not flat metres), and right of the road stretched along the line of sight
ST, VA, SCL = E("ST", "2.4"), math.radians(E("VA", "36")), E("SCL", ".42")
for o_ in (near, land):
    v_ = np.empty(len(o_.data.vertices) * 3, np.float32); o_.data.vertices.foreach_get("co", v_); v_ = v_.reshape(-1, 3).astype(float); nx = int(np.argmax(np.abs(np.diff(v_[:, 1])) > 1e-4)) + 1; assert len(v_) % nx == 0, nx
    g_ = v_.reshape(-1, nx, 3); st_ = np.sqrt(np.diff(g_[:, :, 0], axis=1) ** 2 + np.diff(g_[:, :, 2], axis=1) ** 2); s_ = np.concatenate([np.zeros((len(g_), 1)), np.cumsum(st_, 1)], 1); d_ = g_[:, :, 0] - cx(g_[:, :, 1]); i0 = np.argmin(np.abs(d_), 1); s_ = s_ - s_[np.arange(len(g_)), i0][:, None]; y_ = g_[:, :, 1]
    r_ = d_ > 0; al, ac = s_ * math.sin(VA) + y_ * math.cos(VA), s_ * math.cos(VA) - y_ * math.sin(VA); U_, V_ = np.where(r_, ac, s_) * SCL, np.where(r_, al / ST, y_ / E("STL", "1.7")) * SCL; o_.data.attributes.new("grz", "FLOAT", "POINT").data.foreach_set("value", np.clip((np.abs(d_) - 3.6) / 2.6, 0, 1).reshape(-1).astype(np.float32))
    o_.data.attributes.new("guv", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.stack([U_, V_, U_ * 0], -1).reshape(-1).astype(np.float32))
for m in (soil, bg):
    N, L = m.node_tree.nodes, m.node_tree.links; ga = N.new("ShaderNodeAttribute"); ga.attribute_name = "guv"
    for t in [n for n in N if n.type == "TEX_IMAGE" and "ms_dried" in n.image.filepath + n.image.name]:       # the road's edge keeps the plain mapping, the slopes melt into the new one
        t2 = N.new("ShaderNodeTexImage"); t2.image = t.image; t2.projection = "FLAT"; L.new(ga.outputs["Vector"], t2.inputs[0]); gm = N.new("ShaderNodeAttribute"); gm.attribute_name = "grz"; m2 = N.new("ShaderNodeMix"); m2.data_type = "RGBA"; to = [k.to_socket for k in t.outputs[0].links]; L.new(gm.outputs["Fac"], m2.inputs[0]); L.new(t.outputs[0], m2.inputs[6]); L.new(t2.outputs[0], m2.inputs[7]); [L.new(m2.outputs[2], q) for q in to]
gz = lambda x, y: float(C.ground_z(FN if -21 < x < 25 and -7 < y < 343 else FL, np.array([x]), np.array([y]))[0])
wat = P.water(); wat.name = "ACV_river"; B = wat.node_tree.nodes["Principled BSDF"]; B.inputs["Base Color"].default_value = (.022, .045, .046, 1); B.inputs["Roughness"].default_value = .32; C.plane("ACV_river", 30, 900, -200, 2200, WL, wat)
def far(X, Y):
    dr = np.abs(X - xr(Y)) - HW; z = WL + np.clip(dr, -30, 48) * .13; e = np.clip((dr - 30) / 210, 0, 1); return z + e * e * (3 - 2 * e) * (.75 + .5 * Q.fbm(X, Y, 420, 3, 8, True)) * sum((h + 24) * np.exp(-np.abs((X - px) / wx) ** 1.7 - ((Y - py) / wy) ** 2) for px, py, h, wx, wy in ((620, 1250, 105, 300, 300), (1050, 800, 150, 380, 420), (380, 1950, 190, 560, 260), (-900, 1500, 230, 420, 420), (1300, 1500, 220, 480, 460), (900, 250, 95, 330, 420), (1000, 2150, 240, 500, 200)))
def farp(X, Y): dr = np.abs(X - xr(Y)) - HW; w = np.clip((dr - 10) / 60, 0, 1); return far(X, Y) * (1 - w) + planes(X, Y, far, 95, .3) * w
farm = photo_grey("ACV_hills_far", "dry_ground_01", "#30352f", "#565a51", (.9, 1), .012, nstr=.5); C.terrain("ACV_hills_far", -900, 1900, 640, 2300, (560, 340), farp, farm); C.terrain("ACV_hills_far2", 215, 1900, -300, 641, (420, 260), farp, farm); log("land")

at_ = lambda y, d: (float(cx(y)) + d, y)
TP = C.tree_protos(); LF = T.tidy(TP); [o.data.materials.__setitem__(0, bark) for o in LF]; BR = T.bare(bark); rows = lambda L_: [(*at_(y, d), k, s) for y, d, k, s in L_]
# 4 groups, half leafy, half bare, one bark for all. On the sun's side (right) mostly bare, so the light still reaches the road
T.plant("ACV_wood_bare", BR, rows(((19, 8.8, 0, 8.4), (27, 13.0, 4, 6.6), (49, 9.2, 1, 9.2), (38, -11.0, 3, 7.2), (60, -12.5, 5, 8.6), (67, -21, 1, 7.4), (90, -13.5, 0, 7.8), (73, 11.0, 4, 8.0), (108, 8.6, 2, 8.8), (117, 13.5, 0, 7.0), (119, -9.2, 4, 8.2), (137, -10.0, 5, 7.4), (165, -9.4, 3, 8.6), (183, 10.0, 2, 8.0), (16, -11.5, 2, 9.6), (29, -6.2, 5, 8.0), (44, -8.6, 5, 9.0), (70, -9.0, 0, 8.6), (111, -5.8, 1, 8.6), (126, -6.0, 3, 8.2), (147, -6.0, 0, 8.4))), gz, .15, .16, seed=4)
T.plant("ACV_wood_leafy", LF, rows(((37, 17.0, 1, 7.4), (31, -17.0, 0, 8.2), (46, -20, 1, 7.6), (80, -10.5, 2, 7.2), (85, 20.0, 1, 8.2), (55, -28, 2, 8.6), (101, 12.5, 0, 7.8), (127, 11.5, 1, 8.4), (111, -12.5, 1, 7.8), (128, -15.5, 0, 8.8), (157, -13.0, 2, 8.6), (177, -16.0, 1, 9.2), (172, 12.5, 0, 8.6), (13, -8.4, 0, 9.4), (23, -10.4, 1, 9.0), (34, -8.8, 2, 8.8), (56, -9.4, 1, 8.8), (66, -13.0, 0, 9.2), (92, -8.8, 1, 8.4), (19, -6.0, 2, 7.6), (39, -6.0, 0, 7.8), (62, -6.2, 2, 8.0), (105, -6.6, 2, 8.4), (117, -6.3, 0, 8.2), (134, -6.4, 1, 8.6), (109, -14.5, 1, 9.0))), gz, .15, .06, seed=8)
bush = [(16, -5.8, 1.5), (18, -6.9, 2.1), (20.5, -5.7, 1.2), (21, -8.0, 1.8), (31, 6.0, 1.5), (33, 7.4, 2.0), (35.5, 6.2, 1.1), (50, -5.8, 1.4), (52, -7.0, 2.1), (54.5, -6.0, 1.7), (56, -8.2, 1.5), (74, 6.1, 1.7), (76.5, 7.4, 2.2), (79, 6.0, 1.2), (104, -4.7, 1.3), (106.5, -5.4, 1.9), (109, -4.8, 1.5), (113.5, -4.9, 1.2), (122, 6.0, 1.8), (125, 7.2, 2.1), (150, -6.0, 1.9), (153, -7.0, 2.1)]
T.plant("ACV_wood_bush", LF, rows([(y, d, 5, s) for y, d, s in bush]), gz, .20, .05, .85, seed=3, feet=False)
rn = np.random.default_rng(31); up = [(*at_(y, d), int(k), s) for y, d, k, s in zip(np.linspace(66, 335, 64) + rn.uniform(-3, 3, 64), -rn.uniform(18, 66, 64), rn.choice((0, 1, 2, 3), 64), rn.uniform(7.0, 10.0, 64))]
Q.put("ACV_wood_line", TP, [(x, y, gz(x, y) - .3, k, s) for x, y, k, s in up], 6)      # up the slope and round the bend, into the mist
g_ = 27.0; X_, Y_ = np.meshgrid(np.arange(-420, 1700, g_), np.arange(60, 2150, g_)); X_, Y_ = (X_ + rn.uniform(-.42, .42, X_.shape) * g_).ravel(), (Y_ + rn.uniform(-.42, .42, X_.shape) * g_).ravel(); Z_ = farp(X_, Y_); an = np.degrees(np.arctan2(X_, Y_)); ok = (Z_ > WL + 4) & (an > -14) & (an < 62) & (np.abs(X_ - xr(Y_)) > HW + 34) & ((Y_ > 660) | (X_ > 330)); X_, Y_, Z_ = X_[ok], Y_[ok], Z_[ok]
FAR = bpy.data.collections.new("ACV_far_protos"); C.col().children.link(FAR); fm = {}
for o in LF[:3]:      # dull copies: nothing sparkles across the water
    q = o.copy(); q.data = o.data.copy(); FAR.objects.link(q)
    for i, m in enumerate(q.data.materials):
        if m.name not in fm: fm[m.name] = m.copy(); fm[m.name].name = m.name + "_far"
        q.data.materials[i] = fm[m.name]
bpy.context.view_layer.layer_collection.children[FAR.name].exclude = True
Q.put("ACV_wood_hills", FAR, np.stack([X_, Y_, Z_ - 9.5, rn.choice((0, 1, 2), len(X_)), rn.uniform(18, 25, len(X_))], -1), 7); log("trees", len(up), "on the hills", len(X_))

# darker, softer ground under every tree and bush
pts = [(o.matrix_world.translation.x, o.matrix_world.translation.y, (.30 if "bush" not in o.name else .42) * o.matrix_world.to_scale().x) for o in bpy.data.objects if o.name.startswith(("ACV_wood_bare_", "ACV_wood_leafy_", "ACV_wood_bush_"))] + [(x, y, 2.6) for x, y, k, s_ in up]
for o_ in (near, land):
    v_ = np.empty(len(o_.data.vertices) * 3, np.float32); o_.data.vertices.foreach_get("co", v_); v_ = v_.reshape(-1, 3); u_ = np.zeros(len(v_))
    for x, y, r in pts: q = np.nonzero((np.abs(v_[:, 0] - x) < 3 * r) & (np.abs(v_[:, 1] - y) < 3 * r))[0]; u_[q] = 1 - (1 - u_[q]) * (1 - .85 * np.exp(-((v_[q, 0] - x) ** 2 + (v_[q, 1] - y) ** 2) / (r * r)))
    o_.data.attributes.new("under", "FLOAT", "POINT").data.foreach_set("value", u_.astype(np.float32))
for m in (soil, bg):
    N, L = m.node_tree.nodes, m.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); src = B.inputs["Base Color"].links[0].from_socket; at = N.new("ShaderNodeAttribute"); at.attribute_name = "under"; g_n = N.new("ShaderNodeNewGeometry"); ns = N.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = .22; ns.inputs["Detail"].default_value = 4; L.new(g_n.outputs["Position"], ns.inputs["Vector"]); ad = N.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.use_clamp = True; ad.inputs[1].default_value = .9; sb = N.new("ShaderNodeMapRange"); sb.inputs[1].default_value = .44; sb.inputs[2].default_value = .64; sb.inputs[4].default_value = .75; L.new(ns.outputs["Fac"], sb.inputs[0]); L.new(at.outputs["Fac"], ad.inputs[0]); L.new(sb.outputs[0], ad.inputs[2]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[7].default_value = (.30, .31, .27, 1); L.new(ad.outputs[0], mx.inputs[0]); L.new(src, mx.inputs[6]); L.new(mx.outputs[2], B.inputs["Base Color"])
LOW = (.44, .515, .50); bg_ = Q.sky((.10, .17, .18), LOW, E("SKY", ".9"), .45); Q.sun(E("SUN", "5.0"), E("ELEV", "24"), E("AZ", "66"), 1.5, (1.0, .87, .70))      # a lower sun than the real 11 o'clock: the look, on the PC's note
log("recolour", RC.recolour(subjects=[], warm=[], sat=.14, support_dim=.95, keep=["ACV_river", "ACV_sun"])); P.grey_leaves(.2, .95); Q.green(.5); Q.air([m for m in bpy.data.materials if m.name in ("ACV_slope_soil", "ACV_road_blend", "ACV_bare_bark", "ACV_bare_bark_foot")], E("A0", "30"), E("N1", "900"), .62, LOW, E("SKY", ".9") * .98); Q.air(list(bpy.data.materials), E("A0", "30"), E("A1", "1900"), .90, LOW, E("SKY", ".9") * .98)
for q in [n for m in [farm] + list(fm.values()) for n in m.node_tree.nodes]:
    if q.type == "BSDF_PRINCIPLED": q.inputs["Specular IOR Level"].default_value = 0; q.inputs["Coat Weight"].default_value = 0
sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
cam = C.camera("camA", (0, 0, 2.4), (0, 10, 2), 28); cam.animation_data_clear(); cam.rotation_mode = "QUATERNION"; dist = 0.0; V0 = 5.0 / 24
for f in range(1, FRAMES + 1):                                   # v5's move: steady, then the bus brakes over the last 2.2 s
    u = max(0.0, (f - (FRAMES - 78)) / 54); dist += V0 * max(0.0, 1 - u) if u > 0 else V0; y = dist; x = float(cx(y)); ya = y + 17
    ca = Vector((x + .15, y, 4.3)); la = Vector((float(cx(ya)) * .75 + x * .25 + 3.4, ya, .55)); cam.location = ca; cam.rotation_quaternion = (la - ca).to_track_quat("-Z", "Y"); cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
log("metres travelled", round(dist, 1)); sc.frame_start, sc.frame_end = 1, FRAMES; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .2; sc.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "start,end", E("EXP", "-.1"), log)
