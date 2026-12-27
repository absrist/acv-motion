"""CH12 S05 in 2 shots (PC, 27 Dec 2026, 18:00). User, 17:35, about version 1: "The sitting position is weird here. Just make them sit normally, or lets do one thing. Zoom out, show that they are in ambulance and then close the door, next shot we push in when the ambulance moves."
  SHOT=A   "4 men get in. The doors close."  We go back from the open doors: 4 men sit on 2 benches, face to face, the way people sit in an ambulance; Veerappan (deep red) next to the doors. The doors shut (62 to 90), the lamps come on (100). From 108 on nothing moves but the mist. 144 frames
  SHOT=B   the closed doors; the van starts (9), and we push in after it: for a moment we come nearer, behind the curtains 1 weak light and their shapes, then it gets away from us into the mist. 132 frames
The Mac's scene CH12_S05_drive-off_v3 (packed copy): light, doors, lamps and drive stay. New: the men (figures/seat3d.py), the stretcher on its wheels pushed to the right wall, so that it is the 2nd bench, curtains that let light through (as in S03B), headlamps, the cameras.
From behind, no faces: the heads are turned to the front of the van.
  SHOT=A blender -b <CH12_S05_drive-off_v3.blend> -y --python build_ch12_s05_doors-close_v2.py -- <out.blend> <still.png> <samples> [w h] [frame,frame]"""
import bpy, bmesh, os, sys, math
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(HERE); sys.path[:0] = [os.path.join(V, k) for k in ("figures", "chapter7", "chapter2", "flashback", "chapter3")]
import people3d as PP, seat3d as ST, ch07_cam as MV
A = sys.argv[sys.argv.index("--") + 1:]; OUTB, STILL, SMP = A[0], A[1], int(A[2]); RES = (int(A[3]), int(A[4])) if len(A) > 4 else (960, 540); FR = [int(x) for x in (A[5] if len(A) > 5 else "40").split(",") if x not in ("-", "")]; E = lambda k, d: float(os.environ.get(k, d)); SHOT = os.environ.get("SHOT", "A"); sc = bpy.context.scene; log = lambda *a: print("[doors]", *a, flush=True)
SH, FRAMES = (426, 144) if SHOT == "A" else (531, 132)
def curves(ac): return [c for l in ac.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
for ac in bpy.data.actions:      # the scene's clock: SH frames earlier
    for fc in curves(ac):
        for k in fc.keyframe_points: k.co.x -= SH; k.handle_left.x -= SH; k.handle_right.x -= SH
        if ac.name.startswith(("ACV_ambulanceAction", "ACV_ambulance_tyre", "ACV_ambulance_rim", "ACV_ambulance_hub")): fc.extrapolation = "LINEAR" if SHOT == "B" else "CONSTANT"
        fc.update()
van = bpy.data.objects["ACV_ambulance"]; van.animation_data.action.frame_range
if SHOT == "A":      # in this shot it doesn't leave: any length can be cut from the end
    for o in bpy.data.objects:
        if o.animation_data and o.animation_data.action and o.animation_data.action.name.startswith(("ACV_ambulanceAction", "ACV_ambulance_tyre", "ACV_ambulance_rim", "ACV_ambulance_hub")): o.animation_data_clear()
sc.frame_set(1); M0 = van.matrix_world.copy(); inv = M0.inverted(); col = bpy.data.collections.new("ACV_people"); sc.collection.children.link(col); FLOOR = .63; SEAT = E("SEAT", ".445")
# ---- 2 benches: the bed a little lower; the stretcher on the right, its feet beside the wheel box
def move(names, M):
    for n in names:
        o = bpy.data.objects.get(n)
        if o: w = o.matrix_world.copy(); o.matrix_world = M @ w
    bpy.context.view_layer.update()
flat = lambda z0, k: Matrix.Translation((0, 0, z0)) @ Matrix.Diagonal((1, 1, k, 1)) @ Matrix.Translation((0, 0, -z0)); top = FLOOR + SEAT + .012
bed = [o.name for o in bpy.data.objects if o.name.startswith(("ACV_van_bedbase", "ACV_van_mattress"))]; st = [o.name for o in bpy.data.objects if o.name.startswith("ACV_van_stretcher")]; move(bed, flat(FLOOR, (top - FLOOR) / (1.14 - FLOOR))); move(st, Matrix.Translation((E("STX", ".28"), 0, 0)) @ flat(FLOOR, (top - FLOOR) / (1.10 - FLOOR)))
# ---- the 4th sits at the far end on a box, his back to us, and looks to the driver
bx = bpy.data.meshes.new("ACV_box"); X_, Y_, Z_ = (-.59, -.21), (-.17, .20), (FLOOR - .01, FLOOR + SEAT - .008); bx.from_pydata([(x, y, z) for z in Z_ for y in Y_ for x in X_], [], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6)]); bo = bpy.data.objects.new("ACV_van_box", bx); sc.collection.objects.link(bo); bx.materials.append(bpy.data.objects[bed[0]].material_slots[0].material); md = bo.modifiers.new("b", "BEVEL"); md.width = .018; md.segments = 3; bo.parent = van; bo.matrix_parent_inverse = Matrix.Identity(4); bo.matrix_basis = inv.copy()
for m in bpy.data.materials:      # no mirror on the floor
    if "floor" in m.name.lower() and m.use_nodes:
        for q in m.node_tree.nodes:
            if q.type == "BSDF_PRINCIPLED": log("floor:", m.name, "coat", q.inputs["Coat Weight"].default_value, "rough", round(q.inputs["Roughness"].default_value, 2)); [m.node_tree.links.remove(l) for l in list(q.inputs["Coat Weight"].links)]; q.inputs["Coat Weight"].default_value = 0; q.inputs["Specular IOR Level"].default_value = .25
