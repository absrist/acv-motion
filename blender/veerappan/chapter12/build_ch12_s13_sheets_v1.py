"""Chapter XII, S13: the 2 stacks, closer (PC, 27 Dec 2026). Stands on the finished picture F (renders/CH12_F_two-stacks_v2.blend): the same table, the same lamp, the same 2 stacks.
  S13L   left stack: "And in 2023, a reporter who'd followed him"  up along the edges of the sheets, over the top; 3 sheets land, 1 for each claim
  S13R   right stack: "2 police chiefs answered him"               exactly the same, mirrored: same way, same speed, same light, same 3 moments
  S13OUT "So that's where it stands ... We won't pick for you"     from the front, both the same size; the camera backs away a little and the lamp goes out for both at once
  SHOT=S13L FB1_RES=1920x1080 blender -b --factory-startup -y --python build_ch12_s13_sheets_v1.py -- <out.blend> <still.png> <samples> <frames>
Nothing here may favour a side: change 1 number and it changes for both."""
import os, sys
SHOT = os.environ.get("SHOT", "S13L"); os.environ.setdefault("FB1_FRAMES", {"S13L": "528", "S13R": "528", "S13OUT": "408"}[SHOT]); HERE_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE_), "chapter6"))
import bpy
bpy.ops.wm.open_mainfile(filepath=os.environ.get("STACKS_BLEND", os.path.join(os.path.dirname(HERE_), "renders", "CH12_F_two-stacks_v2.blend")))
from kit6 import *
ARGS = K.args(); log = lambda *a: print("[s13]", *a, flush=True); sc = bpy.context.scene; T0 = .76
for o in [o for o in bpy.data.objects if o.type == "CAMERA" or o.name.startswith("cam_focus")]: bpy.data.objects.remove(o, do_unlink=True)
S_ = 1 if SHOT == "S13R" else -1; TOPZ = .9250; SX, SY = .315, .12; m = lambda x, y, z: Vector((S_ * x, y, z))      # m() = the right side as built, the left side as its mirror picture
def flat(o, f0, f1):      # what lies on top presses the sheet below flat
    if not o.data.shape_keys: o.shape_key_add(name="Basis")
    k = o.shape_key_add(name="flat")
    for i, v in enumerate(o.data.vertices): k.data[i].co = (v.co.x, v.co.y, .0002)
    for f, q in ((f0, 0), (f1, 1)): k.value = q; k.keyframe_insert("value", frame=f)
img = bpy.data.images.load(os.path.join(HERE_, "tex", os.environ.get("PAGE", "statement_v2.png"))); pm = bpy.data.materials["ACV_page_edges"].copy(); pm.name = "ACV_page_typed"; nt = pm.node_tree; bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = img; mu = nt.nodes.new("ShaderNodeVectorMath"); mu.operation = "MULTIPLY"; old = bs.inputs["Base Color"].links
if old: nt.links.new(old[0].from_socket, mu.inputs[0])
else: mu.inputs[0].default_value = bs.inputs["Base Color"].default_value[:3]
nt.links.new(ti.outputs[0], mu.inputs[1]); nt.links.new(mu.outputs[0], bs.inputs["Base Color"])
# ---------------------------------------------------------------- the sheets: 1 slides in for every claim. In the air it bows; on the stack it settles
CLEAN = bpy.data.objects["ACV_stack_top1"].data.copy()      # before anything is pressed flat
def paper(i, land, rot, dx, dy, side):
    src = bpy.data.objects["ACV_stack_top1"]; o = src.copy(); o.animation_data_clear(); o.data = CLEAN.copy(); o.name = o.data.name = f"ACV_sheet_{side}_{i}"; o.data.materials.clear(); o.data.materials.append(pm); C.col().objects.link(o); w, h = .222, .310; r = random.Random(40 + i)
    co = [v.co.copy() for v in o.data.vertices]; c_ = [r.uniform(.4, 1) for _ in range(4)]; o.shape_key_add(name="Basis"); air = o.shape_key_add(name="air"); up = o.shape_key_add(name="settle")
    for k, p in enumerate(co):
        u, v = p.x / (w / 2), p.y / (h / 2); q = c_[(u * side > 0) + 2 * (v > 0)] * abs(u) ** 5 * abs(v) ** 3; base = .0016 * q * 2 + .0006; o.data.shape_keys.key_blocks["Basis"].data[k].co = (p.x, p.y, base)
        air.data[k].co = (p.x * .985, p.y * .985, base + .030 * (1 - v * v) * .55 + .022 * max(0, u * side) ** 2 + .012 * max(0, -v) ** 2); up.data[k].co = (p.x, p.y, base + .0085 * max(0, u * side) ** 3 + .006 * abs(v) ** 3)      # the side that comes down last
    Z = TOPZ + i * .0006; x1, y1 = side * (SX + dx), SY + dy; o.rotation_mode = "XYZ"; F0 = land - 26
    for f in range(1, FRAMES + 1):
        t = (f - F0) / 26; q = float(SS(t)) if t < 0 else 1 - (1 - min(1, max(0, t))) ** 2.6; low = 1 - min(1, max(0, t)) ** 1.7; o.location = (x1 + side * .52 * (1 - q), y1 - .30 * (1 - q), Z + .105 * low); o.rotation_euler = (math.radians(-7) * low, math.radians(-9 * side) * low, math.radians(side * rot + side * 30 * (1 - q)))
        a_ = float(1 - SS((t - .45) / .55)); s_ = float(SS((t - .5) / .4)) * (1 - float(SS((f - land) / 16))); air.value, up.value = a_, s_; o.hide_render = f < F0
        for p in ("location", "rotation_euler", "hide_render"): o.keyframe_insert(p, frame=f)
        air.keyframe_insert("value", frame=f); up.keyframe_insert("value", frame=f)
    under = bpy.data.objects[f"ACV_stack_top{side}"] if i == 0 else bpy.data.objects[f"ACV_sheet_{side}_{i - 1}"]; flat(under, land - 13, land - 2); return o
