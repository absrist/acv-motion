"""CH07 S06: a Bengaluru street from straight above, the morning after the firecrackers (Mac, 26 Dec 2026). Torn paper in grey, cream and dull gold (red is kept for Veerappan), it lies where the long string of crackers burnt;
plain sweet boxes on a step. The camera looks straight down, turns slowly while it rises: only paper, then the street, a cable passes the lens, then the boxes. Nobody, no posters, nothing readable.
  FB1_RES=1920x1080 blender -b --factory-startup -y --python build_ch07_s06_street-above_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); os.environ.setdefault("FB1_FRAMES", "360"); sys.path[:0] = [HERE, os.path.join(VEER, "chapter3")]
import ch03_common as Q, ch03_yard as Y, ch03_trees as T
from ch03_common import *
import ch07_cam as MV
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[street]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d)); rn = random.Random(7); random.seed(7); C.reset(); M = P.materials(); SS = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); r = np.random.default_rng(12)
# ---------------------------------------------------------------- ground: street, kerb, pavement, 2 steps, a stone platform before a house (up in the picture = +x)
asph = photo_grey("ACV_st_asphalt", "asphalt_02", "#3a403f", "#6d736f", (.72, .95), .55, nstr=.8); slab = photo_grey("ACV_st_slab", "concrete_wall_006", "#747a74", "#a3a79e", (.70, .92), .6, nstr=.5); step = photo_grey("ACV_st_step", "concrete_wall_008", "#848980", "#b2b4a8", (.62, .85), .7, nstr=.5); kw = grain(solid("ACV_st_kerb_white", "#b9bcb2", .75), 220, .4, .0012); kb = grain(solid("ACV_st_kerb_black", "#2a2f2e", .75), 220, .4, .0012); gap = solid("ACV_st_gap", "#2b302e", .95)
def gz(x, y): return np.where(x < 2.0, .012 * (1 - (x / 2.0) ** 2) * (np.abs(x) < 6), np.where(x < 3.22, .15, np.where(x < 3.58, .31, .47)))
fz = C.terrain("ACV_st_road", -6, 2.06, -8, 8, (161, 320), lambda X, Y_: .012 * (1 - np.clip(X / 2.0, -1, 1) ** 2) + .004 * Q.fbm(X, Y_, 1.4, 3, 3), asph)
for i in range(-14, 15): b = C.box(f"ACV_st_kerb{i}", (2.085, i * .60 + .1, .07), (.15, .592, .165), kw if i % 2 else kb, .012); C.uv_metres(b)
C.box("ACV_st_bed", (2.8, 0, .06), (1.4, 16, .12), gap, 0)
for i in range(-13, 14):
    for j in range(2): b = C.box(f"ACV_st_pave{i}_{j}", (2.165 + .264 + j * .531, i * .62 + (.31 if j else 0) + r.uniform(-.004, .004), .12 + r.uniform(-.004, .004)), (.522, .611, .06), slab, .006, rot_z=r.uniform(-.006, .006)); C.uv_metres(b)
for i in range(-5, 6): b = C.box(f"ACV_st_step{i}", (3.41, i * 1.42 + .5, .19), (.37, 1.412, .24), step, .012); C.uv_metres(b); b = C.box(f"ACV_st_plat{i}", (4.60, i * 1.10 + .18, .33), (2.03, 1.093, .28), step, .012); C.uv_metres(b)
# ---------------------------------------------------------------- where the long string burnt: a soft curl along the street, soot under it
LN = Q.spline([(-.95, -4.6, 0), (-.45, -3.1, 0), (-.92, -1.9, 0), (.10, -1.0, 0), (.55, .10, 0), (.05, 1.15, 0), (.80, 2.3, 0), (.35, 4.4, 0)], 260)[:, :2] if isinstance(Q.spline([(0, 0, 0), (1, 1, 0)], 3), np.ndarray) else np.array([p[:2] for p in Q.spline([(-.95, -4.6, 0), (-.45, -3.1, 0), (-.92, -1.9, 0), (.10, -1.0, 0), (.55, .10, 0), (.05, 1.15, 0), (.80, 2.3, 0), (.35, 4.4, 0)], 260)])
N, L = asph.node_tree.nodes, asph.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); W_ = 900; gx, gy = np.meshgrid(np.linspace(-2, 2, W_ // 2), np.linspace(-5, 5, W_)); d2 = np.full(gx.shape, 9.0)
for p in LN[::3]: d2 = np.minimum(d2, (gx - p[0]) ** 2 + (gy - p[1]) ** 2)
so = np.exp(-(np.sqrt(d2) / (.13 + .05 * Q.fbm(gx, gy, .5, 3, 8))) ** 2) * (.75 + .5 * Q.fbm(gx, gy, .09, 3, 2)); so = 1 - .80 * np.clip(so, 0, 1); im = bpy.data.images.new("ACV_st_soot", W_ // 2, W_, float_buffer=True); im.colorspace_settings.name = "Non-Color"; a_ = np.ones((W_, W_ // 2, 4), np.float32); a_[..., :3] = so[..., None]; im.pixels.foreach_set(a_.ravel()); im.pack()
gm = N.new("ShaderNodeNewGeometry"); mp = N.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (.5, .5, 0); mp.inputs["Scale"].default_value = (.25, .1, 1); L.new(gm.outputs["Position"], mp.inputs[0]); t = N.new("ShaderNodeTexImage"); t.image = im; t.extension = "EXTEND"; L.new(mp.outputs[0], t.inputs[0]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; L.new(B.inputs["Base Color"].links[0].from_socket, mx.inputs[6]); L.new(t.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], B.inputs["Base Color"])
# ---------------------------------------------------------------- the paper: small torn, curled pieces, 1 mesh per colour
cols = {"grey": ("#8b908b", .34), "cream": ("#c9c4b0", .36), "gold": ("#a08a56", .20), "dark": ("#4a4e4b", .10)}; pm = {k: grain(solid(f"ACV_st_paper_{k}", c, .86), 500, .25, .0003) for k, (c, w) in cols.items()}
def shred(rg, big=1.0):
    """a strip of torn paper, bent around its length: (points, faces)"""
    l, w = rg.uniform(.010, .036) * big, rg.uniform(.006, .015) * big; k = rg.uniform(-95, 95) * (1 if rg.random() < .75 else 2.2) / big; n, m = 6, 2; V = []; tw = rg.uniform(-.9, .9); hh = max(0, .5 * abs(k) * (l / 2) ** 2) if k > 0 else 0
    ed = rg.uniform(-.22, .22, (n + 1, 2)); e0, e1 = rg.uniform(-.3, .3, 2)
    for i in range(n + 1):
        u = (i / n - .5) * l; an = max(-2.4, min(2.4, u * k)); x = math.sin(an) / k if abs(k) > 1e-3 else u; z = (1 - math.cos(an)) / k if abs(k) > 1e-3 else 0
        for j in range(m + 1): v = (j / m - .5) * w * (1 + (ed[i, 0] if j == 0 else ed[i, 1] if j == m else 0)); ex = (e0 if i == 0 else e1 if i == n else 0) * v; q = tw * u / l; V.append((x + ex, v * math.cos(q), z + v * math.sin(q)))
    z0 = min(p[2] for p in V); return [(x, y, z - z0) for x, y, z in V], [(i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j) for i in range(n) for j in range(m)]
PRO = [shred(r, 1.0 if i < 44 else 1.5) for i in range(60)]
def spot():
    u = r.random()
    if u < .60: p = LN[r.integers(len(LN))]; w = abs(r.normal(0, .17)) + .01; a = r.uniform(0, 6.28); return p[0] + w * math.cos(a), p[1] + w * math.sin(a)
    if u < .80: p = LN[r.integers(len(LN))]; w = abs(r.normal(0, .62)); a = r.uniform(0, 6.28); return p[0] + w * math.cos(a), p[1] + w * math.sin(a)
    if u < .93: return 1.995 - abs(r.normal(0, .06)) - .008, r.uniform(-4.5, 4.5)      # the wind pushed it against the kerb
    if u < .985: return r.uniform(2.0, 3.2), r.uniform(-3.5, 3.5)
    return r.uniform(3.2, 4.6), r.uniform(-3, 3)
NP = int(E("PAPER", "26000")); keys = list(cols); cw = np.array([cols[k][1] for k in keys]); bag = {k: ([], []) for k in keys}; heap = {}
for i in range(NP):
    x, y = spot(); k = keys[r.choice(4, p=cw / cw.sum())]; V, F = PRO[r.integers(60)]; a = r.uniform(0, 6.28); cell = (int(x / .022), int(y / .022)); lay = heap.get(cell, 0); heap[cell] = lay + 1
    if lay > 7: continue
    tilt = r.normal(0, .16 + .10 * min(lay, 3)); tilt2 = r.normal(0, .14 + .08 * min(lay, 3)); z = float(gz(x, y)) + .0018 + lay * .0042 + abs(tilt) * .006; flip = -1 if r.random() < .4 else 1; R = Euler((tilt + (math.pi if flip < 0 else 0), tilt2, a)).to_matrix() if "Euler" in globals() else (Matrix.Rotation(a, 3, "Z") @ Matrix.Rotation(tilt2, 3, "Y") @ Matrix.Rotation(tilt + (math.pi if flip < 0 else 0), 3, "X"))
    pts = [R @ Vector(p) for p in V]; dz = -min(p.z for p in pts); VV, FF = bag[k]; o = len(VV); VV += [(x + p.x, y + p.y, z + p.z + dz) for p in pts]; FF += [tuple(o + q for q in f) for f in F]
for k, (VV, FF) in bag.items(): K.mesh(f"ACV_st_paper_{k}", VV, FF, pm[k])
log("paper", sum(len(b[1]) for b in bag.values()))
# a few crackers that didn't burn, still on their string
tubep = grain(solid("ACV_st_cracker", "#97917d", .8), 420, .3, .0004); strg = solid("ACV_st_string", "#c6c0ab", .9)
for c in range(9):
    p = LN[int(28 + c * 25)]; bx, by = p[0] + r.uniform(-.10, .10), p[1] + r.uniform(-.10, .10); a = r.uniform(0, 6.28); z = float(gz(bx, by)) + .022
    for q in range(int(r.integers(3, 8))): sx = (q // 2) * .0105; s = 1 if q % 2 else -1; an = a + s * 1.15 + r.normal(0, .1); x0, y0 = bx + sx * math.cos(a), by + sx * math.sin(a); C.cyl("ACV_st_cracker", (x0 + .004 * math.cos(an), y0 + .004 * math.sin(an), z), (x0 + .040 * math.cos(an), y0 + .040 * math.sin(an), z - .009), .0042, tubep, 12)
    K.tube("ACV_st_string", [(bx - .05 * math.cos(a), by - .05 * math.sin(a), z - .012), (bx, by, z + .003), (bx + .03 * math.cos(a), by + .03 * math.sin(a), z + .003), (bx + .09 * math.cos(a + .5), by + .09 * math.sin(a + .5), z - .012)], .0011, strg, 2)
# loose pieces that the wind moves: they slide, stop, turn over
for i in range(64):
    k = keys[r.choice(4, p=cw / cw.sum())]; V, F = PRO[r.integers(60)]; x = r.uniform(-1.4, 1.7); y = r.uniform(-3.4, 1.8); o = K.mesh(f"ACV_st_loose{i}", V, F, pm[k]); a0 = r.uniform(0, 6.28); f0 = int(r.uniform(5, 250)); n = int(r.uniform(26, 60)); dx, dy = r.uniform(.05, .22), r.uniform(.10, .46)
    if x + dx > 1.9: dx = 1.9 - x
    for f in range(f0, f0 + n + 1, 2): u = (f - f0) / n; e = float(1 - (1 - u) ** 2.2); o.location = (x + dx * e, y + dy * e + .02 * math.sin(6 * u), float(gz(x + dx * e, 0)) + .008 + .020 * abs(math.sin(math.pi * 2.5 * u)) * (1 - u)); o.rotation_euler = (3.1 * 2 * e * (i % 2), .5 * math.sin(9 * u) * (1 - u), a0 + 2.4 * e); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
# ---------------------------------------------------------------- a faded rangoli before the step: dots and 1 looped line in white powder
pw = bpy.data.materials.new("ACV_st_powder"); pw.use_nodes = True; N, L = pw.node_tree.nodes, pw.node_tree.links; B = N["Principled BSDF"]; B.inputs["Base Color"].default_value = (.80, .81, .76, 1); B.inputs["Roughness"].default_value = 1; no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 60; no.inputs["Detail"].default_value = 5; tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], no.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = .30; mr.inputs[2].default_value = .48; mr.inputs[4].default_value = .92; L.new(no.outputs[0], mr.inputs[0]); L.new(mr.outputs[0], B.inputs["Alpha"])
RX, RY = 2.68, -.78
def ribbon(name, pts, w):
    pts = np.asarray(pts); n = len(pts); V, F = [], []
    for i in range(n): d = pts[(i + 1) % n] - pts[i - 1]; d = d / (np.hypot(*d) + 1e-9); ww = w * (1 + .35 * math.sin(i * .9) * r.uniform(.3, 1)); V += [(pts[i][0] - d[1] * ww, pts[i][1] + d[0] * ww, .1562), (pts[i][0] + d[1] * ww, pts[i][1] - d[0] * ww, .1562)]
    for i in range(n): j = (i + 1) % n; F.append((2 * i, 2 * i + 1, 2 * j + 1, 2 * j))
    K.mesh(name, V, F, pw)
th = np.linspace(0, 2 * math.pi, 361)[:-1]
for k_, R0, am, ph in ((8, .25, .075, 0), (8, .25, .075, math.pi)): rr = R0 + am * np.cos(k_ / 2 * th + ph); ribbon("ACV_st_rangoli", np.stack([RX + rr * np.cos(th), RY + rr * np.sin(th)], 1), .0065)
ribbon("ACV_st_rangoli", np.stack([RX + .085 * np.cos(th[::6]), RY + .085 * np.sin(th[::6])], 1), .006)
for i in range(8): a = i * math.pi / 4; [ribbon("ACV_st_dot", np.stack([RX + q * math.cos(a + o) + .006 * np.cos(th[::40]), RY + q * math.sin(a + o) + .006 * np.sin(th[::40])], 1), .006) for q, o in ((.25, math.pi / 8), (.37, 0), (.155, 0))]
# ---------------------------------------------------------------- the sweet boxes: plain card, thin string, 1 is open
card = grain(solid("ACV_st_box", "#cfc9b4", .72), 260, .15, .0004); card2 = grain(solid("ACV_st_box2", "#b0a98f", .74), 260, .15, .0004); inn = solid("ACV_st_box_in", "#ddd9c9", .6); twine = solid("ACV_st_twine", "#8c7a4c", .9); sweet = grain(FB.flat("ACV_st_sweet", FB.srgb("#c29a4a"), rough=.5), 700, .5, .0012)
def sbox(x, y, z, yaw, mat, tie=True, w=.235, d=.165, h=.062):
    y_ = math.radians(yaw); C.box("ACV_st_box", (x, y, z + h / 2 - .002), (w - .004, d - .004, h - .004), mat, .0025, rot_z=y_); C.box("ACV_st_box_lid", (x, y, z + h - .015), (w, d, .030), mat, .003, rot_z=y_); c, s = math.cos(y_), math.sin(y_); Wd = lambda a, b, q: (x + a * c - b * s, y + a * s + b * c, z + q); e = .0015
    if tie:
        K.tube("ACV_st_twine", [Wd(-w / 2 - e, .006, .002), Wd(-w / 2 - e, .006, h + e), Wd(w / 2 + e, -.004, h + e), Wd(w / 2 + e, -.004, .002)], .0011, twine, 2); K.tube("ACV_st_twine", [Wd(.010, -d / 2 - e, .002), Wd(.010, -d / 2 - e, h + e), Wd(-.006, d / 2 + e, h + e), Wd(-.006, d / 2 + e, .002)], .0011, twine, 2)
        for sg in (-1, 1): K.tube("ACV_st_bow", [Wd(0, 0, h + .002)] + [Wd(.022 * math.sin(q) * sg, .013 * math.sin(2 * q) + .010 * math.sin(q), h + .005) for q in np.linspace(.2, 2.9, 14)] + [Wd(0, 0, h + .003)], .0011, twine, 2)
ST = .31
sbox(3.40, .02, ST, 6, card); sbox(3.395, .015, ST + .063, -4, card2); sbox(3.405, .03, ST + .126, 13, card); sbox(3.42, .235, ST, -7, card2); sbox(3.415, .24, ST + .063, 5, card); sbox(3.86, .17, .47, 24, card, True)
ox, oy, oa = 3.385, .475, math.radians(-14); c, s = math.cos(oa), math.sin(oa); Wo = lambda a, b, q: (ox + a * c - b * s, oy + a * s + b * c, ST + q); C.box("ACV_st_open_b", Wo(0, 0, .002), (.231, .161, .003), inn, 0, rot_z=oa)
for a, b, w, d in ((-.114, 0, .003, .161), (.114, 0, .003, .161), (0, -.079, .231, .003), (0, .079, .231, .003)): C.box("ACV_st_open_w", Wo(a, b, .029), (w, d, .056), card, 0, rot_z=oa)
for a, b in ((-.080, .045), (-.034, .047), (-.078, -.004), (.012, .043), (.071, -.046)): q = C.scatter if False else None; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=.0205); [setattr(v, "co", v.co * (1 + .05 * float(Q.fbm(np.array([v.co.x * 90 + a * 99]), np.array([v.co.y * 90 + v.co.z * 70]), 1, 2, 3)[0]))) for v in bm.verts]; o = FB.new_obj("ACV_st_sweet", bm, [sweet], smooth=True); o.location = Wo(a, b, .023)
lx, ly, la = 3.66, .66, math.radians(33); C.box("ACV_st_lid", (lx, ly, .474), (.235, .165, .003), inn, 0, rot_z=la)
for a, b, w, d in ((-.117, 0, .002, .165), (.117, 0, .002, .165), (0, -.082, .235, .002), (0, .082, .235, .002)): C.box("ACV_st_lid_w", (lx + a * math.cos(la) - b * math.sin(la), ly + a * math.sin(la) + b * math.cos(la), .487), (w, d, .028), card, 0, rot_z=la)
# ---------------------------------------------------------------- above the street: 3 cables pass the lens, a tree throws its shadow
cab = solid("ACV_st_cable", "#171b1b", .5)
for xo, z, sag, w in ((.62, 4.1, .10, .011), (.92, 4.35, .12, .008), (2.32, 5.0, .10, .013)): K.tube("ACV_st_cable", [(xo + .16 * t, t * 9, z + sag * t * t * 4) for t in np.linspace(-1, 1, 30)], w, cab, 3)
Q.put("ACV_wood_street", C.tree_protos(), [(9.4, 21.2, 0, 0, 8.0)], 3)
RC.recolour(subjects=["ACV_st_paper_gold", "ACV_st_sweet", "ACV_st_twine", "ACV_st_box", "ACV_st_loose"], warm=[], warm_emit=[], subject_sat=.55, sat=.14, keep=["ACV_sun"])
for m in bpy.data.materials:
    for q in (m.node_tree.nodes if m.node_tree else []):
        if q.type == "BSDF_PRINCIPLED": q.inputs["Coat Weight"].default_value = 0
# ---------------------------------------------------------------- light: a low sun along the street
Q.sky((.16, .21, .22), (.36, .43, .42), E("SKY", "1.0"), .5); sn = Q.sun(E("SUN", "4.2"), 21, 24, 1.1, (1.0, .80, .56)); sn.data.color = (1.0, .79, .55); sc = bpy.context.scene
Hx = lambda x, y, h: (x, y, h)
def down(x, y, h, x2=None, y2=None): return (x, y, h), (x + 1e-4, y, 0)       # straight down; up in the picture stays +x turned by the roll
kk = [(0, (-.28, -2.05, 1.75), 60), (.30, (.02, -1.66, 2.5), 46), (.62, (.95, -.90, 4.0), 25), (1, (2.93, .16, 6.0), 0)]      # v2: starts higher and turns less, at an even speed (v1: 36 pixels per frame)
class _K: pass
cd = MV.path(FRAMES, [(t, p, (p[0], p[1] + .0001, 0), (p[0], p[1], .02), a, 50) for t, p, a in kk], fstop=E("FST", "4.5"), a=.12, hold=12, even=E("EVEN", "1")); cam = cd; cam.rotation_mode = "XYZ"
act = cam.animation_data.action.layers[0].strips[0].channelbags[0]; [act.fcurves.remove(fc) for fc in list(act.fcurves) if "rotation" in fc.data_path]
for f in range(1, FRAMES + 1): u = MV.LAST[f - 1]; a = float(MV.curve([q[0] for q in kk], [[q[2]] for q in kk], u)[0]); cam.rotation_euler = (0, 0, math.radians(-90 + a)); cam.keyframe_insert("rotation_euler", frame=f)
sc.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "1,180,360", E("EXP", "-.1"), log)
