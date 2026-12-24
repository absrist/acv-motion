"""CH02 S12b, the bonfire's second angle (PC, 24 Dec): the tumbler set apart, close, and the others round the fire behind it. For the last 16 s of S12's 32 s slot ("But Gopal, who was there, said there was only one captain").
Runs on the finished S12 v3 scene, so the flames, props and light are the same; the misty forest of the first angle is turned to stand behind the fire.
  blender -b --factory-startup -y s12_bonfire_v3.blend --python build_ch02_s12b_second-angle_v1.py -- <out.blend or -> <still.png or -> [percent] [samples] [frames, comma between]
The flames' cache sits beside the S12 blend (fire_cache): PC only, or bake S12 again on the Mac first."""
import bpy, bmesh, sys, time, math
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index("--") + 1:] + [None] * 5; OUTB, STILL = A[0], A[1]; PCT, SPP = int(A[2] or 100), int(A[3] or 64); FRS = [int(x) for x in (A[4] or "200").split(",")]
s = bpy.context.scene; c = s.cycles; D = bpy.data; FR = 384
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX" if sys.platform == "win32" else "METAL"; p.get_devices()
for d in p.devices: d.use = d.type == p.compute_device_type
c.device = "GPU"; c.volume_biased = True; c.denoising_use_gpu = True; c.transparent_max_bounces = 12; c.samples = SPP; s.render.use_persistent_data = True; s.render.resolution_percentage = PCT
LONE = Vector((1.22, .50, .06)); C0, C1, K0, K1 = map(Vector, ((2.03, .28, .13), (2.10, .66, .18), (.50, .30, .18), (.50, .13, .20)))      # a slow slide round the lone tumbler, about 2 px a frame in front

ang = math.atan2(-.22, -1.5) - math.atan2(7.4, 1.5); T = Matrix.Translation((2.05, .42, 0)) @ Matrix.Rotation(ang, 4, "Z") @ Matrix.Translation((.2, 1.4, 0)); Ti = T.inverted()      # the first angle's view, turned to this one
def cut(ob, keep):
    bm = bmesh.new(); bm.from_mesh(ob.data); bad = [v for v in bm.verts if not keep(ob.matrix_world @ v.co)]; n = len(bm.verts); bmesh.ops.delete(bm, geom=bad, context="VERTS"); bm.to_mesh(ob.data); bm.free(); ob.data.update(); print("CUT", ob.name, n, "->", n - len(bad), flush=True)
def ahead(v): q = Ti @ Vector((v.x, v.y, 0)); return q.y > -1 and -14 < q.x < 26 and q.y < 27
for i in range(4): ob = D.objects[f"ACV_mist_{i}"]; ob.matrix_world = T @ ob.matrix_world
cut(D.objects["ACV_trees_5"], lambda v: not ahead(v))                     # the dark wall opens behind the fire, the single trunks stand there instead
for n, r in (("ACV_trees_21", 6.0), ("ACV_trees_6", 3.6)):
    ob = D.objects[n]; ob.matrix_world = T @ ob.matrix_world; bpy.context.view_layer.update(); cut(ob, lambda v: math.hypot(v.x, v.y) > r and (v.xy - C0.xy).length > 5)
rim = D.objects["ACV_sky_rim"]; rim.location = (-1.0, 2.6, 2.0); rim.rotation_euler = (LONE - rim.location).to_track_quat("-Z", "Y").to_euler(); rim.data.energy = 62      # the sky's cold edge on the steel, now from behind the fire
for m in D.materials:                                                     # fire and lens look through more of the haze from here: thinner, so the blacks stay black
    if m.node_tree and any(k in m.name.lower() for k in ("haze", "volume")):
        for nd in m.node_tree.nodes:
            for i in nd.inputs:
                if i.name == "Density" and not i.is_linked: print("HAZE", m.name, nd.type, round(i.default_value, 4), flush=True); i.default_value *= .45

cam = D.objects.new("camB", D.cameras.new("camB")); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 35; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 5.0
for f in range(1, FR + 1):
    u = (f - 1) / (FR - 1); u = u + .045 * math.sin(2 * math.pi * u) * -1; a, b = C0.lerp(C1, u), K0.lerp(K1, u); cam.location = a; cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = (b - a).to_track_quat("-Z", "Y"); cam.data.dof.focus_distance = (LONE - a).length
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f); cam.data.dof.keyframe_insert("focus_distance", frame=f)
s.frame_start, s.frame_end = 1, FR
if OUTB and OUTB != "-": bpy.ops.wm.save_as_mainfile(filepath=OUTB); print("SAVED", OUTB, flush=True)
if STILL and STILL != "-":
    for f in FRS: s.frame_set(f); s.render.filepath = STILL.replace(".png", f"_{f:03d}.png"); t = time.time(); bpy.ops.render.render(write_still=True); print("TIME", f, round(time.time() - t, 1), flush=True)
