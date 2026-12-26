"""CH05 S17, the lamp in the temple, July 1991: a small oil lamp on a stone ledge, the dark room behind it (Mac, 26 Dec 2026). Which temple isn't known: this is NOT the Gopinatham temple, no god, no writing, nobody.
Very slow push, 384 frames; the flame's light moves (the last frame goes on as a 4K still).
  blender -b --factory-startup -y --python build_ch05_s17_oil-lamp_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); os.environ.setdefault("FB1_FRAMES", "384"); sys.path.insert(0, os.path.join(VEER, "chapter3"))
import ch03_common as Q, ch03_yard as Y
from ch03_common import *
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[lamp]", *a, flush=True); E = lambda k, d: float(os.environ.get(k, d)); random.seed(17); rn = random.Random(17); C.reset(); M = P.materials(); SS = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
stone = photo_grey("ACV_ledge_stone", "concrete_wall_006", "#4c4d48", "#8b8a80", (.55, .92), 1.3, nstr=.45); wall = photo_grey("ACV_wall_stone", "concrete_wall_008", "#43453f", "#7a796f", (.7, .95), .55, nstr=1.1)
def block(name, c, s, mat, seed, amp=.008, n=70, r=.03):
    """a hewn stone: a box with worn edges and an uneven skin"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=n, use_grid_fill=True); S = np.array(s); co = np.array([v.co for v in bm.verts]) * S; h = S / 2 - r; core = np.clip(co, -h, h); d = co - core; l_ = np.linalg.norm(d, axis=1, keepdims=True); nrm = d / np.maximum(l_, 1e-9); q = core + nrm * r
    k = Q.fbm(q[:, 0] + q[:, 2] * .7 + seed, q[:, 1] - q[:, 2] * .6, .24, 5, seed); q = q + nrm * (amp * k)[:, None]; [setattr(v, "co", Vector(p)) for v, p in zip(bm.verts, q)]; o = FB.new_obj(name, bm, [mat], smooth=True); o.location = c; return o
top = 1.0; ledge = block("ACV_ledge", (0, .02, top - .13), (2.3, .62, .26), stone, 3, .009, 110, .022); block("ACV_ledge_under", (0, .12, top - .52), (2.5, .60, .50), wall, 5, .012, 60, .03)
bpy.context.view_layer.update()
def on(x, y): h = ledge.ray_cast(Vector((x, y, top + .2)) - ledge.location, Vector((0, 0, -1))); return h[1].z + ledge.location.z      # the stone's own height there
# the room: a back wall of 3 courses, 1 pillar left, 1 dark niche right. Shapes only
for r_ in range(4):
    x = -2.6 + (.45 if r_ % 2 else 0)
    while x < 2.7: w = rn.uniform(.75, 1.15); block("ACV_wall_block", (x + w / 2, 1.75 + rn.uniform(-.012, .012), .28 + .46 * r_), (w - .012, .40, .448), wall, rn.randrange(99), .010, 26, .018); x += w
block("ACV_pillar", (-.82, 1.05, 1.1), (.36, .36, 2.4), wall, 7, .008, 60, .03); block("ACV_pillar_foot", (-.82, 1.05, .97), (.50, .50, .16), wall, 8, .008, 40, .03); C.plane("ACV_floor", -4, 4, -3, 3, 0, wall)
# ---------------------------------------------------------------- the lamp: a shallow brass bowl on a foot, pinched to a spout, oil in it, a cotton wick, 1 flame
brass = FB.flat("ACV_lamp_brass", FB.srgb("#8a6a3c"), rough=.32, metal=1.0, coat=(.15, .12)); grain(brass, 90, .05, .0002, .10); AX, AY = .02, -.06; top = max(on(AX + .03 * math.cos(a), AY + .03 * math.sin(a)) for a in np.linspace(0, 6.28, 12)) - .0045; SPD = math.radians(-118); n = 96; prof = [(.0, .004), (.026, .003), (.030, .001), (.031, .005), (.022, .010), (.012, .016), (.012, .022), (.020, .027), (.036, .031), (.050, .040), (.0565, .052), (.0585, .0555), (.0570, .0575), (.0545, .0560), (.0480, .0450), (.034, .0370), (.0, .0345)]; V = []
def spout(r, z, a):      # the rim is drawn out to 1 side
    d = math.cos(a - SPD); k = max(0.0, d) ** 14 * float(SS((z - .030) / .022)) * float(SS((r - .030) / .02)); pinch = 1 - .10 * max(0.0, math.cos(a - SPD)) ** 3 * float(SS((r - .03) / .02)) * (1 - max(0.0, d) ** 14); return r * pinch * (1 + .62 * k), z + .0035 * k
