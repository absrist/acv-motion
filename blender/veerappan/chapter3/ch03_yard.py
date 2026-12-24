"""Pieces for a yard and an office building (Mac, 2026-12-24; made for CH03_S13, the court): real roof tiles as shapes, leafy trees with every leaf on its twig,
short grass, damp earth, long-grain wood, a bicycle, a scooter, an Ambassador. All low cost: made once, then copied. Real sizes in metres.
    import ch03_yard as Y"""
import ch03_common as Q
from ch03_common import *


def boxes(name, items, mat, rnd=0.0):
    """many boxes (centre, size) in one mesh in world place, so a wall's plaster runs on without jumps"""
    V, F = [], []
    for (cx, cy, cz), (a, b, c) in items:
        if min(a, b, c) <= .001: continue
        k = len(V); V += [(cx + sx * a / 2, cy + sy * b / 2, cz + sz * c / 2) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
        F += [tuple(k + i for i in f) for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5))]
    o = K.mesh(name, V, F, mat, smooth=False)
    if rnd: b_ = o.modifiers.new("b", "BEVEL"); b_.width = rnd; b_.segments = 2; b_.limit_method = "ANGLE"
    return o


def wall(name, xa, xb, y, z0, z1, thick, holes, mat):
    """a wall along x with real holes [(x0, x1, za, zb)], cut to the band z0..z1"""
    it, x = [], xa; put = lambda a, b, c, d: it.append((((a + b) / 2, y + thick / 2, (c + d) / 2), (b - a, thick, d - c)))
    for a, b, c, d in sorted(holes):
        c, d = max(c, z0), min(d, z1)
        if d <= c: continue
        put(x, a, z0, z1)
        if c > z0: put(a, b, z0, c)
        if d < z1: put(a, b, d, z1)
        x = b
    put(x, xb, z0, z1); return boxes(name, it, mat)


