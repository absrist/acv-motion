"""soudha_kit.py: puts the real Vidhana Soudha into a scene of the shared Bengaluru kit (shot 6.6; Mac, 2 Jan 2027).

  blender -b <shot>_shot.blend --python soudha_kit.py -- <out.blend>        (after build_lpcity.py, before city_fill.py; build with BLR_ZE=1)

The map data only has plain blocks here, so this one building is its own model; roads, traffic, houses, trees and lamps all come from the kit.
Real: where it stands and which way it faces (map data, checked on Google Maps), about 204 x 107 m, 18 arches on 3 floors in each front wing (photo, Wikimedia Commons), 12 porch columns
of about 12 m, the dome about 18 m wide, 2 turrets, 4 corner towers, lawns, hedges, 2 round fountains. Ours: the carving is simplified and small sizes are estimated from photos.
Local measures: u = along the front (north-east is plus), n = out of the front towards Dr Ambedkar Road, z = up from the forecourt.
Also: takes the map's blocks, service roads and trees off the site, and lays grass over the parks, so that city_fill.py builds no houses in Cubbon Park.
Saves in the scene: vs_bays (the 108 corridor windows of the 2 front wings), vs_c, vs_z0. The light comes later: soudha_light.py (RF_BLOCK)."""
import bpy, bmesh, sys, math, time, os
import numpy as np
T0 = time.time(); OUT = sys.argv[sys.argv.index("--") + 1]; sc = bpy.context.scene
def log(*a): print(f"[{time.time()-T0:5.1f}s]", *a, flush=True)
def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [1.0]
def mesh(name, V, F, mats=(), mi=None, fa=None, uv=None, smooth=False):
    """F: (n, 3|4) array or list of such arrays"""
    Fs = F if isinstance(F, list) else [F]; Fs = [np.asarray(f, np.int32) for f in Fs if len(f)]
    sizes = np.concatenate([np.full(len(f), f.shape[1]) for f in Fs]).astype(np.int32); loops = np.concatenate([f.ravel() for f in Fs]).astype(np.int32)
    me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", np.asarray(V, np.float32).ravel()); me.loops.add(len(loops)); me.loops.foreach_set("vertex_index", loops)
    me.polygons.add(len(sizes)); me.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(sizes)[:-1]]).astype(np.int32))
    for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
    me.update(calc_edges=True)
    for k, v in (fa or {}).items():
        v = np.asarray(v, np.float32)
        if v.ndim == 2: a = me.attributes.new(k, "FLOAT_COLOR", "FACE"); a.data.foreach_set("color", np.c_[v[:, :3], np.ones(len(v))].astype(np.float32).ravel())
        else: a = me.attributes.new(k, "FLOAT", "FACE"); a.data.foreach_set("value", v)
    if uv is not None: u = me.uv_layers.new(name="UV"); u.data.foreach_set("uv", np.asarray(uv, np.float32).ravel())
    if smooth: me.polygons.foreach_set("use_smooth", np.ones(len(sizes), bool))
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); return ob

class NT:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.t = s.m.node_tree; s.t.nodes.clear(); s.out = s.n("OutputMaterial"); s.p = s.n("BsdfPrincipled"); s.l(s.p.outputs[0], s.out.inputs[0])
    def n(s, kind, **kw):
        x = s.t.nodes.new("ShaderNode" + kind)
        for k, v in kw.items():
            if k in x.inputs: x.inputs[k].default_value = v
            else: setattr(x, k, v)
        return x
    def l(s, a, b): s.t.links.new(a, b)
    def set(s, sock, v):
        if hasattr(v, "node"): s.l(v, sock)
        else: sock.default_value = v
    def math(s, op, a, b=0.0, c=None, clamp=False):
        x = s.n("Math", operation=op, use_clamp=clamp); s.set(x.inputs[0], a); s.set(x.inputs[1], b)
        if c is not None: s.set(x.inputs[2], c)
        return x.outputs[0]
    def mix(s, f, a, b, blend="MIX"):
        x = s.n("Mix", data_type="RGBA", blend_type=blend); s.set(x.inputs[0], f); s.set(x.inputs[6], a); s.set(x.inputs[7], b); return x.outputs[2]
    def attr(s, name, col=False): x = s.n("Attribute", attribute_name=name); return x.outputs["Color" if col else "Fac"]
    def noise(s, scale, detail=5.0, rough=.55, vec=None):
        x = s.n("TexNoise", Scale=scale, Detail=detail, Roughness=rough); s.l(vec or s.n("NewGeometry").outputs["Position"], x.inputs["Vector"]); return x.outputs[0]
    def rng(s, v, a, b, c=0.0, d=1.0): x = s.n("MapRange"); s.l(v, x.inputs[0]); [setattr(x.inputs[i + 1], "default_value", q) for i, q in enumerate((a, b, c, d))]; return x.outputs[0]
    def ramp(s, f, stops):
        r = s.n("ValToRGB"); e = r.color_ramp.elements; e[0].position, e[0].color = stops[0][0], lin(stops[0][1]); e[1].position, e[1].color = stops[-1][0], lin(stops[-1][1])
        for q, c in stops[1:-1]: k = e.new(q); k.color = lin(c)
        s.l(f, r.inputs[0]); return r.outputs[0]
    def bump(s, h, strength, dist_=1.0): b = s.n("Bump", Strength=strength, Distance=dist_); s.l(h, b.inputs["Height"]); s.l(b.outputs[0], s.p.inputs["Normal"])


