"""An evidence tag of old paper with a cotton string through its hole (PC, 29 Dec 2026). The string's loop is tied, and there is nothing in it.
  tag(x, y, z, yaw, "tag_cassette.png")   lays it flat on a table; local mm: the hole at 0,0, the tag from -10 to 82, the loop from -82 to 0"""
from kit6 import *
import bmesh
import roomkit6 as RK
def tag(x, y, z, yaw, face, seed=4):
    mm = .001; W, H, HX = 92.0, 46.0, 10.0; ch = 9.0; base = Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, "Z")
    # the outline with 2 cut corners at the hole, and the hole; cut into strips so that it can bend
    o = [(-HX + ch, -H / 2), (W - HX, -H / 2), (W - HX, H / 2), (-HX + ch, H / 2), (-HX, H / 2 - ch), (-HX, -H / 2 + ch)]; bm = bmesh.new(); E_ = []
    for ring in (o, [(2.8 * math.cos(a), 2.8 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 49)[:-1]]):
        v = [bm.verts.new((p[0], p[1], 0)) for p in ring]; E_ += [bm.edges.new((v[i], v[(i + 1) % len(v)])) for i in range(len(v))]
    bmesh.ops.triangle_fill(bm, edges=E_, use_beauty=True, use_dissolve=False)
    for c in np.arange(-HX + 2, W - HX, 2.0): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(c, 0, 0), plane_no=(1, 0, 0))
    for c in np.arange(-H / 2 + 4, H / 2, 4.0): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, c, 0), plane_no=(0, 1, 0))
    if sum(f.normal.z for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("ACV_tag_paper"); uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for l in f.loops: l[uv].uv = ((l.vert.co.x + HX) / W, (l.vert.co.y + H / 2) / H)
    lift = lambda a, b: 1.75 * SS((26 - a) / 30.0) + 3.4 * max(0.0, (a - 44) / 38.0) ** 2.1 + 1.1 * max(0.0, (a - 58) / 24.0) * max(0.0, b / 23.0) ** 2 + .12 * math.sin(a * .11 + b * .07)      # it rests on the string at the hole, and its free end curls up, 1 corner more
    for v in bm.verts: v.co.z = .25 + lift(v.co.x, v.co.y)
    for v in bm.verts: v.co *= mm
    bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new("ACV_tag_paper", me); C.col().objects.link(ob); ob.matrix_world = base; me.materials.append(RK.pic("ACV_tag_paper", face, .88, bump=.10)); [setattr(p, "use_smooth", True) for p in me.polygons]
    # the cut edge is a strip of its own: with shared normals the paper looks like a cushion
    rim = []
    for i in range(len(o)): a, b = np.array(o[i]), np.array(o[(i + 1) % len(o)]); n = max(2, int(np.linalg.norm(b - a) / 1.5)); rim += [tuple(a + (b - a) * k / n) for k in range(n)]
    V = [((q[0]) * mm, q[1] * mm, (.25 + lift(*q) + d) * mm) for q in rim for d in (0, -.38)]; n = len(rim); e_ = K.mesh("ACV_tag_edge", V, [(2 * i, 2 * i + 1, 2 * ((i + 1) % n) + 1, 2 * ((i + 1) % n)) for i in range(n)], solid("ACV_tag_edge", "#b9ab88", .9)); e_.matrix_world = base; [setattr(p, "use_smooth", False) for p in e_.data.polygons]
    r = K.lathe("ACV_tag_ring", [(.0028, -.0004), (.0028, .00022), (.0028, .00022), (.0029, .00026), (.0029, .00026), (.0064, .00026), (.0064, .00026), (.0065, .00020), (.0065, .00020), (.0065, .0)], solid("ACV_tag_ring", "#7c6547", .8), 48); r.matrix_world = base @ Matrix.Translation((0, 0, (.25 + lift(0, 0) + .20) * mm))
    # the string: 2 plies turned round each other
    m = solid("ACV_tag_string", "#d9d2bd", .95); rd = random.Random(seed); zt = lift(0, 0) + .25
    way = [(1.2, .2, zt - 1.0), (.6, .7, zt + .3), (-1.6, 1.6, zt + 1.35), (-5.5, 3.6, zt + 1.25), (-10.2, 6.3, zt + .9), (-14.5, 9.4, 1.5), (-20, 13.6, .85), (-30, 19.6, .85), (-41.5, 22.2, .85), (-53, 19.8, .85), (-62, 13.2, .85), (-67.6, 4.4, 1.0), (-69.2, 1.0, 1.5)]
    back = [(-69.2, -1.0, 1.4), (-68.4, -6.5, .9), (-64.0, -15.2, .85), (-55.0, -21.4, .85), (-44.0, -22.6, .85), (-32.5, -18.8, .85), (-22.5, -12.6, .85), (-14.0, -7.4, .85), (-8.0, -3.9, .8), (-3.0, -1.4, .85), (.2, -.2, 1.15), (1.0, .1, zt - .9)]
    ta = 1.05; kn = [(-69.6 + ta * (math.sin(t) + 2 * math.sin(2 * t)) * .62, ta * (math.cos(t) - 2 * math.cos(2 * t)) * .74, 1.75 - .95 * math.sin(3 * t)) for t in np.linspace(0, 2 * math.pi, 40)]
    tails = [[(-70.4, 1.2, 1.5), (-73.2, 2.9, 1.2), (-77.0, 4.0, .85), (-81.6, 7.6, .9)], [(-70.4, -1.0, 1.4), (-73.0, -2.4, .95), (-77.8, -2.9, .85), (-82.2, -6.4, 1.0)]]
    def ply(pts, n):
        p = np.array(Q.spline(pts, n), float); w = np.array([rd.gauss(0, 1) for _ in range(n // 26 + 3)]); q = np.interp(np.arange(n), np.arange(len(w)) * 26, w) * .32; t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; side = np.cross(t, (0, 0, 1)); side /= np.linalg.norm(side, axis=1)[:, None]; up = np.cross(side, t); p = p + side * q[:, None]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; a = L / 2.5 * 2 * math.pi
        return [([tuple(v * mm) for v in p + side * (.31 * np.cos(a + f))[:, None] + up * (.31 * np.sin(a + f))[:, None]], .00037, .00037, 9) for f in (0, math.pi)], p, L
    runs = []; hairs = []
    for pts, n in ((way, 420), (back, 420), (kn, 120), (tails[0], 60), (tails[1], 60)):
        rr, p, L = ply(pts, n); runs += rr
        for i in range(int(L[-1] * 1.1)):      # loose fibres
            c = p[rd.randrange(len(p))]; a, l = rd.uniform(0, 6.28), rd.uniform(.8, 2.6); h0 = [(c[0] + math.cos(a) * l * k / 4 + .25 * math.sin(k * 1.3 + i), c[1] + math.sin(a) * l * k / 4 + .25 * math.cos(k * 1.7 + i), max(.12, c[2] + .55 * math.sin(k / 4 * 3.0) - .3 * k / 4)) for k in range(5)]; hairs.append(([tuple(v * mm for v in q) for q in h0], .000030, .000012, 4))
    for nm, rs_ in (("ACV_tag_string", runs), ("ACV_tag_fibre", hairs)): s_ = Q.tubes(nm, rs_, m); s_.matrix_world = base
    return ob
