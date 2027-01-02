"""Scene 67: where the task force camp was. The finished map of Chapter IX, a closer camera from Kamagere to the camp near Gundal Dam (8.4 km by road, about 6.3 km in a straight line: 'about 6 km').
   blender -b CH09_M1_map-gajanur-kamagere_v2.blend -y --python camp_map.py -- <still.png> <samples> <percent> [cam x y z look x y z lens]   env: U 0..1"""
import bpy, sys, os, math, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as W2C
A = sys.argv[sys.argv.index("--") + 1:]; E = lambda k, d: type(d)(os.environ.get(k, d)); sc = bpy.context.scene; D = bpy.data
MX, MY = 111.320 * math.cos(math.radians(11.96)), 110.574; km = lambda la, lo: ((lo - 77.12) * MX, (la - 11.96) * MY)
land = D.objects["ACV_m9_land"]; dg = bpy.context.evaluated_depsgraph_get()
def top(x, y): h = land.ray_cast(Vector((x, y, 60)), Vector((0, 0, -1))); return h[1].z if h[0] else 0.0
KAM, GUN = km(12.1331, 77.2323), km(12.0864, 77.1988); print("KAM", [round(v, 2) for v in KAM], "GUN", [round(v, 2) for v in GUN], "apart", round(math.hypot(KAM[0] - GUN[0], KAM[1] - GUN[1]), 2), flush=True)
cam = sc.camera; cam.animation_data_clear(); cam.constraints.clear()
if cam.parent: cam.parent = None
c = [float(v) for v in A[3:10]] if len(A) > 9 else None
mid = Vector(((KAM[0] + GUN[0]) / 2, (KAM[1] + GUN[1]) / 2, 0)); P = Vector(c[:3]) if c else mid + Vector((7.5, 9.0, 7.5)); Lk = Vector(c[3:6]) if c else mid + Vector((0, 0, .1)); cam.location = P; cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = (Lk - P).to_track_quat("-Z", "Y"); cam.data.lens = c[6] if c else 34.0; cam.data.dof.use_dof = False
bpy.context.view_layer.update()
pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pr.devices]; sc.cycles.device = "GPU"; sc.cycles.samples = int(A[1]); sc.cycles.use_denoising = True; sc.render.resolution_percentage = int(A[2]); sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"; sc.frame_set(1); cam.location = P; cam.rotation_quaternion = (Lk - P).to_track_quat("-Z", "Y")
sx, sy = sc.render.resolution_x, sc.render.resolution_y
out = {}
for n, (x, y) in (("KAMAGERE", KAM), ("GUNDAL", GUN)): v = W2C(sc, cam, Vector((x, y, top(x, y) + .05))); out[n] = [round(v.x * 1920, 1), round((1 - v.y) * 1080, 1), round(v.z, 1)]
ring = []      # the zone round the dam, 1.6 km wide, laid on the land
for i in range(72): a = 2 * math.pi * i / 72; x, y = GUN[0] + .95 * math.cos(a), GUN[1] + .95 * math.sin(a); v = W2C(sc, cam, Vector((x, y, top(x, y) + .04))); ring.append([round(v.x * 1920, 1), round((1 - v.y) * 1080, 1)])
out["ring"] = ring; json.dump(out, open(A[0].replace(".png", ".json"), "w")); print("PINS", {k: v for k, v in out.items() if k != "ring"}, flush=True)
sc.render.filepath = A[0]; bpy.ops.render.render(write_still=True); print("DONE", A[0], flush=True)
