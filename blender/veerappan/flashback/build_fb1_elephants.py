"""Veerappan flashback 1, FB1-S06a: the first elephant, as a boy (Blender 5.3, PC, 2026-12-20).

  blender -b --factory-startup --python build_fb1_elephants.py -- <out.blend> [still.png] [samples]

A waterhole in the forest at dusk, seen through leaves from the bank: a tusker drinking, a cow and her calf beside him.
No hunter, no gun, no killing: the film says only "as a boy" (accounts give 10, 12 or 14).
Elephants: low-poly lofted bodies built from ChatGPT's turnaround sheet (GPT_FB1_elephant_turnaround_v1.png: bull ~3 m
at the head dome, cow ~2.4 m, calf ~1.1 m), skin from its generated photo texture (Library: Flashback set,
ACV_elephant_skin), tusks with our ivory set.
Look: Frame Rules 2026-12-20 19:00 (ambulance road colours; no lamp in this shot, so no warm light; gloss only on the
tusker; blue hour).
"""
import bpy, bmesh, math, os, random, sys
import numpy as np
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fb1_common as C
FB, AV, ms, RC = C.FB, C.AV, C.ms, C.RC

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUTB = os.path.abspath(argv[0]) if argv else os.path.join(C.HERE, "fb1_elephants_v1.blend")
STILL = argv[1] if len(argv) > 1 else None
SAMPLES = int(argv[2]) if len(argv) > 2 else 96
rng = np.random.default_rng(1966); random.seed(1966)
log = lambda *a: print("[elephants]", *a, flush=True)

C.reset()
FLASH = FB.ACV + r"/Assets/_Channel Assets/Library/03 Textures/Flashback set (ChatGPT generated, ours)"
tmp = bpy.data.materials.new("tmp")


def scan_mat(name, metres):
    pl = C.plane("ACV_tmp_" + name, 0, 1, 0, 1, -50, tmp); m_ = ms.apply_surface(pl, name, metres=metres)
    bpy.data.objects.remove(pl); return m_


skin_paths = FB.pbr_paths("ACV_elephant_skin", FLASH)
skin_bull = FB.photo_mat("ACV_eleskin_bull", skin_paths, (1.0, 1.0, 1), rough=(0.5, 0.85), bump=(1.0, 0.012), coat=(0.0, 0.3))
skin_herd = FB.photo_mat("ACV_eleskin_herd", skin_paths, (1.0, 1.0, 1), rough=(0.6, 0.92), bump=(1.0, 0.012), coat=(0.0, 0.3))
ivory = FB.photo_mat("ACV_ivory_tusk", FB.pbr_paths("ACV_ivory"), (0.3, 0.3, 1), rough=(0.25, 0.5), bump=(0.4, 0.003), coat=(0.3, 0.1))
nail = C.solid("ACV_ele_nail", "#6E716C", 0.55)
eye_m = C.solid("ACV_ele_eye", "#0b0e0d", 0.25)
mud_m = scan_mat("Dry Mud Ground", (1.0, 1.0))
lane = FB.photo_mat("ACV_bank_mud_wet", FB.pbr_paths("ACV_mud_lane_wet", FB.VIL), (3.0, 3.0, 1), rough=(0.35, 0.8), bump=(0.6, 0.01), coat=(0.0, 0.3))

# ---------------------------------------------------------------- one elephant: lofted body, legs, head, trunk, ears, tail, tusks
# stations along the body (x metres from the tail end, top z, belly z, half width), read off the turnaround's bull
BULL = [(0.00, 1.80, 1.45, 0.18), (0.12, 2.00, 1.25, 0.45), (0.40, 2.18, 1.05, 0.64), (0.90, 2.46, 0.95, 0.78), (1.50, 2.70, 0.92, 0.85),
        (2.10, 2.82, 0.95, 0.84), (2.70, 2.84, 1.08, 0.76), (3.05, 2.60, 1.38, 0.58), (3.30, 2.82, 1.42, 0.56), (3.60, 3.00, 1.46, 0.53),
        (3.90, 3.06, 1.52, 0.49), (4.20, 2.86, 1.60, 0.43), (4.42, 2.36, 1.70, 0.33), (4.52, 2.04, 1.80, 0.19)]


def lerp_table(T, x):
    for a, b in zip(T, T[1:]):
        if a[0] <= x <= b[0]:
            t = (x - a[0]) / (b[0] - a[0]); t = t * t * (3 - 2 * t)
            return tuple(a[i] + (b[i] - a[i]) * t for i in range(1, 4))
    return T[-1][1:]


