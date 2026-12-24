"""CH03_S09_door v3 (24 Dec): v2 without moths. the look of the ambulance road. 1 plain steel gate with 4 big plates and a few big rivets, the small door in it, 1 bulb, mist. No spots, no stones, no grass. The camera is higher and looks a little down.
The gate's real look in 2000 isn't known: a plain one, seen only at night."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch03_common as Q
from ch03_common import *
OUTB, STILL, SMP, FR = K.args(); SHOT = "door"; SEASON = os.environ.get("SEASON", "evening"); log = lambda *a: print("[jail]", SHOT, *a, flush=True)
rng = random.Random(1996); C.reset(); M = P.materials(); WH, WT = 5.6, .55; BZ = 1.25                                          # wall height, thickness; its foot stands on a 1.25 m bank
wall = photo_grey("ACV_jail_wall", "white_plaster_02", "#80847d", "#a6a9a1", (.8, .96), .22, nstr=.7)
cop = photo_grey("ACV_jail_coping", "concrete_wall_006", "#4f5450", "#8a8e87", (.75, .96), .5, nstr=1.0); tl = Q.tiles(); lime = photo_grey("ACV_range_wall", "white_plaster_02", "#8b8f89", "#b9bcb4", (.8, .96), .3)
road = photo_grey("ACV_road_tar", "asphalt_02", "#3c403e", "#6b6f6b", (.55, .9) if SEASON != "rain" else (.12, .5), .35); earth = photo_grey("ACV_bank_earth", "gravelly_sand", "#5c5c54", "#85837a", (.86, .97), .30, nstr=.8)
GX = 60.0; GAP = 2.75                                             # the gate stands at x = 60, far outside the wall shot
def H(X, Y):
    b = np.clip((Y + 9.5) / 7.0, 0, 1); b = b * b * (3 - 2 * b) * BZ; gate = np.clip(1 - np.abs(X - GX) / 7, 0, 1); gate = np.clip(gate * 1.9, 0, 1); gate = gate * gate * (3 - 2 * gate); b = b * (1 - gate) + gate * np.clip((Y + 9.8) / 4, 0, 1) * .22
    return b + (.05 * Q.fbm(X, Y, 6, 3, 3) + .10 * Q.fbm(X, Y, 14, 2, 4)) * np.clip((Y + 11.2) / 2.5, 0, 1) * np.clip((np.abs(X - GX) - 4.2) / 3, .04, 1) + np.where(Y < -19, .10 * Q.fbm(X, Y, 3, 3, 5) + .06, 0) - .03
g, FLD = C.terrain("ACV_bank", -90, 130, -60, 90, (760, 420), H, earth); gz = lambda x, y: float(C.ground_z(FLD, np.array([x]), np.array([y]))[0])
C.uv_metres(C.box("ACV_road_strip", (20, -14.9, -.02), (220, 7.4, .14), road, .01))
for s, (a, b) in enumerate(((-85, GX - GAP), (GX + GAP, 125))):
    n = int((b - a) / 9)
    for i in range(n):                                            # panels of the wall, each with a plain buttress line: old masonry, a little uneven
        x0, x1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; dz = rng.uniform(-.03, .03); C.box("ACV_jail_wall", ((x0 + x1) / 2, 0, BZ - .8 + (WH + .8) / 2 + dz), (x1 - x0 + .01, WT, WH + .8), wall, .015); C.box("ACV_jail_foot", ((x0 + x1) / 2, 0, BZ - 1.55), (x1 - x0 + .01, WT + .10, 1.7), cop, .015); C.box("ACV_jail_buttress", (x0, -.16, BZ - .8 + (WH + .3) / 2), (.62, WT + .22, WH + .3), wall, .03); C.box("ACV_jail_coping", ((x0 + x1) / 2, 0, BZ + WH + .07 + dz), (x1 - x0 + .02, WT + .30, .17), cop, .03)
log("wall")
for i, (x, y, L_, h, rs, yw) in enumerate(((-34, 15, 44, 9.2, 3.8, .02), (14, 17, 40, 8.8, 3.6, -.02), (-8, 38, 52, 10.6, 4.4, .0), (52, 40, 46, 10.4, 4.2, .03), (-66, 42, 40, 10.8, 4.4, -.03))): Q.tiled_range(f"ACV_range_{i}", x, y, yw, L_, 10.5, h, rs, lime, tl, BZ, over=1.1, openings=[(-L_ / 2 + 3 + 4.2 * q, 1.1, 6.1, 1.3) for q in range(int(L_ / 4.2))])
if True:
    steel = photo_grey("ACV_gate_steel", "concrete_wall_006", "#4a504c", "#626863", (.42, .62), .25, nstr=.10); dsteel = photo_grey("ACV_door_steel", "concrete_wall_006", "#5a605a", "#767c76", (.38, .55), .30, nstr=.10); edge = solid("ACV_gate_edge", "#4c524f", .5); grain(edge, 300, .2); wet = photo_grey("ACV_step_wet", "concrete_wall_006", "#4c514d", "#777c76", (.30, .55), .30, nstr=.5)
    GZ = .27; GH = 4.7; yg = -.02
    for s in (-1, 1): C.box("ACV_gate_pier", (GX + s * (GAP + .30), -.10, GZ + 2.95), (.95, 1.15, 5.9), wall, .03); C.box("ACV_pier_cap", (GX + s * (GAP + .30), -.10, GZ + 5.98), (1.2, 1.4, .18), cop, .03)
    C.box("ACV_gate_lintel", (GX, .05, GZ + GH + 1.2), (2 * GAP + .1, .62, 2.4), wall, .03)
    for s in (-1, 1):                                             # 2 leaves of riveted sheet; the small door is cut in the right one
        C.box("ACV_gate_backing", (GX + s * GAP / 2, .05, GZ + GH / 2), (GAP, .03, GH + .1), edge, 0)
        for x0, x1 in ((.03, 2.02), (2.02, GAP - .12)): C.box("ACV_gate_sheet", (GX + s * (x0 + x1) / 2, yg, GZ + .06 + GH / 2), (x1 - x0 - .018, .05, GH - .10), steel, .010)      # 1 broad plate and 1 narrow one: the seam stays clear of the lamp
        for z in (.35, 2.32, GH - .28): C.box("ACV_gate_rail", (GX + s * (GAP / 2 - .02), yg - .045, GZ + z), (GAP - .12, .05, .12), edge, .006)
        for x in (.10, GAP - .18): C.box("ACV_gate_stile", (GX + s * x, yg - .045, GZ + GH / 2 + .05), (.12, .05, GH - .12), edge, .006)
        for z in (.62, 1.75, 2.90, 4.05):
            for x in (.10, GAP - .18): bpy.ops.mesh.primitive_uv_sphere_add(radius=.034, segments=12, ring_count=7, location=(GX + s * x, yg - .072, GZ + z)); bpy.context.object.data.materials.append(edge); bpy.context.object.name = "ACV_gate_rivet"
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
    for i in range(0):                                            # moths round the bulb
        bm = bmesh.new(); [bm.faces.new([bm.verts.new(v) for v in ((0, 0, 0), (s * .011, .006, .004), (s * .009, -.008, .003))]) for s in (-1, 1)]; o = FB.new_obj(f"ACV_moth_{i}", bm, [mo]); a0, w0, r0 = rng.uniform(0, 6), rng.choice((-1, 1)) * rng.uniform(.10, .17), rng.uniform(.10, .26)
        for f in range(1, FRAMES + 1, 2): a = a0 + w0 * f; r = r0 * (1 + .4 * math.sin(.071 * f + i)); o.location = (bx + r * math.cos(a), by - .05 + .7 * r * math.sin(a), bz - .02 + .10 * math.sin(.13 * f + 2 * i)); o.rotation_euler = (math.sin(f * 1.7) * .8, a, a * 1.3); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    C.light("night", key_energy=.8, key_rot=(48, 0, -30), world_strength=.55, haze=((GX, -4, 3), (18, 10, 7), .030))
    log("recolour", RC.recolour(subjects=["ACV_door", "ACV_bulb"], warm=["ACV_bulb"], warm_emit=["ACV_bulb"], subject_sat=.3, subject_coat=.18, keep=["ACV_puddle", "ACV_beam_haze", "ACV_key"])); P.grey_leaves(); [setattr(q.inputs["Coat Roughness"], "default_value", .38) for m_ in bpy.data.materials if m_.name.startswith("ACV_door") for q in m_.node_tree.nodes if q.type == "BSDF_PRINCIPLED"]  # night: the leaves stay grey (PC, 24 Dec)
    C.camera_move("camA", (GX - 1.7, -12.4, GZ + 3.7), (GX + .45, -7.0, GZ + 2.75), (GX + .35, 0, GZ + 2.15), (dx, 0, GZ + 1.55), 34, focus=(dx, -.1, GZ + 1.3), fstop=4.0, frames=FRAMES); EXPO = 1.0; DEF = "start,end"
bpy.context.scene.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or DEF, EXPO, log)
