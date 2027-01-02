"""The ambush on the Meenyam road, 14 August 1992, about 1 in the afternoon (PC, 2 Jan 2027). User, 2 Jan: "We need the same style as Ambulance fight scene, roads cannot be empty. Lets show the chaos what happened" and "Instead of blacks, lets show the
fights in subtle way. Maybe the flashes". The road, bend and boulders of build_ch04_s05-s06_meenyam-road_v1.py, with the chief's white car, the lorry behind it, men in plain clothes (Supreme Court, 16 Oct 2003: 6 in the car, 22 in the lorry, boulders at a
sharp bend, about an hour). A heavy monsoon noon: teal, mist, dust. The gang is never seen, only red flashes between the trees on the bank. Nobody is hit in the picture, no body, no blood, no badge, no face.
  VIEW=DRIVE (from the trees above: they come) | FIGHT (behind the lorry, low) | AFTER (the same road, smoke, nobody)
  VIEW=FIGHT blender -b --factory-startup -y --python meenyam_ambush_v1.py -- <out.blend> <still.png> <samples> <frame>"""
import os, sys, bpy
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); VIEW = os.environ.get("VIEW", "FIGHT"); os.environ["SHOT"] = "S06"; os.environ["ROCKS"] = "1"; os.environ.setdefault("FB1_FRAMES", "288")
DEF = dict(SUN="1.15", ELEV="52", AZ="-60", SKY=".70", A0="7", A1="210", AM=".97", SAT=".16", EXP=".45")
(DEF.update(A1="165") if VIEW == "DRIVE" else None)
for k, v in DEF.items(): os.environ.setdefault(k, v)
SRC = open(os.path.join(HERE, "build_ch04_s05-s06_meenyam-road_v1.py"), encoding="utf8").read(); SRC = SRC.replace("os.path.abspath(__file__)", repr(os.path.join(HERE, "build_ch04_s05-s06_meenyam-road_v1.py")))
SRC = SRC.replace('-330, 330, -60, 420, (560, 420)', '-330, 330, -260, 420, (560, 595)').replace('x0, x1, y0, y1 = -14, 62, -12, 152', 'x0, x1, y0, y1 = -14, 62, -72, 152').replace('(760, 1640)', '(760, 2240)') if VIEW == "DRIVE" else SRC      # the hillside behind the lorry went on only 60 m and ended in an edge
a_, rest = SRC.split("# ---------------------------------------------------------------- midday:"); b_, c_ = rest.split("# ---------------------------------------------------------------- cameras")
exec(compile(a_, "meenyam_a", "exec"))
sys.path[:0] = [os.path.join(VEER, k) for k in ("chapter6", "figures")]
import people3d as PP, pose3d as PO, muzzle as MZ
from mathutils import Matrix
import jeep6 as J6
RES = [int(x) for x in os.environ.get("RES", "960x540").split("x")]; rs = random.Random(14)
head = lambda s: math.atan2(at(s + .6)[1] - at(s - .6)[1], at(s + .6)[0] - at(s - .6)[0])      # the road's direction at s, as an angle from +x
# ---------------------------------------------------------------- the car: the white round one of Chapter VI, lights off, dark windows
CARF = os.path.join(VEER, "renders", "final", "CH06_S57_car-drives-off_v2.blend")
with bpy.data.libraries.load(CARF, link=False) as (f_, t_): t_.objects = [n for n in f_.objects if n.startswith("ACV_car_") or n.startswith("ACV_lit_beam")]
CAR = [o for o in t_.objects if o]
for o in CAR:
    if o.type == "LIGHT": bpy.data.objects.remove(o); continue
    bpy.context.scene.collection.objects.link(o); o.animation_data_clear()