def grain_wood(name, dark, light, axis="x", rough=(.45, .75), fine=70.0, long_=1.1, coat=0.0, bump=.0012):
    """wood whose grain runs the whole length of the piece along its own `axis`: no planks, no cross seams"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; B = N["Principled BSDF"]; tc = N.new("ShaderNodeTexCoord"); oi = N.new("ShaderNodeObjectInfo"); ad = N.new("ShaderNodeVectorMath"); ad.operation = "ADD"; sc = N.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; sc.inputs[3].default_value = 37.0; cb = N.new("ShaderNodeCombineXYZ"); [L.new(oi.outputs["Random"], cb.inputs[i]) for i in range(3)]; L.new(cb.outputs[0], sc.inputs[0]); L.new(tc.outputs["Object"], ad.inputs[0]); L.new(sc.outputs[0], ad.inputs[1])
    def layer(across, along, det, dist=0.0):
        mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = tuple(along if k == axis else across for k in "xyz"); L.new(ad.outputs[0], mp.inputs[0]); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.0; n.inputs["Detail"].default_value = det; n.inputs["Distortion"].default_value = dist; L.new(mp.outputs[0], n.inputs["Vector"]); return n.outputs["Fac"]
    a, b, c = layer(fine, long_, 6, .3), layer(14, .5, 4, .8), layer(260, 6, 2); s1 = N.new("ShaderNodeMath"); s1.operation = "MULTIPLY_ADD"; s1.inputs[1].default_value = .55; L.new(b, s1.inputs[0]); m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = .45; L.new(a, m2.inputs[0]); L.new(m2.outputs[0], s1.inputs[2]); s2 = N.new("ShaderNodeMath"); s2.operation = "MULTIPLY_ADD"; s2.inputs[1].default_value = .16; L.new(c, s2.inputs[0]); L.new(s1.outputs[0], s2.inputs[2])
    mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs[1].default_value = .40; mr.inputs[2].default_value = .74; L.new(s2.outputs[0], mr.inputs[0]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*lin(dark), 1); mx.inputs[7].default_value = (*lin(light), 1); L.new(mr.outputs[0], mx.inputs[0]); L.new(mx.outputs[2], B.inputs["Base Color"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs[3].default_value, rr.inputs[4].default_value = rough; L.new(s2.outputs[0], rr.inputs[0]); L.new(rr.outputs[0], B.inputs["Roughness"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .35; bp.inputs["Distance"].default_value = bump; bp.inputs["Strength"].default_value = .35 if bump < .01 else .9; L.new(s2.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], B.inputs["Normal"]); B.inputs["Coat Weight"].default_value = coat; return m


def tile_mat(name="ACV_court_tile", dark="#3a3c39", light="#8a8a80"):
    """one tone per tile (from the UVs: 1 unit = 1 tile), old rain and moss over the whole slope"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; B = N["Principled BSDF"]; uv = N.new("ShaderNodeUVMap"); fl = N.new("ShaderNodeVectorMath"); fl.operation = "FLOOR"; wn = N.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "2D"; L.new(uv.outputs[0], fl.inputs[0]); L.new(fl.outputs[0], wn.inputs["Vector"]); g = N.new("ShaderNodeNewGeometry")
    def nz(s, lo, hi, d=6): n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = s; n.inputs["Detail"].default_value = d; L.new(g.outputs["Position"], n.inputs["Vector"]); r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; r.inputs[1].default_value = lo; r.inputs[2].default_value = hi; L.new(n.outputs["Fac"], r.inputs[0]); return r.outputs[0]
    ma = N.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"; ma.inputs[1].default_value = .30; L.new(wn.outputs["Value"], ma.inputs[0]); mb = N.new("ShaderNodeMath"); mb.operation = "MULTIPLY"; mb.inputs[1].default_value = .55; L.new(nz(9, .35, .7), mb.inputs[0]); L.new(mb.outputs[0], ma.inputs[2]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*lin(dark), 1); mx.inputs[7].default_value = (*lin(light), 1); L.new(ma.outputs[0], mx.inputs[0]); src = mx.outputs[2]
    for f, a in ((nz(.55, .46, .66), .55), (nz(2.6, .54, .70), .45)):
        q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; q.blend_type = "MULTIPLY"; q.inputs[7].default_value = (.34, .36, .33, 1); k = N.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = a; L.new(f, k.inputs[0]); L.new(k.outputs[0], q.inputs[0]); L.new(src, q.inputs[6]); src = q.outputs[2]
    L.new(src, B.inputs["Base Color"]); B.inputs["Roughness"].default_value = .72; return m


def slope(name, top0, along, down, W, Lg, mat, under=None, tw=.245, th=.32, seed=1):
    """one roof slope of real Mangalore tiles: 2 soft ribs a tile, each row lying over the one below. top0 = the top left corner, along/down = unit vectors"""
    a, d, p = Vector(along).normalized(), Vector(down).normalized(), Vector(top0); n = a.cross(d); n = -n if n.z < 0 else n; nc, nr_ = max(1, round(W / tw)), max(1, round(Lg / th)); tw, th = W / nc, Lg / nr_; prof = (0, .030, .038, .004, .030, .038, .002); us = [(i + j / 7, prof[j]) for i in range(nc) for j in range(7)] + [(nc, 0)]; rn = np.random.default_rng(seed); m = len(us)
    A, D_, N_, P0 = (np.array(v) for v in (a, d, n, p)); u = np.array([q[0] for q in us]); h = np.array([q[1] for q in us]); ti = np.minimum(u.astype(int), nc - 1); V, UV = [], []
    for r in range(nr_):
        jit = rn.normal(0, .0045, nc)[ti]; sl = rn.normal(0, .006, nc)[ti]
        for e in (0, 1): V.append(P0 + np.outer(u * tw, A) + np.outer((r + e) * th + (sl if e else 0) + e * .012, D_) + np.outer(h + jit + e * .030, N_)); UV.append(np.stack([u, np.full(m, r + (.98 if e else .02))], 1))
    V = np.concatenate(V); UV = np.concatenate(UV); F = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(2 * nr_ - 1) for i in range(m - 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F); me.materials.append(mat); lay = me.uv_layers.new(name="UVMap").data; li = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li); uvl = UV[li].copy(); col_ = np.repeat(np.tile(ti[:-1], 2 * nr_ - 1), 4); uvl[:, 0] = np.clip(uvl[:, 0], col_ + .02, col_ + .98); lay.foreach_set("uv", uvl.astype(np.float32).ravel()); me.update(); o = bpy.data.objects.new(name, me); C.col().objects.link(o)
    if under: q = [p - n * .05, p + a * W - n * .05, p + a * W + d * (Lg - .05) - n * .05, p + d * (Lg - .05) - n * .05]; Q.quad(name + "_under", q, [(0, 0), (W, 0), (W, Lg), (0, Lg)], under, .02)
    return o