VC, VU, VN = np.array([1.88, 7.95]) - .8 * np.array([.6919, .7220]), np.array([.6919, .7220]), np.array([.7220, -.6919])      # in the view "ch06_runs"
def co(o): a = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", a); return a.reshape(-1, 3)
def put(o, a): o.data.vertices.foreach_set("co", np.asarray(a, np.float32).ravel()); o.data.update()
def un(xy): r = np.asarray(xy, float)[:, :2] - VC; return r @ VU, r @ VN
jr = bpy.data.objects["ACV_junction_roads"]; a = co(jr); u, n = un(a); m = (np.abs(u) < 60) & (n > 132) & (n < 166); ZR = float(np.percentile(a[m, 2], 30)); Z0 = ZR + .35; log("road level", round(ZR, 2), "road edge nearest the fence, n =", round(float(n[(np.abs(u) < 60) & (n > 100)].min()), 1))
def cut(name, test):                                                # takes away the faces whose middle passes the test
    o = bpy.data.objects.get(name)
    if not o: return
    bm = bmesh.new(); bm.from_mesh(o.data); f = [q for q in bm.faces if test(*(np.array(q.calc_center_median()[:2]) - VC))]; bmesh.ops.delete(bm, geom=f, context="FACES"); bm.to_mesh(o.data); bm.free(); log("taken off the site:", name, len(f), "faces")
inn = lambda x, y, e=0.: abs(x * VU[0] + y * VU[1]) < 124 + e and -66 < x * VN[0] + y * VN[1] < 131
site_ = lambda x, y: abs(x * VU[0] + y * VU[1]) < 126 and -68 < x * VN[0] + y * VN[1] < 180
# the map's blocks: found by their own footprint (a whole building goes, never a part of it)
bo = bpy.data.objects["ACV_buildings"]; a = co(bo); u, n = un(a); bad = (np.abs(u) < 126) & (n > -68) & (n < 180); me = bo.data; lt = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lt); ls = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_start", ls); hit = np.maximum.reduceat(bad[lt].astype(int), ls) > 0
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(hit)[0]], context="FACES"); bm.to_mesh(me); bm.free(); log("map blocks off the site, faces:", int(hit.sum()))
for r_ in ("ACV_road_minor", "ACV_road_tertiary", "ACV_road_secondary", "ACV_road_primary", "ACV_road_major"): cut(r_, inn)
QV, QF, QM = [], [], []                                             # everything is quads: corner points, faces, material number
def W3(P): P = np.asarray(P, float).reshape(-1, 3); return np.c_[VC + P[:, :1] * VU + P[:, 1:2] * VN, Z0 + P[:, 2]]
def quads(P, F, m): k = sum(len(v) for v in QV); QV.append(W3(P)); F = np.asarray(F, int).reshape(-1, 4); QF.append(F[:, ::-1] + k); QM.append(np.full(len(F), m, int))
CUB = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0], [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]], float); CUF = np.array([[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7], [3, 2, 1, 0]])
def box(u0, u1, n0, n1, z0, z1, m=0): quads(CUB * [u1 - u0, n1 - n0, z1 - z0] + [u0, n0, z0], CUF, m)
def bxs(B, m=0):                                                    # many boxes: rows u0, u1, n0, n1, z0, z1
    B = np.asarray(B, float); P = CUB[None] * (B[:, None, 1::2] - B[:, None, 0::2]) + B[:, None, 0::2]; quads(P.reshape(-1, 3), (CUF[None] + 8 * np.arange(len(B))[:, None, None]).reshape(-1, 4), m)
def lathe(cu, cn, prof, seg=24, m=0, rot=0., sq=(1, 1)):            # a turned form: rows radius, height
    prof = np.asarray(prof, float); a_ = np.arange(seg) * 2 * np.pi / seg + rot; P = np.concatenate([np.c_[cu + r_ * sq[0] * np.cos(a_), cn + r_ * sq[1] * np.sin(a_), np.full(seg, z_)] for r_, z_ in prof]); i = np.arange(seg); j = (i + 1) % seg
    quads(P, np.concatenate([np.c_[i + k * seg, j + k * seg, j + (k + 1) * seg, i + (k + 1) * seg] for k in range(len(prof) - 1)]), m)
