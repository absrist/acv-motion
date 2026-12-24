"""v4 (24 Dec, the PC's 18:19 note): the flat rock on the left bank in frame 1 is out, and so is every stone that can't sit in the ground.
v3 (24 Dec, the PC's 17:50 note): the grass runs down into the dry bank with stones over the join; the hill mesh no longer pokes through the road's edge (the pale patch); no branch nearer than 4 m to the camera's path; shutter .2.
v5 (24 Dec, the PC's 18:51 note): every fork of the bare trees is closed, no cut lines.
v2 (24 Dec, the PC's note): hard high sun, pale stony dust, leaves and stones, more bare trees; the Kaveri lower and about 235 m wide, as on Google Maps and in S03m, with a dry strip on both banks.
CH03_S03_forest-road: Palar to Gopinatham, 9 April 1993, about 11 am (Mac, 2026-12-24). A dirt road along the foot of a slope (left, north), the wide river below on the right (south, east), dry grass, bare trees, dust haze. Empty.
The stretch is OUR READING (about 4 km past Palar bridge). No bus, no blast, no wreck. Camera at the height of a bus window, about 5 m a second, stops on the last second. 20 s."""
import os, sys
os.environ.setdefault("FB1_FRAMES", "480")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch03_common as Q
from ch03_common import *
from mathutils import Quaternion, Vector
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[road]", *a, flush=True)
rng = random.Random(1993); nr = np.random.default_rng(1993); C.reset(); M = P.materials()
tmp = bpy.data.materials.new("tmp")
def scan(n, m): pl = C.plane("ACV_tmp", 0, 1, 0, 1, -50, tmp); q = ms.apply_surface(pl, n, metres=m); bpy.data.objects.remove(pl); return q
dirt = photo_grey("ACV_road_dirt", "gravelly_sand", "#4d4d43", "#96958a", (.9, 1), .40, nstr=2.0); K.stain(dirt, (.9, .32), (.13, .30)); soil = photo_grey("ACV_slope_soil", "dry_ground_01", "#34362f", "#74756a", (.9, 1), .28, nstr=1.6)
bark = FB.photo_mat("ACV_bare_bark", FB.pbr_paths("ACV_bark_tamarind", FB.VIL), (.5, .5, 1), rough=(.7, .95), bump=(.7, .006), coat=(0, .3), gain=1.5)
cx = lambda y: 5.5 * np.sin(np.asarray(y, float) * .017 + .35) - 5.5 * math.sin(.35) + 2.2 * np.sin(np.asarray(y, float) * .041)      # the road's line, bending gently
WL = -20.0; HW = 118.0; xr = lambda Y: 215 + .10 * np.asarray(Y, float) - np.clip(np.asarray(Y, float) - 700, 0, None) ** 2 * .0007      # the river's middle line; it bends away behind the slope
def H(X, Y):
    d = X - cx(Y); n = .5 * np.sin(X * .11 + 1.3 * np.sin(Y * .05)) * np.cos(Y * .083) + .25 * np.sin(X * .31 - Y * .22) + .35 * Q.fbm(X, Y, 9, 4, 3); r = np.clip((np.abs(d) - 2.3) / 3.5, 0, 1); r = r * r * (3 - 2 * r)
    up = np.clip((-d - 3.0) / 160, 0, 1) ** .95 * 74 + .9 * np.clip((-d - 2.6) / 1.6, 0, 1); ds = d + .75 * Q.fbm(X, Y, 2.4, 3, 9) + .30 * Q.fbm(X, Y, .8, 2, 19); dn = -np.clip((ds - 3.0) / 46, 0, 1) ** .95 * 15 - .35 * np.clip((ds - 2.6) / 2.2, 0, 1); near_ = xr(Y) - HW; dn = dn - 5.3 * np.clip((X - cx(Y) - 46) / np.maximum(near_ - cx(Y) - 46, 8), 0, 1.7) ** 1.1
    n = n * (1 - .85 * np.clip((d - 42) / 35, 0, 1))                                  # the dry bank is smooth: no little islands at the water's edge
    ruts = -.055 * (np.exp(-((d - .85) / .24) ** 2) + np.exp(-((d + .85) / .24) ** 2)) + .03 * np.exp(-(d / .35) ** 2)
    return (up + dn) * (1 + .16 * n) + n * r * 1.3 + ruts * (1 + .4 * np.sin(Y * .8)) + .035 * Q.fbm(X, Y, 2.6, 4, 5)
