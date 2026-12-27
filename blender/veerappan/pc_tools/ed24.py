import sys; sys.path.insert(0,"C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/am")
from edlib import *
edit(V+"figures/still_people_v1.py",[
('  blender -b <base.blend> -y --python still','''  SHOT=GROUP   VII S01  "After dark, Nedumaran's group goes into the forest."  Dark backs in a line behind 1 torch
  SHOT=CROP    IX S01   "That night, he has 1 guard."  Men come out of the tall crop, the red one in front, towards the lit window
  SHOT=GUEST   IX S03   "They hold Veerappan in a forest guest house."  2 policemen walk him to the door. (Then the same picture, the door open, nobody)
  blender -b <base.blend> -y --python still'''),
('"ACV_road", "ACV_ve_near"','"ACV_road", "ACV_camp_ground", "ACV_fh_land", "ACV_fh_near", "ACV_fh_field", "ACV_gh_land", "ACV_gh_near", "ACV_ve_near"'),
('bpy.context.view_layer.update(); mist_on(','''elif SHOT == "GROUP":      # they walk where the lens will walk later: that line lies on the path
    ln = [eye(f)[0] for f in range(1, sc.frame_end + 1, 12)]; ys, xs = np.array([q.y for q in ln]), np.array([q.x for q in ln]); ord_ = np.argsort(ys); line = lambda y: float(np.interp(y, ys[ord_], xs[ord_])) + E("S", "0"); sc.frame_set(F0); D = E("D", "4.0")
    for i, (n, kind, h, dy, dx, ph) in enumerate((("last", "man-trousers", 1.72, 0, .12, .05), ("third", "man-lungi", 1.66, 1.5, -.16, .48), ("second", "man-dhoti", 1.68, 3.1, .10, .80), ("first", "gang-lungi", 1.70, 4.7, -.06, .30))): y = p.y + D + dy; v = walker(n, kind, h, "plain", line(y) + dx, y, 0, 0, F0, E("SP", ".80"), ph, path=lambda t, dx=dx: line(t) + dx)
    T = bpy.data.objects["ACV_torch"]; T.animation_data_clear(); T.data.animation_data_clear(); [T.constraints.remove(c) for c in list(T.constraints)]; T.parent = v; T.matrix_parent_inverse.identity(); hx, hy, hz = (float(q) for q in left_hand(v, F0)); T.rotation_mode = "XYZ"; T.location = (hx, hy + .18, hz + .03); T.rotation_euler = (math.radians(90 - E("DOWN", "6")), 0, math.radians(E("OUT", "-3"))); T.data.energy = E("TORCH", "900"); T.data.spot_size = math.radians(E("CONE", "50")); log("torch", T.data.energy)
elif SHOT == "CROP":
    for n, kind, h, lk, x, y, ph, gun in (("veerappan", "leader-tall", 1.80, "red_soft", E("VX_", "-.55"), E("VY_", "-9.6"), .12, True), ("a", "gang-blanket", 1.70, "gang_dark", -2.7, -11.6, .55, True), ("b", "gang-lungi", 1.66, "gang_dark", 1.75, -11.0, .86, True), ("c", "man-lungi", 1.68, "gang_dark", 3.1, -13.2, .34, False)):
        f = walker(n, kind, h, lk, x, y, x * .55 + E("HX", ".2"), -2.0, F0, E("SP", ".80"), ph, gun); v = f if n == "veerappan" else v
    only_him(v, "red_back", (1.6, -2.6, 2.6), E("RED", "8")); only_him(v, "red_side", (-2.0, .4, 2.2), E("RED2", "3"))
elif SHOT == "GUEST":
    y0 = E("VY_", "-8.6")
    for n, kind, h, lk, x, y, ph, gun in (("veerappan", "leader-tall", 1.78, "red_soft", E("VX_", ".42"), y0, .12, False), ("left", "leader-olive", 1.74, "guard", -.42, y0 - .35, .60, True), ("right", "leader-olive", 1.72, "guard", 1.24, y0 - .20, .30, True)):
        f = walker(n, kind, h, lk, x, y, x * .5 + .1, -3.2, F0, E("SP", ".80"), ph, gun); v = f if n == "veerappan" else v
    only_him(v, "red_back", (1.4, -2.6, 2.6), E("RED", "7"))
bpy.context.view_layer.update(); mist_on('''),
])
