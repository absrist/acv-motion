"""CH03_S03_forest-road v6 (24 Dec, the user, through the PC: "low poly, minimal with real textures not the real or CGI looking ones"; the PC's 19:44 rules)
1 bare road, 1 slope, the water, the hills as big planes. 8 bare trees with thick, simple branches, 10 leafy clumps. No dry grass, no pebbles, no fallen leaves. More mist, a lower sun, the camera a bit higher.
Palar to Gopinatham, 9 April 1993. The stretch is OUR READING (about 4 km past Palar bridge). No bus, no blast, no wreck. The same road line, river and move as v5: about 5 m a second, stops on the last second. 20 s."""
import os, sys
os.environ.setdefault("FB1_FRAMES", "480")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch03_common as Q
from ch03_common import *
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[road]", *a, flush=True)
C.reset(); M = P.materials(); E = lambda k, d: float(os.environ.get(k, d))
soil = photo_grey("ACV_slope_soil", "gravelly_sand", "#34362f", "#5c5b50", (.93, 1), .24, nstr=1.2)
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
    n_ = np.clip((np.abs(d) - 6.5) / 4, 0, 1); f = base(X, Y) * (1 - n_) + f * n_
    return f * w + (1 - w) * (-.06 * (np.exp(-((d - .85) / .30) ** 2) + np.exp(-((d + .85) / .30) ** 2)) + .03 * Q.fbm(X, Y, 5, 2, 5))
near, FN = C.terrain("ACV_road_near", -22, 26, -8, 345, (380, 1900), H, soil); land, FL = C.terrain("ACV_slope", -260, 330, -20, 620, (590, 640), lambda X, Y: H(X, Y) - .06 - 1.2 * np.clip(np.minimum(np.minimum(X + 21, 25 - X), 343 - Y) / 2.0, 0, 1), soil)
bg = soil.copy(); bg.name = "ACV_road_blend"; near.data.materials.clear(); near.data.materials.append(bg); a = near.data.attributes.new("edge", "FLOAT", "POINT"); co = np.empty(len(near.data.vertices) * 3, np.float32); near.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)      # the pale road fades into the slope's soil: one clean, slightly wavy edge
dd = np.abs(co[:, 0] - cx(co[:, 1])); a.data.foreach_set("value", np.clip((dd - 2.2 - .22 * np.sin(co[:, 1] * .9) * np.sin(co[:, 1] * .31)) / .8, 0, 1).astype(np.float32))
N, L = bg.node_tree.nodes, bg.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); src = B.inputs["Base Color"].links[0].from_socket; at = N.new("ShaderNodeAttribute"); at.attribute_name = "edge"; mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; br = N.new("ShaderNodeMix"); br.data_type = "RGBA"; br.blend_type = "MULTIPLY"; br.inputs[0].default_value = 1; br.inputs[7].default_value = (4.2, 4.1, 3.9, 1); L.new(src, br.inputs[6]); L.new(at.outputs["Fac"], mx.inputs[0]); L.new(br.outputs[2], mx.inputs[6]); L.new(src, mx.inputs[7]); L.new(mx.outputs[2], B.inputs["Base Color"])
gz = lambda x, y: float(C.ground_z(FN if -21 < x < 25 and -7 < y < 343 else FL, np.array([x]), np.array([y]))[0])
wat = P.water(); wat.name = "ACV_river"; B = wat.node_tree.nodes["Principled BSDF"]; B.inputs["Base Color"].default_value = (.022, .045, .046, 1); B.inputs["Roughness"].default_value = .32; C.plane("ACV_river", 30, 900, -200, 2200, WL, wat)
def far(X, Y):
    dr = np.abs(X - xr(Y)) - HW; z = WL + np.clip(dr, -30, 48) * .13; e = np.clip((dr - 30) / 210, 0, 1); return z + e * e * (3 - 2 * e) * (.75 + .5 * Q.fbm(X, Y, 420, 3, 8, True)) * sum((h + 24) * np.exp(-np.abs((X - px) / wx) ** 1.7 - ((Y - py) / wy) ** 2) for px, py, h, wx, wy in ((620, 1250, 105, 300, 300), (1050, 800, 150, 380, 420), (380, 1950, 190, 560, 260), (-900, 1500, 230, 420, 420), (1300, 1500, 220, 480, 460), (900, 250, 95, 330, 420), (1000, 2150, 240, 500, 200)))
def farp(X, Y): dr = np.abs(X - xr(Y)) - HW; w = np.clip((dr - 10) / 60, 0, 1); return far(X, Y) * (1 - w) + planes(X, Y, far, 95, .3) * w
farm = photo_grey("ACV_hills_far", "dry_ground_01", "#30352f", "#565a51", (.9, 1), .012, nstr=.5); C.terrain("ACV_hills_far", -900, 1900, 640, 2300, (560, 340), farp, farm); C.terrain("ACV_hills_far2", 215, 1900, -300, 641, (420, 260), farp, farm); log("land")