# ---- the drip bottles hang further in, between the heads, not on top of one
move([o.name for o in bpy.data.objects if o.name.startswith(("ACV_van_bottle", "ACV_van_glassbottle", "ACV_van_drip", "ACV_van_hook"))], Matrix.Translation((E("BX", ".20"), E("BY", ".95"), .03)))
for o in bpy.data.objects:
    if o.name.startswith(("ACV_van_drip", "ACV_van_oxy")): o.hide_render = True      # the tubes would end in the air here; the oxygen bottle stood behind the right man like a raised hand beside his head
# ---- the curtains of the 2 door windows let the lamp through
cl = bpy.data.materials.new("ACV_curtain_lit"); cl.use_nodes = True; N, L = cl.node_tree.nodes, cl.node_tree.links; N.clear(); d = N.new("ShaderNodeBsdfDiffuse"); t = N.new("ShaderNodeBsdfTranslucent"); mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = E("THRU", ".62"); q = N.new("ShaderNodeOutputMaterial"); c_ = (.60, .54, .44, 1); d.inputs[0].default_value = c_; t.inputs[0].default_value = c_; L.new(d.outputs[0], mx.inputs[1]); L.new(t.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], q.inputs[0])
gm = bpy.data.materials.new("ACV_window_glass"); gm.use_nodes = True; N, L = gm.node_tree.nodes, gm.node_tree.links; N.clear(); tr = N.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (.80, .86, .84, 1); gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = .08; fr_ = N.new("ShaderNodeFresnel"); fr_.inputs[0].default_value = 1.45; mx = N.new("ShaderNodeMixShader"); q = N.new("ShaderNodeOutputMaterial"); L.new(fr_.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], q.inputs[0])
cur_c = bpy.data.collections.new("LL_curtains"); shut = 100 if SHOT == "A" else 1
def outline(w, h, r, n=8):
    p = []
    for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)): p += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cz + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return p
