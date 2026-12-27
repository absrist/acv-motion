"""Chapter VI, the town scenes, part 1 (PC, 26 Dec 2026). 1 file, SHOT picks the picture:
  TV      S11  a village street at night, 1996: every window flickers blue at the same moment (the interview on television). Starts on the reflection in a puddle, tilts up, rises over the street
  TVOFF   S15  the same street from roof height, the camera stands; all windows go dark in 1 frame ("A Robin Hood for whom?")
  CIN     S25  a cinema at night, the big hoarding is blank, a garland on it, the gate is shut: up the front of the building (its last frame is the 4K still of S32)
  SHUT    S27  a shut street by day, December 1991: a handcart on its side, its wheel turns slower and stops
  SHUTUP  S43  the same street: up over the awnings, shutters to the end of it
Nobody, no letters, no names, no party, no film title. Our own street and our own cinema, no real place. Look: low-poly, minimal, real textures.
  SHOT=TV FB1_RES=1920x1080 blender -b --factory-startup -y --python town_v1.py -- <out.blend> <still.png> <samples> <frames>"""
import os, sys
SHOT = os.environ.get("SHOT", "TV"); os.environ.setdefault("FB1_FRAMES", {"TVOFF": "240", "SHUT": "264"}.get(SHOT, "384")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit6 import *
ARGS = K.args(); log = lambda *a: print("[town]", *a, flush=True); random.seed(6); C.reset(); M = P.materials(); rs = random.Random(6); P.R.seed(6)


def tv():
    # ------------------------------------------------------------ the lane: trodden mud after rain, puddles, ruts
    cx = lambda y: 1.1 * np.sin(np.asarray(y, float) * .043) - .012 * np.asarray(y, float); WL = -.030
    pud = [(.10, 2.9, 2.5, 3.9, .17), (1.25, 9.8, .75, 2.1, .11), (-.75, 13.6, .7, 1.9, .10), (.75, 18.5, .8, 2.4, .11), (-.45, 24.5, .8, 2.2, .10), (.9, 31, .9, 2.8, .11), (-.2, 40, 1.0, 3.2, .11)]
    def H(X, Y):
        l = np.abs(X - cx(Y)); return .020 * Q.fbm(X, Y, 1.9, 3, 4) + .010 * Q.fbm(X, Y, .5, 3, 5) - .035 * np.exp(-((l - .78) / .19) ** 2) + .10 * SS((l - 2.3) / 1.2) + .05 * SS((l - 6) / 8)
    mud = Q.photo_grey("ACV_lane_mud", "gravelly_sand", "#37342b", "#6b6555", (.55, .92), .5, nstr=.9); land, FN, Hp = puddle_land("ACV_lane", -16, 16, -4, 62, (640, 1320), H, pud, mud, WL); gz = gz_of(FN)
    C.plane("ACV_puddle_water", -16, 16, -4, 62, WL, M["water"]); hill = Q.photo_grey("ACV_far_soil", "ms_dried_leaves_sticks", "#2f3028", "#55523f", (.9, 1), .3, nstr=.4)
    far, FF = C.terrain("ACV_far_land", -170, 170, 30, 330, (180, 160), lambda X, Y: -.6 + 46 * SS((Y - 95) / 170) * (.75 + .35 * np.sin(X * .021 + 1)) + 4 * Q.fbm(X, Y, 60, 3, 2) * SS((Y - 90) / 60), hill); gf = gz_of(FF); log("lane")
    # ------------------------------------------------------------ the houses: tiled roofs, plaster, 1 or 2 windows each; the same light in all of them
    n = FRAMES; off = int(E("OFF", "156")) if SHOT == "TVOFF" else None; cv = tv_curve(n, 11, off); pane, st = glow("ACV_tv_pane", (.22, .66, 1.0), 1.9); bake_node(st, [1.9 * v for v in cv]); D_ = area_data("ACV_tv_spill", .9, 1.1, 1, TV); bake(D_, "energy", [E("SPILL", "30") * v for v in cv]); D_.color = (.26, .70, 1.0)
    walls = [Q.photo_grey(f"ACV_house_wall{i}", s, a, b, (.75, .95), .8, nstr=.5) for i, (s, a, b) in enumerate((("white_plaster_02", "#8f8a7d", "#c9c4b6"), ("painted_plaster_wall", "#6f6d64", "#a39f92"), ("beige_wall_001", "#7d776a", "#b0a999")))]; [Q.rain(w, amt=.30, wide=.6, speck=.10) for w in walls]; tile = Q.tiles(); wood = solid("ACV_house_wood", "#4a4238", .75); grain(wood, 60, .3, .002); base = Q.photo_grey("ACV_house_plinth", "concrete_wall_006", "#55534c", "#86827a", (.7, .95), .8, nstr=.5); iron = solid("ACV_iron", "#23282a", .5, .6); alu = solid("ACV_aerial", "#7e8688", .4, .9)
    def house(i, side, y, L, D, vr, wins, gable, door=0.0, h=2.75, rise=1.5, op=False, ant=False, end=False):
        fx = float(cx(y)); yaw = 0 if end else math.radians(90 if side < 0 else -90); x = fx + end if end else fx + side * (2.75 + (vr or .0) + D / 2); z = .16; w = walls[i % 3]; nm = f"ACV_house_{i}"; Mh = Q.tiled_range(nm, x, y, yaw, L, D, h, rise, w, tile, z=z, over=.62, wood=wood, verandah=vr)
        C.box(nm + "_plinth", Mh @ Vector((0, -(vr or 0) / 2, -.04)), (L + .3, D + (vr or 0) + .4, .42), base, .03, rot_z=yaw)
        for k, (px, ww, hh) in enumerate(wins): Mw = Mh @ at(px, -D / 2, .92); window(f"{nm}_w{k}", Mw, ww, hh, pane, wood); spill(f"ACV_tv_l{i}{k}", Mw, hh, D_)
        if gable is not None: Mw = Mh @ (at(-L / 2, gable, .92, math.radians(-90)) if side < 0 else at(L / 2, gable, .92, math.radians(90))); window(f"{nm}_g", Mw, 1.0, 1.15, pane, wood); spill(f"ACV_tv_g{i}", Mw, 1.15, D_)
        Md = Mh @ at(door, -D / 2, .02); fr = Y.boxes(nm + "_door", [((-.50, -.05, 1.02), (.09, .12, 2.1)), ((.50, -.05, 1.02), (.09, .12, 2.1)), ((0, -.05, 2.08), (1.09, .12, .09))] + ([((0, -.03, 1.0), (.90, .05, 2.0))] if not op else [((-.74, -.42, 1.0), (.05, .84, 2.0))]), wood); fr.matrix_world = Md
        if op: q = Y.boxes(nm + "_dooropen", [((0, -.006, 1.0), (.90, .008, 2.0))], pane); q.matrix_world = Md; spill(f"ACV_tv_d{i}", Md, 1.8, D_)
        if ant: antenna(f"ACV_aerial_{i}", *(Mh @ Vector((L * .18, .1, h + rise - .1))), rs.uniform(.3, 1.0), alu, rs.uniform(2.0, 2.9))
        return Mh, D, z
    H1 = [house(0, -1, 11.8, 7.0, 4.6, 1.5, [(-1.9, .95, 1.15), (2.1, .95, 1.15)], -.9, .1, ant=True), house(1, 1, 14.6, 6.4, 4.4, None, [(1.7, .95, 1.15), (-1.8, .95, 1.15)], .7, 0, ant=True), house(2, -1, 21.0, 6.2, 4.4, None, [(-1.6, .95, 1.15), (1.7, .95, 1.15)], -1.0, .1, op=True), house(3, 1, 23.4, 6.6, 4.6, 1.4, [(1.9, .95, 1.15), (-1.9, .95, 1.15)], .9, 0, ant=True),
          house(4, -1, 30.2, 7.0, 4.6, 1.4, [(-2.0, .95, 1.15), (1.9, .95, 1.15)], -.9, 0, ant=True), house(5, 1, 32.8, 6.2, 4.4, None, [(1.7, .95, 1.15), (-1.7, .95, 1.15)], .8, 0), house(6, -1, 39.8, 6.4, 4.4, None, [(-1.7, .95, 1.15), (1.7, .95, 1.15)], -.8, 0, ant=True), house(7, 1, 42.6, 6.6, 4.6, 1.4, [(1.9, .95, 1.15), (-1.9, .95, 1.15)], .9, 0), house(8, 1, 53.5, 8.0, 4.8, 1.4, [(-2.4, 1.0, 1.15), (2.4, 1.0, 1.15)], None, 0, end=.6, ant=True)]
    Mh, D, z = H1[2]      # everybody watches at the neighbour's: many slippers at the open door
    for k in range(7): p = Mh @ Vector((-.75 + .30 * (k % 5) + rs.uniform(-.05, .05), -D / 2 - .42 - .34 * (k // 5) - rs.uniform(0, .10), 0)); P.slippers(k, p.x, p.y, math.radians(90) + rs.uniform(-.4, .4), M, z + .17)
    log("houses")
    # ------------------------------------------------------------ poles and wires, 1 lamp far down, palms, a dark hill
    pm = Q.photo_grey("ACV_pole_grey", "concrete_wall_006", "#3d3f3b", "#66675f", (.8, .95), .5); tp = [pole(f"ACV_pole_{k}", float(cx(y)) + 2.45, y, gz(float(cx(y)) + 2.45, y), 7.4, pm, .0) for k, y in enumerate((11.6, 28.4, 46.5))]; bulb("ACV_bulb_lane", (float(cx(28.4)) + 1.65, 28.4, 5.0), E("LANE", "95"), r=.06, strength=30, soft=.08); C.box("ACV_lamp_arm", (float(cx(28.4)) + 2.05, 28.4, 5.22), (.9, .035, .035), pm, .004); wires("ACV_wires", [((2.6, -14, 7.3), 0)] + tp + [((-6, 75, 7.6), .2)], solid("ACV_wire", "#0e1111", .6))
    TP, LF = woods(); T.plant("ACV_wood_street", LF, [(-10.8, 17.2, 0, 10.5), (10.6, 19.0, 1, 11.0), (-11.5, 27.5, 2, 10.5), (11.0, 28.6, 0, 10.0), (-10.5, 46, 1, 11), (10.5, 50, 2, 11.5), (-6.5, 60, 0, 12), (9.0, 61, 1, 12)], gz, .15, .06, seed=8); T.plant("ACV_wood_bush", LF, [(-4.0, 16.4, 5, 1.0), (4.2, 18.8, 5, 1.1), (-3.7, 25.6, 5, 1.0), (4.0, 38.0, 5, 1.1), (-5.0, 7.4, 5, 1.3), (5.4, 9.6, 5, 1.3)], gz, .12, .05, .85, seed=3, feet=False)
    rn = np.random.default_rng(4); X, Y_ = rn.uniform(-165, 165, 5200), rn.uniform(64, 320, 5200); KD = rn.choice((0, 1, 2, 3, 4, 5), len(X)); C.scatter("ACV_wood_far", TP, X.astype(np.float32), Y_.astype(np.float32), KD.astype(np.int32), np.where(KD == 5, rn.uniform(1.5, 3, len(X)), rn.uniform(7, 12, len(X))).astype(np.float32), rn.uniform(0, 6.28, len(X)).astype(np.float32), z=(C.ground_z(FF, X, Y_) - .3).astype(np.float32))
    PL = Q.palms(); Q.put("ACV_palm_street", PL, [(x, y, -.1, k, s) for x, y, k, s in ((-9.8, 35.4, 0, .95), (9.6, 37.6, 1, .9), (-3.4, 58.5, 2, 1.0), (6.2, 59.5, 0, .95), (12.5, 12.5, 2, .85))], 4); log("trees")
    # ------------------------------------------------------------ night
    CAM, LK = (0, -.9, 2.0), (0, 30, 2.4); C.light("night", key_energy=E("KEY", ".62"), key_rot=(52, 0, 165), world_strength=E("WORLD", ".15"), haze=((0, 26, 4.6), (70, 66, 10), E("HAZE", ".0065"))); P.mist_cards(CAM, LK, ((38, .030, .16, 4), (58, .055, .42, 9), (84, .085, .80, 17), (130, .11, .95, 34))); bpy.data.objects["ACV_key"].visible_glossy = False
    if SHOT == "TV": fly([(0, (.10, -.75, .34), (.02, 3.2, -.72), (0, 9.5, 1.2)), (.34, (.08, -.60, .42), (.0, 3.9, -.36), (0, 9.5, 1.2)), (.66, (.0, .35, 1.45), (-.15, 10.5, 1.35), (0, 14, 1.2)), (1, (-.15, 2.6, 2.95), (-.1, 20, 2.10), (0, 18, 1.2))], 30, 9.0, r=.20)
    else: fly([(0, (.55, -2.6, 5.7), (-.45, 26, 1.7), None)], 34)
    C.animate_noise({"ACV_puddle": 1.4}, FRAMES); wrap(["ACV_house_wall", "ACV_roof_tile"], ["ACV_bulb"], ["ACV_bulb", "ACV_tv", "ACV_puddle", "ACV_mist", "ACV_beam_haze", "ACV_water", "ACV_key"], E("EXP", ".95"), ARGS, log, sat=.12, ssat=.22, sup=.9)


def bake_node(node, vals, idx=1):
    for i, v in enumerate(vals): node.inputs[idx].default_value = v; node.inputs[idx].keyframe_insert("default_value", frame=i + 1)


def cin():
    # ------------------------------------------------------------ the front of an old single-screen cinema
    wall = Q.photo_grey("ACV_cin_wall", "painted_plaster_wall", "#77736a", "#aaa598", (.75, .95), .55, nstr=.6); Q.rain(wall, amt=.55, wide=.5, speck=.14); trim = Q.photo_grey("ACV_cin_trim", "concrete_wall_008", "#66645d", "#96928a", (.75, .95), .6, nstr=.6); Q.rain(trim, amt=.5, wide=.7, speck=.1); base = Q.photo_grey("ACV_cin_base", "concrete_wall_006", "#3f403d", "#66665f", (.6, .9), .7, nstr=.6); dark = solid("ACV_cin_dark", "#0b0e0e", .9); iron = solid("ACV_cin_gate", "#3a4040", .42, .7); wood = solid("ACV_cin_wood", "#43392f", .7); grain(wood, 60, .3, .002); floor = Q.photo_grey("ACV_cin_floor", "concrete_floor_worn_001", "#4b4c48", "#76756d", (.35, .7), .5, nstr=.4)
    Y.wall("ACV_cin_front", -8.6, 8.6, 0, 0, 8.7, .45, [(-2.4, 2.4, .54, 3.35), (-5.5, -4.5, 1.45, 2.45), (4.5, 5.5, 1.45, 2.45)], wall); B_ = lambda n, items, m, r=.02: Y.boxes("ACV_cin_" + n, items, m, r)
    B_("top", [((0, .1, 9.35), (12.2, .55, 1.4)), ((0, .1, 10.25), (8.6, .55, .75)), ((0, .1, 10.75), (4.8, .55, .7))], wall); B_("topcap", [((0, .05, 10.06), (12.5, .75, .10)), ((0, .05, 10.63), (8.9, .75, .09)), ((0, .05, 11.10), (5.1, .75, .09)), ((0, -.02, 8.68), (17.4, .7, .12))], trim)
    B_("fins", [((s * x, -.20, 4.9), (.34, .5, 8.9 + .5 * k)) for s in (-1, 1) for k, x in enumerate((7.35, 6.75, 6.15))], trim, .03); B_("wings", [((s * 11.4, .75, 3.35), (5.7, .5, 6.7)) for s in (-1, 1)], wall); B_("wingcap", [((s * 11.4, .70, 6.72), (6.0, .8, .14)) for s in (-1, 1)] + [((s * 11.4, .42, 3.15), (3.6, .8, .10)) for s in (-1, 1)], trim)
    B_("plinth", [((s * 5.6, -.06, .42), (6.0, .18, .84)) for s in (-1, 1)] + [((s * 11.4, .44, .42), (5.8, .20, .84)) for s in (-1, 1)], base); B_("steps", [((0, -.55, .09), (7.0, 1.9, .18)), ((0, -.38, .27), (6.3, 1.55, .18)), ((0, -.20, .45), (5.6, 1.2, .18))], floor, .015); C.box("ACV_cin_foyer", (0, 2.6, .50), (9, 5.0, .08), floor, 0)
    B_("in", [((0, 5.1, 2.4), (9, .2, 4.2)), ((-4.6, 2.7, 2.4), (.2, 5, 4.2)), ((4.6, 2.7, 2.4), (.2, 5, 4.2)), ((0, 2.7, 4.1), (9, 5, .2))], solid("ACV_cin_hall", "#5b6260", .85), 0); K.lamp("ACV_hall_sky", "AREA", (0, 2.2, 3.85), E("HALL", "38"), MOON, (0, 3.2, 0), size=3.2); [C.box(f"ACV_cin_hallframe{s}", (s * 1.35, 4.97, 2.3), (1.3, .06, 1.9), dark, .01) for s in (-1, 1)]; B_("jambs", [((s * 2.5, -.10, 1.95), (.26, .30, 2.85)) for s in (-1, 1)] + [((0, -.10, 3.43), (5.3, .30, .20))], trim, .015)
    B_("canopy", [((0, -1.30, 3.90), (13.4, 2.7, .22)), ((0, -2.62, 3.98), (13.6, .16, .52)), ((-6.72, -1.3, 3.98), (.16, 2.7, .52)), ((6.72, -1.3, 3.98), (.16, 2.7, .52))], trim, .02)
    for s in (-1, 1):      # ticket windows, empty poster frames, shut windows
        Mw = at(s * 5.0, 0, 1.45); window(f"ACV_cin_tick{s}", Mw, 1.0, 1.0, dark, wood, bars=7, rail=False, leaf=False); q = Y.boxes(f"ACV_cin_shelf{s}", [((0, -.14, -.10), (1.3, .30, .06))], trim, .01); q.matrix_world = Mw; window(f"ACV_cin_wwin{s}", at(s * 11.4, .5, 3.7), 1.5, 1.7, dark, wood, bars=8); window(f"ACV_cin_wwin2{s}", at(s * 11.4, .5, 1.15), 1.5, 1.6, dark, wood, bars=8)
        pf = Y.boxes(f"ACV_cin_poster{s}", [((-.62, -.05, .85), (.07, .09, 1.8)), ((.62, -.05, .85), (.07, .09, 1.8)), ((0, -.05, 1.72), (1.31, .09, .07)), ((0, -.05, -.02), (1.31, .09, .07))], wood, .008); pf.matrix_world = at(s * 3.45, 0, 1.15) if False else at(s * 3.45, 0, 1.12); bk = C.box(f"ACV_cin_postback{s}", (s * 3.45, -.012, 1.97), (1.2, .02, 1.7), base, 0)
    # the folding gate: upright channels, crossed flats
    V = []; gx = np.linspace(-2.34, 2.34, 31); up = [((x, -.02, 1.93), (.020, .030, 2.74)) for x in gx]; Y.boxes("ACV_cin_gate_up", up, iron); runs = []; dx = gx[1] - gx[0]
    for z0 in (.72, 1.18, 1.64, 2.10, 2.56):
        for i in range(30):
            if i == 15 - 1 or i == 15: pass
            for a, b in ((0, 1), (1, 0)): runs.append(([(gx[i], -.045 - .006 * a, z0 + .34 * a), (gx[i + 1], -.045 - .006 * a, z0 + .34 * b)], .0085, .0085, 4))
    Q.tubes("ACV_cin_gate_x", runs, iron); lk = solid("ACV_cin_lock", "#a4a294", .3, .9); Y.boxes("ACV_cin_gate_lock", [((.078, -.085, 1.555), (.085, .038, .095))], lk, .008); K.tube("ACV_cin_gate_shackle", [(.05, -.085, 1.60), (.05, -.085, 1.65), (.063, -.085, 1.672), (.093, -.085, 1.672), (.106, -.085, 1.65), (.106, -.085, 1.60)], .0065, lk, 3); Y.boxes("ACV_cin_gate_rail", [((0, -.02, 3.31), (4.8, .07, .05)), ((0, -.02, .565), (4.8, .07, .04))], iron)
    # ------------------------------------------------------------ the blank hoarding, a garland, a row of bulbs in enamel shades
    board = Q.photo_grey("ACV_cin_board", "white_plaster_02", "#b9b3a2", "#e9e4d6", (.7, .92), .35, nstr=.35); Q.rain(board, amt=.22, wide=.35, speck=.05); BW, BH, BZ = 10.4, 4.0, 4.55; C.box("ACV_cin_board", (0, -.72, BZ + BH / 2), (BW, .06, BH), board, .005); B_("bframe", [((0, -.72, BZ - .05), (BW + .24, .14, .14)), ((0, -.72, BZ + BH + .05), (BW + .24, .14, .14)), ((-BW / 2 - .05, -.72, BZ + BH / 2), (.14, .14, BH + .24)), ((BW / 2 + .05, -.72, BZ + BH / 2), (.14, .14, BH + .24))], wood, .01); B_("bstay", [((x, -.40, BZ + z), (.07, .6, .07)) for x in (-4.6, -1.6, 1.6, 4.6) for z in (.5, 3.5)], iron, 0)
    fl = [solid("ACV_gar_cream", "#d8ccae", .8), solid("ACV_gar_gold", "#b98a3c", .8)]; bm = bmesh.new(); rn = random.Random(3); N_ = 250
    for i in range(N_):
        t = i / (N_ - 1); x = -BW / 2 - .02 + (BW + .04) * t; z = BZ + BH + .02 - 1.75 * 4 * t * (1 - t); grp = int(t * 25) % 5 == 2
        for k in range(6):
            a = k * 1.047 + rn.uniform(-.3, .3); r_ = rn.uniform(.055, .085); g = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rn.uniform(.040, .058)); v0 = Vector((x + rn.uniform(-.02, .02), -.86 + r_ * math.cos(a) * .75, z + r_ * math.sin(a)))
            for v in g["verts"]: v.co += v0
            for f in {f for v in g["verts"] for f in v.link_faces}: f.material_index = int(grp)
    FB.new_obj("ACV_gar_flowers", bm, fl, smooth=True)
    enam = solid("ACV_cin_shade", "#6f7672", .35); inner = solid("ACV_cin_shade_in", "#d9d2bf", .5)
    for i in range(9):
        x = -4.7 + 9.4 * i / 8; K.tube(f"ACV_cin_arm{i}", [(x, -.2, 8.95), (x, -.9, 9.22), (x, -1.55, 9.12), (x, -1.72, 8.95)], .016, iron, 3); s = K.lathe(f"ACV_cin_shade{i}", [(.02, .13), (.05, .12), (.10, .06), (.20, 0), (.21, -.005), (.195, .002), (.095, .055), (.04, .10)], enam, 24); s.location = (x, -1.74, 8.86); s.rotation_euler = (math.radians(-24), 0, 0)
        g = emit(f"ACV_bulb_{i}", "#ffb765", 16); o = K.lathe(f"ACV_bulb_{i}", [(0, -.045), (.024, -.035), (.034, -.008), (.028, .02), (.014, .045), (0, .05)], g, 16); o.location = (x, -1.755, 8.845); l = K.lamp(f"ACV_bulb_light{i}", "SPOT", (x, -1.76, 8.82), E("BOARD", "150") * (.55 if i == 6 else 1), BULB, (x, -.70, 6.2), spot_size=math.radians(118), spot_blend=.9, shadow_soft_size=.04)
    bulb("ACV_bulb_gate", (.0, -1.25, 3.36), E("GATE", "85"), r=.035, strength=18, cord=.42)
    # ------------------------------------------------------------ the wet street, a kerb, 2 trees, a pole
    road = Q.photo_grey("ACV_road_tar", "asphalt_02", "#262a29", "#474b48", (.30, .6), .55); Q.wet(road, .42, .42, .56, .035, .5); C.plane("ACV_road", -40, 40, -40, -3.4, -.16, road, 1, 1); pav = Q.photo_grey("ACV_pave", "concrete_floor_worn_001", "#45463f", "#6f6e64", (.4, .8), .5, nstr=.6); Q.wet(pav, .7, .48, .60, .08, .55); C.box("ACV_pavement", (0, -.4, -.09), (60, 6.0, .18), pav, .02); Y.boxes("ACV_kerb", [((-30 + 1.2 * k + .6, -3.48, -.07), (1.17, .20, .22)) for k in range(50)], base, .015)
    TP, LF = woods(); T.plant("ACV_wood_cin", LF, [(-15.8, 3.0, 0, 13), (16.2, 2.6, 2, 13.5), (-22, 6, 1, 13), (23, 7, 0, 13), (-10, 12, 2, 15), (9, 13, 1, 15.5), (0, 15, 0, 15)], lambda x, y: 0, .2, .05, seed=5)
    pm = Q.photo_grey("ACV_pole_grey", "concrete_wall_006", "#3d3f3b", "#66675f", (.8, .95), .5); pole("ACV_pole_b", 14.6, -3.0, 0, 8.2, pm, 0); log("cinema")
    C.light("night", key_energy=E("KEY", ".50"), key_rot=(48, 0, -22), world_strength=E("WORLD", ".14"), haze=((0, -4, 5), (60, 44, 13), E("HAZE", ".0055"))); P.mist_cards((0, -12, 5), (0, 0, 5), ((26, .05, .55, 13), (34, .07, .8, 18)))
    fly([(0, (1.05, -2.05, 1.62), (.10, .4, 1.70), (.3, -.05, 1.7)), (.34, (1.35, -4.4, 2.35), (.25, 0, 2.75), (.2, -.2, 2.6)), (.68, (1.0, -9.6, 4.6), (.1, 0, 4.5), (0, -.7, 5.5)), (1, (.2, -17.2, 4.9), (0, 0, 5.15), (0, -.7, 6.4))], 32, 5.6, r=.22)
    wrap(["ACV_cin_board", "ACV_gar"], ["ACV_bulb"], ["ACV_bulb", "ACV_mist", "ACV_beam_haze", "ACV_key"], E("EXP", ".95"), ARGS, log, sat=.10, ssat=.5, sup=.9, warm_emit=["ACV_bulb"])


def corrugated(name, M_, w, l, mat, wave=.076, amp=.010):
    """a tin sheet: x = along the wall, falls towards -y"""
    n = int(w / wave * 6); V = [(-w / 2 + w * i / n, -l * j, amp * math.sin(2 * math.pi * i / 6)) for j in (0, 1) for i in range(n + 1)]; F = [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]; o = K.mesh(name, V, F, mat); o.matrix_world = M_; s = o.modifiers.new("t", "SOLIDIFY"); s.thickness = .004; return o


def cart(x, y, z, yaw, wood, iron, frames, stop=168, w0=2.3):
    """a wooden handcart, turned over: it lies on its box, both wheels in the air; the near one still turns and comes to rest at frame `stop`"""
    root = bpy.data.objects.new("ACV_cart", None); C.col().objects.link(root); th = math.radians(180); parts = []; add = lambda o: (setattr(o, "parent", root), parts.append(o))[0]
    it = [((-.95 + .19 * k + .095, 0, .53), (.178, .96, .028)) for k in range(10)] + [((0, s * .40, .48), (1.98, .065, .075)) for s in (-1, 1)] + [((k, 0, .47), (.06, .86, .06)) for k in (-.8, .8)] + [((1.45, s * .33, .47), (1.05, .05, .055)) for s in (-1, 1)] + [((1.93, 0, .47), (.05, .74, .05))] + [((-.94, 0, .56 + .06 + .125 * q), (.028, .96, .115)) for q in range(3)] + [((.94, 0, .56 + .06 + .125 * q), (.028, .96, .115)) for q in range(3)] + [((0, s * .467, .56 + .06 + .125 * q), (1.90, .026, .115)) for q in range(3) for s in (-1, 1)] + [((x_, s * .44, .74), (.05, .04, .37)) for x_ in (-.9, 0, .9) for s in (-1, 1)]
    for ax in range(3):      # 3 woods, so that the grain runs along every plank (1 wood for all gave blotches on the short ones)
        its = [t for t in it if max(range(3), key=lambda k: t[1][k]) == ax]; add(Y.boxes("ACV_cart_body" + ("", "_y", "_z")[ax], its, wood if ax == 0 else Y.grain_wood("ACV_cart_wood_" + "xyz"[ax], "#51463a", "#8a7a66", "xyz"[ax]), .006))
    q = Y.boxes("ACV_cart_blocks", [((0, s * .40, .445), (.12, .07, .10)) for s in (-1, 1)], iron, .004); add(q); add(C.cyl("ACV_cart_axle", (0, -.62, .42), (0, .62, .42), .020, iron, seg=12)); R_ = .42
    for s in (-1, 1):
        rn = [(R_ * math.cos(a), 0, R_ * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 61)]; o = Q.tubes("ACV_cart_wheel", [([(p[0] * .955, 0, p[2] * .955) for p in rn], .030, .030, 8)] + [([(.05 * math.cos(a), 0, .05 * math.sin(a)), (.39 * math.cos(a), 0, .39 * math.sin(a))], .021, .015, 7) for a in np.linspace(0, 2 * math.pi, 11)[:-1]] + [([(0, -.075, 0), (0, .075, 0)], .058, .050, 14)], wood); add(o); o.location = (0, s * .56, .42)
        ty = Q.tubes("ACV_cart_tyre", [([(p[0] * .992, 0, p[2] * .992) for p in rn], .016, .016, 6)], iron); ty.parent = o; o.rotation_mode = "XYZ"; o.rotation_euler = (0, .4, 0)
        if s > 0:
            T_ = stop / 24
            for f in range(1, frames + 1): t = min((f - 1) / 24, T_); o.rotation_euler = (0, w0 * (t - t * t / (2 * T_)), 0); o.keyframe_insert("rotation_euler", frame=f)
    root.matrix_world = at(x, y, z + .925, yaw) @ Matrix.Rotation(th, 4, "X"); return root


def shut():
    # ------------------------------------------------------------ a shopping street, everything closed
    tones = [("painted_plaster_wall", "#8a867b", "#c0bbae"), ("white_plaster_02", "#a19c8f", "#d3cec0"), ("beige_wall_001", "#7d786c", "#b3ac9d"), ("concrete_wall_008", "#76746c", "#a5a197")]; walls = [Q.photo_grey(f"ACV_shop_wall{i}", s, a, b, (.8, .96), .6, nstr=.5) for i, (s, a, b) in enumerate(tones)]; [Q.rain(w, amt=.5, wide=.5, speck=.12) for w in walls]
    steel = [solid(f"ACV_shutter{i}", h, .42, .55) for i, h in enumerate(("#7f8685", "#6b7271", "#8f938e", "#5f6664"))]; [grain(s, 40, .15, .001) for s in steel]; [Y.dusty(s, "#8c887c", .5, .10, 1.2) for s in steel]; tin = [Q.photo_grey(f"ACV_tin{i}", "concrete_wall_006", a, b, (.45, .8), .6, nstr=.3) for i, (a, b) in enumerate((("#5d625f", "#8b908c"), ("#6a655c", "#969084")))]; iron = solid("ACV_iron", "#3a3f3e", .6, .5); wood = Y.grain_wood("ACV_cart_wood", "#51463a", "#8a7a66", "x"); trim = Q.photo_grey("ACV_shop_trim", "concrete_wall_006", "#77756d", "#a7a399", (.8, .95), .7, nstr=.5); dark = solid("ACV_shop_dark", "#151918", .8); board = Q.photo_grey("ACV_shop_board", "white_plaster_02", "#8f938b", "#bfc1b6", (.6, .85), .5, nstr=.3)
    FX = 6.2; BW = 3.5
    def bay(i, side, k):
        """1 shop: shutter, blank board, tin awning, a floor above"""
        r = random.Random(100 * (side + 2) + k); y = 1.2 + BW * k + BW / 2; Mb = at(side * FX, y, .18, math.radians(90 if side < 0 else -90)); nm = f"ACV_shop_{i}"; w = walls[(k // 2 + (1 if side > 0 else 0) * 2 + (k // 5)) % 4]; two = (k // 2 + side) % 4 != 1; h2 = 3.3 if two else 0; near = k < 9
        it = [((-BW / 2 + .20, .25, 1.65), (.40, .5, 3.3)), ((BW / 2 - .20, .25, 1.65), (.40, .5, 3.3)), ((0, .25, 3.02), (BW, .5, .56)), ((0, 3.0, 1.65), (BW, .1, 3.3))]; zt = 3.3
        if two:
            ho = r.choice(((-1.0, 1.0), (.0, 1.3))); it += [((0, .25, zt + .45), (BW, .5, .9)), ((0, .25, zt + 2.85), (BW, .5, .9)), ((-BW / 2 + .32, .25, zt + 1.65), (.64, .5, 1.5)), ((BW / 2 - .32, .25, zt + 1.65), (.64, .5, 1.5)), ((0, .25, zt + 1.65), (.32, .5, 1.5))]
        it.append(((0, .10, zt + h2 + .42), (BW, .2, .84))); o = Y.boxes(nm, it, w); o.matrix_world = Mb; q = Y.boxes(nm + "_trim", [((0, -.02, zt + h2 + .88), (BW + .02, .5, .10)), ((0, -.02, zt + h2 + .02), (BW + .02, .62, .13))] + ([((0, -.30, zt + .02), (BW + .02, 1.0, .12))] if two else []), trim); q.matrix_world = Mb
        shutter(nm + "_sh", Mb @ at(0, .16, 0), BW - .82, 2.62, steel[r.randrange(4)], iron); q = Y.boxes(nm + "_step", [((0, -.16, -.03), (BW - .5, .42, .15))], trim, .02); q.matrix_world = Mb
        if near: q = Y.boxes(nm + "_lock", [((0, .06, .10), (.09, .05, .10)), ((-.8, .08, .05), (.16, .03, .05)), ((.8, .08, .05), (.16, .03, .05))], solid("ACV_lock", "#9a9a90", .4, .8), .005); q.matrix_world = Mb
        q = Y.boxes(nm + "_board", [((0, -.10, 3.52 if two else 3.62), (BW - .35, .07, .62))], board, .01); q.matrix_world = Mb @ Matrix.Rotation(math.radians(-5), 4, "X") if False else Mb
        if r.random() < .78: a = corrugated(nm + "_awn", Mb @ at(0, -.0, 3.08) @ Matrix.Rotation(math.radians(17), 4, "X"), BW - .06, 1.55, tin[r.randrange(2)]); br = Q.tubes(nm + "_br", [([(s * 1.55, 0, 2.45), (s * 1.55, -1.38, 2.66)], .014, .014, 6) for s in (-1, 1)] + [([(-1.7, -1.42, 2.64), (1.7, -1.42, 2.64)], .014, .014, 6)], iron); br.matrix_world = Mb
        if two:
            for s in (-1, 1): window(f"{nm}_u{s}", Mb @ at(s * .64, .10, zt + .92), .92, 1.44, dark, trim, bars=6 if near else 0, d=.10)
            if r.random() < .45: q = Y.boxes(nm + "_rail", [((0, -.76, zt + 1.0), (BW, .06, .07))] + [((-BW / 2 + .15 * j + .1, -.76, zt + .54), (.028, .028, .92)) for j in range(23)], iron); q.matrix_world = Mb
    i = 0
    for side in (-1, 1):
        for k in range(26): bay(i, side, k); i += 1
    log("shops")
    # ------------------------------------------------------------ the street, 2 trees, a handcart, paper, thin smoke very far off
    road = Q.photo_grey("ACV_road_tar", "asphalt_02", "#4b4d49", "#7f7f77", (.7, .95), .5); side_dust(road, 2.6, 4.7, "#8f897a"); C.plane("ACV_road", -4.55, 4.55, -30, 240, 0, road, 1, 1); pav = Q.photo_grey("ACV_pave", "concrete_floor_worn_001", "#6d6b62", "#a19d91", (.75, .95), .5, nstr=.6)
    for s in (-1, 1): C.box(f"ACV_pavement{s}", (s * 5.45, 100, .08), (1.75, 270, .20), pav, .02)
    cart(E("CX", "-.45"), E("CY", "6.2"), 0, math.radians(E("CYAW", "-16")), wood, iron, FRAMES, int(E("STOP", "168"))); pap = solid("ACV_paper", "#b9b6aa", .9)
    for k in range(13):
        x, y = rs.uniform(-3.8, 3.8), rs.uniform(1.0, 30); a = rs.uniform(0, 6.28); w, l = .21, .29; n = 7; cu = rs.uniform(.02, .07); V = [((u - .5) * w * math.cos(a) - (v - .5) * l * math.sin(a) + x, (u - .5) * w * math.sin(a) + (v - .5) * l * math.cos(a) + y, .008 + cu * (2 * v - 1) ** 2 * (.4 + .6 * u)) for v in np.linspace(0, 1, n) for u in np.linspace(0, 1, n)]; K.mesh(f"ACV_paper_{k}", V, [(j * n + i_, j * n + i_ + 1, (j + 1) * n + i_ + 1, (j + 1) * n + i_) for j in range(n - 1) for i_ in range(n - 1)], pap)
    TP, LF = woods(); T.plant("ACV_wood_shut", LF, [(4.95, 14.4, 0, 9.0), (5.0, 33.0, 2, 9.5), (-5.0, 44.0, 1, 10), (5.0, 58, 1, 10), (-5, 75, 0, 11), (3, 118, 2, 14), (-4, 122, 0, 14), (-14, 100, 1, 14), (13, 104, 2, 14)], lambda x, y: .15, .1, .05, seed=5)
    pm = Q.photo_grey("ACV_pole_grey", "concrete_wall_006", "#5d5e58", "#8b8a80", (.8, .95), .5); tp = [pole(f"ACV_pole_{k}", -4.85, y, .15, 8.0, pm, 0) for k, y in enumerate((10.5, 32, 54, 78))]; wires("ACV_wires", [((-4.85, -16, 8.1), 0)] + tp + [((-4.85, 104, 8.1), 0)], solid("ACV_wire", "#1a1d1c", .6), .55)
    smoke((E("SMX", "8.5"), 96, 2), 30, 46)
    LOWS, TOPS, SK = (.72, .74, .71), (.50, .56, .57), E("SKY", ".95"); Q.sky(TOPS, LOWS, SK, .5); s = Q.sun(E("SUN", "1.5"), 34, 128, 9.0, (1.0, .92, .80)); s.visible_glossy = False; log("street")
    if SHOT == "SHUT": fly([(0, (1.15, .55, 1.22), (-.75, 7.4, .98), (-.45, 5.9, 1.0))], 32, 8.0)
    else: fly([(0, (1.35, 2.6, .92), (-.70, 6.6, .92), (-.45, 6.0, 1.0)), (.45, (.75, 1.2, 4.0), (-.25, 13, 2.0), (0, 18, 2)), (1, (.15, .2, 9.6), (.1, 36, 1.2), (0, 40, 3))], 30, 8.0, r=.24)
    Q.air([m for m in bpy.data.materials if not m.name.startswith(("ACV_smoke", "ACV_cart"))], E("A0", "10"), E("A1", "170"), E("AM", ".90"), tuple(E("MIST", ".92") * v for v in LOWS), SK)
    wrap(["ACV_cart"], [], ["ACV_smoke", "ACV_sun", "ACV_key"], E("EXP", ".42"), ARGS, log, sat=.14, ssat=.6, sup=.95, green=.5)


def smoke(loc, w, h, dark=(.22, .23, .23)):
    """thin smoke very far away: 1 soft card, a leaning column that widens; it climbs slowly"""
    m = bpy.data.materials.new("ACV_smoke"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o = N.new("ShaderNodeOutputMaterial"); mx = N.new("ShaderNodeMixShader"); tr = N.new("ShaderNodeBsdfTransparent"); em = N.new("ShaderNodeEmission"); em.inputs[0].default_value = (*dark, 1); em.inputs[1].default_value = E("SMK", ".80"); uv = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs["UV"], sp.inputs[0])
    def ma(op, a, b=None, c=None):
        q = N.new("ShaderNodeMath"); q.operation = op
        for s, v in zip(q.inputs, (a, b, c)):
            if v is None: continue
            (L.new(v, s) if hasattr(v, "links") else setattr(s, "default_value", v))
        return q.outputs[0]
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.0, 2.6, 1); L.new(uv.outputs["UV"], mp.inputs[0]); nz = N.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = 2.6; nz.inputs["Detail"].default_value = 6; nz.inputs["Roughness"].default_value = .56; nz.inputs["Distortion"].default_value = .5; L.new(mp.outputs[0], nz.inputs["Vector"])
    for f in (1, FRAMES): mp.inputs["Location"].default_value = (0, -.075 * (f - 1) / 24, 0); mp.inputs["Location"].keyframe_insert("default_value", frame=f); nz.inputs["W"].default_value = .05 * (f - 1) / 24; nz.inputs["W"].keyframe_insert("default_value", frame=f)
    for c in W3.curves(m.node_tree.animation_data.action):
        for k in c.keyframe_points: k.interpolation = "LINEAR"
    U, V_ = sp.outputs[0], sp.outputs[1]; mid = ma("MULTIPLY_ADD", ma("POWER", V_, 1.5), .30, .32); wd = ma("MULTIPLY_ADD", V_, .19, .035); wob = ma("MULTIPLY_ADD", nz.outputs[0], .20, -.10); d = ma("DIVIDE", ma("ABSOLUTE", ma("ADD", ma("SUBTRACT", U, mid), wob)), wd); core = N.new("ShaderNodeMapRange"); core.interpolation_type = "SMOOTHSTEP"; core.inputs[1].default_value = .15; core.inputs[2].default_value = 1.15; core.inputs[3].default_value = 1; core.inputs[4].default_value = 0; L.new(d, core.inputs[0])
    top = N.new("ShaderNodeMapRange"); top.interpolation_type = "SMOOTHSTEP"; top.inputs[1].default_value = .35; top.inputs[2].default_value = .98; top.inputs[3].default_value = 1; top.inputs[4].default_value = 0; L.new(V_, top.inputs[0]); tx = N.new("ShaderNodeMapRange"); tx.inputs[1].default_value = .32; tx.inputs[2].default_value = .68; tx.inputs[3].default_value = .25; tx.inputs[4].default_value = 1; L.new(nz.outputs[0], tx.inputs[0]); al = ma("MULTIPLY", ma("MULTIPLY", ma("MULTIPLY", core.outputs[0], top.outputs[0]), tx.outputs[0]), E("SMA", ".95"))
    ft = N.new("ShaderNodeMapRange"); ft.interpolation_type = "SMOOTHSTEP"; ft.inputs[1].default_value = .0; ft.inputs[2].default_value = E("SMF", ".16"); ft.inputs[3].default_value = 0; ft.inputs[4].default_value = 1; L.new(V_, ft.inputs[0]); al = ma("MULTIPLY", al, ft.outputs[0])      # it comes out of the mist: no hard lower edge
    L.new(al, mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); m.cycles.emission_sampling = "NONE"; x, y, z = loc; q = Q.quad("ACV_smoke", [(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y, z + h), (x - w / 2, y, z + h)], [(0, 0), (1, 0), (1, 1), (0, 1)], m); q.visible_shadow = False; q.visible_diffuse = False; return q


{"TV": tv, "TVOFF": tv, "CIN": cin, "SHUT": shut, "SHUTUP": shut}[SHOT]()
