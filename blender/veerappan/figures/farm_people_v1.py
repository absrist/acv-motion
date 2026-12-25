"""INTRO_S04b, the old house on the kidnap night with people inside (PC, 25 Dec 2026). User: "What about the farm's night (kidnap night), outside houses, can we show these people moving inside the farm house?"
From the yard, in the rain: men with rifles walk past the lit window and the door, the red man stands in the doorway with his back to us, the gold man is in the hall and doesn't know yet. No faces, no count ("How many? Nobody agrees").
    blender -b ../kidnap/farm/farm_v1.blend -y --python farm_people_v1.py -- <out.png | folder/> <w> <h> <samples> <first> <last> <step> [cam]          VEER_GPU=1 for the graphics chip
The rain, the grain and the 2 tones come after it, as in farm_motion.py."""
import sys, os, bpy, math, time
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import people3d as PP, walk3d as W, dhoti3d as DH
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]; RW, RH, SMP, F0, F1, ST = (int(v) for v in A[1:7]); CAM = A[7] if len(A) > 7 else "D"; sc = bpy.context.scene; t0 = time.time()
CX, CY, ROT, BW, BD = (-3.0, 12.6, math.atan2(5.0, 31.0), 14.0, 9.0); VD, PL = 2.4, .45; cr, sr = math.cos(ROT), math.sin(ROT)
def M(x, y, z=0.0): y += VD / 2; return Vector((CX + x * cr - y * sr, CY + x * sr + y * cr, z))      # inside the main block: x along the front, y to the back, door at x = 0, front wall at y = -3.3
col = bpy.data.collections.new("ACV_people"); sc.collection.children.link(col)
def man(n, kind, h, lk, x, y, turn, z=PL, gun=False, mir=False): f = PP.person("ACV_in_" + n, kind, h, mir, col); f.location = M(x, y, z); f.rotation_euler.z = ROT + math.radians(turn); PP.look(f, lk); PP.rifle(f, coll=col) if gun else None; return f
def standing(kind):
    """bones of a man who simply stands: both feet under him, legs nearly straight"""
    m = W.MEN[kind]; out = dict(bob=0, sway=0, yaw=0, arm=.2); full = {k: sum(W.lengths(m, k)) for k in "LR"}; same = (full["L"] + full["R"]) / 2; low = min(m[k]["hip"][2] - (.050 + .994 * same) for k in "LR"); out["low"] = low; ang = lambda u, v: math.atan2(u[0] * v[1] - u[1] * v[0], u @ v)
    for k, dy in (("L", .030), ("R", -.025)):
        h0, k0, a0 = (np.array(m[k][j][1:]) for j in ("hip", "knee", "ankle")); h = h0 - [0, low]; a = np.array([h0[0] + dy, .050]); l1, l2 = (v * same / full[k] for v in W.lengths(m, k)); d = a - h; n = min(np.linalg.norm(d), .9995 * (l1 + l2)); base = math.atan2(d[1], d[0]); g = math.acos(np.clip((l1**2 + n**2 - l2**2) / (2 * l1 * n), -1, 1)); kn = h + l1 * np.array([math.cos(base + g), math.sin(base + g)]); out[k] = dict(h=h, k=kn, a=a, thigh=ang(k0 - h0, kn - h), shin=ang(a0 - k0, a - kn), foot=-math.radians(0 - m[k]["pitch"]), size=same / full[k])
    return [out] * W.POSES
def still(f):
    o = next(c for c in f.children if c.name.endswith("_body")); src = W.ready(f["kind"], o.data, False); old = W.bones; W.bones = lambda k, st=None: standing(k)
    try: P = W.bake(f["kind"], src, "bones", .0131)
    finally: W.bones = old
    me = src.copy(); me.vertices.foreach_set("co", P[0].ravel()); me.update(); o.data = me
def tone(f, k, col=None):      # the bulbs are strong and orange here: cloth a good deal deeper, or gold goes white and red goes orange
    for o_ in f.children:
        for sl in o_.material_slots:
            for n in sl.material.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED": n.inputs["Specular IOR Level"].default_value = .12; n.inputs["Coat Weight"].default_value = 0      # no orange shine of the bulb on him
                if n.type == "MIX" and n.data_type == "RGBA" and n.blend_type == "MULTIPLY":
                    v = n.inputs[7].default_value
                    if abs(v[0] - v[1]) < 1e-6 and abs(v[0] - .70) > 1e-3 and abs(v[0] - .95) > 1e-3: n.inputs[7].default_value = tuple(x * k for x in v[:3]) + (1,)
                    elif col and v[0] > v[2] * 2: n.inputs[7].default_value = (*col, 1)
