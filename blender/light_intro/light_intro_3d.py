"""ACV light intro in real 3D (v7, Blender Cycles), 2026-12-18.
User: camera moves from behind the left triangle to the front while the light passes behind the
triangles; then they light up as usual; wider rainbow; triangles really 3D (v6's 2.5D fake was
"very amateur").

Run (background Blender):
  blender -b --factory-startup --python light_intro_3d.py -- --out <dir> [--times 1.2,4.5] [--res 1920]
          [--samples 128] [--frames a:b] [--save scene.blend]
Writes linear Radiance HDR frames (f_0000.hdr or t_01.20.hdr); post_3d.py adds the glow, grades and writes PNG.

World: 1 m = 100 px of the logo picture's own grid (1774 x 887, the same numbers as the 2D builds).
The logo faces the camera (-Y); prisms run from y=0 (front) to y=DEPTH (back); the light travels in
the middle (y=DEPTH/2), i.e. it goes through the prisms sideways, as through a real prism.
"""
import bpy, bmesh, math, sys, os, argparse
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True); ap.add_argument("--times", default="")
ap.add_argument("--frames", default=""); ap.add_argument("--res", type=int, default=1920)
ap.add_argument("--samples", type=int, default=128); ap.add_argument("--save", default="")
ap.add_argument("--fps", type=int, default=24); ap.add_argument("--dur", type=float, default=11.0)
args = ap.parse_args(argv); os.makedirs(args.out, exist_ok=True)

# ---------------------------------------------------------------- numbers
DEPTH = 0.36                      # prism thickness (16% of a side)
MID = DEPTH / 2
def P(x, y, d=MID): return np.array([(x - 887) / 100.0, d, -(y - 443.5) / 100.0])
TRIS_PX = [[(690, 331), (572, 518), (805, 518)],
           [(794, 428), (972, 331), (972, 525)],
           [(995, 334), (1226, 334), (1111, 518)]]
NEON = [(0.62, 0.80, 1.00), (1.00, 0.62, 0.10), (1.00, 0.82, 0.58)]     # ice white, gold, warm white
GLASS_TINT = [(0.96, 0.98, 1.0), (1.0, 0.88, 0.62), (1.0, 0.97, 0.92)]
RAY = (1.0, 0.92, 0.80)
HIT = [P(628, 429), P(794, 428), P(1054, 428)]
EXIT = P(1167, 425)
BEAM0 = P(150, 512)
d_in = (HIT[0] - BEAM0) / np.linalg.norm(HIT[0] - BEAM0)
J = BEAM0 + d_in * 0.95
TRI_T = [(3.65, 4.65), (4.8, 5.8), (5.95, 6.95)]
FAN_T0, FAN_SPEED, FAN_LEN = 6.95, 3.6, 6.4
FAN_DIR = math.atan2(-(326 - 425), 1550 - 1167)          # up-right, as in the logo picture
FAN_HALF = math.radians(11.5)                            # wide rainbow (user: wider)
SETTLE = (8.4, 9.0)
DZ_BEHIND = 2.6                                          # how far behind the logo the light passes

def sm(a, b, x):
    x = min(max((x - a) / (b - a), 0.0), 1.0); return x * x * (3 - 2 * x)
def smoother(x):
    x = min(max(x, 0.0), 1.0); return x * x * x * (x * (6 * x - 15) + 10)

# ---------------------------------------------------------------- light paths
def bez(p0, p1, p2, p3, n):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3
behind = np.linspace(P(1990, 392, DZ_BEHIND), P(430, 398, DZ_BEHIND), 160)
c0 = behind[-1]
curve = bez(c0, c0 + np.array([-2.9, -0.2, 0.0]), J - d_in * 2.9 + np.array([0, -0.4, 0]), J, 140)
# the curve comes forward from the back plane to the middle of the glass
curve[:, 1] = DZ_BEHIND + (MID - DZ_BEHIND) * np.array([sm(0.0, 1.0, u) for u in np.linspace(0, 1, len(curve))])
inbeam = np.linspace(J, HIT[0], 60)
PATH_A = np.concatenate([behind, curve[1:], inbeam[1:]])
A_T = np.concatenate([np.linspace(0.4, 2.3, len(behind)), np.linspace(2.3, 3.05, len(curve))[1:], np.linspace(3.05, 3.65, len(inbeam))[1:]])
def arc(pts): return np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
A_ARC = arc(PATH_A)