def tube(bm, uvl, path, radii, n=10):
    """a tube along a polyline (trunk, tail, tusk, leg), UV u around (m), v along (m)"""
    rings, acc = [], 0.0
    for i, p in enumerate(path):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        a = d.orthogonal().normalized(); b = d.cross(a)
        rings.append([bm.verts.new(p + (a * math.cos(2 * math.pi * k / n) + b * math.sin(2 * math.pi * k / n)) * radii[i]) for k in range(n)])
    vs = [0.0]
    for i in range(1, len(path)): vs.append(vs[-1] + (path[i] - path[i - 1]).length)
    for i in range(len(path) - 1):
        for k in range(n):
            k2 = (k + 1) % n; f = bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
            u0 = 2 * math.pi * radii[i] * k / n; u1 = 2 * math.pi * radii[i] * (k + 1) / n
            for lp, uv in zip(f.loops, ((u0, vs[i]), (u1, vs[i]), (u1, vs[i + 1]), (u0, vs[i + 1]))): lp[uvl].uv = uv
    for r_ in (rings[0], rings[-1]):
        try: bm.faces.new(r_ if r_ is rings[-1] else r_[::-1])
        except ValueError: pass


def bez(p0, p1, p2, n):
    return [p0 * (1 - t) ** 2 + p1 * 2 * t * (1 - t) + p2 * t * t for t in np.linspace(0, 1, n)]