def window(door, pane, rim, ph):      # a real hole in the painted window of the door, a curtain with folds and a sheet of glass in it; everything turns with the door
    sc.frame_set(shut); bpy.context.view_layer.update(); W = pane.matrix_world; bb = [W @ Vector(q) for q in pane.bound_box]; cen = sum(bb, Vector()) / 8; ax = [W.to_3x3().col[i].normalized() for i in range(3)]; sz = [max((v - cen).dot(a_) for v in bb) for a_ in ax]; i_ = sz.index(min(sz)); n = ax[i_] * (1 if ax[i_].y < 0 else -1); rest = [a_ for k, a_ in enumerate(ax) if k != i_]; wd = max(rest, key=lambda a_: abs(a_.x)); wd = wd * (1 if wd.x > 0 else -1); up = max(rest, key=lambda a_: abs(a_.z)); up = up * (1 if up.z > 0 else -1); w, h = .596, .563
    Fm = Matrix((wd, -n, up)).transposed().to_4x4(); Fm.translation = cen + up * .022 - wd * .004; out = []      # its own frame: x across, y into the van, z up
    def put(name, V_, F_, mat): me = bpy.data.meshes.new(name); me.from_pydata(V_, [], F_); me.materials.append(mat); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.parent = door; o.matrix_parent_inverse = door.matrix_world.inverted(); o.matrix_basis = Fm; return o
    P = outline(w, h, .055); m_ = len(P); cut = put("ACV_cut_window", [(x, -.20, z) for x, z in P] + [(x, .20, z) for x, z in P], [tuple(range(m_))[::-1], tuple(range(m_, 2 * m_))] + [(i, (i + 1) % m_, m_ + (i + 1) % m_, m_ + i) for i in range(m_)], rim.material_slots[0].material); cut.hide_render = True; cut.display_type = "WIRE"
    b = bmesh.new(); b.from_mesh(cut.data); bmesh.ops.recalc_face_normals(b, faces=b.faces[:]); b.to_mesh(cut.data); b.free(); md = door.modifiers.new("win", "BOOLEAN"); md.object = cut; md.operation = "DIFFERENCE"; md.solver = "EXACT"; md.material_mode = "TRANSFER"
    nx, nz = 200, 12; g, F_ = [], []
    for a_ in range(nx + 1):
        for c in range(nz + 1): x = -w / 2 - .02 + (w + .04) * a_ / nx; v_ = c / nz; z = -h / 2 - .02 + (h + .04) * v_; w_ = x * 118 + .9 * math.sin(x * 23 + ph) + .35 * (1 - v_) * math.sin(x * 9 + 2 * ph); g.append((x, .030 + (.0075 + .003 * math.sin(x * 14 + ph)) * (1.15 - .35 * v_) * math.sin(w_), z))
    for a_ in range(nx):
        for c in range(nz): k = a_ * (nz + 1) + c; F_.append((k, k + nz + 1, k + nz + 2, k + 1))
    cu = put("ACV_curtain", g, F_, cl); [setattr(p_, "use_smooth", True) for p_ in cu.data.polygons]; cur_c.objects.link(cu); go_ = put("ACV_window_glass", [(x, .004, z) for x, z in P], [tuple(range(m_))], gm); go_.visible_shadow = False; go_.visible_diffuse = False; pane.hide_render = rim.hide_render = True
if E("LIT", "1"):
    for s_x, ph in (("", 1.0), (".001", 2.4)): pn = bpy.data.objects["ACV_ambulance_doorpane" + s_x]; window(pn.parent, pn, bpy.data.objects["ACV_ambulance_doorrim" + s_x], ph)
    sc.frame_set(1); bpy.context.view_layer.update()
