# fronts.py: detail on the houses near the camera (Mac, 2 Jan 2027; user: "For daylight shots, I think detailing matters"). exec() it inside a render-time block, then
#   fronts(cam=(x, y), radius=130, shop=lambda mid, normal: True / False)      shop says whether a wall gets shops on its ground floor (walls along the road)
# It reads the walls that build_ulsoor made (bays and floors are in their UV map), so everything sits exactly on the windows that are there: frames, bars, sills, AC units, water pipes,
# and shops with boards, shutters, awnings and goods. House, place, height = the map's; all of this detail is ours. Boards carry general words in Kannada and English, no real shop names.
import json as _fj, math as _fm
def fronts(cam, radius=130., shop=None, seed=17, night=False, paint=True, words=True, allsides=False):      # allsides: also the walls that look away from cam (for a camera that flies through)
    fr = np.random.default_rng(seed); ob = bpy.data.objects["UL_buildings"]; me = ob.data; nf = len(me.polygons); get = lambda a, k, n, t=np.float32: (lambda v: (a.foreach_get(k, v), v)[1])(np.empty(n, t)); co = get(me.vertices, "co", len(me.vertices) * 3).reshape(-1, 3)
    lv = get(me.loops, "vertex_index", len(me.loops), np.int32).reshape(nf, 4); uv = get(me.uv_layers["UV"].data, "uv", len(me.loops) * 2).reshape(nf, 4, 2); win = get(me.attributes["win"].data, "value", nf); bid = get(me.attributes["bid"].data, "value", nf); mi = get(me.polygons, "material_index", nf, np.int32)
    p0, p1, p3 = co[lv[:, 0]], co[lv[:, 1]], co[lv[:, 3]]; L = np.linalg.norm(p1 - p0, axis=1); mid = (p0 + p1) / 2; T = (p1 - p0) / np.maximum(L, 1e-6)[:, None]; N = np.c_[T[:, 1], -T[:, 0], np.zeros(nf)]; v_ = np.r_[cam, 0] - mid; d = np.hypot(v_[:, 0], v_[:, 1])
    sel = np.where((win > .5) & (mi == 0) & (d < radius) & (allsides | ((v_ * N).sum(1) > 0)) & (p0[:, 2] > -500) & (L > 2.2))[0]; B, BC, BR = [], [], []; hexl = lambda h: [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))]
    def bx(f, t0, t1, n0, n1, z0, z1, hx, r=.6): B.append([*p0[f][:2], *T[f][:2], *N[f][:2], t0, t1, n0, n1, p0[f][2] + z0, p0[f][2] + z1]); BC.append(hexl(hx) if isinstance(hx, str) else hx); BR.append(r)
    FH = 3.15; bcol = {}; PAINT = ["#E9DCC0", "#E3C4AE", "#C4D2D6", "#CFD9C4", "#E4D79C", "#D2C0AC", "#EDE9E0", "#D9D4CA", "#E6B79B", "#B9C7CF"]; BOARD = ["#8E2420", "#1F4E79", "#1E6B45", "#C9A227", "#E8E4DA", "#5B2C6F", "#B5541C", "#20262B", "#0E6E78", "#D8D2C4"]; GOODS = ["#C4472F", "#E0A93B", "#3E7CB1", "#5E9C5A", "#E9E2D0", "#B8558F", "#F0C75E", "#7A4B2E"]; WRD = []; ns = 0
    for f in sel:
        nb, fl = int(round(uv[f, 1, 0])), int(round(uv[f, 3, 1])); w = L[f] / nb; rb = np.random.default_rng(int(abs(bid[f]) * 1000) % 2 ** 31); frame = rb.choice(["#F0EDE6", "#4A342A", "#2E3236", "#D9D4C8"]); style = rb.random(); isshop = bool(shop and L[f] > 5 and shop(mid[f], N[f])); fine = d[f] < radius * .75
        bcol.setdefault(float(bid[f]), hexl(rb.choice(PAINT)))
        for g in range(1 if isshop else 0, fl):
            for c in range(nb):
                a, b, za, zb = (c + .27) * w, (c + .73) * w, (g + .30) * FH, (g + .74) * FH
                for q in ((a - .05, a + .03, 0, .06, za, zb), (b - .03, b + .05, 0, .06, za, zb), (a - .05, b + .05, 0, .06, zb - .05, zb + .03), (a - .09, b + .09, 0, .13, za - .08, za), ((a + b) / 2 - .025, (a + b) / 2 + .025, 0, .05, za, zb)): bx(f, *q, frame, .5)
                if fine and style < .6: [bx(f, a + k * (b - a) / 8 - .009, a + k * (b - a) / 8 + .009, .09, .108, za, zb, "#2B2F33", .45) for k in range(1, 8)]; [bx(f, a, b, .085, .11, za + k * (zb - za) / 3, za + k * (zb - za) / 3 + .02, "#2B2F33", .45) for k in (0, 1, 2, 3)]
                if fr.random() < .16: q = a + fr.uniform(0, max(.05, b - a - .85)); bx(f, q, q + .82, .1, .42, za - .72, za - .17, "#DAD8D0", .5); bx(f, q + .1, q + .52, .42, .43, za - .66, za - .23, "#33373A", .6); bx(f, q + .05, q + .1, .0, .42, za - .78, za - .72, "#4A4D50", .5); bx(f, q + .72, q + .77, .0, .42, za - .78, za - .72, "#4A4D50", .5)
        for c in range(0, nb + 1, 3): q = min(max(c * w, .15), L[f] - .15) + fr.uniform(-.1, .1); bx(f, q - .05, q + .05, .03, .13, 0 if not isshop else FH, fl * FH + .3, rb.choice(["#CFCBC0", "#9A9C9A", "#7C5A48"]), .55)
        bx(f, 0, L[f], 0, .09, fl * FH - .02, fl * FH + .12, "#E6E1D6", .7); bx(f, 0, L[f], 0, .05, 0, .55, "#77706A", .85)
        if not isshop: continue
        c = 0; OUT = 1.05; bx(f, 0, L[f], 0, OUT + .35, FH - .16, FH + .02, "#BFB8AA", .8)
        while c < nb:
            k = min(nb - c, int(fr.choice([1, 2, 2, 3]))); a, b = c * w, (c + k) * w; c += k; ns += 1; bx(f, a, a + .26, 0, OUT, 0, FH - .16, "#CFC7B8", .8); bx(f, b - .06, b + .04, 0, OUT, 0, FH - .16, "#CFC7B8", .8); bx(f, a, b, 0, OUT + .5, -.1, .14, "#8F897E", .8); bx(f, a + .26, b - .06, .02, .05, .14, FH - .16, "#1A1715", .9); hx = str(fr.choice(BOARD))
            bx(f, a + .1, b - .02, OUT, OUT + .12, 2.22, FH - .1, hx, .35); bx(f, a + .16, b - .08, OUT + .12, OUT + .135, 2.27, 2.31, "#E9E4D8", .4); bx(f, a + .16, b - .08, OUT + .12, OUT + .135, FH - .19, FH - .15, "#E9E4D8", .4); WRD.append((f, (a + b) / 2 + .03, OUT + .14, 2.64, b - a - .5, hx))
            if fr.random() < .3:                                       # shutter down
                hs = str(fr.choice(["#7E868C", "#5E7A8C", "#8C8F86", "#6B7F72"])); bx(f, a + .26, b - .06, OUT - .18, OUT - .14, .14, 2.22, hs, .45); [bx(f, a + .26, b - .06, OUT - .14, OUT - .12, z_, z_ + .035, hs, .4) for z_ in np.arange(.2, 2.2, .1)]
            else:
                bx(f, a + .4, b - .2, .3, .34, 2.12, 2.17, [5.5, 5.2, 4.6], -1.)      # tube light
                for z_ in (.5, .98, 1.46, 1.92):
                    bx(f, a + .3, b - .1, .05, .4, z_ - .03, z_, "#B7A88E", .7); t_ = a + .36
                    while t_ < b - .35: wd = fr.uniform(.1, .3); bx(f, t_, t_ + wd, .1, .34, z_, z_ + fr.uniform(.12, .34), str(fr.choice(GOODS)), .5); t_ += wd + .03
                if fr.random() < .6: q = a + .35; qe = b - .2 if fr.random() < .4 else (a + b) / 2; bx(f, q, qe, OUT - .5, OUT - .1, .14, .98, str(fr.choice(["#8A5A3A", "#D8D4CA", "#3F5E73"])), .5); bx(f, q - .03, qe + .03, OUT - .55, OUT - .05, .98, 1.03, "#D9D2C2", .3)
            if fr.random() < .45: hs = hexl(str(fr.choice(["#B5322A", "#27608C", "#2E7D4F", "#D9A441"]))); [bx(f, a + .1, b, OUT + .1 + j * .16, OUT + .28 + j * .16, 2.2 - j * .07, 2.215 - j * .07, hs, .8) for j in range(6)]      # cloth awning, in small steps
    if not B: print("fronts: nothing near", flush=True); return
    B = np.array(B, float); c3 = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0], [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]], float); t_ = B[:, None, 6] + (B[:, None, 7] - B[:, None, 6]) * c3[None, :, 0]; n_ = B[:, None, 8] + (B[:, None, 9] - B[:, None, 8]) * c3[None, :, 1]; z_ = B[:, None, 10] + (B[:, None, 11] - B[:, None, 10]) * c3[None, :, 2]
    V = np.stack([B[:, None, 0] + t_ * B[:, None, 2] + n_ * B[:, None, 4], B[:, None, 1] + t_ * B[:, None, 3] + n_ * B[:, None, 5], z_], 2).reshape(-1, 3); F = (np.array([[4, 7, 6, 5], [0, 1, 2, 3], [3, 2, 6, 7], [2, 1, 5, 6], [0, 3, 7, 4], [1, 0, 4, 5]])[None] + 8 * np.arange(len(B))[:, None, None]).reshape(-1, 4)
    m2 = bpy.data.meshes.new("UL_fronts"); m2.vertices.add(len(V)); m2.vertices.foreach_set("co", V.astype(np.float32).ravel()); m2.loops.add(F.size); m2.loops.foreach_set("vertex_index", F.astype(np.int32).ravel()); m2.polygons.add(len(F)); m2.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); BC, BR = np.array(BC, np.float32), np.array(BR, np.float32)
    m2.attributes.new("fc", "FLOAT_VECTOR", "FACE").data.foreach_set("vector", np.repeat(np.minimum(BC, 1), 6, 0).ravel()); m2.attributes.new("fr", "FLOAT", "FACE").data.foreach_set("value", np.repeat(np.abs(BR), 6)); m2.attributes.new("fe", "FLOAT", "FACE").data.foreach_set("value", np.repeat((BR < 0).astype(np.float32) * 5, 6)); m2.update(calc_edges=True)
    m = bpy.data.materials.new("UL_frontm"); t = m.node_tree; p = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); A = lambda k: (lambda n: (setattr(n, "attribute_name", k), n)[1])(t.nodes.new("ShaderNodeAttribute")); nz, geo, mp, rp, mx = [t.nodes.new("ShaderNode" + k) for k in ("TexNoise", "NewGeometry", "Mapping", "ValToRGB", "Mix")]; mp.inputs["Scale"].default_value = (1.4, 1.4, .35); t.links.new(geo.outputs["Position"], mp.inputs[0]); t.links.new(mp.outputs[0], nz.inputs["Vector"]); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 7; rp.color_ramp.elements[0].position = .32; rp.color_ramp.elements[0].color = (.42, .38, .33, 1); rp.color_ramp.elements[1].position = .62; t.links.new(nz.outputs[0], rp.inputs[0])      # dirt and rain stains on everything
    mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = .55; ac = A("fc"); t.links.new(ac.outputs["Color"], mx.inputs[6]); t.links.new(rp.outputs[0], mx.inputs[7]); t.links.new(mx.outputs[2], p.inputs["Base Color"]); t.links.new(A("fr").outputs["Fac"], p.inputs["Roughness"]); t.links.new(ac.outputs["Color"], p.inputs["Emission Color"]); t.links.new(A("fe").outputs["Fac"], p.inputs["Emission Strength"]); m2.materials.append(m); sc.collection.objects.link(bpy.data.objects.new("UL_fronts", m2))
    if paint:
        a = me.attributes["bcol"]; k = "vector" if a.data_type == "FLOAT_VECTOR" else "color"; n3 = 3 if k == "vector" else 4; v = get(a.data, k, nf * n3).reshape(nf, n3); bl = np.array(list(bcol)); bc = np.array(list(bcol.values())); hit = np.abs(bid[:, None] - bl[None]).argmin(1); ok = np.abs(bid - bl[hit]) < 1e-3; v[ok, :3] = v[ok, :3] * .25 + bc[hit[ok]] * .75; a.data.foreach_set(k, v.ravel())
    nw = 0
    if words:
        WD = {x["key"]: x for x in _fj.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "shop_words.json")))}; ks = sorted({k[:-3] for k in WD}); MT = {c: bpy.data.materials.new("UL_word" + c[1:]) for c in ("#F4EFE2", "#1B1D1F", "#F2C230")}; [next(n for n in MT[c].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].__setattr__("default_value", (*hexl(c), 1)) for c in MT]
        for f, tc, nn, zc, room, hx in WRD:
            if d[f] > radius * .8: continue
            k = str(fr.choice(ks)); light = sum(hexl(hx)) > 1.1; mt = MT["#1B1D1F" if light else str(fr.choice(["#F4EFE2", "#F4EFE2", "#F2C230"]))]
            for key, hh, dz in ((k + "_kn", .30, .13), (k + "_en", .17, -.17)):
                P = np.array([q for l in WD[key]["loops"] for q in l]); lo, hi = P.min(0), P.max(0); s_ = min(hh / (hi[1] - lo[1]), room / (hi[0] - lo[0])); md = (lo + hi) / 2
                for gid in sorted(set(WD[key]["gi"])):
                    cu = bpy.data.curves.new("UL_w", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = .01; cu.materials.append(mt)
                    for l, g_ in zip(WD[key]["loops"], WD[key]["gi"]):
                        if g_ != gid: continue
                        l = l[:-1] if l[0] == l[-1] else l; sp2 = cu.splines.new("POLY"); sp2.points.add(len(l) - 1); sp2.use_cyclic_u = True
                        for q2, (x_, y_) in zip(sp2.points, l): q2.co = ((x_ - md[0]) * s_, (y_ - md[1]) * s_, 0, 1)
                    o_ = bpy.data.objects.new("UL_w", cu); o_.location = (*(p0[f][:2] + T[f][:2] * tc + N[f][:2] * (nn + .012)), p0[f][2] + zc + dz); o_.rotation_euler = (_fm.pi / 2, 0, _fm.atan2(T[f][1], T[f][0])); sc.collection.objects.link(o_)
            nw += 1
    print("fronts: walls", len(sel), "shops", ns, "boards with words", nw, "parts", len(B), flush=True)
