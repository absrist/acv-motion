# The movement of the scenes of answers_2jan_v1.py (MOVE=1). It runs inside that script, with its names (f, g, way, side, light, only ...), after the camera has been set and before the scene is saved. PC, 2 Jan 2027
import move_cam as MC
V3 = lambda *a: Vector(a); N = int(E("N", "384")); sc.frame_start, sc.frame_end = 1, N; go = lambda keys, **k: MC.ride(cam, keys, N, lens, float(E("FST", str(fst))), **k)
if SHOT == "BOAT":      # the camera stands on the bank, he leaves: 9 m in 16 seconds, the lamp gets smaller on the water
    root = D.objects.new("ACV_leaves", None); sc.collection.objects.link(root); root.location = g; bpy.context.view_layer.update()
    for o in [b, f, lp] + bl + [o for o in D.objects if o.name.startswith(("ACV_paddle_", "ACV_lantern_far", "ACV_onred", "ACV_lantern_warm_halo"))]: MC.hold(o, root)
    dist = lambda t: .40 * t + .0115 * t * t
    for k in range(1, N + 1):
        t = k / 24; root.location = g + way * dist(t) + side * (.10 * math.sin(t / 5.5)) + V3(0, 0, .010 * math.sin(2 * math.pi * t / 3.1)); root.rotation_euler = (math.radians(.9 * math.sin(2 * math.pi * t / 3.7)), math.radians(1.1 * math.sin(2 * math.pi * t / 4.6 + 1)), math.radians(2.6 * math.sin(2 * math.pi * t / 15))); root.keyframe_insert("location", frame=k); root.keyframe_insert("rotation_euler", frame=k)
    for k in range(1, N + 30, 30): t = k / 24; ST.key(f, k, lean=E("LEAN", "7") + .5 * math.sin(2 * math.pi * t / 4.4), nod=4 + 1.2 * math.sin(2 * math.pi * t / 8.5))
    d1 = dist(N / 24); go([(0, ca, la, foc), (1, ca + V3(0, 0, .16), g + way * (2.2 + d1) + V3(0, 0, .74), foc + way * d1)], r=.25)
elif SHOT == "MIRROR":      # a slow slide past his back: the room in the mirror wanders, he practises a voice
    for q in D.objects:
        if q.name.startswith("Key_"): q.animation_data_clear()
    for k in range(1, N + 12, 12): t = k / 24; ST.key(f, k, lean=6 + .5 * math.sin(2 * math.pi * t / 4.2), nod=E("NOD", "0") + 1.5 * math.sin(2 * math.pi * t / 2.9) * math.sin(2 * math.pi * t / 13) + .8 * math.sin(2 * math.pi * t / 7.7), turn=1.8 * math.sin(2 * math.pi * t / 9.1))
    go([(0, V3(hx + .44, E("CY", "-3.05"), 1.07), V3(hx + .24, 0, 1.09), foc), (1, V3(hx - .36, E("CY", "-3.05"), 1.13), V3(hx + .10, 0, 1.11), foc)])
elif SHOT == "RIVER":      # first only the pot on its stone, then the camera slides to the left and he comes into the picture
    MC.sway(f, N, 3); go([(0, V3(-.18, -1.78, .88), V3(.66, 9.0, 1.16), pot), (.45, V3(-1.12, -1.74, .84), V3(-.40, 9.0, 1.19), V3(fx, fy, 1.0)), (1, V3(-1.80, -1.70, .80), V3(-1.08, 9.0, 1.22), V3(fx, fy, 1.0))], end=.92)
elif SHOT == "TENT":      # as Gopal sees it: a long lens, a dark trunk slides away and lets him out
    bark = next((m for m in D.materials if any(k in m.name.lower() for k in ("bark", "trunk")) and m.users), None); log("bark", bark.name if bark else None, [m.name for m in D.materials if m.users][:60]); p0, p1 = V3(-3.70, -7.5, 1.50), V3(-1.90, -7.5, 1.60); zt = gz(-2.7, -4.4, [n_ for n_ in wet_ if n_ in D.objects]) if wet_ else 0
    d0 = (V3(el.x, el.y, 1.2) - p0); d0.z = 0; d0.normalize(); a_ = p0 + d0 * 3.2; MC.trunk("ACV_near_trunk_0", a_.x + .03, a_.y, -.1, .155, 6.5, bark, 4, (.012, 0), dark=E("BARK", ".22")); MC.trunk("ACV_near_trunk_1", -.40, -3.75, -.1, .125, 6.5, bark, 9, (-.02, 0), dark=E("BARK", ".22"))
    go([(0, p0, V3(el.x - .50, el.y, 1.16), foc), (1, p1, V3(el.x - .62, el.y, 1.10), foc)])
elif SHOT == "HERO":      # he stands before the lamp and hides it; the camera comes round his back and finds the film camera
    stand_still(f); MC.sway(f, N, 8, .30); a0, a1, R0 = math.radians(E("A0", "31")), math.radians(E("A1", "-11")), 3.45; P_ = lambda a, r, z: V3(fx + r * math.sin(a), fy - r * math.cos(a), z)
    K_ = []
    for i in range(5): u = i / 4; a = a0 + (a1 - a0) * u; K_.append((u, P_(a, R0 + .5 * u, 1.34 + .08 * u), V3(fx - 1.05 - .12 * u, fy + 2.6 + .45 * u, 1.34 - .04 * u), V3(fx, fy + .3 + .5 * u, 1.4)))
    go(K_, end=.9)
elif SHOT == "TAKEN":      # they walk away from us, the camera follows more slowly and loses them in the haze
    for n_ in ("red", "pale"): MC.hold(D.objects["ACV_on_" + n_], D.objects["ACV_" + n_])
    for o in D.objects:      # 2 single stars in the bright evening sky looked like broken pixels
        if o.name.startswith("ACV_star"): o.hide_render = True
    go([(0, V3(-.95, 5.3, 1.30), V3(.42, 14.5, 1.05), V3(.45, 13.2, 1.1)), (1, V3(-.30, 10.2, 1.62), V3(.62, 24.0, 1.10), V3(.55, 21.0, 1.1))], r=.12)
elif SHOT == "QUEUE":      # along the line of people, from behind, and up until the gate is seen
    for i, q in enumerate([o for o in D.objects if o.name.startswith("ACV_queue_")]): MC.sway(q, N, 100 + i, .55, 16)
    go([(0, V3(.92, -2.6, 1.52), V3(-.60, 12, 1.30), V3(-.6, 5, 1.4)), (1, V3(1.12, 1.9, 2.72), V3(-.45, 17, 1.05), V3(-.5, 9, 1.4))])
sc.frame_set(1)
