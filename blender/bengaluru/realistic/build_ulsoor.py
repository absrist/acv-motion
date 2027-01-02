"""A real piece of Bengaluru, realistic (Mac, 2 Jan 2027). Made for Ulsoor Lake: shots 0.2 / 0.7 (dawn) and 8.5 / 8.6 (night), ONE scene, ONE camera.
Env UL_PLACE=onekm builds 100 Feet Road, Indiranagar, with 1 km of traffic (shot 4.4, onekm_block.py). A new place = a line in PLACES.

  blender -b --factory-startup --python build_ulsoor.py -- <out.blend>
  then render_still.py (look: dawn | night)

True to the place: lake outline, 7 islands, buildings with heights, towers of Trinity and MG Road, roads and ground heights from our
map data (stages/lpcity/lake_ulsoor.npz); trees stand where Google's satellite picture shows trees (used as a guide only, never
on screen). 1 unit = 1 m, x east, y north, (0, 0) = the middle of the lake. Trees: trees_v1.blend (treegen.py).
"""
import bpy, json, math, os, sys, time
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
T0 = time.time(); argv = sys.argv[sys.argv.index("--") + 1:]; OUT = os.path.abspath(argv[0])
HERE = os.path.dirname(os.path.abspath(__file__)); ST = os.path.join(HERE, "..", "stages")
PLACES = {"ulsoor": dict(npz="lake_ulsoor", c=(0, 0), cam="-400,300", head="130", half="62"),
          "onekm": dict(npz="orr_east", c=(-5270, 2490), cam="-5330,1850", head="5", half="60", white=True),
          "tenkm": dict(npz="city_lakes", fill=("orr_east", "ch04_stopped"), c=(900, -3650), cam="-900,-4300", head="75", half="40", white=True, wide=True, view=(7300, -10300, 340, 40, 36000)),
          "core": dict(npz="city_core", fill=("lake_ulsoor", "city_se"), c=(-1200, -3600), cam="-1500,-7200", head="12", half="48", wide=True, noline=True, view=(-1500, -7200, 12, 48, 17000)),     # shots 0.2, 0.3, 1.9, 2.7: the whole old city from the south, in any year (UL_YEAR)
          "flats": dict(npz="orr_east", c=(2540, 3010), cam="2500,3000", head="90", half="80"),
          "market": dict(npz="lake_ulsoor", c=(-1275, -85), cam="-1090,-150", head="289", half="80"),
          "soudha": dict(npz="lake_ulsoor", c=(-3180, -368), cam="-3030,-512", head="314", half="72")}   # shot 4.6, 10 km of the Outer Ring Road; view = the high camera: x, y, heading, half angle, reach
PLACE = os.environ.get("UL_PLACE", "ulsoor"); PC = PLACES[PLACE]; LAKESIDE = PLACE == "ulsoor"
D = np.load(os.path.join(ST, "lpcity", PC["npz"] + ".npz")); M = json.loads(str(D["meta"])); rng = np.random.default_rng(11); WIDE = PC.get("wide", False)
if WIDE: exec(compile(open(os.path.join(HERE, "wide_city.py")).read(), "wide_city.py", "exec"))      # joins several map pieces and sinks the lakes into the ground
CAM = tuple(float(v) for v in os.environ.get("UL_CAM", PC["cam"]).split(",")); HEAD = float(os.environ.get("UL_HEAD", PC["head"])); HALF = float(os.environ.get("UL_HALF", PC["half"]))   # which way the city is built: a fan from the camera
LVL = 1.0; sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def log(*a): print(f"[{time.time()-T0:5.1f}s]", *a, flush=True)
def unpack(k):
    p = D[k + "_pts"].astype(float); o = np.concatenate([[0], np.cumsum(D[k + "_n"])]); return [p[o[i]:o[i + 1]] for i in range(len(o) - 1)]
def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [1.0]
def closed(p): return p[:-1] if np.allclose(p[0], p[-1]) else p
def chaikin(p, n=2):
    for _ in range(n): q = np.roll(p, -1, 0); p = np.stack([p * .75 + q * .25, p * .25 + q * .75], 1).reshape(-1, 2)
    return p
def inside(x, y, poly):
    x, y = np.asarray(x, float), np.asarray(y, float); r = np.zeros(x.shape, bool); a, b = poly, np.roll(poly, -1, 0)
    for (x0, y0), (x1, y1) in zip(a, b):
        if y0 == y1: continue
        r ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return r
def dist(x, y, poly):
    x, y = np.asarray(x, float), np.asarray(y, float); d = np.full(x.shape, 1e9)
    for a, b in zip(poly, np.roll(poly, -1, 0)):
        v = b - a; t = np.clip(((x - a[0]) * v[0] + (y - a[1]) * v[1]) / max(v @ v, 1e-9), 0, 1); d = np.minimum(d, np.hypot(x - a[0] - t * v[0], y - a[1] - t * v[1]))
    return d
def blur(a, k):
    w = np.exp(-np.linspace(-2, 2, 2 * k + 1) ** 2); w /= w.sum(); p = np.pad(a, k, mode="edge")
    p = np.apply_along_axis(lambda r: np.convolve(r, w, "valid"), 0, p); return np.apply_along_axis(lambda r: np.convolve(r, w, "valid"), 1, p)
def mesh(name, V, F, mats=(), mi=None, fa=None, uv=None, smooth=False):
    """F: (n, 3|4) array or list of such arrays"""
    Fs = F if isinstance(F, list) else [F]; Fs = [np.asarray(f, np.int32) for f in Fs if len(f)]
    sizes = np.concatenate([np.full(len(f), f.shape[1]) for f in Fs]).astype(np.int32); loops = np.concatenate([f.ravel() for f in Fs]).astype(np.int32)
    me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", np.asarray(V, np.float32).ravel()); me.loops.add(len(loops)); me.loops.foreach_set("vertex_index", loops)
    me.polygons.add(len(sizes)); me.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(sizes)[:-1]]).astype(np.int32))
    for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
    me.update(calc_edges=True)
    for k, v in (fa or {}).items():
        v = np.asarray(v, np.float32)
        if v.ndim == 2: a = me.attributes.new(k, "FLOAT_COLOR", "FACE"); a.data.foreach_set("color", np.c_[v[:, :3], np.ones(len(v))].astype(np.float32).ravel())
        else: a = me.attributes.new(k, "FLOAT", "FACE"); a.data.foreach_set("value", v)
    if uv is not None: u = me.uv_layers.new(name="UV"); u.data.foreach_set("uv", np.asarray(uv, np.float32).ravel())
    if smooth: me.polygons.foreach_set("use_smooth", np.ones(len(sizes), bool))
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); return ob

