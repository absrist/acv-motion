"""silk_moves.py: camera moves for the Silk Board junction (CH04_S02 / shot 4.2), 2 Jan 2027.

User, 2 Jan: "Camera angles should be more interactive and also more interesting. You can try some angles like
under the flyover to the drone shot, from road to drone shot. From sky and panning down at the city."
Rules: Principles/04 (a reason for every move, slow, smooth start and stop, something near the lens at the start,
a rise from the ground grows its height by the same factor every second, three stills first).

Keys are relative to the aim point "aim" (the junction centre): (t, camera xyz, look-at xyz, lens mm).
The path is a smooth curve through the keys with one gentle ease over the whole move. Moves with "rise" keep the
camera's height above the road growing by the same factor per second (log-space), so the start does not rush.

Used three ways:
  1. quick framing check, grey solid look, seconds per frame:
     blender -b fill.blend --python silk_moves.py -- preview <move> <out_prefix> [0,0.5,1] [width]
  2. from realify.py, the finished look: RF_MOVE=<move> RF_TS=0,0.5,1  (realify renders <out>_t000.png, _t050.png ...)
  3. later, the animation: key_camera(move, frame_start, frame_end)
"""
import bpy, math, os, sys
from mathutils import Vector as V

FPS = 24
MOVES = {
    # under the low deck south of the junction, looking north along it; out from under it to the east, up to a drone view
    "under": {"dur": 12.0, "rise": 2.3, "keys": [
        (0.00, (50, -114, 4.6), (28, -40, 6.5), 20),
        (0.30, (82, -127, 11.0), (26, -42, 6.0), 21),
        (1.00, (150, -235, 95.0), (0, -12, 2.0), 24)]},
    # in the traffic on the road from the east, at eye height; straight up until the whole junction shows
    "road": {"dur": 12.0, "rise": 1.1, "keys": [
        (0.00, (150, 50, 2.7), (20, 30, 7.0), 24),
        (1.00, (190, 58, 120.0), (0, -6, 0.0), 24)]},
    # from the rainy sky and the city's glow on the horizon, tilting down onto the junction
    "sky": {"dur": 12.0, "keys": [
        (0.00, (-165, -265, 135.0), (420, 720, 330.0), 24),
        (0.55, (-150, -235, 120.0), (110, 220, -10.0), 24),
        (1.00, (-128, -190, 104.0), (0, 0, 0.0), 24)]},
    # a slow orbit at drone height round the junction: the decks slide past each other
    "orbit": {"dur": 14.0, "orbit": (232.0, -127.0, -78.0, 82.0, 76.0), "look": (0, 0, 0.0), "lens": 24},
}


def _hermite(keys, u, i):
    ks = [(k[0], V(k[i])) for k in keys]
    if len(ks) == 2: return ks[0][1].lerp(ks[1][1], u)
    j = 1
    while j < len(ks) - 1 and u > ks[j][0]: j += 1
    (t0, a), (t1, b) = ks[j - 1], ks[j]
    m_a = (b - ks[j - 2][1]) / (t1 - ks[j - 2][0]) if j - 2 >= 0 else (b - a) / (t1 - t0)
    m_b = (ks[j + 1][1] - a) / (ks[j + 1][0] - t0) if j + 1 < len(ks) else (b - a) / (t1 - t0)
    h = t1 - t0; s = (u - t0) / h
    return a * (2*s**3 - 3*s**2 + 1) + m_a * h * (s**3 - 2*s**2 + s) + b * (3*s**2 - 2*s**3) + m_b * h * (s**3 - s**2)


def ease(x, r=0.3):                      # ease in, steady middle, ease out
    x = min(1.0, max(0.0, x)); v = 1 / (1 - r)
    if x < r: return v * x * x / (2 * r)
    if x > 1 - r: return 1 - v * (1 - x) ** 2 / (2 * r)
    return v * (x - r / 2)


def pose(name, t):
    """camera position, look-at point (both relative to the aim point) and lens at time t (0..1)"""
    m = MOVES[name]; u = ease(t)
    if "orbit" in m:
        r, a0, a1, z0, z1 = m["orbit"]; a = math.radians(a0 + (a1 - a0) * u)
        return V((r * math.cos(a), r * math.sin(a), z0 + (z1 - z0) * u)), V(m["look"]), m["lens"]
    keys = m["keys"]; p = _hermite(keys, u, 1); l = _hermite(keys, u, 2)
    lens = keys[0][3] + (keys[-1][3] - keys[0][3]) * u
    if "rise" in m:                      # height above the road grows by the same factor every second
        g = m["rise"]; h0 = keys[0][1][2] - g; h1 = keys[-1][1][2] - g
        p.z = g + h0 * (h1 / h0) ** u
    return p, l, lens


def place(cam, name, t, c0):
    p, l, lens = pose(name, t)
    cam.animation_data_clear()
    for c in list(cam.constraints): cam.constraints.remove(c)
    if cam.data.animation_data: cam.data.animation_data_clear()
    cam.location = c0 + p
    cam.rotation_mode = "XYZ"; cam.rotation_euler = ((c0 + l) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens; cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36.0
    cam.data.clip_start = 0.05


def key_camera(name, f0, f1, cam, c0):
    """keys the camera on every frame f0..f1 (for the animation render later)"""
    qp = None
    for f in range(f0, f1 + 1):
        p, l, lens = pose(name, (f - f0) / max(1, f1 - f0))
        cam.location = c0 + p; q = ((c0 + l) - cam.location).to_track_quat("-Z", "Y")
        if qp is not None and q.dot(qp) < 0: q = -q
        qp = q.copy(); cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = q; cam.data.lens = lens
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f); cam.data.keyframe_insert("lens", frame=f)


if __name__ == "__main__" and "--" in sys.argv and sys.argv[sys.argv.index("--") + 1] == "preview":
    a = sys.argv[sys.argv.index("--") + 2:]
    names, pre = a[0].split(","), a[1]; ts = [float(x) for x in (a[2] if len(a) > 2 else "0,0.5,1").split(",")]
    W = int(a[3]) if len(a) > 3 else 960
    scn = bpy.context.scene; c0 = bpy.data.objects["aim"].matrix_world.translation.copy(); cam = scn.camera
    scn.render.engine = "BLENDER_WORKBENCH"; sh = scn.display.shading
    sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_shadows = True; sh.show_cavity = True
    scn.render.resolution_x = W; scn.render.resolution_y = W * 9 // 16; scn.render.resolution_percentage = 100
    scn.render.image_settings.file_format = "PNG"
    for o in bpy.data.objects:                       # the haze box would cover everything in a solid view
        if o.name == "ACV_haze": o.hide_render = True
    for name, t in [(n_, t_) for n_ in names for t_ in ts]:
        place(cam, name, t, c0)
        scn.render.filepath = "%s_%s_t%03d.png" % (pre, name, round(t * 100)); bpy.ops.render.render(write_still=True)
        p, l, lens = pose(name, t); print("PREVIEW", name, t, "cam", tuple(round(v, 1) for v in p), "look", tuple(round(v, 1) for v in l), "lens", round(lens, 1), flush=True)