LOTUS = [(.10, 0), (.30, .12), (.15, .32), (.34, .62), (.38, .82), (.22, 1.05), (.07, 1.3), (.01, 1.55)]
def lotus(cu, cn, z, s=1., m=0, seg=8): lathe(cu, cn, [(a_ * s, z + b_ * s) for a_, b_ in LOTUS], seg, m)
# ---- one bay of the arcade, then many copies. In a bay: s = along the wall, d = into the wall, z = up from the floor ----
BW, FH, ZF = 3.155, 5.1, (1.3, 6.4, 11.5)
def bay(kind):
    P, F, MM = [], [], []; hw, w = BW / 2, 1.14
    def q(pts_, m=0): k = len(P); P.extend(pts_); F.append([k, k + 1, k + 2, k + 3]); MM.append(m)
    def bx(s0, s1, d0, d1, z0, z1, m=0):
        v = CUB * [s1 - s0, d1 - d0, z1 - z0] + [s0, d0, z0]; [q([tuple(v[i]) for i in f_], m) for f_ in CUF]
    xs_ = np.linspace(-w, w, 13); t_ = np.abs(xs_) / w
    top = 3.05 + 1.2 * np.sqrt(np.clip(1 - t_ ** 2, 0, 1)) ** .9 + .10 * np.cos(xs_ / w * np.pi * 2.5) * (t_ < .97) if kind else np.where(t_ > .8, 3.75 - (t_ - .8) * 2.2, 3.95)     # middle floor: cusped arch; others: flat with brackets
    q([(-hw, 0, 0), (-w, 0, 0), (-w, 0, FH), (-hw, 0, FH)]); q([(w, 0, 0), (hw, 0, 0), (hw, 0, FH), (w, 0, FH)])
    for a_, b_, ta, tb in zip(xs_[:-1], xs_[1:], top[:-1], top[1:]): q([(a_, 0, ta), (b_, 0, tb), (b_, 0, FH), (a_, 0, FH)]); q([(a_, 0, ta), (a_, .55, ta), (b_, .55, tb), (b_, 0, tb)])
    for s_ in (-w, w): q([(s_, 0, 0), (s_, .55, 0), (s_, .55, top[0]), (s_, 0, top[0])])
    bx(-w, w, .16, .30, .86, 1.0); bx(-w, w, .16, .30, .0, .12); [bx(x_ - .05, x_ + .05, .18, .28, .12, .86) for x_ in np.linspace(-w + .1, w - .1, 13)]      # railing of stone bars
    bx(-hw, hw, .55, 3.3, -.02, .02, 1); bx(-hw, hw, .55, 3.3, FH - .34, FH - .30, 1); q([(-hw, 3.3, 0), (hw, 3.3, 0), (hw, 3.3, FH), (-hw, 3.3, FH)], 1); [q([(s_, .55, 0), (s_, 3.3, 0), (s_, 3.3, FH), (s_, .55, FH)], 1) for s_ in (-hw + .03, hw - .03)]      # corridor behind, a thin wall between two bays
    bx(-.95, .15, 3.2, 3.32, 0, 2.5, 2); bx(.45, 1.2, 3.2, 3.32, 1.0, 2.5, 2)                                                              # its door and window
    a8_ = np.arange(7) * np.pi / 6; c_ = [(-hw + .25 * np.cos(x_), -.25 * np.sin(x_)) for x_ in a8_]; [q([(c_[i][0], c_[i][1], .3), (c_[i + 1][0], c_[i + 1][1], .3), (c_[i + 1][0], c_[i + 1][1], 3.9), (c_[i][0], c_[i][1], 3.9)]) for i in range(6)]; bx(-hw - .36, -hw + .36, -.34, 0, 0, .3); bx(-hw - .34, -hw + .34, -.34, 0, 3.9, 4.15); bx(-hw - .48, -hw + .48, -.46, 0, 4.15, 4.4)
    bx(-hw, hw, -.30, 0, FH - .42, FH - .12); [bx(x_ - .1, x_ + .1, -.24, 0, FH - .62, FH - .42) for x_ in (-.8, 0, .8)]                       # band between the floors, on small brackets
    return np.array(P, float), np.array(F), np.array(MM)
BAYS = [bay(0), bay(1), bay(0)]
def arcade(u0, n0, du, dn, nc, flip=False):                         # nc bays from (u0, n0) in direction (du, dn); the outside lies to the right of that direction (flip: to the left)
    t = np.array([du, dn], float); o_ = np.array([dn, -du], float) * (-1 if flip else 1)
    for fl, (P, F, MM) in enumerate(BAYS):
        for c_ in range(nc):
            s0 = (c_ + .5) * BW; L2_ = np.array([u0, n0]) + np.outer(P[:, 0] + s0, t) - np.outer(P[:, 1], o_)
            for m in (0, 1, 2): quads(np.c_[L2_, P[:, 2] + ZF[fl]][F[MM == m].ravel()], np.arange((MM == m).sum() * 4).reshape(-1, 4), m)
    Lw = nc * BW; a_, b_ = np.array([u0, n0]), np.array([u0, n0]) + t * Lw; top = ZF[2] + FH
    def slab(d0, d1, z0, z1, m=0): c4 = [a_ + o_ * d0, b_ + o_ * d0, b_ + o_ * d1, a_ + o_ * d1]; quads([(*c, z0) for c in c4] + [(*c, z1) for c in c4], CUF, m)
    slab(-.3, .45, 0, ZF[0], 3); slab(-.5, .6, ZF[0] - .25, ZF[0] + .05); slab(-3, 1.15, top, top + .16); slab(-3, .75, top + .16, top + .34); slab(-.35, .05, top + .34, top + 1.05)
    for i in range(nc + 1): p_ = a_ + t * i * BW - o_ * .15; lotus(*p_, top + 1.05, 1.05)
    for i in range(nc):
        for f_ in (.25, .5, .75): p_ = a_ + t * (i + f_) * BW - o_ * .15; lathe(*p_, [(.30, top + 1.05), (.34, top + 1.25), (.2, top + 1.5), (.02, top + 1.72)], 6, 0)
WING, FR = 18.7, 47.4; WEND = WING + 18 * BW                          # the 2 front wings: 18 bays each
arcade(WEND, FR, -1, 0, 18); arcade(-WING, FR, -1, 0, 18)
arcade(101.5, -34, 0, 1, 20, True) if False else None
for sgn in (1, -1):                                                 # the 2 short sides, 20 bays each, between the corner towers
    arcade(sgn * 101.0, FR - 15 if sgn > 0 else FR - 15 - 20 * BW, 0, -1 if sgn > 0 else 1, 20)
