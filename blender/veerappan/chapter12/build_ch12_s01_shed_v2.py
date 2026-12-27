"""CH12 S01, S02: the shed with the van (Mac, 27 Dec 2026). At night, mist outside the open door, 1 warm lamp over the van. Nobody, no logo, no hospital name, nothing red, no holes in the van. Env SHOT:
  S01 the camera slides along behind a rack of upright boards and hanging tools. Each time a board passes the lens, 1 more thing is in the van: bed, stretcher, oxygen cylinder, glucose bottles
  S02 along the van's plain side, past the paint tin and its brush; the 5 letters paint themselves, 1 after the other; at the end the whole word stands there
  SHOT=S01 FB1_RES=1920x1080 blender -b --factory-startup -y --python build_ch12_s01_shed_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); SHOT = os.environ.get("SHOT", "S01"); os.environ.setdefault("FB1_FRAMES", {"S01": "408", "S02": "336"}[SHOT]); sys.path[:0] = [HERE, os.path.join(VEER, "chapter7"), os.path.join(VEER, "chapter3")]
import ch03_common as Q, ch03_yard as Y, ch03_trees as T
from ch03_common import *
import ch07_cam as MV, van12 as VN
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[shed]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d)); rn = random.Random(9); random.seed(9); C.reset(); M = P.materials(); FRAMES = int(os.environ["FB1_FRAMES"]); ONE = SHOT == "S01"
# ---------------------------------------------------------------- the shed: concrete floor, tin walls on posts, a wide open door behind the van
flo = photo_grey("ACV_shed_floor", "concrete_wall_006", "#2c302e", "#666c67", (.35, .72), .35, nstr=.35); post = Y.grain_wood("ACV_shed_wood", "#26231d", "#6a6151", "z", rough=(.6, .85), fine=45, long_=1.6)
tin = grain(solid("ACV_shed_tin", "#666d6a", .48, metal=.35), 60, .25, .0006); stain(tin, streak=.5)
C.box("ACV_shed_floor", (0, 1, -.05), (13, 22, .10), flo, 0)
def tinwall(name, p0, p1, z0, z1):
    a, b = Vector((*p0, 0)), Vector((*p1, 0)); d = b - a; n = max(8, int(d.length / .0127)); u = d.normalized(); nrm = Vector((-u.y, u.x, 0)); V_, F_ = [], []
    for i in range(n + 1):
        q = a + d * i / n + nrm * .010 * math.sin(2 * math.pi * i / 6)
        V_ += [(q.x, q.y, z0), (q.x, q.y, z1)]
    F_ = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]; return K.mesh(name, V_, F_, [tin])
YB = 4.6; DOOR = 2.15
tinwall("ACV_shed_w1", (-6, YB), (-DOOR, YB), 0, 4.4); tinwall("ACV_shed_w2", (DOOR, YB), (6, YB), 0, 4.4); tinwall("ACV_shed_w3", (-DOOR, YB), (DOOR, YB), 3.35, 4.4); tinwall("ACV_shed_w4", (-6, -10), (-6, YB), 0, 4.4); tinwall("ACV_shed_w5", (6, YB), (6, -10), 0, 4.4)
for x in (-6, -DOOR, DOOR, 6): C.box("ACV_shed_post", (x, YB - .08, 2.2), (.13, .13, 4.4), post, .008)
for y in (.6, -3.6):
    for x in (-5.9, 5.9): C.box("ACV_shed_post", (x, y, 2.2), (.13, .13, 4.4), post, .008)
    C.box("ACV_shed_beam", (0, y, 4.32), (12, .12, .18), post, .008)
C.box("ACV_shed_beam", (0, YB - .09, 3.35), (2 * DOOR + .2, .11, .16), post, .008); C.box("ACV_shed_roof", (0, -2.7, 4.45), (12.4, 15, .05), tin, 0)
# ---------------------------------------------------------------- outside: earth, big trees as shapes in the mist
dirt = grain(solid("ACV_shed_dirt", "#38423f", .95), 30, .4, .004)
C.box("ACV_shed_yard", (0, 60, -.08), (160, 98, .10), dirt, 0); TP = C.tree_protos(); q_ = random.Random(5); tr = [(-4.6, 17, -.2, 0, 11), (4.4, 21, -.2, 1, 12), (.4, 30, -.2, 2, 12)]
while len(tr) < 26:
    y = 24 + 50 * q_.random(); x = q_.uniform(-.8, .8) * y
    if all(math.hypot(x - a, y - b) > 5 for a, b, *_ in tr): tr.append((x, y, -.2, q_.choice((0, 1, 2)), q_.uniform(9, 13)))
T.FADE = True; LF = T.tidy(TP); T.plant("ACV_shed_trees", LF, [(x, y, k, s) for x, y, z, k, s in tr], lambda x, y: -.03, .3, .03, seed=3); log("shed")
# ---------------------------------------------------------------- the van stands with its back to us (its x = the world's y)
v = VN.van(M, dome=E("DOME", "3.0")); R_ = v["root"]; R_.rotation_euler.z = math.radians(90); VN.doors(v, .93 if ONE else 0.0, .97 if ONE else 0.0); bpy.context.view_layer.update(); W = lambda x, y, z: Vector((-y, x, z)); log("van")
# ---------------------------------------------------------------- the lamp: an enamel shade on a wire, over the back doors
LX, LY, LZ = (.18, -4.1, 3.05) if ONE else (-3.7, -.9, 2.95)
sh = grain(solid("ACV_lamp_shade", "#3d4543", .4), 80, .1, .0003); shi = solid("ACV_lamp_shade_in", "#cfd0c6", .5); s_ = P.lathe("ACV_lamp_shade", [(.028, .13), (.035, .10), (.07, .075), (.175, .0), (.182, -.012)], sh, (LX, LY, LZ), 48); so = s_.modifiers.new("t", "SOLIDIFY"); so.thickness = .003; s_.data.materials.append(shi); so.material_offset = 1
C.cyl("ACV_lamp_wire", (LX, LY, LZ + .12), (LX, LY, 4.4), .0035, sh, 8); C.cyl("ACV_lamp_cap", (LX, LY, LZ + .05), (LX, LY, LZ + .14), .022, sh, 20); bu = Y.ell("ACV_lantern_bulb", (LX, LY, LZ - .005), (.030, .030, .040), emit("ACV_lantern_bulb", "#ffc27a", E("BULB", "26"))); bu.visible_shadow = False
ld = bpy.data.lights.new("ACV_lantern_lamp", "SPOT"); ld.energy = E("LAMP", "430" if ONE else "420"); ld.color = (1.0, .66, .36); ld.spot_size = math.radians(152); ld.spot_blend = .55; ld.shadow_soft_size = .035; lo = bpy.data.objects.new("ACV_lantern_lamp", ld); C.col().objects.link(lo); lo.location = (LX, LY, LZ - .02)
if ONE:
    # -------------------------------------------------------- the move first: the boards go exactly where they cover the thing that comes next
    LK = (.0, -2.2, 1.34); keys = [(0, (2.55, -7.85, 1.62), (.25, -2.2, 1.30), (0, -2.4, 1.3), 0, 36), (.5, (.92, -8.20, 1.66), (.02, -2.0, 1.33), (0, -2.0, 1.3), 0, 37), (1, (-1.02, -7.30, 1.74), (.05, -1.4, 1.42), (.0, -1.5, 1.3), 0, 37)]
    cam = MV.path(FRAMES, keys, fstop=4.0, a=.13, even=E("EVEN", "1")); sc = bpy.context.scene; YR = -6.62; I = v["items"]
    who = [("bed", 104, W(-1.3, .54, 1.02)), ("stretcher", 178, W(-1.75, -.16, 1.10)), ("oxygen", 252, W(-.30, -.52, 1.25)), ("bottles", 318, W(-1.5, .30, 1.98))]; wd = grain(Y.grain_wood("ACV_rack_board", "#1d1a16", "#4d463b", "z", rough=(.6, .85), fine=60, long_=1.2), 300, .1, .0004); xs = []
    for n_, f_, q in who:
        sc.frame_set(f_); p = cam.matrix_world.translation.copy(); t = (YR - p.y) / (q.y - p.y); x = p.x + (q.x - p.x) * t; b_w = .24; xs.append(x); C.box("ACV_rack_board", (x, YR, 1.5), (b_w, .035, 3.0), wd, .006)
        for o in I[n_]:
            for k, h in ((1, True), (f_ - 1, True), (f_, False)): o.hide_render = h; o.keyframe_insert("hide_render", frame=k)
        log("board", n_, f_, round(x, 2), "distance", round(YR - p.y, 2))
    # -------------------------------------------------------- the rack between the boards: a rail with tools, a shelf with 3 tins
    x0, x1 = min(xs) - .02, max(xs) + 2.0; C.box("ACV_rack_rail", ((x0 + x1) / 2, YR - .01, 2.02), (x1 - x0, .03, .06), wd, .005); C.box("ACV_rack_shelf", ((x0 + x1) / 2, YR + .02, 1.17), (x1 - x0, .20, .028), wd, .004); irn = grain(solid("ACV_tool_iron", "#4a5150", .42, metal=.8), 200, .2, .0004); hdl = Y.grain_wood("ACV_tool_handle", "#2c241a", "#6e5c44", "z", rough=(.4, .6), fine=30, long_=2)
    def spanner(x, L):
        o = [C.box("ACV_tool_spanner", (x, YR - .03, 1.98 - L / 2), (.017 + L * .02, .008, L - .05), irn, .003)]
        o.append(K.tube("ACV_tool_jaw", [(x + .017 * math.cos(g), YR - .03, 1.968 + .017 * math.sin(g)) for g in np.linspace(.0, 2 * math.pi, 20)[:-1]], .0070, irn, 3, True)); r = .017 + L * .03; zc = 1.98 - L + .008      # the open jaw at the bottom: 2 thick prongs, a wide slot
        bm = bmesh.new(); pr = [(-.45, .55), (-1.0, .1), (-1.0, -.75), (-.72, -1.15), (-.46, -1.0), (-.46, -.15), (.46, -.15), (.46, -1.0), (.72, -1.15), (1.0, -.75), (1.0, .1), (.45, .55)]; bm.faces.new([bm.verts.new((x + a * r, YR - .026, zc + b * r)) for a, b in pr]); j = FB.new_obj("ACV_tool_jaw", bm, [irn]); m = j.modifiers.new("t", "SOLIDIFY"); m.thickness = .009; o.append(j)
        return o
    def hammer(x): C.cyl("ACV_tool_hammer", (x, YR - .035, 1.62), (x, YR - .035, 1.965), .013, hdl, 14); C.box("ACV_tool_hammerhead", (x, YR - .035, 1.95), (.115, .030, .032), irn, .006)
    def saw(x):
        bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x + a, YR - .03, z_)) for a, z_ in ((-.055, 1.84), (.055, 1.84), (.020, 1.38), (-.055, 1.38))]); o = FB.new_obj("ACV_tool_saw", bm, [irn]); m = o.modifiers.new("t", "SOLIDIFY"); m.thickness = .0014; C.box("ACV_tool_sawgrip", (x, YR - .03, 1.90), (.105, .022, .13), hdl, .012)
    gap = sorted(xs + [x1]); tools = [lambda x: [spanner(x - .15 + i * .062, .17 + .035 * i) for i in range(5)], lambda x: (hammer(x - .10), saw(x + .10)), lambda x: [spanner(x - .09 + i * .07, .30 - .045 * i) for i in range(3)], lambda x: (saw(x - .12), hammer(x + .12)), ]
    for a, b, T_ in zip(gap, gap[1:], tools): T_((a + b) / 2)
    for x, r, h in ((gap[1] + .25, .050, .12), (gap[2] + .27, .062, .10), (gap[3] + .45, .055, .14), (gap[3] + .62, .040, .09)): P.lathe("ACV_rack_tin", [(0, 0), (r, 0), (r, h), (r * .86, h + .004), (r * .86, h - .004), (0, h - .004)], irn, (x, YR + .02, 1.184), 36)
else:
    # -------------------------------------------------------- SELAM, painted by hand on the plain side below the windows (the van's left side = the world's -x)
    HW = v["root"] and .979; f_ = bpy.data.fonts.load("/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf"); SZ = .56; X0 = .52; ZB = 1.068; pen = X0; T0 = [44, 84, 124, 164, 204]; DUR = 34
    for i, ch in enumerate("SELAM"):
        cu = bpy.data.curves.new("ACV_letter", "FONT"); cu.body = ch; cu.font = f_; cu.size = SZ; cu.resolution_u = 24; tmp = bpy.data.objects.new("ACV_letter", cu); C.col().objects.link(tmp); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get())); xs = [q.co.x for q in me.vertices]; w = max(xs) - min(xs); x0 = min(xs); bpy.data.objects.remove(tmp)
        for q in me.vertices: q.co.x -= x0
        o = bpy.data.objects.new(f"ACV_letter_{ch}", me); C.col().objects.link(o); o.parent = R_; o.rotation_euler = (math.radians(90), 0, math.radians(180)); o.location = (pen, HW + .0050, ZB); pen -= w + .085; o.visible_shadow = False
        m = bpy.data.materials.new(f"ACV_letterpaint_{i}"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; B = N["Principled BSDF"]; B.inputs["Base Color"].default_value = (*lin("#27343a"), 1); B.inputs["Roughness"].default_value = .34; out = next(q for q in N if q.type == "OUTPUT_MATERIAL")
        # the brush: slanted strokes from left to right, their front edge torn; wet first, dry later
        tc = N.new("ShaderNodeTexCoord"); se = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], se.inputs[0]); val = N.new("ShaderNodeValue"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (6, 70, 1); L.new(tc.outputs["Object"], mp.inputs[0]); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 5; L.new(mp.outputs[0], nz.inputs["Vector"])
        def ma(op, a, b):
            n_ = N.new("ShaderNodeMath"); n_.operation = op
            for k, q in enumerate((a, b)):
                if isinstance(q, (int, float)): n_.inputs[k].default_value = q
                else: L.new(q, n_.inputs[k])
            return n_.outputs[0]
        fr = ma("ADD", ma("ADD", se.outputs[0], ma("MULTIPLY", se.outputs[1], -.22)), ma("MULTIPLY", ma("SUBTRACT", nz.outputs["Fac"], .5), .16)); vis = ma("LESS_THAN", fr, val.outputs[0]); thin = ma("GREATER_THAN", nz.outputs["Fac"], -1)      # v2: no dry gaps, they looked like damage at full size
        al = ma("MULTIPLY", vis, thin)
        tr_ = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); L.new(al, mx.inputs[0]); L.new(tr_.outputs[0], mx.inputs[1]); L.new(B.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .3; bp.inputs["Distance"].default_value = .0006; L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], B.inputs["Normal"])
        for k in range(DUR + 1): u = k / DUR; val.outputs[0].default_value = -.25 + (w + .50) * (u + .035 * math.sin(u * 4 * math.pi)); val.outputs[0].keyframe_insert("default_value", frame=T0[i] + k)
        me.materials.clear(); me.materials.append(m)
        for f in range(1, FRAMES + 1, 6): B.inputs["Roughness"].default_value = .10 + .28 * min(1, max(0, (f - T0[i]) / 130)); B.inputs["Roughness"].keyframe_insert("default_value", frame=f)
    log("letters end at", round(pen, 2))
    # -------------------------------------------------------- near the lens: a stool with the paint tin, its brush across it
    SX, SY, SZt = -1.86, 1.12, 1.03; C.box("ACV_stool_top", (SX, SY, SZt - .018), (.36, .30, .035), post, .006); [C.cyl("ACV_stool_leg", (SX + a * .13, SY + b * .10, SZt - .03), (SX + a * .19, SY + b * .15, 0), .016, post, 12) for a in (-1, 1) for b in (-1, 1)]
    irn = grain(solid("ACV_tin_iron", "#6b7270", .35, metal=.8), 200, .15, .0003); pnt = solid("ACV_tin_paint", "#27343a", .06); P.lathe("ACV_tin", [(0, 0), (.055, 0), (.055, .120), (.058, .123), (.055, .126), (.051, .123), (.051, .02), (0, .02)], irn, (SX, SY, SZt), 48); C.cyl("ACV_tin_paint", (SX, SY, SZt + .04), (SX, SY, SZt + .108), .0508, pnt, 48)
    K.tube("ACV_brush_handle", [(SX - .10, SY - .02, SZt + .131), (SX - .02, SY - .004, SZt + .1325), (SX + .05, SY + .010, SZt + .130)], .0062, post, 6, kind="POLY"); C.box("ACV_brush_ferrule", (SX + .069, SY + .0135, SZt + .1305), (.038, .030, .011), irn, .003, math.radians(11)); C.box("ACV_brush_hair", (SX + .107, SY + .021, SZt + .1300), (.044, .031, .010), pnt, .004, math.radians(11))
    # the move: past the tin, along the side while the letters come, then back and square: the whole word. the van's side is at x = -.979
    MID = (.50 + pen + .085) / 2; MV.path(FRAMES, [(0, (-2.16, 1.52, 1.30), (-1.50, .72, 1.18), (-1.86, 1.12, 1.12), 0, 40), (.30, (-2.10, .92, 1.33), (-.98, .22, 1.24), (-.98, .30, 1.25), 0, 34), (.68, (-2.30, -.35, 1.36), (-.98, -.62, 1.27), (-.98, -.6, 1.26), 0, 32), (1, (-3.02, MID + .06, 1.40), (-.98, MID, 1.285), (-.98, MID, 1.27), 0, 34)], fstop=2.8, a=.20, even=E("EVEN", "1")); sc = bpy.context.scene
RC.recolour(subjects=["ACV_ambulance"], warm=["ACV_lantern"], warm_emit=["ACV_lantern"], subject_sat=.18, sat=.14, keep=["ACV_lantern", "ACV_van_glass", "ACV_letterpaint"]); P.grey_leaves(.2, .95); ld.color = (1.0, .77, .53); v["dome"].color = (1.0, .74, .46)
for m in bpy.data.materials:
    if m.node_tree and m.name.startswith(("ACV_shed", "ACV_rack", "ACV_tool_handle", "ACV_van_canvas", "ACV_van_mattress")):
        for q in m.node_tree.nodes:
            if q.type == "BSDF_PRINCIPLED": q.inputs["Coat Weight"].default_value = 0
SK = E("SKY", ".40"); Q.sky((.10, .165, .17), (.20, .29, .29), SK, .4); Q.air([m for m in bpy.data.materials if m.name.startswith("ACV_shed_dirt")], 24, 84, .95, (.185, .27, .27), SK); Q.air([m for m in bpy.data.materials if m.name.startswith(("ACV_leaf", "ACV_trunk", "ACV_foot", "ACV_bark"))], 24, 84, .95, (.185, .27, .27), SK)
dl = P.area("ACV_doorlight", (0, YB + .3, 1.7), (0, 0, 1.0), (2 * DOOR, 3.3), E("DOORL", "150"), (.55, .78, .80)); dl.visible_camera = False; fl_ = P.area("ACV_fill", (-3.5, -9.0, 3.6), (0, -2, 1), (5, 3), E("FILL", "300"), (.55, .78, .80)); fl_.visible_camera = False; fl_.visible_glossy = False
sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; sc.cycles.transparent_max_bounces = 16; sc.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "1", E("EXP", ".5"), log)