car = bpy.data.objects["ACV_car_root"]; dark = solid("ACV_amb_glass", "#0a0e0e", .10) if "solid" in globals() else None
def plain(name, hexs, rough=.5, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*lin(hexs), 1); b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat; return m
glass = plain("ACV_amb_glass", "#0b1010", .12); lampm = plain("ACV_amb_lens", "#9aa4a0", .2); paint = plain("ACV_amb_carpaint", "#cfd0ca", .32, .3); tailm = plain("ACV_amb_tail", "#2a0d0a", .3)
for o in car.children_recursive:
    for sl in getattr(o, "material_slots", []):
        n = sl.material.name if sl.material else ""
        if n.startswith("ACV_lit_carglass"):      # its shader draws the straight window edges: keep it, only the light inside goes out
            for q in sl.material.node_tree.nodes:
                if q.type == "EMISSION":
                    for lk in list(q.inputs[1].links): sl.material.node_tree.links.remove(lk)
                    q.inputs[1].default_value = .012; q.inputs[0].default_value = (.55, .70, .68, 1)
        elif "glass" in n: sl.material = glass
        elif n.startswith("ACV_car_tail"): sl.material = tailm
        elif n.startswith("ACV_lit_head"): sl.material = lampm
        elif n.startswith("ACV_car_white"): sl.material = paint
CS, CD = E("CARS", "114.3"), E("CARD", "-.55"); LS, LD = E("LORS", "106.2"), E("LORD", "-.15")
if VIEW == "DRIVE": CS, CD, LS, LD = E("CARS", "84"), E("CARD", "-.2"), E("LORS", "71"), E("LORD", "-.1")
def stand(o, s, d, turn=0.0, up=0.0):
    x, y = at(s, d); h = head(s); q = [gz(*at(s + k, d)) for k in (1.3, -1.3)]; o.rotation_mode = "XYZ"; o.location = (x, y, sum(q) / 2 + up); o.rotation_euler = (0, -math.atan2(q[0] - q[1], 2.6), h + math.radians(turn))
stand(car, CS, CD, E("CART", "0"), -.015); sys.path.insert(0, os.path.join(VEER, "chapter4")); import car_front as CF; CF.front(car); (__import__("car_back").back(car) if VIEW != "DRIVE" else None)      # a real windscreen (user, 2 Jan)
LM = J6.lorry(); lor = J6.put(LM, "ACV_lorry_1", 0, 0, 0, 0); x, y = at(LS, LD); zf, zr = gz(x, y), gz(*at(LS - 4.2, LD)); lor.location = (x, y, zf - .02); lor.rotation_euler = (0, -math.atan2(zf - zr, 4.2), math.atan2(*(np.array(at(LS, LD)) - np.array(at(LS - 4.2, LD)))[::-1])); log("car at", CS, "lorry at", LS)
# ---------------------------------------------------------------- an open door on the car's valley side, and 1 on the lorry: they jumped out
def door(name, root, hinge, L_, z0, z1, ang, mat, side):
    """a thin curved plate with a window hole, hung at its front edge. hinge = (x, y) in the vehicle's own frame"""
    V, F = [], []; nu, nv = 9, 12
    for j in range(nv + 1):
        for i in range(nu + 1): u, v = i / nu, j / nv; V.append((-L_ * u, side * .045 * math.sin(math.pi * min(1, v * 1.15)), z0 + (z1 - z0) * v))
    hole = lambda i, j: .60 < (j + .5) / nv < .94 and .10 < (i + .5) / nu < .90
    F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu) if not hole(i, j)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("t", "SOLIDIFY"); m.thickness = .035; [setattr(p, "use_smooth", True) for p in me.polygons]; o.parent = root; o.location = (hinge[0], hinge[1], 0); o.rotation_euler = (0, 0, math.radians(ang)); return o
if VIEW not in ("DRIVE", "BEND"):
    door("ACV_amb_door1", car, (.42, .80), .88, .34, 1.40, -62, paint, 1); door("ACV_amb_door2", car, (.42, -.80), .88, .34, 1.40, 55, paint, -1)
    for s_ in (1, -1):      # the dark hole behind each door
        o = C.box("ACV_amb_hole", (0, 0, 0), (.80, .02, .66), plain("ACV_amb_dark", "#050707", .9), rnd=.02); o.parent = car; o.location = (.0, s_ * .815, .70)
