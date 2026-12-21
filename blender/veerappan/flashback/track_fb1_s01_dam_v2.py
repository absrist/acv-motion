"""Screen track for the FB1-S01 overlay on the Mac's camera-move dam (fb1_dam_v2.blend, 2026-12-21, PC).
Frame 1 of the move is the old still's camera (CAM loc/look/lens in build_fb1_dam.py), so the two overlay points picked
on the old still (1920 x 1080: the dam crest between two parapet posts, and the drowned temple tower's right side) are
cast into the scene at frame 1, then every frame projects them through the moving camera. vis = 0 when something
stands between the camera and the point.
  blender -b fb1_dam_v2.blend --python track_fb1_s01_dam_v2.py -- <out.json>"""
import bpy, sys, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; cam = sc.camera; W, H = 1920, 1080
PICKS = {"dam": (1320, 598), "temple": (928, 452)}
dg = bpy.context.evaluated_depsgraph_get()


def ray_through(px, py):
    """world ray from the camera through a pixel of the 1920 x 1080 frame"""
    fr = [cam.matrix_world @ v for v in cam.data.view_frame(scene=sc)]   # tr, br, bl, tl
    tr, br, bl, tl = fr
    u, v = px / W, py / H
    top = tl.lerp(tr, u); bot = bl.lerp(br, u); p = top.lerp(bot, v)
    o = cam.matrix_world.translation
    return o, (p - o).normalized()


sc.frame_set(1); dg.update()
world = {}
for k, (px, py) in PICKS.items():
    o, d = ray_through(px, py)
    hit, loc, nrm, idx, ob, mx = sc.ray_cast(dg, o, d)
    world[k] = loc if hit else None
    print("PICK", k, hit, ob.name if hit else None, tuple(round(c, 2) for c in loc) if hit else None, flush=True)

pos = {}
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    row = {}
    o = cam.matrix_world.translation.copy()
    for k, P in world.items():
        if P is None: continue
        c = world_to_camera_view(sc, cam, P)
        x, y = c.x * W, (1 - c.y) * H
        d = P - o; dist = d.length
        hit, loc, *_ = sc.ray_cast(dg, o, d.normalized(), distance=dist - 0.5)
        vis = 1 if (c.z > 0 and 0 <= c.x <= 1 and 0 <= c.y <= 1 and not hit) else 0
        row[k] = [round(x, 2), round(y, 2), vis]
    pos[str(f)] = row
json.dump({"shot": "FB1_S01_dam_anim_v2", "frames": sc.frame_end, "pos": pos}, open(out, "w"))
print("TRACK", out, sc.frame_end, pos["1"], pos[str(sc.frame_end)], flush=True)
