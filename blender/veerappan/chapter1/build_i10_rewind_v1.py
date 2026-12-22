"""Veerappan I-10 (the tape plays, then rewinds, into flashback 1) and FB1-S10 (back to 2000). Mac, 2026-12-22.

The switch is the film's own (00 Film Bible/01 Story, flashback rule 4): the date rolls back while the cassette rewinds;
coming back, a PLAY click. Same colours as every scene. A tape can't turn on a bare table, so the film's cassette sits in
a plain 1990s "shoebox" recorder (no brand, no writing). Look asked from ChatGPT with our I-01 frame first.
Real tape: play winds left hub -> right hub, both turning anticlockwise seen from above; rewind turns both clockwise, fast,
and the hub with the smaller pack turns faster (same tape speed: turns = speed / radius).

  Blender -b cassette_v1.blend --python build_i10_rewind_v1.py -- <I10|S10> out.blend
I10: 17 s = 15 s + 1 s handles. play 0-6.5 s, stop, rewind 7-17 s, camera ends inside the left hub (dark: cut to the dam, 1934).
S10: 12 s = 10 s + 1 s handles. starts over the hub in fast forward, PLAY click at 5 s, camera pulls back out.
"""
import bpy, math, os, sys
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index("--") + 1:]; SHOT, OUT = A[0], os.path.abspath(A[1])
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "build_i01_opener_v1.py")).read()
# the close-up cassette of I-01 (materials, tidy, teeth) without its title, light and camera
part = src[src.index("# ---- paper label"):src.index("# ---- the title")] + src[src.index("# ---- tidy for"):src.index("# ---- light")]
scn = bpy.context.scene; D = bpy.data; cas = D.objects["Cassette"]; CT = 0.0087
exec(src[src.index("def lin(h)"):src.index("# ---- paper label")] + part)
FPS = 24; N = (17 if SHOT == "I10" else 12) * FPS; TOP = 0.75; H = 0.052; HUB = 0.0212
ease = lambda t: (lambda t: t * t * (3 - 2 * t))(min(max(t, 0.0), 1.0))


def mat(name, base, rough, coat=0.0, bump=0.10, scale=1800):
    m = D.materials.new(name); m.use_nodes = True; n = m.node_tree; b = n.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin(base), 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.2
    tc = n.nodes.new("ShaderNodeTexCoord"); z = n.nodes.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = scale; z.inputs["Detail"].default_value = 3
    n.links.new(tc.outputs["Object"], z.inputs["Vector"]); bp = n.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.0002
    n.links.new(z.outputs["Fac"], bp.inputs["Height"]); n.links.new(bp.outputs["Normal"], b.inputs["Normal"]); return m


def thin_glass(name, gloss=0.03):
    """clear plastic that lets the lamp through (a solid glass slab would shadow the tape): transparent + a fresnel sheen"""
    m = D.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.remove(n["Principled BSDF"])
    t = n.new("ShaderNodeBsdfTransparent"); t.inputs[0].default_value = (0.95, 0.97, 0.965, 1); g = n.new("ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value = gloss
    w_ = n.new("ShaderNodeLayerWeight"); pw = n.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 5.0   # facing, not Fresnel:
    f = n.new("ShaderNodeMath"); f.operation = "MULTIPLY_ADD"; f.inputs[1].default_value = 0.45; f.inputs[2].default_value = 0.018     # Fresnel on the slab's
    l.new(w_.outputs["Facing"], pw.inputs[0]); l.new(pw.outputs[0], f.inputs[0]); x = n.new("ShaderNodeMixShader")                      # back faces went opaque
    l.new(f.outputs[0], x.inputs[0]); l.new(t.outputs[0], x.inputs[1]); l.new(g.outputs[0], x.inputs[2]); l.new(x.outputs[0], n["Material Output"].inputs["Surface"]); return m


BODY = mat("ACV_recorder_body", "#6c706c", 0.55, 0.12, 0.16); DECK = mat("ACV_recorder_deck", "#303532", 0.5, 0.12, 0.14)
KEY = mat("ACV_recorder_key", "#9b9d98", 0.42, 0.2, 0.06); DARK = D.materials["ACV_dark_hole"]; CLEAR = thin_glass("ACV_clear_lid"); D.materials["ACV_tape_pack"].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.30
rec = D.objects.new("Recorder", None); scn.collection.objects.link(rec); rec.location = (cas.location.x, cas.location.y, TOP + H); rec.rotation_euler = cas.rotation_euler
cas.location.z = TOP + H - 0.0072


def rbox(name, x, y, z, sx, sy, sz, m, bevel=0.0, seg=3):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.active_object; o.name = name; o.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m); o.parent = rec; o.location = (x, y, z)
    if bevel:
        b = o.modifiers.new("tiny_round", "BEVEL"); b.width = bevel; b.segments = seg; b.limit_method = "ANGLE"
        for p in o.data.polygons: p.use_smooth = True
        o.modifiers.new("wn", "WEIGHTED_NORMAL")
    return o