# ---------- materials ----------
class NT:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.t = s.m.node_tree; s.t.nodes.clear(); s.out = s.n("OutputMaterial"); s.p = s.n("BsdfPrincipled"); s.l(s.p.outputs[0], s.out.inputs[0])
    def n(s, kind, **kw):
        x = s.t.nodes.new("ShaderNode" + kind)
        for k, v in kw.items():
            if k in x.inputs: x.inputs[k].default_value = v
            else: setattr(x, k, v)
        return x
    def l(s, a, b): s.t.links.new(a, b)
    def set(s, sock, v):
        if hasattr(v, "node"): s.l(v, sock)
        else: sock.default_value = v
    def math(s, op, a, b=0.0, c=None, clamp=False):
        x = s.n("Math", operation=op, use_clamp=clamp); s.set(x.inputs[0], a); s.set(x.inputs[1], b)
        if c is not None: s.set(x.inputs[2], c)
        return x.outputs[0]
    def mix(s, f, a, b, blend="MIX"):
        x = s.n("Mix", data_type="RGBA", blend_type=blend); s.set(x.inputs[0], f); s.set(x.inputs[6], a); s.set(x.inputs[7], b); return x.outputs[2]
    def attr(s, name, col=False): x = s.n("Attribute", attribute_name=name); return x.outputs["Color" if col else "Fac"]
    def noise(s, scale, detail=5.0, rough=.55, vec=None):
        x = s.n("TexNoise", Scale=scale, Detail=detail, Roughness=rough); s.l(vec or s.n("NewGeometry").outputs["Position"], x.inputs["Vector"]); return x.outputs[0]
    def rng(s, v, a, b, c=0.0, d=1.0): x = s.n("MapRange"); s.l(v, x.inputs[0]); [setattr(x.inputs[i + 1], "default_value", q) for i, q in enumerate((a, b, c, d))]; return x.outputs[0]
    def ramp(s, f, stops):
        r = s.n("ValToRGB"); e = r.color_ramp.elements; e[0].position, e[0].color = stops[0][0], lin(stops[0][1]); e[1].position, e[1].color = stops[-1][0], lin(stops[-1][1])
        for q, c in stops[1:-1]: k = e.new(q); k.color = lin(c)
        s.l(f, r.inputs[0]); return r.outputs[0]
    def bump(s, h, strength, dist_=1.0): b = s.n("Bump", Strength=strength, Distance=dist_); s.l(h, b.inputs["Height"]); s.l(b.outputs[0], s.p.inputs["Normal"])

g = NT("UL_ground"); gc = g.attr("gcol", True); nz = g.noise(.35, 8); c = g.mix(.55, gc, g.ramp(nz, [(.3, "#3A3226"), (.5, "#8E8474"), (.7, "#C9BBA2")]), "OVERLAY"); g.set(g.p.inputs["Base Color"], c); g.p.inputs["Roughness"].default_value = .93; g.p.inputs["Specular IOR Level"].default_value = .25; g.bump(nz, .5, .4); GROUND = g.m
g = NT("UL_grass"); nz = g.noise(.5, 8); g.set(g.p.inputs["Base Color"], g.ramp(nz, [(.3, "#2A3A18"), (.52, "#4B5C27"), (.72, "#7A7440")])); g.p.inputs["Roughness"].default_value = .9; g.bump(nz, .9, .6); GRASS = g.m
g = NT("UL_stone"); nz = g.noise(.9, 6); g.set(g.p.inputs["Base Color"], g.ramp(nz, [(.3, "#57524A"), (.55, "#8C867A"), (.75, "#A79F90")])); g.p.inputs["Roughness"].default_value = .85; g.bump(nz, .6, .3); STONE = g.m
g = NT("UL_whitewall"); nz = g.noise(.7, 7); z = g.n("SeparateXYZ"); g.l(g.n("NewGeometry").outputs["Position"], z.inputs[0]); wet = g.rng(z.outputs[2], LVL + .05, LVL + .5); c = g.ramp(nz, [(.3, "#8F8A7E"), (.5, "#CFCABC"), (.7, "#E4DFD2")]); g.set(g.p.inputs["Base Color"], g.mix(wet, lin("#3F4234"), c)); g.p.inputs["Roughness"].default_value = .75; WHITE = g.m
g = NT("UL_road"); nz = g.noise(.4, 8); g.set(g.p.inputs["Base Color"], g.ramp(nz, [(.3, "#2A2A2A"), (.7, "#45433F")])); g.p.inputs["Roughness"].default_value = .8; ROAD = g.m
g = NT("UL_tank"); g.p.inputs["Base Color"].default_value = lin("#15171A"); g.p.inputs["Roughness"].default_value = .42; TANK = g.m

# water: dark green body, mirror on top; calm lanes and breezy patches, ripples fade with distance so nothing flickers
g = NT("UL_water"); pos = g.n("NewGeometry").outputs["Position"]; mp = g.n("Mapping"); mp.inputs["Scale"].default_value = (1, .45, 1); mp.inputs["Rotation"].default_value = (0, 0, .5); g.l(pos, mp.inputs[0])
calm = g.rng(g.noise(.006, 3, .6), .42, .62, .12, 1.0); r1 = g.noise(.55, 4, .6, mp.outputs[0]); r2 = g.noise(2.6, 3, .55, mp.outputs[0]); h = g.math("ADD", g.math("MULTIPLY", r1, 1.0), g.math("MULTIPLY", r2, .22))
far = g.rng(g.n("CameraData").outputs["View Distance"], 200, 1100, 1.0, .25); b = g.n("Bump", Distance=.16); g.l(h, b.inputs["Height"]); g.l(g.math("MULTIPLY", g.math("MULTIPLY", calm, far), .42), b.inputs["Strength"]); g.l(b.outputs[0], g.p.inputs["Normal"])
g.set(g.p.inputs["Base Color"], g.mix(g.noise(.01, 4), lin("#0D1A15"), lin("#1E2C1E"))); g.p.inputs["IOR"].default_value = 1.333; g.set(g.p.inputs["Roughness"], g.rng(calm, .1, 1, .025, .10)); WATER = g.m

