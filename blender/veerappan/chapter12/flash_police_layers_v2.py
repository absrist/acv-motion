"""CH12 S08, light layers for the shooting, version 2 (PC, 27 Dec 2026): the lorry stands along the road with its back to the ambulance (user, 27 Dec 15:14), so the 3 places of the camera are new; for CH12_S08_police-fire_v2.blend. As in version 1: black, and each red flash of a police rifle shows the men for a blink. 1 picture for each man who fires, 2 stars and 2 poses (aim, recoil) each, from 3 places of the camera; everything else is dark. Plus the dim night sky alone. They are mixed at 24 frames a second by flash_police_mix_v1.py.
  A = behind all 5 (as the still the user saw), B = close behind the 3 men on the left, C = low behind the 2 men at the lorry
  blender -b <CH12_S08_police-fire_v2.blend> -y --python flash_police_layers_v2.py -- <out folder> <samples> [w h] [cams A,B,C] [men 0,1,2,3,4] [stars 0,1] [png]"""
import bpy, os, sys, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(HERE); sys.path.insert(0, os.path.join(V, "figures")); import pose3d as PO, muzzle as MZ
A = sys.argv[sys.argv.index("--") + 1:]; OUT, SMP = A[0], int(A[1]); RES = (int(A[2]), int(A[3])) if len(A) > 3 else (1920, 1080); CAMS = (A[4] if len(A) > 4 else "A,B,C").split(","); MEN = [int(x) for x in (A[5] if len(A) > 5 else "0,1,2,3,4").split(",")]; STARS = [int(x) for x in (A[6] if len(A) > 6 else "0,1").split(",")]; PNG = len(A) > 7
sc = bpy.context.scene; sc.frame_set(1); os.makedirs(OUT, exist_ok=True); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith("ACV_flash")]; col = bpy.data.collections["ACV_police"]
# ---- the same 5 men a 2nd time, as the rifle kicks: it jumps back and up, the shoulder gives way
for k in ("stand", "kneel"):
    p = dict(PO.POSES[k + "_aim"]); b, d = p["gun"]; back = Vector(d).normalized() * -.026 + Vector((0, 0, .007)); p["gun"] = (Vector(b) + back, (Vector(d).normalized() + Vector((0, 0, .055))).normalized()); p["Rhand"] = Vector(p["Rhand"]) + back; p["Lhand"] = Vector(p["Lhand"]) + back + Vector((0, 0, .010)); p["lean"] = p["lean"] - 3.5; p["head"] = (33, 12, 3); PO.POSES[k + "_kick"] = p
men = {}
for i in range(5):
    f = bpy.data.objects[f"ACV_cop_{i}"]; g = PO.cop(f"ACV_kick_{i}", "kneel_kick" if f["pose"].startswith("kneel") else "stand_kick", f["height"], coll=col); g.location, g.rotation_euler = f.location, f.rotation_euler; men[i] = (f, g)
def show(i, kick):
    for j, pair in men.items():
        for n, f in enumerate(pair):
            for o in f.children_recursive: o.hide_render = (n == 1) != (kick and j == i)
CAM = {"A": ((-1.0, -13.4, 2.10), (.55, 17, 1.30), 45, 10, 5.6), "B": ((-5.25, -8.9, 1.28), (-.2, 10, 1.42), 50, 4.6, 4.0), "C": ((-1.2, -9.4, .95), (3.6, 10.6, 1.55), 45, 5.2, 4.0)}
for k_ in "BC":
    if os.environ.get("CAM_" + k_): q_ = [float(v) for v in os.environ["CAM_" + k_].split(",")]; CAM[k_] = (tuple(q_[:3]), tuple(q_[3:6]), *q_[6:9])      # a test place: x,y,z,looks x,y,z,lens,focus,f
cam = sc.camera; cam.rotation_mode = "XYZ"
def look(c): p, q, l, fo, fs = CAM[c]; cam.location = p; cam.rotation_euler = (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = l; cam.data.dof.focus_distance = fo; cam.data.dof.aperture_fstop = fs; bpy.context.view_layer.update()
sc.render.engine = "CYCLES"; sc.cycles.samples = SMP; sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.resolution_percentage = 100; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in p.devices]; sc.cycles.device = "GPU"; sc.cycles.use_denoising = True; sc.cycles.denoising_use_gpu = True; sc.render.use_motion_blur = False; sc.render.image_settings.file_format = "PNG" if PNG else "OPEN_EXR"; sc.render.image_settings.color_depth = "8" if PNG else "16"; ext = "png" if PNG else "exr"
def shoot(n): sc.render.filepath = f"{OUT}/{n}.{ext}"; bpy.ops.render.render(write_still=True); print("[layer]", n, flush=True)
if os.environ.get("SKY", "1") == "1":
    show(-1, False)
    for c in CAMS: look(c); shoot(f"{c}_sky")
if not PNG:      # all lamps, the sky, the mist and the haze off
    for o in bpy.data.objects:
        if o.type == "LIGHT" or "ACV_mist" in o.name: o.hide_render = True
    for n in sc.world.node_tree.nodes:
        if n.type == "BACKGROUND": n.inputs[1].default_value = 0
    for m in bpy.data.materials:
        for n in (m.node_tree.nodes if m.node_tree else ()):
            if n.type == "EMISSION" and not n.inputs["Strength"].links: n.inputs["Strength"].default_value = 0
            elif n.type == "EMISSION": n.inputs["Color"].default_value = (0, 0, 0, 1); [m.node_tree.links.remove(l) for l in list(n.inputs["Color"].links)]
            if n.type == "BSDF_PRINCIPLED" and not n.inputs["Emission Strength"].links: n.inputs["Emission Strength"].default_value = 0
for c in CAMS:
    look(c)
    for i in MEN:
        if c == "B" and i in (0, 1) or c == "C" and i in (2, 3, 4): continue
        for s in STARS: show(i, s == 1); th = MZ.flash(men[i][s == 1], 1.0, seed=s, coll=col); shoot(f"{c}_{i}_{s}"); [bpy.data.objects.remove(o) for o in th]
print("[layer] DONE", flush=True)
