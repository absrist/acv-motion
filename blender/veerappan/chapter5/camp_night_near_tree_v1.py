"""V S01: the near tree on the right (ring_16) stood so close that its leaves were seen edge-on and looked smeared. 4 m to the side. blender -b camp-night_v1.blend -y --python this -- <new.blend>"""
import bpy, sys
for n in ("ACV_wood_ring_16", "ACV_foot_ACV_wood_ring_16"): o = bpy.data.objects[n]; o.location.x += 4.0; o.location.y -= 1.0
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1], copy=True); print("SAVED")