def ridge(name, p0, p1, mat, r=.13):
    """round ridge tiles, one over the next"""
    p0, p1 = Vector(p0), Vector(p1); L_ = (p1 - p0).length; n = max(1, round(L_ / .38)); runs = [([tuple(p0.lerp(p1, i / n)), tuple(p0.lerp(p1, min(1, (i + 1.08) / n)))], r * 1.08, r * .94, 9) for i in range(n)]; return Q.tubes(name, runs, mat)


def leaf_mat(name="ACV_leaf_yard", front="#5d6a52", back="#7f8d6e"):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; B = N["Principled BSDF"]; g = N.new("ShaderNodeNewGeometry"); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; a, b = np.array(lin(front)), np.array(lin(back)); mx.inputs[6].default_value = (*(a * .72), 1); mx.inputs[7].default_value = (*(a * 1.35), 1); L.new(g.outputs["Random Per Island"], mx.inputs[0]); L.new(mx.outputs[2], B.inputs["Base Color"]); B.inputs["Roughness"].default_value = .55
    t = N.new("ShaderNodeBsdfTranslucent"); q = N.new("ShaderNodeRGB"); q.outputs[0].default_value = (*b, 1); L.new(q.outputs[0], t.inputs["Color"]); ms_ = N.new("ShaderNodeMixShader"); ms_.inputs[0].default_value = .30; out = next(n for n in N if n.type == "OUTPUT_MATERIAL"); L.new(B.outputs[0], ms_.inputs[1]); L.new(t.outputs[0], ms_.inputs[2]); L.new(ms_.outputs[0], out.inputs["Surface"]); return m


def leaves(name, P_, size, mat, rn, up=.5):
    """one folded leaf (2 faces) at each point"""
    k = len(P_); d = rn.normal(0, 1, (k, 3)); d[:, 2] = d[:, 2] * .5 - .35; d /= np.linalg.norm(d, axis=1)[:, None]; n = rn.normal(0, 1, (k, 3)); n[:, 2] = np.abs(n[:, 2]) + up; s = np.cross(d, n); s /= np.linalg.norm(s, axis=1)[:, None] + 1e-9; n = np.cross(s, d); L_ = size * rn.uniform(.7, 1.25, k)[:, None]; W = L_ * .27
    V = np.stack([P_ - d * L_ * .5, P_ + s * W + n * W * .35, P_ + d * L_ * .5, P_ - s * W + n * W * .35], 1).reshape(-1, 3); i = np.arange(k)[:, None] * 4; F = np.concatenate([i + [0, 1, 2], i + [0, 2, 3]]); me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist()); me.materials.append(mat); o = bpy.data.objects.new(name, me); C.col().objects.link(o); return o


