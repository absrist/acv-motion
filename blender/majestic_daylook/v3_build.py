"""Build Majestic v3 from the v2 scene (v2 file is only read, never saved over).

blender -b majestic_daylook/CH01_majestic_blender_v2.blend --python majestic_daylook/v3_build.py
Saves majestic_daylook/CH01_majestic_blender_v3.blend.
"""
import bpy, os, sys, json, traceback

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "CH01_majestic_blender_v3.blend")


def run(files, call):
    ns = {"__name__": "acv_v3"}
    for f in files:
        exec(compile(open(os.path.join(D, f)).read(), f, "exec"), ns)
    return ns[call]()


report = {}
try:
    # no camera shake (user, 2026-12-15: "Camera shake is too much"; Frame Rules)
    cam = bpy.context.scene.camera
    for c in cam.constraints:
        if c.type == "COPY_ROTATION":
            c.mute = True
    report["roads"] = run(["v3_common.py", "v3_roads.py"], "build_roads")
    report["buildings"] = run(["v3_common.py", "v2_textures.py", "v3_buildings.py"], "build_buildings")
    report["trees"] = run(["v3_common.py", "v3_trees.py"], "build_trees")
    report["vehicles"] = run(["v3_common.py", "v2_traffic.py", "v3_vehicles.py"], "build_vehicles")
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False)
    report["saved"] = OUT
except Exception:
    report["error"] = traceback.format_exc()
print("V3REPORT " + json.dumps(report, default=str))