# ---- roofs of the ring and of the middle; terracotta terraces, 2 open courtyards ----
T3 = ZF[2] + FH + .1
for r_ in ((-101, 101, FR - 15, FR - .3), (-101, 101, -57, -42), (-101, -86, -57, FR), (86, 101, -57, FR), (-19, 19, -57, FR)): box(r_[0], r_[1], r_[2], r_[3], T3 - .5, T3 + .25, 4)
for r_ in ((-86, -19, FR - 15.2, FR - 14.9), (19, 86, FR - 15.2, FR - 14.9), (-86, 86, -42, -41.7), (-19, -18.7, -42, FR - 15), (18.7, 19, -42, FR - 15), (-86, -85.7, -42, FR - 15), (85.7, 86, -42, FR - 15), (-101, 101, -57.2, -57)): box(*r_, 0, T3, 0)
# ---- corner towers and turrets ----
def tower(u, n, s=1., zb=21., m=0, body=True, face=True, seg=8):       # s = size of the dome part, zb = where the first eave sits
    r8 = np.pi / 8
    if body:
        box(u - 6.3 * s, u + 6.3 * s, n - 6.3 * s, n + 6.3 * s, 0, zb - 1.2, m); box(u - 6.6 * s, u + 6.6 * s, n - 6.6 * s, n + 6.6 * s, 0, 1.3, 3)
        for z_ in (6.1, 11.2, zb - 1.9): box(u - 6.5 * s, u + 6.5 * s, n - 6.5 * s, n + 6.5 * s, z_, z_ + .3, m)
        for du_, dn_ in ((0, 1), (1, 0), (-1, 0)):                       # a tall grille window, its balcony and hood, and a round medallion above, on 3 sides
            f = 6.3 * s; t_ = np.array([dn_, -du_]) if dn_ else np.array([0, 1]); o_ = np.array([du_, dn_]); c_ = np.array([u, n]) + o_ * f
            def pl(s0, s1, d0, d1, z0, z1, mm): a_ = np.array([c_ + t_ * s0 + o_ * d0, c_ + t_ * s1 + o_ * d0, c_ + t_ * s1 + o_ * d1, c_ + t_ * s0 + o_ * d1]); quads([(*p, z0) for p in a_] + [(*p, z1) for p in a_], CUF, mm)
            pl(-1.7, 1.7, -.1, .04, 3.4, 11.2, 2); [pl(x_ - .06, x_ + .06, 0, .14, 3.4, 11.2, m) for x_ in np.linspace(-1.5, 1.5, 7)]; [pl(-1.7, 1.7, 0, .12, z_, z_ + .12, m) for z_ in np.arange(4.3, 11, .95)]; pl(-2.0, -1.7, 0, .4, 2.6, 11.5, m); pl(1.7, 2.0, 0, .4, 2.6, 11.5, m); pl(-2.7, 2.7, 0, 1.3, 11.5, 11.8, m); pl(-2.3, 2.3, 0, .9, 11.8, 12.1, m); pl(-2.3, 2.3, 0, 1.2, 2.3, 2.6, m); pl(-2.3, 2.3, 1.05, 1.2, 2.6, 3.5, m)
            a_ = np.arange(20) * np.pi / 10; cz = zb - 4.9
            for r0, r1, d0, d1 in ((1.35, 1.1, .05, .3), (1.1, .85, .3, .12), (.5, .05, .12, .35)):
                ring = lambda r_, d_: np.c_[c_ + np.outer(np.cos(a_) * r_, t_) + o_ * d_, cz + np.sin(a_) * r_]; i = np.arange(20); quads(np.r_[ring(r0, d0), ring(r1, d1)], np.c_[i, (i + 1) % 20, (i + 1) % 20 + 20, i + 20], m)
    k = 6.3 * s
    lathe(u, n, [(k * 1.05, zb - 1.8), (k * 1.08, zb - 1.2), (k * 1.42, zb - .25), (k * 1.44, zb), (k * .98, zb + .35), (k * .93, zb + .5)], seg, m, r8)                    # first eave
    lathe(u, n, [(k * .93, zb + .5), (k * .90, zb + 3.4 * s), (k * 1.02, zb + 3.6 * s), (k * 1.30, zb + 4.5 * s), (k * 1.32, zb + 4.75 * s), (k * .82, zb + 5.1 * s)], seg, m, r8)        # second tier and eave
    for i in range(24): a_ = i * np.pi / 12; c_, s_ = np.cos(a_), np.sin(a_); rr = k * .93 * np.cos(np.pi / 8) / max(np.cos((a_ % (np.pi / 4)) - np.pi / 8), .9); lathe(u + c_ * rr, n + s_ * rr, [(.16 * s, zb + .5), (.16 * s, zb + 3.5 * s)], 5, m)
    z = zb + 5.1 * s; lathe(u, n, [(k * .76, z), (k * .74, z + .9 * s), (k * .84, z + 1.05 * s), (k * .84, z + 1.3 * s), (k * .74, z + 1.5 * s), (k * .80, z + 2.3 * s), (k * .79, z + 3.1 * s), (k * .70, z + 4.0 * s), (k * .54, z + 4.8 * s), (k * .34, z + 5.4 * s), (k * .20, z + 5.75 * s), (k * .13, z + 6.1 * s)], 28, 5)      # the dome
    lathe(u, n, [(k * .13, z + 6.1 * s), (k * .22, z + 6.35 * s), (k * .10, z + 6.7 * s), (k * .15, z + 7.1 * s), (k * .13, z + 7.5 * s), (k * .04, z + 8.0 * s), (.05, z + 9.6 * s)], 12, m)
    for i in range(4): a_ = i * np.pi / 2 + np.pi / 2; lathe(u + np.cos(a_) * k * .80, n + np.sin(a_) * k * .80, [(.75 * s, z + 1.2 * s), (.8 * s, z + 2.2 * s), (.5 * s, z + 3.0 * s), (.05, z + 3.5 * s)], 10, m)