def round_leaves(name, P_, size, mat, rn, up=.6):
    """rounder leaves for a tree near the camera: an oval of 10 points with a soft fold and a bent tip"""
    k = len(P_); d = rn.normal(0, 1, (k, 3)); d[:, 2] = d[:, 2] * .5 - .35; d /= np.linalg.norm(d, axis=1)[:, None]; n = rn.normal(0, 1, (k, 3)); n[:, 2] = np.abs(n[:, 2]) + up; s = np.cross(d, n); s /= np.linalg.norm(s, axis=1)[:, None] + 1e-9; n = np.cross(s, d); L_ = size * rn.uniform(.7, 1.25, k)[:, None]; pr = []
    for a in (0, .2, .45, .7, .9, 1): pr.append((a, .36 * math.sin(math.pi * min(1, a ** .85)) if 0 < a < 1 else 0))
    ring = [(a, w) for a, w in pr] + [(a, -w) for a, w in pr[-2:0:-1]]; bend = rn.uniform(.05, .3, k)[:, None]; V = np.stack([P_ + d * L_ * (a - .5) + s * L_ * w + n * L_ * (abs(w) * .22 - bend * a * a) for a, w in ring], 1).reshape(-1, 3); m = len(ring); i = np.arange(k)[:, None] * m
    F = [tuple(int(v) for v in r) for q in range(4) for r in (i + ([0, 1, m - 1] if q == 0 else [q, q + 1, m - q - 1, m - q]))] + [tuple(int(v) for v in r) for r in i + [4, 5, 6]]; me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F); me.materials.append(mat); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); o = bpy.data.objects.new(name, me); C.col().objects.link(o); return o