B_KNOTS = [BEAM0, HIT[0], P(750, 428), HIT[1], P(972, 428), HIT[2], EXIT]
B_ARC_K = arc(np.array(B_KNOTS))
a_J = float(np.linalg.norm(J - BEAM0))
B_T = [(3.65, 4.65), (4.65, 4.8), (4.8, 5.8), (5.8, 5.95), (5.95, 6.95)]   # legs after the first hit

def head_A(t):
    if t < A_T[0] or t > A_T[-1] + 0.35: return None
    return float(np.interp(t, A_T, A_ARC))
def head_B(t):
    if t < 3.05: return -1.0
    if t < 3.65:
        return max(a_J * sm(3.05, 3.32, t) * 1.02, a_J + (t - 3.05) / 0.6 * (B_ARC_K[1] - a_J))
    for i, (t0, t1) in enumerate(B_T):
        if t < t1: return B_ARC_K[1 + i] + (B_ARC_K[2 + i] - B_ARC_K[1 + i]) * (t - t0) / (t1 - t0)
    return B_ARC_K[-1] + 1.0

# ---------------------------------------------------------------- scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"; prefs.get_devices()
for d in prefs.devices: d.use = d.type == "OPTIX"
cy = scn.cycles
cy.device = "GPU"; cy.samples = args.samples; cy.use_denoising = True; cy.denoiser = "OPTIX"
cy.max_bounces = 16; cy.transmission_bounces = 16; cy.glossy_bounces = 8; cy.diffuse_bounces = 2
cy.volume_bounces = 0; cy.transparent_max_bounces = 16
cy.caustics_reflective = False; cy.caustics_refractive = True; cy.blur_glossy = 0.6
cy.sample_clamp_indirect = 20.0
scn.render.use_persistent_data = True
H_RES = args.res * 9 // 16
scn.render.resolution_x, scn.render.resolution_y, scn.render.resolution_percentage = args.res, H_RES, 100
scn.render.film_transparent = False
scn.view_settings.view_transform = "Standard"; scn.view_settings.look = "None"
scn.render.image_settings.file_format = "HDR"          # linear, full range (OpenCV reads it)
world = bpy.data.worlds.new("black"); scn.world = world
world.use_nodes = True; world.node_tree.nodes["Background"].inputs[1].default_value = 0.0