# ---------------------------------------------------------------- the men: plain shirts and trousers, no caps, no badges. All of them behind the vehicles, on the valley side, looking up at the bank
for k, c in (("plain_a", (.20, .22, .20)), ("plain_b", (.27, .27, .24)), ("plain_c", (.15, .17, .165))): PP.LOOKS[k] = (c, .84, .62, .0, .85)
D2 = Vector((PO.DIR[0], PO.DIR[1], .30)).normalized(); B0 = PO.B; at2 = lambda k, dz=0.0: B0 + D2 * k + Vector((0, 0, dz)); dn = Vector(PO.POSES["kneel_aim"]["drop"])
UP = dict(Rhand=at2(.185, -.020), Lhand=at2(.345, -.006) - PO.SIDE * .016, gun=(B0, D2), head=(33, 10, -9), lean=2)
PO.POSES["stand_up"] = dict(PO.POSES["stand_aim"], **UP); PO.POSES["kneel_up"] = dict(PO.POSES["kneel_aim"], **dict(UP, Rhand=UP["Rhand"] + dn, Lhand=UP["Lhand"] + dn, gun=(B0 + dn, D2), lean=4))
# 2 Jan, 18:05, user: "No faces please". The camera stands on the valley side, straight behind them: hood and front wheel of the lorry are their cover, the hill of the bend is before them. Each one aims at a flash that lies behind him in our line of sight: only backs and hair
SHOTS = [(116.5, 7.2, .6, 1.0, 3), (110.6, 8.8, .8, .8, 5), (121.5, 11.5, .7, .55, 8)]
CAMF = (103.5, -7.5)
MEN = [] if VIEW != "FIGHT" else [
    (107.2, -1.72, "stand_up", 1.72, "plain_a", 1), (109.0, -1.55, "kneel_up", 1.69, "plain_c", 0), (105.1, -2.05, "kneel_ready", 1.70, "plain_b", None),
    (111.7, -1.95, "kneel_up", 1.70, "plain_a", 2), (113.4, -1.75, "stand_up", 1.68, "plain_c", 0)]      # the last number: which flash he aims at; None = he looks away from us, rifle ready
COPS = []; MOVER = {}
for i, (s, d, how, h, lk, turn) in enumerate(MEN):      # turn = degrees to the right of the road's direction
    if E("MOVE", "0") and i in (0, 2): f, MOVER[i] = PO.mover(f"ACV_man_{i}", {0: "ready", 2: "kneel_ready"}[i], {0: "stand_up", 2: "kneel_up"}[i], h, lk, hat=False)
    else: f = PO.cop(f"ACV_man_{i}", how, h, lk, hat=False)
    x, y = at(s, d); f.location = (x, y, gz(x, y) - .012); tg = at(*SHOTS[turn][:2]) if turn is not None else (2 * x - at(*CAMF)[0], 2 * y - at(*CAMF)[1]); f.rotation_euler.z = math.atan2(-(tg[0] - x), tg[1] - y)
    if E("MOVE", "0") and i in (3, 4): cx, cy = at(103.8, -7.3); v = Matrix.Rotation(math.radians(-E("SIDE", "26")), 2) @ Vector((x - cx, y - cy)); f.rotation_euler.z = math.atan2(-v.x, v.y)      # the 2 at the car turn their backs to us: no side of a face (user, 2 Jan, 18:05)
    COPS.append(f)