near, FN = C.terrain("ACV_road_near", -14, 16, -8, 175, (240, 1400), H, dirt); land, FL = C.terrain("ACV_slope", -260, 330, -20, 620, (590, 640), lambda X, Y: H(X, Y) - .05 - .85 * np.clip(np.minimum(np.minimum(X + 13.6, 15.6 - X), 173.5 - Y) / 1.6, 0, 1), soil)
near.data.materials.clear()                                                         # the road's pale dust fades into the slope's soil by distance from its middle
bg = dirt.copy(); bg.name = "ACV_road_blend"; near.data.materials.append(bg); a = near.data.attributes.new("edge", "FLOAT", "POINT"); co = np.empty(len(near.data.vertices) * 3, np.float32); near.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
dd = np.abs(co[:, 0] - cx(co[:, 1])); a.data.foreach_set("value", np.clip((dd - 1.7 - .45 * np.sin(co[:, 1] * 1.3) * np.sin(co[:, 1] * .37)) / 1.3, 0, 1).astype(np.float32))
N, L = bg.node_tree.nodes, bg.node_tree.links; B = N["Principled BSDF"]; src = B.inputs["Base Color"].links[0].from_socket; at = N.new("ShaderNodeAttribute"); at.attribute_name = "edge"; mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[7].default_value = (.50, .50, .47, 1); L.new(at.outputs["Fac"], mx.inputs[0]); L.new(src, mx.inputs[6]); L.new(mx.outputs[2], B.inputs["Base Color"])
gz = lambda x, y: float(C.ground_z(FN if -13 < x < 15 and -7 < y < 173 else FL, np.array([x]), np.array([y]))[0])
wat = P.water(); wat.name = "ACV_river"; B = wat.node_tree.nodes["Principled BSDF"]; B.inputs["Base Color"].default_value = (.030, .050, .052, 1); B.inputs["Roughness"].default_value = .16; C.plane("ACV_river", 30, 900, -200, 2200, WL, wat)
def far(X, Y): dr = np.abs(X - xr(Y)) - HW + 10 * Q.fbm(X, Y, 90, 3, 21); z = WL + np.clip(dr, -30, 48) * .13; e = np.clip((dr - 40) / 210, 0, 1); return z + e * e * (3 - 2 * e) * (.62 + .75 * Q.fbm(X, Y, 420, 6, 8, True)) * sum((h + 24) * np.exp(-np.abs((X - px) / wx) ** 1.7 - ((Y - py) / wy) ** 2) for px, py, h, wx, wy in ((620, 1250, 105, 300, 300), (1050, 800, 150, 380, 420), (380, 1950, 190, 560, 260), (-900, 1500, 230, 420, 420), (1300, 1500, 220, 480, 460), (900, 250, 95, 330, 420), (1000, 2150, 240, 500, 200))) 
farm = photo_grey("ACV_hills_far", "dry_ground_01", "#282c27", "#5f635a", (.9, 1), .012, nstr=.5); _, FF1 = C.terrain("ACV_hills_far", -900, 1900, 640, 2300, (420, 260), far, farm); _, FF = C.terrain("ACV_hills_far2", 215, 1900, -300, 641, (420, 260), far, farm)
def strip(m, z0, z1, c="#6f6e63", amt=.72):                                     # the bank the water left: pale, dry, bare
    N, L = m.node_tree.nodes, m.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); src = B.inputs["Base Color"].links[0].from_socket; g = N.new("ShaderNodeNewGeometry"); s = N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Position"], s.inputs[0]); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = .06; n.inputs["Detail"].default_value = 6; L.new(g.outputs["Position"], n.inputs["Vector"])
    a_ = N.new("ShaderNodeMath"); a_.operation = "MULTIPLY_ADD"; a_.inputs[1].default_value = 2.4; L.new(n.outputs["Fac"], a_.inputs[0]); L.new(s.outputs[2], a_.inputs[2]); r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; r.inputs[1].default_value = z0 + 1.2; r.inputs[2].default_value = z1 + 1.2; r.inputs[3].default_value = amt; r.inputs[4].default_value = 0; L.new(a_.outputs[0], r.inputs[0])
    x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs[7].default_value = (*lin(c), 1); L.new(r.outputs[0], x.inputs[0]); L.new(src, x.inputs[6]); L.new(x.outputs[2], B.inputs["Base Color"])