# buildings: UV = (bay, floor) in whole units, so no window is ever cut by a corner
def wallmat(name, glass):
    g = NT(name); uv = g.n("UVMap", uv_map="UV").outputs[0]; s = g.n("SeparateXYZ"); g.l(uv, s.inputs[0]); u, v = s.outputs[0], s.outputs[1]; fu, fv = g.math("FRACT", u), g.math("FRACT", v); geo = g.n("NewGeometry"); win_ok = g.attr("win")
    cell = g.n("CombineXYZ"); g.l(g.math("FLOOR", u), cell.inputs[0]); g.l(g.math("FLOOR", v), cell.inputs[1]); g.l(g.attr("bid"), cell.inputs[2]); wn = g.n("TexWhiteNoise", noise_dimensions="3D"); g.l(cell.outputs[0], wn.inputs["Vector"]); rnd, rcol = wn.outputs["Value"], wn.outputs["Color"]
    def box(x, a, b_): return g.math("MULTIPLY", g.math("GREATER_THAN", x, a), g.math("LESS_THAN", x, b_))
    col = g.attr("bcol", True); grime = g.ramp(g.noise(.25, 6), [(.3, "#8E887C"), (.6, "#FFFFFF")]); streak = g.n("Mapping"); streak.inputs["Scale"].default_value = (.55, .55, .05); g.l(geo.outputs["Position"], streak.inputs[0]); stn = g.ramp(g.noise(1.4, 5, .6, streak.outputs[0]), [(.5, "#FFFFFF"), (.8, "#B5AC9C")])
    wall = g.mix(.45, g.mix(.5, col, grime, "MULTIPLY"), stn, "MULTIPLY")
    if glass:
        w = g.math("MULTIPLY", box(fu, .035, .965), box(fv, .0, .74)); wallc = g.mix(.5, wall, lin("#6F7478"), "MIX"); gl = g.mix(rnd, lin("#0E1A1E"), lin("#274046")); rw = .09
    else:
        w = g.math("MULTIPLY", box(fu, .27, .73), box(fv, .30, .74)); ledge = g.math("MULTIPLY", box(fu, .2, .8), box(fv, .745, .80)); under = g.math("MULTIPLY", box(fu, .2, .8), box(fv, .66, .745)); band = box(fv, .0, .05)
        wallc = g.mix(g.math("MULTIPLY", ledge, .6), wall, lin("#E8E2D6")); wallc = g.mix(g.math("MULTIPLY", under, .45), wallc, lin("#2B2721"), "MIX"); wallc = g.mix(g.math("MULTIPLY", band, .18), wallc, lin("#F2EDE2")); gl = g.ramp(rnd, [(0, "#0B0D0F"), (.55, "#1B2125"), (.8, "#4A4A44"), (1, "#8C8470")]); rw = .22
    w = g.math("MULTIPLY", w, win_ok); g.set(g.p.inputs["Base Color"], g.mix(w, wallc, gl)); g.set(g.p.inputs["Roughness"], g.rng(w, 0, 1, .78, rw)); g.p.inputs["Specular IOR Level"].default_value = .4
    # night: which windows are lit and in which lamp colour (UL_LIT is a value node, 0 by day)
    lit = g.n("Value"); lit.label = lit.name = "UL_LIT"; lit.outputs[0].default_value = 0; sc2 = g.n("SeparateColor"); g.l(rcol, sc2.inputs[0]); on = g.math("LESS_THAN", sc2.outputs[1], g.math("MULTIPLY", lit.outputs[0], g.attr("lit")))
    lamp = g.ramp(sc2.outputs[2], [(0, "#FFB25E"), (.35, "#FFD29A"), (.6, "#FFEBD0"), (.8, "#E6F1FF"), (1, "#C9F5E4")]); g.set(g.p.inputs["Emission Color"], lamp); pw = g.n("Value"); pw.label = pw.name = "UL_WINPOW"; pw.outputs[0].default_value = 0
    g.set(g.p.inputs["Emission Strength"], g.math("MULTIPLY", g.math("MULTIPLY", g.math("MULTIPLY", w, on), pw.outputs[0]), g.rng(rnd, 0, 1, .35, 1.3))); return g.m
WALL, GLASS = wallmat("UL_wall", False), wallmat("UL_glass", True)
g = NT("UL_roof"); nz = g.noise(.3, 7); g.set(g.p.inputs["Base Color"], g.mix(.8, g.attr("rcol", True), g.ramp(nz, [(.3, "#6E675B"), (.65, "#FFFFFF")]), "MULTIPLY")); g.p.inputs["Roughness"].default_value = .88; ROOF = g.m

# ---------- lake, islands, land ----------
FAR_TRI = np.array([[9e5, 9e5], [9e5 + 9, 9e5], [9e5, 9e5 + 9]])   # no lake here: one far away, so every test below says "dry land"
lakes = [closed(p) for p in unpack("lake")]
if WIDE and YEAR < 2026: lakes += [chaikin(closed(p), 1) for k_ in ("w73", "lost") if k_ + "_pts" in D.files for p, y_ in zip(unpack(k_), D[k_ + "_yr"]) if y_ > YEAR and len(closed(p)) > 2]      # the lakes that were still there that year
main = -1 if not LAKESIDE else max((i for i, p in enumerate(lakes) if np.hypot(*p.mean(0)) < 400), key=lambda i: len(lakes[i])); LAKE = chaikin(lakes[main], 1) if LAKESIDE else FAR_TRI
ISL = [chaikin(closed(h), 2) for h, o in zip(unpack("lakeh"), D["lakeh_of"]) if o == main]; log("lake", len(LAKE), "islands", len(ISL))
x0, y0, x1, y1 = M["box"]; GH = D["GH"] - M["at_h"]; GH = blur(GH, 2)
if WIDE: GH, LAKEZ = sink_lakes(GH, lakes, x0, y0)
def dem(x, y):
    u = np.clip((np.asarray(x, float) - x0) / 100, 0, GH.shape[1] - 1.001); v = np.clip((np.asarray(y, float) - y0) / 100, 0, GH.shape[0] - 1.001); j = u.astype(int); i = v.astype(int); u = u - j; v = v - i
    return (GH[i, j] * (1 - u) + GH[i, j + 1] * u) * (1 - v) + (GH[i + 1, j] * (1 - u) + GH[i + 1, j + 1] * u) * v