def rcyl(name, x, y, z, r, h, m, bevel=0.0, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=r, depth=h); o = bpy.context.active_object; o.name = name; o.data.materials.append(m); o.parent = parent or rec; o.location = (x, y, z)
    if bevel: b = o.modifiers.new("tiny_round", "BEVEL"); b.width = bevel; b.segments = 3; b.limit_method = "ANGLE"
    return o


def cut(o, c):
    b = o.modifiers.new("cut", "BOOLEAN"); b.object = c; b.operation = "DIFFERENCE"; o.modifiers.move(len(o.modifiers) - 1, 0); c.hide_render = True; c.hide_viewport = False; c.display_type = "WIRE"


well = rbox("cut_well", 0, 0, 0, 0.1035, 0.0672, 0.020, DARK)
body = rbox("Rec_body", 0, -0.012, -H / 2, 0.27, 0.152, H, BODY, 0.0024); cut(body, well)
well2 = rbox("cut_well2", 0, 0, 0, 0.1035, 0.0672, 0.021, DARK)
deck = rbox("Rec_deck", 0, 0, 0.0004, 0.128, 0.088, 0.0016, DECK, 0.0005); cut(deck, well2)
for (n_, x, y, sx, sy) in [("L", -0.0565, 0, 0.004, 0.077), ("R", 0.0565, 0, 0.004, 0.077), ("T", 0, 0.0365, 0.117, 0.004), ("B", 0, -0.0365, 0.117, 0.004)]:
    rbox(f"Lid_frame_{n_}", x, y, 0.0034, sx, sy, 0.0052, DECK, 0.0006)
rbox("Lid_clear", 0, 0, 0.0058, 0.110, 0.070, 0.0008, CLEAR, 0.0003)
for sx in (-1, 1): rbox(f"Lid_hinge_{sx}", sx * 0.040, 0.0405, 0.0034, 0.016, 0.005, 0.006, BODY, 0.0012)
for i in range(13): rbox(f"Grille_{i}", -0.0985, 0.040 - i * 0.0062, 0.0001, 0.050, 0.0026, 0.0006, DARK, 0.0002)
for i, y in enumerate((0.030, 0.004)):
    rcyl(f"Knob_{i}", 0.099, y, 0.004, 0.0095, 0.009, DECK, 0.0012); rcyl(f"Knob_cap_{i}", 0.099, y, 0.0087, 0.0070, 0.0009, KEY, 0.0003)
rbox("Key_bed", 0, -0.0635, 0.0002, 0.122, 0.026, 0.0012, DARK, 0.0003)
keys = [rbox(f"Key_{i}", -0.0464 + i * 0.0232, -0.0635, 0.0055, 0.0216, 0.0205, 0.0115, KEY, 0.0014) for i in range(5)]   # 1 = play, 2 = rewind, 3 = fast forward
UP, DOWN = 0.0055, 0.0018