def elephant(name, skin, sx=1.0, sz=1.0, tusks=False, head_k=1.0, trunk_curl=0.0, seed=0):
    """build at the origin: x forward (head at +x), z up, feet on z = 0, centred on the body"""
    rr = random.Random(seed)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    n = 18; xs = np.linspace(0.0, 4.5, 34); rings = []
    for x in xs:
        top, bot, hw = lerp_table(BULL, x)
        if x > 3.0: top, bot, hw = (top - 1.5) * head_k + 1.5, bot, hw * head_k      # a calf has a bigger head for its body
        zc, hz = (top + bot) / 2, (top - bot) / 2; ring = []
        for k in range(n):
            th = 2 * math.pi * k / n; c, s_ = math.cos(th), math.sin(th)
            ey = 0.85 if x < 3.0 else 1.0
            y = hw * math.copysign(abs(c) ** ey, c); z = zc + hz * math.copysign(abs(s_) ** 0.95, s_)
            if s_ > 0.6 and 0.6 < x < 2.9: z += 0.04 * math.sin(x * 3.1)                 # spine ridge, uneven
            ring.append(bm.verts.new((x * sx - 2.3 * sx, y * sx, z * sz)))
        rings.append(ring)
    for i in range(len(xs) - 1):
        for k in range(n):
            k2 = (k + 1) % n; f = bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
            for lp, uv in zip(f.loops, ((xs[i], k * 0.35), (xs[i], (k + 1) * 0.35), (xs[i + 1], (k + 1) * 0.35), (xs[i + 1], k * 0.35))): lp[uvl].uv = (uv[0] * sx, uv[1] * sx)
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    S = lambda x, y, z: Vector((x * sx - 2.3 * sx, y * sx, z * sz))
    nails = bmesh.new()
    for lx, ly, rt, rb, top, knee in ((2.75, 0.42, 0.44, 0.29, 1.75, 0.0), (2.75, -0.42, 0.44, 0.29, 1.75, 0.0),
                                      (0.88, 0.46, 0.50, 0.30, 1.75, 0.09), (0.88, -0.46, 0.50, 0.30, 1.75, 0.09)):
        lx2 = lx + rr.uniform(-0.12, 0.12)
        path = [S(lx2, ly, 0.0), S(lx2, ly, 0.10), S(lx2 + 0.02, ly, 0.35), S(lx2 + knee, ly, 0.62), S(lx, ly, 0.95), S(lx, ly * 0.95, 1.3), S(lx, ly * 0.9, top)]
        tube(bm, uvl, path, [rb * 1.18 * sx, rb * 1.1 * sx, rb * sx, rb * 1.06 * sx, (rb * 0.45 + rt * 0.55) * sx, rt * sx, rt * 0.9 * sx], n=14)
        for t in range(4):                                     # toenails, on the front of each foot
            a = -0.75 + t * 0.5
            r_ = bmesh.ops.create_uvsphere(nails, u_segments=8, v_segments=5, radius=0.07 * sx)["verts"]
            bmesh.ops.scale(nails, vec=(0.7, 1.0, 0.75), verts=r_)
            bmesh.ops.translate(nails, vec=S(lx2 + math.cos(a) * rb * 1.17, ly + math.sin(a) * rb * 1.17, 0.07), verts=r_)
    trunk = bez(S(4.38, 0, 2.10), S(4.80, 0, 1.15), S(4.50 - trunk_curl, 0, 0.12), 18)
    tube(bm, uvl, trunk, list((np.linspace(1, 0, 18) ** 0.8 * 0.23 + 0.07) * sx), n=12)
    tail = bez(S(0.02, 0, 1.75), S(-0.12, 0, 1.3), S(-0.06, 0, 0.75), 8)
    tube(bm, uvl, tail, list(np.linspace(0.05, 0.025, 8) * sx), n=6)
    body = FB.new_obj(name + "_body", bm, [skin], smooth=True)
    sd = body.modifiers.new("ACV_smooth", "SUBSURF"); sd.levels = 1; sd.render_levels = 1
    parts = [body, FB.new_obj(name + "_nails", nails, [nail], smooth=True)]
    for s_ in (1, -1):                                         # ears: flat, slightly cupped plates hanging behind the head
        be = bmesh.new(); uve = be.loops.layers.uv.new("UVMap")
        prof = [(0.0, 0.0), (-0.42, 0.10), (-0.60, -0.25), (-0.52, -0.70), (-0.25, -0.95), (-0.05, -0.80), (0.05, -0.40)]
        vs = [be.verts.new(S(3.42 + px * 1.2, s_ * (0.52 * head_k + 0.05 - px * 0.22), 2.70 + pz * 1.15 * head_k)) for px, pz in prof]
        f = be.faces.new(vs if s_ > 0 else vs[::-1])
        for lp in f.loops: lp[uve].uv = (lp.vert.co.x, lp.vert.co.z)
        bmesh.ops.solidify(be, geom=list(be.faces), thickness=0.05 * sx)
        parts.append(FB.new_obj(f"{name}_ear_{s_:+d}", be, [skin], smooth=True))
    for s_ in (1, -1):
        bx = bmesh.new(); bmesh.ops.create_uvsphere(bx, u_segments=8, v_segments=6, radius=0.045 * sx)
        bmesh.ops.translate(bx, vec=S(4.12, s_ * 0.36 * head_k, 2.32), verts=bx.verts); parts.append(FB.new_obj(f"{name}_eye_{s_:+d}", bx, [eye_m], smooth=True))
    if tusks:
        for s_ in (1, -1):
            bt = bmesh.new(); uvt = bt.loops.layers.uv.new("UVMap")
            path = bez(S(4.30, s_ * 0.20, 1.72), S(4.95, s_ * 0.30, 1.05), S(5.50, s_ * 0.22, 0.90), 18)
            tube(bt, uvt, path, list(np.linspace(0.085, 0.02, 18) * sx), n=10)
            parts.append(FB.new_obj(f"{name}_tusk_{s_:+d}", bt, [ivory], smooth=True))
    return parts


def place(parts, loc, yaw, z0=0.0):
    for p in parts:
        p.matrix_world = Matrix.Translation((loc[0], loc[1], z0)) @ Matrix.Rotation(yaw, 4, "Z") @ p.matrix_world


# ---------------------------------------------------------------- land: a waterhole in a clearing, the forest around it
PC_, PR = Vector((0.0, 24.0)), (17.0, 9.5)


def Hf(X, Y):
    d = np.sqrt(((X - PC_.x) / PR[0]) ** 2 + ((Y - PC_.y) / PR[1]) ** 2)
    pond = np.where(d < 1, -0.9 * (1 - d ** 2), 0.18 * np.clip(d - 1, 0, 2.5) ** 1.3)
    nz = (np.sin(X * 0.07 + 1.1) * np.cos(Y * 0.06) + 0.5 * np.sin(X * 0.19 - Y * 0.13)) * 0.25
    hills = np.clip((Y - 90) / 160, 0, 1) ** 1.3 * 45 + np.clip((np.abs(X) - 120) / 160, 0, 1) * 25
    return pond + nz * np.clip(d - 1.1, 0, 1) + hills


