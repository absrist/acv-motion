"""v2 (24 Dec, the PC's 18:22 note): long grain without seams on the bench and the doors; the 2 back slats end flush with the posts.
CH03_S14_bench: an empty bench in a long corridor, a folded paper on it (Mac, 2026-12-24). Closed doors, a slow fan's shadow, window light on the paper. Nobody. No flag, no emblem, no text."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch03_common as Q, ch03_yard as Y
from ch03_common import *
OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[bench]", *a, flush=True)
rng = random.Random(14); C.reset(); M = P.materials(); W_, HH, Y0, Y1 = 3.1, 3.9, -2.0, 27.0                                    # corridor along y; windows on the left (x 0), doors and the bench on the right (x W_)
fl = photo_grey("ACV_floor", "concrete_floor_worn_001", "#4a4f4c", "#8d918b", (.16, .5), .45, coat=.15); K.stain(fl, (90, .25), (.7, .3)); lime = photo_grey("ACV_wall_lime", "white_plaster_02", "#8c908a", "#bbbeb6", (.8, .96), .45); Q.rain(lime, .22); dado = photo_grey("ACV_wall_dado", "painted_plaster_wall", "#5b605c", "#858a85", (.35, .7), .5); Q.rain(dado, .22)
wx, wy_, wz = (Y.grain_wood(f"ACV_bench_wood_{a}", "#45453e", "#8f8d82", a, (.28, .6), coat=.2) for a in "xyz"); dr = Y.grain_wood("ACV_door_wood", "#434742", "#777b75", "z", (.4, .75), 55.0, .8); fr = solid("ACV_frame", "#6d726d", .5); grain(fr, 300, .2); dk = solid("ACV_dark", "#0d100f", .9)
C.uv_metres(C.box("ACV_floor", (W_ / 2, (Y0 + Y1) / 2, -.06), (W_ + .6, Y1 - Y0, .12), fl, .004)); C.box("ACV_ceiling", (W_ / 2, (Y0 + Y1) / 2, HH + .06), (W_ + .6, Y1 - Y0, .12), lime, .004); C.box("ACV_end_wall", (W_ / 2, Y1 + .1, HH / 2), (W_ + .6, .2, HH), lime, .004); C.box("ACV_back_wall", (W_ / 2, Y0 - .1, HH / 2), (W_ + .6, .2, HH), lime, .004)
def pier(x, y0, y1, z0, z1, m):
    if y1 - y0 > .01 and z1 - z0 > .01: C.box("ACV_wall", (x, (y0 + y1) / 2, (z0 + z1) / 2), (.30, y1 - y0, z1 - z0), m, .004)
WIN = [(y, y + 1.25) for y in (1.05, 4.55, 8.05, 11.55, 15.05, 18.55, 22.05)]; DO = [(y, y + 1.10) for y in (.2, 6.4, 11.4, 16.4, 21.4)]; y = Y0      # tall windows, closed double doors
for a, b in WIN + [(Y1, Y1)]: pier(-.15, y, a, 0, 1.0, dado); pier(-.15, y, a, 1.0, HH, lime); (pier(-.15, a, b, 0, 1.0, dado), pier(-.15, a, b, 2.75, HH, lime)) if b > a else None; y = b
y = Y0
for a, b in DO + [(Y1, Y1)]: pier(W_ + .15, y, a, 0, 1.0, dado); pier(W_ + .15, y, a, 1.0, HH, lime); pier(W_ + .15, a, b, 2.35, HH, lime) if b > a else None; y = b
for a, b in WIN:
    for q in (a, (a + b) / 2, b): C.box("ACV_window_frame", (-.10, q, 1.875), (.08, .07, 1.75), fr, .006)
    for z in (1.0, 2.15, 2.75): C.box("ACV_window_frame", (-.10, (a + b) / 2, z), (.08, b - a, .07), fr, .006)
    C.box("ACV_sill", (.03, (a + b) / 2, .985), (.36, b - a + .14, .05), dado, .008)
for a, b in DO:
    for q in (a + .03, b - .03): C.box("ACV_door_frame", (W_ + .03, q, 1.18), (.12, .09, 2.36), fr, .006)
    C.box("ACV_door_frame", (W_ + .03, (a + b) / 2, 2.33), (.12, b - a, .09), fr, .006)
    for s in (0, 1):
        w = (b - a - .14) / 2; c = a + .07 + w * (s + .5); C.box("ACV_door_leaf", (W_ + .10, c, 1.15), (.05, w - .008, 2.26), dr, .004); [C.box("ACV_door_panel", (W_ + .072, c, z), (.012, w - .16, h), dr, .006) for z, h in ((.55, .72), (1.55, .92))]
    C.cyl("ACV_door_knob", (W_ + .075, (a + b) / 2 - .05, 1.08), (W_ + .03, (a + b) / 2 - .05, 1.08), .016, fr, 12)
log("corridor")
BY, BL, SH = 4.15, 1.95, .455; bx = W_ - .30                                                                                     # the bench, its back to the wall between 2 doors
for i in range(4): C.box("ACV_bench_slat", (bx - .165 + .11 * i, BY, SH), (.102, BL, .026), wy_, .006)
for i, z in enumerate((.68, .84)): C.box("ACV_bench_back", (W_ - .075 + .008 * i, BY, z), (.024, BL - .312, .085), wy_, .006)
for s in (-1, 1):
    yy = BY + s * (BL / 2 - .13); C.box("ACV_bench_leg", (bx - .16, yy, .222), (.052, .052, .444), wz, .006); C.box("ACV_bench_leg", (W_ - .11, yy, .445), (.052, .052, .89), wz, .006); C.box("ACV_bench_rail", (bx, yy, .405), (.36, .032, .07), wx, .006); C.box("ACV_bench_rail", (bx, yy, .13), (.36, .028, .045), wx, .006)
C.box("ACV_bench_rail", (bx - .16, BY, .405), (.026, BL - .26, .07), wy_, .006)
pap = solid("ACV_paper", "#d3d3c8", .9); grain(pap, 700, .12, .0002); n = 26; V, F = [], []; L1, W1 = .148, .210                     # a sheet folded in half, lifting a little at the open edge
for lay in range(2):
    b0 = len(V)
    for j in range(n + 1):
        for i in range(n + 1): u, v = i / n, j / n - .5; V.append((u * L1, v * W1, .0012 + lay * (.0010 + .020 * u ** 2.2 * (1 + .25 * v)) + .0008 * math.sin(7 * u + 5 * v)))
    F += [(b0 + j * (n + 1) + i, b0 + j * (n + 1) + i + 1, b0 + (j + 1) * (n + 1) + i + 1, b0 + (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
sp = K.mesh("ACV_paper", V, F, pap); sp.location = (bx - .10, BY - .28, SH + .0135); sp.rotation_euler.z = math.radians(22)
FX, FY, FZ_ = W_ / 2, 3.2, 3.10; fan = [K.lathe("ACV_fan_hub", [(0, .07), (.05, .07), (.105, .035), (.11, -.02), (.05, -.05), (0, -.05)], fr, 32)]                   # the ceiling fan, slow
for b in range(3): a = 2 * math.pi * b / 3; o = C.box("ACV_fan_blade", (.36 * math.cos(a), .36 * math.sin(a), 0), (.52, .125, .008), fr, .003, rot_z=a); fan.append(o)
e = K.group("ACV_fan", fan, (FX, FY, FZ_)); C.cyl("ACV_fan_rod", (FX, FY, FZ_ + .05), (FX, FY, HH), .012, fr, 10); STEP = math.radians(7.5)
for f in range(1, FRAMES + 2): e.rotation_euler.z = STEP * f; e.keyframe_insert("rotation_euler", index=2, frame=f)
log("bench, fan")
# light: the sun through the window falls on the bench and the paper; a soft light above the fan throws its slow shadow on the floor and the wall
wy = (WIN[1][0] + WIN[1][1]) / 2; tgt = Vector((bx - .03, BY - .24, SH)); src = Vector((-.15, wy - .28, 2.02)); v = (src - tgt).normalized(); s = Q.sun(6.0, math.degrees(math.asin(v.z)), math.degrees(math.atan2(v.x, v.y)), .7, (1.0, .80, .58)); s.name = s.data.name = "ACV_window_sun"
for a, b in WIN: o = K.lamp("ACV_window_sky", "AREA", (-.45, (a + b) / 2, 1.95), 26, MOON, (1.6, (a + b) / 2, 1.0), shape="RECTANGLE", size=1.2, size_y=1.6); o.visible_camera = False; o.visible_glossy = True
o = K.lamp("ACV_fan_light", "SPOT", (FX, FY, HH - .05), 120, MOON, (FX + .25, FY + .35, 0), spot_size=math.radians(115), spot_blend=.8, shadow_soft_size=.05); o.visible_glossy = False
sk = C.plane("ACV_outside", -6, -5.9, -20, 45, 0, emit("ACV_outside", "#c8d2cf", 1.6)); sk.scale = (1, 1, 1); bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ((-3, -20, -3), (-3, 45, -3), (-3, 45, 9), (-3, -20, 9))]); bpy.data.objects.remove(sk); sk = FB.new_obj("ACV_outside", bm, [bpy.data.materials["ACV_outside"]]); sk.visible_shadow = sk.visible_diffuse = False
Q.sky((.2, .25, .26), (.3, .35, .35), .25); K.haze((W_ / 2, 12, HH / 2), (W_ + .2, 29, HH), .012)
log("recolour", RC.recolour(subjects=["ACV_paper", "ACV_bench"], warm=["ACV_window_sun"], sat=.10, support_dim=.92, subject_sat=.35, subject_coat=.12, keep=["ACV_beam_haze", "ACV_outside", "ACV_window_sun"]))
C.camera_move("camA", (.62, -.85, 1.30), (1.05, .75, 1.12), (2.30, 5.2, .92), (bx - .10, BY + .05, .60), 32, focus=(bx - .05, BY - .25, SH), fstop=3.5, frames=FRAMES); sc = bpy.context.scene; bpy.data.cameras["camA"].clip_start = .03; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .5
sc.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "140", .8, log)