for u_, n_ in ((89, 44), (-89, 44), (89, -51), (-89, -51)): tower(u_, n_, 1.0, 20.5)
for sgn in (1, -1):                                                 # the corner blocks that carry the front towers
    a_, b_ = sorted((sgn * WEND, sgn * 101.3)); box(a_, b_, FR - 15, FR + .6, 0, 17.4, 0); box(a_ - .3, b_ + .3, FR - 15, FR + .95, 17.4, 17.75, 0); box(a_, b_, FR + .3, FR + .6, 17.75, 18.5, 0); [lotus(x_, FR + .45, 18.5, 1.05) for x_ in np.linspace(a_ + .3, b_ - .3, 9)]
    for uu in (sgn * 78.6, sgn * 98.6):                                # smaller windows with a balcony left and right of the tower
        box(uu - .9, uu + .9, FR + .55, FR + .64, 7.3, 10.2, 2); [box(uu + x_ - .05, uu + x_ + .05, FR + .6, FR + .7, 7.3, 10.2) for x_ in (-.6, -.2, .2, .6)]; box(uu - 1.5, uu + 1.5, FR + .6, FR + 1.6, 10.5, 10.75); box(uu - 1.35, uu + 1.35, FR + .6, FR + 1.5, 6.7, 6.95); box(uu - 1.35, uu + 1.35, FR + 1.38, FR + 1.5, 6.95, 7.85)
tower(17.4, 50.5, .78, 21.2); tower(-17.4, 50.5, .78, 21.2)
# ---- porch: floor 4.6 m up, 12 columns, deep eave, parapet with the state emblem ----
PF, PE = 4.6, 61.0; box(-15.5, 15.5, FR, PE, 0, PF, 3); box(-11.6, 11.6, FR - .2, FR + .2, 0, 21, 1)
for z0, z1 in ((PF, PF + 3.6), (PF + 4.6, PF + 7.6), (PF + 8.6, PF + 11.4)):
    for x_ in (-7.6, -3.8, 0, 3.8, 7.6): box(x_ - 1.35, x_ + 1.35, FR + .2, FR + .28, z0, z1, 2); box(x_ - 1.55, x_ - 1.3, FR + .2, FR + .55, z0, z1, 6); box(x_ + 1.3, x_ + 1.55, FR + .2, FR + .55, z0, z1, 6)
    box(-9.6, 9.6, FR + .2, FR + 1.3, z1 + .1, z1 + .9, 6); box(-9.8, 9.8, FR + .2, FR + 1.5, z1 + .9, z1 + 1.0, 0)