CX0, CY0 = PC["c"]
if not LAKESIDE: LVL = float(dem(CX0, CY0)) - 2.0
FLOOR = LVL + 2.2 if LAKESIDE else -1e9
def land(x, y):
    """ground height; near the lake the bank is 2.2 m over the water and rises gently, under the lake it dips"""
    x = np.asarray(x, float); y = np.asarray(y, float); z = np.maximum(dem(x, y), FLOOR); near = (np.abs(x) < 700) & (np.abs(y) < 900) & LAKESIDE
    if near.any():
        xn, yn = x[near], y[near]; d = dist(xn, yn, LAKE); i = inside(xn, yn, LAKE); k = np.clip((d - 6) / 130, 0, 1); k = k * k * (3 - 2 * k); zn = (LVL + 1.9) * (1 - k) + z[near] * k; zn[i] = LVL - np.minimum(d[i] * .4, 3) - .4; z[near] = zn
    return z
# satellite: where trees are, and what colour the ground has (green / earth / built), never the picture itself
im = bpy.data.images.load(os.path.join(HERE, "..", "..", "..", "acv-remotion", "public", "gmap", "CH00_S07_ref_google_sat_ulsoor_z16.png")); W, H = im.size; px = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(H, W, 4)[::2, ::2, :3]; H2, W2 = px.shape[:2]; MPP = 156543.03392 * math.cos(math.radians(12.9825)) / 2 ** 16 / 2 * 2
gx0 = (77.6195 - M["grid"]["clon"]) * M["grid"]["mx"] - M["at_m"][0]; gy0 = (12.9825 - M["grid"]["clat"]) * M["grid"]["my"] - M["at_m"][1]; gx0 = gx0 if LAKESIDE else 9e5   # the picture shows Ulsoor only
log("satellite centre", round(gx0, 1), round(gy0, 1), "m/px", round(MPP, 2))
def sat_xy(x, y): return np.clip(((np.asarray(y) - gy0) / MPP + H2 / 2).astype(int), 0, H2 - 1), np.clip(((np.asarray(x) - gx0) / MPP + W2 / 2).astype(int), 0, W2 - 1)
def in_sat(x, y): return (np.abs(np.asarray(x) - gx0) < W2 / 2 * MPP - 5) & (np.abs(np.asarray(y) - gy0) < H2 / 2 * MPP - 5)
r, g_, b_ = px[..., 0], px[..., 1], px[..., 2]; lum = .3 * r + .59 * g_ + .11 * b_; canopy = ((g_ > r * 1.02) & (g_ > b_ * 1.05) & (lum < .36)).astype(float); can_s = blur(canopy, 2); can_w = blur(canopy, 9); sat_soft = np.stack([blur(px[..., k], 5) for k in range(3)], -1); log("canopy share", round(float(canopy.mean()), 3))
def groundcol(x, y):
    i, j = sat_xy(x, y); c = sat_soft[i, j]; ok = in_sat(x, y); t = np.clip(can_w[i, j], 0, 1); green, earth, built = np.array(lin("#4A5527")[:3]), np.array(lin("#8A5A3A")[:3]), np.array(lin("#857C6D")[:3]); warm = np.clip((c[..., 0] - c[..., 2]) * 4, 0, 1)
    col = built * (1 - warm)[..., None] + earth * warm[..., None]; col = col * (1 - t)[..., None] + green * t[..., None]; col[~ok] = built * .6 + green * .4; return col
if WIDE: groundcol = wide_ground
def grid(name, xs, ys, hole=None):
    X, Y = np.meshgrid(xs, ys); Z = land(X.ravel(), Y.ravel()); n, m = len(ys), len(xs); i = np.arange((n - 1) * (m - 1)); q = i // (m - 1) * m + i % (m - 1); F = np.c_[q, q + 1, q + m + 1, q + m]; cx, cy = X.ravel()[F].mean(1), Y.ravel()[F].mean(1)
    if hole: k = ~((cx > hole[0]) & (cx < hole[2]) & (cy > hole[1]) & (cy < hole[3])); F, cx, cy = F[k], cx[k], cy[k]
    if hole: Z = Z - .0
    return mesh(name, np.c_[X.ravel(), Y.ravel(), Z], F, [GROUND], fa={"gcol": groundcol(cx, cy)}, smooth=True)
NB = (CX0 - 700, CY0 - 900, CX0 + 700, CY0 + 900); grid("UL_land_near", np.arange(NB[0], NB[2] + 1, 7.0), np.arange(NB[1], NB[3] + 1, 7.2))
if LAKESIDE: grid("UL_land_far", np.arange(-7000, 7001, 50.0), np.arange(-9000, 3001, 50.0), NB)
elif WIDE: grid("UL_land_far", np.arange(x0 + 50, x1 - 50, 50.0), np.arange(y0 + 50, y1 - 50, 50.0), NB); grid("UL_land_outer", np.arange(x0 - 40000, x1 + 40001, 500.0), np.arange(y0 - 20000, y1 + 50001, 500.0), (x0 + 300, y0 + 300, x1 - 300, y1 - 300))
else: grid("UL_land_far", np.arange(CX0 - 8000, CX0 + 8001, 50.0), np.arange(CY0 - 2700, CY0 + 9001, 50.0), NB)
if LAKESIDE: xs = np.array([LAKE[:, 0].min() - 3, LAKE[:, 0].max() + 3]); ys = np.array([LAKE[:, 1].min() - 3, LAKE[:, 1].max() + 3]); mesh("UL_water", [(xs[0], ys[0], LVL), (xs[1], ys[0], LVL), (xs[1], ys[1], LVL), (xs[0], ys[1], LVL)], np.array([[0, 1, 2, 3]]), [WATER])
def wall_ring(name, P, z0, z1, th, mat_):
    """a low wall along a closed line: outer face, top, inner face"""
    t = np.roll(P, -1, 0) - np.roll(P, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; nn = np.c_[t[:, 1], -t[:, 0]]; n = len(P); rows = [np.c_[P, np.full(n, z0)], np.c_[P, np.full(n, z1)], np.c_[P - nn * th, np.full(n, z1)], np.c_[P - nn * th, np.full(n, z0)]]; i = np.arange(n); j = (i + 1) % n
    return mesh(name, np.concatenate(rows), np.concatenate([np.c_[i + k * n, j + k * n, j + (k + 1) * n, i + (k + 1) * n] for k in range(3)]), [mat_])
if LAKESIDE: wall_ring("UL_bank_wall", LAKE, LVL - 1, LVL + 2.0, .7 if np.sum(LAKE[:, 0] * np.roll(LAKE[:, 1], -1) - np.roll(LAKE[:, 0], -1) * LAKE[:, 1]) < 0 else -.7, STONE)
IV, IF, vo = [], [], 0
for k, p in enumerate(ISL):
    s = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]); wall_ring(f"UL_island_wall_{k}", p, LVL - 1, LVL + 1.0, .55 if s > 0 else -.55, WHITE); tri = np.array(tessellate_polygon([[Vector((*q, 0)) for q in p]])); IV.append(np.c_[p, np.full(len(p), LVL + .85)]); IF.append(tri + vo); vo += len(p)
