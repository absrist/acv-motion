"""v2 (27 Dec, 16:35): the truck is turned (user, 15:14: "the truck was facing away from the ambulance nose"): at the road's edge in the van's own lane, its back to the van, for us on the right with its nose to us. Men, camera and driver go with it, see build_ch12_s08_police-line_v2.py.
CH12 S06 with people, the moving shot (PC, 27 Dec 2026): "Now we know who's waiting on it." User, 27 Dec: "we can show some cops ... without showing their faces".
888 frames (1 s + 35 s + 1 s): 1 to 170 the camera falls back along the empty road and dark backs, caps and rifles come in from both sides; from 150 on 2 small lights in the mist, they grow; 400 the van stops; 402 to 450 the rifles go up, 1 after the other; then nothing moves but breath and mist; 708 the driver: a dark shape against the headlights, he crosses to the right and is gone behind the lorry.
The men stand where they stand in S08 (build_ch12_s08_police-line_v2.py). No face, no badge, nobody is aimed at in the picture but the van.
  blender -b <CH12_C_police-road base .blend> -y --python build_ch12_s06_police-wait_v2.py -- <out.blend> <still.png> <samples> [w h] [frame,frame]"""
import bpy, os, sys, math, random
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(HERE); sys.path[:0] = [os.path.join(V, k) for k in ("figures", "chapter7", "chapter2", "flashback", "chapter3", "chapter6")]
import people3d as PP, pose3d as PO, walk3d as W, ch07_cam as MV
A = sys.argv[sys.argv.index("--") + 1:]; OUTB, STILL, SMP = A[0], A[1], int(A[2]); RES = (int(A[3]), int(A[4])) if len(A) > 4 else (960, 540); FRAMES = 888; FR = [int(x) for x in (A[5] if len(A) > 5 else "300").split(",")]; E = lambda k, d: float(os.environ.get(k, d)); sc = bpy.context.scene; log = lambda *a: print("[wait]", *a, flush=True); SS = lambda t: min(1, max(0, t)) ** 2 * (3 - 2 * min(1, max(0, t)))
SEEN, STOPS, UP, OUT = 150, 400, 402, 700
# ---------------------------------------------------------------- the van: out of the mist, slower and slower, then it stands
sc.frame_set(700); van = next(o for o in bpy.data.objects if o.animation_data and o.name.startswith("ACV_ambulance") and o.parent is None); vs = [van] + list(van.children_recursive); keep = {o: o.data.energy for o in vs if o.type == "LIGHT"}; ems = {}
for o in vs:
    if o.type == "MESH":
        for sl in o.material_slots:
            if sl.material and sl.material.node_tree:
                for n in sl.material.node_tree.nodes:
                    if n.type == "EMISSION": ems[n] = (n.inputs[1].default_value, sl.material.node_tree)
for o in vs: o.animation_data_clear()
for o in keep: o.data.animation_data_clear(); o.data.spot_size *= E("SPOT", ".72") if o.data.type == "SPOT" else 1
for nt in {q[1] for q in ems.values()}: nt.animation_data_clear()
for o in vs:
    for f, h in ((1, True), (SEEN - 1, True), (SEEN, False)): o.hide_render = h; o.keyframe_insert("hide_render", frame=f)
Y0, Y1 = E("Y0", "165"), 17.0; van.rotation_euler.z = math.radians(-90)
for f in list(range(SEEN, STOPS + 1, 5)):
    u = (f - SEEN) / (STOPS - SEEN); y = Y0 - (Y0 - Y1) * (1 - (1 - u) ** 1.45); van.location = (1.15, y, 0); van.rotation_euler.z = math.radians(-90 + 4 * SS((u - .75) / .25)); van.keyframe_insert("location", frame=f); van.keyframe_insert("rotation_euler", index=2, frame=f); k = SS((f - SEEN) / 80); near = E("HEAD", ".24") + (1 - E("HEAD", ".24")) * min(1, max(0, (y - Y1) / 60))
    for o, e in keep.items(): o.data.energy = e * k * near; o.data.keyframe_insert("energy", frame=f)
    for n, (e, _) in ems.items(): n.inputs[1].default_value = e * k; n.inputs[1].keyframe_insert("default_value", frame=f)
for f, d in ((STOPS, 0), (STOPS + 5, .55), (STOPS + 11, -.18), (STOPS + 18, 0)): van.rotation_euler.y = math.radians(d); van.keyframe_insert("rotation_euler", index=1, frame=f)      # it nods when it stops
# ---------------------------------------------------------------- the men: first the rifles are low, then they go up
lo = bpy.data.objects["ACV_lorry"]; lo.location = (3.35, 2.5, -.04); lo.rotation_euler = (math.radians(-1.6), 0, math.radians(-90))      # v2: back to the van, nose to us; its outer wheels stand on the lower edge of the field, so it leans a little
fld = bpy.data.objects.get("ACV_fields")
def gz(x, y):
    if abs(x) < 2.55: return 0.0
    ok, p, _, _ = fld.ray_cast(fld.matrix_world.inverted() @ Vector((x, y, 5)), Vector((0, 0, -1))); return (fld.matrix_world @ p).z if ok else 0.0