log("men", len(COPS))
# ---------------------------------------------------------------- light, colours, air: the builder's own lines, darker
b_ = b_.replace("LOW = (.47, .535, .515)", "LOW = tuple(float(v) for v in os.environ.get('LOWC', '.315 .395 .385').split())").replace("Q.sky((.13, .21, .215)", "Q.sky((.085, .145, .150)").replace("SK, .5)", "SK, 1.6)").replace("1.6, (1.0, .89, .74)", "14, (.86, .95, .96)")
exec(compile("# midday:" + b_, "meenyam_b", "exec"))
# ---------------------------------------------------------------- camera
sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; sc.render.resolution_x, sc.render.resolution_y = RES; cam = C.camera("camA", (0, 0, 2.4), (0, 10, 2), 35); cam.animation_data_clear(); cam.rotation_mode = "QUATERNION"; sc.frame_start, sc.frame_end = 1, FRAMES
def look(s0, d0, h0, s1, d1, h1, lens, fst=5.6):
    ax, ay = at(s0, d0); bx, by = at(s1, d1); ca = Vector((ax, ay, gz(ax, ay) + h0 if h0 < 90 else gz(*at(s0, 0)) + h0 - 100)); la = Vector((bx, by, gz(bx, by) + h1)); cam.location = ca; cam.rotation_quaternion = (la - ca).to_track_quat("-Z", "Y"); cam.data.lens = lens; cam.data.dof.use_dof = True; cam.data.dof.focus_object = None; cam.data.dof.focus_distance = (la - ca).length; cam.data.dof.aperture_fstop = fst; cam.data.clip_start = .05; sc.camera = cam
P6 = [float(v) for v in os.environ.get("CAMP", {"DRIVE": "94 7.6 3.4 80.5 -.2 .9 32", "FIGHT": "103.5 -7.5 101.75 111 0 2.6 28", "AFTER": "98.6 -5.3 102.35 110 2.3 1.9 27", "BEND": "102.3 -3.15 101.0 116.6 .1 .95 32"}[VIEW]).split()]; look(*P6[:7], E("FST", "4.0"))
# ---------------------------------------------------------------- red flashes between the trees on the bank: nobody to be seen behind them. Never more than 3 big ones in a second
def spark(s, d, h, k, seed, r=2.2, power=15):
    x, y = at(s, d); tx, ty = at(s - 3, -1.0); e = bpy.data.objects.new(f"ACV_shot_{seed}", None); sc.collection.objects.link(e); p = Vector((x, y, gz(x, y) + h)); t = Vector((tx, ty, gz(tx, ty) + 1.0)); e.location = p; e.rotation_euler = (t - p).to_track_quat("Y", "Z").to_euler(); e["muzzle"] = (0.0, 0.0, 0.0); out = MZ.flash(e, k, seed, power=power, glow_r=r, glow=.85, star=7)
    for o in out:
        for sl in o.material_slots:
            for q in sl.material.node_tree.nodes:
                if q.type == "MAP_RANGE" and abs(q.inputs[2].default_value - .17) < 1e-4: q.inputs[2].default_value = .42
        if o.name.startswith("ACV_flash_star"): v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); c = np.array(p); fw = np.array((t - p).normalized()); o.data.vertices.foreach_set("co", (c + (v - c) * 2.1 - np.outer((v - c) @ fw, fw) * 1.5).ravel().astype(np.float32))
    return out
if VIEW == "FIGHT" and not E("MOVE", "0"):
    for s, d, h, k, seed in SHOTS: spark(s, d, h, k, seed, 3.4)