# ---- cassette for this shot: round hub openings beside the window (as on a real cassette), so the turning hubs show whole
shell = D.objects["Cas_body"]
g_ = D.objects["Cas_glass"]; g_.hide_render = g_.hide_viewport = True               # its edge ran across the hubs; one longer pane instead
bpy.ops.mesh.primitive_cube_add(size=1); g2 = bpy.context.active_object; g2.name = "Cas_glass_long"; g2.scale = (0.0600, 0.0170, 0.0003)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); g2.data.materials.append(CLEAR); g2.parent = cas; g2.location = (0, 0.002, CT - 0.0006)
for s_ in (-1, 1):
    c = rcyl(f"cut_hub_{s_}", s_ * HUB, 0.002, CT, 0.0085, CT * 1.1, DARK, parent=cas); cut(shell, c)
    lk = D.collections.get("ACV_cassette_parts")
    # hub, hole, teeth and a tape pack turn together on one spindle
    sp_ = D.objects.new(f"Spin_{s_}", None); scn.collection.objects.link(sp_); sp_.parent = cas; sp_.location = (s_ * HUB, 0.002, 0)
    for o in [o for o in list(cas.children) if o.name in (f"Cas_hub_{s_}", f"Hub_hole_round_{s_}") or o.name.startswith(f"Hub_tooth_{s_}_")]:
        loc = o.location.copy(); o.parent = sp_; o.location = loc - sp_.location
    rcyl(f"Spindle_{s_}", 0, 0, CT * 0.62, 0.0021, CT * 0.50, D.materials["ACV_screw"], 0.0004, sp_)
    # the wound tape has fine rings: a few darker turns on the pack so its speed can be seen
R0L, R0R = 0.0205, 0.0125                                          # pack radii at the start (left full)
packs = {-1: D.objects["Cas_tape_-1"], 1: D.objects["Cas_tape_1"]}
base_r = {-1: 0.0145, 1: 0.0105}
tm = D.materials["ACV_tape_pack"]; tn = tm.node_tree; tb = tn.nodes["Principled BSDF"]
tcc = tn.nodes.new("ShaderNodeTexCoord"); wv = tn.nodes.new("ShaderNodeTexWave"); wv.wave_type = "RINGS"; wv.rings_direction = "Z"; wv.inputs["Scale"].default_value = 420; wv.inputs["Distortion"].default_value = 1.2
tn.links.new(tcc.outputs["Object"], wv.inputs["Vector"]); bb = tn.nodes.new("ShaderNodeBump"); bb.inputs["Strength"].default_value = 0.25; bb.inputs["Distance"].default_value = 0.0001
tn.links.new(wv.outputs["Fac"], bb.inputs["Height"]); tn.links.new(bb.outputs["Normal"], tb.inputs["Normal"])

# ---- light: the lamp's pool sits on the tape window; the rest of the recorder falls into the teal night
sp = D.objects["Bulb_on_cassette"]; sp.data.energy = 3.4; sp.data.spot_size = math.radians(16); sp.data.spot_blend = 1.0; sp.data.color = (1.0, 0.76, 0.53); sp.data.shadow_soft_size = 0.02
sp.rotation_euler = ((rec.location + Vector((0, 0, 0))) - sp.location).to_track_quat("-Z", "Y").to_euler()
D.objects["Rim_gloss"].data.energy = 0.8; D.objects["Rim_gloss"].location.z += H

# ---- the tape's speed: turns = speed / pack radius; tape length moved changes both packs
v_play, v_fast = 0.060, 1.9                                         # m/s of tape (a little livelier than real play, 0.0476)
def speed(t):
    if SHOT == "I10":                                               # + = play direction, - = rewind
        if t < 6.5: return v_play
        if t < 7.0: return v_play * (1 - ease((t - 6.5) / 0.25))
        return -v_fast * ease((t - 7.0) / 1.6)
    if t < 4.6: return v_fast                                       # S10: fast forward, stop, PLAY click, play
    if t < 5.2: return v_fast * (1 - ease((t - 4.6) / 0.45))
    return v_play * ease((t - 5.4) / 0.3)