ground, FIELD = C.terrain("ACV_land", -300, 300, -120, 420, (240, 216), Hf, mud_m)
gz = lambda x, y: float(C.ground_z(FIELD, np.array([x]), np.array([y]))[0])
_N, _L = mud_m.node_tree.nodes, mud_m.node_tree.links; _B = next(n for n in _N if n.type == "BSDF_PRINCIPLED")
_src = _B.inputs["Base Color"].links[0].from_socket                # wet, darker, glossier mud near the water (by height)
_tc = _N.new("ShaderNodeTexCoord"); _sx = _N.new("ShaderNodeSeparateXYZ"); _mr = _N.new("ShaderNodeMapRange")
_mr.inputs["From Min"].default_value = 0.02; _mr.inputs["From Max"].default_value = 0.45; _mr.inputs["To Min"].default_value = 0.0; _mr.inputs["To Max"].default_value = 1.0
_cm = _N.new("ShaderNodeMix"); _cm.data_type = "RGBA"; _cm.blend_type = "MULTIPLY"; _cm.inputs[0].default_value = 1.0
_rm = _N.new("ShaderNodeMapRange"); _rm.inputs["To Min"].default_value = 0.42; _rm.inputs["To Max"].default_value = 1.0
_gc = _N.new("ShaderNodeCombineColor")
_L.new(_tc.outputs["Object"], _sx.inputs[0]); _L.new(_sx.outputs["Z"], _mr.inputs["Value"]); _L.new(_mr.outputs[0], _rm.inputs["Value"])
for _i in range(3): _L.new(_rm.outputs[0], _gc.inputs[_i])
_L.new(_src, _cm.inputs[6]); _L.new(_gc.outputs[0], _cm.inputs[7]); _L.new(_cm.outputs[2], _B.inputs["Base Color"])
if _B.inputs["Roughness"].links:
    _rs = _B.inputs["Roughness"].links[0].from_socket; _rmul = _N.new("ShaderNodeMath"); _rmul.operation = "MULTIPLY"
    _rr = _N.new("ShaderNodeMapRange"); _rr.inputs["To Min"].default_value = 0.35; _rr.inputs["To Max"].default_value = 1.0
    _L.new(_mr.outputs[0], _rr.inputs["Value"]); _L.new(_rs, _rmul.inputs[0]); _L.new(_rr.outputs[0], _rmul.inputs[1]); _L.new(_rmul.outputs[0], _B.inputs["Roughness"])
wat = bpy.data.materials.new("ACV_water_hole"); wat.use_nodes = True; _B = wat.node_tree.nodes["Principled BSDF"]
_B.inputs["Base Color"].default_value = (*FB.srgb("#101816"), 1); _B.inputs["Roughness"].default_value = 0.04; _B.inputs["IOR"].default_value = 1.333
_N, _L = wat.node_tree.nodes, wat.node_tree.links
_nz = _N.new("ShaderNodeTexNoise"); _nz.noise_dimensions = "4D"; _nz.inputs["Scale"].default_value = 1.6;
_nz.inputs["W"].default_value = 0.0; _nz.inputs["W"].keyframe_insert("default_value", frame=1); _nz.inputs["W"].default_value = 1.2; _nz.inputs["W"].keyframe_insert("default_value", frame=384)
_nz.inputs["W"].default_value = 0.0; _bp = _N.new("ShaderNodeBump"); _bp.inputs["Strength"].default_value = 0.05
_L.new(_nz.outputs["Fac"], _bp.inputs["Height"]); _L.new(_bp.outputs["Normal"], _B.inputs["Normal"])
C.plane("ACV_water_hole", PC_.x - PR[0] * 1.2, PC_.x + PR[0] * 1.2, PC_.y - PR[1] * 1.2, PC_.y + PR[1] * 1.2, -0.06, wat)
log("land, waterhole")

