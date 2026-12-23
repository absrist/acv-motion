"""Screen track for the FB1-S01 overlay on the dam reveal (fb1_dam_v5.blend, 576 frames, 2026-12-23, PC). The move is the user's approved v4 move.
The points are named in the scene, not picked on a still: the drowned bull's right shoulder and the dam's crest, left of the middle. vis = 0 when a point is
out of the picture or something stands in front of it.
  blender -b fb1_dam_v5.blend --python track_fb1_s01_dam_v5.py -- <out.json>"""
import bpy, sys, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
out = sys.argv[sys.argv.index("--") + 1]; sc = bpy.context.scene; cam = sc.camera; W, H = 1920, 1080
b = bpy.data.objects["ACV_drowned_bull"]; d_ = [o for o in bpy.data.objects if o.name.startswith("ACV_dam") and o.type == "MESH"]
top = max((o.matrix_world @ Vector(c)).z for o in d_ for c in o.bound_box)
P = {"bull": b.matrix_world @ Vector((1.0, -.9, 2.0)), "dam": Vector((-120.0, -3.0, 58.0)),
     "temple": bpy.data.objects["ACV_drowned_shrine"].matrix_world.translation + Vector((3.0, -1.1, 4.4))}      # just right of the small temple, for the label
print("POINTS", {k: tuple(round(c, 1) for c in v) for k, v in P.items()}, "dam top", round(top, 1), flush=True)
pos = {}
for f in range(1, sc.frame_end + 1):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); o = cam.matrix_world.translation.copy(); row = {}
    for k, p in P.items():
        c = world_to_camera_view(sc, cam, p); v = p - o; hit, loc, *_ = sc.ray_cast(dg, o, v.normalized(), distance=max(.1, v.length - 4.0))
        while hit and v.length > 1 and sc.ray_cast(dg, o, v.normalized(), distance=v.length - 4.0)[4].name.startswith("ACV_beam_haze"):      # mist boxes don't hide anything
            o2 = loc + v.normalized() * .5; hit, loc, _n, _i, ob, _m = sc.ray_cast(dg, o2, v.normalized(), distance=max(.1, (p - o2).length - 4.0))
            if not hit or not ob.name.startswith("ACV_beam_haze"): break
        row[k] = [round(c.x * W, 2), round((1 - c.y) * H, 2), 1 if (c.z > 0 and 0 <= c.x <= 1 and 0 <= c.y <= 1 and not hit) else 0]
    pos[str(f)] = row
json.dump({"shot": "FB1_S01_dam-reveal_v5", "frames": sc.frame_end, "pos": pos}, open(out, "w"))
for k in P: vis = [f for f in range(1, sc.frame_end + 1) if pos[str(f)][k][2]]; print("SEEN", k, (vis[0], vis[-1], len(vis)) if vis else None, pos["1"][k], pos["120"][k], pos["420"][k], pos["576"][k], flush=True)
