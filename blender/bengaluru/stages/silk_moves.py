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
    # under the high deck west of the junction (the driven road surface is at 12 m, the deck's underside at 24), looking east along it toward
    # the junction; slides out from under it to the north, then rises to a drone view from the west (2 Jan, v2)
    "under": {"dur": 20.0, "rise": 12.0, "side": 2.2, "keys": [
        (0.00, (-135, -28.5, 13.6), (-30, -28, 18.0), 20),
        (0.30, (-134, -27, 18.0), (-28, -27, 17.0), 20),
        (0.50, (-138, -12, 22.0), (-20, -22, 12.0), 21),
        (1.00, (-205, 35, 105.0), (0, -12, 0.0), 24)]},
    # v1: under the low deck south of the junction: too fast on screen (the deck only 2 to 3 m above the camera)
    "under_low": {"dur": 12.0, "rise": 2.3, "keys": [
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

if os.environ.get("SM_EXTRA"):   # more moves from a JSON file {name: {"dur":..,"keys":[[t,[x,y,z],[x,y,z],lens],..]}} (test cameras)
    import json as _json
    for _k, _m in _json.load(open(os.environ["SM_EXTRA"], encoding="utf-8")).items():
        _m["keys"] = [tuple([k[0], tuple(k[1]), tuple(k[2]), k[3]]) for k in _m["keys"]]; MOVES[_k] = _m


def _hermite(keys, u, i):
    ks = [(k[0], V(k[i])) for k in keys]
    if len(ks) == 2: return ks[0][1].lerp(ks[1][1], u)
    j = 1
    while j < len(ks) - 1 and u > ks[j][0]: j += 1
    (t0, a), (t1, b) = ks[j - 1], ks[j]
    m_a = (b - ks[j - 2][1]) / (t1 - ks[j - 2][0]) if j - 2 >= 0 else (b - a) / (t1 - t0)
    m_b = (ks[j + 1][1] - a) / (ks[j + 1][0] - t0) if j + 1 < len(ks) else (b - a) / (t1 - t0)
    h = t1 - t0; s = (u - t0) / h; m_a, m_b = V(m_a), V(m_b)
    for k in range(3):                   # monotone per axis (Fritsch-Carlson): no dips or overshoots between keys
        d = (b[k] - a[k]) / h
        if abs(d) < 1e-9: m_a[k] = m_b[k] = 0.0; continue
        if m_a[k] * d <= 0: m_a[k] = 0.0
        if m_b[k] * d <= 0: m_b[k] = 0.0
        al, be = m_a[k] / d, m_b[k] / d
        if al * al + be * be > 9: tau = 3 / math.hypot(al, be); m_a[k], m_b[k] = tau * al * d, tau * be * d
    return a * (2*s**3 - 3*s**2 + 1) + m_a * h * (s**3 - 2*s**2 + s) + b * (3*s**2 - 2*s**3) + m_b * h * (s**3 - s**2)


def ease(x, r=0.3):                      # ease in, steady middle, ease out
    x = min(1.0, max(0.0, x)); v = 1 / (1 - r)
    if x < r: return v * x * x / (2 * r)
    if x > 1 - r: return 1 - v * (1 - x) ** 2 / (2 * r)
    return v * (x - r / 2)


_WARPS = {}; SIDE = 1.6
def _warp(name):
    """time 0..1 -> place 0..1 on the path, so the picture moves at one even speed with a soft start and end:
    each step costs its turning plus its distance divided by the height above the road ("rise", else 0), so near
    the ground the camera creeps and high up it travels far (the kit6 'rising' / 'evened' idea, 2 Jan)."""
    if name in _WARPS: return _WARPS[name]
    m = MOVES[name]; keys = m["keys"]; g = m.get("rise", 0.0); side = m.get("side", SIDE); n = 800
    us = [i / n for i in range(n + 1)]; P = [_hermite(keys, u, 1) for u in us]; A = [_hermite(keys, u, 2) for u in us]
    S = [0.0]
    for i in range(n):
        d0, d1 = (A[i] - P[i]).normalized(), (A[i + 1] - P[i + 1]).normalized(); h = max(1.0, min(P[i].z, P[i + 1].z) - g)
        sw = 1 + (side - 1) * min(1.0, max(0.0, (30.0 - h) / 20.0))               # the extra weight only near the ground
        dp = P[i + 1] - P[i]; dl = math.hypot(sw * dp.xy.length, dp.z)     # sliding sideways low down shows more than rising
        S.append(S[-1] + math.hypot(d0.angle(d1), dl / h))
    S = [x / S[-1] for x in S]
    def w(x, S=S, us=us):
        e = ease(x); j = 1
        while j < n and S[j] < e: j += 1
        f = (e - S[j - 1]) / max(1e-9, S[j] - S[j - 1]); return us[j - 1] + (us[j] - us[j - 1]) * f
    _WARPS[name] = w; return w


def pose(name, t):
    """camera position, look-at point (both relative to the aim point) and lens at time t (0..1)"""
    m = MOVES[name]
    if "orbit" in m:
        u = ease(t); r, a0, a1, z0, z1 = m["orbit"]; a = math.radians(a0 + (a1 - a0) * u)
        return V((r * math.cos(a), r * math.sin(a), z0 + (z1 - z0) * u)), V(m["look"]), m["lens"]
    keys = m["keys"]; u = _warp(name)(t); p = _hermite(keys, u, 1); l = _hermite(keys, u, 2)
    return p, l, keys[0][3] + (keys[-1][3] - keys[0][3]) * u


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
