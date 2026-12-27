"""The ambulance road of the cold open, version 2 (PC, 27 Dec 2026): ONLY the lorry is turned, everything else is road_v1.blend (a rebuild would throw the dice for the trees again).
User, 27 Dec 15:14: "I dont think the truck was completely blocking on the road, if thats the case why we would have someone saying engine fault, right?. So make the first scene truck direction same as the shooting time direction. I think the truck was facing away from the ambulance nose."
It is parked at the road's edge in the van's own lane, ahead of it, its back to the van (India Today's drawing, Nov 2004; The Hindu, 2004: a lorry parked by the road, policemen hidden in it). The same place as in Chapter XII: about 45 cm on the tar, tail 9 m before the van's nose.
The camera goes on at the same speed for 240 frames (v1: 60), because Chapter XII shows this road for 8 seconds; frames 1 to 60 are the old move, so the clip fits into the old cut.
  blender -b road/road_v1.blend -y --python road_v2_turn-the-lorry.py -- <out.blend>"""
import bpy, sys, math
from mathutils import Vector
out = sys.argv[sys.argv.index("--") + 1]; sc = bpy.context.scene; lo = bpy.data.objects["ACV_lorry"]; lo.location = (16.0, 4.25, -.04); lo.rotation_euler = (math.radians(1.6), 0, 0)      # nose +x like the van's; its left wheels stand on the lower shoulder: it leans a little, as in Chapter XII
N = 240; cam = bpy.data.objects["camA"]; a = Vector((-18.0, -2.4, 10.6)); b = Vector((-17.1428, -2.3118, 10.3404)); cam.animation_data_clear()
for f in (1, N): cam.location = a + (b - a) * ((f - 1) / 59); cam.keyframe_insert("location", frame=f)
for l in cam.animation_data.action.layers:
    for s in l.strips:
        for bag in s.channelbags:
            for fc in bag.fcurves:
                for k in fc.keyframe_points: k.interpolation = "LINEAR"
sc.camera = cam; sc.frame_start, sc.frame_end = 1, N; sc.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
for f in (1, 60, N): sc.frame_set(f); print("[road v2] frame", f, "camera", [round(v, 3) for v in cam.location])