COLS = [(x_, PE - 1.5) for x_ in (-12.9, -10.9, -6.9, -2.3, 2.3, 6.9, 10.9, 12.9)] + [(s_ * 12.9, n_) for s_ in (1, -1) for n_ in (PE - 5.4, PE - 9.2)]
CP = [(.95, 0), (.95, .5), (.78, .6), (.84, .9), (.66, 1.05), (.64, 4.4), (.72, 4.5), (.72, 4.75), (.62, 4.85), (.60, 8.6), (.72, 8.75), (.60, 8.95), (.76, 9.3), (.80, 9.6), (.58, 9.8), (.62, 10.1), (.9, 10.5), (.95, 10.75)]
for u_, n_ in COLS: lathe(u_, n_, [(r_, PF + z_) for r_, z_ in CP], 16, 0, np.pi / 16); box(u_ - 1.0, u_ + 1.0, n_ - 1.0, n_ + 1.0, PF + 10.75, PF + 11.1); box(u_ - 1.75, u_ + 1.75, n_ - .5, n_ + .5, PF + 11.1, PF + 11.75); box(u_ - .5, u_ + .5, n_ - 1.75, n_ + 1.75, PF + 11.1, PF + 11.75)
ZB = PF + 11.75; box(-13.7, 13.7, PE - 2.3, PE - .7, ZB, ZB + 1.9); [box(*sorted((s_ * 13.7, s_ * 12.1)), FR, PE - .7, ZB, ZB + 1.9) for s_ in (1, -1)]; box(-13, 13, FR, PE - 1, ZB + 1.5, ZB + 1.9, 1)
ev = np.array([(-16.9, PE + 2.3, ZB + 1.55), (16.9, PE + 2.3, ZB + 1.55), (16.9, FR, ZB + 1.55), (-16.9, FR, ZB + 1.55), (-14.2, PE - .3, ZB + 2.9), (14.2, PE - .3, ZB + 2.9), (14.2, FR, ZB + 2.9), (-14.2, FR, ZB + 2.9)]); quads(ev, CUF, 0); quads(ev[:4] - [0, 0, .22], [[0, 1, 2, 3]], 0); bxs([(x_ - .13, x_ + .13, PE - .7, PE + 1.9, ZB + 1.05, ZB + 1.5) for x_ in np.arange(-13.5, 13.6, 1.5)])
ZP = ZB + 2.9; box(-14, 14, PE - 1.0, PE - .5, ZP, ZP + .35); box(-14, 14, PE - .95, PE - .55, ZP + 1.5, ZP + 1.75); bxs([(x_ - .17, x_ + .17, PE - .9, PE - .6, ZP + .35, ZP + 1.5) for x_ in np.arange(-13.6, 13.7, .62)]); [lathe(x_, PE - .75, [(.26, ZP + 1.75), (.3, ZP + 1.95), (.02, ZP + 2.35)], 6) for x_ in np.arange(-13.6, 13.7, .62) if abs(x_) > 2.6]
for s_ in (-11.6, 11.6): box(s_ - .95, s_ + .95, PE - 1.6, PE - .1, ZP, ZP + 2.1); lotus(s_, PE - .85, ZP + 2.1, 1.35, 5, 12)
box(-2.3, 2.3, PE - 1.1, PE - .25, ZP, ZP + 3.3); box(-1.5, 1.5, PE - .3, PE - .18, ZP + .5, ZP + 2.9, 9); box(-1.15, 1.15, PE - .2, PE - .1, ZP + .7, ZP + 1.5, 10); [lathe(x_, PE - .15, [(.05, ZP + .8), (.42, ZP + 1.2), (.34, ZP + 2.0), (.3, ZP + 2.3), (.05, ZP + 2.6)], 10, m_, 0, (1, .3)) for x_, m_ in ((-.8, 5), (.8, 5), (0, 16))]; lathe(0, PE - .7, [(2.3, ZP + 3.3), (2.0, ZP + 3.8), (1.0, ZP + 4.3), (.25, ZP + 4.5), (.3, ZP + 4.8), (.02, ZP + 5.3)], 16, 0, 0, (1, .2)); lathe(0, PE - 1.4, [(.07, ZP + 3), (.05, ZP + 11.5)], 6, 7)
# the flag on its pole, hanging a little in the wind
fx = np.linspace(0, 2.7, 10); fy = .22 * np.sin(fx * 2.6) * np.minimum(fx, 1); [quads([p for a_, b_, c_, d_ in zip(fx[:-1], fx[1:], fy[:-1], fy[1:]) for p in ((a_, PE - 1.4 + c_, ZP + z_), (b_, PE - 1.4 + d_, ZP + z_ - .0), (b_, PE - 1.4 + d_, ZP + z_ + .6), (a_, PE - 1.4 + c_, ZP + z_ + .6))], np.arange(36).reshape(-1, 4), mm) for z_, mm in ((10.8, 8), (10.2, 9), (9.6, 10))]
# ---- the great stairs: 30 steps in front, flank walls with lamps ----
ST_ = 30; bxs([(-15.5 - .0, 15.5, PE + i * .36, PE + (i + 1) * .36, 0, PF - (i + .5) * PF / ST_) for i in range(ST_)], 3)
for s_ in (1, -1): a_, b_ = sorted((s_ * 15.5, s_ * 18.0)); box(a_, b_, FR + 8, PE + 11.4, 0, 2.6, 3); box(a_, b_, FR + 8, PE + 3.5, 2.6, PF + .1, 3); box(a_ - .15, b_ + .15, PE + 3.4, PE + 11.6, 2.6, 2.85)
# ---- drum, gallery and dome ----
DN = 41.5; box(-14.5, 14.5, 20, FR, 16, 21.4, 0); lathe(0, DN, [(13.2, 20.5), (13.2, 24.2), (13.9, 24.5), (13.9, 24.9), (11.6, 25.1), (11.4, 31.0), (12.0, 31.3), (14.6, 33.2), (14.9, 33.3), (14.9, 33.7), (10, 33.8)], 8, 0, np.pi / 8)
for i in range(8):                                                  # flat pillars on the 8 sides of the drum, brackets under the gallery, its railing
    a_ = i * np.pi / 4 + np.pi / 8; p0, p1 = (np.array([np.cos(q_), np.sin(q_)]) for q_ in (a_, a_ + np.pi / 4)); mid_ = (p0 + p1) / 2; mid_ /= np.linalg.norm(mid_)
    for f_ in np.linspace(.06, .94, 7): c_ = np.array([0, DN]) + (p0 * (1 - f_) + p1 * f_) * 11.5; lathe(*c_, [(.34, 25.1), (.34, 25.5), (.24, 25.6), (.24, 30.2), (.36, 30.5), (.36, 31.0)], 6)
    for f_ in np.linspace(.0, 1, 11): c_ = np.array([0, DN]) + (p0 * (1 - f_) + p1 * f_) * 14.55; lathe(*c_, [(.09, 33.7), (.09, 34.9)], 4); c2 = np.array([0, DN]) + (p0 * (1 - f_) + p1 * f_) * 13.1; lathe(*c2, [(.16, 31.2), (.34, 32.9)], 4)
    for z_ in (34.2, 34.85): a4 = [np.array([0, DN]) + p * r_ for p, r_ in ((p0, 14.65), (p1, 14.65), (p1, 14.5), (p0, 14.5))]; quads([(*p, z_) for p in a4] + [(*p, z_ + .1) for p in a4], CUF, 0)
lathe(0, DN, [(10.2, 33.7), (10.0, 35.0), (10.6, 35.3), (10.6, 35.8), (9.3, 36.1), (9.0, 36.4), (9.5, 37.3), (9.75, 38.5), (9.6, 39.8), (9.0, 41.1), (7.9, 42.4), (6.4, 43.5), (4.7, 44.3), (3.6, 44.6)], 48, 5)
bxs([], 0) if False else [lathe(np.cos(a_) * 10.35, DN + np.sin(a_) * 10.35, [(.28, 35.8), (.34, 36.2), (.03, 36.7)], 5) for a_ in np.arange(48) * np.pi / 24]
for i in range(4): a_ = i * np.pi / 2 + np.pi / 2; lathe(np.cos(a_) * 9.7, DN + np.sin(a_) * 9.7, [(1.5, 35.9), (1.55, 38.0), (1.1, 39.3), (.45, 40.2), (.02, 40.7)], 14, 0)
lathe(0, DN, [(3.7, 44.5), (3.5, 44.9), (3.1, 45.0), (3.1, 46.1), (3.5, 46.2), (2.6, 46.6), (2.3, 47.0), (2.5, 47.9), (2.2, 48.3)], 24, 0)
for i in range(4):                                                  # the 4 lions of the capital, back to back: body, chest and mane, head, 2 forelegs
    a_ = i * np.pi / 2 + np.pi / 2; c_, s_ = np.cos(a_), np.sin(a_); lathe(c_ * .75, DN + s_ * .75, [(.55, 48.2), (.9, 48.8), (1.0, 50.0), (1.02, 51.1), (.8, 51.8), (.3, 52.0)], 12); lathe(c_ * 1.35, DN + s_ * 1.35, [(.1, 50.7), (.55, 51.0), (.72, 51.6), (.68, 52.2), (.4, 52.7), (.05, 52.85)], 10); [lathe(c_ * 1.5 - s_ * d_, DN + s_ * 1.5 + c_ * d_, [(.24, 48.2), (.2, 49.0), (.26, 50.6)], 6) for d_ in (-.42, .42)]