if IV: mesh("UL_island_grass", np.concatenate(IV), np.concatenate(IF), [GRASS])
if WIDE: wide_lakes()
log("land done")

# ---------- buildings ----------
BH = D["bh"].astype(float); bp = D["bpts"].astype(float); bn = D["bn"].astype(int); o = np.concatenate([[0], np.cumsum(bn)]); cen = np.add.reduceat(bp, o[:-1], 0) / bn[:, None]; d = np.hypot(cen[:, 0] - CAM[0], cen[:, 1] - CAM[1]); az = np.degrees(np.arctan2(cen[:, 0] - CAM[0], cen[:, 1] - CAM[1])) % 360; da = np.abs((az - HEAD + 180) % 360 - 180)
keep = (da < HALF) & (d < 7200) | (np.hypot(cen[:, 0] - CX0, cen[:, 1] - CY0) < 1000); vin = inside(bp[:, 0], bp[:, 1], LAKE); keep &= np.add.reduceat(vin.astype(int), o[:-1]) < 2   # 5 stray footprints stand in the water
_nl = np.hypot(cen[:, 0], cen[:, 1]) < 900; dl = np.full(len(cen), 1e9); dl[_nl] = dist(cen[_nl, 0], cen[_nl, 1], LAKE); BH = np.where(dl < 16, np.minimum(BH, 4.2), BH)   # the boat club and pump rooms on the bank are low
tower = D["btw"].astype(bool); ROADLINE = None
if WIDE: keep = wide_keep(cen); BH = year_heights(BH)
if PLACE == "market": BH[266] = 16.0      # shot 5.7, Commercial Street: the map data says 54.7 m here, Google's satellite picture shows low roofs
if PLACE == "soudha":      # shot 6.6: Vidhana Soudha itself comes from soudha_block.py, so the map's blocks on its ground go; no photo from the front shows anything taller behind it
    keep[[91140, 20613, 36840, 35483, 146525, 28729]] = False; BH[93467] = 22.0; _r = cen - [-3180, -368]; _u, _n = _r @ [.6919, .7220], _r @ [.7220, -.6919]; keep[(np.abs(_u) < 126) & (_n > -70) & (_n < 166)] = False; BH = np.where((_n < 0) & (np.hypot(_u, _n) < 2200), np.minimum(BH, 13.0), BH)
if PLACE == "flats": keep[[92038, 91961, 52693]] = False      # shot 5.6: these 2 blocks (and the low outline around them) are built in detail by rent_block.py
if PLACE == "onekm":   # the real line of 100 Feet Road: the middle between its two carriageways in the map data
    _P = unpack("road_primary"); _n = np.concatenate([_P[i] for i in (477, 163)]); _s = np.concatenate([_P[i][::-1] for i in (181, 178)]); _y = np.linspace(1975, 3010, 208); _o = lambda q: q[np.argsort(q[:, 1])]; ROADLINE = np.c_[(np.interp(_y, *_o(_n).T[::-1]) + np.interp(_y, *_o(_s).T[::-1])) / 2, _y]; ROADLINE[:, 0] = np.convolve(np.pad(ROADLINE[:, 0], 12, mode="edge"), np.ones(25) / 25, "valid")
    _rx = np.interp(bp[:, 1], ROADLINE[:, 1], ROADLINE[:, 0]); _in = (np.abs(bp[:, 0] - _rx) < 15.6) & (bp[:, 1] > 1975) & (bp[:, 1] < 3010); keep &= np.add.reduceat(_in.astype(int), o[:-1]) == 0; log("footprints on the road taken out", int((np.add.reduceat(_in.astype(int), o[:-1]) > 0).sum()))