def new_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); return m, nt, out
def node(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def link(nt, a, b): nt.links.new(a, b)
def value(nt, v=0.0):
    n = nt.nodes.new("ShaderNodeValue"); n.outputs[0].default_value = v; return n
def math_(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
    for i, x in enumerate([a, b]):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: link(nt, x, n.inputs[i])
    return n.outputs[0]
def smooth_mask(nt, x, lo, hi, invert=False):
    """smoothstep of socket x between sockets/numbers lo..hi -> 0..1 (or 1..0)"""
    n = nt.nodes.new("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"; n.clamp = True
    link(nt, x, n.inputs["Value"])
    for sock, v in (("From Min", lo), ("From Max", hi)):
        if isinstance(v, (int, float)): n.inputs[sock].default_value = v
        else: link(nt, v, n.inputs[sock])
    n.inputs["To Min"].default_value = 1.0 if invert else 0.0
    n.inputs["To Max"].default_value = 0.0 if invert else 1.0
    return n.outputs[0]
def emission_out(nt, out, color, strength_sock, transparent=False):
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*color, 1)
    link(nt, strength_sock, e.inputs["Strength"])
    if transparent:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); add = nt.nodes.new("ShaderNodeAddShader")
        link(nt, e.outputs[0], add.inputs[0]); link(nt, tr.outputs[0], add.inputs[1])
        link(nt, add.outputs[0], out.inputs["Surface"])
    else:
        link(nt, e.outputs[0], out.inputs["Surface"])
    return e

def obj_from_bm(name, bm, mat=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); scn.collection.objects.link(ob)
    if mat: me.materials.append(mat)
    return ob

def tube(name, pts, radius, closed=False, sides=10, arc_attr=True, mat=None):
    """a round tube along pts; a float attribute 'arc' = distance along the path"""
    pts = np.asarray(pts, float)
    a = arc(np.vstack([pts, pts[:1]]) if closed else pts)
    bm = bmesh.new(); rings = []
    n = len(pts)
    prev_nrm = None
    for i in range(n):
        p = pts[i]
        if closed: tng = pts[(i + 1) % n] - pts[i - 1]
        else: tng = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
        tng = tng / (np.linalg.norm(tng) + 1e-12)
        ref = np.array([0, 1.0, 0]) if abs(tng[1]) < 0.9 else np.array([1.0, 0, 0])
        if prev_nrm is not None:
            ref = prev_nrm
        nrm = ref - tng * (ref @ tng); nrm /= np.linalg.norm(nrm) + 1e-12; prev_nrm = nrm
        bi = np.cross(tng, nrm)
        ring = []
        for k in range(sides):
            ang = 2 * math.pi * k / sides
            ring.append(bm.verts.new(Vector(p + radius * (math.cos(ang) * nrm + math.sin(ang) * bi))))
        rings.append(ring)
    for i in range(n - 1 + (1 if closed else 0)):
        r0, r1 = rings[i], rings[(i + 1) % n]
        for k in range(sides):
            bm.faces.new((r0[k], r0[(k + 1) % sides], r1[(k + 1) % sides], r1[k]))
    for f in bm.faces: f.smooth = True
    ob = obj_from_bm(name, bm, mat)
    if arc_attr:
        at = ob.data.attributes.new("arc", "FLOAT", "POINT")
        at.data.foreach_set("value", np.repeat(a[:n], sides).astype(np.float32))
    return ob

CTRL = {}       # everything that changes with time: name -> (socket or callable)

# ---------------------------------------------------------------- the prisms
def rounded_outline(tri2, r, n=12):
    """tri2: 3 points (x,z) -> closed rounded outline"""
    out = []
    for i in range(3):
        a, b, c = tri2[i - 1], tri2[i], tri2[(i + 1) % 3]
        u = (a - b) / np.linalg.norm(a - b); w = (c - b) / np.linalg.norm(c - b)
        p0, p2 = b + u * r, b + w * r
        for k in range(n + 1):
            t = k / n; out.append((1 - t) ** 2 * p0 + 2 * (1 - t) * t * b + t ** 2 * p2)
    return np.array(out)
def inset2(tri2, d):
    c = tri2.mean(0); return np.array([c + (v - c) * (1 - d / np.linalg.norm(v - c)) for v in tri2])

for i, tp in enumerate(TRIS_PX):
    tri3 = np.array([P(x, y, 0.0) for x, y in tp]); tri2 = tri3[:, [0, 2]]
    # glass body: extruded triangle with rounded (bevelled) edges
    bm = bmesh.new()
    fv = [bm.verts.new(Vector((x, 0.0, z))) for x, z in tri2]
    bv = [bm.verts.new(Vector((x, DEPTH, z))) for x, z in tri2]
    bm.faces.new(fv[::-1] if np.cross(tri2[1] - tri2[0], tri2[2] - tri2[0]) > 0 else fv)
    bm.faces.new(bv if np.cross(tri2[1] - tri2[0], tri2[2] - tri2[0]) > 0 else bv[::-1])
    for k in range(3):
        bm.faces.new((fv[k], fv[(k + 1) % 3], bv[(k + 1) % 3], bv[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.045, segments=5, profile=0.5, affect="EDGES", clamp_overlap=True)
    for f in bm.faces: f.smooth = f.calc_area() < 0.02
    m, nt, out = new_mat(f"glass_{i}")
    bsdf = node(nt, "ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*GLASS_TINT[i], 1)
    bsdf.inputs["Roughness"].default_value = 0.015
    bsdf.inputs["IOR"].default_value = 1.47
    bsdf.inputs["Transmission Weight"].default_value = 1.0
    bsdf.inputs["Transmission Dispersion Scale"].default_value = 1.0
    bsdf.inputs["Transmission Dispersion Abbe Number"].default_value = 18.0
    link(nt, bsdf.outputs[0], out.inputs["Surface"])
    # the glass fills with light from where the beam enters: an emissive volume inside, masked by distance
    geo = node(nt, "ShaderNodeNewGeometry")
    dist = node(nt, "ShaderNodeVectorMath", operation="DISTANCE")
    link(nt, geo.outputs["Position"], dist.inputs[0]); dist.inputs[1].default_value = tuple(HIT[i])
    rad = value(nt, 0.0); fillk = value(nt, 0.0)
    lo = math_(nt, "SUBTRACT", rad.outputs[0], 0.6)
    mask = smooth_mask(nt, dist.outputs["Value"], lo, rad.outputs[0], invert=True)
    near = smooth_mask(nt, dist.outputs["Value"], 0.0, 1.6, invert=True)         # brighter near the entry point
    s = math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", mask, math_(nt, "ADD", math_(nt, "MULTIPLY", near, 1.4), 0.35)), fillk.outputs[0])
    ve = node(nt, "ShaderNodeEmission"); ve.inputs["Color"].default_value = (*NEON[i], 1)
    link(nt, s, ve.inputs["Strength"]); link(nt, ve.outputs[0], out.inputs["Volume"])
    obj_from_bm(f"prism_{i}", bm, m)
    CTRL[f"fill_rad_{i}"] = rad.outputs[0]; CTRL[f"fill_k_{i}"] = fillk.outputs[0]
    # neon edge: a thin glowing tube just inside the front face, following the rounded edge
    ol = rounded_outline(inset2(tri2, 0.055), 0.07)
    pts = np.c_[ol[:, 0], np.full(len(ol), 0.035), ol[:, 1]]
    m2, nt2, out2 = new_mat(f"neon_{i}")
    geo2 = node(nt2, "ShaderNodeNewGeometry")
    dist2 = node(nt2, "ShaderNodeVectorMath", operation="DISTANCE")
    link(nt2, geo2.outputs["Position"], dist2.inputs[0]); dist2.inputs[1].default_value = tuple(HIT[i])
    rad2 = value(nt2, 0.0); k2 = value(nt2, 0.0)
    mask2 = smooth_mask(nt2, dist2.outputs["Value"], math_(nt2, "SUBTRACT", rad2.outputs[0], 0.35), rad2.outputs[0], invert=True)
    emission_out(nt2, out2, NEON[i], math_(nt2, "MULTIPLY", mask2, k2.outputs[0]), transparent=True)
    tube(f"neon_{i}", pts, 0.011, closed=True, sides=8, arc_attr=False, mat=m2)
    CTRL[f"neon_rad_{i}"] = rad2.outputs[0]; CTRL[f"neon_k_{i}"] = k2.outputs[0]

FRONT_SHEEN = float(os.environ.get('ACV_SHEEN', '1000'))
# soft studio lights, invisible to the camera: the glass edges catch thin highlights, so the
# prisms read as real glass even in the dark (like a product shot)
def softbox(name, loc, aim, size, energy, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA"); ld.shape = "RECTANGLE"; ld.size, ld.size_y = size[0], size[1]
    ld.energy = energy; ld.color = color
    lo = bpy.data.objects.new(name, ld); scn.collection.objects.link(lo); lo.location = Vector(loc)
    lo.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    lo.visible_camera = False; lo.visible_glossy = True
    return ld
SOFT = [softbox("top", (0.5, -2.0, 7.0), (0.5, 0.2, 0.0), (14, 0.7), 380, (1.0, 0.97, 0.93)),
        softbox("rim_left", (-11.0, -1.0, 1.0), (-2.0, 0.2, 0.0), (0.5, 8), 260, (0.85, 0.92, 1.0)),
        softbox("rim_right", (12.0, -1.5, 2.0), (2.0, 0.2, 0.0), (0.5, 8), 200, (1.0, 0.9, 0.78)),
        softbox("under", (0.0, -4.0, -6.5), (0.0, 0.2, 0.0), (14, 2), 220, (1.0, 0.95, 0.9)),
        # a big, dim panel up and to the left behind the camera: a faint sheen on the front faces
        softbox("front_sheen", (7.5, -34.0, 6.5), (0.0, 0.0, 0.0), (22, 9), FRONT_SHEEN, (1.0, 0.97, 0.94))]

# ---------------------------------------------------------------- the light
def beam_mat(name, color, kind):
    m, nt, out = new_mat(name)
    at = node(nt, "ShaderNodeAttribute"); at.attribute_name = "arc"
    a = at.outputs["Fac"] if "Fac" in at.outputs else at.outputs["Factor"]
    head = value(nt, -10.0); k = value(nt, 0.0)
    if kind == "comet":       # bright head, long fading tail
        L = value(nt, 5.6)
        tail = math_(nt, "DIVIDE", math_(nt, "SUBTRACT", a, math_(nt, "SUBTRACT", head.outputs[0], L.outputs[0])), L.outputs[0])
        tail = math_(nt, "POWER", math_(nt, "MAXIMUM", math_(nt, "MINIMUM", tail, 1.0), 0.0), 1.8)
        ahead = smooth_mask(nt, a, head.outputs[0], math_(nt, "ADD", head.outputs[0], 0.04), invert=True)
        s = math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", tail, ahead), k.outputs[0])
        CTRL[name + "_len"] = L.outputs[0]
    else:                     # stays lit behind the head
        lit = smooth_mask(nt, a, math_(nt, "SUBTRACT", head.outputs[0], 0.05), math_(nt, "ADD", head.outputs[0], 0.05), invert=True)
        s = math_(nt, "MULTIPLY", lit, k.outputs[0])
        if kind == "incoming":      # fades in from the far left, eases off just before the glass
            ramp = math_(nt, "POWER", smooth_mask(nt, a, 0.0, 0.75 * B_ARC_K[1]), 1.3)
            ease = math_(nt, "SUBTRACT", 1.0, math_(nt, "MULTIPLY", smooth_mask(nt, a, 0.93 * B_ARC_K[1], B_ARC_K[1]), 0.45))
            s = math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", s, ramp), ease)
    emission_out(nt, out, color, s, transparent=True)
    CTRL[name + "_head"] = head.outputs[0]; CTRL[name + "_k"] = k.outputs[0]
    return m

tube("comet", PATH_A, 0.02, mat=beam_mat("comet", RAY, "comet"), sides=10)
SEG = [("b_in", 0, 1, RAY, "incoming", 0.016), ("b_t1", 1, 2, (0.95, 0.97, 1.0), "inside", 0.022),
       ("b_g1", 2, 3, (1.0, 0.85, 0.55), "inside", 0.012), ("b_t2", 3, 4, (1.0, 0.68, 0.18), "inside", 0.022),
       ("b_g2", 4, 5, (1.0, 0.80, 0.45), "inside", 0.012), ("b_t3", 5, 6, (1.0, 0.93, 0.82), "inside", 0.022)]
for name, i0, i1, col, kind, r in SEG:
    seg = np.linspace(B_KNOTS[i0], B_KNOTS[i1], 40)
    ob = tube(name, seg, r, mat=beam_mat(name, col, kind), arc_attr=False)
    at = ob.data.attributes.new("arc", "FLOAT", "POINT")
    a = B_ARC_K[i0] + arc(seg)
    at.data.foreach_set("value", np.repeat(a, 10).astype(np.float32))

# the head of the light: a small glowing ball plus a real light, so the glass catches it as it passes
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.02, segments=24, ring_count=12)
headball = bpy.context.active_object; headball.name = "head"
mh, nth, outh = new_mat("head"); kh = value(nth, 0.0)
emission_out(nth, outh, RAY, kh.outputs[0], transparent=True); headball.data.materials.append(mh)
for f in headball.data.polygons: f.use_smooth = True
CTRL["head_k"] = kh.outputs[0]
hl = bpy.data.lights.new("head_light", "POINT"); hl.shadow_soft_size = 0.12; hl.color = RAY
hlo = bpy.data.objects.new("head_light", hl); scn.collection.objects.link(hlo)
hlo.visible_camera = False; hlo.visible_transmission = False          # lamps would show as balls
# a flash where the light enters each prism
FLASH = []
for i in range(3):
    fl = bpy.data.lights.new(f"flash_{i}", "POINT"); fl.shadow_soft_size = 0.08; fl.color = (1.0, 0.95, 0.88)
    fo = bpy.data.objects.new(f"flash_{i}", fl); fo.location = Vector(HIT[i]); scn.collection.objects.link(fo)
    fo.visible_camera = False; fo.visible_transmission = False
    FLASH.append(fl)

# ---------------------------------------------------------------- the rainbow
NR, NA = 60, 90
bm = bmesh.new(); vs = []
hue_l, rad_l = [], []
for ir in range(NR + 1):
    r = FAN_LEN * (ir / NR) ** 1.3
    row = []
    for ia in range(NA + 1):
        h = ia / NA; ang = FAN_DIR + FAN_HALF * (1 - 2 * h)          # h=0 top (red) .. 1 bottom (violet)
        w = 0.05 * (1 - ir / NR)                                       # starts as the beam's width at the exit face
        p = EXIT + np.array([math.cos(ang) * r, 0, math.sin(ang) * r]) + np.array([0, 0, w * (1 - 2 * h)])
        row.append(bm.verts.new(Vector(p))); hue_l.append(h); rad_l.append(r)
    vs.append(row)
for ir in range(NR):
    for ia in range(NA):
        bm.faces.new((vs[ir][ia], vs[ir][ia + 1], vs[ir + 1][ia + 1], vs[ir + 1][ia]))
mf, ntf, outf = new_mat("rainbow")
fan = obj_from_bm("rainbow", bm, mf)
for nm, arr in (("hue", hue_l), ("rad", rad_l)):
    at = fan.data.attributes.new(nm, "FLOAT", "POINT"); at.data.foreach_set("value", np.array(arr, np.float32))
ah = node(ntf, "ShaderNodeAttribute"); ah.attribute_name = "hue"
ar = node(ntf, "ShaderNodeAttribute"); ar.attribute_name = "rad"
fac = lambda n: n.outputs["Fac"] if "Fac" in n.outputs else n.outputs["Factor"]
ramp = node(ntf, "ShaderNodeValToRGB"); cr = ramp.color_ramp; cr.interpolation = "B_SPLINE"
SPEC = [(0.0, (1.0, 0.10, 0.03)), (0.16, (1.0, 0.42, 0.02)), (0.30, (1.0, 0.85, 0.05)), (0.46, (0.25, 1.0, 0.25)),
        (0.60, (0.05, 0.85, 1.0)), (0.76, (0.08, 0.25, 1.0)), (1.0, (0.45, 0.08, 1.0))]
cr.elements[0].position, cr.elements[0].color = SPEC[0][0], (*SPEC[0][1], 1)
cr.elements[1].position, cr.elements[1].color = SPEC[-1][0], (*SPEC[-1][1], 1)
for pos, c in SPEC[1:-1]:
    e = cr.elements.new(pos); e.color = (*c, 1)
link(ntf, fac(ah), ramp.inputs["Fac"])
reveal = value(ntf, 0.0); kf = value(ntf, 0.0)
fall = math_(ntf, "POWER", math_(ntf, "SUBTRACT", 1.0, math_(ntf, "DIVIDE", fac(ar), FAN_LEN), clamp=True), 2.6)
side = math_(ntf, "POWER", math_(ntf, "SINE", math_(ntf, "MULTIPLY", fac(ah), math.pi)), 1.1)
rev = smooth_mask(ntf, fac(ar), math_(ntf, "SUBTRACT", reveal.outputs[0], 0.8), reveal.outputs[0], invert=True)
strength = math_(ntf, "MULTIPLY", math_(ntf, "MULTIPLY", math_(ntf, "MULTIPLY", fall, side), rev), kf.outputs[0])
e = ntf.nodes.new("ShaderNodeEmission"); link(ntf, ramp.outputs["Color"], e.inputs["Color"]); link(ntf, strength, e.inputs["Strength"])
tr = ntf.nodes.new("ShaderNodeBsdfTransparent"); add = ntf.nodes.new("ShaderNodeAddShader")
link(ntf, e.outputs[0], add.inputs[0]); link(ntf, tr.outputs[0], add.inputs[1]); link(ntf, add.outputs[0], outf.inputs["Surface"])
CTRL["fan_reveal"] = reveal.outputs[0]; CTRL["fan_k"] = kf.outputs[0]

# ---------------------------------------------------------------- camera
cam_d = bpy.data.cameras.new("cam"); cam_d.lens = 50; cam_d.sensor_width = 36
cam = bpy.data.objects.new("cam", cam_d); scn.collection.objects.link(cam); scn.camera = cam
cam_d.dof.use_dof = True
END_DIST = 17.74 * 50 / 36                                    # the logo fills the frame width at the end
AIM_END = np.array([0.0, MID, 0.0])
L0 = np.array([P(x, y, 0.0) for x, y in TRIS_PX[0]]).mean(0)
CAM_START = L0 + np.array([-1.7, -3.2, -0.5])                 # close beside and a little below the left prism
AIM_START = np.array([1.2, 1.4, 0.05])                        # looking past it, along the logo
MOVE_END = 4.4
def sph(v):
    d = np.linalg.norm(v); return math.atan2(v[0], -v[1]), math.asin(v[2] / d), d
Y0, PI0, D0 = sph(CAM_START - AIM_START)
Y1, PI1, D1 = math.radians(-12.0), math.radians(-6.0), END_DIST * 1.0     # end: from a little left and below
Y2, PI2, D2 = math.radians(-9.5), math.radians(-5.0), END_DIST * 0.975   # slow drift to the last frame
def cam_state(t):
    k = smoother(t / MOVE_END); k = 1 - (1 - k) ** 1.25
    q = sm(MOVE_END - 0.6, 11.0, t)                                         # the drift overlaps the landing
    yaw = Y0 + (Y1 - Y0) * k + (Y2 - Y1) * q
    pit = PI0 + (PI1 - PI0) * k + (PI2 - PI1) * q
    dist = math.exp(math.log(D0) + (math.log(D1) - math.log(D0)) * k) * (D2 / D1) ** q
    aim = AIM_START + (AIM_END - AIM_START) * k
    pos = aim + dist * np.array([math.sin(yaw) * math.cos(pit), -math.cos(yaw) * math.cos(pit), math.sin(pit)])
    fstop = 2.0 + (14.0 - 2.0) * k
    return pos, aim, fstop

def set_time(t):
    # camera
    pos, aim, fstop = cam_state(t)
    cam.location = Vector(pos)
    cam.rotation_euler = (Vector(aim) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    cam_d.dof.focus_distance = float(np.linalg.norm(aim - pos)); cam_d.dof.aperture_fstop = fstop
    # the travelling light (behind the logo, round, into the first prism)
    hA = head_A(t)
    k_comet = 0.0
    if hA is not None:
        k_comet = 60.0 * (1 - sm(3.65, 4.0, t))
        CTRL["comet_head"].default_value = hA
        CTRL["comet_len"].default_value = 5.6 if t < 3.05 else 5.6 - 3.8 * sm(3.05, 3.65, t)
    CTRL["comet_k"].default_value = k_comet
    hB = head_B(t)
    for name, *_ in SEG:
        CTRL[name + "_head"].default_value = hB
        CTRL[name + "_k"].default_value = (30.0 if name == "b_in" else 3.2) if hB > 0 else 0.0
    # head ball + its light
    hp, kk = None, 0.0
    if hA is not None and t <= 3.65:
        hp = PATH_A[np.searchsorted(A_ARC, hA).clip(0, len(PATH_A) - 1)]; kk = 1.0
    elif 3.65 < t < 6.95:
        a = hB; i = int(np.searchsorted(B_ARC_K, a)) - 1; i = max(0, min(i, len(B_KNOTS) - 2))
        u = (a - B_ARC_K[i]) / (B_ARC_K[i + 1] - B_ARC_K[i]); hp = B_KNOTS[i] + (B_KNOTS[i + 1] - B_KNOTS[i]) * u; kk = 0.18
    elif 6.95 <= t < 7.4:
        hp = EXIT; kk = 0.18 * (1 - sm(6.95, 7.4, t))
    if hp is not None:
        headball.location = Vector(hp); hlo.location = Vector(hp)
    headball.hide_render = True          # the tip of the beam is the glow; a ball read as a hard disc
    CTRL["head_k"].default_value = 12.0 * kk
    hl.energy = 900.0 * kk
    # each prism: fills from the entry point, edges glow up, peak just before the light moves on
    for i, (t0, t1) in enumerate(TRI_T):
        tri3 = np.array([P(x, y, 0.0) for x, y in TRIS_PX[i]])
        dmax = max(np.linalg.norm(tri3 - HIT[i], axis=1)) + 0.4
        u = 0.0 if t < t0 else min((t - t0) / (0.8 * (t1 - t0)), 1.0)
        settle = sm(SETTLE[0], SETTLE[1], t)
        r = max(dmax * u ** (1 / 0.85), dmax * settle)
        pulse = 0.0 if t < t0 else (sm(t0, t1 - 0.05, t) if t < t1 else math.exp(-(t - t1) * 2.4))
        pulse *= (1 - sm(SETTLE[0] - 0.4, SETTLE[1], t))
        CTRL[f"fill_rad_{i}"].default_value = r + (0.6 if u > 0 else 0.0)
        CTRL[f"neon_rad_{i}"].default_value = r + (0.35 if u > 0 else 0.0)
        on = 1.0 if (t >= t0 or settle > 0) else 0.0
        CTRL[f"fill_k_{i}"].default_value = on * (0.07 + 0.4 * pulse)
        CTRL[f"neon_k_{i}"].default_value = on * (12.0 + 18.0 * pulse)
        fk = math.exp(-((t - t0) / (0.05 if t < t0 else 0.18)) ** 2)
        FLASH[i].energy = 90.0 * fk
    # the rainbow opens from the exit point
    CTRL["fan_reveal"].default_value = max(0.0, (t - FAN_T0) * FAN_SPEED) if t >= FAN_T0 else -1.0
    CTRL["fan_k"].default_value = 6.5 if t >= FAN_T0 else 0.0

if args.save: bpy.ops.wm.save_as_mainfile(filepath=args.save)
def render(t, name):
    set_time(t); scn.render.filepath = os.path.join(args.out, name)
    bpy.ops.render.render(write_still=True)
if args.times:
    for t in map(float, args.times.split(",")): render(t, f"t_{t:05.2f}.hdr")
else:
    n = round(args.dur * args.fps)
    a, b = (map(int, args.frames.split(":")) if args.frames else (0, n))
    for f in range(a, min(b, n)):
        if not os.path.exists(os.path.join(args.out, f"f_{f:04d}.hdr")): render(f / args.fps, f"f_{f:04d}.hdr")
print("done")
