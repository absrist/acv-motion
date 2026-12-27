"""The Supreme Court from far away, pale morning (PC, 27 Dec 2026): VI S49. "7 November. The Supreme Court ... stays the way they are." `DAY 101 / 108`
The camera comes out from behind a dark trunk, then it stands. The building, lawn and trees are the Mac's scene of IV S10 (chapter4/build_ch04_s10_supreme-court_v1.py).
  FB1_RES=1920x1080 blender -b --factory-startup -y --python courtfar_v1.py -- <out.blend> <still.png> <samples> <frames>   (COURT_BLEND = the built court scene)"""
import os, sys
os.environ.setdefault("FB1_FRAMES", "264"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.open_mainfile(filepath=os.environ["COURT_BLEND"])
from wood6 import *
ARGS = K.args(); log = lambda *a: print("[courtfar]", *a, flush=True); random.seed(49); sc = bpy.context.scene
for o in [o for o in bpy.data.objects if o.type == "CAMERA" or o.name.startswith("ACV_door_")]: bpy.data.objects.remove(o, do_unlink=True)
for n_ in ("ACV_path", "ACV_kerb", "ACV_kerb.001"):      # from this far away we would see the path stop in the lawn: it runs on, out of the picture
    o = bpy.data.objects[n_]; Mi = o.matrix_world.inverted()
    for v in o.data.vertices:
        w = o.matrix_world @ v.co
        if w.y < -80: w.y = -128; v.co = Mi @ w
sc.world.node_tree.nodes["Background"].inputs[1].default_value = E("SKY", ".95"); mx = next(n for n in sc.world.node_tree.nodes if n.type == "MIX"); L0, T0 = (E("LR", ".56"), E("LG", ".53"), E("LB", ".455")), (.150, .222, .235); mx.inputs[6].default_value = (*L0, 1); mx.inputs[7].default_value = (*T0, 1)
for m_ in bpy.data.materials:
    if m_.use_nodes:
        for n in m_.node_tree.nodes:
            if n.type == "EMISSION" and not m_.name.startswith("ACV_mist"): n.inputs[0].default_value = (*L0, 1); n.inputs[1].default_value = E("SKY", ".95")
            elif n.type == "EMISSION": n.inputs[0].default_value = (.72, .68, .60, 1)
s = bpy.data.objects["ACV_sun"]; s.data.energy = E("SUN", "2.9"); s.data.color = (1.0, .82, .58); s.data.angle = math.radians(1.5); s.rotation_mode = "QUATERNION"; s.rotation_quaternion = sundir(E("EL", "13"), E("AZ", "118")).to_track_quat("Z", "Y")
X0, Y0 = E("X0", "-15.0"), E("Y0", "-117"); have = set(bpy.data.materials); TP, LF = woods(.56); gz = lambda x, y: 0.0; T.plant("ACV_wood_nearest", LF, [(X0 + .05, Y0 + 2.6, 1, 12.5)], gz, .15, .02, seed=5, feet=False); T.plant("ACV_wood_near", LF, [(X0 + 9.5, Y0 + 15, 0, 11.5), (X0 - 8.5, Y0 + 18, 2, 11.5), (X0 + 30, Y0 + 22, 1, 12), (X0 - 24, Y0 + 26, 0, 12)], gz, .15, .05, seed=8, feet=False)
for o in bpy.data.objects:
    if o.name.startswith(("ACV_wood_nearest", "ACV_wood_near")):
        for q in o.material_slots:
            if q.material and q.material not in have: old = bpy.data.materials.get(q.material.name.rsplit(".", 1)[0]); q.material = old if old and old in have else q.material

for o in bpy.data.objects:
    if o.name.startswith("ACV_wood_nearest"):
        for q in o.material_slots:
            if q.material: nm = "ACV_near_" + q.material.name; q.material = bpy.data.materials.get(nm) or q.material.copy(); q.material.name = nm
dim(("ACV_near_",), .30); GP = tuft_protos((os.environ.get("GR1", "#3d5046"), os.environ.get("GR2", "#50614f")), 1, (.035, .10)); xy = [(X0 + rs * (2 + d * .8), Y0 + 1.2 + d) for rs, d in ((random.uniform(-1, 1), 46 * random.random() ** 1.5) for _ in range(34000)) if random.random() < 1.15 - d / 40]; xy = [p for p in xy if abs(p[0]) > 2.0]; tufts("ACV_grass", GP, xy, gz, 12, (.5, 1.1)); hz_ = Q.air([m_ for m_ in bpy.data.materials if m_.name.startswith("ACV_leaf_grass") or m_.name.startswith("ACV_tuft")], 20, 170, .8, L0, E("SKY", ".95"))
SL = E("SLIDE", "1.75"); aim = Vector((3.5, 0, 10.5)); ks = [(t, (X0 + .02 + SL * t, Y0, 1.72), tuple(aim + Vector((SL * t * .35, 0, 0))), (0, -8, 6)) for t in np.linspace(0, 1, 7)]
fly(ks, E("LENS", "44"), 2.8, warp=lambda x: ease(min(1, x / .60), .34)); sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; OUTB, STILL, SMP, FR = ARGS; Q.finish(OUTB, STILL, SMP, FR or "1", E("EXP", ".10"), log)
