"""Veerappan CH01 rich day: forest past the model's edge for the high shots S02 / S03 (2026-12-19, Mac).

S02 (all frames) and S03 (frames 1-25) look far enough out that the model's edge and the grey base show in the
top-left corner (up to 0.17 units = 840 m past the edge at base level). This adds a ring of forest around the model:
  - ground: a grid mesh from the model's edge out to WIDTH units, heights carried on from the real edge heights and
    fading (over ~1.75 km) into gentle noise hills; same ACV_clay material with an empty mask = forest floor
  - trees: the same six rich crowns and scatter node group, a little sparser and bigger (far away, 1-2 px each)
The model itself is not touched. Saves to a new file, never over the input:

  blender -b veer_rich_day_v1.blend --python build_rich_apron.py -- <out_wide.blend> [WIDTH=1.0]
"""
import bpy, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
argv = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(argv[0]); WIDTH = float(argv[1]) if len(argv) > 1 else 1.0
assert os.path.abspath(bpy.data.filepath) != OUT and "clay_forest" not in os.path.basename(OUT), "write a new file"

S = 1 / 5000.0; ZE = 1.6
rng = np.random.default_rng(23)
d = np.load(os.path.join(DATA, "grid.npz")); g = json.load(open(os.path.join(DATA, "vectors.json")))["grid"]
H0 = d["height"]; HMIN = float(H0.min()); W, Hh = g["w"], g["h"]
X, Y = W / 2 * S, Hh / 2 * S                       # model half sizes (2.613 x 1.99)


def height_at(x, y):  # same as build_rich_day.py (clamped to the model, so outside = the nearest edge height)
    gx = (x / S + W / 2) / g["step"]; gy = (y / S + Hh / 2) / g["step"]
    gx = np.clip(gx, 0, H0.shape[1] - 1.001); gy = np.clip(gy, 0, H0.shape[0] - 1.001)
    x0 = np.floor(gx).astype(int); y0 = np.floor(gy).astype(int); fx = gx - x0; fy = gy - y0
    h = (H0[y0, x0] * (1 - fx) * (1 - fy) + H0[y0, x0 + 1] * fx * (1 - fy)
         + H0[y0 + 1, x0] * (1 - fx) * fy + H0[y0 + 1, x0 + 1] * fx * fy)
    return (h - HMIN) * ZE * S


def value_noise(x, y, cell, seed):
    r = np.random.default_rng(seed); n = int((2 * (X + WIDTH)) / cell) + 4; m = int((2 * (Y + WIDTH)) / cell) + 4
    grid = r.random((m, n))
    gx = (x + X + WIDTH) / cell + 1; gy = (y + Y + WIDTH) / cell + 1
    x0 = np.floor(gx).astype(int); y0 = np.floor(gy).astype(int); fx = gx - x0; fy = gy - y0
    fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy)
    return (grid[y0, x0] * (1 - fx) * (1 - fy) + grid[y0, x0 + 1] * fx * (1 - fy)
            + grid[y0 + 1, x0] * (1 - fx) * fy + grid[y0 + 1, x0 + 1] * fx * fy)


# mean height along the model's edge, the level the outer hills settle around
ex = np.concatenate([np.linspace(-X, X, 400), np.linspace(-X, X, 400), np.full(300, -X), np.full(300, X)])
ey = np.concatenate([np.full(400, -Y), np.full(400, Y), np.linspace(-Y, Y, 300), np.linspace(-Y, Y, 300)])
EDGE_MEAN = float(height_at(ex * 0.999, ey * 0.999).mean())


def apron_height(x, y):
    dist = np.maximum(np.abs(x) - X, np.abs(y) - Y).clip(0)
    t = np.clip(dist / 0.35, 0, 1); t = t * t * (3 - 2 * t)
    hills = EDGE_MEAN + 0.11 * (value_noise(x, y, 0.55, 5) - 0.5) + 0.045 * (value_noise(x, y, 0.16, 6) - 0.5)
    return np.maximum(height_at(x, y) * (1 - t) + hills * t, 0.004)