for nm in ("ACV_lantern_tail", "ACV_lantern_tail.001"):      # the glowing squares get round corners
    o = bpy.data.objects[nm]; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.bevel(b, geom=[e for e in b.edges if abs((e.verts[0].co - e.verts[1].co).normalized().x) > .9], offset=.034, segments=8, affect="EDGES", profile=.5); b.to_mesh(o.data); b.free()
    N, L = o.material_slots[0].material.node_tree.nodes, o.material_slots[0].material.node_tree.links; em = N["Emission"]; tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeVectorMath"); mp.operation = "MULTIPLY"; mp.inputs[1].default_value = (0, 20, 20); L.new(tc.outputs["Object"], mp.inputs[0]); ln = N.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L.new(mp.outputs[0], ln.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHERSTEP"; [setattr(mr.inputs[i], "default_value", v) for i, v in ((1, .10), (2, 1.05), (3, E("TAIL", ".62")), (4, .05))]; L.new(ln.outputs["Value"], mr.inputs[0]); gx = N.new("ShaderNodeMix"); gx.data_type = "RGBA"; gx.inputs[6].default_value = (0, 0, 0, 1); gx.inputs[7].default_value = em.inputs[0].default_value; L.new(mr.outputs[0], gx.inputs[0]); L.new(gx.outputs[2], em.inputs[0])      # hot in the middle, dark at the rim (the strength stays keyed)
# ---- the men
PP.LOOKS["gang_dark"] = ((.16, .17, .15), .80, .42, .0, .85); PP.LOOKS["red_soft"] = (*PP.LOOKS["red"][:3], .03, .85)
#       name         model                  height  colour       x (hips)          y                 heading (0 = along the van, - = to the right)  mirror  lean  phase
WHO = [("veerappan", "leader-tall-sitting", 1.80, "red_soft", E("X0", "-.95"), E("Y0", "-1.80"), E("W0", "-44"), False, E("L0", "-5"), 0.0),
       ("a",         "gang-rifle-sitting",  1.70, "gang_dark", E("X1", ".20"), E("Y1", "-1.42"), E("W1", "44"), True, 0, 1.7),
       ("b",         "man-lungi-sitting",   1.68, "gang_dark", E("X2", "-.95"), E("Y2", "-.88"), E("W2", "-46"), False, E("L2", "11"), 3.1),
       ("c",         "man-lungi-sitting",   1.64, "gang_dark", E("X3", "-.40"), E("Y3", "-.02"), E("W3", "-8"), False, 1, 4.4)]
if SHOT == "B":      # the curtains show 2 heads from the side, face to face: only the outline (user, 18:19: "just show the face structure in silhouette")
    WHO = [(*WHO[0][:6], E("BW0", "-92"), *WHO[0][7:]), (*WHO[1][:6], E("BW1", "88"), *WHO[1][7:]), *WHO[2:]]; os.environ.setdefault("F0", "0"); os.environ.setdefault("F1", "0")
FACE = dict(veerappan=E("F0", "48"), a=E("F1", "-34"), b=E("F2", "46"), c=E("F3", "0"))      # all heads look to the front of the van, away from the camera (user, 18:12)
s_ = lambda u: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, u))); bang = lambda f, at, a, d=5.0, w=11.0: a * math.exp(-d * (f - at) / 24) * math.sin(w * (f - at) / 24) if f > at else 0.0
for n, kind, h, lk, x, y, yaw, mir, lean, ph in WHO:
    if not os.path.exists(os.path.join(PP.LIB, kind + ".glb")): log("no model yet:", kind, "-> the leader takes his place"); kind = "leader-tall-sitting"
    f = ST.man("ACV_in_" + n, kind, h, lk, seat=SEAT, coll=col, mirror=mir, turn=FACE[n]); f.location = (x, y, FLOOR); f.rotation_euler = (0, 0, math.radians(yaw)); bpy.context.view_layer.update(); w = f.matrix_world.copy(); f.parent = van; f.matrix_parent_inverse = Matrix.Identity(4); f.matrix_basis = inv @ w
    for fr in range(1, FRAMES + 1, 2):
        le = lean + 1.0 * math.sin(fr / 21 + ph); ti = .8 * math.sin(fr / 29 + 2 * ph); tw = 1.5 * math.sin(fr / 37 + ph); tu = 3 * math.sin(fr / 41 + 1.3 * ph); no = 2 * math.sin(fr / 33 + ph)
        if SHOT == "A":
            if n == "veerappan": u = s_((fr + 4) / 30); le += (1 - u) * 9; tu += 6 * s_((fr - 34) / 26)      # he has just sat down; then he looks up to the front
            if n == "a": p = s_((fr - 44) / 16) * (1 - s_((fr - 80) / 22)); ti += 4 * p; le += 3 * p      # he shifts on the bench while the doors come round
            for at, a_ in ((84, 1.3), (90, 1.7)): le += bang(fr, at, a_); no += bang(fr, at, 1.4 * a_)
        else: p = s_((fr - 9) / 12) * (1 - .7 * s_((fr - 38) / 30)); ti += (5 if mir else 5) * p * (-1 if mir else 1) * -1; le += .8 * math.sin(fr / 5 + ph) * s_((fr - 14) / 20)      # the van starts: they are pressed to the back
        ST.key(f, fr, lean=le, tilt=ti, twist=tw, turn=tu, nod=no)
