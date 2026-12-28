# makes chapter6/cows_v2.py out of cows_v1.py: the post is gone
D = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/chapter6/"; s = open(D + "cows_v1.py", encoding="utf8").read()
def s1(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
s1('"""The old checkpost, a year later (PC, 27 Dec 2026): the Ending S12.', '"""v2 (29 Dec 2026): THE POST IS GONE, like the line says. Only its floor with low bits of wall and fallen tiles, 1 concrete post, 1 stump, and the striped pole lies in the grass. (v1 still had the hut and the raised pole: a stranger said "the police post still stands".) Made out of cows_v1.py: same road, light, cows, camera.\nThe old checkpost, a year later (PC, 27 Dec 2026): the Ending S12.')
a = s.index("    for i, x in enumerate((xl, xr)): C.box(f\"ACV_barrier_post{i}\""); b = s.index('    log("post")')
new = '''    def low(name, c, size, mat, yaw=0.0, bev=.02, tilt=(0, 0)): o = C.box(name, c, size, mat, bev, rot_z=yaw); o.rotation_euler = (tilt[0], tilt[1], yaw); C.uv_metres(o) if mat is hw else None; return o
    hw = Q.photo_grey("ACV_hut_wall", "painted_plaster_wall", "#77746a", "#b8b3a6", (.75, .95), .7, nstr=.6); Q.rain(hw, amt=.4, wide=.5, speck=.12); r2 = random.Random(5); HX, HY = bx - 5.35, BY + 2.0; zf = gf(HX, HY)
    low("ACV_barrier_post0", (xl, BY, gf(xl, BY) + .50), (.24, .24, 1.25), con, .10, .02, (.03, -.06)); C.cyl("ACV_barrier_pin", (xl - .02, BY - .22, gf(xl, BY) + 1.02), (xl - .02, BY + .02, gf(xl, BY) + 1.02), .03, ir)
    low("ACV_barrier_post1", (xr, BY, gf(xr, BY) + .16), (.24, .24, .55), con, -.1, .03, (.05, .08)); [C.cyl(f"ACV_barrier_rod{k}", (xr + dx_, BY + dy_, gf(xr, BY) + .40), (xr + dx_ * 1.7, BY + dy_ * 1.3 - .03, gf(xr, BY) + .62 + .05 * k), .007, ir, seg=6) for k, (dx_, dy_) in enumerate(((-.07, -.06), (.07, .05), (.05, -.07)))]
    PA, PB = Vector((xl - .55, BY - 3.4, 0)), Vector((xl - 1.25, BY + 2.6, 0)); PA.z, PB.z = gf(PA.x, PA.y) + .055, gf(PB.x, PB.y) + .075; n_b = 11      # the pole, down in the grass beside the road
    for k in range(n_b): C.cyl(f"ACV_barrier_pole{k}", tuple(PA.lerp(PB, k / n_b)), tuple(PA.lerp(PB, (k + 1) / n_b)), .048 - .0012 * k, w_ if k % 2 else d_, seg=18)
    low("ACV_barrier_weight", (xl - .28, BY - 1.35, gf(xl, BY - 1.35) + .10), (.42, .24, .24), con, .5, .02, (.06, .04))
    low("ACV_hut_floor", (HX, HY, zf + .06), (2.75, 3.25, .42), con, 0, .035); top = zf + .27; C.uv_metres(bpy.data.objects["ACV_hut_floor"])
    for k, (x, y, lx, ly, h_) in enumerate(((-1.20, 1.05, .22, .95, .92), (-1.20, .20, .22, .78, .62), (-1.20, -.72, .22, 1.06, .34), (-.62, 1.46, .96, .22, .74), (.30, 1.46, .88, .22, .40), (-.72, -1.46, .78, .22, .28), (1.16, 1.10, .22, .78, .52), (1.16, .42, .22, .56, .24), (1.16, -1.24, .22, .52, .36))): low(f"ACV_hut_bit{k}", (HX + x, HY + y, top + h_ / 2 - .02), (lx, ly, h_), hw, r2.uniform(-.02, .02), .035)
    tile_ = [solid(f"ACV_tile_bit{k}", c, .8) for k, c in enumerate(("#4d5250", "#5b5a52", "#43484a"))]; [grain(m_, 90, .4, .001) for m_ in tile_]
    for k in range(34): x, y = HX + r2.uniform(-1.0, 2.1), HY + r2.uniform(-2.2, 1.6); on = abs(x - HX) < 1.05 and abs(y - HY) < 1.35; low(f"ACV_tile{k}", (x, y, (top if on else gf(x, y)) + .018 + .012 * (k % 3)), (r2.uniform(.12, .30), r2.uniform(.12, .20), .022), tile_[k % 3], r2.uniform(0, 3), .004, (r2.uniform(-.16, .16), r2.uniform(-.16, .16)))
'''
s = s[:a] + new + s[b:]
s1('for x in (xl, xr) for _ in range(70)]; tufts("ACV_grass", GP, xy, gf, 12, (.6, 1.5))', '''for x in (xl, xr) for _ in range(70)]
    def off(p):      # the pole can be seen from the road: short grass on its near side; none on the hut's floor
        a_, d_v = PA.xy, (PB - PA).xy; t_ = max(0, min(1, (Vector(p) - a_).dot(d_v) / d_v.length_squared)); q_ = a_ + d_v * t_; dx_ = p[0] - q_.x; return not (-.10 < dx_ < .62 and 0 < t_ < 1 and rs.random() < .90) and not (abs(p[0] - HX) < 1.4 and abs(p[1] - HY) < 1.65)
    xy = [p for p in xy if off(p)]; tufts("ACV_grass", GP, xy, gf, 12, (.6, 1.5)); r3 = random.Random(9)
    tufts("ACV_grass_ruin", GP, [(HX + r3.uniform(-.95, 1.0), HY + r3.uniform(-1.3, 1.3)) for _ in range(46)], lambda a, b: top - .02, 5, (.4, 1.0)); tufts("ACV_grass_foot", GP, [(HX + s_ * r3.uniform(1.38, 1.62), HY + r3.uniform(-1.7, 1.7)) for s_ in (-1, 1) for _ in range(60)] + [(HX + r3.uniform(-1.4, 1.4), HY + s_ * r3.uniform(1.62, 1.85)) for s_ in (-1, 1) for _ in range(50)], gf, 6, (.6, 1.4))''')
p = D + "cows_v2.py"; compile(s, p, "exec"); open(p, "w", encoding="utf8", newline="\n").write(s); print("ok")