LAND = tuple(int(E(f"L{i}", d)) for i, d in ((1, "150"), (2, "290"), (3, "430")))
if SHOT != "S13OUT":
    for i, (f, rot, dx, dy) in enumerate(zip(LAND, (2.6, -1.4, .9), (.004, -.003, .001), (-.004, .003, 0))): paper(i, f, rot, dx, dy, S_)
    # up past the edges of the sheets, over the top, and round to the front corner
    Z0 = E("Z0", ".055"); ks = [(0, m(.052, -.135 - E("BACK", "0"), T0 + Z0), m(.205, .062, T0 + Z0 + .006), m(.205, .062, T0 + Z0 + .006)), (.24, m(.047, -.150, T0 + .095), m(.208, .062, T0 + .100), m(.205, .062, T0 + .1)), (.52, m(.034, -.215, T0 + .255), m(.262, .085, T0 + .160), m(.25, .05, TOPZ)), (.78, m(.120, -.330, T0 + .400), m(.300, .100, T0 + .150), m(.30, .08, TOPZ)), (1, m(.215, -.375, T0 + .455), m(.312, .108, T0 + .150), m(.31, .1, TOPZ))]
    ev = evened(ks, E("R", ".20"), near=E("NEAR", ".10")); fly(ks, E("LENS", "42"), E("FST", "6.3"), warp=lambda x: ev(min(1, x / E("UP", ".93"))))
else:      # the last picture: nothing lands any more. 3 sheets more on each side, so both stay the same height
    for side in (-1, 1):
        for i, (rot, dx, dy) in enumerate(zip((2.6, -1.4, .9), (.004, -.003, .001), (-.004, .003, 0))): o = paper(i, -40, rot, dx, dy, side)
    ks = [(0, Vector((0, -1.05, T0 + .33)), Vector((0, .2, T0 + .185)), Vector((0, .0, T0 + .1))), (1, Vector((0, -1.62, T0 + .40)), Vector((0, .2, T0 + .185)), Vector((0, .0, T0 + .1)))]; ev = evened(ks, .3); fly(ks, 42, 5.6, warp=lambda x: ev(min(1, x / .80)))
    OUT = int(E("OUT", "336")); lv = lambda f: 1 if f < OUT else (.5 if f == OUT else (.62 if f == OUT + 1 else max(0.0, .22 - .06 * (f - OUT - 2)) if f > OUT + 1 else 1)); sp = bpy.data.objects["ACV_lamp_spot"]; e0 = sp.data.energy; bake(sp.data, "energy", [e0 * lv(f) for f in range(1, FRAMES + 1)])
    be = next(n for n in bpy.data.materials["ACV_lamp_bulb"].node_tree.nodes if n.type == "EMISSION").inputs["Strength"]; b0 = be.default_value; bake(be, "default_value", [b0 * lv(f) for f in range(1, FRAMES + 1)])
bpy.data.cameras["cam"].clip_start = .005; bpy.context.view_layer.update(); log("lands", LAND, "frames", FRAMES)
K.finish(ARGS[0], None if os.environ.get("FIG_NOSTILL") else ARGS[1], ARGS[2], ARGS[3] or "1", float(sc.view_settings.exposure), log)
