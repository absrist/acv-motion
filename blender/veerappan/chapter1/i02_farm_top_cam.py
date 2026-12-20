"""Chapter I, I-02 (2026-12-20, PC): the approved two-tone Gajanur farm (kidnap/farm/farm_v1.blend) seen from high above,
for the night minute by minute (8.30 to 9.15 pm). Adds camera "camTop"; run BEFORE render_farm.py:

  blender -b kidnap/farm/farm_v1.blend --python chapter1/i02_farm_top_cam.py --python kidnap/render_farm.py -- <out.png> camTop W H S

Env I02_CAM = "look_x,look_y,az,tilt,dist,lens" to try framings (metres / degrees / mm).
"""
import bpy, math, os
from mathutils import Vector
lx, ly, az, tilt, dist, lens = [float(v) for v in os.environ.get("I02_CAM", "9,6,34,70,96,35").split(",")]
look = Vector((lx, ly, 0.0))
a, t = math.radians(az), math.radians(tilt)
fwd = Vector((math.sin(a) * math.cos(t), math.cos(a) * math.cos(t), -math.sin(t)))
cd = bpy.data.cameras.new("camTop"); cd.lens = lens; cd.sensor_width = 36; cd.sensor_fit = "HORIZONTAL"
cd.clip_start = 0.1; cd.clip_end = 3000
ob = bpy.data.objects.new("camTop", cd); bpy.context.scene.collection.objects.link(ob)
ob.location = look - fwd * dist
ob.rotation_euler = fwd.to_track_quat("-Z", "Y").to_euler()
cd.dof.use_dof = True; cd.dof.focus_distance = dist
cd.dof.aperture_fstop = (lens / 1000.0) / (0.0030 * dist)     # a touch less blur than camA (looking down, less depth)
print("camTop at", tuple(round(v, 1) for v in ob.location), "looking at", tuple(look))