def thick_trees(mat, kinds=4, seed=9):
    """bare trees of thick, simple limbs: a trunk, 2 or 3 forks, few ends, every fork closed. About 1 unit high"""
    rn = random.Random(seed); coll = bpy.data.collections.new("ACV_bare_protos"); C.col().children.link(coll)
    for k in range(kinds):
        runs = []
        def grow(p, d, l, r, dep, turn):
            q = p + d * l * .5 + Vector((rn.gauss(0, .07) * l, rn.gauss(0, .07) * l, 0)); e = p + d * l + Vector((0, 0, .08 * l)); r1 = r * (.70 if dep < 4 else .35); runs.append(([tuple(v) for v in Q.spline([p, q, e], 8)], r, r1, 10 if dep < 2 else 8))
            if dep >= 4: return
            runs.append(([(e.x, e.y, e.z + r1 * 1.02 * z) for z in (-1.0, -.86, -.5, 0, .5, .86, 1.0)], r1 * 1.02, r1 * 1.02, -10)); m = 3 if dep == 0 and k % 2 == 0 else 2
            for i in range(m): a_ = turn + i * 6.283 / m + rn.uniform(-.3, .3); w = rn.uniform(.62, 1.0); grow(e, (d + Vector((math.cos(a_) * w, math.sin(a_) * w, .10))).normalized(), l * rn.uniform(.60, .82), r1 * (.92 if i == 0 else .78), dep + 1, a_ + 1.35)
        grow(Vector((0, 0, -.03)), Vector((rn.gauss(0, .10), rn.gauss(0, .10), 1)).normalized(), rn.uniform(.32, .40), rn.uniform(.034, .042), 0, rn.uniform(0, 6))
        o = Q.tubes(f"ACV_bare_{k}", runs, mat); C.col().objects.unlink(o); coll.objects.link(o)
    bpy.context.view_layer.layer_collection.children[coll.name].exclude = True; return coll
at_ = lambda y, d: (float(cx(y)) + d, y)
Q.put("ACV_bare", thick_trees(bark), [(*at_(y, d), gz(*at_(y, d)) - .10, k, s) for y, d, k, s in ((19, 8.6, 0, 8.0), (44, -11.5, 1, 7.0), (47, 9.4, 2, 8.8), (70, -12, 3, 7.4), (82, 8.8, 1, 7.6), (109, 9.2, 0, 8.6), (118, -9.8, 2, 8.0), (141, 9.6, 3, 8.4))], 12)
Q.put("ACV_clumps", C.tree_protos(), [(*at_(y, d), gz(*at_(y, d)) - .05 - .07 * s, 5, s) for y, d, s in ((14, -5.4, 1.7), (25, 5.7, 1.6), (37, -5.8, 2.0), (56, 5.4, 1.1), (71, -5.3, 1.2), (99, 5.8, 1.8), (104, -5.8, 2.1), (115, -5.6, 1.5), (124, 5.3, 1.3), (150, -5.5, 1.5))], 3); log("trees")

LOW = (.44, .515, .50); bg_ = Q.sky((.10, .17, .18), LOW, E("SKY", ".9"), .45); Q.sun(E("SUN", "5.0"), E("ELEV", "24"), E("AZ", "66"), 1.5, (1.0, .94, .85))      # a lower sun than the real 11 o'clock: the look, on the PC's note
log("recolour", RC.recolour(subjects=[], warm=[], sat=.14, support_dim=.95, keep=["ACV_river", "ACV_sun"])); P.grey_leaves(.2, .95); Q.green(.5); Q.air(list(bpy.data.materials), E("A0", "30"), E("A1", "1900"), .90, LOW, E("SKY", ".9") * .98)
for q in farm.node_tree.nodes:
    if q.type == "BSDF_PRINCIPLED": q.inputs["Specular IOR Level"].default_value = 0; q.inputs["Coat Weight"].default_value = 0
sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
cam = C.camera("camA", (0, 0, 2.4), (0, 10, 2), 28); cam.animation_data_clear(); cam.rotation_mode = "QUATERNION"; dist = 0.0; V0 = 5.0 / 24
for f in range(1, FRAMES + 1):                                   # v5's move: steady, then the bus brakes over the last 2.2 s
    u = max(0.0, (f - (FRAMES - 78)) / 54); dist += V0 * max(0.0, 1 - u) if u > 0 else V0; y = dist; x = float(cx(y)); ya = y + 17
    ca = Vector((x + .15, y, 4.3)); la = Vector((float(cx(ya)) * .75 + x * .25 + 3.4, ya, .55)); cam.location = ca; cam.rotation_quaternion = (la - ca).to_track_quat("-Z", "Y"); cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
log("metres travelled", round(dist, 1)); sc.frame_start, sc.frame_end = 1, FRAMES; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .2; sc.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "start,end", E("EXP", "-.1"), log)
