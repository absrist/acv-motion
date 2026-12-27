"""The film's last picture (PC, 27 Dec 2026): the Ending S13. "People still pray there, every day." ... "For the man who walked in without a gun."
The same place and the same angle as V S14 (chapter5/build_ch05_gopinatham_v2.py, SHOT=S14); the camera stands. In the dark doorway a small flame comes up and moves in a circle, as in a prayer.
Then the day goes out and only the flame is left. It stands still, and goes out. Nobody is seen, no photo, no memorial.
  FB1_RES=1920x1080 blender -b --factory-startup -y --python temple6_v1.py -- <out.blend> <still.png> <samples> <frames>    (VILLAGE_BLEND = the village built with SHOT=S14)
Final: 1 still of the day + 1 round of the flame (70 frames) as EXR, added up in the comp, so the voice sets the times."""
import os, sys
os.environ.setdefault("FB1_FRAMES", "1000"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.open_mainfile(filepath=os.environ["VILLAGE_BLEND"])
from wood6 import *
ARGS = K.args(); log = lambda *a: print("[temple]", *a, flush=True); sc = bpy.context.scene; rs = random.Random(5)
LIT, DAY0, DAY1, STOP, OUT = (int(E(k, v)) for k, v in (("LIT", "271"), ("DAY0", "590"), ("DAY1", "712"), ("STOP", "838"), ("OUT", "976"))); PER = E("PER", "70")
cam = sc.camera or next(o for o in bpy.data.objects if o.type == "CAMERA"); sc.camera = cam; sc.frame_set(int(E("CAMF", "384"))); MW, fo = cam.matrix_world.copy(), bpy.data.objects.get("cam_focus"); fl_ = fo.matrix_world.translation.copy() if fo else None
for o in (cam, fo):
    if o: o.animation_data_clear(); [o.constraints.remove(c) for c in list(o.constraints)]
cam.parent = None; cam.matrix_world = MW
if fo: fo.location = fl_
bell = bpy.data.objects["ACV_brass_bell"].location; X0, Y0, TF = bell.x, bell.y + 2.95, bell.z - 1.98; log("door sill", round(TF, 2))
dk = bpy.data.materials["ACV_temple_dark"]; next(n for n in dk.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*AV.lin("#2a2621"), 1)
d2 = dk.copy(); d2.name = "ACV_temple_dark_back"; [setattr(next(n for n in d2.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs[k_], "default_value", v_) for k_, v_ in (("Coat Weight", 0.0), ("Roughness", .97), ("Specular IOR Level", .08))]; bpy.data.objects["ACV_temple_room_in"].data.materials[0] = d2      # no gloss on the wall behind the flame: a 2nd small flame stood in it
for s_ in ("1", "-1"):      # the side walls end exactly in the face of the front wall: 2 surfaces in 1 place give black strips. 2 cm back
    o_ = bpy.data.objects.get("ACV_temple_room_side" + s_)
    if o_: o_.location.y += .02
# ---------------------------------------------------------------- the day: sun, sky and the gold air go down together
day = lambda f: 1 - float(SS((f - DAY0) / (DAY1 - DAY0))); SUN = [o for o in bpy.data.objects if o.type == "LIGHT"]; EM = []
for m_ in bpy.data.materials:
    if m_.use_nodes and m_.users: EM += [(n, n.inputs[1].default_value) for n in m_.node_tree.nodes if n.type == "EMISSION" and not n.inputs[1].links]
wb = [(n, n.inputs[1].default_value) for n in sc.world.node_tree.nodes if n.type == "BACKGROUND"]; SE = [(o.data, o.data.energy) for o in SUN]; log("day", len(SUN), "lamps", len(EM), "air", len(wb), "sky")
for f in sorted({1, DAY0, DAY1, *range(DAY0, DAY1 + 1, 6)}):
    k = day(f)
    for d_, e in SE: d_.energy = e * k; d_.keyframe_insert("energy", frame=f)
    for n, e in EM + wb: n.inputs[1].default_value = e * k; n.inputs[1].keyframe_insert("default_value", frame=f)
# ---------------------------------------------------------------- the flame on its small brass plate
CX_, CY_, CZ_ = X0 + E("FX", "0"), Y0 + E("FY", ".42"), TF + E("FZ", "1.22"); R_ = E("R", ".21"); root = bpy.data.objects.new("ACV_flame_root", None); C.col().objects.link(root); hot = emit("ACV_flame_hot", "#ffd08a", E("HOT", "42")); fm = K.lathe("ACV_flame_drop", [(0, 0), (.013, .008), (.023, .026), (.026, .046), (.022, .072), (.013, .104), (.005, .134), (0, .150)], hot, 24); fm.parent = root; pl = K.lathe("ACV_brass_plate", [(0, -.012), (.05, -.012), (.075, -.004), (.078, .004), (.072, .001), (.048, -.006), (0, -.006)], bpy.data.materials["ACV_brass_temple"], 32); pl.parent = root
lp = K.lamp("ACV_flame_lamp", "POINT", (0, -.04, .10), 1, (1.0, .55, .22), shadow_soft_size=.05); lp.parent = root; lp.location = (0, -.04, .10); h1, n1 = halo("fl1", (0, -.05, .07), E("HR", ".85"), 1, (1, .50, .17), 2.6); h2, n2 = halo("fl2", (0, -.06, .07), .26, 1, (1, .66, .30), 2.0)
for h_ in (h1, h2): h_.parent = root
fm.visible_shadow = pl.visible_shadow = False
for f in range(max(1, LIT - 2), FRAMES + 1):
    on = float(SS((f - LIT) / 16) * (1 - SS((f - OUT) / 9))); fk = flick(f * .62, 1.0); t0 = LIT + 34; run = max(0.0, min(f, STOP) - t0); tot = STOP - t0; nr = round(tot / PER); u = run / tot; s_ = u + .0 if u >= 1 else u; ang = 2 * math.pi * nr * (s_ - .018 * math.sin(2 * math.pi * s_)); ez = float(SS((f - t0) / 50)) * float(1 - SS((f - STOP + 24) / 24) * 0)
    root.location = (CX_ - R_ * math.sin(ang) * ez, CY_, CZ_ - R_ * math.cos(ang) * ez * 1.0); root.keyframe_insert("location", frame=f); fm.scale = (max(.001, on * (.94 + .06 * fk)),) * 2 + (max(.001, on * (.80 + .20 * fk)),); fm.keyframe_insert("scale", frame=f); fm.rotation_euler = (0, math.radians(9) * math.cos(ang) * ez * (1 if t0 < f < STOP else 0), 0); fm.keyframe_insert("rotation_euler", frame=f)
    lp.data.energy = E("LAMP", "26") * on * fk * (1 - .86 * float(SS((f - DAY1 - 24) / 90))); lp.data.keyframe_insert("energy", frame=f); n1.inputs[1].default_value = E("GLOW", ".30") * on * fk; n1.inputs[1].keyframe_insert("default_value", frame=f); n2.inputs[1].default_value = E("GLOW2", ".9") * on * fk; n2.inputs[1].keyframe_insert("default_value", frame=f)
face(cam); sc["hold"] = LIT - 4; sc.frame_start, sc.frame_end = 1, FRAMES; OUTB, STILL, SMP, FR = ARGS; Q.finish(OUTB, STILL, SMP, FR or "1", E("EXP", ".50"), log)
