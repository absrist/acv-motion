"""CH03_S03_forest-road: Palar to Gopinatham, 9 April 1993, about 11 am (Mac, 2026-12-24). A dirt road along the foot of a slope (left, north), the wide river below on the right (south, east), dry grass, bare trees, dust haze. Empty.
The stretch is OUR READING (about 4 km past Palar bridge). No bus, no blast, no wreck. Camera at the height of a bus window, about 5 m a second, stops on the last second. 20 s."""
import os, sys
os.environ.setdefault("FB1_FRAMES", "480")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch03_common as Q
from ch03_common import *
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[road]", *a, flush=True)
rng = random.Random(1993); nr = np.random.default_rng(1993); C.reset(); M = P.materials()
tmp = bpy.data.materials.new("tmp")
def scan(n, m): pl = C.plane("ACV_tmp", 0, 1, 0, 1, -50, tmp); q = ms.apply_surface(pl, n, metres=m); bpy.data.objects.remove(pl); return q
dirt = photo_grey("ACV_road_dirt", "gravelly_sand", "#3a3d37", "#85877c", (.85, .98), .40, nstr=1.3); soil = photo_grey("ACV_slope_soil", "dry_ground_01", "#272a26", "#5d6057", (.85, .98), .28, nstr=1.3)
bark = FB.photo_mat("ACV_bare_bark", FB.pbr_paths("ACV_bark_tamarind", FB.VIL), (.5, .5, 1), rough=(.7, .95), bump=(.7, .006), coat=(0, .3), gain=1.5)
cx = lambda y: 5.5 * np.sin(np.asarray(y, float) * .017 + .35) - 5.5 * math.sin(.35) + 2.2 * np.sin(np.asarray(y, float) * .041)      # the road's line, bending gently
def H(X, Y):
    d = X - cx(Y); n = .5 * np.sin(X * .11 + 1.3 * np.sin(Y * .05)) * np.cos(Y * .083) + .25 * np.sin(X * .31 - Y * .22) + .35 * Q.fbm(X, Y, 9, 4, 3); r = np.clip((np.abs(d) - 2.3) / 3.5, 0, 1); r = r * r * (3 - 2 * r)
    up = np.clip((-d - 3.0) / 160, 0, 1) ** .95 * 74 + .9 * np.clip((-d - 2.6) / 1.6, 0, 1); dn = -np.clip((d - 3.0) / 46, 0, 1) ** .85 * 15 - .35 * np.clip((d - 2.8) / 1.5, 0, 1)
    ruts = -.055 * (np.exp(-((d - .85) / .24) ** 2) + np.exp(-((d + .85) / .24) ** 2)) + .03 * np.exp(-(d / .35) ** 2)
    return (up + dn) * (1 + .16 * n) + n * r * 1.3 + ruts * (1 + .4 * np.sin(Y * .8)) + .035 * Q.fbm(X, Y, 2.6, 4, 5)
near, FN = C.terrain("ACV_road_near", -14, 16, -8, 175, (240, 1400), H, dirt); land, FL = C.terrain("ACV_slope", -260, 170, -20, 620, (430, 640), lambda X, Y: H(X, Y) - .14 * ((X > -13.5) & (X < 15.5) & (Y < 174)), soil)
near.data.materials.clear()                                                         # the road's pale dust fades into the slope's soil by distance from its middle
bg = dirt.copy(); bg.name = "ACV_road_blend"; near.data.materials.append(bg); a = near.data.attributes.new("edge", "FLOAT", "POINT"); co = np.empty(len(near.data.vertices) * 3, np.float32); near.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
dd = np.abs(co[:, 0] - cx(co[:, 1])); a.data.foreach_set("value", np.clip((dd - 1.7 - .45 * np.sin(co[:, 1] * 1.3) * np.sin(co[:, 1] * .37)) / 1.3, 0, 1).astype(np.float32))
N, L = bg.node_tree.nodes, bg.node_tree.links; B = N["Principled BSDF"]; src = B.inputs["Base Color"].links[0].from_socket; at = N.new("ShaderNodeAttribute"); at.attribute_name = "edge"; mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[7].default_value = (.50, .50, .47, 1); L.new(at.outputs["Fac"], mx.inputs[0]); L.new(src, mx.inputs[6]); L.new(mx.outputs[2], B.inputs["Base Color"])
gz = lambda x, y: float(C.ground_z(FN if -13 < x < 15 and -7 < y < 173 else FL, np.array([x]), np.array([y]))[0])
wat = P.water(); wat.name = "ACV_river"; B = wat.node_tree.nodes["Principled BSDF"]; B.inputs["Base Color"].default_value = (.030, .050, .052, 1); B.inputs["Roughness"].default_value = .16; C.plane("ACV_river", 30, 900, -200, 2200, -13.2, wat)
def far(X, Y): z = np.full_like(X, -24.0); e = np.clip(np.maximum(X - 480, Y - 640) / 170, 0, 1); return z + e * e * (3 - 2 * e) * (.62 + .75 * Q.fbm(X, Y, 420, 6, 8, True)) * sum((h + 24) * np.exp(-np.abs((X - px) / wx) ** 1.7 - ((Y - py) / wy) ** 2) for px, py, h, wx, wy in ((620, 1250, 105, 300, 300), (1050, 800, 150, 380, 420), (380, 1950, 190, 560, 260), (-420, 1750, 230, 480, 380), (1300, 1500, 220, 480, 460), (900, 250, 95, 330, 420), (1000, 2150, 240, 500, 200))) 
farm = photo_grey("ACV_hills_far", "dry_ground_01", "#1d211e", "#4c514b", (.9, 1), .006, nstr=.3); C.terrain("ACV_hills_far", -900, 1900, 640, 2300, (420, 260), far, farm); C.terrain("ACV_hills_far2", 480, 1900, -300, 640, (260, 200), far, farm)
log("land")