RC, WC = [], [("#F1E4C8", 5), ("#F4F0E8", 5), ("#E9D3A8", 3.5), ("#F0C9B6", 2.5), ("#BFD6E6", 2.5), ("#F3C998", 2.5), ("#C4DEC0", 2.5), ("#F1E08F", 2.5), ("#D9D6CF", 2), ("#D99A7C", 1.6), ("#CDBFE0", 1.3), ("#EBC14A", 1), ("#8CC7B5", 1.2), ("#7FB2DA", 1), ("#C46A4A", .8), ("#4FA3A0", .5)]
if PC.get("white"): WC = [("#F4F1EA", 6), ("#ECE7DB", 5), ("#F7F3E8", 4), ("#E6DECB", 3), ("#DAD8D2", 3), ("#EFE2C8", 2), ("#E9C9B4", .7), ("#C8D8DC", .7)]   # number shots: the white city of the Living Terrain
WCc = np.array([lin(c)[:3] for c, _ in WC]); WCp = np.array([w for _, w in WC]); WCp = WCp / WCp.sum(); RFc = np.array([lin(c)[:3] for c in ("#9A968D", "#C9C6BD", "#E1DED6", "#B9B2A6" if PC.get("white") else "#8A4A36", "#6E6A62")])
V, UV, Fw, Ft, fw, ft, vo = [], [], [], [], {k: [] for k in ("bid", "win", "lit", "bcol", "mi")}, {"rcol": []}, 0; TANKS = []; RV = []; SL = []; zc = land(cen[:, 0], cen[:, 1])
for i in np.where(keep)[0]:
    p = closed(bp[o[i]:o[i + 1]]); n = len(p)
    if n < 3: continue
    q = np.roll(p, -1, 0); area = .5 * np.sum(p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1])
    if area < 0: p = p[::-1]; q = np.roll(p, -1, 0); area = -area
    if area < 28: continue
    h = BH[i]; nf = max(1, round(h / 3.15)); h = nf * 3.15; z0 = zc[i]; par = .9 if d[i] < 2200 else 0.; gl = tower[i] and h > 32 and rng.random() < .55; L = np.linalg.norm(q - p, axis=1); nb = np.round(L / (1.6 if gl else 3.1)).astype(int); col = WCc[rng.choice(len(WCc), p=WCp)] * rng.uniform(.82, 1.0); bid = rng.random() * 997
    V.append(np.concatenate([np.c_[p, np.full(n, z0 - 2.5)], np.c_[p, np.full(n, z0)], np.c_[p, np.full(n, z0 + h)], np.c_[p, np.full(n, z0 + h + par)]])); k = np.arange(n); k2 = (k + 1) % n
    for row, (va, vb, wn_) in enumerate(((0, 0, 0), (0, nf, 1), (0, .2, 0))):
        if row == 2 and not par: continue
        Fw.append(np.c_[k + row * n, k2 + row * n, k2 + (row + 1) * n, k + (row + 1) * n] + vo); u1 = np.maximum(nb, 1); UV.append(np.stack([np.c_[np.zeros(n), np.full(n, va)], np.c_[u1, np.full(n, va)], np.c_[u1, np.full(n, vb)], np.c_[np.zeros(n), np.full(n, vb)]], 1).reshape(-1, 2)); fw["win"].append(np.where(nb > 0, wn_, 0)); fw["bid"].append(np.full(n, bid)); fw["lit"].append(np.full(n, rng.beta(1.3, 3.2))); fw["bcol"].append(np.tile(col, (n, 1))); fw["mi"].append(np.full(n, 1 if gl else 0))
    if d[i] < 750 and not gl:
        t_ = (q - p) / np.maximum(L, 1e-6)[:, None]; nn_ = np.c_[t_[:, 1], -t_[:, 0]]; bal = L.argmax() if rng.random() < .55 else -1; bc = rng.integers(0, max(1, nb.max()), 2)
        for w_ in np.where(nb > 0)[0]:
            bw = L[w_] / nb[w_]; cb, ff = np.meshgrid(np.arange(nb[w_]), np.arange(nf)); cb, ff = cb.ravel(), ff.ravel(); m0 = p[w_] + t_[w_] * ((cb + .5) * bw)[:, None]; isb = (w_ == bal) & np.isin(cb, bc) & (ff > 0)
            for sel, hw, dep, za, zb in ((~isb, .31 * bw, .5, .755, .785), (isb, .48 * bw, 1.15, -.02, .03), (isb, .48 * bw, 1.15, .03, .33)):
                if sel.any(): SL.append(np.c_[m0[sel], np.full(sel.sum(), z0) + ff[sel] * 3.15, np.tile(np.r_[t_[w_], nn_[w_], hw, dep, za * 3.15, zb * 3.15, col], (sel.sum(), 1))])
    vo += 4 * n; tri = np.array(tessellate_polygon([[Vector((*v_, 0)) for v_ in p]])).reshape(-1, 3); RV.append((np.c_[p, np.full(n, z0 + h)], tri))
    c0 = np.array([.62, .2, .1, .03, .05]); i_, j_ = sat_xy(*cen[i])
    if in_sat(*cen[i]): s_ = sat_soft[i_, j_]; c0 = np.array([.1, .05, .02, .8, .03]) if s_[0] > s_[2] * 1.5 and s_[0] > .35 else (np.array([.2, .35, .4, .02, .03]) if s_.mean() > .55 else c0)
    ft["rcol"].append(np.tile(RFc[rng.choice(5, p=c0 / c0.sum())] * rng.uniform(.8, 1), (len(tri), 1)))
    if d[i] < 2300 and area > 55 and inside(cen[i, 0], cen[i, 1], p):
        s_ = math.sqrt(area); e = q[L.argmax()] - p[L.argmax()]; e /= np.linalg.norm(e) + 1e-9; TANKS.append((cen[i, 0], cen[i, 1], z0 + h, e[0], e[1], min(s_, 22), int(rng.integers(1, 4 if area < 300 else 7)), col))
Vr = np.concatenate([a for a, _ in RV]); off = np.concatenate([[0], np.cumsum([len(a) for a, _ in RV])]); Fr = np.concatenate([t + k for (_, t), k in zip(RV, off)])
mesh("UL_buildings", np.concatenate(V), np.concatenate(Fw), [WALL, GLASS], np.concatenate(fw["mi"]), {k: np.concatenate(fw[k]) for k in ("bid", "win", "lit", "bcol")}, np.concatenate(UV)); mesh("UL_roofs", Vr, Fr, [ROOF], fa={"rcol": np.concatenate(ft["rcol"])}); log("buildings", len(RV), "roof sets", len(TANKS))
if SL:
    Q = np.concatenate(SL); c3 = np.array([[-1, 0, 0], [1, 0, 0], [1, 1, 0], [-1, 1, 0], [-1, 0, 1], [1, 0, 1], [1, 1, 1], [-1, 1, 1]], float); xy = Q[:, None, :2] + Q[:, None, 3:5] * (c3[None, :, :1] * Q[:, None, 7:8]) + Q[:, None, 5:7] * (c3[None, :, 1:2] * Q[:, None, 8:9]); zz = Q[:, None, 2] + Q[:, None, 9] * (1 - c3[None, :, 2]) + Q[:, None, 10] * c3[None, :, 2]
    V8 = np.concatenate([xy, zz[..., None]], 2).reshape(-1, 3); f8 = np.array([[4, 5, 6, 7], [3, 2, 1, 0], [2, 3, 7, 6], [1, 2, 6, 5], [3, 0, 4, 7]]); mesh("UL_slabs", V8, (f8[None] + 8 * np.arange(len(Q))[:, None, None]).reshape(-1, 4), [ROOF], fa={"rcol": np.repeat(np.minimum(Q[:, 11:14] * 1.05, .9), 5, 0)}); log("sunshades and balconies", len(Q))
# roof life: stair rooms, black water tanks on stands
bxV, bxF, bxC, tkV, tkF = [], [], [], [], []; cube = np.array([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], float) * [.5, .5, 1]; cf = np.array([[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]]); a8 = np.arange(8) * math.pi / 4
for x, y, z, ex, ey, s_, nt_, col in TANKS:
    R2 = np.array([[ex, ey], [-ey, ex]]); pl = lambda v, ox, oy: (v @ R2) + [x + ox * ex - oy * ey, y + ox * ey + oy * ex]
    a = rng.uniform(-.22, .22) * s_; b = rng.uniform(-.15, .15) * s_; v = cube * [3.2, 4.0, 2.7]; bxV.append(np.c_[pl(v[:, :2], a, b), v[:, 2] + z]); bxF.append(cf + 8 * len(bxF)); bxC.append(np.tile(col, (5, 1)))
    for k in range(nt_):
        ox, oy = rng.uniform(-.3, .3, 2) * s_; rr, hh = rng.uniform(.55, .8), rng.uniform(1.2, 1.6); up_ = rng.random() < .35; ox, oy = (a + rng.uniform(-.8, .8), b + rng.uniform(-1.1, 1.1)) if up_ else (ox, oy); base = z + (2.7 if up_ else .25); ring = np.c_[np.cos(a8), np.sin(a8)] * rr; vo = 16 * len(tkF); tkV.append(np.concatenate([np.c_[pl(ring, ox, oy), np.full(8, base)], np.c_[pl(ring * .92, ox, oy), np.full(8, base + hh)]])); i = np.arange(8); j = (i + 1) % 8; tkF.append([np.c_[i, j, j + 8, i + 8] + vo, np.array([[8, 9, 10, 11], [8, 11, 12, 15], [12, 13, 14, 15]]) + vo])
