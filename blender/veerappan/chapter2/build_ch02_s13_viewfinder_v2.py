"""CH02-S13 what the camera sees (Chapter II, "The Hut"), PC, 2026-12-23.

The videotape of August 2000: they sat on canvas under plastic sheets, in the wind, and Rajkumar ate biscuits and groundnuts.
We show the place, not the people: the canvas, a steel plate, slippers at the edge, the plastic sheet that won't stay still.
Look: the ambulance road recipe, by day: soft grey light through the sheet.  The plate is the subject.  No faces, no brand.
  blender -b --factory-startup --python build_ch02_s13_viewfinder_v1.py -- <out.blend> [still.png|-] [samples]
384 frames, and it LOOPS (wind, hands and leaves all repeat after 384), so 1 clip covers the 38 s in the film.
S13_STILLS=1,192 renders several stills.  The REC sign and the tape's counter are a separate layer (HyperFrames)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ch02_common import *
from ch02_common import _tube, _mesh
a = sys.argv[sys.argv.index("--") + 1:]; OUTB = os.path.abspath(a[0]); STILL = a[1] if len(a) > 1 and a[1] != "-" else None
SAMPLES = int(a[2]) if len(a) > 2 else 96; SFS = [int(x) for x in os.environ.get("S13_STILLS", "1").split(",")]; FR = 384
log = lambda *x: print("[s13]", *x, flush=True); random.seed(21); C.reset(); M = materials()
PER = lambda f, k, ph: math.sin(2 * math.pi * k * (f - 1) / FR + ph)              # every movement is made of these: it loops

# ---------------------------------------------------------------- the ground
rs = np.random.RandomState(5); PH = rs.uniform(0, 6.28, (12, 2)); FQ = rs.uniform(.6, 4.2, (12, 2)) * rs.choice([-1, 1], (12, 2)); AM = .020 / (1 + np.abs(FQ).sum(1) * .3)
def Hf(X, Y): return sum(am * np.sin(X * f[0] + p[0]) * np.cos(Y * f[1] + p[1]) for am, f, p in zip(AM, FQ, PH)) + .003 * np.sin(X * 13.1 + 2 * np.sin(Y * 7.3)) * np.cos(Y * 11.3) + np.clip((np.sqrt(X ** 2 + Y ** 2) - 7) / 30, 0, 1) ** 1.4 * 4.0
near, FIELD = C.terrain("ACV_camp_ground", -3.5, 3.5, -3, 5, (520, 600), Hf, M["mud"])
far, FIELD2 = C.terrain("ACV_forest_floor", -70, 70, -30, 100, (480, 480), lambda X, Y: Hf(X, Y) - .05 + .11 * np.clip((np.sqrt(X ** 2 + (Y - .1) ** 2) + .4 * np.sin(X * 1.9 + 1) * np.cos(Y * 1.6) + .25 * np.sin(X * 4.7 - Y * 3.9) - 1.75) / .7, 0, 1), M["leaves"])
gz = lambda x, y: float(C.ground_z(FIELD, np.array([x]), np.array([y]))[0])

# ---------------------------------------------------------------- the canvas they sat on: it lies over the ground, with folds and a turned-up corner
CX0, CX1, CY0, CY1 = -1.55, 1.50, -1.35, 1.10; nx, ny = 240, 200
bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); G = []
def cloth(x, y):
    z = max(gz(x, y), -.004) + .010; fold = lambda c, w, h: h * math.exp(-(c / w) ** 2)
    z += fold(x * .35 + y - .52 + .05 * math.sin(x * 3), .020, .020) + fold(x - .42 * y + .62 + .04 * math.sin(y * 4), .016, .017) + fold(x + .25 * y - .80, .022, .019) + fold(.8 * x - y - .95, .018, .014)
    z += .0040 * math.sin(x * 13 + 2.2 * math.sin(y * 5)) * math.cos(y * 11 + x * 3) + .0022 * math.sin(x * 31 + y * 17) * math.sin(y * 27 - x * 9)
    e = min(x - CX0, CX1 - x, y - CY0, CY1 - y); z += .012 * math.exp(-e / .05) * (1 + math.sin(x * 9 + y * 7)); c = max(0, 1 - math.hypot(x - CX1, y - CY1) / .32); return z + .13 * c ** 1.6
for j in range(ny + 1):
    row = []
    for i in range(nx + 1):
        x, y = CX0 + (CX1 - CX0) * i / nx, CY0 + (CY1 - CY0) * j / ny; x2 = x + .035 * math.sin(y * 3.1 + 1) + .008 * math.sin(y * 17); y2 = y + .04 * math.sin(x * 2.3) + .008 * math.sin(x * 19)
        row.append(bm.verts.new((x2, y2, cloth(x, y))))
    G.append(row)
for j in range(ny):
    for i in range(nx):
        f = bm.faces.new((G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]))
        for lp, (p, q) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): lp[uvl].uv = (p / nx * 3.05, q / ny * 2.45)
o = FB.new_obj("ACV_canvas", bm, [M["tarp"]], smooth=True); so = o.modifiers.new("t", "SOLIDIFY"); so.thickness = .003
log("canvas")

# ---------------------------------------------------------------- the plate: the subject
PX, PY = .16, .10; PZ = cloth(PX, PY) + .004
lathe("ACV_plate", [(.108, 0), (.128, .004), (.139, .021), (.143, .0225), (.146, .021)], M["steel"], (PX, PY, PZ), n=64, thick=.0014)
bis = FB.flat("ACV_biscuit", FB.srgb("#b58436"), rough=.62, coat=(0, .3)); N, L = bis.node_tree.nodes, bis.node_tree.links; B = N["Principled BSDF"]
tc = N.new("ShaderNodeTexCoord"); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 90; no.inputs["Detail"].default_value = 5; L.new(tc.outputs["Object"], no.inputs["Vector"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .35; bp.inputs["Distance"].default_value = .001; L.new(no.outputs[0], bp.inputs["Height"]); L.new(bp.outputs["Normal"], B.inputs["Normal"])
nut = FB.flat("ACV_nutshell", FB.srgb("#8a6c3f"), rough=.8, coat=(0, .3)); N, L = nut.node_tree.nodes, nut.node_tree.links; B = N["Principled BSDF"]
tc = N.new("ShaderNodeTexCoord"); vo = N.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 210; L.new(tc.outputs["Object"], vo.inputs["Vector"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .8; bp.inputs["Distance"].default_value = .0012; L.new(vo.outputs[0], bp.inputs["Height"]); L.new(bp.outputs["Normal"], B.inputs["Normal"])
def biscuit(i, loc, rot, bite=0.0):
    """a plain glucose biscuit, 62 x 40 x 7 mm: wavy edge, a raised rim, pricked holes; bite = how much of it is gone"""
    bm = bmesh.new(); gx, gy = 62, 40; W2, H2 = .031, .020; T = [[None] * (gy + 1) for _ in range(gx + 1)]; Bt = [[None] * (gy + 1) for _ in range(gx + 1)]
    for p in range(gx + 1):
        for q in range(gy + 1):
            u, v = p / gx * 2 - 1, q / gy * 2 - 1; ex = 1 - .028 * (1 - abs(math.cos(v * math.pi * 4))) * (abs(u) > .9); ey = 1 - .04 * (1 - abs(math.cos(u * math.pi * 6))) * (abs(v) > .9); x, y = u * W2 * ex, v * H2 * ey
            k = max(abs(u), abs(v)); z = .0062 - .0016 * max(0, (k - .90) / .10) ** 2 - (.0007 if k < .80 else 0)
            for hu in (-.55, -.18, .18, .55):
                for hv in (-.42, .42):
                    if math.hypot((u - hu) * W2, (v - hv) * H2) < .0011: z -= .0016
            T[p][q] = bm.verts.new((x, y, z)); Bt[p][q] = bm.verts.new((x, y, .0004 if k < .97 else .0012))
    gone = lambda p, q: bite and math.hypot((p / gx * 2 - 1 - 1.05) * W2, (q / gy * 2 - 1 - .35) * H2) < bite * (1 + .10 * math.sin(p * 1.7) * math.sin(q * 1.3))
    for p in range(gx):
        for q in range(gy):
            if gone(p, q): continue
            bm.faces.new((T[p][q], T[p + 1][q], T[p + 1][q + 1], T[p][q + 1])); bm.faces.new((Bt[p][q + 1], Bt[p + 1][q + 1], Bt[p + 1][q], Bt[p][q]))
            for (pa, qa), (pb, qb), nb in (((p, q), (p, q + 1), (p - 1, q)), ((p + 1, q + 1), (p + 1, q), (p + 1, q)), ((p + 1, q), (p, q), (p, q - 1)), ((p, q + 1), (p + 1, q + 1), (p, q + 1))):
                if not (0 <= nb[0] < gx and 0 <= nb[1] < gy) or gone(*nb): bm.faces.new((T[pa][qa], T[pb][qb], Bt[pb][qb], Bt[pa][qa]))
    for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
    o = FB.new_obj(f"ACV_biscuit_{i}", bm, [bis], smooth=True); o.location = loc; o.rotation_euler = rot; return o
h = PZ + .003
for i, (x, y, z, rx, ry, rz, b) in enumerate(((-.052, -.030, 0, 0, 0, .35, 0), (-.045, .028, 0, 0, 0, -.25, 0), (-.048, -.002, .0075, .02, -.02, .95, 0), (-.030, .004, .0150, -.03, .03, .10, 0), (-.066, .010, .0150, .10, .05, 1.35, 0), (-.012, -.052, .004, .0, -.16, -.55, .021))): biscuit(i, (PX + x, PY + y, h + z), (rx, ry, rz), b)
biscuit(9, (PX - .235, PY - .10, cloth(PX - .235, PY - .10) + .002), (0, 0, .7), .026)      # one left half eaten on the canvas
def nutm(seed):
    rn = random.Random(seed); bm = bmesh.new(); n, k = 22, 18; l_ = rn.uniform(.027, .037); r0 = rn.uniform(.0054, .0066); r1 = r0 * rn.uniform(.88, 1.08); bend = rn.uniform(-.004, .004); Rg = []
    for i in range(n + 1):
        t = i / n; e_ = (1 - (2 * t - 1) ** 6) ** .5; w = e_ * (r0 * math.exp(-((t - .25) / .26) ** 2) + r1 * math.exp(-((t - .75) / .26) ** 2) + r0 * .25); Rg.append([bm.verts.new((w * math.cos(6.2832 * j / k) * (1 + .03 * math.cos(6.2832 * j / k * 6)), l_ * (t - .5), w * math.sin(6.2832 * j / k) * (1 + .03 * math.cos(6.2832 * j / k * 6)) + bend * math.sin(math.pi * t))) for j in range(k)])
    for p, q in zip(Rg, Rg[1:]):
        for j in range(k): bm.faces.new((p[j], p[(j + 1) % k], q[(j + 1) % k], q[j]))
    bm.faces.new(Rg[0][::-1]); bm.faces.new(Rg[-1]); o = FB.new_obj(f"ACV_nut_{seed}", bm, [nut], smooth=True); return o
rn = random.Random(8)
for i in range(30):                                               # the heap on the plate, then a few that rolled off and some empty shells
    o = nutm(i); lay = 0 if i < 13 else 1 if i < 20 else 2 if i < 23 else 9
    if lay < 9: rr = (.050, .032, .014)[lay] * math.sqrt(rn.random()); an = rn.uniform(0, 6.283); o.location = (PX + .062 + rr * math.cos(an), PY + .022 + rr * 1.25 * math.sin(an), h + .0068 + lay * .0095); o.rotation_euler = (rn.uniform(-.15, .15), rn.uniform(0, 6.28), rn.uniform(0, 6.283))
    else: x, y = PX + rn.uniform(.16, .36) * rn.choice((-1, 1, 1)), PY + rn.uniform(-.22, .16); o.location = (x, y, cloth(x, y) + .0065); o.rotation_euler = (0, rn.uniform(0, 6.28), rn.uniform(0, 6.283))
for i, (x, y, r_) in enumerate(((.42, .26, .4), (.47, .20, 1.7), (-.42, .34, .9))): tumbler(i, x, y, M, cloth(x, y) + .001)
for i, (x, y, r_) in enumerate(((-.50, 1.30, .22), (.02, 1.36, -.10), (.78, 1.27, .15))): slippers(i, x, y, r_ + math.pi, M, max(gz(x, y), -.004) + .012)
log("plate")

# ---------------------------------------------------------------- the plastic sheet over them: 2 poles, a rope, an edge that flaps in the wind
def stick(n, p, q, r): p, q = Vector(p), Vector(q); d = q - p; FB.bevel(FB.prism_obj("ACV_wood_" + n, Matrix.Translation((p + q) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(), d.length, r, [M["pole"]] * 2, n=9, jit=.1, cap_mi=0, rng=R), .004)
EY, EZ = 1.62, .84                                                # the back edge of the sheet
stick("p0", (-1.12, EY + .03, -.1), (-1.08, EY, EZ + .10), .026); stick("p1", (1.20, EY + .05, -.1), (1.25, EY, EZ + .12), .024); stick("p2", (-1.5, -.2, -.1), (-1.46, -.2, 1.75), .034); stick("p3", (1.62, -.2, -.1), (1.60, -.2, 1.78), .034)
pl = bpy.data.materials.new("ACV_plastic_sheet"); pl.use_nodes = True; N, L = pl.node_tree.nodes, pl.node_tree.links; B = N["Principled BSDF"]; B.inputs["Base Color"].default_value = (.46, .52, .51, 1); B.inputs["Roughness"].default_value = .28
tl = N.new("ShaderNodeBsdfTranslucent"); tl.inputs[0].default_value = (.30, .37, .36, 1); mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = .45; no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 7; no.inputs["Detail"].default_value = 6; tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["UV"], no.inputs["Vector"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .5; bp.inputs["Distance"].default_value = .02
L.new(no.outputs[0], bp.inputs["Height"]); L.new(bp.outputs["Normal"], B.inputs["Normal"]); L.new(bp.outputs["Normal"], tl.inputs["Normal"]); out = N["Material Output"]; L.new(B.outputs[0], mx.inputs[1]); L.new(tl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); nx, ny = 130, 150; G = []; WT = []
for j in range(ny + 1):
    t = j / ny; row = []
    for i in range(nx + 1):
        x = -1.55 + 3.25 * i / nx; y = -2.6 + (EY + 2.6) * min(t / .9, 1) if t < .9 else EY + (t - .9) * .25; z = 1.72 - .92 * max(0, (y + .2) / (EY + .2)) ** 1.0 if y > -.2 else 1.72 - .25 * (-.2 - y) / 2.4
        if t >= .9: z = EZ - .04 - (t - .9) / .1 * (.13 + .03 * math.sin(x * 5) + .02 * math.sin(x * 13 + 1))
        z += -.07 * math.sin(math.pi * i / nx) * (1 - abs(2 * min(t / .9, 1) - 1)) + .012 * math.sin(x * 11 + y * 4) * math.sin(y * 7) - .030 * math.sin(math.pi * i / nx) * (t > .75); row.append(bm.verts.new((x, y, z))); WT.append(min(1.0, .25 + .75 * max(0, (t - .72) / .28)) * (.35 + .65 * math.sin(math.pi * i / nx)))
    G.append(row)
for j in range(ny):
    for i in range(nx):
        f = bm.faces.new((G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]))
        for lp, (p, q) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): lp[uvl].uv = (p * .025, q * .03)
sh = FB.new_obj("ACV_plastic_sheet", bm, [pl], smooth=True); vg = sh.vertex_groups.new(name="wind")
for i, w in enumerate(WT): vg.add([i], w, "REPLACE")
for k, (wd, per, am, ax) in enumerate(((.62, 16, .030, (True, False)), (1.7, 48, .055, (True, True)), (.34, 12, .010, (True, True)))):      # width in m, frames a wave (384 divides by all of them), height
    w = sh.modifiers.new(f"wind{k}", "WAVE"); w.use_x, w.use_y = ax; w.use_cyclic = True; w.width = wd / 2; w.narrowness = 3.2 / wd; w.height = am; w.speed = wd / per; w.time_offset = -9600; w.vertex_group = "wind"; w.use_normal = True; w.start_position_x = -6; w.start_position_y = -2
V, F, U = [], [], []; _tube([(-2.6, EY + .9, -.02), (-1.08, EY, EZ + .02), (-.4, EY, EZ - .03), (.4, EY, EZ - .035), (1.25, EY, EZ + .02), (2.9, EY + .8, -.02)], .0045, 6, V, F, U); _mesh("ACV_rope", V, F, U, M["jute"])
log("sheet")

# ---------------------------------------------------------------- the forest behind, by day
def ahead(x, y): return y > 0 and abs(x) < y * .62 + .8
TP = C.tree_protos(); forest(FIELD2, 9000, (-60, 60, -25, 90), lambda x, y: math.hypot(x, y) > 4.6 and not (ahead(x, y) and y < 24), seed=12, scale=(7.0, 13.0), TP=TP)
forest(FIELD2, 420, (-16, 16, 5.0, 30), lambda x, y: ahead(x, y) and math.hypot(x, y) > 5.6, seed=17, scale=(8.0, 13.0), kinds=(0, 1, 2, 3, 4), TP=TP)
forest(FIELD2, 420, (-12, 12, 2.6, 16), lambda x, y: math.hypot(x, y) > 3.3, seed=14, scale=(.7, 2.2), kinds=(5, 5, 5, 3), TP=TP)
forest(FIELD2, 900, (-22, 22, 9, 26), lambda x, y: True, seed=15, scale=(3.0, 6.5), kinds=(2, 3, 3, 4), TP=TP)      # the thicket that closes the view
try: ms.scatter("Dry Grass", 260, area=(-7, 2.1, 7, 11), seed=4, lod=1, avoid=[(0, 0, 2.0)])
except Exception as e: log("grass skipped", e)
for nm, x, y, rz, s in (("Forest Rock", -1.9, 2.5, 40, .35), ("Fallen Tree", 2.6, 5.0, 25, .9)):
    try: ms.add_model(nm, location=(x, y, gz(x, min(y, 4.9)) - .03), rot_z=math.radians(rz), scale=s)
    except Exception as e: log("model skipped", nm, e)
log("forest")

# ---------------------------------------------------------------- daylight, hands, lens
key_ = C.light("dusk", key_energy=9.0, key_rot=(48, 0, 152), world_strength=7.5, haze=((0, 16, 5), (110, 60, 14), .012))      # it comes from behind, through the sheet
area("ACV_open_side", (-3.4, -1.6, 2.4), (.1, .2, 0), (3.0, 2.4), 520).visible_glossy = True; area("ACV_open_front", (.9, 5.2, 3.4), (.15, .1, 0), (5.0, 2.2), 420).visible_glossy = True
mist_cards((-.1, -1.5, .6), (.1, .9, .5), ((6.6, .9, .22, 3.2), (9.0, 1.3, .60, 5), (13.0, 1.7, .80, 9), (24.0, 2.0, .95, 15)), colour=(.66, .76, .73))
RC.recolour(subjects=["ACV_biscuit", "ACV_nut", "ACV_tumbler"], subject_sat=.55, keep=["ACV_beam_haze", "ACV_plastic"])
grey_leaves()      # PC, 23 Dec: the dry grass outside glowed orange
RC.green_leaves(.5)      # user, 23 Dec: half green in the trees, "lets use the same tone"
CAM, LOOK = (-.10, -1.42, .62), (.06, .62, .245)
cam = C.camera_move("camV", CAM, CAM, LOOK, LOOK, 41.0, focus=(PX, PY, PZ), fstop=3.2, frames=FR); tg = bpy.data.objects["camV_target"]
for ob in (cam, tg): ob.animation_data_clear()
for f in range(1, FR + 2, 3):                                      # hand-held: breathing, small slow drifts, and it ends where it began
    cam.location = (CAM[0] + .010 * PER(f, 1, .4) + .004 * PER(f, 3, 1.1), CAM[1] + .008 * PER(f, 1, 2.0), CAM[2] + .007 * PER(f, 4, 0) + .004 * PER(f, 2, 1.0)); cam.keyframe_insert("location", frame=f)
    tg.location = (LOOK[0] + .022 * PER(f, 2, .7) + .009 * PER(f, 5, 2.2) + .004 * PER(f, 13, .3), LOOK[1], LOOK[2] + .016 * PER(f, 3, 1.9) + .006 * PER(f, 7, .2) + .003 * PER(f, 17, 1.2)); tg.keyframe_insert("location", frame=f)
sc = bpy.context.scene; sc.frame_end = FR; sc.frame_set(SFS[0]); C.finish(OUTB, None, SAMPLES, exposure=.12, log=log)
if STILL:
    import time; gdev = "METAL" if sys.platform == "darwin" else "OPTIX"; cp = bpy.context.preferences.addons["cycles"].preferences; cp.compute_device_type = gdev; cp.get_devices()
    for d in cp.devices: d.use = d.type == gdev
    sc.cycles.device = "GPU"; sc.render.image_settings.color_depth = "8"
    for f in SFS: t0 = time.time(); sc.frame_set(f); sc.render.filepath = STILL.replace(".png", f"_{f}.png"); bpy.ops.render.render(write_still=True); log("still", f, round(time.time() - t0, 1), "s")