def dusty(m, dust="#77776c", low=.55, top=.12, z=1.0):
    """road dust on a finished material: thick near the ground, thin above, patchy"""
    N, L = m.node_tree.nodes, m.node_tree.links; B = N["Principled BSDF"]; g = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Position"], sp.inputs[0]); r = N.new("ShaderNodeMapRange"); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = 0, z, low, top; L.new(sp.outputs[2], r.inputs[0]); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3.5; n.inputs["Detail"].default_value = 6; L.new(g.outputs["Position"], n.inputs["Vector"])
    x = N.new("ShaderNodeMath"); x.operation = "MULTIPLY"; L.new(r.outputs[0], x.inputs[0]); y = N.new("ShaderNodeMath"); y.operation = "MULTIPLY"; y.inputs[1].default_value = 2.0; L.new(n.outputs[0], y.inputs[0]); L.new(y.outputs[0], x.inputs[1]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = B.inputs["Base Color"].default_value[:]; mx.inputs[7].default_value = (*lin(dust), 1); L.new(x.outputs[0], mx.inputs[0]); L.new(mx.outputs[2], B.inputs["Base Color"]); return m


def tree(name, bark, leaf, seed, trunk=3.0, limb=2.3, spread=.75, levels=4, clump=95, size=.17, sub=.42, near=False):
    """a whole tree in metres, foot at 0,0,0: every clump of leaves sits round the end of a twig, so nothing floats"""
    rn, nr = random.Random(seed), np.random.default_rng(seed); runs, tips, balls = [], [], []; sm = lambda P_, k: [tuple(map(float, x)) for x in Q.spline([tuple(x) for x in P_], k)]
    def grow(p, d, l, r, dep, pre=None, r0=None):
        pts, q, v = [p], p.copy(), d.copy()
        for _ in range(4): v = (v + Vector((rn.gauss(0, .10), rn.gauss(0, .10), rn.gauss(.03, .05)))).normalized(); q = q + v * l / 4; pts.append(q.copy())
        runs.append((sm((pre or []) + pts[1 if pre else 0:], 26 if pre else 14) if dep < 3 else [tuple(x) for x in pts], r0 or r, r * .66, 20 if dep < 2 else 12 if dep < 3 else 5))
        if dep < 3: balls.append((q.copy(), r * .67))
        if dep >= levels - 1: tips.append(pts[2])
        if dep >= levels: tips.append(q); return
        k = 3 if dep < 2 else rn.choice((2, 3)); a0 = rn.uniform(0, 6.283)
        for i in range(k): a = a0 + 6.283 * i / k + rn.gauss(0, .3); w = spread * rn.uniform(.7, 1.2); s = Vector((math.cos(a), math.sin(a), 0)); s = (v + s * w + Vector((0, 0, rn.uniform(-.12, .16)))).normalized(); grow(q, s, l * rn.uniform(.70, .88), r * .62, dep + 1)
    th = [Vector((0, 0, -.3))]; lean = Vector((rn.gauss(0, .05), rn.gauss(0, .05), 1)).normalized()
    for i in range(1, 7): th.append(Vector((0, 0, -.3)) + lean * (trunk + .3) * i / 6 + Vector((rn.gauss(0, .03), rn.gauss(0, .03), 0)))
    R0 = .085 * trunk + .06; pass
    n0 = rn.choice((3, 4)); a0 = rn.uniform(0, 6.283); a = a0; grow(th[-1], (lean + Vector((math.cos(a), math.sin(a), 0)) * .38 * spread).normalized(), limb, R0 * .90, 1, pre=th, r0=R0 * 1.28)      # the trunk runs on into its first limb: no flat stump
    for i in range(1, n0): a = a0 + 6.283 * i / n0 + rn.gauss(0, .2); grow(th[-1] - lean * (.12 * i + .22), Vector((math.cos(a) * spread, math.sin(a) * spread, rn.uniform(.65, 1.0))).normalized(), limb, R0 * .58, 1)
    bs = [ell(name + "_fork", tuple(p), (2 * q, 2 * q, 2 * q), bark, 20, 12) for p, q in balls]; t = Q.tubes(name + "_wood", runs, bark); T = np.array([tuple(p) for p in tips]); c = np.repeat(T, clump, 0); off = nr.normal(0, 1, c.shape); off /= np.linalg.norm(off, axis=1)[:, None]; off *= (nr.random(len(c)) ** .45)[:, None] * np.repeat(nr.uniform(.65, 1.25, len(T)), clump)[:, None] * sub * np.array([1.25, 1.25, .8]); lv = (round_leaves if near else leaves)(name + "_leaves", c + off, size, leaf, nr)
    dst = t.data; bpy.context.view_layer.update()
    for o in bpy.context.selected_objects: o.select_set(False)
    [b.select_set(True) for b in bs]; lv.select_set(True); t.select_set(True); bpy.context.view_layer.objects.active = t; bpy.ops.object.join(); t.name = name; return t


def protos(cname, objs):
    """hide the originals in a collection of their own, ready for Q.put"""
    coll = bpy.data.collections.new(cname); C.col().children.link(coll)
    for o in objs: [c.objects.unlink(o) for c in list(o.users_collection)]; coll.objects.link(o)
    bpy.context.view_layer.layer_collection.children[cname].exclude = True; return coll


def grass_protos(mat, kinds=6, seed=3, h=(.07, .20), blades=34, r=.13):
    out = []
    for k in range(kinds):
        n = np.random.default_rng(seed + k); a, d = n.uniform(0, 6.283, blades), r * n.random(blades) ** .7; x, y = d * np.cos(a), d * np.sin(a); H_ = n.uniform(*h, blades); b = n.uniform(0, 6.283, blades); lean = H_ * n.uniform(.15, .75, blades); w = n.uniform(.0035, .0065, blades); V, F = [], []
        for i in range(blades):
            dx, dy = math.cos(b[i]), math.sin(b[i]); sx, sy = -dy * w[i], dx * w[i]; j = len(V); V += [(x[i] - sx, y[i] - sy, -.01), (x[i] + sx, y[i] + sy, -.01), (x[i] + dx * lean[i] * .35 + sx * .8, y[i] + dy * lean[i] * .35 + sy * .8, H_[i] * .6), (x[i] + dx * lean[i] * .35 - sx * .8, y[i] + dy * lean[i] * .35 - sy * .8, H_[i] * .6), (x[i] + dx * lean[i], y[i] + dy * lean[i], H_[i])]; F += [(j, j + 1, j + 2, j + 3), (j + 3, j + 2, j + 4)]
        o = K.mesh(f"{mat.name}_tuft_{k}", V, F, mat, smooth=False); out.append(o)
    return protos(mat.name + "_tufts", out)


def grass(name, coll, FLD, area, n, keep, seed=1, scale=(.7, 1.5), size=5.0, lo=-.25, hi=.35):
    """short grass that grows in patches: thick where a slow noise is high, bare earth between"""
    r = np.random.default_rng(seed); x, y = r.uniform(area[0], area[2], n), r.uniform(area[1], area[3], n); d = np.clip((Q.fbm(x, y, size, 4, seed + 40) - lo) / (hi - lo), 0, 1); ok = (r.random(n) < d) & keep(x, y); x, y, d = x[ok], y[ok], d[ok]; z = C.ground_z(FLD, x.astype(np.float32), y.astype(np.float32))
    return Q.put(name, coll, np.stack([x, y, z, r.integers(0, len(coll.objects), len(x)), r.uniform(*scale, len(x)) * (.65 + .5 * d)], 1), seed)


def ell(name, c, s, mat, seg=28, ring=16):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.5, segments=seg, ring_count=ring, location=c); o = bpy.context.object; o.name = name; o.scale = s; o.data.materials.append(mat); [setattr(p, "use_smooth", True) for p in o.data.polygons]; return o


