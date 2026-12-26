"""Bakes Chapter II's camp fire (chapter2/build_ch02_s12_campfire_v3.py, its gas settings) once, on its own, as OpenVDB files any scene can use (PC, 26 Dec 2026). See fire6.py.
  FIRE_RES=64 FIRE_N=430 blender -b --factory-startup -y --python fire_bake_v1.py      -> renders/fire_vdb/r64/data/fluid_data_####.vdb"""
import bpy, bmesh, os, random, time
VEER = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RES = int(os.environ.get("FIRE_RES", "64")); N = int(os.environ.get("FIRE_N", "430")); OUT = os.path.join(VEER, "renders", "fire_vdb", f"r{RES}"); os.makedirs(OUT, exist_ok=True); R = random.Random(11); R2 = random.Random(5)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; mat = bpy.data.materials.new("m")
def ob(n, bm): me = bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); return o
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v, "co", (v.co.x * .72, v.co.y * .72, v.co.z * 1.02)) for v in bm.verts]; dom = ob("domain", bm); dom.location = (0, 0, .47)
md = dom.modifiers.new("Fluid", "FLUID"); md.fluid_type = "DOMAIN"; ds = md.domain_settings; ds.domain_type = "GAS"; ds.resolution_max = RES; ds.cache_type = "ALL"; ds.cache_directory = OUT; ds.cache_frame_start = 1; ds.cache_frame_end = N; ds.use_noise = False
try: ds.cache_data_format = "OPENVDB"
except Exception as x: print("format", x)
for k, v in dict(vorticity=.32, alpha=.6, beta=.95, burning_rate=.85, flame_smoke=.30, flame_vorticity=.9, flame_max_temp=1.9, flame_ignition=1.25, use_dissolve_smoke=True, dissolve_speed=38, time_scale=1.0).items(): setattr(ds, k, v)
for i, (x, y, z, rr) in enumerate(((.0, .0, .10, .060), (.09, .05, .08, .042), (-.08, .06, .09, .045), (.03, -.10, .07, .040), (-.09, -.05, .06, .032), (.05, .02, .20, .028))):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rr); o = ob(f"source_{i}", bm); o.location = (x, y, z); f = o.modifiers.new("Fluid", "FLUID"); f.fluid_type = "FLOW"; fs = f.flow_settings; fs.flow_type = "FIRE"; fs.flow_behavior = "INFLOW"; fs.surface_distance = .6; fs.fuel_amount = .8; fs.keyframe_insert("fuel_amount", frame=1)
    for q in range(8, N, 9): fs.fuel_amount = R.uniform(.25, .95); fs.keyframe_insert("fuel_amount", frame=q)
sc.frame_start, sc.frame_end = 1, N; sc.render.fps = 24; sc.frame_set(1); bpy.context.view_layer.update(); dom.select_set(True); bpy.context.view_layer.objects.active = dom; t = time.time(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "bake.blend")); bpy.ops.fluid.bake_all(); print("[bake] done", RES, N, round(time.time() - t), "s", sum(len(f) for _, _, f in os.walk(OUT)), "files", flush=True)
