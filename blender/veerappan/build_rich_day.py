"""Veerappan CH01: "rich day" version of the clay forest model (2026-12-19, Mac; user: build the richer day scene,
target = ChatGPT's "1. THE BRIGAND'S RISE" frame). Same terrain, data, object names and camera moves as the clay
model, so shots.py renders it unchanged:

  blender -b <clay.blend> --python build_rich_day.py -- <out_rich.blend>
  blender -b <out_rich.blend> --python shots.py -- CH01_S04_gorge_golden <out_dir> 48 100 200

What changes (ChatGPT checklist from the PC's brief):
  canopy   ~4x more, smaller trees (5-18 m crowns), 6 lumpy crown shapes, 6 greens + per-tree and per-patch colour
           noise, closed cover over the forest mask; a few trees in the fields and along the bunds
  floor    dark green-brown under the canopy (palette #102D27 in shade), no beige clay
  fields   muted olive / ochre / dry-grass plots with bunds (only where OSM/satellite has fields)
  water    deep blue-teal (palette #102F48), glossy with a soft sky reflection and fine ripples
  roads    thin pale dirt
  light    shots.py's golden sun + a real sky (Poly Haven CC0 HDRI from the Library) for fill and reflections
  grade    AgX + colour curves: teal-green shadows, warm highlights
Never overwrites veer_clay_forest_v1.blend.
"""
import bpy, bmesh, json, math, os, sys, random
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
argv = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(argv[0])
N_TRY = int(argv[1]) if len(argv) > 1 else 6_000_000
assert not OUT.endswith("veer_clay_forest_v1.blend"), "never overwrite the clay model"
HDRI_CANDIDATES = [
    os.path.expanduser("~/ACViO/Assets/_Channel Assets/Library/06 3D/HDRI skies (Poly Haven, CC0)/kloofendal_48d_partly_cloudy_puresky_4k.hdr"),
    os.path.expanduser("~/Documents/ACV-CLAUDE-Tools/blender-assets/polyhaven/kloofendal_48d_partly_cloudy_puresky_2k.hdr"),
    r"S:\ACViO\Assets\_Channel Assets\Library\06 3D\HDRI skies (Poly Haven, CC0)\kloofendal_48d_partly_cloudy_puresky_4k.hdr",
]

S = 1 / 5000.0; ZE = 1.6
random.seed(11); rng = np.random.default_rng(11)
d = np.load(os.path.join(DATA, "grid.npz")); vec = json.load(open(os.path.join(DATA, "vectors.json"))); g = vec["grid"]
H0 = d["height"]; HMIN = float(H0.min()); W, Hh = g["w"], g["h"]
scn = bpy.context.scene


def height_at(x, y):
    gx = (x / S + W / 2) / g["step"]; gy = (y / S + Hh / 2) / g["step"]
    gx = np.clip(gx, 0, H0.shape[1] - 1.001); gy = np.clip(gy, 0, H0.shape[0] - 1.001)
    x0 = np.floor(gx).astype(int); y0 = np.floor(gy).astype(int); fx = gx - x0; fy = gy - y0
    h = (H0[y0, x0] * (1 - fx) * (1 - fy) + H0[y0, x0 + 1] * fx * (1 - fy)
         + H0[y0 + 1, x0] * (1 - fx) * fy + H0[y0 + 1, x0 + 1] * fx * fy)
    return (h - HMIN) * ZE * S


def mask_at(m, x, y):
    gx = np.clip(((x / S + W / 2) / g["step"]).astype(int), 0, m.shape[1] - 1)
    gy = np.clip(((y / S + Hh / 2) / g["step"]).astype(int), 0, m.shape[0] - 1)
    return m[gy, gx]