strip(soil, -16.4, -15.2); strip(farm, -14.6, -13.4)
log("land")

# ---------------------------------------------------------------- April: bare trees, thorn scrub, a few that keep their leaves, brown grass, stones
BP = Q.bare_trees(bark, 7, whole=True); pts = []; CR = [max(math.hypot(v.co.x, v.co.y) for v in o.data.vertices) for o in sorted(BP.objects, key=lambda o: o.name)]; NEAR = 4.2      # crown radius per kind; nothing nearer than this to the camera's line
for x, y in nr.uniform((-150, 5), (75, 430), (11000, 2)):
    d = x - float(cx(y))
    if abs(d) < 4.0 or (d > 4 and rng.random() < .82) or (y > 220 and rng.random() < .5): continue
    if gz(x, y) < -14.2: continue
    k = rng.randrange(7); s = rng.uniform(3.4, 8.2)
    if abs(d) < NEAR + CR[k] * s: continue
    pts.append((x, y, gz(x, y) - .15, k, s))
y = 9.0
while y < 135:                                                        # a loose row on the river side: their shadows fall across the road
    k = rng.randrange(7); s = rng.uniform(9.0, 11.5) if rng.random() < .38 else rng.uniform(5.0, 7.6); d = NEAR + CR[k] * s + rng.uniform(0, .9); x = float(cx(y)) + d; pts.append((x, y, gz(x, y) - .12, k, s)); y += rng.uniform(4.5, 10.0)
Q.put("ACV_bare", BP, pts, 3); log("bare trees", len(pts))
TP = C.tree_protos(); ok = lambda x, y: (x - float(cx(y)) < -9.6 or (x - float(cx(y)) > 9.6 and rng.random() < .18)) and gz(x, y) > -14.2
P.forest(FL, 420, (-140, 60, 20, 420), ok, seed=41, scale=(3.4, 6.4), kinds=(0, 1, 2, 4), TP=TP); P.forest(FL, 2300, (-120, 60, 4, 330), lambda x, y: (x - float(cx(y)) < -5.4 or (x - float(cx(y)) > 5.4 and rng.random() < .22)) and gz(x, y) > -14.2, seed=42, scale=(.8, 2.1), kinds=(5,), TP=TP); P.forest(FL, 2600, (-250, 40, 330, 610), ok, seed=43, scale=(3.5, 7), kinds=(0, 1, 2, 4, 5), TP=TP)
nf = 260000; fx, fy = nr.uniform(330, 1500, nf), nr.uniform(-60, 1900, nf); fz = np.where(fy < 639, C.ground_z(FF, fx.astype(np.float32), np.minimum(fy, 638).astype(np.float32)), C.ground_z(FF1, fx.astype(np.float32), np.maximum(fy, 642).astype(np.float32))); k_ = (fz > -12.8) & (nr.random(nf) < np.clip(.30 + .75 * Q.fbm(fx, fy, 170, 4, 31), .02, 1) * .55); fx, fy, fz = fx[k_], fy[k_], fz[k_]      # the far bank has its trees too
h_ = nr.random(len(fx)) < .55; Q.put("ACV_far_bare", BP, np.stack([fx, fy, fz, nr.integers(0, 7, len(fx)), nr.uniform(4, 9, len(fx))], 1)[h_], 13); Q.put("ACV_far_trees", TP, np.stack([fx, fy, fz, nr.integers(0, 5, len(fx)), nr.uniform(3.4, 7, len(fx))], 1)[~h_], 14); log("far bank trees", len(fx))
gr = bpy.data.collections.new("ACV_grass_protos"); C.col().children.link(gr)
for v in "ABCDE":
    try: o = ms.add_model("Dry Grass", (0, 0), variant=v, lod=1, sink=0.0); o.name = f"ACV_grass_{v}"; [c.objects.unlink(o) for c in list(o.users_collection)]; gr.objects.link(o)
    except Exception as e: log("grass", v, e)
