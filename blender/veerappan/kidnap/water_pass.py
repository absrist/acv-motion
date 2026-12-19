"""Veerappan CH10: a light data pass that pins moving water to the river (S14 K08, 2026-12-19).

User, 2026-12-19 17:35: "a little bit of water reflection (Like waves, maybe use overlays instead of blender. Track the
overlay with the shot/river make it look like the water is moving, or if its too much work, we drop it)".

  blender -b plates_v2/<P>.blend -t 4 --python water_pass.py -- <out_dir> <frames|all> [pct 50] [samples 4]

Renders the plate's own camera path with every surface swapped for one emission material (no light, no trees), as
16-bit PNG w_####.png in Raw colour:
  R = water (the ground shader's own water mix: terrain "mask" red channel, 0.35-0.65 -> 0-1)
  G, B = world X, Y of what the pixel sees, scaled into the shot's ground bounds (bounds.json)
so post (motion/_kit/acv_water.py) knows, for every pixel, whether it is river and where on the ground it is: ripples
drawn there stay on the river while the camera flies. Roads, bridges, houses and hills still hide the water as in the
plate; trees and palms are left out (at 3-4 m a pixel their crowns overhang the bank by a pixel, and the banks stay
calm in post anyway). Also writes bounds.json (bounds, water level, downstream direction from the terrain's own slope
along the river) and terrain_water.npz (the river mask on a ground grid, for the flow field).
"""
import bpy, json, math, os, sys, time
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(argv[0]); os.makedirs(OUT, exist_ok=True)
FR = argv[1] if len(argv) > 1 else "all"
PCT = int(argv[2]) if len(argv) > 2 else 50
SAMPLES = int(argv[3]) if len(argv) > 3 else 4
scn = bpy.context.scene; NF = scn.frame_end; cam = scn.camera
S = 1 / 5000.0                                               # plate units per metre (plates.py: 1 unit = 5 km)
t0 = time.time()


def log(*a):
    print("[water]", *a, flush=True)


# ---- the terrain's river: water level, downstream direction, a ground-grid mask ----
ter = bpy.data.objects["ACV_terrain"]; me = ter.data; nv = len(me.vertices)
co = np.empty(nv * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3).astype(np.float64)
Mw = np.array(ter.matrix_world, np.float64); co = co @ Mw[:3, :3].T + Mw[:3, 3]
col = np.empty(nv * 4, np.float32); me.color_attributes["mask"].data.foreach_get("color", col)
wr = col.reshape(-1, 4)[:, 0]


def frustum_hits(z):
    """where the shot's corner and centre rays meet the plane z, every 8th frame"""
    W, H = scn.render.resolution_x, scn.render.resolution_y
    pts = []
    for f in list(range(1, NF + 1, 8)) + [NF]:
        scn.frame_set(f)
        M = np.array(cam.matrix_world, np.float64); cd = cam.data; k = cd.lens / cd.sensor_width
        for px, py in ((0, 0), (W, 0), (0, H), (W, H), (W / 2, H / 2), (W / 2, 0), (W / 2, H)):
            tx = (px / W - 0.5 + cd.shift_x) / k
            ty = ((H - py) / H - 0.5 + cd.shift_y * W / H) / (k * W / H)
            d = M[:3, :3] @ np.array([tx, ty, -1.0]); o = M[:3, 3]
            if d[2] < -1e-6:
                pts.append(o + (z - o[2]) / d[2] * d)
    return np.array(pts)


hz = frustum_hits(float(np.median(co[:, 2])))
x0, y0 = hz[:, :2].min(0); x1, y1 = hz[:, :2].max(0)
near = (co[:, 0] > x0) & (co[:, 0] < x1) & (co[:, 1] > y0) & (co[:, 1] < y1)
wat = near & (wr > 0.6)
zw = float(np.median(co[wat, 2])) if wat.sum() > 20 else float(np.median(co[near, 2]))
hz = frustum_hits(zw)
x0, y0 = hz[:, :2].min(0); x1, y1 = hz[:, :2].max(0); px_ = 0.15 * (x1 - x0); py_ = 0.15 * (y1 - y0)
x0, x1, y0, y1 = x0 - px_, x1 + px_, y0 - py_, y1 + py_
inb = (co[:, 0] > x0) & (co[:, 0] < x1) & (co[:, 1] > y0) & (co[:, 1] < y1)
wat = inb & (wr > 0.6)
down = [0.0, 0.0]; slope = 0.0
if wat.sum() > 50:
    P = co[wat]; c2 = P[:, :2] - P[:, :2].mean(0)
    ev, evec = np.linalg.eigh(c2.T @ c2); ax = evec[:, -1]          # the river's long axis here
    s = c2 @ ax; slope = float(np.polyfit(s, P[:, 2], 1)[0])        # height change per unit along the axis
    ax = -ax if slope > 0 else ax                                   # water runs downhill
    down = [float(ax[0]), float(ax[1])]