def deep(f, k):      # everything on him darker and a little cooler: cloth, skin, rifle
    for o_ in f.children:
        for sl in o_.material_slots:
            for n in sl.material.node_tree.nodes:
                if n.type == "MIX" and n.data_type == "RGBA" and n.blend_type == "MULTIPLY" and not n.inputs[7].is_linked and abs(n.inputs[7].default_value[0] - .95) < 1e-3: n.inputs[7].default_value = (.95 * k * .80, .95 * k * .97, .95 * k, 1)
def breathe(f, deg=.7, ph=0.0, base=None):
    b = f.rotation_euler.copy()
    for fr in range(-10, 421, 10): f.rotation_euler = (b.x + math.radians(.22) * math.sin(fr / 41 + ph), b.y + math.radians(.35) * math.sin(fr / 67 + ph * 2), b.z + math.radians(deg) * math.sin(fr / 83 + ph)); f.keyframe_insert("rotation_euler", frame=fr)
lead = man("leader", "leader-tall", 1.80, "red", .10, -3.50, -6); still(lead); breathe(lead, .8); tone(lead, float(os.environ.get("FIG_RED", ".80")), (.50, .004, .003))
star = man("star", "elder-white-dhoti", 1.68, "gold", -2.02, .85, -30); DH.stand(star, 8); breathe(star, .6, 1.3); tone(star, float(os.environ.get("FIG_GOLD", ".50")), (1.0, .43, .09))
only = bpy.data.collections.new("LL_star"); notv = bpy.data.collections.new("LL_no_tv")
for o_ in star.children: only.objects.link(o_); notv.objects.link(o_)
for c_ in notv.collection_objects: c_.light_linking.link_state = "EXCLUDE"
bpy.data.objects["ACV_L_tv"].light_linking.receiver_collection = notv      # the TV's cold light would take his gold away
for nm, at, e in (("back", (-3.0, -1.3, PL + 1.75), 34), ("side", (-.7, -.6, PL + 1.9), 16)):
    l_ = bpy.data.lights.new("ACV_L_gold_" + nm, "POINT"); l_.color = (1.0, .50, .13); l_.energy = e; l_.shadow_soft_size = .15; lo = bpy.data.objects.new("ACV_L_gold_" + nm, l_); col.objects.link(lo); lo.location = M(*at); lo.light_linking.receiver_collection = only
# the red man stands right under the porch bulb: it would make his hair yellow and his legs brown. No bulb on him, only his own light: a rim from the hall, a little from the yard
for o_ in lead.children:
    for sl in o_.material_slots:
        for n in sl.material.node_tree.nodes:
            if n.type == "MAP_RANGE" and abs(n.inputs[1].default_value - .12) < 1e-4 and abs(n.inputs[2].default_value - .66) < 1e-4: n.inputs[3].default_value = .86      # red down to the feet
nobulb = bpy.data.collections.new("LL_no_bulb"); mine = bpy.data.collections.new("LL_red")
for o_ in lead.children: nobulb.objects.link(o_); mine.objects.link(o_)
for c_ in nobulb.collection_objects: c_.light_linking.link_state = "EXCLUDE"
for o_ in sc.objects:
    if o_.type == "LIGHT" and o_.data.type != "SUN" and o_.data.color[0] > o_.data.color[2] * 1.5 and "gold" not in o_.name: o_.light_linking.receiver_collection = nobulb; print("PEOPLE no light on the red man from", o_.name)
for o_ in sc.objects:      # the glass of the bulbs shines too (a man walks past 1 m from it)
    if o_.type == "MESH" and any(sl.material and sl.material.name.startswith("ACV_bulb") for sl in o_.material_slots): o_.light_linking.receiver_collection = nobulb; print("PEOPLE no light on the red man from", o_.name)
for nm, at, e, c in (("rim", (.9, -1.7, PL + 2.2), 46, (1.0, .80, .62)), ("rim2", (-.9, -2.2, PL + 1.7), 16, (1.0, .80, .62)), ("yard", (-2.4, -7.6, PL + 2.3), 60, (.86, .95, .94))):
    l_ = bpy.data.lights.new("ACV_L_red_" + nm, "POINT"); l_.color = c; l_.energy = e; l_.shadow_soft_size = .25; lo = bpy.data.objects.new("ACV_L_red_" + nm, l_); col.objects.link(lo); lo.location = M(*at); lo.light_linking.receiver_collection = mine