def loft(name, st, mats, p=4.0, n=48, m=70, pick=None):
    """a smooth body through stations (x, half width, bottom z, top z); pick(x, y, z) -> material index per face"""
    S = np.array(Q.spline(st, m)); t = np.linspace(0, 2 * math.pi, n, endpoint=False); c, s = np.cos(t), np.sin(t); cy, cz = np.sign(c) * np.abs(c) ** (2 / p), np.sign(s) * np.abs(s) ** (2 / p); V = [(x, hw * a, (zb + zt) / 2 + (zt - zb) / 2 * b) for x, hw, zb, zt in S for a, b in zip(cy, cz)]
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)] + [tuple(range(n)), tuple((m - 1) * n + j for j in range(n))]; o = K.mesh(name, V, F, mats)
    if pick:
        for f in o.data.polygons: f.material_index = pick(*f.center)
    return o


def wheel(name, x, y, r, w, tyre, hub, hubr=.55):
    return [K_rot(C.cyl(name + "_tyre", (x, y - w / 2, r), (x, y + w / 2, r), r, tyre, 40)), K_rot(C.cyl(name + "_hub", (x, y - w / 2 - .012, r), (x, y + w / 2 + .012, r), r * hubr, hub, 32))]


def K_rot(o): return o


def bicycle(M_):
    """a black roadster, rear wheel's hub over 0,0; forward = +x; 1.12 m between the wheels"""
    fr, ty, st = M_; R = .335; ring = lambda x, r, n=40: [(x + r * math.cos(a), 0, R + r * math.sin(a)) for a in np.linspace(0, 6.283, n)]; A, B, BB, S, HT, HB = (0, 0, R), (1.12, 0, R), (.47, 0, .29), (.31, 0, .80), (.90, 0, .88), (.945, 0, .70); t = lambda *p, r=.014: (list(p), r, r, 8); off = lambda p, y: (p[0], y, p[2])
    runs = [t(S, BB), t(S, HT, r=.013), t(BB, HB, r=.016), t(HT, HB, r=.018), t((.285, 0, .90), S, r=.012), t(HT, (.885, 0, .99), r=.012)]
    for s in (-1, 1): runs += [t(off(BB, s * .03), off(A, s * .055), r=.009), t(off(S, s * .02), off(A, s * .055), r=.008), t(off(HB, s * .035), (1.03, s * .05, .54), off(B, s * .05), r=.010), t((.885, 0, .99), (.90, s * .13, 1.02), (.86, s * .27, 1.01), (.70, s * .29, .98), r=.011), t((-.02, s * .06, .72), (-.36, s * .06, .72), r=.006), t((-.30, s * .06, .72), off(A, s * .06), r=.006), t(off(A, s * .07), (-.06, s * .09, .02), r=.008)]
    runs += [t((-.36, -.06, .72), (-.36, .06, .72), r=.006), t((-.18, -.06, .72), (-.18, .06, .72), r=.006), t((.47, -.10, .29), (.47, -.10, .13), r=.009), t((.47, .10, .29), (.47, .10, .45), r=.009), t((.47, -.10, .29), (.47, .10, .29), r=.012)]
    o = [Q.tubes("ACV_bike_frame", runs, fr), Q.tubes("ACV_bike_tyre", [(ring(x, R - .018), .018, .018, 8) for x in (0, 1.12)], ty)]; sp = [([(x, .02 * (-1) ** i, R), (x + (R - .035) * math.cos(a), 0, R + (R - .035) * math.sin(a))], .0022, .0022, 3) for x in (0, 1.12) for i, a in enumerate(np.linspace(0, 6.283, 29)[:-1])]; o.append(Q.tubes("ACV_bike_spokes", sp + [(ring(x, R - .038), .008, .008, 6) for x in (0, 1.12)], st))
    gd = [([(x + (R + .025) * math.cos(a), 0, R + (R + .025) * math.sin(a)) for a in np.linspace(a0, a1, 16)], .021, .021, 6) for x, a0, a1 in ((0, .5, 3.3), (1.12, .35, 2.5))]; o.append(Q.tubes("ACV_bike_guard", gd, fr)); o += [C.box("ACV_bike_chaincase", (.235, -.045, .305), (.56, .02, .12), fr, .02), ell("ACV_bike_saddle", (.25, 0, .935), (.27, .19, .075), ty, 20, 10), ell("ACV_bike_lamp", (1.0, 0, .87), (.09, .08, .08), st, 14, 8)]; return o