TH = 0.0000165; aL = aR = 0.0
rl, rr = (0.0195, 0.0130) if SHOT == "I10" else (0.0190, 0.0135)
for f in range(1, N + 1):
    for q in range(4):
        v = speed((f - 1 + q / 4) / FPS); d = v / FPS / 4
        aL += d / rl; aR += d / rr                                  # anticlockwise from above = play
        rl = math.sqrt(max(rl * rl - d * TH / math.pi, 1e-5)); rr = math.sqrt(max(rr * rr + d * TH / math.pi, 1e-5))
    for s_, a_, r_ in ((-1, aL, rl), (1, aR, rr)):
        e = D.objects[f"Spin_{s_}"]; e.rotation_euler = (0, 0, a_); e.keyframe_insert("rotation_euler", index=2, frame=f)
        p = packs[s_]; k_ = r_ / base_r[s_]; p.scale = (k_, k_, 1); p.keyframe_insert("scale", frame=f)

# ---- keys: the click
def press(i, f0, z):
    keys[i].location.z = z; keys[i].keyframe_insert("location", index=2, frame=f0)
if SHOT == "I10":
    press(1, 1, DOWN); press(1, 156, DOWN); press(1, 159, UP); press(2, 1, UP); press(2, 164, UP); press(2, 167, DOWN)
else:
    press(3, 1, DOWN); press(3, 110, DOWN); press(3, 113, UP); press(1, 1, UP); press(1, 126, UP); press(1, 129, DOWN)

# ---- camera
M = Matrix.Translation(cas.location) @ cas.rotation_euler.to_matrix().to_4x4(); rz = cas.rotation_euler.z
foc = D.objects.new("Focus", None); scn.collection.objects.link(foc)
cd = D.cameras.new("Cam_I10"); cd.lens = 50; cd.sensor_width = 36; cd.dof.use_dof = True; cd.dof.focus_object = foc; cd.dof.aperture_fstop = 5.6; cd.dof.aperture_blades = 7; cd.clip_start = 0.005
cam = D.objects.new("Cam_I10", cd); scn.collection.objects.link(cam); scn.camera = cam; cam.rotation_mode = "QUATERNION"
W0 = Vector((0, 0.002, CT)); HL = Vector((-HUB, 0.002, CT)); prev = None
def pose(s, u):                                                     # u: slow approach in play, s: the dive to the hub
    aim = W0.lerp(HL, ease(s)); dist = (0.300 - 0.040 * u) * (1 - ease(s)) + 0.022 * ease(s)
    el = math.radians((40 + 3 * u) * (1 - ease(s)) + 84 * ease(s)); az = math.radians(-7 + 7 * u) * (1 - ease(s)) + rz
    return M @ aim, dist, el, az
for f in range(1, N + 1):
    t = (f - 1) / FPS
    if SHOT == "I10": u = ease(t / 9.0); s = (t - 7.6) / 8.2
    else: u = 1 - ease((t - 5.0) / 7.0); s = 1 - (t - 1.0) / 7.0
    aim, dist, el, az = pose(min(max(s, 0), 1), u)
    cam.location = aim + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * dist
    q = (aim - cam.location).to_track_quat("-Z", "Y")
    if prev and q.dot(prev) < 0: q.negate()
    cam.rotation_quaternion = q; prev = q; cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
    foc.location = aim; foc.keyframe_insert("location", frame=f)
    cd.dof.aperture_fstop = 5.6 + (26 - 5.6) * ease(min(max(s, 0), 1)); cd.dof.keyframe_insert("aperture_fstop", frame=f)   # so close, f/5.6 would melt the hub
scn.frame_start, scn.frame_end = 1, N
scn.render.use_motion_blur = True; scn.render.motion_blur_shutter = 0.5                     # fast hubs smear, they don't strobe
for o in [D.objects[f"Spin_{s_}"] for s_ in (-1, 1)] + [o for s_ in (-1, 1) for o in D.objects[f"Spin_{s_}"].children]:
    o.cycles.motion_steps = 4
scn.render.resolution_x, scn.render.resolution_y, scn.render.resolution_percentage = 1920, 1080, 100
scn.render.use_persistent_data = True; scn.cycles.samples = 96; scn.cycles.transparent_max_bounces = 16
bpy.ops.wm.save_as_mainfile(filepath=OUT); print("saved", OUT, N)
