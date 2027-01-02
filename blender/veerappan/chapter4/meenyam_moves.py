# The movement of meenyam_ambush_v1.py (MOVE=1). It runs inside that script, with its names (at, gz, head, car, lor, puff, spark ...), just before the scene is saved. PC, 2 Jan 2027
import move_cam as MC
N = FRAMES; T_ = lambda k: (k - 1) / 24; sm = lambda t: float(np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))); P3 = lambda s, d, h: Vector((*at(s, d), gz(*at(s, d)) + h)); R3 = lambda s, d, h: Vector((*at(s, d), gz(*at(s, 0)) + h))      # R3: height over the middle of the road
def smooth(a, w): k = np.hanning(w + 2)[1:-1]; k /= k.sum(); a = np.asarray(a, float); return np.convolve(np.pad(a, w // 2, "reflect", reflect_type="odd"), k, "valid")[:len(a)]
def roll_on(o, way, d, wheels, up, dive=None, w=9):
    """a vehicle drives along the road: way(t) = metres along it; it follows the ruts, leans and dips like a heavy thing on springs"""
    X, Yw, Z, PI, RO = [], [], [], [], []
    for k in range(1, N + 1):
        s = way(T_(k)); x, y = at(s, d); a, b_ = (gz(*at(s + q, d)) for q in wheels); l_, r_ = gz(*at(s, d - .68)), gz(*at(s, d + .68)); X.append((x, y)); Yw.append(head(s)); Z.append(gz(x, y) if wheels[0] == 0 else (a + b_) / 2); PI.append(-math.atan2(a - b_, wheels[0] - wheels[1])); RO.append(math.atan2(l_ - r_, 1.36) * .55)
    Z, PI, RO, Yw = smooth(Z, w), smooth(PI, w), smooth(RO, w + 4), smooth(np.unwrap(Yw), w); o.rotation_mode = "XYZ"
    for k in range(1, N + 1):
        i = k - 1; o.location = (*X[i], Z[i] + up); o.rotation_euler = (RO[i], PI[i] + math.radians(dive(T_(k)) if dive else 0), Yw[i]); o.keyframe_insert("location", frame=k); o.keyframe_insert("rotation_euler", frame=k)
def cloud(o, way, back, d, h, dens=lambda t: 1.0, rise=.25):
    """a puff of dust that stays behind a vehicle: the cloud goes with it, its pattern stays over the ground and climbs slowly"""
    N_ = o.material_slots[0].material.node_tree.nodes; mp = next(q for q in N_ if q.type == "MAPPING"); m2 = next(q for q in N_ if q.type == "MATH" and not q.inputs[1].links and abs(q.inputs[1].default_value) > 0 and q.outputs[0].links and q.outputs[0].links[0].to_node.type in ("PRINCIPLED_VOLUME", "MATH") and q.operation == "MULTIPLY" and any(l.to_node.type == "PRINCIPLED_VOLUME" for l in q.outputs[0].links)); L0 = Vector(mp.inputs["Location"].default_value); D0 = m2.inputs[1].default_value; s0 = way(0)
    for k in range(1, N + 1):
        s = way(T_(k)) - back; x, y = at(s, d); o.location = (x, y, gz(x, y) + h); o.rotation_euler.z = head(s); mp.inputs["Location"].default_value = (L0.x + (s - s0) / 2.2, L0.y, L0.z - rise * T_(k) / 1.6); m2.inputs[1].default_value = D0 * dens(T_(k)); o.keyframe_insert("location", frame=k); o.keyframe_insert("rotation_euler", index=2, frame=k); mp.inputs["Location"].keyframe_insert("default_value", frame=k); m2.inputs[1].keyframe_insert("default_value", frame=k)
def drift(o, v=(.10, .03, .10), dens=None):
    """smoke that hangs in the air: it turns over in itself and goes with the wind"""
    N_ = o.material_slots[0].material.node_tree.nodes; mp = next(q for q in N_ if q.type == "MAPPING"); L0 = Vector(mp.inputs["Location"].default_value); m2 = next(q for q in N_ if q.type == "MATH" and q.operation == "MULTIPLY" and not q.inputs[1].links and any(l.to_node.type == "PRINCIPLED_VOLUME" and l.to_socket.name == "Density" for l in q.outputs[0].links)); D0 = m2.inputs[1].default_value; p0 = o.location.copy()
    for k in range(1, N + 1, 4):
        t = T_(k); mp.inputs["Location"].default_value = L0 - Vector(v) * t; mp.inputs["Location"].keyframe_insert("default_value", frame=k); o.location = p0 + Vector((v[0] * .5 * t, v[1] * .5 * t, 0)); o.keyframe_insert("location", frame=k)
        if dens: m2.inputs[1].default_value = D0 * dens(t); m2.inputs[1].keyframe_insert("default_value", frame=k)
def burst(name, s, d, f0, size, dens, seed, col=(.50, .53, .51), life=6.0, grow=1.6):
    """a burst of earth and smoke: it stands up in a second, then thins out"""
    o = puff(name, s, d, .2, (1, 1, 1), dens, seed, col); N_ = o.material_slots[0].material.node_tree.nodes; mp = next(q for q in N_ if q.type == "MAPPING"); mp.inputs["Scale"].default_value = tuple(v / 1.7 for v in size); m2 = next(q for q in N_ if q.type == "MATH" and q.operation == "MULTIPLY" and not q.inputs[1].links and any(l.to_node.type == "PRINCIPLED_VOLUME" and l.to_socket.name == "Density" for l in q.outputs[0].links)); D0 = m2.inputs[1].default_value; p0 = o.location.copy(); L0 = Vector(mp.inputs["Location"].default_value)
    for k in range(1, N + 1, 1):
        t = (k - f0) / 24; on = t >= 0 and t < life; o.hide_render = not on; o.keyframe_insert("hide_render", frame=k)
        if on: g = 1 - math.exp(-t * 2.6 / grow); z = .12 + .88 * g; o.scale = (size[0] * z, size[1] * z, size[2] * z); o.location = p0 + Vector((.05 * t, 0, size[2] * .62 * z + .10 * t)); m2.inputs[1].default_value = D0 * (1 / (z ** 1.6)) * (1 - sm(t / life)) ** 1.3; mp.inputs["Location"].default_value = L0 - Vector((.02, .02, .42 * (1 - math.exp(-t * 1.2)) + .05 * t)); [q.keyframe_insert(p, frame=k) for q, p in ((o, "scale"), (o, "location"), (m2.inputs[1], "default_value"), (mp.inputs["Location"], "default_value"))]
    return o
def const(id_):      # no values in between: a flash is there or it isn't
    a = id_.animation_data and id_.animation_data.action
    if a:
        for fc in [c for l in a.layers for st in l.strips for bag in st.channelbags for c in bag.fcurves] if hasattr(a, "layers") else a.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
def even_z(keys, w=61):      # the ground is bumpy, the crane isn't
    Z = smooth([k.z for k in keys], w); return [Vector((k.x, k.y, z)) for k, z in zip(keys, Z)]
def bake_cam(P, L, F, lens, fst):
    cam.animation_data_clear(); cam.rotation_mode = "QUATERNION"; cam.data.lens = lens; fo = bpy.data.objects.new("ACV_ride_focus", None); sc.collection.objects.link(fo); cam.data.dof.use_dof = True; cam.data.dof.focus_object = fo; cam.data.dof.aperture_fstop = fst; qp = None
    for k in range(1, N + 1):
        q = (L[k - 1] - P[k - 1]).to_track_quat("-Z", "Y"); q = -q if qp is not None and q.dot(qp) < 0 else q; qp = q.copy(); cam.location = P[k - 1]; cam.rotation_quaternion = q; fo.location = F[k - 1]; [o.keyframe_insert(p, frame=k) for o, p in ((cam, "location"), (cam, "rotation_quaternion"), (fo, "location"))]
def clear_path(P, r=2.4):      # no bush in the lens
    for o in list(sc.objects):
        if o.type == "MESH" and o.name.startswith("ACV_wood") and max(o.dimensions) < 30:
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; lo, hi = [min(q[i] for q in bb) for i in range(3)], [max(q[i] for q in bb) for i in range(3)]
            if any(Vector([max(lo[i] - p[i], 0, p[i] - hi[i]) for i in range(3)]).length < (.35 if max(o.dimensions) > 4 else .6) for p in P[::12]): o.hide_render = True; log("away from the lens", o.name)
if VIEW == "DRIVE":      # a crane over the road goes ahead of them, lets them come closer and climbs
    V0 = E("SPEED", "2.8"); cw = lambda t: E("S0", "40") + V0 * t; lw = lambda t: cw(t) - 13.5 - .5 * sm(t / 16); roll_on(car, cw, -.15, (1.3, -1.3), -.015); roll_on(lor, lw, -.10, (0, -4.2), -.02)
    for o in [o for o in sc.objects if o.name.startswith("ACV_dust_")]: cloud(o, lw if o.name.endswith("1") else cw, 8.2 if o.name.endswith("1") else 4.3, -.1, .7 if o.name.endswith("1") else .4)
    U = [MC.ease((k - 1) / (N - 1), .2) for k in range(1, N + 1)]; P = even_z([R3(cw(T_(k)) + 15.5 - 7.2 * U[k - 1], -.9 + 1.5 * U[k - 1], 2.7 + 2.9 * U[k - 1]) for k in range(1, N + 1)]); L_ = even_z([R3(cw(T_(k)) - .5 - 2.2 * U[k - 1], -.15, 1.0 - .2 * U[k - 1]) for k in range(1, N + 1)]); Fo = even_z([R3(cw(T_(k)), -.15, 1.0) for k in range(1, N + 1)]); clear_path(P); bake_cam(P, L_, Fo, E("LENS", "32"), 5.0)
elif VIEW == "BEND":      # from the edge of the road: the boulders; the car comes past us, brakes, the lorry stops behind it, then it's quiet
    v0 = 4.6
    def brake(end, t1, way):
        tb = 2 * way / v0; s0 = end - way - v0 * t1; return (lambda t: s0 + v0 * t if t < t1 else (s0 + v0 * t1 + v0 * (t - t1) - v0 * (t - t1) ** 2 / (2 * tb) if t < t1 + tb else end)), (lambda t: 0 if t < t1 else (1.15 * sm((t - t1) / .5) if t < t1 + tb else 1.15 * math.exp(-3.4 * (t - t1 - tb)) * math.cos(8.5 * (t - t1 - tb))))
    (cw, cd_), (lw, ld_) = brake(CS, 4.0, 8.0), brake(LS, 5.1, 6.6); roll_on(car, cw, CD, (1.3, -1.3), -.015, cd_, 7); roll_on(lor, lw, LD, (0, -4.2), -.02, lambda t: .6 * ld_(t), 9)
    for nm, w, bk, sz, dn in (("ACV_dust_1", lw, 7.6, (6.0, 2.6, 1.5), .36), ("ACV_dust_2", cw, 4.2, (3.2, 1.9, .9), .34)): cloud(puff(nm, 90, 0, .5, sz, dn * KS, 2 if nm[-1] == "1" else 5, (.56, .62, .60)), w, bk, -.1, sz[2] * .45, lambda t: 1 - .75 * sm((t - 8) / 7))
    drift(puff("ACV_smoke_2", 112, .6, .7, (7.5, 3.2, 1.5), .10 * KS, 4, (.56, .62, .60)), (.16, .02, .08), lambda t: sm((t - 5) / 3) * (1 - .6 * sm((t - 9) / 6)))
    u = lambda k: MC.ease((k - 1) / (N - 1), .2); P = [R3(102.3 + .5 * u(k), -3.15 + .1 * u(k), .95 + .95 * u(k)) for k in range(1, N + 1)]; P = even_z(P, 31); L_ = even_z([R3(116.6 + 1.0 * u(k), .1 + .3 * u(k), .95 - .15 * u(k)) for k in range(1, N + 1)], 31); clear_path(P); bake_cam(P, L_, [R3(114.5, 0, 1)] * N, E("LENS", "32"), 5.0)
elif VIEW == "FIGHT":      # nearly still, low, behind them: red flashes between the trees, earth flies up, smoke
    for o in [o for o in sc.objects if o.name.startswith("ACV_smoke_")]: drift(o, (.13, .05, .12))
    for i, f in enumerate(COPS):
        if i in MOVER:
            to = MOVER[i]; pl = {0: ((0, 0), (2.6, 0), (3.5, 1), (8.2, 1), (8.9, .35), (10.2, .35), (11.0, 1), (16.2, 1)), 2: ((0, .1), (1.2, .1), (2.1, 1), (6.4, 1), (7.1, .2), (8.0, .2), (8.9, 1), (16.2, 1))}[i]
            for k in range(1, N + 2, 2):
                t = T_(k); j = next(q for q in range(len(pl) - 1) if t <= pl[q + 1][0]); a, b2 = pl[j], pl[j + 1]; to(k, a[1] + (b2[1] - a[1]) * sm((t - a[0]) / (b2[0] - a[0])))
        else: MC.sway(f, N, 40 + i, .30)
    rf = random.Random(1408); SITES = SHOTS + [(113.2, 10.4, .7, .7, 11), (119.2, 8.3, .6, .65, 13), (108.4, 10.8, .9, .5, 17)]; parts = {q: spark(*q, 3.4) for q in SITES}; ev = []; k = 20
    while k < N - 8: ev.append((k, rf.choice([q for q in SITES if not ev or q != ev[-1][1]]))); k += rf.choice((9, 10, 12, 13, 16, 19, 24, 31))
    log("flashes", len(ev), [e[0] for e in ev]); assert all(sum(1 for e in ev if a <= e[0] < a + 24) <= 3 for a in range(1, N))      # never more than 3 in a second
    for q, things in parts.items():
        mine = [e[0] for e in ev if e[1] == q]
        for o in things:
            li = o.type == "LIGHT"; e0 = o.data.energy if li else 0; s0 = o.scale.copy(); last = None
            for k in range(1, N + 1):
                v = 1.0 if k in mine else (.35 if k - 1 in mine and not o.name.startswith("ACV_flash_star") else 0)
                if v == last: continue
                last = v
                if li: o.data.energy = e0 * v; o.data.keyframe_insert("energy", frame=k)
                else: o.hide_render = v == 0; o.keyframe_insert("hide_render", frame=k); o.scale = s0 * (1 if v == 1 or v == 0 else .62); o.keyframe_insert("scale", frame=k)
            const(o.data if li else o)
    burst("ACV_burst_0", 111.3, 2.3, 74, (2.9, 2.3, 2.9), .95, 21); burst("ACV_burst_1", 118.6, 1.2, 246, (2.6, 2.2, 2.6), .85, 33)      # Supreme Court: bombs and guns
    for i, (s_, d_, f0) in enumerate(((104.2, 1.9, 38), (110.3, -.2, 112), (108.3, 2.6, 139), (112.6, 1.4, 190), (103.0, .9, 214), (109.6, 1.6, 301), (115.9, -1.9, 330))): burst(f"ACV_spurt_{i}", s_, d_, f0, (.42, .42, .62), 1.5, 50 + i, (.62, .62, .57), 1.5, .7)
    for f0, s_, d_ in ((74, 111.3, 2.3), (246, 118.6, 1.2)):
        l = bpy.data.lights.new("ACV_blast", "POINT"); l.color = (1.0, .075, .035); l.shadow_soft_size = .3; o = bpy.data.objects.new("ACV_blast", l); sc.collection.objects.link(o); o.location = P3(s_, d_, .8)
        for k, v in ((1, 0), (f0, 250), (f0 + 1, 150), (f0 + 2, 62), (f0 + 4, 16), (f0 + 7, 0)): l.energy = v; l.keyframe_insert("energy", frame=k)
        const(l)
    c0, l0 = R3(103.5, -7.5, 1.75), P3(111, 0, 2.6); c1, l1 = R3(104.15, -7.15, 1.55), P3(111.4, .2, 2.55); MC.ride(cam, [(0, c0, l0, P3(108, -1.5, 1)), (1, c1, l1, P3(108, -1.5, 1))], N, 28, E("FST", "4.0"), r=.25)
elif VIEW == "AFTER":      # the same road, nobody: up through the smoke
    for o in [o for o in sc.objects if o.name.startswith("ACV_smoke_")]: drift(o, (.10, .04, .13), lambda t: 1 - .35 * sm(t / 16))
    K_ = [(0, R3(98.6, -5.2, 1.75), P3(110, 1.6, 1.5), P3(108, 0, 1)), (.5, R3(97.8, -5.0, 3.9), P3(110.8, 1.0, 1.1), P3(109, 0, 1)), (1, R3(96.7, -3.9, 7.3), P3(111.8, .3, .4), P3(110, 0, 1))]; clear_path([MC.path([(k[0], k[1]) for k in K_], q / 20) for q in range(21) for _ in range(12)]); MC.ride(cam, K_, N, 27, E("FST", "4.0"), r=.22, end=.92)
sc.frame_start, sc.frame_end = 1, N; sc.frame_set(1)