mesh("UL_stairrooms", np.concatenate(bxV), np.concatenate(bxF), [ROOF], fa={"rcol": np.concatenate(bxC)}); mesh("UL_tanks", np.concatenate(tkV), np.concatenate([np.concatenate(f) for f in tkF]), [TANK]); log("roof things", len(bxF), len(tkF))
# ---------- roads ----------
RM, RM0, RMS = np.zeros((1500, 1500), bool), (CAM[0] - 3000, CAM[1] - 3000), 4.0     # 4 m raster of roads, so no tree stands on one
for key, w in (("road_major", 15), ("road_primary", 13), ("road_secondary", 10), ("road_tertiary", 8), ("road_minor", 5.5)):
    V, F, vo = [], [], 0
    for p in unpack(key):
        if len(p) < 2 or np.hypot(*(p.mean(0) - CAM)) > (1e9 if WIDE else 4200) or (WIDE and not road_then(key, p)): continue
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); n = max(2, int(s[-1] / 14) + 1); t = np.linspace(0, s[-1], n); q = np.c_[np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])]; dq = np.linspace(0, 1, 5)[:, None, None]; fq = (q[:-1] * (1 - dq) + q[1:] * dq).reshape(-1, 2); rj = ((fq - RM0) / RMS).astype(int); rk = (rj >= 1).all(1) & (rj < 1499).all(1); RM[rj[rk, 1], rj[rk, 0]] = True; tg = np.gradient(q, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None] + 1e-9; nn = np.c_[-tg[:, 1], tg[:, 0]] * w / 2; a, b = q + nn, q - nn; V.append(np.concatenate([np.c_[a, land(a[:, 0], a[:, 1]) + .22], np.c_[b, land(b[:, 0], b[:, 1]) + .22]])); i = np.arange(n - 1); F.append(np.c_[i + n, i + n + 1, i + 1, i] + vo); vo += 2 * n
    if V: mesh("UL_" + key, np.concatenate(V), np.concatenate(F), [ROAD])
log("roads")
# ---------- trees ----------
with bpy.data.libraries.load(os.path.join(HERE, "trees_v1.blend")) as (s, t): t.objects = [n for n in s.objects if n.startswith("T_")]
tcol = bpy.data.collections.new("UL_tree_kinds"); [tcol.objects.link(ob) for ob in t.objects]; KIND = {ob.name: ob for ob in t.objects}
pts = {k: [] for k in KIND}; occ = {}
def free(x, y, r_):
    k = (int(x // 8), int(y // 8))
    for i in range(k[0] - 2, k[0] + 3):
        for j in range(k[1] - 2, k[1] + 3):
            for (a, b, c) in occ.get((i, j), ()):
                if (a - x) ** 2 + (b - y) ** 2 < ((r_ + c) * .5) ** 2 * 1.0: return False
    occ.setdefault(k, []).append((x, y, r_)); return True
def put(kind, x, y, z, s_): pts[kind].append((x, y, z, s_, rng.random() * 6.283))
rain, rnd_, tall = ["T_rain_a", "T_rain_b", "T_rain_c"], ["T_round_a", "T_round_b"], ["T_tall_a"]
for p in ISL:                       # islands: old rain trees close together, leaning over the wall, a few palms' worth of small trees under them
    lo, hi = p.min(0), p.max(0); n = 0; ar = .5 * abs(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]))
    for _ in range(900):
        x, y = rng.uniform(lo, hi)
        if not inside(x, y, p) or dist(x, y, p) < 2.2: continue
        big = n < max(2, ar / 190); rr = 12.5 if big else 5
        if free(x, y, rr): put(rng.choice(rain) if big else rng.choice(rnd_ + tall, p=[.42, .42, .16]), x, y, LVL + .7, rng.uniform(.72, 1.02) if big else rng.uniform(.5, .85)); n += 1
        if n > ar / 75: break
    log("island trees", n, "area", round(ar))