def goes(f, phase, frames, speed=.62): p = f.location.copy(); W.walk(f, start=(p.x, p.y), frames=frames, phase=phase, speed=speed); f.location.z = p.z
# they all walk to the right, away from us: no face can be seen
g1 = man("a", "gang-lungi", 1.70, "guard", -7.4, -.95, -90, gun=True); goes(g1, .1, (-60, 420))             # past the gold man's window at 3 to 4 s, past the door at 9 s
g2 = man("b", "gang-blanket", 1.66, "guard", -6.1, -1.55, -90, gun=True); goes(g2, .55, (165, 420))         # the window again at 10 to 11 s
g3 = man("c", "leader-olive", 1.69, "guard", -2.3, -1.75, -90, gun=True); goes(g3, .3, (-60, 420))          # behind the red man at 1 to 2 s, the right window at 6 to 8 s
g4 = man("d", "gang-blanket", 1.68, "guard", -2.35, -5.0, -14, gun=True); still(g4); breathe(g4, .9, 2.1)      # keeps watch on the verandah
g5 = man("e", "man-trousers", 1.71, "guard", -9.95, -4.28, -90, gun=True); goes(g5, .8, (1, 420), .75); deep(g5, float(os.environ.get("FIG_VER", ".30")))      # (his cloth is deep, or the bright wall by the door makes him tan, and gold is only for 1 man) outside, along the verandah, seen from the side: comes in at 4 s, past the gold man's window at 7 s, past the red man at 13 s, when the TV has just gone out. A calm, ordinary walk (user, 25 Dec 21:36: "Make it more natural")
for o_ in g5.children: nobulb.objects.link(o_)      # the bulb made him pale gold, and gold is only for 1 man: he stays dark against the lit wall
for c_ in nobulb.collection_objects: c_.light_linking.link_state = "EXCLUDE"
import random; rt = random.Random(5); tv = bpy.data.lights["ACV_L_tv"]; e0 = tv.energy * 1.3; lv = 1      # the TV: small flutter, a cut now and then; at 12 s it goes out ("the TV cuts out; only rain")
for fr in range(-10, 289, 2):
    if rt.random() < .045: lv = rt.uniform(.55, 1.25)
    tv.energy = e0 * lv * (1 + .10 * math.sin(fr * .55) + rt.uniform(-.06, .06)); tv.keyframe_insert("energy", frame=fr)
tv.energy = 0; tv.keyframe_insert("energy", frame=289)
CAMS = dict(C=dict(at=M(1.9, -17.2, 2.15), look=M(-1.25, -3.3, 1.55), lens=52), D=dict(at=M(-7.6, -13.4, 1.75), look=M(-1.7, -3.3, 1.22), lens=47))
q = CAMS[CAM]; cd = bpy.data.cameras.new("ACV_cam_people"); co = bpy.data.objects.new("ACV_cam_people", cd); sc.collection.objects.link(co); co.location = q["at"]; co.rotation_euler = (q["look"] - q["at"]).to_track_quat("-Z", "Y").to_euler(); cd.lens = q["lens"]; cd.dof.use_dof = True; cd.dof.focus_distance = (q["look"] - q["at"]).length; cd.dof.aperture_fstop = 2.0; sc.camera = co
r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = RW, RH, 100; sc.cycles.samples = SMP; sc.cycles.use_denoising = True; r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "16"; r.use_persistent_data = True
if os.environ.get("VEER_GPU") == "1":
    pf = bpy.context.preferences.addons["cycles"].preferences; pf.compute_device_type = "METAL" if sys.platform == "darwin" else "OPTIX"; pf.get_devices()
    for d in pf.devices: d.use = d.type == pf.compute_device_type
    sc.cycles.device = "GPU"; sc.cycles.denoising_use_gpu = True
else: sc.cycles.device = "CPU"
print("PEOPLE built in %.0f s" % (time.time() - t0), flush=True)
if OUT.endswith(".blend"): bpy.ops.wm.save_as_mainfile(filepath=OUT)
else:
    for f in range(F0, F1 + 1, ST):
        sc.frame_set(f); r.filepath = OUT if OUT.endswith(".png") else os.path.join(OUT, "f_%04d.png" % f); t1 = time.time(); bpy.ops.render.render(write_still=True); print("PEOPLE frame", f, "%.1f s" % (time.time() - t1), flush=True)