for r, z in prof:
    for i in range(n): a = 2 * math.pi * i / n; q, h = spout(r, z, a); V.append((q * math.cos(a), q * math.sin(a), h))
F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]; bowl = K.mesh("ACV_lamp_bowl", V, F, brass); ss = bowl.modifiers.new("s", "SUBSURF"); ss.levels = ss.render_levels = 2; bowl.location = (AX, AY, top + .004)
oil = FB.flat("ACV_lamp_oil", FB.srgb("#3a2a12"), rough=.04, coat=(.5, .03)); V = [(0, 0, 0)]
for i in range(n): a = 2 * math.pi * i / n; q, _ = spout(.0505, .0500, a); V.append((q * math.cos(a), q * math.sin(a), 0))
o = K.mesh("ACV_lamp_oilface", V, [(0, i + 1, (i + 1) % n + 1) for i in range(n)], oil); o.location = (AX, AY, top + .0535)
sx, sy = math.cos(SPD), math.sin(SPD); wick = solid("ACV_lamp_wick", "#8b8478", .95); wk = [(AX + sx * r, AY + sy * r, top + z) for r, z in ((-.028, .0535), (-.005, .0550), (.025, .0560), (.055, .0580), (.080, .0620), (.090, .0680))]; Q.tubes("ACV_lamp_wick", [(Q.spline(wk, 24), .0030, .0024, 10)], wick); burnt = solid("ACV_lamp_wickend", "#120e0a", .9); tip = Vector(wk[-1]); Q.tubes("ACV_lamp_wickend", [([tuple(tip - Vector((sx * .003, sy * .003, .003))), tuple(tip + Vector((sx * .0008, sy * .0008, .004)))], .0026, .0016, 10)], burnt)
prof = [(0, -.004), (.0030, -.002), (.0052, .004), (.0060, .010), (.0055, .017), (.0040, .025), (.0021, .034), (.0008, .041), (0, .046)]; m, VV, FF = 24, [], []
for r, z in Q.spline([(a, 0, b) for a, b in prof], 40) if False else prof: VV += [(r * math.cos(2 * math.pi * i / m), .8 * r * math.sin(2 * math.pi * i / m), z) for i in range(m)]
FF = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(len(prof) - 1) for i in range(m)]
fm = bpy.data.materials.new("ACV_flame"); fm.use_nodes = True; N, L = fm.node_tree.nodes, fm.node_tree.links; em = N.new("ShaderNodeEmission"); L.new(em.outputs[0], N["Material Output"].inputs["Surface"]); tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -.004; mr.inputs[2].default_value = .046; L.new(sp.outputs[2], mr.inputs[0]); cr = N.new("ShaderNodeValToRGB"); e = cr.color_ramp.elements; e[0].position = 0; e[0].color = (.30, .10, .03, 1); e[1].position = 1; e[1].color = (1.0, .30, .05, 1); q = e.new(.32); q.color = (1.0, .56, .17, 1); q = e.new(.64); q.color = (1.0, .46, .11, 1); L.new(mr.outputs[0], cr.inputs[0]); lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; mf = N.new("ShaderNodeMapRange"); mf.inputs[1].default_value = .15; mf.inputs[2].default_value = .85; mf.inputs[3].default_value = E("FLAME", "3.4"); mf.inputs[4].default_value = .55; L.new(lw.outputs["Facing"], mf.inputs[0]); L.new(mf.outputs[0], em.inputs[1]); L.new(cr.outputs[0], em.inputs[0])      # a bright heart, an amber edge
fl = K.mesh("ACV_flame", VV, FF, fm); s2 = fl.modifiers.new("s", "SUBSURF"); s2.levels = s2.render_levels = 2; fl.location = tip + Vector((0, 0, .003)); fl.visible_shadow = False
Lg = P.point("ACV_flame_light", tuple(tip + Vector((0, 0, .020))), 1, .006); Lg.visible_camera = Lg.visible_glossy = False
# beside it: a small brass water pot, a few dry petals, old wax-dark oil marks
K.lathe("ACV_lamp_pot", [(0, .002), (.026, 0), (.040, .010), (.047, .030), (.043, .050), (.028, .064), (.024, .072), (.030, .080), (.036, .083), (.034, .085), (.026, .078)], brass, seg=64).location = (.265, .085, on(.265, .085) - .001)
pet = solid("ACV_petal", "#b4b1a3", .85)
for i in range(13):
    a, r = rn.uniform(0, 6.28), rn.uniform(.10, .24); x, y = AX - .10 + r * math.cos(a), AY + .02 + r * .55 * math.sin(a); L_, W_ = rn.uniform(.011, .017), rn.uniform(.005, .008); V = [(L_ * u, W_ * v * math.sin(math.pi * (.08 + .84 * u)) ** .7, .0030 * (2 * u - 1) ** 2 + .0014 * v * v) for u in np.linspace(0, 1, 7) for v in (-1, -.4, .4, 1)]; o = K.mesh("ACV_petal", V, [(j * 4 + k, j * 4 + k + 1, j * 4 + k + 5, j * 4 + k + 4) for j in range(6) for k in range(3)], pet); so = o.modifiers.new("t", "SOLIDIFY"); so.thickness = .0006; o.location = (x, y, on(x, y) + .0004); o.rotation_euler = (rn.uniform(-.06, .06), rn.uniform(-.06, .06), rn.uniform(0, 6.28))