# the mask on a ground grid (cell = twice the terrain's vertex spacing round the river), for the flow field
sp = np.sort(np.unique(np.round(co[inb, 0], 7)))
dx = float(np.median(np.diff(sp))) if len(sp) > 3 else (x1 - x0) / 400
cell = max(dx, (x1 - x0) / 1500)
gx = int(math.ceil((x1 - x0) / cell)); gy = int(math.ceil((y1 - y0) / cell))
ix = np.clip(((co[inb, 0] - x0) / cell).astype(int), 0, gx - 1); iy = np.clip(((co[inb, 1] - y0) / cell).astype(int), 0, gy - 1)
acc = np.zeros((gy, gx)); cnt = np.zeros((gy, gx))
np.add.at(acc, (iy, ix), np.clip((wr[inb] - 0.35) / 0.30, 0, 1)); np.add.at(cnt, (iy, ix), 1)
grid = np.where(cnt > 0, acc / np.maximum(cnt, 1), np.nan).astype(np.float32)
np.savez_compressed(os.path.join(OUT, "terrain_water.npz"), w=grid, x0=x0, y0=y0, cell=cell)
B = dict(x0=x0, x1=x1, y0=y0, y1=y1, zw=zw, S=S, downstream=down, slope_m_per_km=slope * 1000.0, water_verts=int(wat.sum()),
         grid=[gx, gy], cell_m=cell / S, pct=PCT, res=[scn.render.resolution_x * PCT // 100, scn.render.resolution_y * PCT // 100])
json.dump(B, open(os.path.join(OUT, "bounds.json"), "w"), indent=1)
log("bounds (m) x %.0f..%.0f y %.0f..%.0f, water level %.0f m, downstream %s, slope %.2f m/km, grid %dx%d at %.0f m" % (
    x0 / S, x1 / S, y0 / S, y1 / S, zw / S, np.round(down, 3), slope * 1000.0, gx, gy, cell / S))

# ---- one emission material for everything: (water, X, Y) ----
m = bpy.data.materials.new("ACV_water_pass"); m.use_nodes = True
N = m.node_tree.nodes; L = m.node_tree.links
for n_ in list(N):
    N.remove(n_)
at = N.new("ShaderNodeAttribute"); at.attribute_type = "GEOMETRY"; at.attribute_name = "mask"
sc = N.new("ShaderNodeSeparateColor"); L.new(at.outputs["Color"], sc.inputs["Color"])
mr = N.new("ShaderNodeMapRange"); mr.clamp = True
mr.inputs["From Min"].default_value = 0.35; mr.inputs["From Max"].default_value = 0.65
L.new(sc.outputs["Red"], mr.inputs["Value"])
geo = N.new("ShaderNodeNewGeometry"); xyz = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], xyz.inputs[0])


def norm(sock, lo, hi):
    n_ = N.new("ShaderNodeMapRange"); n_.clamp = True
    n_.inputs["From Min"].default_value = lo; n_.inputs["From Max"].default_value = hi
    L.new(sock, n_.inputs["Value"]); return n_.outputs["Result"]


cc = N.new("ShaderNodeCombineColor")
L.new(mr.outputs["Result"], cc.inputs["Red"]); L.new(norm(xyz.outputs["X"], x0, x1), cc.inputs["Green"])
L.new(norm(xyz.outputs["Y"], y0, y1), cc.inputs["Blue"])
em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.0; L.new(cc.outputs["Color"], em.inputs["Color"])
mo = N.new("ShaderNodeOutputMaterial"); L.new(em.outputs[0], mo.inputs["Surface"])
scn.view_layers[0].material_override = m

hidden = []
for ob in scn.objects:
    nm = ob.name
    if ob.type == "LIGHT" or nm in ("ACV_trees", "ACV_palms") or (not nm.startswith("ACV") and ob.type in ("MESH", "CURVE", "CURVES", "POINTCLOUD")):
        ob.hide_render = True; hidden.append(nm)
log("hidden:", hidden)
wd = bpy.data.worlds.new("ACV_black"); wd.use_nodes = True
bg = wd.node_tree.nodes.get("Background")
if bg:
    bg.inputs["Color"].default_value = (0, 0, 0, 1); bg.inputs["Strength"].default_value = 0.0
scn.world = wd

c = scn.cycles; c.device = "CPU"; c.samples = SAMPLES; c.use_adaptive_sampling = False; c.use_denoising = False
c.max_bounces = 0; c.diffuse_bounces = 0; c.glossy_bounces = 0; c.transmission_bounces = 0; c.transparent_max_bounces = 0
c.volume_bounces = 0; c.caustics_reflective = False; c.caustics_refractive = False
cam.data.dof.use_dof = False
scn.render.use_motion_blur = False; scn.render.film_transparent = False
scn.render.use_compositing = False; scn.render.use_sequencer = False
scn.render.use_persistent_data = True
scn.render.resolution_percentage = PCT
scn.view_settings.view_transform = "Raw"; scn.view_settings.look = "None"
scn.view_settings.exposure = 0.0; scn.view_settings.gamma = 1.0
scn.view_settings.use_curve_mapping = False   # the plates carry a colour-management curve (0 -> 0.01, 1 -> 0.95)
if hasattr(scn.render, "dither_intensity"):
    scn.render.dither_intensity = 0.0
ims = scn.render.image_settings; ims.file_format = "PNG"; ims.color_depth = "16"; ims.color_mode = "RGB"
if hasattr(ims, "color_management"):      # the plate's output overrides colour with AgX (0 -> 0.01, 1 -> 0.95 found 2026-12-19)
    ims.color_management = "FOLLOW_SCENE"
log("colour:", scn.view_settings.view_transform, scn.view_settings.look, getattr(ims, "color_management", "-"))

frames = list(range(1, NF + 1)) if FR == "all" else [int(x) for x in FR.split(",")]
for f in frames:
    fp = os.path.join(OUT, "w_%04d.png" % f)
    if os.path.exists(fp) and os.path.getsize(fp) > 0:
        continue
    t1 = time.time()
    scn.frame_set(f); scn.render.filepath = fp
    bpy.ops.render.render(write_still=True)
    log("FRAME", f, "%.1f s" % (time.time() - t1))
log("WATER DONE %.0f s" % (time.time() - t0))