sc.frame_set(1)
for m in bpy.data.materials:      # a dry night: no wet shine on hair and shoulders
    if m.name.startswith("PPL_") and "_ACV_in_" in m.name:
        for q in m.node_tree.nodes:
            if q.type == "MAP_RANGE" and abs(q.inputs[1].default_value - .66) < 1e-4 and abs(q.inputs[2].default_value - .90) < 1e-4: q.inputs[4].default_value = E("HAIR", ".52") if "veerappan" in m.name else .86
            if q.type == "BSDF_PRINCIPLED": [m.node_tree.links.remove(l) for s in ("Specular IOR Level", "Coat Weight") for l in list(q.inputs[s].links)]; q.inputs["Specular IOR Level"].default_value = E("HSPEC", ".5") if "veerappan" in m.name else .22; [setattr(k.inputs[7], "default_value", (E("HCOL", ".016"), E("HCOL", ".016") * .92, E("HCOL", ".016") * .88, 1)) for k in m.node_tree.nodes if "veerappan" in m.name and k.type == "MIX" and k.data_type == "RGBA" and abs(k.inputs[7].default_value[2] - .0108) < 1e-4]; q.inputs["Coat Weight"].default_value = 0
# ---- the roof lamp would burn his hair white and turn his red to orange: the men get their own, weaker light from the same side; they still throw shadows on walls and curtains
dn = bpy.data.objects["ACV_lantern_domelight"]; DIM = E("DIM", ".50" if SHOT == "A" else ".75")      # user, 18:19: "or dim the light in the ambulance cabin"
for ac in {o.data.animation_data.action for o in (dn,) if o.data.animation_data and o.data.animation_data.action}:
    for fc in curves(ac):
        if fc.data_path == "energy": [setattr(k, "co", (k.co.x, k.co.y * DIM)) or setattr(k.handle_left, "y", k.handle_left.y * DIM) or setattr(k.handle_right, "y", k.handle_right.y * DIM) for k in fc.keyframe_points]; fc.update()
dn.data.energy *= DIM; no_ = bpy.data.collections.new("LL_not-the-men"); only = bpy.data.collections.new("LL_the-men"); red = bpy.data.collections.new("LL_red"); dark = bpy.data.collections.new("LL_dark")
for o in col.objects:
    if o.type == "MESH": no_.objects.link(o); only.objects.link(o); (red if "veerappan" in o.parent.name else dark).objects.link(o)
