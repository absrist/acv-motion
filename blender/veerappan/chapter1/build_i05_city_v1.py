"""Veerappan Chapter I, I-05 (Mac, 2026-12-20): Bengaluru at night from high up, 20 s, for the version card
("about 1.30 am / about 3 am, accounts differ", then "4 am"). Shot list: "HyperFrames version cards over the I-04
plate's end". So this reuses the I-04 night-drive scene (build_nightmap_v1.py, ambulance-road palette: matte clay,
teal night; the lit city is the one glowing thing) and only moves the camera: it starts where I-04 ends and
pushes slowly down toward the centre of the city.

  blender -b renders/nightmap_v1.blend --python build_i05_city_v1.py -- renders/i05_city_v1.blend
"""
import bpy, sys

ARGV = sys.argv[sys.argv.index("--") + 1:]
NF = 480                                                          # 20 s at 24 fps
scn = bpy.context.scene
cam, aim = bpy.data.objects["Cam"], bpy.data.objects["Cam_aim"]
scn.frame_set(scn.frame_end)                                      # I-04's last frame = I-05's first
p0, a0 = cam.matrix_world.translation.copy(), aim.matrix_world.translation.copy()
for o in (cam, aim):
    o.animation_data_clear()
d = a0 - p0
p1 = p0 + d * 0.32                                                # 32 % of the way down the line of sight
a1 = a0 + (d.normalized() * 0.0)
a1.z = a0.z
for f, p, a in ((1, p0, a0), (NF, p1, a1)):
    cam.location = p; cam.keyframe_insert("location", frame=f)
    aim.location = a; aim.keyframe_insert("location", frame=f)
for o in (cam, aim):                                              # a slow, even push: ease out at the end only
    for fc in o.animation_data.action.fcurves if hasattr(o.animation_data.action, "fcurves") else []:
        for k in fc.keyframe_points:
            k.interpolation = "BEZIER"
# ambulance-road palette: the ground stays teal night; only the street lights glow. The I-04 town-glow light for
# Bengaluru (a 9000 W pool, fine from 50 km up) floods the land amber this close, so it drops to a fifth.
for o in bpy.data.objects:
    if o.type == "LIGHT" and o.data.type == "POINT" and o.data.energy >= 5000: o.data.energy *= 0.2
scn.frame_start, scn.frame_end = 1, NF
bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(ARGV[0]))
print("I05 saved", tuple(round(v, 2) for v in p0), "->", tuple(round(v, 2) for v in p1), flush=True)
