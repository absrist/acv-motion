"""CH09 S04b: the 6 cassettes (PC, 27 Dec 2026). User, 27 Dec, 19:22: "consider how I might ask you to change things. So you do them early." Until now the single cassette of Chapter I lay under all 3 lines.
  SHOT=SIX    163.3-168.3  "Then it's cassettes again. 6 this time."                    starts on 1 cassette, the view of Chapter I ("again"); back and up: 5 more lamps go on, one after another
  SHOT=FOUR   177.1-184.9  "4 of them ask for Kolathur Mani. He'd helped bring ..."      a slide along the row; the 2 outer lamps go down, 4 stay
  SHOT=SIXTH  262.1-274.0  "Sunday, 8 December. The 6th cassette. / The police fired..." the row in the dark; the focus comes along it to the 6th, its lamp goes on, then half an arc around it
Same table, window and light as Chapter I's cassette (chapter1/cassette_v1.blend). 1 lamp = 1 cassette. No number and no word on them: nobody has said which 4 it was. 1 second spare at both ends.
  SHOT=SIX FB1_RES=1920x1080 blender -b --factory-startup -y --python build_ch09_s04b_six-cassettes_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); SHOT = os.environ.get("SHOT", "SIX"); FRAMES = {"SIX": 168, "FOUR": 234, "SIXTH": 336}[SHOT]; os.environ["FB1_FRAMES"] = str(FRAMES)
sys.path[:0] = [os.path.join(VEER, p) for p in ("flashback", "chapter2", "chapter3", "chapter7", "ambulance")] + [os.path.dirname(VEER) + "/_kit", os.path.join(os.path.dirname(os.path.dirname(VEER)), "_kit")]
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index("--") + 1:]; log = lambda *a: print("[six]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d))
bpy.ops.wm.open_mainfile(filepath=os.path.join(VEER, "chapter1", "cassette_v1.blend"))
import ch03_common as Q, ch07_cam as MV
C = Q.C
sc = bpy.context.scene; r = np.random.default_rng(6); w, h = (int(q) for q in os.environ.get("FB1_RES", "1920x1080").split("x")); sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100; sc.render.fps = 24; sc.frame_start, sc.frame_end = 1, FRAMES
D = bpy.data; root = D.objects["Cassette"]; TOP = .75; parts = [o for o in D.objects if o.parent is root]
for n in ("Bulb_on_cassette", "Bulb_light", "Bulb_globe", "Bulb", "Bulb_wire", "Rim_gloss"): D.objects.remove(D.objects[n], do_unlink=True)
lin = lambda x: tuple(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in (int(x[i:i + 2], 16) / 255 for i in (1, 3, 5)))
def mat(name, hx, rough, coat=0): m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*lin(hx), 1); b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat; return m
# ---------------------------------------------------------------- the cassette, seen close: ruled lines and the A of side A on the label, fine grain on the plastic, a slot in every screw
ink = mat("ACV_label_ink", "#6f7370", .7); CT = .0087
def slab(name, x, y, z, sx, sy, sz, m): me = D.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v, "co", Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))) for v in bm.verts]; bm.to_mesh(me); bm.free(); me.materials.append(m); o = D.objects.new(name, me); sc.collection.objects.link(o); o.location = (x, y, z); o.parent = root; parts.append(o); return o
for k, y in enumerate((.0125, .0180, .0235)): slab(f"Cas_line_{k}", .006, y, CT + .00026, .070, .00028, .00006, ink)
cu = D.curves.new("Cas_A", "FONT"); cu.body = "A"; cu.size = .0088; cu.align_x = "CENTER"; cu.align_y = "CENTER"; fp = os.path.join(os.path.dirname(os.path.dirname(VEER)), "_kit", "look-v1", "fonts")
ft = next((os.path.join(fp, f) for f in (os.listdir(fp) if os.path.isdir(fp) else ()) if "Plex" in f and "Bold" in f and f.endswith(".ttf")), None)
if ft: cu.font = D.fonts.load(ft)
to = D.objects.new("Cas_A_t", cu); sc.collection.objects.link(to); bpy.context.view_layer.update(); me = D.meshes.new_from_object(to.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(to); me.materials.clear(); me.materials.append(ink); o = D.objects.new("Cas_A", me); sc.collection.objects.link(o); o.location = (-.0365, .0180, CT + .00030); o.parent = root; parts.append(o)
for s_ in [p for p in parts if p.name.startswith("Cas_screw")]: q = slab("Cas_slot", s_.location.x, s_.location.y, CT + .00034, .0024, .00034, .00004, D.materials["ACV_dark_hole"]); q.rotation_euler.z = float(r.uniform(0, 3))
for n, sc_, am, bu in (("ACV_cassette_shell", 5200, .035, .00003), ("ACV_cassette_label", 3000, .05, .00004), ("ACV_table_wood", 900, .30, .0003)):      # small life in the surfaces; the wood scan alone is too soft this close
    m = D.materials[n]; N, L = m.node_tree.nodes, m.node_tree.links; B = next(x for x in N if x.type == "BSDF_PRINCIPLED"); tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = sc_; nz.inputs["Detail"].default_value = 3; L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], nz.inputs["Vector"]); bp = N.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = bu; bp.inputs["Strength"].default_value = .6; L.new(nz.outputs[0], bp.inputs["Height"])
    if n == "ACV_table_wood": mp.inputs["Scale"].default_value = (.06, 1, 1)      # the fibres run along the boards
    if B.inputs["Normal"].links: L.new(B.inputs["Normal"].links[0].from_socket, bp.inputs["Normal"])
    L.new(bp.outputs[0], B.inputs["Normal"]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = .3; mr.inputs[2].default_value = .7; mr.inputs[3].default_value = 1 - am; mr.inputs[4].default_value = 1; L.new(nz.outputs[0], mr.inputs[0]); bc = B.inputs["Base Color"]
    if bc.links: L.new(bc.links[0].from_socket, mx.inputs[6])
    else: mx.inputs[6].default_value = bc.default_value
    L.new(mr.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], bc)
sh = next(x for x in D.materials["ACV_cassette_shell"].node_tree.nodes if x.type == "BSDF_PRINCIPLED"); sh.inputs["Roughness"].default_value = .30; sh.inputs["Coat Weight"].default_value = E("COAT", ".55"); sh.inputs["Coat Roughness"].default_value = .10
# ---------------------------------------------------------------- 6 of them in a row, put down by hand
STEP = .168; X0 = -.42; pos = [(X0 + STEP * k + float(r.normal(0, .006)), -.05 + float(r.normal(0, .010)), math.radians(-6 + float(r.normal(0, 7)))) for k in range(6)]; root.location = (pos[0][0], pos[0][1], TOP); root.rotation_euler = (0, 0, pos[0][2]); rec = D.collections.new("ACV_six"); [rec.objects.link(p) for p in parts]; own = [[*parts]]
for k in range(1, 6):
    e = D.objects.new(f"Cassette_{k + 1}", None); sc.collection.objects.link(e); e.location = (pos[k][0], pos[k][1], TOP); e.rotation_euler = (0, 0, pos[k][2]); own.append([])
    for p in parts: q = p.copy(); sc.collection.objects.link(q); q.parent = e; q.matrix_parent_inverse = p.matrix_parent_inverse.copy(); rec.objects.link(q); own[k].append(q)
    left = 1 - float(r.uniform(0, 1))      # how far each tape is wound
    for q in own[k]:
        if q.name.startswith("Cas_tape_"): f_ = (.72 + .42 * left) if "_-1" in q.name else (1.30 - .42 * left); q.scale = (f_, f_, 1)
# ---------------------------------------------------------------- light: teal moon through the window, a thin cyan edge on every cassette, 1 warm lamp for each
KEY, KC = E("KEY", "10"), (1.0, .80, .50)
def lamp(name, ty, loc, en, colour, to): l = D.lights.new(name, ty); l.energy = en; l.color = colour; o = D.objects.new(name, l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; return o
rim = lamp("ACV_light_rim", "AREA", (0, .42, TOP + .15), E("RIM", ".4" if SHOT == "SIXTH" else ".8"), (.42, 1.0, .90), (0, -.05, TOP)); rim.data.shape = "RECTANGLE"; rim.data.size = 1.3; rim.data.size_y = .035; rim.light_linking.receiver_collection = rec
ON = {"SIX": [-99] + [50 + 8 * k for k in range(5)], "FOUR": [-99] * 6, "SIXTH": [None] * 5 + [70]}[SHOT]; OFF = {"FOUR": {0: 44, 5: 52}}.get(SHOT, {}); SS = lambda x: float(np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1)))
for k, (x, y, a) in enumerate(pos):
    if ON[k] is None: continue
    l = lamp(f"ACV_light_key{k}", "SPOT", (x - .10, y - .06, TOP + .46), 0, KC, (x, y, TOP)); l.data.spot_size = math.radians(E("CONE", "27")); l.data.spot_blend = 1; l.data.shadow_soft_size = .012
    for f in range(1, FRAMES + 1): v = SS((f - ON[k]) / 7) * (1 - .985 * SS((f - OFF.get(k, 9999)) / 20)); l.data.energy = KEY * v; l.data.keyframe_insert("energy", frame=f)
DX = {"SIX": .30, "FOUR": -1.45, "SIXTH": -1.05}[SHOT]      # the window (rain, moon) stands where this shot looks
for o in D.objects:
    if o.name.startswith(("Win_", "Rain_", "Night_", "Moon_", "Back_wall")): o.location.x += DX
rn_ = D.materials["ACV_rain_streaks"].node_tree.nodes      # the rain on the glass is only a soft teal shimmer
for n in rn_:
    if n.type == "VALTORGB": n.color_ramp.elements[0].position, n.color_ramp.elements[1].position = .34, 1.0
    if n.type == "EMISSION": n.inputs["Strength"].default_value = .55
    if n.type == "MAPPING": n.inputs["Scale"].default_value[0] = 26
mo = D.objects["Moon_window"]; mo.data.energy = E("MOON", "34"); mo.rotation_euler.z -= math.radians(12) if DX > 0 else math.radians(-24); ex = D.collections.new("ACV_not_the_six"); [ex.objects.link(o) for o in rec.objects]
for q in ex.collection_objects: q.light_linking.link_state = "EXCLUDE"
mo.light_linking.receiver_collection = ex; m2 = D.objects.new("ACV_light_moon2", mo.data.copy()); sc.collection.objects.link(m2); m2.matrix_world = mo.matrix_world.copy(); m2.location, m2.rotation_euler = mo.location, mo.rotation_euler; m2.visible_camera = False; m2.data.energy = E("MOON2", "2.4" if SHOT == "SIXTH" else "3.2"); m2.light_linking.receiver_collection = rec
D.worlds[0].node_tree.nodes["Background"].inputs[1].default_value = E("WORLD", "1.0")
# ---------------------------------------------------------------- camera
P = lambda k, dx=0, dy=0, dz=0: (pos[k][0] + dx, pos[k][1] + dy, TOP + dz)
if SHOT == "SIX": keys = [(0, P(0, -.10, -.36, .150), P(0, .055, 0, .022), P(0, 0, -.01, .008), 0, 50), (.5, (-.70, -.53, TOP + .20), (-.17, -.02, TOP + .040), P(1), 0, 47), (1, (-.88, -.66, TOP + .27), (-.03, .0, TOP + .062), P(2), 0, 44)]; kw = dict(fstop=E("FST", "5.6"), a=.12, even=1)
elif SHOT == "FOUR": keys = [(0, (.84, -.70, TOP + .33), (.045, -.01, TOP + .055), P(3), 0, 43), (1, (.62, -.85, TOP + .30), (.068, .00, TOP + .050), P(3), 0, 43)]; kw = dict(fstop=E("FST", "5.6"), a=.10, even=1)
else: keys = [(0, P(5, .15, -.29, .115), P(5, -.10, .03, -.005), P(0, 0, 0, .006), 0, 45), (.12, P(5, .148, -.291, .116), P(5, -.10, .03, -.005), P(0, 0, 0, .006), 0, 45), (.27, P(5, .138, -.296, .120), P(5, -.085, .025, -.005), P(5, 0, -.012, .008), 0, 45), (1, P(5, -.045, -.330, .165), P(5, -.02, .010, 0), P(5, 0, -.012, .008), 0, 47)]; kw = dict(fstop=E("FST", "5.6"), a=.08, even=.8)
old = sc.camera; cam = MV.path(FRAMES, keys, clip=.01, hold=8, **kw); sc.camera = cam
if old and old is not cam: D.objects.remove(old, do_unlink=True)
sc.frame_set(1); Q.finish(A[0], A[1], int(A[2]) if len(A) > 2 else 64, A[3] if len(A) > 3 else "1", E("EXP", "0"), log=log)