# ---------------------------------------------------------------- the herd on the far bank: the tusker drinks, the cow and calf beside him
import fb1_elephant_rig as ER                                    # v2 (Mac, 2026-12-21): smooth bodies from the GPT model sheet, rigged and moving
FRAMES = int(os.environ.get("FB1_FRAMES", "384"))
bx, by = 3.5, PC_.y + PR[1] * 0.98 + 1.6
_, bull_rig = ER.elephant("ACV_ele_bull", skin_bull, tusks=True, ivory=ivory, nail=nail, eye=eye_m, frames=FRAMES, seed=1, drink=True)
ER.place(bull_rig, (bx, by), math.radians(-118), gz(bx, by) - 0.03)
cx, cy = -6.5, PC_.y + PR[1] * 1.05 + 2.8
_, cow_rig = ER.elephant("ACV_ele_cow", skin_herd, scale=0.86, nail=nail, eye=eye_m, frames=FRAMES, seed=2, trunk_amp=1.3)
ER.place(cow_rig, (cx, cy), math.radians(-160), gz(cx, cy) - 0.03)
kx, ky = -2.4, PC_.y + PR[1] * 0.98 + 1.2
_, calf_rig = ER.elephant("ACV_ele_calf", skin_herd, scale=0.40, head_k=1.15, nail=nail, eye=eye_m, frames=FRAMES, seed=3, trunk_amp=1.6, tail_amp=1.5, ear_amp=1.3)
ER.place(calf_rig, (kx, ky), math.radians(-145), gz(kx, ky) - 0.02)
log("elephants")

# ---------------------------------------------------------------- forest: dense, and leaves close to the lens to look through
TP = C.tree_protos()
CAM = dict(loc=(-1.2, 6.0, 1.7), look=(-1.0, 35.0, 1.9), lens=58.0)
pts = rng.uniform((-300, -120), (300, 420), (70000, 2)); hz = C.ground_z(FIELD, pts[:, 0], pts[:, 1])
TX, TY, TZ, TK, TS = [], [], [], [], []
view = Vector((CAM["look"][0] - CAM["loc"][0], CAM["look"][1] - CAM["loc"][1], 0))
for (x, y), z in zip(pts, hz):
    d = math.sqrt(((x - PC_.x) / PR[0]) ** 2 + ((y - PC_.y) / PR[1]) ** 2)
    if d < 2.1: continue
    v = Vector((x - CAM["loc"][0], y - CAM["loc"][1], 0))
    if v.length < 6 or (v.length < 70 and v.angle(view, 0) < math.radians(24)): continue
    TX.append(x); TY.append(y); TZ.append(z - 0.3); TK.append(random.choice((0, 1, 2, 3, 3, 4, 5, 5))); TS.append(random.uniform(7.0, 14.0))
for side, dist, off in ((-1, 3.2, 2.4), (-1, 4.6, 3.1), (1, 3.6, 2.7), (1, 5.2, 3.3), (-1, 2.4, 1.9)):   # foreground leaves at the frame edges
    x = CAM["loc"][0] + side * off; y = CAM["loc"][1] + dist
    TX.append(x); TY.append(y); TZ.append(gz(x, y) - 0.2); TK.append(5); TS.append(random.uniform(1.6, 2.6))
for (x, y, s_) in ((CAM["loc"][0] - 4.0, CAM["loc"][1] - 1.5, 10.5), (CAM["loc"][0] + 4.5, CAM["loc"][1] - 2.5, 9.5)):
    TX.append(x); TY.append(y); TZ.append(gz(x, y) - 0.3); TK.append(2); TS.append(s_)          # two trees whose low leaves frame the top
C.scatter("ACV_trees", TP, np.array(TX, np.float32), np.array(TY, np.float32), np.array(TK, np.int32), np.array(TS, np.float32),
          rng.uniform(0, 6.283, len(TX)).astype(np.float32), z=np.array(TZ, np.float32))
log("trees", len(TX))
for i in range(70):                                             # dry grass along the water's edge
    a = random.uniform(0, 2 * math.pi); r_ = random.uniform(1.08, 1.45)
    x, y = PC_.x + math.cos(a) * PR[0] * r_, PC_.y + math.sin(a) * PR[1] * r_
    if math.hypot(x - bx, y - by) < 3.5 or math.hypot(x - cx, y - cy) < 3.0: continue
    try: ms.add_model("Dry Grass", location=(x, y, gz(x, y)), rot_z=random.uniform(0, 6.28), scale=random.uniform(0.8, 1.3))
    except Exception as e: log("grass skipped", e); break
for (nm, x, y, s_) in (("Forest Boulder", 9.5, 37.0, 1.0), ("Forest Rock", -12.0, 33.0, 1.2), ("Fallen Tree", 14.0, 30.0, 1.0)):
    try: ms.add_model(nm, location=(x, y, gz(x, y)), rot_z=random.uniform(0, 6.28), scale=s_)
    except Exception as e: log("model skipped", nm, e)
log("grass, rocks")

