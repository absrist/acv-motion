"""IV S03 (PC, 2 Jan 2027): "Kareem had 4 sons. All 4 wanted to join the police. Only 1 got in. Shakeel." 4 hooks on a wall by day, 4 wooden hangers; 3 are empty, on the 4th hangs 1 police shirt, in the patch of sun from a barred window.
It stands where a newspaper page told the end before the story got there (the page is out, user's answer 15 of 2 January). Nobody, no badge, no name, no number.
The camera slides along the empty hangers, then it has the shirt.   FB1_RES=1920x1080 FB1_FRAMES=288 blender -b --factory-startup -y --python four_pegs_v1.py -- <out.blend> <still.png or ""> <samples> <frames>"""
import os, sys
os.environ.setdefault("FB1_FRAMES", "288"); VEER = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(VEER, "chapter6"))
from roomkit6 import *
import shirt6 as SH
ARGS = K.args(); log = lambda *a: print("[pegs]", *a, flush=True); random.seed(4); C.reset(); M = P.materials(); P.R.seed(4); wx, wy, wz, iron, steel = mats()
Z0, XS, DX = 1.655, (-.96, -.32, .32, .96), .64      # the shirt's hanger hangs at XS[3]
up, lo = Q.photo_grey("ACV_rm_wall", "painted_plaster_wall", "#7b8079", "#b3b7ad", (.80, .95), .8, nstr=.5), Q.photo_grey("ACV_rm_wall_low", "painted_plaster_wall", "#3c4441", "#5b6460", (.45, .7), .8, nstr=.5)      # two colours, as in old quarters
B_("wallu", [((0, .06, 2.16), (7, .12, 2.0))], up, 0); B_("walll", [((0, .058, .58), (7, .12, 1.16))], lo, 0); B_("line", [((0, -.0035, 1.163), (7, .006, .012))], solid("ACV_rm_line", "#2c3230", .6), 0)
B_("rail", [((0, -.011, Z0 + .112), (2.46, .022, .078))], wx, .004); [C.cyl("ACV_rm_screw", (x, -.021, Z0 + .112), (x, -.0245, Z0 + .112), .0045, steel, seg=14) for x in (-1.17, -.64, 0, .64, 1.17)]
ball = lambda n, p, r, m: (lambda o: (setattr(o, "location", p), o)[-1])(K.lathe(n, [(r * math.sin(a), -r * math.cos(a)) for a in np.linspace(0, math.pi, 12)], m, 20))
for i, x in enumerate(XS):
    K.tube("ACV_rm_peg", [(x + .014, -.020, Z0 + .104), (x + .014, -.040, Z0 + .101), (x + .014, -.056, Z0 + .108), (x + .014, -.060, Z0 + .124)], .0040, iron, 4, False, "NURBS"); ball("ACV_rm_pegend", (x + .014, -.060, Z0 + .126), .0062, iron)
def hanger(x, turn, tilt):      # a wooden hanger like the one under the shirt (shirt6.py)
    e = bpy.data.objects.new("ACV_rm_hgr", None); C.col().objects.link(e); e.location = (x, -SH.WALL, Z0); e.rotation_mode = "XYZ"; e.rotation_euler = (0, math.radians(tilt), math.radians(turn))
    for o in (K.tube("ACV_rm_hgbar", [(u, 0, -.016 - SH.DROP * abs(u) / SH.SHW * 1.25) for u in np.linspace(-.212, .212, 15)], .0088, wx, 5), K.tube("ACV_rm_hghook", [(0, 0, -.018), (0, 0, .030), (0, .001, .060), (.002, .004, .078), (.016, .010, .090), (.028, .014, .104), (.016, .018, .120), (0, .022, .116), (-.006, .024, .108)], .0021, iron, 4, False, "NURBS")): o.parent = e
[hanger(x, t, q) for x, t, q in zip(XS[:3], (3.0, -5.0, 2.0), (1.2, -1.6, .9))]
kh = grain(solid("ACV_uni_khaki", os.environ.get("KHAKI", "#6f5f3d"), .93), 260, .35, .0005); weave(kh, .0011, .00022, .22); SH.uniform("ACV_uni", (XS[3], -SH.WALL, Z0), math.radians(E("TURN", "-4")), kh, solid("ACV_uni_button", "#4a4231", .4), wx, iron, C.col(), log)
# the sun: in through a barred window behind us on the left, its patch lies round the shirt
d = Vector((.52, .74, -.43)).normalized(); c = Vector((E("PX", ".93"), 0, E("PZ", "1.34"))); H = c - d * 2.7; q = d.to_track_quat("Y", "Z").to_matrix().to_4x4(); MW = Matrix.Translation(H) @ q; dk = solid("ACV_rm_shutter", "#0a0c0c", .9); ww, wh = .66, .98
blk = B_("winwall", [((s * (ww / 2 + 2.0), 0, 0), (4.0, .05, 6.0)) for s in (-1, 1)] + [((0, 0, s * (wh / 2 + 1.5)), (ww + .02, .05, 3.0)) for s in (-1, 1)], dk, 0); bars = B_("winbars", [((-ww / 2 + ww * (i + 1) / 5, 0, 0), (.015, .015, wh)) for i in range(4)] + [((0, 0, .0), (ww, .02, .020))], dk, 0)
for o in (blk, bars): o.matrix_world = MW; o.visible_camera = o.visible_glossy = o.visible_diffuse = False
L = bpy.data.lights.new("ACV_sunny", "SUN"); L.energy = E("SUN", "3.4"); L.angle = math.radians(.9); L.color = (1.0, .87, .68); so = bpy.data.objects.new("ACV_sunny", L); C.col().objects.link(so); so.rotation_mode = "QUATERNION"; so.rotation_quaternion = d.to_track_quat("-Z", "Y")
K.lamp("ACV_skylight", "AREA", (-.9, -2.2, .95), E("SKY", "12"), (.72, .90, .93), (-.3, 0, 1.55), size=1.8).visible_camera = False; C.light("night", key_energy=0, key_rot=(40, 0, 30), world_strength=E("WORLD", ".16"), haze=((0, -1.5, 1.5), (6, 4, 3), E("HAZE", ".004")))
A = [float(v) for v in os.environ.get("CAMA", "-.86 -1.98 1.52").split()]; B = [float(v) for v in os.environ.get("CAMB", ".14 -1.74 1.43").split()]      # slow and wide: 3 empty hangers first, then the shirt comes in (the first, close slide ran 3 times too fast)
K_ = [(0, tuple(A), (-.30, 0, 1.53), (-.36, -.05, 1.66)), (1, tuple(B), (.58, 0, 1.375), (.93, -.07, 1.42))]
fly(K_, E("LENS", "40"), E("FST", "3.2"), r=.18)
def dry():      # cloth, not rubber: no gloss and no coat on the shirt (2 Jan: the first test shone like plastic)
    for m in (kh,):
        for b in [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"]:
            for k, v in (("Coat Weight", 0.0), ("Specular IOR Level", .18), ("Sheen Weight", .12), ("Sheen Roughness", .5), ("Roughness", .95)):
                for l in list(b.inputs[k].links): m.node_tree.links.remove(l)
                b.inputs[k].default_value = v
wrap(["ACV_uni"], ["ACV_sunny"], ["ACV_beam_haze", "ACV_sunny"], E("EXP", ".70"), ARGS, log, sat=.14, ssat=.62, sup=.95, coat=0.0, late=dry)