dn.light_linking.receiver_collection = no_; [setattr(c.light_linking, "link_state", "EXCLUDE") for c in no_.collection_objects]
HV = Vector((WHO[0][4], WHO[0][5], 1.45))
fl = bpy.data.lights.new("ACV_van_fill", "AREA"); fl.size = .9; fl.color = (1.0, .84, .66); fo = bpy.data.objects.new("ACV_van_fill", fl); col.objects.link(fo); fo.parent = van; fo.matrix_parent_inverse = Matrix.Identity(4); fo.matrix_basis = inv @ (Matrix.Translation((-.30, -2.30, 2.05)) @ Vector((0, .8, -1)).to_track_quat("-Z", "Y").to_matrix().to_4x4()); fo.visible_camera = fo.visible_glossy = False; fo.visible_volume_scatter = False; FE = E("FILL", ".5")      # a little light into the black corner under the stretcher, only while the doors are open
for fr, k in (((1, 1), (60, 1), (84, 0)) if SHOT == "A" else ((1, 0),)): fl.energy = FE * k; fl.keyframe_insert("energy", frame=fr)
for nm, at, to, e, size, rc, c_ in (("back_red", (.10, -4.2, 2.35), HV, E("RED", "3.6"), .5, red, (1.0, .84, .78)), ("hair_red", (-1.15, -3.3, 2.75), (HV[0] + .16, HV[1] + .10, 1.86), E("HL", "2.2"), .35, red, (1.0, .90, .80)), ("top_dark", (-.35, -1.5, 2.24), (-.35, -1.2, 1.3), E("DARK", "3.4"), .5, dark, (1.0, .76, .52)), ("rim", (-.35, .30, 2.15), (-.40, -1.4, 1.6), E("RIM", "1.1"), .6, dark, (1.0, .74, .48))):
    l = bpy.data.lights.new("ACV_men_" + nm, "AREA"); l.energy = e; l.size = size; l.color = c_; o = bpy.data.objects.new("ACV_men_" + nm, l); col.objects.link(o); o.parent = van; o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_basis = inv @ (Matrix.Translation(at) @ (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_matrix().to_4x4()); o.light_linking.receiver_collection = rc; o.light_linking.blocker_collection = only; o.visible_camera = o.visible_glossy = False; o.visible_volume_scatter = False
    if nm in ("back_red", "hair_red"):      # these stand behind the van: they go out while the doors fall shut
        for fr, k in (((1, 1), (62, 1), (90, 0)) if SHOT == "A" else ((1, 0),)): l.energy = e * k; l.keyframe_insert("energy", frame=fr)
# ---- a weak lamp from the front of the van, only for the curtains: their shapes stand on the cloth, a head, a shoulder, the barrel of a rifle
if E("LIT", "1"):
    l = bpy.data.lights.new("ACV_curtain_sun", "SUN"); l.angle = math.radians(E("SOFT", "3" if SHOT == "A" else "1.1")); l.color = (1.0, .72, .42); o = bpy.data.objects.new("ACV_curtain_sun", l); col.objects.link(o); o.rotation_euler = Vector((0, -1, -.05)).to_track_quat("-Z", "Y").to_euler(); two = bpy.data.collections.new("LL_two-heads"); [two.objects.link(q) for q in only.objects if SHOT == "A" or q.parent.name in ("ACV_in_veerappan", "ACV_in_a")]; o.light_linking.receiver_collection = cur_c; o.light_linking.blocker_collection = two; on = E("CURT", ".5" if SHOT == "A" else ".74")
    for fr, k in (((1, 0), (84, 0), (92, 1)) if SHOT == "A" else ((1, 1),)): l.energy = on * k; l.keyframe_insert("energy", frame=fr)
# ---- headlamps: warm, seen only as light on the way and the trees before it. The van stands black against them
for i, x in enumerate((-.88, .18)):
    l = bpy.data.lights.new(f"ACV_headlamp_{i}", "SPOT"); l.color = (1.0, .74, .44); l.spot_size = math.radians(62); l.spot_blend = .7; l.shadow_soft_size = .05; o = bpy.data.objects.new(f"ACV_headlamp_{i}", l); col.objects.link(o); o.parent = van; o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_basis = inv @ (Matrix.Translation((x, 2.66, .98)) @ Vector((0, 1, -.06)).to_track_quat("-Z", "Y").to_matrix().to_4x4()); o.visible_camera = False; on = E("HEAD", "1500")
    for fr, k in (((1, 0), (99, 0), (100, .5), (102, .35), (105, 1)) if SHOT == "A" else ((1, 1),)): l.energy = on * k; l.keyframe_insert("energy", frame=fr)
# ---- the cameras
t = lambda fr: (fr - 1) / (FRAMES - 1)
if SHOT == "A":
    L_ = E("LENS", "35"); cx, cy, cz = E("CX", ".22"), E("CY", "-5.1"), E("CZ", "1.60"); ex, ey, ez = E("EX", "1.35"), E("EY", "-11.0"), E("EZ", "1.74"); go = lambda fr: MV.ease((fr - 1) / 120, .30) if fr < 121 else 1.0; keys = [(0, (cx, cy, cz), (E("LX", "-.40"), -1.5, 1.40), (-.6, -1.6, 1.4), 0, L_), (.5, ((cx + ex) / 2 - .25, (cy + ey) / 2, (cz + ez) / 2), (E("LX", "-.40"), -1.5, 1.38), (-.6, -1.8, 1.4), 0, L_), (1, (ex, ey, ez), (E("LX2", "-.30"), -1.5, E("LZ", "1.42")), (-.4, -2.5, 1.4), 0, L_)]; MV.path(FRAMES, keys, fstop=E("FST", "2.8"), clip=.02, at=go)
else:
    vp = {}
    for fr in range(1, FRAMES + 1): sc.frame_set(fr); vp[fr] = van.matrix_world.translation.copy()
    pts = [(1, .12, -6.35, 1.22, 35), (8, .12, -6.31, 1.22, 35), (24, .09, -5.45, 1.20, 36), (40, .04, -4.0, 1.18, 38.5), (56, 0, -2.55, 1.16, 41), (72, .02, -1.45, 1.15, 43), (90, .06, -.80, 1.14, 44), (108, .09, -.50, 1.14, 44.6), (132, .10, -.40, 1.14, 45)]; keys = []
    for fr, x, y, z, L_ in pts: q = vp[fr]; keys.append((t(fr), (x, y + E("DY", "0"), z), (q.x * .82 - .05, q.y - 2.4, 1.38 - .10 * s_((fr - 60) / 60)), (q.x, q.y - 2.5, 1.3), 0, L_))
    MV.path(FRAMES, keys, fstop=E("FST", "2.8"), clip=.02, at=t); [log(fr, "van", round(vp[fr].y, 2), "from the lens to its doors", round(vp[fr].y - 2.5 - k[1][1], 2)) for (fr, *_), k in zip(pts, keys)]
if SHOT == "B":      # the van drives through the mist: 1 flat sheet closed behind it in 1 picture (a jump at 49 and 61). Now each sheet is 10 to 12 thin ones behind each other, together as thick
    for i, (y0, y1, n) in {2: (-2.35, -.55, 10), 3: (-.55, 1.55, 12), 4: (1.55, 4.3, 12), 5: (4.3, 7.7, 10)}.items():
        o = bpy.data.objects[f"ACV_mist_low{i}"]; a = o.pass_index * .01; m = o.data.materials[0].copy(); m.node_tree.nodes["Math.004"].inputs[1].default_value *= (1 - (1 - a) ** (1 / n)) / a; me = o.data.copy(); me.materials[0] = m; y = o.data.vertices[0].co.y; base = o.location.y
        for k in range(n):
            c = o if k == 0 else o.copy(); c.data = me; c.location.y = base + y0 + (k + .5) * (y1 - y0) / n - y
            if k: c.name = f"ACV_mist_low{i}_{k}"; o.users_collection[0].objects.link(c)
    sc.cycles.transparent_max_bounces = max(96, sc.cycles.transparent_max_bounces)
sc.frame_start, sc.frame_end = 1, FRAMES; sc.render.engine = "CYCLES"; sc.cycles.samples = SMP; sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.resolution_percentage = 100; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in p.devices]; sc.cycles.device = "CPU" if os.environ.get("CPU") else "GPU"; sc.cycles.use_denoising = True; sc.render.use_motion_blur = False; sc.render.use_persistent_data = True; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"; sc.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=OUTB, compress=True)
for f in FR: sc.frame_set(f); sc.render.filepath = STILL if len(FR) == 1 else STILL.replace(".png", f"_{f}.png"); bpy.ops.render.render(write_still=True); log("RENDERED", sc.render.filepath)