def scooter(M_):
    """a 1990s geared scooter, rear axle over 0,0, forward = +x"""
    pt, dk, st = M_; o = []
    for s in (-1, 1): o.append(ell("ACV_scoot_cowl", (.10, s * .175, .47), (.84, .26, .44), pt))
    o += [loft("ACV_scoot_body", [(-.42, .06, .40, .52), (-.36, .14, .32, .66), (-.15, .17, .28, .73), (.25, .17, .26, .74), (.44, .15, .24, .66), (.52, .10, .22, .40)], pt, 3.2, 32, 40), loft("ACV_scoot_seat", [(-.36, .07, .74, .80), (-.30, .14, .725, .835), (.02, .15, .73, .845), (.25, .145, .72, .825), (.40, .10, .71, .80), (.44, .05, .73, .77)], dk, 3.5, 28, 36), C.box("ACV_scoot_floor", (.72, 0, .235), (.50, .44, .05), pt, .02)]
    V, F, n = [], [], 14                                                           # the leg shield: a bent sheet
    for i in range(n + 1):
        t = i / n; z = .23 + .66 * t; hw = .25 * (1 - .28 * t ** 2); xx = .94 + .05 * math.sin(math.pi * t * .5) - .02 * t
        for j in range(n + 1): u = 2 * j / n - 1; V.append((xx + .05 * (1 - abs(u) ** 2.2), hw * u, z))
    F = [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(n) for j in range(n)]; q = K.mesh("ACV_scoot_shield", V, F, pt); q.modifiers.new("t", "SOLIDIFY").thickness = .012; o.append(q)
    o += [ell("ACV_scoot_guard", (1.21, 0, .31), (.52, .17, .30), pt), ell("ACV_scoot_head", (1.00, 0, .985), (.27, .23, .20), pt), ell("ACV_scoot_headlamp", (1.11, 0, .985), (.06, .15, .15), st), Q.tubes("ACV_scoot_bars", [([(.95, s * .08, 1.0), (.93, s * .22, 1.03), (.88, s * .35, 1.03)], .014, .017, 10) for s in (-1, 1)] + [([(1.0, 0, .95), (1.16, 0, .45), (1.22, 0, .22)], .03, .025, 10)], dk), ell("ACV_scoot_tail", (-.40, 0, .60), (.05, .10, .07), st)]
    for x in (0, 1.22): o += wheel("ACV_scoot_wheel", x, 0, .215, .09, dk, st, .5)
    y = .0; o += [C.cyl("ACV_scoot_spare", (-.47, 0, .30), (-.40, 0, .30), .001, dk)]; return o


