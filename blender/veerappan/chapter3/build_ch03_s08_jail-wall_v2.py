"""v2 (24 Dec, the PC's 18:22 note), wall shot only: the wall runs on out of the picture on the right (no gap, no gate post), the bank is earth and short grass, no dry-lake cracks. The door shot stays v1.
CH03_S08_jail-wall and CH03_S09_door: one jail, 2 shots (Mac, 2026-12-24). SHOT=wall (default) or SHOT=door. SEASON=evening|rain|winter|dry for the wall's 4 stills.
Built from the places notes: a high plain wall on a bank of earth along the road, long tiled roofs and coconut palms behind it. No sign, no camera, no tower, no wire, no lion pillar, no blue paint. The gate's real look in 2000 isn't known: a plain steel one, seen only close, at night."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch03_common as Q, ch03_yard as Y
from ch03_common import *
OUTB, STILL, SMP, FR = K.args(); SHOT = os.environ.get("SHOT", "wall"); SEASON = os.environ.get("SEASON", "evening"); log = lambda *a: print("[jail]", SHOT, *a, flush=True)
rng = random.Random(1996); C.reset(); M = P.materials(); WH, WT = 5.6, .55; BZ = 1.25                                          # wall height, thickness; its foot stands on a 1.25 m bank
wall = photo_grey("ACV_jail_wall", "painted_plaster_wall", "#646963", "#a0a49b", (.75, .96), .30, nstr=1.2); Q.rain(wall, .55, .5)
cop = photo_grey("ACV_jail_coping", "concrete_wall_006", "#4f5450", "#8a8e87", (.75, .96), .5, nstr=1.0); K.stain(cop, (60, .3), (.8, .4)); tl = Q.tiles(); lime = photo_grey("ACV_range_wall", "white_plaster_02", "#8b8f89", "#b9bcb4", (.8, .96), .3); Q.rain(lime, .4)
road = photo_grey("ACV_road_tar", "asphalt_02", "#3c403e", "#6b6f6b", (.55, .9) if SEASON != "rain" else (.12, .5), .35); earth = photo_grey("ACV_bank_earth", "gravelly_sand", "#4d514c", "#8b8d84", (.85, .98), .4, nstr=1.0)
assert SHOT == 'wall'; GX = 1e5; GAP = 2.75                                             # the gate stands at x = 60, far outside the wall shot
def H(X, Y):
    b = np.clip((Y + 9.5) / 7.0, 0, 1); b = b * b * (3 - 2 * b) * BZ; gate = np.clip(1 - np.abs(X - GX) / 7, 0, 1); gate = np.clip(gate * 2.4, 0, 1); b = b * (1 - gate) + gate * np.clip((Y + 9.8) / 4, 0, 1) * .22
    return b + (.10 * Q.fbm(X, Y, 3.2, 4, 3) + .16 * Q.fbm(X, Y, 14, 2, 4)) * np.clip((Y + 11.2) / 2.5, 0, 1) * np.clip((np.abs(X - GX) - 4.2) / 3, .04, 1) + np.where(Y < -19, .10 * Q.fbm(X, Y, 3, 3, 5) + .06, 0) - .03
g, FLD = C.terrain("ACV_bank", -90, 130, -60, 90, (760, 420), H, earth); gz = lambda x, y: float(C.ground_z(FLD, np.array([x]), np.array([y]))[0])
C.uv_metres(C.box("ACV_road_strip", (20, -14.9, -.065), (220, 7.4, .14), road, .01))
for s, (a, b) in enumerate(((-85, 128),)):
    n = int((b - a) / 9)
    for i in range(n):                                            # panels of the wall, each with a plain buttress line: old masonry, a little uneven
        x0, x1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; dz = rng.uniform(-.03, .03); C.box("ACV_jail_wall", ((x0 + x1) / 2, 0, BZ - .8 + (WH + .8) / 2 + dz), (x1 - x0 + .01, WT, WH + .8), wall, .015); C.box("ACV_jail_foot", ((x0 + x1) / 2, 0, BZ - 1.55), (x1 - x0 + .01, WT + .10, 1.7), cop, .015); C.box("ACV_jail_buttress", (x0, -.16, BZ - .8 + (WH + .3) / 2), (.62, WT + .22, WH + .3), wall, .03); C.box("ACV_jail_coping", ((x0 + x1) / 2, 0, BZ + WH + .07 + dz), (x1 - x0 + .02, WT + .30, .17), cop, .03)
log("wall")
for i, (x, y, L_, h, rs, yw) in enumerate(((-34, 15, 44, 9.2, 3.8, .02), (14, 17, 40, 8.8, 3.6, -.02), (-8, 38, 52, 10.6, 4.4, .0), (52, 40, 46, 10.4, 4.2, .03), (-66, 42, 40, 10.8, 4.4, -.03))): Q.tiled_range(f"ACV_range_{i}", x, y, yw, L_, 10.5, h, rs, lime, tl, BZ, over=1.1, openings=[(-L_ / 2 + 3 + 4.2 * q, 1.1, 6.1, 1.3) for q in range(int(L_ / 4.2))])
PP = Q.palms(); np_ = len(PP.objects); pr = [(x, y, BZ - .1, rng.randrange(np_), rng.uniform(.95, 1.3)) for x, y in ((-52, 9), (-43, 26), (-27, 7.5), (-20, 27), (-13, 9), (-3, 28), (3, 8), (9, 27), (24, 9.5), (30, 28), (41, 9), (47, 29), (71, 12), (80, 26), (-70, 14), (-62, 27))]; Q.put("ACV_palms", PP, pr, 4)
TP = C.tree_protos(); P.forest(FLD, 34, (-88, 128, 52, 88), lambda x, y: True, seed=51, scale=(12, 17), kinds=(0, 1, 2), TP=TP)
if SHOT == "wall":
    P.forest(FLD, 230, (-60, 45, -9, -1.2), lambda x, y: True, seed=52, scale=(.35, .95), kinds=(5,), TP=TP)
    for a, s, n in (((-52, -9.6, 20, -1.0), 6, 1500), ((-32, -23, 4, -19.4), 7, 260)):
        gr = [(x, y, gz(x, y) - .01, 0, 1) for x, y in ()]; rr = random.Random(s)
        for _ in range(n): x, y = rr.uniform(a[0], a[2]), rr.uniform(a[1], a[3]); ms.add_model("Dry Grass", (x, y, gz(x, y)), rot_z=rr.uniform(0, 360), variant=rr.choice("ABCDE"), lod=1, scale=rr.uniform(.6, 1.35), sink=.01)
    for i in range(16): x, y = rng.uniform(-48, 14), rng.uniform(-8.5, -1.6); ms.add_model("Forest Rock", (x, y, gz(x, y)), rot_z=rng.uniform(0, 360), scale=rng.uniform(.12, .4))
    gm = Y.leaf_mat("ACV_grass_jail", "#757a68", "#949a82"); GP = Y.grass_protos(gm); Y.grass("ACV_grass_bank", GP, FLD, (-56, -10.6, 75, -.5), 330000, lambda x, y: np.ones(len(x), bool), 1, (.8, 1.7), 4.0, -.35, .30); Y.grass("ACV_grass_near", GP, FLD, (-50, -23.4, 10, -18.9), 60000, lambda x, y: np.ones(len(x), bool), 2, (.6, 1.4), 3.0, -.3, .3)
    log("plants")
    SK = dict(evening=((.17, .24, .26), (.62, .62, .56), .85, (3.4, 11, 214, 1.0, (1.0, .78, .55))), rain=((.24, .28, .29), (.34, .38, .39), .95, (.25, 60, 200, 40, MOON)), winter=((.30, .37, .39), (.66, .70, .69), 1.1, (2.6, 32, 150, 1.5, (1.0, .95, .88))), dry=((.36, .42, .43), (.74, .75, .71), 1.35, (4.2, 62, 165, .8, (1.0, .97, .92))))[SEASON]
    Q.sky(SK[0], SK[1], SK[2], .5); e, el, az, an, cl = SK[3]; sn = Q.sun(e, el, az, an, cl)
    if SEASON == "evening":                                       # tall trees across the road, behind us: the last sun reaches only the wall's top, the roofs and the palms
        dt = 44 / math.cos(math.radians(az - 180)); h_ = BZ + WH * .62 + dt * math.tan(math.radians(el)); V = []; xs = np.linspace(-190, 60, 500); top = h_ + 1.3 * Q.fbm(xs, xs * 0, 16, 5, 12); V = [(x, -44, 0) for x in xs] + [(x, -44, z) for x, z in zip(xs, top)]; n = len(xs)
        o = K.mesh("ACV_tree_shade", V, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], solid("ACV_shade", "#202020", 1.0)); o.visible_camera = o.visible_glossy = o.visible_diffuse = False
    log("recolour", RC.recolour(subjects=[], warm=["ACV_sun"] if SEASON == "evening" else [], sat=.14, support_dim=.95, keep=["ACV_sun"])); P.grey_leaves(); Q.green(.5); RC.green_leaves(.30, prefixes=("ACV_grass_jail",))
    Q.air([m for m in bpy.data.materials], 40, 260, .55, (.50, .54, .52), .75)
    C.camera_move("camA", (-31, -23.6, 1.75), (-31, -23.6, 1.75), (-9.5, 0, 5.6), (-9.5, 0, 5.6), 27, frames=FRAMES); EXPO = .7; DEF = "1"
else:
    steel = photo_grey("ACV_gate_steel", "concrete_wall_006", "#404643", "#5d635f", (.42, .66), .34, nstr=.12); Q.rain(steel, .5, .9); dsteel = photo_grey("ACV_door_steel", "concrete_wall_006", "#50564f", "#747a74", (.36, .58), .6, nstr=.12); Q.rain(dsteel, .4, 1.4); edge = solid("ACV_gate_edge", "#4c524f", .5); grain(edge, 300, .2); wet = photo_grey("ACV_step_wet", "concrete_wall_008", "#3b403d", "#828780", (.6, .9), .45, nstr=1.0); Q.wet(wet, .55, .47, .60, .06, .5)
    GZ = .27; GH = 4.7; yg = -.02
    for s in (-1, 1): C.box("ACV_gate_pier", (GX + s * (GAP + .30), -.10, GZ + 2.95), (.95, 1.15, 5.9), wall, .03); C.box("ACV_pier_cap", (GX + s * (GAP + .30), -.10, GZ + 5.98), (1.2, 1.4, .18), cop, .03)
    C.box("ACV_gate_lintel", (GX, .05, GZ + GH + .42), (2 * GAP + .1, .62, .84), wall, .03)
    for s in (-1, 1):                                             # 2 leaves of riveted sheet; the small door is cut in the right one
        C.box("ACV_gate_backing", (GX + s * GAP / 2, .05, GZ + GH / 2), (GAP, .03, GH + .1), edge, 0)
        for i in range(3):
            x0 = GX + s * (.03 + i * (GAP - .15) / 3 + (GAP - .15) / 6); C.box("ACV_gate_sheet", (x0, yg, GZ + .06 + GH / 2), ((GAP - .15) / 3 - .012, .05, GH - .10), steel, .004)
        for z in (.35, 2.32, GH - .28): C.box("ACV_gate_rail", (GX + s * (GAP / 2 - .02), yg - .045, GZ + z), (GAP - .12, .05, .12), edge, .006)
        for x in (.10, GAP - .18): C.box("ACV_gate_stile", (GX + s * x, yg - .045, GZ + GH / 2 + .05), (.12, .05, GH - .12), edge, .006)
        for z in np.arange(.35, GH - .2, .30):
            for x in (.10, GAP - .18): bpy.ops.mesh.primitive_uv_sphere_add(radius=.018, segments=10, ring_count=6, location=(GX + s * x, yg - .072, GZ + z)); bpy.context.object.data.materials.append(edge); bpy.context.object.name = "ACV_gate_rivet"
    dx, dw, dh = GX + 1.30, .92, 1.86; C.box("ACV_door_leaf", (dx, yg - .085, GZ + .16 + dh / 2), (dw, .05, dh), dsteel, .006)
    for a, b, w_, h_ in ((-dw / 2 - .035, dh / 2, .07, dh + .14), (dw / 2 + .035, dh / 2, .07, dh + .14), (0, -.035, dw + .14, .07), (0, dh + .035, dw + .14, .07)): C.box("ACV_door_frame", (dx + a, yg - .10, GZ + .16 + b), (w_, .09, h_), edge, .006)
    for z in (.30, 1.55): C.box("ACV_door_strap", (dx, yg - .118, GZ + .16 + z), (dw - .06, .016, .085), edge, .004)
    C.box("ACV_door_slot", (dx, yg - .116, GZ + 1.62), (.24, .014, .075), solid("ACV_dark_slot", "#090b0a", .9), .003); K.tube("ACV_door_bolt", [(dx - .40, yg - .150, GZ + 1.05), (dx - .10, yg - .150, GZ + 1.05)], .013, edge, 3); K.tube("ACV_door_ring", [(dx - .30 + .05 * math.cos(t), yg - .165, GZ + .985 + .05 * math.sin(t)) for t in np.linspace(0, 6.283, 25)[:-1]], .007, edge, 2, True); C.box("ACV_door_lock", (dx - .10, yg - .165, GZ + .97), (.075, .035, .085), edge, .010)
    C.box("ACV_step", (dx, -.62, GZ + .07), (1.9, .95, .18), wet, .02); C.box("ACV_apron", (GX, -2.6, GZ - .045), (8.8, 5.0, .10), wet, .02); C.box("ACV_gate_meet", (GX, yg - .03, GZ + GH / 2 + .05), (.11, .04, GH - .12), edge, .006)
    puddle = solid("ACV_puddle", "#1a1e1d", .03); bm = bmesh.new()
    for px, py, r in () and ((dx - 1.0, -2.1, .62), (dx + .7, -2.7, .46), (dx - 2.4, -1.7, .5)): bm.faces.new([bm.verts.new((px + r * (1 + .25 * math.sin(3 * t + px)) * math.cos(t), py + .42 * r * (1 + .2 * math.sin(4 * t)) * math.sin(t), GZ + .0085)) for t in np.linspace(0, 6.283, 41)[:-1]])
    bx, by, bz = dx, yg - .42, GZ + 2.62; K.tube("ACV_lamp_arm", [(dx, yg - .06, bz + .17), (dx, yg - .22, bz + .25), (bx, by, bz + .20), (bx, by, bz + .10)], .011, edge, 3)      # a bare bulb under a small tin shade
    sh = K.lathe("ACV_lamp_shade", [(.028, .115), (.032, .105), (.150, .035), (.156, .030), (.150, .028), (.030, .095)], edge, 40); sh.location = (bx, by, bz); bpy.ops.mesh.primitive_uv_sphere_add(radius=.034, segments=24, ring_count=14, location=(bx, by, bz + .015)); b_ = bpy.context.object; b_.name = "ACV_bulb"; b_.data.materials.append(emit("ACV_bulb", "#ff9a4a", 60)); b_.visible_shadow = False
    K.lamp("ACV_bulb_light", "POINT", (bx, by, bz - .03), 46, SODIUM, shadow_soft_size=.035); mo = solid("ACV_moth", "#b9b4a4", .8)
    for i in range(5):                                            # moths round the bulb
        bm = bmesh.new(); [bm.faces.new([bm.verts.new(v) for v in ((0, 0, 0), (s * .011, .006, .004), (s * .009, -.008, .003))]) for s in (-1, 1)]; o = FB.new_obj(f"ACV_moth_{i}", bm, [mo]); a0, w0, r0 = rng.uniform(0, 6), rng.choice((-1, 1)) * rng.uniform(.10, .17), rng.uniform(.10, .26)
        for f in range(1, FRAMES + 1, 2): a = a0 + w0 * f; r = r0 * (1 + .4 * math.sin(.071 * f + i)); o.location = (bx + r * math.cos(a), by - .05 + .7 * r * math.sin(a), bz - .02 + .10 * math.sin(.13 * f + 2 * i)); o.rotation_euler = (math.sin(f * 1.7) * .8, a, a * 1.3); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    for i in range(60): x, y = GX + rng.choice((-1, 1)) * rng.uniform(3.6, 6.5), rng.uniform(-3, -.7); ms.add_model("Dry Grass", (x, y, gz(x, y)), rot_z=rng.uniform(0, 360), variant=rng.choice("ABCDE"), lod=1, scale=rng.uniform(.4, .8), sink=.01)
    C.light("night", key_energy=.5, key_rot=(48, 0, -30), world_strength=.40, haze=((GX, -4, 3), (16, 9, 7), .018))
    log("recolour", RC.recolour(subjects=["ACV_door", "ACV_bulb"], warm=["ACV_bulb"], warm_emit=["ACV_bulb"], subject_sat=.3, subject_coat=.18, keep=["ACV_puddle", "ACV_beam_haze", "ACV_key"])); P.grey_leaves(); [setattr(q.inputs["Coat Roughness"], "default_value", .38) for m_ in bpy.data.materials if m_.name.startswith("ACV_door") for q in m_.node_tree.nodes if q.type == "BSDF_PRINCIPLED"]  # night: the leaves stay grey (PC, 24 Dec)
    C.camera_move("camA", (GX - 1.5, -11.6, GZ + 1.35), (GX + .55, -6.2, GZ + 1.45), (GX + .35, 0, GZ + 2.35), (dx, 0, GZ + 1.65), 34, focus=(dx, -.1, GZ + 1.3), fstop=4.0, frames=FRAMES); EXPO = 1.0; DEF = "150"
bpy.context.scene.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or DEF, EXPO, log)