bi = {}                             # building centres, to keep trunks out of houses
for i in np.where(keep)[0]: bi.setdefault((int(cen[i, 0] // 20), int(cen[i, 1] // 20)), []).append(i)
def in_house(x, y):
    a, b = int(x // 20), int(y // 20)
    return any(inside(x, y, bp[o[i]:o[i + 1]]) for u in range(a - 1, a + 2) for w in range(b - 1, b + 2) for i in bi.get((u, w), ()))
n = 0
cand = np.c_[rng.uniform(gx0 - W2 / 2 * MPP + 8, gx0 + W2 / 2 * MPP - 8, 90000), rng.uniform(gy0 - H2 / 2 * MPP + 8, gy0 + H2 / 2 * MPP - 8, 90000)]; i_, j_ = sat_xy(cand[:, 0], cand[:, 1]); cs, cw = can_s[i_, j_], can_w[i_, j_]; dc = np.hypot(cand[:, 0] - CAM[0], cand[:, 1] - CAM[1]); ac = np.abs((np.degrees(np.arctan2(cand[:, 0] - CAM[0], cand[:, 1] - CAM[1])) - HEAD + 180) % 360 - 180); ok = (cs > .5) & ~inside(cand[:, 0], cand[:, 1], LAKE) & (dist(cand[:, 0], cand[:, 1], LAKE) > 3.0) & ((ac < HALF) | (np.hypot(cand[:, 0], cand[:, 1]) < 850)); cz = land(cand[:, 0], cand[:, 1]) - .2
for (x, y), w, z in zip(cand[ok], cw[ok], cz[ok]):
    big = w > .62 and rng.random() < .55; rr = 11 if big else 5.2
    if free(x, y, rr) and not in_house(x, y): put(rng.choice(rain) if big else rng.choice(rnd_ + tall, p=[.43, .43, .14]), x, y, z, rng.uniform(.62, 1.0) if big else rng.uniform(.65, 1.15)); n += 1
FAR = -999.0; m = 0                  # beyond the picture: street and garden trees, thick in the old Cantonment, thinner far out
for _ in range(0 if WIDE else int(42000 * HALF / 34)):
    dd = math.sqrt(rng.uniform((900 if LAKESIDE else 60) ** 2, (5200 if LAKESIDE else 3600) ** 2)); aa = math.radians(HEAD + rng.uniform(-HALF, HALF)); x, y = CAM[0] + dd * math.sin(aa), CAM[1] + dd * math.cos(aa)
    if in_sat(x, y) or in_house(x, y): continue
    if not LAKESIDE:
        i_, j_ = int((y - RM0[1]) / RMS), int((x - RM0[0]) / RMS)
        if (0 < i_ < 1499 and 0 < j_ < 1499 and RM[i_ - 1:i_ + 2, j_ - 1:j_ + 2].any()) or (ROADLINE is not None and 1960 < y < 3025 and abs(x - np.interp(y, ROADLINE[:, 1], ROADLINE[:, 0])) < 19): continue
    big = rng.random() < .22
    if free(x, y, 11 if big else 6): put(rng.choice(rain) if big else rng.choice(rnd_ + tall, p=[.43, .43, .14]), x, y, FAR, rng.uniform(.6, .95) if big else rng.uniform(.65, 1.1)); m += 1
for k_, P_ in pts.items():              # ground height for the far trees, all at once
    A_ = np.array(P_)
    if len(A_): w_ = A_[:, 2] == FAR; A_[w_, 2] = land(A_[w_, 0], A_[w_, 1]) - .2; pts[k_] = A_
log("bank and city trees", n, "farther", m)
if PLACE != "ulsoor": exec(compile(open(os.path.join(HERE, PLACE + "_block.py")).read(), PLACE + "_block.py", "exec"))
# ---- last check in every place: nothing stands in the air (3 Jan 2027; user: "Check everything carefully and fix them"). Trees go down to what is under them, houses get walls down into the ground ----
if not WIDE:
    from mathutils.bvhtree import BVHTree as _BT; gz_ = lambda t, x, y, h=900.: (lambda q: None if q[0] is None else q[0].z)(t.ray_cast(Vector((float(x), float(y), float(h))), Vector((0, 0, -1))))
    def solid(pre):
        V_, F_ = [], []
        for o in bpy.data.objects:
            if o.type == "MESH" and o.name.startswith(pre): k = len(V_); V_ += [tuple(v.co) for v in o.data.vertices]; F_ += [[k + i for i in q.vertices] for q in o.data.polygons]
        return _BT.FromPolygons(V_, F_)
    ground_, stand_ = solid(("UL_land",)), solid(("UL_land", "UL_island_grass", "VS_soudha")); low = hs = 0
    for k_, A_ in list(pts.items()):
        if not k_.startswith("T_") or not len(A_): continue
        A_ = np.array(A_, float)
        for i_ in np.where(np.hypot(A_[:, 0] - CAM[0], A_[:, 1] - CAM[1]) < 1500)[0]:
            g_ = gz_(stand_, A_[i_, 0], A_[i_, 1], A_[i_, 2] + .6)
            if g_ is not None and A_[i_, 2] > g_ + .02: A_[i_, 2] = g_ - .2; low += 1
        pts[k_] = A_
    b_ = bpy.data.objects["UL_buildings"].data; c_ = np.empty(len(b_.vertices) * 3, np.float32); b_.vertices.foreach_get("co", c_); c_ = c_.reshape(-1, 3); q_ = np.empty(len(b_.loops), np.int32); b_.loops.foreach_get("vertex_index", q_); q_ = q_.reshape(-1, 4); d_ = np.empty(len(q_), np.float32); b_.attributes["bid"].data.foreach_get("value", d_)
    so_ = np.argsort(d_, kind="stable"); cut_ = np.r_[0, np.where(np.diff(d_[so_]) > 0)[0] + 1, len(so_)]
    for i_, j_ in zip(cut_[:-1], cut_[1:]):
        v_ = np.unique(q_[so_[i_:j_]]); z0_ = c_[v_, 2].min(); bt_ = v_[c_[v_, 2] < z0_ + .05]
        if np.hypot(c_[bt_[0], 0] - CAM[0], c_[bt_[0], 1] - CAM[1]) > 1500: continue
        g_ = [x for x in (gz_(ground_, *c_[j, :2]) for j in bt_) if x is not None]
        if g_ and z0_ > min(g_) - .3: c_[bt_, 2] = min(g_) - 1.; hs += 1
    b_.vertices.foreach_set("co", c_.ravel()); b_.update(); log("standing on the ground: trees set down", low, "houses with longer walls", hs)
def scatter(name, P, kind):
    me = bpy.data.meshes.new(name); P = np.array(P); me.vertices.add(len(P)); me.vertices.foreach_set("co", P[:, :3].astype(np.float32).ravel())
    for k, c in (("s", 3), ("r", 4)): a = me.attributes.new(k, "FLOAT", "POINT"); a.data.foreach_set("value", P[:, c].astype(np.float32))
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); ng = bpy.data.node_groups.new(name, "GeometryNodeTree"); ng.interface.new_socket("G", in_out="INPUT", socket_type="NodeSocketGeometry"); ng.interface.new_socket("G", in_out="OUTPUT", socket_type="NodeSocketGeometry"); N = ng.nodes.new; L = ng.links.new
    gi, go, ip, oi = N("NodeGroupInput"), N("NodeGroupOutput"), N("GeometryNodeInstanceOnPoints"), N("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = KIND[kind]; oi.inputs["As Instance"].default_value = True
    sa, ra, cx = N("GeometryNodeInputNamedAttribute"), N("GeometryNodeInputNamedAttribute"), N("ShaderNodeCombineXYZ"); sa.inputs["Name"].default_value = "s"; ra.inputs["Name"].default_value = "r"; L(ra.outputs["Attribute"], cx.inputs[2]); L(gi.outputs[0], ip.inputs["Points"]); L(oi.outputs["Geometry"], ip.inputs["Instance"]); L(sa.outputs["Attribute"], ip.inputs["Scale"]); L(cx.outputs[0], ip.inputs["Rotation"]); L(ip.outputs[0], go.inputs[0]); ob.modifiers.new("i", "NODES").node_group = ng
for k, P in pts.items():
    if len(P): scatter("UL_" + k, P, k)
sc["ul_lvl"] = LVL; bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); log("saved", OUT, {k: len(v) for k, v in pts.items()})