def ambassador(M_):
    """the old Indian saloon, 4.3 m; middle over 0,0, forward = +x. No number, no lamp on the roof, no flag"""
    pt, gl, dk, st = M_; o = []
    o.append(loft("ACV_car_body", [(-2.16, .34, .50, .62), (-2.09, .62, .42, .77), (-1.88, .76, .30, .93), (-1.45, .81, .25, 1.0), (-.9, .83, .23, 1.01), (0, .83, .23, 1.01), (.75, .83, .23, 1.0), (1.2, .81, .24, .97), (1.65, .78, .27, .91), (1.95, .73, .32, .84), (2.08, .64, .40, .77), (2.13, .40, .48, .70)], pt, 4.2))
    pick = lambda x, y, z: 1 if 1.075 < z < 1.43 and not (-.90 < x < -.80 and abs(y) > .4) and not (-.10 < x < -.02 and abs(y) > .4) and not (.58 < x and abs(y) > .53) and not (x <= -.90 and abs(y) > .50) else 0
    o.append(loft("ACV_car_cabin", [(-1.42, .48, .85, .98), (-1.28, .57, .85, 1.16), (-1.05, .63, .85, 1.40), (-.75, .67, .85, 1.535), (-.3, .69, .85, 1.59), (.1, .69, .85, 1.59), (.42, .68, .85, 1.53), (.68, .66, .85, 1.33), (.92, .62, .85, 1.08), (1.02, .55, .85, .97)], [pt, gl], 4.6, 72, 110, pick)); o.append(loft("ACV_car_bonnet", [(.75, .42, .70, 1.03), (1.1, .44, .70, 1.065), (1.6, .42, .66, 1.05), (1.9, .38, .68, .985), (2.05, .31, .72, .90), (2.10, .17, .74, .82)], pt, 2.6))
    for s in (-1, 1):
        o += [ell("ACV_car_fender", (1.45, s * .61, .80), (1.35, .40, .40), pt), ell("ACV_car_rear", (-1.40, s * .66, .72), (1.25, .34, .50), pt), ell("ACV_car_lamp", (2.075, s * .585, .795), (.10, .20, .20), st), K.tube("ACV_car_lampring", [(2.085, s * .585 + .102 * math.cos(a), .795 + .102 * math.sin(a)) for a in np.linspace(0, 6.283, 30)[:-1]], .010, st, 2, True), ell("ACV_car_sidelamp", (2.10, s * .60, .625), (.05, .09, .06), st, 14, 8), K.tube("ACV_car_strip", [(1.9, s * .772, .70), (1.2, s * .826, .73), (0, s * .845, .74), (-1.2, s * .845, .73), (-1.9, s * .77, .70)], .008, st), C.box("ACV_car_handle", (.02, s * .845, .86), (.13, .018, .018), st, .006), C.box("ACV_car_sill", (0, s * .78, .315), (1.8, .10, .05), dk, .01)]
        for x in (-1.23, 1.23): o += [C.cyl("ACV_car_arch", (x, s * .60, .31), (x, s * .836, .31), .345, dk, 40), C.cyl("ACV_car_tyre", (x, s * .62, .295), (x, s * .826, .295), .298, dk, 40), ell("ACV_car_hub", (x, s * .828, .295), (.27, .04, .27), st)]
    for x, b in ((2.23, 1), (-2.25, -1)): o.append(K.tube("ACV_car_bumper", [(x - b * .30, -.80, .47), (x - b * .05, -.66, .47), (x, 0, .47), (x - b * .05, .66, .47), (x - b * .30, .80, .47)], .045, st, 4, kind="NURBS"))
    o.append(C.box("ACV_car_grille", (2.135, 0, .635), (.05, .84, .20), dk, .03)); o += [C.box("ACV_car_grillebar", (2.163, 0, .565 + .036 * i), (.014, .82, .013), st, .003) for i in range(5)]; return o


def place(objs, loc, rz=0.0, lean=0.0, name="ACV_prop"):
    """a copy of a made thing (shared meshes); the originals can be hidden with protos()"""
    e = bpy.data.objects.new(name, None); C.col().objects.link(e); e.location = loc; e.rotation_mode = "XYZ"; e.rotation_euler = (lean, 0, rz)
    for o in objs: q = o.copy(); q.parent = e; C.col().objects.link(q)
    return e