bpy.context.view_layer.layer_collection.children[gr.name].exclude = True; gp = []; ng = len(gr.objects)
for x, y in np.concatenate([nr.uniform((-22, -4), (20, 175), (90000, 2)), nr.uniform((-60, 60), (45, 260), (60000, 2))]):
    d = abs(x - float(cx(y)))
    if d < 2.0 + .5 * math.sin(y * 1.3) * math.sin(y * .37) or rng.random() > min(1, .25 + (d - 1.8) / 3.0) * (.8 if x > cx(y) else 1): continue
    gp.append((x, y, gz(x, y) - .01, rng.randrange(max(1, ng)), rng.uniform(.5, 1.5)))
gq = nr.uniform((14, -6), (64, 170), (150000, 2)); gn = Q.fbm(gq[:, 0], gq[:, 1], 5, 3, 77, True)
for (x, y), n_ in zip(gq, gn):                   # the river side: the grass thins out down the slope, into the dry bank
    d = x - float(cx(y)); z = gz(x, y)
    if rng.random() > (.20 + .55 * n_) * max(0.0, min(1.0, (z + 14.6) / 7.5)) ** 1.3 * 1.25: continue
    gp.append((x, y, z - .01, rng.randrange(max(1, ng)), rng.uniform(.5, 1.45)))
for y, e_ in zip(nr.uniform(-4, 172, 11000), nr.normal(3.1, .55, 11000)):      # tufts along the shoulder
    if e_ < 2.1 or Q.fbm(np.array([e_]), np.array([y]), 3, 2, 55, True)[0] < .42: continue
    x = float(cx(y)) + e_; gp.append((x, y, gz(x, y) - .015, rng.randrange(max(1, ng)), rng.uniform(.35, 1.0)))
if ng: Q.put("ACV_grass", gr, gp, 5)
rocks = []
def seat(o):                                                                # no stone hangs in the air: lean it with the slope, then sink it until its underside is in the ground
    x, y, _ = o.location; e = .35 * max(.3, o.scale[0]); n_ = Vector((gz(x - e, y) - gz(x + e, y), gz(x, y - e) - gz(x, y + e), 2 * e)).normalized(); o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(n_) @ Quaternion((0, 0, 1), o["rz"]); me = o.data; k = len(me.vertices); v = np.empty(k * 3, np.float32); me.vertices.foreach_get("co", v); w = np.empty(k * 3, np.float32); me.vertex_normals.foreach_get("vector", w)
    R = np.array(o.rotation_quaternion.to_matrix()); v = v.reshape(-1, 3) @ R.T * o.scale[0] + np.array(o.location); w = w.reshape(-1, 3) @ R.T; u = v[w[:, 2] < -.15] if (w[:, 2] < -.15).sum() > 20 else v
    g = np.where((u[:, 0] > -13) & (u[:, 0] < 15) & (u[:, 1] > -7) & (u[:, 1] < 173), C.ground_z(FN, np.clip(u[:, 0], -13, 15).astype(np.float32), np.clip(u[:, 1], -7, 173).astype(np.float32)), C.ground_z(FL, u[:, 0].astype(np.float32), u[:, 1].astype(np.float32)))
    hgt = float(np.ptp(v[:, 2])); hang = float(np.percentile(u[:, 2] - g, 97)); down = min(max(hang, 0) + .02 * hgt, .80 * hgt); o.location.z -= down; rocks.append((max(0.0, hang - down), hgt, x, y, o))
