"""Camera speed of a Blender scene WITHOUT rendering: looks along a grid of rays, asks where those points stand 1 frame later. Seconds instead of minutes, good for trying a path.
blender -b scene.blend -y --python camera_speed_scene.py [-- step=12]      prints for every second: main part (median) / near part (90 %) in px per frame at 1080p.  Yardstick: main 0.4 to 3.4 on average, fastest second 7.5, near things 17.
Things that move by themselves are not counted, only the camera.  To calm a camera without changing its path: camera_even_v1.py"""
import bpy, sys, os
from mathutils import Vector
W, H, NX, NY = 1920, 1080, 22, 12; SOFT = ("haze", "fog", "beam", "mist", "halo", "glow", "ray", "dust", "speck")
def hide_soft():
    for o in bpy.context.scene.objects:
        if any(k in o.name.lower() for k in SOFT) or o.display_type in {"WIRE", "BOUNDS"} or o.hide_render: o.hide_viewport = True
def px(cam, M, p):      # world point -> pixel for a camera matrix
    q = M.inverted() @ p
    if q.z > -1e-4: return None
    s = cam.data.sensor_width / cam.data.lens / 2; return (.5 + q.x / -q.z / s / 2) * W, (.5 - q.y / -q.z / (s * H / W) / 2) * H
def measure(step=12):
    """[(frame, main, near)] : px per frame at 1080p"""
    sc = bpy.context.scene; cam = sc.camera; R = []; dg = bpy.context.evaluated_depsgraph_get()
    for f in range(sc.frame_start, sc.frame_end, step):
        sc.frame_set(f); M = cam.matrix_world.copy(); s = cam.data.sensor_width / cam.data.lens / 2; P = []
        for i in range(NX):
            for j in range(NY):
                x, y = (i + .5) / NX * 2 - 1, 1 - (j + .5) / NY * 2; d = (M.to_3x3() @ Vector((x * s, y * s * H / W, -1))).normalized(); hit, loc, *_ = sc.ray_cast(dg, M.translation + d * cam.data.clip_start, d); P.append(loc.copy() if hit else M.translation + d * 5000)
        sc.frame_set(f + 1); M2 = cam.matrix_world.copy(); V = sorted((((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5) for p in P if (a := px(cam, M, p)) and (b := px(cam, M2, p))); R.append((f, V[len(V) // 2], V[int(len(V) * .9)]))
    return R
def report(R, step, name):
    n = max(1, round(24 / step)); G = [R[i:i + n] for i in range(0, len(R), n)]; m = [sum(r[1] for r in g) / len(g) for g in G]; q = [sum(r[2] for r in g) / len(g) for g in G]
    print("CAMSPEED", name, f"main {sum(m) / len(m):.2f} fastest second {max(m):.2f} | near {sum(q) / len(q):.2f} / {max(q):.2f}", "<-- too fast" if max(m) > 7.6 or max(q) > 17.5 else "ok"); print("  main", " ".join(f"{v:.1f}" for v in m)); print("  near", " ".join(f"{v:.1f}" for v in q))
if __name__ == "__main__":
    A = dict(a.split("=") for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])); hide_soft(); st = int(A.get("step", 12)); report(measure(st), st, os.path.basename(bpy.data.filepath))