# ---- forecourt: drive, lawns, hedges, 2 round fountains, fence along the road ----
def sheet(u0, u1, n0, n1, z, m, k=24): uu, nn_ = np.meshgrid(np.linspace(u0, u1, k), np.linspace(n0, n1, k)); i = (np.arange(k - 1)[:, None] * k + np.arange(k - 1)).ravel(); zz_ = z - np.clip((nn_ - 95) / 36, 0, 1) * .3; quads(np.c_[uu.ravel(), nn_.ravel(), zz_.ravel()], np.c_[i, i + 1, i + 1 + k, i + k], m)
sheet(-122, 122, -68, 131.5, 0.0, 11)
for s_ in (1, -1):
    a_, b_ = sorted((s_ * 31, s_ * 84)); sheet(a_, b_, 55, 73, .12, 12); box(a_ - .25, b_ + .25, 54.75, 55, 0, .28, 3); box(a_ - .25, b_ + .25, 73, 73.25, 0, .28, 3)
    lathe(s_ * 27.5, 68, [(8.6, 0), (8.6, .35), (8.2, .35), (8.2, .1)], 40, 3); lathe(s_ * 27.5, 68, [(4.2, 0), (4.2, .8), (3.8, .8), (3.8, .45), (.0, .45)], 32, 3); lathe(s_ * 27.5, 68, [(.5, 0), (.4, 1.4), (1.5, 1.8), (1.6, 1.95), (.3, 1.9), (.2, 2.8), (.7, 3.0), (.02, 3.1)], 16)
    a_, b_ = sorted((s_ * 9, s_ * 118)); sheet(a_, b_, 89.5, 128, .12, 12)
    for uu in np.arange(14, 112, 9.0): x0, x1 = sorted((s_ * uu, s_ * (uu + 7.6))); box(x0, x1, 91, 99.5, .1, .5, 13); bxs([(x0, x1, 91, 92, .1, 1.0), (x0, x1, 98.5, 99.5, .1, 1.0), (x0, x0 + 1, 91, 99.5, .1, 1.0), (x1 - 1, x1, 91, 99.5, .1, 1.0)], 13); [lathe((x0 + x1) / 2 + du_, 95.2 + dn_, [(.75, .4), (.95, .9), (.6, 1.35), (.05, 1.5)], 9, 17 if (du_ > 0) == (dn_ > 0) else 18) for du_ in (-1.9, 1.9) for dn_ in (-1.4, 1.4)]      # clipped beds with flowering shrubs
    bxs([(*sorted((s_ * uu, s_ * (uu + 1.6))), 112, 113.6, -.2, 1.1) for uu in np.arange(16, 116, 4.5)], 13)
pk = np.arange(-121, 121, .32); pk = pk[np.abs(pk) > 5]; bxs(np.c_[pk - .018, pk + .018, np.full(len(pk), 129.98), np.full(len(pk), 130.02), np.full(len(pk), -.7), np.full(len(pk), 1.15)], 7); po = np.arange(-121, 122, 6.0); po = po[np.abs(po) > 4]; bxs(np.c_[po - .22, po + .22, np.full(len(po), 129.75), np.full(len(po), 130.25), np.full(len(po), -.8), np.full(len(po), 1.45)], 3); [box(*sorted((s_ * 5, s_ * 121)), 129.95, 130.05, z_, z_ + .06, 7) for s_ in (1, -1) for z_ in (-.25, .9)]
kb = np.arange(-121, 121, 1.0); [bxs(np.c_[kb[i::2], kb[i::2] + 1.0, np.full(len(kb[i::2]), 131.5), np.full(len(kb[i::2]), 131.8), np.full(len(kb[i::2]), -.6), np.full(len(kb[i::2]), -.18)], m) for i, m in ((0, 14), (1, 15))]
# ---- materials ----
def granite(name, a_, b_, c_, rough=.72):
    g = NT(name); nz = g.noise(.55, 7); fine = g.noise(6.0, 4); base = g.mix(.28, g.ramp(nz, [(.3, a_), (.52, b_), (.74, c_)]), g.ramp(fine, [(.35, "#5A5046"), (.65, "#FFFFFF")]), "MULTIPLY"); z = g.n("SeparateXYZ"); g.l(g.n("NewGeometry").outputs["Position"], z.inputs[0]); crs = g.math("LESS_THAN", g.math("FRACT", g.math("DIVIDE", z.outputs[2], .46)), .055); st = g.n("Mapping"); st.inputs["Scale"].default_value = (.5, .5, .04); g.l(g.n("NewGeometry").outputs["Position"], st.inputs[0]); stn = g.ramp(g.noise(1.3, 5, .6, st.outputs[0]), [(.45, "#FFFFFF"), (.8, "#9C9080")]); g.set(g.p.inputs["Base Color"], g.mix(g.math("MULTIPLY", crs, .35), g.mix(.5, base, stn, "MULTIPLY"), lin("#4E4438"))); g.p.inputs["Roughness"].default_value = rough; g.bump(fine, .25, .05); return g.m
