"""Gopinatham fills with police (PC, 27 Dec 2026): XI S02. "So it does something else. It fills Gopinatham with police. That's his own village." Night, straight from above, nobody.
3 warm windows of the village; then cold lamp after cold lamp goes on, until no lane is dark. The camera turns on the spot like a compass needle.
The village is the scene of V S12 (chapter5/build_ch05_gopinatham_v2.py), opened and turned into night.
  FB1_RES=1920x1080 blender -b --factory-startup -y --python gopinight_v1.py -- <out.blend> <still.png> <samples> <frames>    (VILLAGE_BLEND = the built village)"""
import os, sys
os.environ.setdefault("FB1_FRAMES", "264"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
VB = os.environ.get("VILLAGE_BLEND", "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/renders/CH05_S12_gopinatham-roofs_v3.blend"); bpy.ops.wm.open_mainfile(filepath=VB)
from wood6 import *
ARGS = K.args(); log = lambda *a: print("[gopinight]", *a, flush=True); random.seed(2); rs = random.Random(2); sc = bpy.context.scene
for o in [o for o in bpy.data.objects if o.type in ("CAMERA", "LIGHT")]: bpy.data.objects.remove(o, do_unlink=True)
sc.camera = None; w = sc.world; w.animation_data_clear(); LOW, TOP, SK = (.040, .064, .066), (.0085, .0150, .0170), E("SKY", ".90"); Q.sky(TOP, LOW, SK, .25); s = Q.sun(E("SUN", "1.05"), 48, 62, 4, (.62, .86, 1.0)); s.name = "ACV_moon"; s.visible_glossy = False
for m_ in bpy.data.materials:      # the gold mist of the day becomes night air
    if m_.use_nodes:
        for n in m_.node_tree.nodes:
            if n.type == "EMISSION": n.inputs[0].default_value = (*[v * .96 for v in LOW], 1); n.inputs[1].default_value = SK
HS = ((-9.2, -15.5, -1), (-9.0, -5.5, -1), (-9.1, 4.6, -1), (-9.0, 14.8, -1), (-9.2, 25.0, -1), (9.6, -10.5, 1), (9.5, .2, 1), (9.4, 10.4, 1), (9.6, 20.6, 1), (9.4, 30.6, 1), (-24, -9, 1), (-24.2, 2, 1), (-24, 13, 1), (-24, 24, 1), (24.4, -4, -1), (24, 7, -1), (24.2, 18, -1)); dg = bpy.context.evaluated_depsgraph_get(); grd = lambda x, y: drop(x, y, 30, skip=("ACV_wood", "ACV_leaf", "ACV_palm", "ACV_grass", "ACV_foot"))[0]
iron = solid("ACV_post_iron", "#20262a", .5, .4); wood_ = Y.grain_wood("ACV_post_wood", "#3a352b", "#6c6353", "z", rough=(.7, .9)); COLD = (.62, .94, .95); LA = []
def lamp_(i, x, y, h, on, e=1.0):      # a bamboo pole with a tube on a short arm, a police lamp put up for the night
    z = grd(x, y); a = rs.uniform(0, 6.28); C.cyl(f"ACV_post_{i}", (x, y, z - .3), (x + .03, y, z + h), .035, wood_, seg=8); dx, dy = math.cos(a), math.sin(a); tm = emit(f"ACV_lit_tube{i}", "#c9fff6", 1); t = C.cyl(f"ACV_lit_tube{i}", (x + dx * .10 - dy * .55, y + dy * .10 + dx * .55, z + h - .08), (x + dx * .10 + dy * .55, y + dy * .10 - dx * .55, z + h - .08), .024, tm, seg=10); l = K.lamp(f"ACV_lit_lamp{i}", "POINT", (x + dx * .10, y + dy * .10, z + h - .28), 1, COLD, shadow_soft_size=.35); h_, hs = halo(f"lamp{i}", (x + dx * .1, y + dy * .1, z + h + .4), E("HR", "2.0"), 1, (.55, .95, .95), 2.6); LA.append((l, next(n for n in tm.node_tree.nodes if n.type == "EMISSION"), hs, on, e))
order = [(-2.6, 6.0), (3.3, -8.0), (-3.2, 21.0), (3.4, 15.5), (-16.4, -3.5), (16.6, 1.8), (-3.0, -14.5), (16.4, 12.6), (-16.6, 8.0), (3.2, 27.0), (-16.4, 19.0), (16.8, 24.4), (-29.5, 7.6), (29.5, 1.6), (-29.6, -4.0), (-16.6, -14.6), (16.6, -13.0), (29.4, 12.8), (0.4, 37.0), (-29.6, 18.6)]; f0 = E("F0", "46")
for i, (x, y) in enumerate(order): lamp_(i, x + rs.uniform(-.3, .3), y + rs.uniform(-.4, .4), 4.2, int(f0 + 8.6 * i + rs.uniform(-3, 3)))
for f in range(1, FRAMES + 1):
    for l, em, hs, on, e in LA:
        k = 0.0 if f < on else (.55 if f == on else .12 if f == on + 1 else .75 if f == on + 2 else .35 if f == on + 3 else 1.0)      # a tube flickers when it starts
        l.data.energy = E("LAMP", "150") * k * e; l.data.keyframe_insert("energy", frame=f); em.inputs[1].default_value = 14 * k; em.inputs[1].keyframe_insert("default_value", frame=f); hs.inputs[1].default_value = E("HALO", ".20") * k; hs.inputs[1].keyframe_insert("default_value", frame=f)
for i, (x, y, sd) in enumerate((HS[2], HS[7], HS[3])):      # the village itself: 3 warm windows
    wx_ = x + (2.3 if sd < 0 else -2.3); z = grd(x + (4.4 if sd < 0 else -4.4), y); l = K.lamp(f"ACV_bulb_{i}", "POINT", (wx_ + (.55 if sd < 0 else -.55), y + 1.2, z + 1.9), E("WARM", "34"), (1, .58, .24), shadow_soft_size=.15); halo(f"warm{i}", (wx_ + (.9 if sd < 0 else -.9), y + 1.2, z + 3.6), 1.7, .16, (1, .58, .24), 2.4)
CZ, CX, CY = E("CZ", "40"), 0.0, 8.0; A0, A1 = E("A0R", "-24"), E("A1R", "30"); ks = [(0, (CX, CY, CZ), (CX, CY + .0001, 0), None)]
cam = fly([(0, (CX, CY, CZ), (CX, CY + .02, 0), None), (1, (CX, CY + .001, CZ), (CX, CY + .021, 0), None)], E("LENS", "30"), roll=lambda x: A0 + (A1 - A0) * ease(x, .22)); face(cam); sc.cycles.use_denoising = True; m = {}
log("recolour", RC.recolour(subjects=[], warm=["ACV_bulb"], warm_emit=["ACV_lantern_halo"], sat=.14, support_dim=.95, keep=["ACV_lit", "ACV_bulb", "ACV_moon", "ACV_lantern", "ACV_water"], subject_sat=.3)); P.grey_leaves(.15, .9); sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; OUTB, STILL, SMP, FR = ARGS; Q.finish(OUTB, STILL, SMP, FR or "1", E("EXP", "1.05"), log)