# =============== ground ring ===============
STEP = 0.008; IN = 0.012                                    # cells start 0.012 inside the edge (overlap, set just below)
xs = np.arange(-X - WIDTH, X + WIDTH + STEP / 2, STEP); ys = np.arange(-Y - WIDTH, Y + WIDTH + STEP / 2, STEP)
VX, VY = np.meshgrid(xs, ys); nx, ny = len(xs), len(ys)
VZ = apron_height(VX, VY)
inside = (np.abs(VX) < X) & (np.abs(VY) < Y)
VZ = np.where(inside, VZ - 0.003, VZ)                       # under the real terrain where they overlap
ci, cj = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1))
cx = VX[:-1, :-1] + STEP / 2; cy = VY[:-1, :-1] + STEP / 2
keep = ~((np.abs(cx) < X - IN) & (np.abs(cy) < Y - IN))
ci, cj = ci[keep], cj[keep]
v00 = cj * nx + ci; quads = np.stack([v00, v00 + 1, v00 + nx + 1, v00 + nx], -1).astype(np.int32)
me = bpy.data.meshes.new("apron_ground")
me.vertices.add(nx * ny); me.vertices.foreach_set("co", np.stack([VX, VY, VZ], -1).astype(np.float32).ravel())
me.loops.add(len(quads) * 4); me.loops.foreach_set("vertex_index", quads.ravel())
me.polygons.add(len(quads)); me.polygons.foreach_set("loop_start", np.arange(0, len(quads) * 4, 4, dtype=np.int32))
me.update(calc_edges=True); me.validate()
ma = me.color_attributes.new("mask", "FLOAT_COLOR", "POINT")
ma.data.foreach_set("color", np.tile(np.array([0, 0, 0, 1], np.float32), len(me.vertices)))
me.materials.append(bpy.data.materials["ACV_clay"])
for p in me.polygons: p.use_smooth = True
ground = bpy.data.objects.new("ACV_apron", me)
bpy.data.objects["ACV_terrain"].users_collection[0].objects.link(ground)
print("apron ground", len(me.vertices), "verts", len(quads), "faces; edge mean height", round(EDGE_MEAN, 4), flush=True)

# =============== trees on the ring ===============
area = (2 * (X + WIDTH)) * (2 * (Y + WIDTH)) - 4 * X * Y
n_try = int(area * 150_000)
tx = rng.uniform(-X - WIDTH, X + WIDTH, n_try); ty = rng.uniform(-Y - WIDTH, Y + WIDTH, n_try)
out = (np.abs(tx) > X) | (np.abs(ty) > Y)
clump = value_noise(tx, ty, 0.05, 9)
out &= rng.random(n_try) < (0.72 + 0.28 * clump)
tx, ty = tx[out], ty[out]; n = len(tx)
kind = rng.choice(6, n, p=[0.22, 0.22, 0.14, 0.10, 0.20, 0.12])
rad_m = np.select([kind == 0, kind == 1, kind == 2, kind == 3, kind == 4, kind == 5],
                  [rng.uniform(7, 13, n), rng.uniform(6, 11, n), rng.uniform(8, 14, n), rng.uniform(5, 9, n),
                   rng.uniform(9, 16, n), rng.uniform(4, 7, n)]) * 1.2
tz = apron_height(tx, ty)
pm = bpy.data.meshes.new("tree_pts_apron"); pm.vertices.add(n)
pm.vertices.foreach_set("co", np.stack([tx, ty, tz], -1).astype(np.float32).ravel())
for an, at, val in (("kind", "INT", kind.astype(np.int32)), ("scale", "FLOAT", (rad_m * S).astype(np.float32)),
                    ("rot", "FLOAT", rng.uniform(0, 6.283, n).astype(np.float32))):
    pm.attributes.new(an, at, "POINT").data.foreach_set("value", val)
trees = bpy.data.objects["ACV_trees"]
at_ = bpy.data.objects.new("ACV_trees_apron", pm); trees.users_collection[0].objects.link(at_)
mod = at_.modifiers.new("scatter", "NODES"); mod.node_group = trees.modifiers["scatter"].node_group
print("apron trees", n, flush=True)

bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT, flush=True)