for i in range(150):                                                        # stones over the join
    y = rng.uniform(4, 150); x = rng.uniform(13, 58); o = ms.add_model(rng.choice(("Forest Rock", "Forest Boulder")), (x, y, gz(x, y)), rot_z=rng.uniform(0, 360), scale=rng.uniform(.10, .42) * (1.5 if rng.random() < .12 else 1)); o["rz"] = o.rotation_euler.z; seat(o)
for i in range(70):
    y = rng.uniform(2, 150); s = rng.choice((-1, 1)); x = float(cx(y)) + s * rng.uniform(2.6, 12); o = ms.add_model(rng.choice(("Forest Rock", "Forest Boulder")), (x, y, gz(x, y)), rot_z=rng.uniform(0, 360), scale=rng.uniform(.12, .5) if s > 0 else rng.uniform(.15, .75)); o["rz"] = o.rotation_euler.z; seat(o)
bad = [r for r in rocks if r[0] > .015]; log("stones", len(rocks), "still hanging", len(bad), [tuple(round(q, 2) for q in r[:4]) for r in bad[:8]])
# small stones and dry leaves on the road and its edges
sc_ = bpy.data.collections.new("ACV_pebble_protos"); lc = bpy.data.collections.new("ACV_dryleaf_protos"); st_m = photo_grey("ACV_pebble", "dry_ground_01", "#3b3c36", "#84837a", (.9, 1), 3.0, nstr=.6); lf_m = [solid(f"ACV_dryleaf_{i}", h, .95) for i, h in enumerate(("#8d8474", "#a0967f", "#766d5c"))]
for c_ in (sc_, lc): C.col().children.link(c_)
for k in range(5):
    b_ = bmesh.new(); bmesh.ops.create_icosphere(b_, subdivisions=2, radius=.5)
    for v in b_.verts: v.co = Vector((v.co.x * rng.uniform(.9, 1.1), v.co.y * (.62 + .08 * k), v.co.z * .72)) * (1 + rng.uniform(-.24, .14))
    o = FB.new_obj(f"ACV_pebble_{k}", b_, [st_m], smooth=False); [c.objects.unlink(o) for c in list(o.users_collection)]; sc_.objects.link(o)
for k in range(6):
    b_ = bmesh.new(); vs = []
    for i in range(7): t = i / 6; w_ = .20 * math.sin(math.pi * min(1, t * .94 + .05)) ** .8; z_ = .22 * (t - .5) ** 2 * (1 + .4 * k % 2) + .02; vs.append([b_.verts.new((-w_, t - .5, z_ + w_ * (.35 + .12 * k))), b_.verts.new((0, t - .5, z_)), b_.verts.new((w_, t - .5, z_ + w_ * (.55 - .06 * k)))])
    for p_, q_ in zip(vs, vs[1:]): b_.faces.new((p_[0], p_[1], q_[1], q_[0])); b_.faces.new((p_[1], p_[2], q_[2], q_[1]))
    o = FB.new_obj(f"ACV_dryleaf_{k}", b_, [lf_m[k % 3]], smooth=True); [c.objects.unlink(o) for c in list(o.users_collection)]; lc.objects.link(o)
for c_ in (sc_, lc): bpy.context.view_layer.layer_collection.children[c_.name].exclude = True
def strew(n, y1, wide, thin):
    y = 3 + (y1 - 3) * nr.random(n) ** 1.15; dd_ = nr.normal(0, 1, n) * wide; x = cx(y) + dd_; ok_ = (np.abs(dd_) < 9) & (nr.random(n) < np.clip(thin + np.abs(dd_) / 3.2, 0, 1)); x, y = x[ok_], y[ok_]; return x, y, C.ground_z(FN, x.astype(np.float32), y.astype(np.float32))
