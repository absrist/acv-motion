# turn_road.py -- <out.blend> x y : the intro road with the lorry turned: along the road, nose away from the van. Only the lorry moves
import bpy, sys, math
a = sys.argv[sys.argv.index("--") + 1:]; lo = bpy.data.objects["ACV_lorry"]; lo.location = (float(a[1]), float(a[2]), 0); lo.rotation_euler.z = math.radians(float(a[3]) if len(a) > 3 else 0); bpy.ops.wm.save_as_mainfile(filepath=a[0]); print("[turn]", tuple(lo.location), [round(v, 3) for v in lo.rotation_euler])