MEN = [(1.40, -3.6, "stand_aim", 1.74), (.46, -4.55, "kneel_aim", 1.70), (-3.10, -3.3, "kneel_aim", 1.72), (-3.50, -5.1, "stand_aim", 1.73), (-4.75, 1.3, "stand_aim", 1.70)]; col = bpy.data.collections.new("ACV_police"); sc.collection.children.link(col); rn = random.Random(5); START = (UP + 2, UP + 9, UP, UP + 14, UP + 20)
for i, (x, y, how, h) in enumerate(MEN):
    f, to = PO.mover(f"ACV_cop_{i}", "kneel_ready" if how.startswith("kneel") else "ready", how, h, coll=col); a1 = math.atan2(-(1.15 - x), Y1 - 1 - y); a0 = a1 + rn.uniform(-.22, .22); f.location = (x, y, gz(x, y) - .012); s0 = START[i]; ln = rn.randint(17, 24); ph = rn.uniform(0, 6)
    for fr in range(1, FRAMES + 1):
        if fr < s0: u = .012 + .012 * math.sin(fr / 24 * 1.7 + ph)      # breath: the rifle rises and sinks a little
        elif fr <= s0 + ln: t = (fr - s0) / ln; u = 1 - (1 - SS(t)) * 1.0; u = min(1, u * (1 + .03 * math.sin(math.pi * t)))
        else: u = .990 + .010 * math.sin(fr / 24 * 1.5 + ph)
        if fr < s0 - 1 and fr % 4 and fr != 1 or fr > s0 + ln + 1 and fr % 4: continue
        to(fr, u); g = SS((fr - s0) / ln); f.rotation_euler = (math.radians(.25) * math.sin(fr / 24 * 1.6 + ph), math.radians(.35) * math.sin(fr / 24 * .55 + ph), a0 * (1 - g) + a1 * g + math.radians(.8 * (1 - g) + .15 * g) * math.sin(fr / 24 * .42 + ph)); f.keyframe_insert("rotation_euler", frame=fr)
    log("man", i, how, "rifle up from", s0, "to", s0 + ln)
# ---------------------------------------------------------------- the driver: he comes out on his side (the right one in India, left for us), black against his own headlights, crosses to the right and is gone behind the lorry
PP.LOOKS["gang_dark"] = ((.16, .17, .15), .80, .42, .0, .85); d = PP.person("ACV_driver", "man-trousers", 1.70, False, col); PP.look(d, "gang_dark"); p0, p1 = (E("D0X", "-.20"), E("D0Y", "15.6")), (E("D1X", "5.6"), E("D1Y", "8.6")); d.location = (*p0, 0); d.rotation_euler.z = math.atan2(-(p1[0] - p0[0]), p1[1] - p0[1]); W.walk(d, start=p0, frames=(OUT, FRAMES), phase=.3, speed=1.22, ground=gz)
for o in d.children:
    for f, h in ((1, True), (OUT - 1, True), (OUT, False)): o.hide_render = h; o.keyframe_insert("hide_render", frame=f)
# ---------------------------------------------------------------- the camera falls back between them, then it stands still
for o in bpy.data.objects:
    if o.name.startswith("ACV_mist_"): o.visible_shadow = False
END = 176; MV.path(FRAMES, [(0, (E("CX0", "-.75"), E("CY0", "-3.0"), 1.62), (.30, 17, 1.62), (.30, 13, 1.3), 0, 38), (.5, (-.90, -8.6, 1.85), (.45, 17, 1.42), (.45, .5, 1.3), 0, 42), (1, (-1.0, -13.4, 2.10), (.55, 17, 1.30), (-.4, -3.4, 1.3), 0, 45)], fstop=5.6, clip=.05, at=lambda f: float(MV.ease((f - 6) / (END - 6), .35)))
sc.view_settings.exposure = E("EXP", str(sc.view_settings.exposure)); sc.frame_start, sc.frame_end = 1, FRAMES; sc.render.engine = "CYCLES"; sc.cycles.samples = SMP; sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.resolution_percentage = 100; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(q, "use", q.type == "OPTIX") for q in p.devices]; sc.cycles.device = "GPU"; sc.cycles.use_denoising = True; sc.render.use_motion_blur = False; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"
sc.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=OUTB, compress=True)
for f in FR: sc.frame_set(f); sc.render.filepath = STILL if len(FR) == 1 else STILL.replace(".png", f"_{f}.png"); bpy.ops.render.render(write_still=True); log("RENDERED", sc.render.filepath)