# ---------------------------------------------------------------- dust and smoke: soft volumes near the car and along the road
def puff(name, s, d, h, size, dens, seed, col=(.60, .66, .64)):
    x, y = at(s, d); bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1, location=(x, y, gz(x, y) + h)); o = bpy.context.object; o.name = name; o.scale = size; o.rotation_euler.z = head(s); m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); q = N.new("ShaderNodeOutputMaterial"); v = N.new("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (*col, 1); v.inputs["Anisotropy"].default_value = .25
    tc = N.new("ShaderNodeTexCoord"); ln = N.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L.new(tc.outputs["Object"], ln.inputs[0]); fa = N.new("ShaderNodeMapRange"); fa.interpolation_type = "SMOOTHSTEP"; fa.inputs[1].default_value = .25; fa.inputs[2].default_value = 1.0; fa.inputs[3].default_value = 1; fa.inputs[4].default_value = 0; L.new(ln.outputs["Value"], fa.inputs[0]); mp = N.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (seed * 3.7, seed * 1.3, 0); mp.inputs["Scale"].default_value = (size[0] / 2.2, size[1] / 2.2, size[2] / 1.6); L.new(tc.outputs["Object"], mp.inputs[0]); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.25; no.inputs["Detail"].default_value = 5; no.inputs["Roughness"].default_value = .58; no.inputs["Distortion"].default_value = .5; L.new(mp.outputs[0], no.inputs["Vector"]); mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs[1].default_value = .38; mr.inputs[2].default_value = .72; L.new(no.outputs[0], mr.inputs[0]); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; L.new(fa.outputs[0], mu.inputs[0]); L.new(mr.outputs[0], mu.inputs[1]); m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = dens; L.new(mu.outputs[0], m2.inputs[0]); L.new(m2.outputs[0], v.inputs["Density"]); v.inputs["Emission Color"].default_value = (*col, 1); m3 = N.new("ShaderNodeMath"); m3.operation = "MULTIPLY"; m3.inputs[1].default_value = E("SMOKEL", ".11"); L.new(m2.outputs[0], m3.inputs[0]); L.new(m3.outputs[0], v.inputs["Emission Strength"]); L.new(v.outputs[0], q.inputs["Volume"]); o.data.materials.append(m); return o
if VIEW == "FIGHT":      # nothing stands between us and the road: trees and bushes of the valley side between camera and lorry are gone
    ROAD = [(k / 2, Vector(at(k / 2, 0))) for k in range(176, 250)]
    for o in list(sc.objects):
        if o.type != "MESH" or max(o.dimensions) < .5 or max(o.dimensions) > 30 or o.parent or o.name.startswith(("ACV_man", "ACV_lorry", "ACV_car", "ACV_amb", "ACV_flash")): continue
        q = o.matrix_world.translation; k, pr = min(ROAD, key=lambda v: (v[1] - Vector(q[:2])).length); a_ = head(k); sd = -((q.x - pr.x) * -math.sin(a_) + (q.y - pr.y) * math.cos(a_))
        if 92 < k < 118 and -13 < sd < -2.4: o.hide_render = True; log("away", o.name, round(k, 1), round(sd, 1))
KS = E("SMOKE", "7")
if VIEW == "FIGHT" and KS: puff("ACV_smoke_1", 117.5, .6, 1.2, (5.2, 3.4, 2.6), .55 * KS, 1); puff("ACV_smoke_2", 109.5, 3.0, 1.0, (4.5, 2.0, 2.2), .30 * KS, 2); puff("ACV_smoke_3", 99.5, 2.6, .5, (4.0, 1.8, 1.1), .28 * KS, 3)
if VIEW == "AFTER" and KS: puff("ACV_smoke_1", 116, .4, 1.5, (6.5, 4.2, 3.2), .42 * KS, 1); puff("ACV_smoke_2", 106, 1.2, 1.1, (8, 3.2, 2.2), .22 * KS, 4)
if VIEW == "DRIVE" and KS: puff("ACV_dust_1", LS - 9, -.1, .7, (6.5, 2.6, 1.5), .38 * KS, 2, (.56, .62, .60)); puff("ACV_dust_2", CS - 4.5, -.1, .4, (3.0, 1.8, .8), .30 * KS, 5, (.56, .62, .60))
if E("MOVE", "0"): exec(compile(open(os.path.join(VEER, "chapter4", "meenyam_moves.py"), encoding="utf8").read(), "meenyam_moves", "exec"))
sc.cycles.volume_bounces = 1; sc.render.use_motion_blur = False; sc.frame_set(1); bpy.context.view_layer.update(); import facecheck as FC; FC.check(log=log) if VIEW == "FIGHT" else None; Q.finish(OUTB, STILL, SMP, FR or "1", E("EXP", "0"), log)