# ---------------------------------------------------------------- April: bare trees, thorn scrub, a few that keep their leaves, brown grass, stones
BP = Q.bare_trees(bark, 7); pts = []
for x, y in nr.uniform((-150, 5), (75, 430), (5200, 2)):
    d = x - float(cx(y))
    if abs(d) < 4.0 or (d > 4 and rng.random() < .82) or (y > 220 and rng.random() < .5): continue
    if gz(x, y) < -12.6: continue
    pts.append((x, y, gz(x, y) - .15, rng.randrange(7), rng.uniform(4.2, 9.0)))
Q.put("ACV_bare", BP, pts, 3); log("bare trees", len(pts))
TP = C.tree_protos(); ok = lambda x, y: (x - float(cx(y)) < -4.2 or (x - float(cx(y)) > 5 and rng.random() < .18)) and gz(x, y) > -12.6
P.forest(FL, 420, (-140, 60, 20, 420), ok, seed=41, scale=(3.4, 6.4), kinds=(0, 1, 2, 4), TP=TP); P.forest(FL, 2300, (-120, 60, 4, 330), lambda x, y: (x - float(cx(y)) < -3.3 or (x - float(cx(y)) > 5 and rng.random() < .22)) and gz(x, y) > -12.8, seed=42, scale=(.8, 2.1), kinds=(5,), TP=TP); P.forest(FL, 2600, (-250, 40, 330, 610), ok, seed=43, scale=(3.5, 7), kinds=(0, 1, 2, 4, 5), TP=TP)
gr = bpy.data.collections.new("ACV_grass_protos"); C.col().children.link(gr)
for v in "ABCDE":
    try: o = ms.add_model("Dry Grass", (0, 0), variant=v, lod=1, sink=0.0); o.name = f"ACV_grass_{v}"; [c.objects.unlink(o) for c in list(o.users_collection)]; gr.objects.link(o)
    except Exception as e: log("grass", v, e)
bpy.context.view_layer.layer_collection.children[gr.name].exclude = True; gp = []; ng = len(gr.objects)
for x, y in np.concatenate([nr.uniform((-22, -4), (20, 175), (90000, 2)), nr.uniform((-60, 60), (45, 260), (60000, 2))]):
    d = abs(x - float(cx(y)))
    if d < 2.0 + .5 * math.sin(y * 1.3) * math.sin(y * .37) or rng.random() > min(1, .25 + (d - 1.8) / 3.0) * (.8 if x > cx(y) else 1): continue
    gp.append((x, y, gz(x, y) - .01, rng.randrange(max(1, ng)), rng.uniform(.5, 1.5)))
if ng: Q.put("ACV_grass", gr, gp, 5)
for i in range(70):
    y = rng.uniform(2, 150); s = rng.choice((-1, 1)); x = float(cx(y)) + s * rng.uniform(2.6, 12); ms.add_model(rng.choice(("Forest Rock", "Forest Boulder")), (x, y, gz(x, y)), rot_z=rng.uniform(0, 360), scale=rng.uniform(.12, .5) if s > 0 else rng.uniform(.15, .75))
log("plants", len(gp))

Q.sky((.30, .37, .38), (.60, .66, .65), .50, .45); Q.sun(5.0, 44, 74, .6)                                                     # about 11 am in April: high, from the right
log("recolour", RC.recolour(subjects=[], warm=[], sat=.14, support_dim=.95, keep=["ACV_river", "ACV_sun"])); P.grey_leaves(.2, .95); Q.green(.5)
Q.air([m for m in bpy.data.materials if m.name.startswith(("ACV_slope", "ACV_leaf", "ACV_trunk", "ACV_bare", "ACV_river", "ACV_road", "ACV_hills", "ACV_grass", "Dry Grass"))], 90, 1700, .74, (.46, .53, .53), .40)
sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
for q in farm.node_tree.nodes:
    if q.type == "BSDF_PRINCIPLED": q.inputs["Specular IOR Level"].default_value = 0; q.inputs["Coat Weight"].default_value = 0
cam = C.camera("camA", (0, 0, 2.4), (0, 10, 2), 28); cam.animation_data_clear(); cam.rotation_mode = "QUATERNION"; dist = 0.0; V0 = 5.0 / 24
for f in range(1, FRAMES + 1):                                   # steady, then the bus brakes over the last 2.2 s
    u = max(0.0, (f - (FRAMES - 78)) / 54); v = V0 * max(0.0, 1 - u) ** 1.0 if u > 0 else V0; dist += v; y = dist; x = float(cx(y)); ya = y + 17
    ca = Vector((x + .15, y, 2.35 + .5 * (H(np.array([x]), np.array([y]))[0]))); la = Vector((float(cx(ya)) * .75 + x * .25 + 3.4, ya, .75)); cam.location = ca; cam.rotation_quaternion = (la - ca).to_track_quat("-Z", "Y"); cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
log("metres travelled", round(dist, 1)); sc.frame_start, sc.frame_end = 1, FRAMES; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .4; sc.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "120", -.45, log)