def lin(hexs):  # sRGB hex -> linear rgb
    c = [int(hexs[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)


def ramp_set(ramp, stops, interp="LINEAR"):
    cr = ramp.color_ramp; cr.interpolation = interp
    while len(cr.elements) > 1: cr.elements.remove(cr.elements[-1])
    cr.elements[0].position = stops[0][0]; cr.elements[0].color = (*stops[0][1], 1)
    for p, c in stops[1:]:
        e = cr.elements.new(p); e.color = (*c, 1)


def mixc(N, a=None, b=None, mode="MIX"):
    m = N.new("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = mode
    if a is not None: m.inputs[6].default_value = (*a, 1)
    if b is not None: m.inputs[7].default_value = (*b, 1)
    return m


# =============== terrain material (keeps the name ACV_clay; a node "ACV_plots" makes shots.py skip its clay field pass) ===============
m = bpy.data.materials["ACV_clay"]; nt = m.node_tree; N = nt.nodes; L = nt.links
for n in list(N): N.remove(n)
out = N.new("ShaderNodeOutputMaterial"); B = N.new("ShaderNodeBsdfPrincipled")
L.new(B.outputs[0], out.inputs["Surface"])
N.new("ShaderNodeValue").name = "ACV_plots"          # marker only
tc = N.new("ShaderNodeTexCoord")
att = N.new("ShaderNodeAttribute"); att.attribute_name = "mask"
sep = N.new("ShaderNodeSeparateColor"); L.new(att.outputs["Color"], sep.inputs["Color"])
wat, fld = sep.outputs[0], sep.outputs[1]
# forest floor: dark green-brown, mottled at two scales
fn1 = N.new("ShaderNodeTexNoise"); fn1.inputs["Scale"].default_value = 260; fn1.inputs["Detail"].default_value = 6
L.new(tc.outputs["Object"], fn1.inputs["Vector"])
floor = N.new("ShaderNodeValToRGB")
ramp_set(floor, [(0.30, lin("#091a11")), (0.50, lin("#102619")), (0.62, lin("#182d17")), (0.75, lin("#222b16"))])
L.new(fn1.outputs["Fac"], floor.inputs["Fac"])
# fields: plots (Voronoi cells) in muted crop / dry grass / tilled earth, furrows and bunds
vor = N.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 70; vor.inputs["Randomness"].default_value = 0.85
L.new(tc.outputs["Object"], vor.inputs["Vector"])
vs = N.new("ShaderNodeSeparateColor"); L.new(vor.outputs["Color"], vs.inputs["Color"])
plots = N.new("ShaderNodeValToRGB")
ramp_set(plots, [(0.00, lin("#46592a")),   # green crop
                 (0.18, lin("#56602e")),   # ragi / young millet
                 (0.36, lin("#6a6438")),   # dry grass
                 (0.52, lin("#584a32")),   # tilled red-brown earth (Chamarajanagar red soil)
                 (0.68, lin("#4d5f2b")),   # maize
                 (0.84, lin("#6e6644"))],  # fallow
         "CONSTANT")
L.new(vs.outputs[0], plots.inputs["Fac"])
edge = N.new("ShaderNodeTexVoronoi"); edge.feature = "DISTANCE_TO_EDGE"; edge.inputs["Scale"].default_value = 70
edge.inputs["Randomness"].default_value = 0.85; L.new(tc.outputs["Object"], edge.inputs["Vector"])
bmr = N.new("ShaderNodeMapRange"); bmr.inputs["From Max"].default_value = 0.03
bmr.inputs["To Min"].default_value = 1.0; bmr.inputs["To Max"].default_value = 0.0
L.new(edge.outputs["Distance"], bmr.inputs["Value"])
bund = mixc(N, b=lin("#26301a")); L.new(plots.outputs["Color"], bund.inputs[6]); L.new(bmr.outputs["Result"], bund.inputs[0])
pv = N.new("ShaderNodeTexNoise"); pv.inputs["Scale"].default_value = 40; L.new(tc.outputs["Object"], pv.inputs["Vector"])
pvm = mixc(N, b=(0.78, 0.80, 0.72), mode="MULTIPLY"); L.new(bund.outputs[2], pvm.inputs[6]); L.new(pv.outputs["Fac"], pvm.inputs[0])
fsoft = N.new("ShaderNodeMapRange"); fsoft.inputs["From Min"].default_value = 0.25; fsoft.inputs["From Max"].default_value = 0.75
L.new(fld, fsoft.inputs["Value"])
land = mixc(N); L.new(floor.outputs["Color"], land.inputs[6]); L.new(pvm.outputs[2], land.inputs[7]); L.new(fsoft.outputs["Result"], land.inputs[0])
# steep slopes: dark weathered granite showing through
geo = N.new("ShaderNodeNewGeometry"); sxyz = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], sxyz.inputs[0])
slope = N.new("ShaderNodeMapRange"); slope.inputs["From Min"].default_value = 0.72; slope.inputs["From Max"].default_value = 0.86
slope.inputs["To Min"].default_value = 0.55; slope.inputs["To Max"].default_value = 0.0
L.new(sxyz.outputs["Z"], slope.inputs["Value"])
rock = mixc(N, b=lin("#3a3630")); L.new(land.outputs[2], rock.inputs[6]); L.new(slope.outputs["Result"], rock.inputs[0])
# water: deep blue-teal, darker in the middle of the channel
wsoft = N.new("ShaderNodeMapRange"); wsoft.inputs["From Min"].default_value = 0.35; wsoft.inputs["From Max"].default_value = 0.65
L.new(wat, wsoft.inputs["Value"])
wdeep = N.new("ShaderNodeMapRange"); wdeep.inputs["From Min"].default_value = 0.6; wdeep.inputs["From Max"].default_value = 1.0
L.new(wat, wdeep.inputs["Value"])
wcol = mixc(N, a=lin("#24504f"), b=lin("#0f2f3a")); L.new(wdeep.outputs["Result"], wcol.inputs[0])
col = mixc(N); L.new(rock.outputs[2], col.inputs[6]); L.new(wcol.outputs[2], col.inputs[7]); L.new(wsoft.outputs["Result"], col.inputs[0])
L.new(col.outputs[2], B.inputs["Base Color"])
rough = N.new("ShaderNodeMapRange"); rough.inputs["To Min"].default_value = 0.9; rough.inputs["To Max"].default_value = 0.06
L.new(wsoft.outputs["Result"], rough.inputs["Value"]); L.new(rough.outputs["Result"], B.inputs["Roughness"])
spec = N.new("ShaderNodeMapRange"); spec.inputs["To Min"].default_value = 0.35; spec.inputs["To Max"].default_value = 0.22
L.new(wsoft.outputs["Result"], spec.inputs["Value"]); L.new(spec.outputs["Result"], B.inputs["Specular IOR Level"])
# bumps: ground grain on land, fine wind ripples on water
gn = N.new("ShaderNodeTexNoise"); gn.inputs["Scale"].default_value = 700; gn.inputs["Detail"].default_value = 6
L.new(tc.outputs["Object"], gn.inputs["Vector"])
rip = N.new("ShaderNodeTexWave"); rip.inputs["Scale"].default_value = 900; rip.inputs["Distortion"].default_value = 6
rip.inputs["Detail"].default_value = 3; L.new(tc.outputs["Object"], rip.inputs["Vector"])
hmix = N.new("ShaderNodeMix"); hmix.data_type = "FLOAT"
L.new(wsoft.outputs["Result"], hmix.inputs[0]); L.new(gn.outputs["Fac"], hmix.inputs[2]); L.new(rip.outputs["Fac"], hmix.inputs[3])
bstr = N.new("ShaderNodeMapRange"); bstr.inputs["To Min"].default_value = 0.25; bstr.inputs["To Max"].default_value = 0.04
L.new(wsoft.outputs["Result"], bstr.inputs["Value"])
bump = N.new("ShaderNodeBump"); bump.inputs["Distance"].default_value = 0.0006
L.new(hmix.outputs[0], bump.inputs["Height"]); L.new(bstr.outputs["Result"], bump.inputs["Strength"])
L.new(bump.outputs["Normal"], B.inputs["Normal"])

# =============== trees ===============
def crown(parts, name, squash=0.9, sub=2, jitter=0.12):
    bm = bmesh.new()
    for cx, cy, cz, r in parts:
        tmp = bmesh.new(); bmesh.ops.create_icosphere(tmp, subdivisions=sub, radius=r)
        for v in tmp.verts:
            k = random.uniform(1 - jitter, 1 + jitter)
            v.co = Vector((cx + v.co.x * k, cy + v.co.y * k, cz + v.co.z * squash * k))
        me_t = bpy.data.meshes.new("tmp"); tmp.to_mesh(me_t); tmp.free(); bm.from_mesh(me_t); bpy.data.meshes.remove(me_t)
    zmin = min(v.co.z for v in bm.verts)
    for v in bm.verts: v.co.z -= zmin + 0.10
    me_ = bpy.data.meshes.new(name); bm.to_mesh(me_); bm.free()
    for p in me_.polygons: p.use_smooth = True
    return me_


def lumps(n, spread, r0, r1, z0, z1):
    return [(random.uniform(-spread, spread), random.uniform(-spread, spread), random.uniform(z0, z1), random.uniform(r0, r1))
            for _ in range(n)]


m_tree = bpy.data.materials.new("ACV_tree_rich"); m_tree.use_nodes = True
tn = m_tree.node_tree; TN = tn.nodes; TL = tn.links; TB = TN["Principled BSDF"]
oi = TN.new("ShaderNodeObjectInfo")
tone = TN.new("ShaderNodeValToRGB")
ramp_set(tone, [(0.00, lin("#10361c")), (0.22, lin("#18491f")), (0.44, lin("#235c22")),
                (0.64, lin("#336f28")), (0.82, lin("#4a7e2b")), (0.94, lin("#5a7a2e")), (1.00, lin("#64712f"))])
TL.new(oi.outputs["Random"], tone.inputs["Fac"])
# patches of forest that are a little greener / drier / darker (by where the tree stands)
pn = TN.new("ShaderNodeTexNoise"); pn.inputs["Scale"].default_value = 3.0; pn.inputs["Detail"].default_value = 3
TL.new(oi.outputs["Location"], pn.inputs["Vector"])
pr = TN.new("ShaderNodeMapRange"); pr.inputs["From Min"].default_value = 0.35; pr.inputs["From Max"].default_value = 0.65
pr.inputs["To Min"].default_value = 0.62; pr.inputs["To Max"].default_value = 1.18
TL.new(pn.outputs["Fac"], pr.inputs["Value"])
pm_ = TN.new("ShaderNodeMath"); pm_.operation = "MULTIPLY"
hsv = TN.new("ShaderNodeHueSaturation"); TL.new(tone.outputs["Color"], hsv.inputs["Color"])
TL.new(pr.outputs["Result"], hsv.inputs["Value"]); hsv.inputs["Saturation"].default_value = 1.3
hue = TN.new("ShaderNodeMapRange"); hue.inputs["To Min"].default_value = 0.485; hue.inputs["To Max"].default_value = 0.515
TL.new(pn.outputs["Fac"], hue.inputs["Value"]); TL.new(hue.outputs["Result"], hsv.inputs["Hue"])
# leaf clumps: darker gaps inside each crown (cavity-like), Voronoi in the crown's own space
tco = TN.new("ShaderNodeTexCoord")
lv = TN.new("ShaderNodeTexVoronoi"); lv.inputs["Scale"].default_value = 3.2; TL.new(tco.outputs["Object"], lv.inputs["Vector"])
lvm = TN.new("ShaderNodeMapRange"); lvm.inputs["From Max"].default_value = 0.6
lvm.inputs["To Min"].default_value = 1.0; lvm.inputs["To Max"].default_value = 0.68
TL.new(lv.outputs["Distance"], lvm.inputs["Value"])
cav = TN.new("ShaderNodeMix"); cav.data_type = "RGBA"; cav.blend_type = "MULTIPLY"; cav.inputs[0].default_value = 1.0
TL.new(hsv.outputs["Color"], cav.inputs[6])
cc = TN.new("ShaderNodeCombineColor"); TL.new(lvm.outputs["Result"], cc.inputs[0]); TL.new(lvm.outputs["Result"], cc.inputs[1]); TL.new(lvm.outputs["Result"], cc.inputs[2])
TL.new(cc.outputs[0], cav.inputs[7]); TL.new(cav.outputs[2], TB.inputs["Base Color"])
lb = TN.new("ShaderNodeBump"); lb.inputs["Strength"].default_value = 0.6; lb.inputs["Distance"].default_value = 0.002
TL.new(lv.outputs["Distance"], lb.inputs["Height"]); TL.new(lb.outputs["Normal"], TB.inputs["Normal"])
TB.inputs["Roughness"].default_value = 0.8; TB.inputs["Specular IOR Level"].default_value = 0.25
TB.inputs["Subsurface Weight"].default_value = 0.0
# a touch of translucent sheen on the sun side (leaves lit from behind read brighter)
TB.inputs["Sheen Weight"].default_value = 0.25; TB.inputs["Sheen Tint"].default_value = (*lin("#9fb050"), 1)

tcol = bpy.data.collections.new("ACV_tree_protos_rich"); scn.collection.children.link(tcol)
protos = {  # names sort alphabetically = instance index
    "r0_broad": crown([(0, 0, 0.55, 0.6)] + lumps(6, 0.5, 0.3, 0.45, 0.35, 0.75), "r0"),
    "r1_round": crown([(0, 0, 0.6, 0.7)] + lumps(5, 0.35, 0.28, 0.4, 0.5, 0.9), "r1"),
    "r2_flat": crown([(0, 0, 0.45, 0.62)] + lumps(7, 0.6, 0.28, 0.42, 0.3, 0.55), "r2", squash=0.6),
    "r3_tall": crown([(0, 0, 0.9, 0.5), (0, 0, 1.35, 0.35)] + lumps(4, 0.3, 0.22, 0.32, 0.7, 1.4), "r3", squash=1.2),
    "r4_clump": crown(lumps(9, 0.75, 0.3, 0.48, 0.3, 0.7), "r4"),
    "r5_shrub": crown([(0, 0, 0.3, 0.65)] + lumps(4, 0.5, 0.25, 0.4, 0.2, 0.4), "r5", squash=0.55, sub=1),
}
for nm, me_p in protos.items():
    me_p.materials.append(m_tree); o = bpy.data.objects.new(nm, me_p); tcol.objects.link(o)
bpy.context.view_layer.layer_collection.children["ACV_tree_protos_rich"].exclude = True

water = d["water"].astype(np.float32); field = d["field"].astype(np.float32)
# slope (degrees) from the real heights, to thin the forest on bare granite faces
gy_, gx_ = np.gradient(H0, g["step"]); slope_deg = np.degrees(np.arctan(np.hypot(gx_, gy_)))
cg = rng.random((60, 80))


def clump_at(x, y):
    gx = (x / (W * S) + 0.5) * (cg.shape[1] - 1); gy = (y / (Hh * S) + 0.5) * (cg.shape[0] - 1)
    x0 = np.clip(np.floor(gx).astype(int), 0, cg.shape[1] - 2); y0 = np.clip(np.floor(gy).astype(int), 0, cg.shape[0] - 2)
    fx = gx - x0; fy = gy - y0
    return cg[y0, x0] * (1 - fx) * (1 - fy) + cg[y0, x0 + 1] * fx * (1 - fy) + cg[y0 + 1, x0] * (1 - fx) * fy + cg[y0 + 1, x0 + 1] * fx * fy


tx = rng.uniform(-W / 2, W / 2, N_TRY) * S; ty = rng.uniform(-Hh / 2, Hh / 2, N_TRY) * S
wv = mask_at(water, tx, ty); fv = mask_at(field, tx, ty); sv = mask_at(slope_deg, tx, ty)
forest = (1 - wv) * (1 - fv)
prob = forest * (0.80 + 0.20 * clump_at(tx, ty)) * np.where(sv > 34, 0.45, 1.0) + (1 - wv) * fv * 0.045
keep = rng.random(N_TRY) < prob
tx, ty = tx[keep], ty[keep]; n = len(tx)
kind = rng.choice(6, n, p=[0.22, 0.22, 0.14, 0.10, 0.20, 0.12])
rad_m = np.select([kind == 0, kind == 1, kind == 2, kind == 3, kind == 4, kind == 5],
                  [rng.uniform(7, 13, n), rng.uniform(6, 11, n), rng.uniform(8, 14, n), rng.uniform(5, 9, n),
                   rng.uniform(9, 16, n), rng.uniform(4, 7, n)])
emergent = rng.random(n) < 0.03; rad_m[emergent] *= 1.45
tz = height_at(tx, ty)
pm = bpy.data.meshes.new("tree_pts_rich"); pm.vertices.add(n)
pm.vertices.foreach_set("co", np.stack([tx, ty, tz], -1).astype(np.float32).ravel())
for an, at, val in (("kind", "INT", kind.astype(np.int32)), ("scale", "FLOAT", (rad_m * S).astype(np.float32)),
                    ("rot", "FLOAT", rng.uniform(0, 6.283, n).astype(np.float32))):
    pm.attributes.new(an, at, "POINT").data.foreach_set("value", val)
old = bpy.data.objects["ACV_trees"]
old.data = pm                                  # same object name and scatter modifier, new points
ci = [nd for nd in old.modifiers["scatter"].node_group.nodes if nd.bl_idname == "GeometryNodeCollectionInfo"][0]
ci.inputs["Collection"].default_value = tcol
print("rich trees", n, flush=True)

# =============== roads, houses ===============
rd = bpy.data.objects["ACV_roads"].data; rd.bevel_depth = 3.2 * S
rb = bpy.data.materials["ACV_road"].node_tree.nodes["Principled BSDF"]
rb.inputs["Base Color"].default_value = (*lin("#b49c76"), 1); rb.inputs["Roughness"].default_value = 0.95
hb = bpy.data.materials["ACV_house"].node_tree.nodes["Principled BSDF"]
hb.inputs["Base Color"].default_value = (*lin("#a88a72"), 1)   # weathered tile / plaster, not white clay

# =============== world: real sky (HDRI) for fill and reflections; "Background" stays as shots.py expects ===============
world = scn.world; wn = world.node_tree.nodes; wl = world.node_tree.links
outw = wn["World Output"]
for l in list(outw.inputs["Surface"].links): wl.remove(l)
hdri = next((p for p in HDRI_CANDIDATES if os.path.exists(p)), None)
sky = wn.new("ShaderNodeBackground"); sky.name = "ACV_sky_bg"; sky.inputs["Strength"].default_value = 0.30
if hdri:
    env = wn.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(hdri)
    mp = wn.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value[2] = math.radians(-96 + 180)
    tcw = wn.new("ShaderNodeTexCoord"); wl.new(tcw.outputs["Generated"], mp.inputs["Vector"]); wl.new(mp.outputs[0], env.inputs["Vector"])
    tint = wn.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"; tint.inputs[0].default_value = 1.0
    tint.inputs[7].default_value = (1.0, 0.97, 0.92, 1)
    wl.new(env.outputs["Color"], tint.inputs[6]); wl.new(tint.outputs[2], sky.inputs["Color"])
    print("sky", hdri, flush=True)
else:
    sky.inputs["Color"].default_value = (0.42, 0.52, 0.66, 1)
wl.new(sky.outputs[0], outw.inputs["Surface"])

# =============== grade in the view transform: teal-green darks, warm highlights ===============
vs_ = scn.view_settings; vs_.view_transform = "AgX"; vs_.look = "AgX - Medium High Contrast"; vs_.exposure = 1.3
# exposure 0.45 -> 1.3 (2026-12-19 03:10, PC; user: "A little brighter please... use 'ours now' brightness level to the new
# rich day scene"): S04 f200 mean brightness 0.31 like the clay model (0.30); measured 0.45/0.9/1.25/1.6/2.0 on one render
vs_.use_curve_mapping = True; cm = vs_.curve_mapping
def curve(c, pts):
    while len(c.points) > 2: c.points.remove(c.points[1])
    c.points[0].location = pts[0]; c.points[-1].location = pts[-1]
    for p in pts[1:-1]: c.points.new(*p)
curve(cm.curves[1], [(0, 0.0), (0.25, 0.215), (0.75, 0.76), (1, 1)])     # R: a little down in the darks, warm top
curve(cm.curves[2], [(0, 0.012), (0.25, 0.26), (0.75, 0.755), (1, 1)])   # G: lift the darks toward green
curve(cm.curves[3], [(0, 0.01), (0.25, 0.235), (0.75, 0.70), (1, 0.95)])  # B: teal darks, warm highlights
cm.update()

bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT, flush=True)