Q.wet(stone, 3.2, .56, .70, .30, .55); log("things")
RC.recolour(subjects=["ACV_lamp"], warm=["ACV_flame"], warm_emit=["ACV_flame"], subject_sat=.55, sat=.12, support_dim=.95, keep=["ACV_sun", "ACV_flame"])
for m_ in bpy.data.materials:
    for q in (m_.node_tree.nodes if m_.node_tree else []):
        if q.type == "BSDF_PRINCIPLED" and m_.name.startswith(("ACV_wall", "ACV_petal")): q.inputs["Coat Weight"].default_value = 0
Lg.data.color = (1.0, .56, .22); Q.sky((.006, .010, .011), (.020, .030, .030), E("SKY", ".6"), .5)
a = P.area("ACV_room_sky", (1.9, .5, 2.5), (-.6, 1.4, .9), (.7, 1.3), E("ROOM", "16")); a.data.color = (.62, .88, .90); b = P.area("ACV_front_fill", (-1.0, -1.6, 2.0), (0, 0, top), (1.2, 1.0), E("FRONT", "4")); b.data.color = (.66, .88, .90)
a.visible_camera = a.visible_glossy = b.visible_camera = False; g = P.area("ACV_brass_card", (.62, -.55, 1.42), (AX, AY, top + .04), (.55, .35), E("CARD", "5.5")); g.data.color = (.80, .90, .88); g.visible_camera = False; K.haze((0, .1, 1.2), (1.5, 1.2, .8), E("HAZE", ".045"), .55)
flick = lambda f: 1 + .055 * math.sin(f * .29) + .04 * math.sin(f * .167 + 1) + .03 * math.sin(f * .53 + 2)
for f in range(1, FRAMES + 3, 2):      # the flame breathes and leans a little; its light goes with it
    k = flick(f); lx, ly = .06 * math.sin(f * .071) + .035 * math.sin(f * .19 + 1), .05 * math.sin(f * .083 + 2); fl.scale = (1 - .3 * (k - 1), 1 - .3 * (k - 1), .94 + .75 * (k - 1)); fl.rotation_euler = (ly, lx, 0); Lg.data.energy = E("LAMP", "2.4") * k; Lg.location = tip + Vector((.020 * lx, -.020 * ly, .020 + .012 * (k - 1)))
    for o, pth in ((fl, "scale"), (fl, "rotation_euler"), (Lg.data, "energy"), (Lg, "location")): o.keyframe_insert(pth, frame=f)
sc = bpy.context.scene; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
C.camera_move("camA", (.10, -.98, 1.30), (.06, -.78, 1.235), (.045, .0, 1.075), (.035, .0, 1.065), 55, focus=(AX, AY - .06, top + .06), fstop=4.0, frames=FRAMES); sc.camera.data.clip_start = .02; sc.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "start,end", E("EXP", ".2"), log)