def plain(name, h, rough=.8, metal=0.): g = NT(name); g.p.inputs["Base Color"].default_value = lin(h); g.p.inputs["Roughness"].default_value = rough; g.p.inputs["Metallic"].default_value = metal; return g.m
def leafy(name):
    g = NT(name); nz = g.noise(9, 6); g.set(g.p.inputs["Base Color"], g.ramp(nz, [(.3, "#16260F"), (.55, "#34531F"), (.75, "#5E7E34")])); g.p.inputs["Roughness"].default_value = .7; g.bump(nz, 1.0, .25); return g.m
VM = [granite("VS_granite", "#A08C6C", "#C4B08C", "#D9C8A6"), plain("VS_corridor", "#D8CFBE", .85), plain("VS_dark", "#14171A", .18), granite("VS_plinth", "#6F675C", "#8F8678", "#A79E8E", .6), plain("VS_terrace", "#9A5B44", .9), granite("VS_dome", "#B29C78", "#CDB993", "#E0D0AE", .6), plain("VS_teal", "#2F8F86", .6), plain("VS_iron", "#1C2423", .45, .6), plain("VS_saffron", "#FF8A1F", .8), plain("VS_white", "#F2F2EE", .8), plain("VS_green", "#138A3A", .8), plain("VS_drive", "#3A3937", .35), leafy("VS_lawn"), leafy("VS_hedge"), plain("VS_kerbg", "#1E6B45", .6), plain("VS_kerbw", "#DAD8D0", .6), plain("VS_red", "#A3201C", .6), plain("VS_bougain", "#A8326A", .7), plain("VS_ixora", "#C8502A", .7)]
mesh("VS_soudha", np.concatenate(QV), np.concatenate(QF), VM, np.concatenate(QM)); log("Vidhana Soudha: faces", sum(len(f) for f in QF))
# ---- the twin next door (Vikasa Soudha): 4 domes of the same kind on the house from the map ----
QV, QF, QM = [], [], []; 
for x_, y_ in ((-3330, -469), (-3367.6, -513), (-3273.6, -522), (-3314.5, -564.6)): tower((np.array([x_ + 3180., y_ + 368.])) @ VU, (np.array([x_ + 3180., y_ + 368.])) @ VN, .8, 24.5)
log("Vikasa Soudha domes"); mesh("VS_vikasa_domes", np.concatenate(QV), np.concatenate(QF), VM, np.concatenate(QM))

# ---- ground and trees make room ----
te = bpy.data.objects["ACV_terrain"]; a = co(te); u, n = un(a); m = (np.abs(u) < 190) & (n > -130) & (n < 131 + 60); a[m, 2] = np.minimum(a[m, 2], Z0 - 2.0); put(te, a); gone = 0
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.startswith("ACV_trees"):
        a = co(o); u, n = un(a); m = (np.abs(u) < 124) & (n > -66) & (n < 131) | (np.abs(u) < 60) & (n >= 131) & (n < 260) | (np.abs(u) < 260) & (n > 128) & (n < 168); a[m, 2] -= 500; put(o, a); gone += int(m.sum())
log("trees taken off the site and the road", gone)
# grass over the parks (Cubbon Park, the High Court's garden, the golf course): land class trees or green in the map data, and the strip across the road
D = np.load(os.environ["VS_NPZ"]); cls = D["cls"]; tv = co(te); gx, gy = np.unique(np.round(tv[:, 0], 2)), np.unique(np.round(tv[:, 1], 2)); Zt = np.empty((len(gy), len(gx))); Zt[np.searchsorted(gy, np.round(tv[:, 1], 2)), np.searchsorted(gx, np.round(tv[:, 0], 2))] = tv[:, 2]
c2 = cls.reshape(cls.shape[0], cls.shape[1], -1)[:, :, 0]; log("land classes", cls.shape, np.unique(c2, return_counts=True)); PV, PF = [], []
for i in range(c2.shape[0]):
    for j in range(c2.shape[1]):
        x_, y_ = (gx[j] + gx[j + 1]) / 2, (gy[i] + gy[i + 1]) / 2
        if math.hypot(x_, y_) < 2600 and (c2[i, j] in (1, 2) or math.hypot(x_ - VC[0], y_ - VC[1]) < 330): k = len(PV); PV += [(gx[j], gy[i], Zt[i, j] + .25), (gx[j + 1], gy[i], Zt[i, j + 1] + .25), (gx[j + 1], gy[i + 1], Zt[i + 1, j + 1] + .25), (gx[j], gy[i + 1], Zt[i + 1, j] + .25)]; PF += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
g = NT("VS_park"); nz = g.noise(.05, 8); g.set(g.p.inputs["Base Color"], g.ramp(nz, [(.3, "#1E2C14"), (.55, "#33471F"), (.75, "#4D4A2A")])); g.p.inputs["Roughness"].default_value = .85; g.bump(g.noise(3.0, 6), .8, .2); mesh("VS_park", np.array(PV), np.array(PF), [g.m]); log("park pieces of 100 m:", len(PF) // 2)
BY = []                                                            # the 108 windows: middle of each corridor bay, for the light
for sgn in (1, -1):
    for fl in range(3):
        for c2 in range(18): p_ = W3([(sgn * (WING + (c2 + .5) * BW), FR - 1.9, ZF[fl])])[0]; BY += [float(v) for v in p_]
sc["vs_bays"] = BY; sc["vs_z0"] = Z0; sc["vs_c"] = [float(v) for v in VC]
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); log("saved", OUT)