x, y, z = strew(64000, 165, 3.0, .10); ps = .005 + .085 * nr.random(len(x)) ** 10 + .018 * nr.random(len(x)) ** 2; Q.put("ACV_pebbles", sc_, np.stack([x, y, z - .16 * ps, nr.integers(0, 5, len(x)), ps], 1), 11)
x, y, z = strew(46000, 160, 3.6, -.30); Q.put("ACV_dryleaves", lc, np.stack([x, y, z + .006, nr.integers(0, 6, len(x)), nr.uniform(.035, .075, len(x))], 1), 12)
log("plants", len(gp))

Q.sky((.46, .52, .52), (.90, .93, .90), 1.0, .40); Q.sun(13.0, 62, 98, .53, (1.0, .97, .91)); wn = bpy.context.scene.world.node_tree; bg_ = next(q for q in wn.nodes if q.type == "BACKGROUND"); lp_ = wn.nodes.new("ShaderNodeLightPath"); mr_ = wn.nodes.new("ShaderNodeMapRange"); mr_.inputs[3].default_value = .34; mr_.inputs[4].default_value = 1.06; wn.links.new(lp_.outputs["Is Camera Ray"], mr_.inputs[0]); wn.links.new(mr_.outputs[0], bg_.inputs[1])          # the sky looks pale but fills the shadows less                                                     # about 11 am in April: high, from the right
log("recolour", RC.recolour(subjects=[], warm=[], sat=.14, support_dim=.95, keep=["ACV_river", "ACV_sun"])); P.grey_leaves(.2, .95); Q.green(.5)
Q.air([m for m in bpy.data.materials if m.name.startswith(("ACV_slope", "ACV_leaf", "ACV_trunk", "ACV_bare", "ACV_river", "ACV_road", "ACV_hills", "ACV_grass", "Dry Grass"))], 90, 1700, .80, (.72, .77, .75), .92)
sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
for q in farm.node_tree.nodes:
    if q.type == "BSDF_PRINCIPLED": q.inputs["Specular IOR Level"].default_value = 0; q.inputs["Coat Weight"].default_value = 0
cam = C.camera("camA", (0, 0, 2.4), (0, 10, 2), 28); cam.animation_data_clear(); cam.rotation_mode = "QUATERNION"; dist = 0.0; V0 = 5.0 / 24
for f in range(1, FRAMES + 1):                                   # steady, then the bus brakes over the last 2.2 s
    u = max(0.0, (f - (FRAMES - 78)) / 54); v = V0 * max(0.0, 1 - u) ** 1.0 if u > 0 else V0; dist += v; y = dist; x = float(cx(y)); ya = y + 17
    ca = Vector((x + .15, y, 2.35 + .5 * (H(np.array([x]), np.array([y]))[0]))); la = Vector((float(cx(ya)) * .75 + x * .25 + 3.4, ya, .75)); cam.location = ca; cam.rotation_quaternion = (la - ca).to_track_quat("-Z", "Y"); cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
log("metres travelled", round(dist, 1)); sc.frame_start, sc.frame_end = 1, FRAMES; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .2; sc.frame_set(1); bpy.context.view_layer.update()
from bpy_extras.object_utils import world_to_camera_view as w2c
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; out = 0
for r in rocks:
    p = w2c(sc, cam, r[4].matrix_world.translation); px, py = p.x * 1920, (1 - p.y) * 1080; hit = p.z > 0 and 40 < px < 620 and 380 < py < 720 and p.z < 45
    if hit: log("stone in the spot", round(px), round(py), "dist", round(p.z, 1), "height", round(r[1], 2), "at", round(r[2], 1), round(r[3], 1))
    if r[0] > .004 or (hit and 130 < px < 290 and 420 < py < 560): bpy.data.objects.remove(r[4]); out += 1
log("stones taken out", out); sc.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "120", -.28, log)