# ---------------------------------------------------------------- leaves close to the lens (ChatGPT's sprig cut-outs), out of focus at the frame edges
FOL = FB.ACV + r"/Assets/_Channel Assets/Library/03 Textures/Foliage cards (ChatGPT, ours)"
leaf_m = bpy.data.materials.new("ACV_leafcard"); leaf_m.use_nodes = True; lN, lL = leaf_m.node_tree.nodes, leaf_m.node_tree.links
lB = lN["Principled BSDF"]; lt = lN.new("ShaderNodeTexImage"); lt.image = bpy.data.images.load(os.path.join(FOL, "GPT_ASSET_neem_sprigs_3x3_v1.png"))
lL.new(lt.outputs["Color"], lB.inputs["Base Color"]); lL.new(lt.outputs["Alpha"], lB.inputs["Alpha"]); lB.inputs["Roughness"].default_value = 0.6
lB.inputs["Subsurface Weight"].default_value = 0.0; leaf_m.surface_render_method = "DITHERED"
cam_m = Matrix.Translation(CAM["loc"]) @ (Vector(CAM["look"]) - Vector(CAM["loc"])).to_track_quat("-Z", "Y").to_matrix().to_4x4()
CARDS = [(-0.96, 0.86, 1.8, 0.55, 0), (-0.74, 1.02, 2.1, 0.55, 4), (-1.04, 0.36, 1.6, 0.42, 7), (0.94, 0.90, 1.9, 0.55, 2),
         (1.04, 0.48, 1.7, 0.45, 5), (1.02, -0.20, 1.5, 0.38, 8), (-0.30, 1.05, 2.4, 0.45, 1)]
for i, (u, v, dist, size, cell) in enumerate(CARDS):            # u, v = where on the frame (-1..1), dist = metres from the lens
    half_w = dist * 18.0 / CAM["lens"]; half_h = half_w * 9 / 16
    c_ = cam_m @ Vector((u * half_w * 1.05, v * half_h * 1.05, -dist))
    bmc = bmesh.new(); uvc = bmc.loops.layers.uv.new("UVMap"); cu, cv = cell % 3, 2 - cell // 3
    q = [bmc.verts.new(Vector(t) * size / 2) for t in ((-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0))]
    f = bmc.faces.new(q)
    for lp, (a, b) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uvc].uv = ((cu + a) / 3, (cv + b) / 3)
    ob = FB.new_obj(f"ACV_leafcard_{i}", bmc, [leaf_m])
    ob.matrix_world = Matrix.Translation(c_) @ cam_m.to_3x3().to_4x4() @ Matrix.Rotation(random.uniform(-0.6, 0.6), 4, "Z") @ Matrix.Rotation(random.uniform(-0.35, 0.35), 4, "Y")
log("leaf cards", len(CARDS))
for i in range(16):                                              # dry grass on the near shore
    x, y = CAM["loc"][0] + random.uniform(-9, 9), CAM["loc"][1] + random.uniform(5, 10)
    try: ms.add_model("Dry Grass", location=(x, y, gz(x, y)), rot_z=random.uniform(0, 6.28), scale=random.uniform(1.0, 1.5))
    except Exception: break

# ---------------------------------------------------------------- light (blue hour), colours, camera
C.light("dusk", key_energy=3.0, key_rot=(60, 0, -60), world_strength=3.0, haze=((0, 150, 20), (700, 600, 40), 0.0018))
log("recolour", RC.recolour(subjects=["ACV_eleskin_bull", "ACV_ivory"], warm=[], warm_emit=[], subject_coat=0.12, keep=["ACV_key", "ACV_beam_haze", "ACV_water"]))
cam = C.camera("camA", CAM["loc"], CAM["look"], CAM["lens"], focus=(bx, by, 1.8), fstop=2.8, push=0.0, frames=FRAMES)
cam.animation_data_clear()
fwd = (Vector(CAM["look"]) - Vector(CAM["loc"])).normalized(); right = fwd.cross(Vector((0, 0, 1))).normalized()
HERD = Vector((-1.2, 35.5, 1.6))
for f_, k in ((1, 0.0), (FRAMES, 1.0)):                          # slider shot: 1.8 m to the right and 0.8 m in, always on the herd
    cam.location = Vector(CAM["loc"]) + right * (1.8 * k) + fwd * (0.8 * k) + Vector((0, 0, 0.15 * k))
    cam.rotation_euler = (HERD - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=f_); cam.keyframe_insert("rotation_euler", frame=f_)
cam.data.dof.focus_object = None
bpy.context.scene.frame_set(1)
C.finish(OUTB, STILL, SAMPLES, exposure=1.1, log=log)
