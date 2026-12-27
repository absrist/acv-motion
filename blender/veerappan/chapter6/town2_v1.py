"""Chapters VI, VIII and X, the town scenes, part 2 (PC, 26 Dec 2026). SHOT picks the picture:
  EAT     VI S40    a roadside eating house at night, 1 bulb, a banana leaf on a table: along the road behind dark trunks; headlights go by behind us and move the trunks' shadows
  CAR     VI S55    a street in Chennai after rain, through the bars of a gate: a white car waits with its inside light on
  CARGO   VI S57    the car drives off; we follow, then let it go (its last frames are S59, the empty street)
                    MEN=1 (version 2 of both, 27 Dec): 2 dark outlines sit in the lit car. CAR: the sons, 1 in front, 1 in the back. CARGO: a driver on the right and 1 man in the back
  KOV     X S10     a plain 2-floor house at dusk, 1 window lit, watched from a dark room across the street
  KOV2    X S15     the same house, a 2nd window lights up; the camera stands
  GATE    VIII S12  the court's gate in the morning: through it, under the arch
  GATEOUT VIII S31  the same gate in the evening: we back out, its 2 wings close in front of us
Nobody, no letters, no numbers on the car, no real house. The gate follows the real place in Gobichettipalayam only in kind: white posts, thin arch, low wall, big trees.
  SHOT=EAT FB1_RES=1920x1080 blender -b --factory-startup -y --python town2_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
SHOT = os.environ.get("SHOT", "EAT"); os.environ.setdefault("FB1_FRAMES", {"KOV2": "240", "CARGO": "432"}.get(SHOT, "384")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit6 import *
ARGS = K.args(); log = lambda *a: print("[town2]", *a, flush=True); random.seed(7); C.reset(); M = P.materials(); rs = random.Random(7); P.R.seed(7)
KEEP = ["ACV_bulb", "ACV_tube", "ACV_mist", "ACV_beam_haze", "ACV_key", "ACV_lit", "ACV_car_tail", "ACV_sun", "ACV_sweep"]


def table(name, x, y, z, w, d, h, mat, yaw=0.0):
    o = Y.boxes(name, [((0, 0, h - .02), (w, d, .04)), ((0, -d / 2 + .06, h - .08), (w - .12, .025, .08)), ((0, d / 2 - .06, h - .08), (w - .12, .025, .08))] + [((sx * (w / 2 - .07), sy * (d / 2 - .07), (h - .04) / 2), (.06, .06, h - .04)) for sx in (-1, 1) for sy in (-1, 1)], mat, .006); o.matrix_world = at(x, y, z, yaw); return o


def bench(name, x, y, z, w, mat, yaw=0.0): return table(name, x, y, z, w, .27, .43, mat, yaw)


def leaf_plate(x, y, z, yaw, mat, rib, L=.86, W=.30):
    """a cut banana leaf: 1 straight end, 1 tip, fine ribs"""
    n, m = 60, 16; V = []
    for i in range(n + 1):
        t = i / n; hw = W / 2 * min(1, (1 - t) ** .42 * 1.12) * (1 - .06 * (1 - t))
        for j in range(m + 1): u = 2 * j / m - 1; V.append((-L / 2 + L * t, u * hw, .006 + .012 * abs(u) ** 1.6 + .0016 * math.sin(i * 2.1) * abs(u) + .010 * math.sin(t * 4 + u * 2)))
    F = [(i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j) for i in range(n) for j in range(m)]; o = K.mesh("ACV_leaf_plate", V, F, mat); o.matrix_world = at(x, y, z, yaw); q = Q.tubes("ACV_leaf_rib", [([(-L / 2, 0, .011 + .010 * math.sin(0)), (0, 0, .011 + .010 * math.sin(2)), (L / 2 - .02, 0, .011 + .010 * math.sin(4))], .006, .002, 6)], rib); q.matrix_world = at(x, y, z, yaw); return o


def vessel(x, y, z, r, h, mat, lid=True):
    pr = [(0, 0), (r * .82, 0), (r * .97, h * .10), (r, h * .3), (r * .98, h * .8), (r * .90, h * .94), (r * 1.02, h), (r * 1.02, h + .008), (r * .88, h + .002)] + ([(r * .7, h + .03), (r * .2, h + .055), (.022, h + .062), (.020, h + .085), (0, h + .09)] if lid else [(r * .86, h * .5), (0, h * .45)]); o = K.lathe("ACV_steel_vessel", pr, mat, 36); o.location = (x, y, z); return o


def lamp_post(name, x, y, z, h, mat, side, energy, ang=0.0, arm=1.5):
    """a tube light on a concrete pole, the 90s street lamp of this film"""
    pole(name, x, y, z, h, mat, ang, arms=()); ca, sa = math.cos(ang) * side, math.sin(ang) * side; K.tube(name + "_arm", [(x, y, z + h - .25), (x + ca * arm * .5, y + sa * arm * .5, z + h - .02), (x + ca * arm, y + sa * arm, z + h - .02)], .024, mat, 3); c = (x + ca * (arm + .5), y + sa * (arm + .5), z + h - .06); yw = math.atan2(sa, ca)
    C.box(name + "_fit", (c[0], c[1], c[2] + .035), (1.24, .15, .06), mat, .012, rot_z=yw); t = bpy.data.materials.get("ACV_tube_light") or emit("ACV_tube_light", "#8affe8", 7.0); C.box(name + "_tubeglass", (c[0], c[1], c[2] - .02), (1.16, .045, .045), t, .012, rot_z=yw); d = bpy.data.lights.get("ACV_tube") or area_data("ACV_tube", 1.16, .06, energy, (.42, 1.0, .90), 170); o = bpy.data.objects.new(name + "_tube", d); C.col().objects.link(o); o.location = (c[0], c[1], c[2] - .055); o.rotation_euler.z = yw; o.visible_camera = False; return c


def eat():
    road = Q.photo_grey("ACV_road_tar", "asphalt_02", "#262b2a", "#484d49", (.32, .66), .6); Q.wet(road, .38, .46, .60, .05, .55); earth = Q.photo_grey("ACV_road_earth", "gravelly_sand", "#3b372d", "#6d6656", (.8, .97), .5, nstr=.8); wall = Q.photo_grey("ACV_eat_wall", "painted_plaster_wall", "#8b8474", "#c6bfae", (.75, .95), .7, nstr=.5); Q.rain(wall, amt=.35, wide=.6, speck=.12); tile = Q.tiles(); wood = Y.grain_wood("ACV_eat_wood", "#3f3529", "#75654f", "x"); post = Y.grain_wood("ACV_eat_post", "#3b3228", "#6b5d4a", "z"); floor = Q.photo_grey("ACV_eat_floor", "concrete_floor_worn_001", "#6a655a", "#9b9585", (.5, .85), .6, nstr=.4); steel = FB.flat("ACV_steel_eat", FB.srgb("#b4b8b6"), rough=.24, metal=1.0, coat=(0, .3)); dark = solid("ACV_eat_dark", "#121615", .9)
    H = lambda X, Y_: .03 * Q.fbm(X, Y_, 2.2, 3, 3) + .16 * SS((Y_ - 3.2) / 1.6) - .10 * SS((-4.6 - Y_) / 2) + .9 * SS((Y_ - 16) / 40) + .012 * Q.fbm(X, Y_, .5, 2, 5); land, FL = C.terrain("ACV_eat_land", -60, 60, -16, 90, (700, 620), H, earth); gz = gz_of(FL)
    # the road runs along x between us and the house, 6 cm above the earth, its edges broken by dust
    C.plane("ACV_road", -60, 60, -3.0, 2.9, .075, road, 1, 1); ys = np.arange(-60, 60, .12)
    for s, y0 in ((-1, -3.0), (1, 2.9)): a = .10 * Q.fbm(ys, ys * 0 + s, .9, 4, 6 + s) + .05 * Q.fbm(ys, ys * 0 + s, .22, 3, 9 + s); K.mesh(f"ACV_road_edge{s}", [(x, y0 + s * (-.24 + w) if k == 0 else y0 + s * .75, .080 if k == 0 else gz(x, y0 + s * .75) - .02) for x, w in zip(ys, a) for k in (0, 1)], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2)[::-s] for j in range(len(ys) - 1)], earth)
    dash = Q.photo_grey("ACV_road_dash", "asphalt_02", "#66675f", "#bdbdb4", (.6, .9), .9); [C.plane(f"ACV_dash_{k}", -57 + 6.5 * k, -54 + 6.5 * k, -.11, .01, .079, dash, 1, 1) for k in range(18)]
    # the house: a floor, posts, a tiled roof, 1 back wall, a counter; open to the road
    hx, hy, fz = 1.2, 7.6, .52; Lh, Dh = 7.8, 5.0; C.box("ACV_eat_floor", (hx, hy, fz - .30), (Lh + .5, Dh + .5, .60), floor, .03); C.box("ACV_eat_step", (hx + .3, hy - Dh / 2 - .5, .26), (1.8, .5, .24), floor, .02); B_ = lambda n, it, m, r=.01: Y.boxes("ACV_eat_" + n, [((hx + a, hy + b, fz + c), s) for (a, b, c), s in it], m, r)
    B_("back", [((0, Dh / 2 - .1, 1.45), (Lh, .2, 2.9)), ((-Lh / 2 + .1, .55, 1.45), (.2, Dh - 1.2, 2.9)), ((Lh / 2 - .1, 1.2, 1.45), (.2, Dh - 2.4, 2.9))], wall); B_("door", [((2.55, Dh / 2 - .22, 1.0), (.9, .05, 2.0))], dark, 0); B_("doorfr", [((2.05, Dh / 2 - .24, 1.02), (.09, .09, 2.1)), ((3.05, Dh / 2 - .24, 1.02), (.09, .09, 2.1)), ((2.55, Dh / 2 - .24, 2.08), (1.09, .09, .09))], wood)
    px = [-Lh / 2 + .15, -1.35, 1.25, Lh / 2 - .15]; B_("posts", [((x, -Dh / 2 + .15, 1.28), (.15, .15, 2.56)) for x in px], post, .012); B_("beam", [((0, -Dh / 2 + .15, 2.62), (Lh + .3, .14, .16)), ((0, 0, 2.95), (Lh, .10, .14))] + [((x, 0, 2.70), (.10, Dh - .1, .13)) for x in px], wood)
    rz, ez, ov = 4.15, 2.62, .75; x1 = Lh / 2 + .5
    for s in (-1, 1): ye = s * (Dh / 2 + ov); zz = ez - (rz - ez) * ov / (Dh / 2); sl = math.hypot(Dh / 2 + ov, rz - zz); W = lambda a, b, c: (hx + a, hy + b, fz + c); Q.quad(f"ACV_eat_roof{s}", [W(-x1, 0, rz), W(x1, 0, rz), W(x1, ye, zz), W(-x1, ye, zz)], [(0, 0), (2 * x1, 0), (2 * x1, sl), (0, sl)], tile, .07); [Q.quad(f"ACV_eat_gab{s}{q}", [W(q * Lh / 2, -Dh / 2, ez), W(q * Lh / 2, Dh / 2, ez), W(q * Lh / 2, 0, rz - .05)], [(0, 0), (Dh, 0), (Dh / 2, 1.5)], wall) for q in (-1, 1) if s == 1]; Q.tubes(f"ACV_eat_raft{s}", [([W(-x1 + .25 + .62 * k, 0, rz - .08), W(-x1 + .25 + .62 * k, ye * .985, zz - .07)], .035, .035, 6) for k in range(14)], wood)
    C.cyl("ACV_eat_ridge", (hx - x1, hy, fz + rz + .02), (hx + x1, hy, fz + rz + .02), .11, tile, seg=8)
    B_("counter", [((-1.6, 1.55, .46), (3.4, .62, .92))], wall, .02); B_("ctop", [((-1.6, 1.55, .94), (3.55, .72, .05))], floor, .012); B_("shelf", [((-1.6, Dh / 2 - .33, 1.62), (3.2, .26, .035)), ((-3.0, Dh / 2 - .3, 1.52), (.04, .2, .2)), ((-.2, Dh / 2 - .3, 1.52), (.04, .2, .2))], wood)
    for a, r_, h_ in ((-2.75, .21, .27), (-2.1, .26, .33), (-1.42, .19, .23), (-.75, .23, .30)): vessel(hx + a, hy + 1.55, fz + .965, r_, h_, steel)
    [tumbler_(hx - 2.7 + .13 * k, hy + Dh / 2 - .32, fz + 1.64, steel) for k in range(9)]; tx, ty = hx + .55, hy - 1.05; table("ACV_eat_table", tx, ty, fz, 1.75, .74, .76, wood); bench("ACV_eat_bench1", tx, ty - .66, fz, 1.6, wood); bench("ACV_eat_bench2", tx, ty + .66, fz, 1.6, wood); table("ACV_eat_table2", hx - 2.35, ty + .1, fz, 1.5, .72, .76, wood, .03); bench("ACV_eat_bench3", hx - 2.35, ty - .56, fz, 1.4, wood, -.04)
    lf = solid("ACV_plate_leaf", "#5f7a45", .42); lf.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = .15; leaf_plate(tx - .12, ty - .02, fz + .762, .06, lf, solid("ACV_plate_rib", "#a7ad7c", .5)); tumbler_(tx + .48, ty + .13, fz + .762, steel); jug = K.lathe("ACV_steel_jug", [(0, 0), (.055, 0), (.075, .03), (.085, .09), (.07, .16), (.048, .20), (.052, .225), (.056, .23), (.044, .222), (.04, .19), (0, .15)], steel, 32); jug.location = (tx + .66, ty - .12, fz + .762)
    dd = Q.photo_grey("ACV_eat_dado", "painted_plaster_wall", "#33413c", "#5c6d65", (.45, .8), .6, nstr=.4); B_("dadob", [((0, Dh / 2 - .208, .58), (Lh - .4, .016, 1.16)), ((-Lh / 2 + .208, .55, .58), (.016, Dh - 1.2, 1.16)), ((Lh / 2 - .208, 1.2, .58), (.016, Dh - 2.4, 1.16))], dd, 0); bulb("ACV_bulb_eat", (tx - .05, ty + .25, fz + 2.02), E("BULB", "88"), r=.034, strength=26, cord=.72, soft=.05); log("house")
    # dark trunks on our side of the road, woods behind the house, a pole
    TP, LF = woods(); T.plant("ACV_wood_near", LF, [(-8.7, -4.35, 0, 11.5), (-5.0, -4.7, 1, 12.0), (-2.35, -4.25, 2, 11.0), (4.9, -4.9, 0, 12), (8.8, -4.4, 1, 11.5)], gz, .15, .05, seed=8); T.plant("ACV_wood_back", LF, [(-7.5, 10.5, 1, 11), (-9.5, 15, 0, 12), (7.8, 12.0, 2, 11), (-3, 14.8, 2, 12.5), (2.5, 15.5, 0, 13), (11.5, 9.0, 0, 11), (-13, 9, 2, 11), (15, 14, 1, 12), (6.5, 18, 1, 13), (-17, 13, 0, 12), (20, 11, 2, 12)], gz, .15, .06, seed=9); T.plant("ACV_wood_bush", LF, [(-4.6, 5.6, 5, 1.2), (6.4, 5.4, 5, 1.1), (7.4, 8.4, 5, 1.6), (-5.6, 8.2, 5, 1.8), (-9.5, 5.4, 5, 1.4), (10.5, 5.6, 5, 1.4)], gz, .12, .05, .85, seed=3, feet=False)
    rn = np.random.default_rng(4); X, Y_ = rn.uniform(-58, 58, 420), rn.uniform(18, 88, 420); C.scatter("ACV_wood_far", TP, X.astype(np.float32), Y_.astype(np.float32), rn.choice((0, 1, 2, 3, 4), len(X)).astype(np.int32), rn.uniform(8, 13, len(X)).astype(np.float32), rn.uniform(0, 6.28, len(X)).astype(np.float32), z=(C.ground_z(FL, X, Y_) - .2).astype(np.float32))
    pm = Q.photo_grey("ACV_pole_grey", "concrete_wall_006", "#3d3f3b", "#66675f", (.8, .95), .5); a = pole("ACV_pole_a", -7.2, 4.3, .1, 7.6, pm, math.pi / 2); b = pole("ACV_pole_b", 21, 4.3, .1, 7.6, pm, math.pi / 2); wires("ACV_wires", [((-40, 4.3, 7.7), math.pi / 2), a, b], solid("ACV_wire", "#0e1111", .6), .6)
    C.light("night", key_energy=E("KEY", ".50"), key_rot=(50, 0, 150), world_strength=E("WORLD", ".13"), haze=((0, 12, 4.5), (90, 44, 10), E("HAZE", ".006"))); P.mist_cards((0, -7, 1.6), (0, 8, 1.6), ((24, .035, .30, 6), (32, .055, .55, 10), (46, .085, .85, 16)))
    # headlights go by behind us: a pair of soft lamps on the road behind the camera, left to right
    n = FRAMES; f0, f1 = int(E("SW0", "150")), int(E("SW1", "262"))
    for s in (0, 1):
        l = K.lamp(f"ACV_sweep_{s}", "SPOT", (-30, -11.5, .85), 1, (1.0, .86, .62), None, spot_size=math.radians(74), spot_blend=.8, shadow_soft_size=.09); l.visible_camera = False
        for f in list(range(f0, f1 + 1, 3)):
            u = (f - f0) / (f1 - f0); x = -34 + 52 * u - 1.3 * s; l.location = (x, -11.5, .85); d = Vector((math.cos(math.radians(24)), math.sin(math.radians(24)), -.01)); l.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); l.data.energy = E("SWEEP", "1500") * math.sin(math.pi * u) ** 1.3; l.keyframe_insert("location", frame=f); l.keyframe_insert("rotation_euler", frame=f); l.data.keyframe_insert("energy", frame=f)
    fly([(0, (-10.2, -6.9, 1.45), (-5.4, 5.0, 1.65), (.8, 6.4, 1.3)), (.42, (-4.6, -6.5, 1.42), (-1.0, 6.0, 1.65), (1.2, 6.5, 1.3)), (.70, (-.6, -4.6, 1.50), (1.1, 6.4, 1.60), (1.5, 6.5, 1.3)), (1, (1.22, 3.35, 2.03), (1.70, 6.6, 1.58), (1.65, 6.55, 1.28))], 32, 4.0, r=.20, even=1)
    wrap(["ACV_eat_wood", "ACV_eat_post", "ACV_eat_floor", "ACV_steel", "ACV_plate"], ["ACV_bulb"], KEEP + ["ACV_eat_wall", "ACV_eat_dado"], E("EXP", ".95"), ARGS, log, sat=.10, ssat=.5, sup=.88, warm_emit=["ACV_bulb"])


def tumbler_(x, y, z, mat, s=1.0):
    o = K.lathe("ACV_steel_tumbler", [(0, 0), (.026 * s, 0), (.028 * s, .004), (.036 * s, .098 * s), (.0385 * s, .100 * s), (.034 * s, .097 * s), (.026 * s, .010 * s), (0, .009 * s)], mat, 32); o.location = (x, y, z); return o


def villa(nm, x, y, yaw, w, trim, dark, lit=None, lits=(), W_=9.0, D_=7.0, balcony=True, h=3.25, bars=6):
    """a plain 2-floor town house of the 70s: flat roof, sunshades, a small balcony. Local -y = its front. Windows: (floor, x, width, height); those in `lits` get the lit pane"""
    Mv = at(x, y, 0, yaw); it = [((0, D_ / 2, h + .35), (W_, D_, 2 * h + .7)), ((0, D_ / 2, 2 * h + .95), (W_ + .1, D_ + .1, .10))]; o = Y.boxes(nm, it, w); o.matrix_world = Mv
    it = [((0, .10, 2 * h + 1.25), (W_, .2, .7)), ((-W_ / 2 + .1, D_ / 2, 2 * h + 1.25), (.2, D_, .7)), ((W_ / 2 - .1, D_ / 2, 2 * h + 1.25), (.2, D_, .7))]; o = Y.boxes(nm + "_par", it, w); o.matrix_world = Mv; q = Y.boxes(nm + "_trim", [((0, -.02, 2 * h + 1.62), (W_ + .16, .36, .09)), ((0, -.10, h + .52), (W_ + .1, .3, .16)), ((0, -.04, .28), (W_ + .06, .14, .56))], trim, .01); q.matrix_world = Mv; out = {}
    for fl, wx, ww, hh in ((0, W_ * .30, 1.5, 1.35), (1, W_ * .28, 1.35, 1.35), (1, W_ * .02, 1.35, 1.35)) if balcony else ((0, W_ * .28, 1.4, 1.3), (0, -W_ * .28, 1.4, 1.3), (1, W_ * .28, 1.4, 1.3), (1, -W_ * .28, 1.4, 1.3)):
        Mw = Mv @ at(wx, 0, .55 + fl * (h + .05) + .95); on = (fl, round(wx, 2)) in lits; p, fr = window(f"{nm}_w{fl}{int(wx * 10)}", Mw, ww, hh, lit if on else dark, trim, bars=bars, d=.12); out[(fl, round(wx, 2))] = (Mw, p, hh, ww); q = Y.boxes(f"{nm}_shade{fl}{int(wx * 10)}", [((0, -.30, hh + .20), (ww + .5, .62, .07))], trim, .008); q.matrix_world = Mw
    Md = Mv @ at(-W_ * .24, 0, .55); q = Y.boxes(nm + "_door", [((0, -.02, 1.05), (1.0, .05, 2.1))], dark); q.matrix_world = Md; q = Y.boxes(nm + "_doorfr", [((-.55, -.05, 1.07), (.10, .12, 2.2)), ((.55, -.05, 1.07), (.10, .12, 2.2)), ((0, -.05, 2.18), (1.2, .12, .10)), ((0, -.55, -.10), (2.0, 1.1, .20)), ((0, -.95, -.32), (2.4, .7, .24))], trim, .01); q.matrix_world = Md
    if balcony:
        Mb = Mv @ at(-W_ * .24, 0, h + .55); zb = 0; bw = W_ * .46; it = [((0, -.75, .0), (bw, 1.55, .16)), ((0, -1.48, .98), (bw, .12, .10)), ((-bw / 2 + .06, -.75, .98), (.12, 1.5, .10)), ((bw / 2 - .06, -.75, .98), (.12, 1.5, .10)), ((0, -1.48, .12), (bw, .12, .10))] + [((sx * (bw / 2 - .08), -1.45, -(h + .55) / 2 + .0), (.20, .20, h + .3)) for sx in (-1, 1)]; q = Y.boxes(nm + "_balc", it, trim, .01); q.matrix_world = Mb
        bal = [([(-bw / 2 + .16 + .17 * k, -1.48, .15 + z) for z in np.linspace(0, .80, 12)], 1, 1, 10) for k in range(int((bw - .2) / .17))]; pr = [.030, .034, .026, .034, .046, .052, .050, .042, .032, .026, .034, .030]; V, F = [], []
        for pts, *_ in bal:
            b0 = len(V); V += [(p[0] + pr[i] * math.cos(a), p[1] + pr[i] * math.sin(a), p[2]) for i, p in enumerate(pts) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]; F += [(b0 + i * 8 + j, b0 + i * 8 + (j + 1) % 8, b0 + (i + 1) * 8 + (j + 1) % 8, b0 + (i + 1) * 8 + j) for i in range(11) for j in range(8)]
        q = K.mesh(nm + "_balu", V, F, trim); q.matrix_world = Mb; Md2 = Mv @ at(-W_ * .24, 0, h + .63); q = Y.boxes(nm + "_bdoor", [((0, -.02, 1.02), (1.1, .05, 2.04))], dark); q.matrix_world = Md2; q = Y.boxes(nm + "_bdoorfr", [((-.60, -.05, 1.04), (.10, .12, 2.14)), ((.60, -.05, 1.04), (.10, .12, 2.14)), ((0, -.05, 2.12), (1.3, .12, .10)), ((0, -.05, 1.02), (.06, .08, 2.0))], trim, .01); q.matrix_world = Md2
    return Mv, out


def grille(name, w, h, mat, step=.125, r=.0105, z0=.10):
    """1 wing of an iron gate; its hinge at x=0, it runs to +x"""
    runs = [([(step * .5 + step * k, 0, z0), (step * .5 + step * k, 0, h + .10 + .10 * math.sin(math.pi * (step * k) / w))], r, r * .8, 7) for k in range(int(w / step))]; o = Q.tubes(name + "_bars", runs, mat); q = Y.boxes(name + "_rails", [((w / 2, 0, z0), (w, .035, .05)), ((w / 2, 0, h * .55), (w, .03, .045)), ((w / 2, 0, h), (w, .03, .045)), ((.02, 0, h / 2), (.045, .045, h)), ((w - .02, 0, h / 2), (.045, .045, h))], mat, .004); e = bpy.data.objects.new(name, None); C.col().objects.link(e); o.parent = q.parent = e; return e


def sitting_(kind, view, size, hip, top, turn=0, nod=0):
    """a man of the figures folder, sitting, as a flat outline: the points (along the car, up) or (across the car, up) that his body covers"""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figures")); import people3d as PP
    me = PP.load(kind); a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); a = a.reshape(-1, 3).astype(np.float64); hd = a[:, 2] > .86; c = a[hd].mean(0)
    for ax, d in ((2, turn), (0, -nod)):
        if d: t = math.radians(d); i, j = ((1, 2), (2, 0), (0, 1))[ax]; w = SS((a[:, 2] - .82) / .05) * (np.hypot(a[:, 0] - c[0], a[:, 1] - c[1]) < .14); q = a - c; r = q.copy(); r[:, i] = q[:, i] * math.cos(t) - q[:, j] * math.sin(t); r[:, j] = q[:, i] * math.sin(t) + q[:, j] * math.cos(t); a = a + (r - q) * w[:, None]
    f = np.array([p.vertices[:3] for p in me.polygons]); u = (a[:, 1] - c[1]) if view == "side" else -(a[:, 0] - c[0]); P_ = np.stack([hip + u * size, top - (a[:, 2].max() - a[:, 2]) * size], 1); return P_[f]


def fill_(T_, X, Z):
    """triangles -> 0..1 on the grid of the window picture (drawn 2 times finer, then made smaller: soft edges)"""
    h, w = X.shape; W2, H2 = w * 2, h * 2; m = np.zeros((H2, W2), bool); x0, x1, z0, z1 = X[0, 0], X[0, -1], Z[0, 0], Z[-1, 0]; px = (T_[..., 0] - x0) / (x1 - x0) * (W2 - 1); py = (T_[..., 1] - z0) / (z1 - z0) * (H2 - 1); ok = (px.max(1) > 0) & (px.min(1) < W2) & (py.max(1) > 0) & (py.min(1) < H2)
    for a in np.linspace(0, 1, 7):      # the triangles are smaller than 7 points: points on them are enough
        for b in np.linspace(0, 1 - a, 7): x_ = (px[ok] @ np.array([a, b, 1 - a - b])).round().astype(int); y_ = (py[ok] @ np.array([a, b, 1 - a - b])).round().astype(int); g = (x_ >= 0) & (x_ < W2) & (y_ >= 0) & (y_ < H2); m[y_[g], x_[g]] = True
    for _ in range(3): m[1:-1, 1:-1] |= (m[:-2, 1:-1] & m[2:, 1:-1]) | (m[1:-1, :-2] & m[1:-1, 2:])      # small holes
    return m.reshape(h, 2, w, 2).mean((1, 3))


def car_():
    """the white car, its middle on 0,0, forward = +x, with a small lamp on inside"""
    wh = solid("ACV_car_white", "#cfd0ca", .32); gl = bpy.data.materials.new("ACV_lit_carglass"); gl.use_nodes = True; N, L = gl.node_tree.nodes, gl.node_tree.links; N.clear(); o = N.new("ShaderNodeOutputMaterial"); ad = N.new("ShaderNodeAddShader"); em = N.new("ShaderNodeEmission"); em.inputs[0].default_value = (1.0, .66, .32, 1); gs = N.new("ShaderNodeBsdfGlossy"); gs.inputs["Roughness"].default_value = .06; gs.inputs[0].default_value = (.10, .11, .11, 1); tc = N.new("ShaderNodeTexCoord"); d = N.new("ShaderNodeVectorMath"); d.operation = "DISTANCE"; d.inputs[1].default_value = (-.15, 0, 1.52); L.new(tc.outputs["Object"], d.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs[1].default_value = .55; mr.inputs[2].default_value = 1.25; mr.inputs[3].default_value = 1; mr.inputs[4].default_value = .10; L.new(d.outputs["Value"], mr.inputs[0]); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = E("CABIN", ".24" if SHOT == "CARGO" else ".50"); mu.label = "ACV_strength"; L.new(mr.outputs[0], mu.inputs[0]); L.new(mu.outputs[0], em.inputs[1]); L.new(em.outputs[0], ad.inputs[0]); L.new(gs.outputs[0], ad.inputs[1])
    # the glass ends on straight lines: the shader draws the paint above and below them
    sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0]); e1, e2 = N.new("ShaderNodeMapRange"), N.new("ShaderNodeMapRange"); e1.inputs[1].default_value, e1.inputs[2].default_value = 1.080, 1.085; e2.inputs[1].default_value, e2.inputs[2].default_value = 1.436, 1.430; [L.new(sp.outputs[2], q.inputs[0]) for q in (e1, e2)]; mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; L.new(e1.outputs[0], mm.inputs[0]); L.new(e2.outputs[0], mm.inputs[1]); pb = N.new("ShaderNodeBsdfPrincipled"); pb.inputs["Base Color"].default_value = (*lin("#cfd0ca"), 1); pb.inputs["Roughness"].default_value = .32; pb.inputs["Coat Weight"].default_value = .3; ms = N.new("ShaderNodeMixShader"); L.new(mm.outputs[0], ms.inputs[0]); L.new(pb.outputs[0], ms.inputs[1]); L.new(ad.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], o.inputs[0])
    # the side windows (27 Dec, seen at full size: 2 flat orange cards): slanted pillars, round corners, a thin bright frame, the backs of 2 empty seats and the wheel against the light. 1 small picture: R = glass, G = frame, B = how bright
    W_, H_ = 1536, 384; X, Z = np.meshgrid((np.arange(W_) + .5) / W_ * 2.4 - 1.2, (np.arange(H_) + .5) / H_ * .6 + .98)
    def pane(xb0, xb1, xt0, xt1, r, z0=1.094, z1=1.424, X=X): t = (Z - z0) / (z1 - z0); l, q = xb0 + (xt0 - xb0) * t, xb1 + (xt1 - xb1) * t; qx, qz = np.abs(X - (l + q) / 2) - (q - l) / 2 + r, np.abs(Z - (z0 + z1) / 2) - (z1 - z0) / 2 + r; return np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0) - r
    def bar(x0, z0, x1, z1, r, X=X): t = np.clip(((X - x0) * (x1 - x0) + (Z - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1); return np.hypot(X - x0 - t * (x1 - x0), Z - z0 - t * (z1 - z0)) - r
    D_ = np.minimum(pane(-.785, -.115, -.690, -.115, .062), pane(-.005, .565, -.005, .425, .050)); seat = np.minimum.reduce([bar(.13, .98, .055, 1.225, .058), bar(-.62, .98, -.71, 1.215, .062), bar(.385, 1.13, .445, 1.275, .007), bar(.52, 1.02, .62, 1.10, .060)]); dark_ = np.clip(.5 - seat / .016, 0, 1)
    if E("MEN", "0"):      # version 2: who sits in it. From the side they look forward: only the black outline of forehead, nose and chin
        for kind, x_, top_, size_, tn, nd in (("man-lungi-sitting", E("M1X", ".215"), E("M1Z", "1.408"), 1.62, 0, 2), ("leader-tall-sitting", E("M2X", "-.455"), E("M2Z", "1.398"), 1.60, 0, 6)): dark_ = np.maximum(dark_, fill_(sitting_(kind, "side", size_, x_, top_, tn, nd), X, Z))
    fall = .22 + .78 * np.exp(-((X + .12) / .52) ** 2 - ((Z - 1.47) / .30) ** 2)
    # the back window and the windscreen the same way, in (y, z): the top of the back seat and 2 front seats stand dark in it
    Y2 = X / 1.5; D2 = pane(-.455, .455, -.355, .355, .085, 1.115, 1.405, Y2); seat2 = np.minimum.reduce([bar(-.36, 1.05, .36, 1.05, .125, Y2), bar(-.33, 1.05, -.25, 1.05, .185, Y2), bar(.25, 1.05, .33, 1.05, .185, Y2)]); dark2 = np.clip(.5 - seat2 / .022, 0, 1)
    if E("MEN", "0"):      # from behind: the driver on the right (-y), 1 man in the back on the left, nearer and so a little bigger
        for kind, y_, top_, size_ in (("man-lungi-sitting", E("B1Y", "-.255"), E("B1Z", "1.352"), 1.30), ("leader-tall-sitting", E("B2Y", ".215"), E("B2Z", "1.392"), 1.62)): dark2 = np.maximum(dark2, fill_(sitting_(kind, "back", size_, y_, top_), Y2, Z))
    fall2 = .30 + .70 * np.exp(-(Y2 / .42) ** 2 - ((Z - 1.42) / .24) ** 2)
    def tex(nm, D, br, axis, kx):
        im_ = bpy.data.images.new(nm, W_, H_, alpha=True, is_data=True); im_.pixels.foreach_set(np.dstack([np.clip(.5 - D / .003, 0, 1), np.clip(1.6 - np.abs(D - .0065) / .0042, 0, 1), br, np.ones_like(X)]).astype(np.float32).ravel()); im_.pack()
        cb = N.new("ShaderNodeCombineXYZ"); L.new(sp.outputs[axis], cb.inputs[0]); L.new(sp.outputs[2], cb.inputs[1]); mp_ = N.new("ShaderNodeMapping"); mp_.inputs["Location"].default_value = (.5, -.98 / .6, 0); mp_.inputs["Scale"].default_value = (kx / 2.4, 1 / .6, 1); L.new(cb.outputs[0], mp_.inputs["Vector"]); tx = N.new("ShaderNodeTexImage"); tx.image = im_; tx.extension = "EXTEND"; L.new(mp_.outputs[0], tx.inputs[0]); q = N.new("ShaderNodeSeparateColor"); L.new(tx.outputs[0], q.inputs[0]); return q
    rgb = tex("ACV_carwindow", D_, fall * (1 - (.97 if E("MEN", "0") else .90) * dark_), 0, 1.0); rg2 = tex("ACV_carwindow_back", D2, fall2 * (1 - (.95 if E("MEN", "0") else .82) * dark2), 1, 1.5)
    sn = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Normal"], sn.inputs[0]); ab_ = N.new("ShaderNodeMath"); ab_.operation = "ABSOLUTE"; L.new(sn.outputs[1], ab_.inputs[0]); sd = N.new("ShaderNodeMath"); sd.operation = "GREATER_THAN"; sd.inputs[1].default_value = .62; L.new(ab_.outputs[0], sd.inputs[0])
    def mixf(a_, b_): m_ = N.new("ShaderNodeMix"); m_.data_type = "FLOAT"; L.new(sd.outputs[0], m_.inputs[0]); L.new(a_, m_.inputs[2]); L.new(b_, m_.inputs[3]); return m_.outputs[0]
    L.new(mixf(rg2.outputs[0], rgb.outputs[0]), ms.inputs[0]); m5 = N.new("ShaderNodeMath"); m5.operation = "MULTIPLY"; L.new(mu.outputs[0], m5.inputs[0]); L.new(mixf(rg2.outputs[2], rgb.outputs[2]), m5.inputs[1]); L.new(m5.outputs[0], em.inputs[1])
    cr_ = N.new("ShaderNodeBsdfPrincipled"); cr_.inputs["Base Color"].default_value = (*lin("#b9bdba"), 1); cr_.inputs["Metallic"].default_value = 1; cr_.inputs["Roughness"].default_value = .22; m6 = N.new("ShaderNodeMixShader"); L.new(mixf(rg2.outputs[1], rgb.outputs[1]), m6.inputs[0]); L.new(ms.outputs[0], m6.inputs[1]); L.new(cr_.outputs[0], m6.inputs[2]); L.new(m6.outputs[0], o.inputs[0])
    dk = solid("ACV_car_dark", "#14171a", .6); ch = solid("ACV_car_chrome", "#b9bdba", .18, 1.0); parts = Y.ambassador((wh, gl, dk, ch)); root = bpy.data.objects.new("ACV_car_root", None); C.col().objects.link(root)
    for q in parts: q.parent = root
    cab = next(q for q in parts if q.name.startswith("ACV_car_cabin"))
    for p in cab.data.polygons:
        x, y, z = p.center
        if 1.0 < z < 1.50 and not (-.90 < x < -.80 and abs(y) > .4) and not (-.10 < x < -.02 and abs(y) > .4) and not (.58 < x and abs(y) > .53) and not (x <= -.90 and abs(y) > .50): p.material_index = 1
    it = [((.0, s * .57, 1.33), (.045, .02, .40)) for s in ()]; ta = emit("ACV_car_tail", "#7d1208", E("TAIL", "2.2")); tl = [Y.ell("ACV_car_taillamp", (-2.04, s * .60, .735), (.07, .10, .13), ta, 16, 10) for s in (-1, 1)]; hd = emit("ACV_lit_head", "#ffe6b8", 9); hl = [Y.ell("ACV_car_headglass", (2.118, s * .585, .795), (.035, .165, .165), hd, 18, 12) for s in (-1, 1)]
    for q in tl + hl: q.parent = root
    return root, mu, tl, hl, ta


def chennai():
    road = Q.photo_grey("ACV_road_tar", "asphalt_02", "#1f2423", "#3f4441", (.20, .5), .6); Q.wet(road, .33, .40, .55, .028, .5); pav = Q.photo_grey("ACV_pave", "concrete_floor_worn_001", "#474943", "#77766b", (.35, .75), .5, nstr=.6); Q.wet(pav, .6, .48, .6, .07, .55); wl = [Q.photo_grey(f"ACV_villa_wall{i}", s, a, b, (.75, .95), .6, nstr=.5) for i, (s, a, b) in enumerate((("painted_plaster_wall", "#5f625d", "#969a92"), ("white_plaster_02", "#74776f", "#abada3"), ("beige_wall_001", "#59594f", "#8d8b7e")))]; [Q.rain(w, amt=.5, wide=.5, speck=.12) for w in wl]; trim = Q.photo_grey("ACV_villa_trim", "concrete_wall_006", "#5d605a", "#92938a", (.75, .95), .7, nstr=.4); dark = solid("ACV_villa_dark", "#0e1213", .35); iron = solid("ACV_gate_iron", "#101314", .45, .5); pm = Q.photo_grey("ACV_pole_grey", "concrete_wall_006", "#474a46", "#74766f", (.8, .95), .5)
    # the street runs along x: our side y < 1.6, the other side y > 8.8
    C.plane("ACV_road", -90, 260, 1.6, 8.8, 0, road, 1, 1); C.box("ACV_pav_a", (85, .55, .07), (350, 2.1, .17), pav, .02); C.box("ACV_pav_b", (85, 9.95, .07), (350, 2.3, .17), pav, .02); C.plane("ACV_ground_b", -90, 260, 11, 60, .02, pav, 1, 1); C.plane("ACV_ground_a", -90, 260, -40, -.4, .02, pav, 1, 1); [Y.boxes(f"ACV_kerb{s}", [((-60 + 1.2 * k + .6, s, .06), (1.17, .18, .22)) for k in range(190)], trim, .012) for s in (1.55, 8.85)]
    lit, st = glow("ACV_lit_pane", (1.0, .62, .27), .55); xs = [-34, -22.5, -11.2, .6, 12.6, 24.6, 37, 50, 63, 76, 90, 104]
    for i, x in enumerate(xs):      # the other side: compound walls with gates, 2-floor houses behind them
        villa(f"ACV_villa_{i}", x, 15.2 + (i % 3) * .9, 0, wl[i % 3], trim, dark, lit, ((1, 2.52),) if i == 4 else (), W_=9 if i % 2 else 9.4, balcony=i % 3 != 2, bars=5); a, b = x - 5.7, x + 5.9; g = x + 2.6 * (-1) ** i; Y.boxes(f"ACV_cwall_{i}", [(((a + g - 1.5) / 2, 11.2, .85), (g - 1.5 - a, .22, 1.7)), (((g + 1.5 + b) / 2, 11.2, .85), (b - g - 1.5, .22, 1.7)), ((g - 1.62, 11.2, 1.05), (.36, .36, 2.1)), ((g + 1.62, 11.2, 1.05), (.36, .36, 2.1))], wl[(i + 1) % 3], .01); Y.boxes(f"ACV_cwallcap_{i}", [(((a + g - 1.5) / 2, 11.2, 1.74), (g - 1.4 - a, .32, .08)), (((g + 1.5 + b) / 2, 11.2, 1.74), (b - g - 1.4, .32, .08)), ((g - 1.62, 11.2, 2.14), (.46, .46, .10)), ((g + 1.62, 11.2, 2.14), (.46, .46, .10))], trim, .01); [setattr(q, "matrix_world", at(g + s * 1.44, 11.2, .08, 0 if s < 0 else math.pi)) for s in (-1, 1) for q in (grille(f"ACV_gate_{i}{s}", 1.42, 1.65, iron),)]
    for i, x in enumerate(xs):      # our side, seen only when the car drives off
        if i in (2, 3): continue
        Y.boxes(f"ACV_ownwall_{i}", [((x, -.75, .95), (11.4, .24, 1.9)), ((x, -.75, 1.94), (11.4, .34, .09))], wl[i % 3], .01); villa(f"ACV_ownvilla_{i}", x, -5.6, math.pi, wl[(i + 2) % 3], trim, dark, W_=9.2, balcony=i % 2 == 0, bars=4)
    TP, LF = woods(); T.plant("ACV_wood_street", LF, [(-13.5, 9.95, 0, 11.5), (6.9, 10.0, 1, 12.0), (19.5, 9.95, 2, 12), (33, 10, 0, 12.5), (47, 10, 1, 12), (60, 10, 2, 13), (-6.8, -.1, 2, 11.5), (17.5, -.05, 0, 12), (31, 0, 1, 12.5), (45, 0, 2, 12), (58, 0, 0, 13), (74, 10, 0, 13), (76, 0, 1, 13), (94, 10, 1, 13), (92, 0, 2, 13)], lambda x, y: .12, .1, .05, seed=5); T.plant("ACV_wood_garden", LF, [(-5.0, 13.2, 5, 2.2), (4.6, 13.0, 5, 2.0), (9.0, 13.3, 5, 2.4), (17, 13.2, 5, 2.2), (-16, 13.2, 5, 2.3)], lambda x, y: .02, .1, .05, .8, seed=6, feet=False)
    for k, x in enumerate((-20.5, 3.2, 27, 51, 75, 99, 123)): lamp_post(f"ACV_lamp_{k}", x, 9.35, .15, 7.2, pm, -1, E("TUBE", "330"), math.pi / 2)
    # our own gate: 2 pillars, 2 wings, we stand inside in the dark
    if SHOT == "CAR": Y.boxes("ACV_own_pillar", [((-2.35, -.75, 1.15), (.46, .46, 2.3)), ((2.55, -.75, 1.15), (.46, .46, 2.3)), ((-6.6, -.75, .95), (8.1, .24, 1.9)), ((6.8, -.75, .95), (8.1, .24, 1.9)), ((-2.35, -.75, 2.36), (.58, .58, .12)), ((2.55, -.75, 2.36), (.58, .58, .12))], wl[1], .012); [setattr(q, "matrix_world", Matrix.Translation((x, -.75, .10)) @ Matrix.Rotation(a, 4, "Z")) for x, a, q in ((-2.10, 0, grille("ACV_gate_own1", 2.18, 1.85, iron)), (2.30, math.pi, grille("ACV_gate_own2", 2.18, 1.85, iron)))]
    root, cab, tl, hl, ta = car_(); n = FRAMES; CX, CY = E("CARX", "-.35"), 7.45; root.location = (CX, CY, 0)
    C.light("night", key_energy=E("KEY", ".42"), key_rot=(50, 0, 160), world_strength=E("WORLD", ".12"), haze=((60, 5, 4.6), (260, 30, 10), E("HAZE", ".0075")))
    if SHOT == "CAR":
        for q in hl: q.hide_render = True
        ta.node_tree.nodes["Emission"].inputs["Strength"].default_value = .25; P.mist_cards((0, -4, 1.5), (0, 10, 1.5), ((24, .03, .45, 9), (30, .05, .75, 13))); l = K.lamp("ACV_lit_cabin", "AREA", (CX - .15, CY - .86, 1.22), 3.2, (1.0, .66, .34), (CX - .15, CY - 3.0, -.4), size=.5); l.visible_camera = l.visible_glossy = False
        fly([(0, (-2.75, -3.05, 1.42), (-1.25, 6.0, 1.12), (-.35, 6.6, 1.1)), (.5, (-1.0, -3.0, 1.42), (-.45, 6.5, 1.15), (-.35, 6.6, 1.1)), (1, (.95, -2.2, 1.46), (.10, 7.2, 1.18), (-.35, 6.6, 1.1))], 36, 2.8, r=.24)
    else:
        P.mist_cards((-9, 6, 1.4), (60, 5, 1.6), ((80, .035, .30, 9), (120, .06, .60, 16), (170, .085, .9, 24))); v = 0.0; x = CX; xs_ = []
        for f in range(1, n + 1):      # it pulls out, straightens, runs down the street
            t = max(0, (f - 26) / 24); x = CX + (1.05 * t * t if t < 5 else 26.25 + 10.5 * (t - 5)); xs_.append(x); yy = CY - 1.35 * float(SS((x - CX) / 11)); yy2 = CY - 1.35 * float(SS((x + .4 - CX) / 11)); root.location = (x, yy, 0); root.rotation_euler.z = math.atan2(yy2 - yy, .4); root.keyframe_insert("location", frame=f); root.keyframe_insert("rotation_euler", frame=f)
        for s in (-1, 1): l = K.lamp(f"ACV_lit_beam{s}", "SPOT", (2.2, s * .58, .80), E("BEAM", "900"), (1.0, .88, .66), (14, s * .8, 0), spot_size=math.radians(52), spot_blend=.7, shadow_soft_size=.06); l.parent = root; l.visible_camera = False
        cam = lambda f: xs_[min(n - 1, max(0, f - 1))]; stop = E("FOLLOW", "9.5"); px = [min(stop, (cam(f - 10) - CX)) for f in range(1, n + 1)]; ker = np.hanning(61); ker /= ker.sum(); px = np.convolve(np.pad(px, 30, "edge"), ker, "valid"); fly([(0, (-7.3, 5.75, 1.18), (0, 6.75, .92), (-2.4, 7.3, .9)), (.5, (-6.3, 5.6, 1.22), (12, 6.1, 1.15), (12, 6, 1)), (1, (-5.9, 5.45, 1.28), (30, 5.7, 1.6), (40, 6, 1.2))], 38, 4.5, warp=lambda x: ease(x, .2), shake=lambda f: Vector((float(px[f - 1]), 0, 0)))
        fo_ = bpy.data.objects["cam_focus"]; ca_ = bpy.context.scene.camera      # the focus goes with the car (the camera moves 9.5 m on its own: a fixed point would end up behind the lens), from 12 m on the whole street is sharp
        for f in range(1, n + 1): bpy.context.scene.frame_set(f); fo_.location = (min(xs_[f - 1] - 2.15, ca_.matrix_world.translation.x + 12), CY - 1.35 * float(SS((xs_[f - 1] - CX) / 11)), .95); fo_.keyframe_insert("location", frame=f)
    wrap(["ACV_car"], ["ACV_lit"], KEEP, E("EXP", ".95"), ARGS, log, sat=.10, ssat=.5, sup=.9, warm_emit=["ACV_lit"])


def kovai():
    road = Q.photo_grey("ACV_road_tar", "asphalt_02", "#3a3f3e", "#676c69", (.45, .8), .6); Q.wet(road, .4, .5, .62, .06, .6); earth = Q.photo_grey("ACV_kov_earth", "gravelly_sand", "#57523f", "#8b846d", (.85, .98), .45, nstr=.7); w1 = Q.photo_grey("ACV_kov_wall", "white_plaster_02", "#a5a396", "#dcd9cc", (.75, .95), .6, nstr=.5); Q.rain(w1, amt=.35, wide=.5, speck=.10); wl = [Q.photo_grey(f"ACV_villa_wall{i}", s, a, b, (.75, .95), .6, nstr=.5) for i, (s, a, b) in enumerate((("painted_plaster_wall", "#77756b", "#aca99d"), ("beige_wall_001", "#716d61", "#a49e8f")))]; [Q.rain(w, amt=.45, wide=.5, speck=.12) for w in wl]; trim = Q.photo_grey("ACV_villa_trim", "concrete_wall_006", "#83827a", "#b7b4a8", (.75, .95), .7, nstr=.4); dark = solid("ACV_villa_dark", "#12171a", .22); iron = solid("ACV_gate_iron", "#1b2020", .5, .5); pm = Q.photo_grey("ACV_pole_grey", "concrete_wall_006", "#5b5d58", "#8a8b83", (.8, .95), .5)
    C.plane("ACV_kov_earth", -90, 90, -30, 160, 0, earth, 1, 1); C.plane("ACV_road", -90, 90, 1.0, 7.4, .02, road, 1, 1); lit, st = glow("ACV_lit_pane", (1.0, .58, .22), 1.6, .25); lit2, st2 = glow("ACV_lit_pane2", (1.0, .58, .22), 1.6, .25); n = FRAMES; HX = 1.4
    Mv, out = villa("ACV_kov_house", HX, 12.6, 0, w1, trim, dark, lit, ((1, 2.52),), W_=9.0, bars=7); Mw, p, hh, ww = out[(1, 2.52)]; d1 = area_data("ACV_lit_a", 1.3, 1.3, E("WIN", "42"), (1.0, .60, .25)); spill("ACV_lit_spill", Mw, hh, d1); Mw2, p2, hh2, ww2 = out[(1, .18)]; p2.data.materials.clear(); p2.data.materials.append(lit2); on = int(E("ON", "118")) if SHOT == "KOV2" else 9999; bake_(st2, [0.0 if f < on else 1.6 for f in range(1, n + 1)] if SHOT == "KOV2" else [0.0]); d2 = area_data("ACV_lit_b", 1.3, 1.3, 0, (1.0, .60, .25)); spill("ACV_lit_spill2", Mw2, hh2, d2)
    if SHOT == "KOV2": bake(d2, "energy", [0.0 if f < on else E("WIN", "42") for f in range(1, n + 1)])
    # the unlit panes: a faint curtain behind the lit ones
    for M_, w_, h_ in ((Mw, ww, hh), (Mw2, ww2, hh2)): cu = solid("ACV_kov_curtain", "#c9b48c", .9); V = [(-w_ / 2 + w_ * i / 60, -.020 + .010 * math.sin(i * .9) * (1 if i < 60 else 0), z) for z in (.02, h_ - .01) for i in range(24)]; q = K.mesh("ACV_lit_curtain", V, [(i, i + 1, 25 + i, 24 + i) for i in range(23)], cu); q.matrix_world = M_
    a, b = HX - 7.4, HX + 6.4; g = HX - 2.1; Y.boxes("ACV_kov_cwall", [(((a + g - 1.5) / 2, 9.0, .70), (g - 1.5 - a, .22, 1.4)), (((g + 1.5 + b) / 2, 9.0, .70), (b - g - 1.5, .22, 1.4)), ((g - 1.62, 9.0, .90), (.36, .36, 1.8)), ((g + 1.62, 9.0, .90), (.36, .36, 1.8))], w1, .01); Y.boxes("ACV_kov_cap", [(((a + g - 1.5) / 2, 9.0, 1.44), (g - 1.4 - a, .32, .08)), (((g + 1.5 + b) / 2, 9.0, 1.44), (b - g - 1.4, .32, .08)), ((g - 1.62, 9.0, 1.85), (.46, .46, .10)), ((g + 1.62, 9.0, 1.85), (.46, .46, .10))], trim, .01); [setattr(q, "matrix_world", at(g + s * 1.44, 9.0, .06, 0 if s < 0 else math.pi)) for s in (-1, 1) for q in (grille(f"ACV_gate_k{s}", 1.42, 1.35, iron),)]
    for i, (x, y_, w) in enumerate(((-15.5, 13.8, 0), (16.6, 13.0, 1), (29, 14, 0), (-28, 13.4, 1))): villa(f"ACV_villa_{i}", x, y_, 0, wl[w], trim, dark, W_=9.4, balcony=i % 2 == 1, bars=5); Y.boxes(f"ACV_cw_{i}", [((x, 9.2, .65), (11.2, .2, 1.3))], wl[1 - w], .01)
    TP, LF = woods(); T.plant("ACV_wood_kov", LF, [(-8.4, 11.6, 0, 9.5), (9.2, 11.4, 2, 9.0), (-10.8, 21.5, 1, 12), (4.5, 24, 0, 12.5), (12, 23, 1, 12), (-3.0, 25, 2, 12.5), (22, 20, 0, 12), (-21, 21, 2, 12)], lambda x, y: 0, .1, .06, seed=6); T.plant("ACV_wood_garden", LF, [(4.8, 10.6, 5, 1.5), (-4.9, 10.8, 5, 1.6), (6.8, 10.9, 5, 1.9), (2.9, 10.4, 5, 1.0)], lambda x, y: 0, .1, .05, .8, seed=4, feet=False); PL = Q.palms(); Q.put("ACV_palm_k", PL, [(-13.2, 18.5, -.1, 1, 1.0), (10.4, 19.0, -.1, 0, .95), (19, 24, -.1, 2, 1.0)], 4)
    sc_ = Y.scooter((solid("ACV_scooter_paint", "#7e8986", .35), solid("ACV_scooter_dark", "#1a1d1e", .6), solid("ACV_scooter_steel", "#a9aeac", .3, .9))); Y.place(sc_, (HX + .9, 10.4, .02), .25, .12, "ACV_scooter"); [setattr(o, "hide_render", True) for o in sc_]
    tp = [pole(f"ACV_pole_{k}", x, 8.1, 0, 7.8, pm, math.pi / 2) for k, x in enumerate((-10.4, 13.6))]; wires("ACV_wires", [((-40, 8.1, 7.9), math.pi / 2)] + tp + [((44, 8.1, 7.9), math.pi / 2)], solid("ACV_wire", "#101314", .6), .6); rn = np.random.default_rng(4); X, Y_ = rn.uniform(-88, 88, 260), rn.uniform(30, 150, 260); C.scatter("ACV_wood_far", TP, X.astype(np.float32), Y_.astype(np.float32), rn.choice((0, 1, 2, 3, 4), len(X)).astype(np.int32), rn.uniform(8, 13, len(X)).astype(np.float32), rn.uniform(0, 6.28, len(X)).astype(np.float32), z=np.full(len(X), -.2, np.float32))
    # the dark room we watch from: a wall with 1 open window, its grille, a curtain's edge
    if SHOT == "KOV":
        rm = solid("ACV_watch_wall", "#1d211f", .95); fr = solid("ACV_watch_frame", "#2a2620", .6); z0, z1, xa, xb = 3.62, 5.02, -1.05, 1.05; Y.wall("ACV_watch_wall", -6, 6, -1.6, 2.4, 6.6, .24, [(xa, xb, z0, z1)], rm); Y.boxes("ACV_watch_frame", [((xa + .04, -1.52, (z0 + z1) / 2), (.08, .14, z1 - z0)), ((xb - .04, -1.52, (z0 + z1) / 2), (.08, .14, z1 - z0)), ((0, -1.52, z0 + .04), (xb - xa, .14, .08)), ((0, -1.52, z1 - .04), (xb - xa, .14, .08)), ((0, -1.62, z0 - .03), (2.5, .30, .05))], fr, .006); Q.tubes("ACV_watch_bars", [([(xa + .26 * k, -1.50, z0 + .06), (xa + .26 * k, -1.50, z1 - .06)], .0085, .0085, 8) for k in range(1, 8)], solid("ACV_watch_iron", "#15181a", .5, .5))
        cl = solid("ACV_watch_curtain", "#3a3d38", .95); nn = 70; V = [(xb - .42 + .55 * i / nn + .012 * math.sin(i * .5 + z), -1.78 + .035 * math.sin(i * .62) + .012 * math.sin(i * .23 + 3 * z), z) for z in np.linspace(2.9, 5.35, 14) for i in range(nn + 1)]; K.mesh("ACV_watch_curtain", V, [(j * (nn + 1) + i, j * (nn + 1) + i + 1, (j + 1) * (nn + 1) + i + 1, (j + 1) * (nn + 1) + i) for j in range(13) for i in range(nn)], cl)
    SK = E("SKY", ".40"); LOWS, TOPS = (.47, .50, .49), (.15, .24, .28); Q.sky(TOPS, LOWS, SK, .62); s = Q.sun(E("SUN", ".55"), 14, 285, 12, (1.0, .74, .52)); s.visible_glossy = False
    if SHOT == "KOV": fly([(0, (-1.42, -3.45, 4.38), (-1.75, 12.6, 4.05), (1.6, 12.6, 5)), (.5, (-.62, -3.15, 4.38), (.55, 12.6, 4.15), (1.6, 12.6, 5)), (1, (.02, -2.62, 4.40), (2.05, 12.6, 4.45), (2.4, 12.6, 5))], 40, 3.2, r=.24)
    else: fly([(0, (3.4, -1.0, 2.0), (1.7, 12.6, 4.25), None)], 44)
    Q.air([m for m in bpy.data.materials if not m.name.startswith(("ACV_lit", "ACV_watch"))], E("A0", "16"), E("A1", "120"), E("AM", ".90"), tuple(E("MIST", "1.0") * v for v in LOWS), SK)
    wrap(["ACV_kov_house", "ACV_kov_wall"], ["ACV_lit"], KEEP, E("EXP", ".55"), ARGS, log, sat=.14, ssat=.4, sup=.95, warm_emit=["ACV_lit"], green=.42)


def bake_(node, vals, idx=1):
    for i, v in enumerate(vals):
        node.inputs[idx].default_value = v
        if len(vals) > 1: node.inputs[idx].keyframe_insert("default_value", frame=i + 1)


def arcade(name, x0, n, bay, a, zs, zt, y, th, mat, trim):
    """a verandah front of n round arches: piers, the curved wall over each, a white edge along the arch"""
    V, F = [], []; seg = 16
    for k in range(n):
        c = x0 + bay * (k + .5); xs = [c - bay / 2, c - a] + [c - a * math.cos(math.pi * i / seg) for i in range(1, seg)] + [c + a, c + bay / 2]; lo = [0, 0] + [zs + a * math.sin(math.pi * i / seg) for i in range(1, seg)] + [0, 0]
        pts = [(c - bay / 2, 0, zt), (c - a, 0, zt)] + [(c - a, zs, zt)] + [(c - a * math.cos(math.pi * i / seg), zs + a * math.sin(math.pi * i / seg), zt) for i in range(1, seg)] + [(c + a, zs, zt), (c + a, 0, zt), (c + bay / 2, 0, zt)]
        for (xa, l0, _), (xb, l1, _) in zip(pts, pts[1:]):
            if abs(xb - xa) < 1e-6: continue
            b = len(V); V += [(xa, y, l0), (xb, y, l1), (xb, y, zt), (xa, y, zt), (xa, y + th, l0), (xb, y + th, l1), (xb, y + th, zt), (xa, y + th, zt)]; F += [(b, b + 1, b + 2, b + 3), (b + 5, b + 4, b + 7, b + 6), (b, b + 4, b + 5, b + 1)]
        for xx, s in ((c - a, 1), (c + a, -1)): b = len(V); V += [(xx, y, 0), (xx, y + th, 0), (xx, y + th, zs), (xx, y, zs)]; F.append((b, b + 1, b + 2, b + 3)[::s])
        P = [(c - a - .03, 0, -1, 0), (c - a - .03, zs, -1, 0)] + [(c - (a + .03) * math.cos(math.pi * i / 28), zs + (a + .03) * math.sin(math.pi * i / 28), -math.cos(math.pi * i / 28), math.sin(math.pi * i / 28)) for i in range(1, 28)] + [(c + a + .03, zs, 1, 0), (c + a + .03, 0, 1, 0)]
        q = [(px + nx * s, y_, pz + nz * s) for px, pz, nx, nz in P for s, y_ in ((-.068, y + .03), (-.068, y - .09), (.068, y - .09), (.068, y + .03))]; K.mesh(f"{name}_ring{k}", q, [(4 * j + e, 4 * j + (e + 1) % 4, 4 * j + 4 + (e + 1) % 4, 4 * j + 4 + e) for j in range(len(P) - 1) for e in range(4)], trim, smooth=False)      # a flat band: a tube would twist where the arch runs level
    return K.mesh(name, V, F, mat, smooth=False)


def gate():
    eve = SHOT == "GATEOUT"; white = Q.photo_grey("ACV_gate_white", "white_plaster_02", "#b5b2a6", "#ebe8dc", (.7, .92), .6, nstr=.45); Q.rain(white, amt=.32, wide=.5, speck=.12); brick = Q.photo_grey("ACV_court_brick", "painted_plaster_wall", "#5e4036", "#8d6354", (.75, .95), .6, nstr=.5); Q.rain(brick, amt=.35, wide=.6, speck=.1); panel = Q.photo_grey("ACV_gate_panel", "painted_plaster_wall", "#64463b", "#8f6858", (.6, .85), .9, nstr=.4); iron = solid("ACV_gate_iron", "#262b2a", .45, .5); earth = Q.photo_grey("ACV_court_earth", "gravelly_sand", "#6d6350", "#a89b82", (.85, .98), .42, nstr=.7); road = Q.photo_grey("ACV_road_tar", "asphalt_02", "#4a4c48", "#7d7d75", (.6, .9), .55); tile = Q.tiles(); dark = solid("ACV_court_dark", "#14181a", .7); trim = Q.photo_grey("ACV_court_trim", "white_plaster_02", "#b9b6aa", "#e6e3d7", (.75, .95), .7, nstr=.4)
    side_dust(road, 2.9, 1.9, "#968b75", axis=1) if False else None; H = lambda X, Y_: .025 * Q.fbm(X, Y_, 2.0, 3, 3) + .010 * Q.fbm(X, Y_, .5, 3, 4) - .06 * SS((-5.2 - Y_) / 1.0) + .3 * SS((Y_ - 26) / 5); land, FL = C.terrain("ACV_court_earth", -60, 60, -14, 80, (720, 640), H, earth); gz = gz_of(FL); C.plane("ACV_road", -80, 80, -40, -5.55, .0, road, 1, 1); ys = np.arange(-60, 60, .1); a_ = .16 * Q.fbm(ys, ys * 0, 1.2, 4, 6) + .06 * Q.fbm(ys, ys * 0, .25, 3, 9); K.mesh("ACV_road_edge", [(x, -5.75 + w if k == 0 else -4.9, .0015 if k == 0 else gz(x, -4.9) - .01) for x, w in zip(ys, a_) for k in (0, 1)], [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(len(ys) - 1)], earth)
    GW = 2.35; B_ = lambda n, it, m, r=.015: Y.boxes("ACV_gate_" + n, it, m, r)
    B_("posts", [((s * (GW + .32), 0, 1.25), (.64, .64, 2.5)) for s in (-1, 1)], white, .02); B_("postcap", [((s * (GW + .32), 0, 2.56), (.82, .82, .13)) for s in (-1, 1)] + [((s * (GW + .32), 0, 2.68), (.62, .62, .12)) for s in (-1, 1)] + [((s * (GW + .32), 0, .16), (.76, .76, .32)) for s in (-1, 1)], white, .02)
    for s in (-1, 1): C.cyl(f"ACV_gate_panel{s}", (s * (GW + .32), -.335, 1.62), (s * (GW + .32), -.30, 1.62), .205, panel, 40); C.cyl(f"ACV_gate_panelr{s}", (s * (GW + .32), -.325, 1.62), (s * (GW + .32), -.30, 1.62), .245, white, 40)
    B_("wall", [((s * (GW + .64 + 7.0), 0, .62), (14.0, .24, 1.24)) for s in (-1, 1)] + [((s * (GW + .64 + 2.33 * k), 0, .72), (.38, .38, 1.44)) for s in (-1, 1) for k in range(1, 7)], white); B_("wallcap", [((s * (GW + .64 + 7.0), 0, 1.28), (14.0, .36, .09)) for s in (-1, 1)] + [((s * (GW + .64 + 2.33 * k), 0, 1.48), (.48, .48, .09)) for s in (-1, 1) for k in range(1, 7)], white); B_("wallpanel", [((s * (GW + .64 + 2.33 * (k + .5)), -.128, .66), (1.45, .02, .62)) for s in (-1, 1) for k in range(6)], panel, 0)
    # the thin arch of iron, blank
    arc = lambda r_, h_: [(-r_ * math.cos(math.pi * t), 0, 2.72 + h_ * math.sin(math.pi * t)) for t in np.linspace(0, 1, 41)]; A1, A2 = arc(GW + .32, 1.05), arc(GW + .32, 1.45); [K.tube(f"ACV_gate_arch{i}", A_, .024, iron, 4) for i, A_ in enumerate((A1, A2))]; Q.tubes("ACV_gate_archbar", [([A1[i], A2[i]], .011, .011, 6) for i in range(3, 39, 3)], iron)
    wings = [(grille(f"ACV_gate_wing{s}", GW - .03, 1.95, iron, step=.14), s) for s in (-1, 1)]; n = FRAMES
    for w_, s in wings:
        base = Matrix.Translation((s * GW, .0, .06)); A0 = math.radians(100 if s < 0 else 80); shut_ = 0.0 if s < 0 else math.pi; op_ = math.radians(98) if s < 0 else math.radians(82); w_.location = base.translation; w_.rotation_mode = "XYZ"
        if not eve: w_.rotation_euler.z = op_
        else:
            f0, f1 = int(E("CL0", "196")) + (0 if s < 0 else 10), int(E("CL1", "322"))
            for f in range(1, n + 1): u = min(1, max(0, (f - f0) / (f1 - f0))); u = u * u * (3 - 2 * u); w_.rotation_euler.z = op_ + (shut_ - op_) * u; w_.keyframe_insert("rotation_euler", frame=f)
    log("gate")
    # the building, far back: brick red, white edges, round arches, a porch, a tiled roof
    by = 31.0; zf = .75; Mb = lambda x, y, z: (x, by + y, zf + z); arcade("ACV_court_arc_l", -20.6, 6, 2.8, .98, 1.75, 3.75, by, .32, brick, trim).location.z = 0; arcade("ACV_court_arc_r", 3.8, 6, 2.8, .98, 1.75, 3.75, by, .32, brick, trim)
    for o in bpy.data.objects:
        if o.name.startswith(("ACV_court_arc")): o.location.z = zf
    arcade("ACV_court_porch", -3.8, 3, 2.533, .95, 2.15, 4.35, by - 2.6, .36, brick, trim); [setattr(o.location, "z", zf) for o in bpy.data.objects if o.name.startswith("ACV_court_porch")]
    Y.boxes("ACV_court_body", [((0, by + 5.2, zf + 2.3), (41.6, 6.0, 4.6)), ((-3.62, by - 1.2, zf + 2.2), (.36, 2.6, 4.4)), ((3.62, by - 1.2, zf + 2.2), (.36, 2.6, 4.4))], brick, 0); Y.boxes("ACV_court_floor", [((0, by + 1.2, zf / 2 - .02), (42.4, 3.4, zf)), ((0, by - 1.3, zf / 2 - .02), (8.6, 3.4, zf)), ((0, by - 3.4, zf * .36), (6.4, .9, zf * .66)), ((0, by - 3.9, zf * .16), (7.0, .8, zf * .33))], trim, .02); Y.boxes("ACV_court_band", [((-12.2, by + .1, zf + 3.80), (17.0, .62, .16)), ((12.2, by + .1, zf + 3.80), (17.0, .62, .16)), ((0, by - 2.5, zf + 4.42), (8.1, .75, .18))], trim, .01); Y.boxes("ACV_court_doors", [((x, by + 2.17, zf + 1.15), (1.15, .05, 2.3)) for x in (-19.2, -13.6, -8.0, 0, 8.0, 13.6, 19.2)] + [((x, by + 2.17, zf + 1.65), (1.2, .05, 1.3)) for x in (-16.4, -10.8, -5.2, 5.2, 10.8, 16.4)], dark, 0)
    for s in (-1, 1): Q.quad(f"ACV_court_roof{s}", [(-21.6, by + 4.2, zf + 7.0), (21.6, by + 4.2, zf + 7.0), (21.6, by + 4.2 + s * 5.0, zf + 3.86), (-21.6, by + 4.2 + s * 5.0, zf + 3.86)], [(0, 0), (43.2, 0), (43.2, 5.9), (0, 5.9)], tile, .08)
    Q.quad("ACV_court_ped", [(-4.1, by - 2.75, zf + 4.5), (4.1, by - 2.75, zf + 4.5), (0, by - 2.75, zf + 6.3)], [(0, 0), (8, 0), (4, 2)], brick, .1); [Q.quad(f"ACV_court_proof{s}", [(0, by - 3.1, zf + 6.45), (0, by + 4, zf + 6.45), (s * 4.5, by + 4, zf + 4.42), (s * 4.5, by - 3.1, zf + 4.42)], [(0, 0), (7, 0), (7, 5), (0, 5)], tile, .08) for s in (-1, 1)]; C.cyl("ACV_court_oval", (0, by - 2.84, zf + 5.15), (0, by - 2.78, zf + 5.15), .42, trim, 32); log("building")
    TP, LF = woods(.72); T.plant("ACV_wood_court", LF, [(-6.6, 4.6, 0, 12.5), (6.9, 5.4, 2, 12.0), (-12.5, 11.0, 1, 12.5), (12.5, 12.5, 0, 13), (-8.6, 20.0, 2, 11.5), (9.6, 21.5, 1, 11.5), (-18, 24, 0, 13), (19.5, 23, 2, 13), (-14, 41, 1, 15), (2, 44, 0, 15), (15, 42, 2, 15), (-26, 38, 2, 14), (27, 39, 0, 14), (-15.5, -1.5, 2, 11.5), (16, -1.8, 1, 12)], gz, .2, .05, seed=9); T.plant("ACV_wood_bush", LF, [(-4.6, 1.5, 5, 1.1), (4.8, 1.3, 5, 1.0), (-7.8, 1.4, 5, 1.3), (-9.0, 28.2, 5, 1.5), (9.2, 28.0, 5, 1.6), (5.9, 28.4, 5, 1.2), (-5.9, 28.4, 5, 1.2)], gz, .1, .05, .8, seed=4, feet=False)
    G_ = tuft_protos(); rn = np.random.default_rng(5); gx, gy = rn.uniform(-17, 17, 5200), rn.uniform(-4.2, 27, 5200); k_ = (np.minimum(np.abs(np.abs(gy) - .0), 9) < .55) & (np.abs(gx) > GW + .7) | ((np.abs(gx) > 3.4 + 1.6 * rn.random(len(gx))) & (Q.fbm(gx, gy, 3.0, 3, 8) > .12) & (gy > .8)); tufts("ACV_grass", G_, list(zip(gx[k_], gy[k_])), gz, scale=(.5, 1.1)); lv = solid("ACV_leaf_fallen", "#7d7452", .85); V, F = [], []
    for i in range(420): x, y = rn.uniform(-9, 9), rn.uniform(-4.5, 14); a, s_ = rn.uniform(0, 6.28), rn.uniform(.03, .065); z = gz(x, y) + .006; b = len(V); V += [(x + s_ * math.cos(a), y + s_ * math.sin(a), z), (x - .5 * s_ * math.sin(a), y + .5 * s_ * math.cos(a), z + .012), (x - s_ * math.cos(a), y - s_ * math.sin(a), z + .004), (x + .5 * s_ * math.sin(a), y - .5 * s_ * math.cos(a), z + .014)]; F.append((b, b + 1, b + 2, b + 3))
    K.mesh("ACV_leaf_fallen", V, F, lv, smooth=False)
    if not eve:
        SK = E("SKY", ".80"); LOWS, TOPS = (.80, .76, .64), (.46, .56, .56); Q.sky(TOPS, LOWS, SK, .45); s = Q.sun(E("SUN", "4.6"), E("ELEV", "27"), E("AZ", "62"), 1.6, (1.0, .80, .54)); mist = (.80, .75, .62); exp = E("EXP", ".42")
        fly([(0, (-.95, -11.2, 1.45), (-.10, 0, 2.05), (0, 0, 2)), (.5, (-.35, -4.2, 1.55), (.05, 12, 2.35), (0, 6, 2)), (1, (.0, 5.4, 1.75), (.05, 31, 3.05), (0, 28, 3))], 30, 8.0, r=.22)
    else:
        SK = E("SKY", ".46"); LOWS, TOPS = (.47, .50, .49), (.17, .26, .29); Q.sky(TOPS, LOWS, SK, .55); s = Q.sun(E("SUN", ".9"), 9, 300, 6, (1.0, .66, .42)); mist = (.55, .58, .57); exp = E("EXP", ".62"); q = GW + .32; C.box("ACV_gate_lamparm", (q, -.42, 2.30), (.03, .22, .03), iron, .004); bulb("ACV_bulb_gate", (q, -.55, 2.20), E("BULB", "42"), r=.04, strength=24, soft=.05)
        fly([(0, (.10, 8.6, 1.72), (.0, 31, 3.0), (0, 28, 3)), (.42, (.05, 1.4, 1.65), (0, 28, 2.7), (0, 20, 2.5)), (1, (-.25, -8.8, 1.62), (0, 6, 2.0), (0, .5, 1.8))], 30, 6.3, r=.22)
    Q.air([m for m in bpy.data.materials if not m.name.startswith(("ACV_bulb",))], E("A0", "9"), E("A1", "95"), E("AM", ".86"), tuple(E("MIST", ".86") * v for v in mist), SK)
    wrap(["ACV_gate_white", "ACV_gate_panel", "ACV_court_brick"], ["ACV_bulb"], KEEP, exp, ARGS, log, sat=.20, ssat=.5, sup=.95, warm_emit=["ACV_bulb"], green=.5)


{"EAT": eat, "CAR": chennai, "CARGO": chennai, "KOV": kovai, "KOV2": kovai, "GATE": gate, "GATEOUT": gate}[SHOT]()
