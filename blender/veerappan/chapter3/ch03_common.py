"""Shared pieces for Chapter III, "The Jail" (Mac, 2026-12-24). Sits on chapter2/ch02_mac_common.py and ch02_common.py (the ambulance road recipe).
    import ch03_common as Q; from ch03_common import *
Env: FB1_RES 1920x1080, FB1_FRAMES 384, CH3_LAYOUT=1 -> a quick Workbench picture for the layout only (no Cycles, safe beside a running render)."""
import bpy, bmesh, math, os, random, sys
import numpy as np
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); sys.path.insert(0, os.path.join(VEER, "chapter2"))
import ch02_mac_common as K
import ch02_common as P
C, FB, AV, RC, ms = K.C, K.FB, K.AV, K.RC, K.ms
lin, solid, emit, grain, stain = K.lin, K.solid, K.emit, K.grain, K.stain


def photo_grey(name, stem, dark, light, rough, scale, **kw):
    """K.photo_grey, but the scan's own darkest and lightest greys are stretched over dark..light. K's fixed range (0 to .35) turned every light scan
    (sand, plaster) into one flat tone: the road looked like snow (24 Dec)"""
    m = K.photo_grey(name, stem, dark, light, rough, scale, **kw); N = m.node_tree.nodes; bw = next(n for n in N if n.type == "RGBTOBW"); mr = bw.outputs[0].links[0].to_node; im = bw.inputs[0].links[0].from_node.image
    px = np.empty(im.size[0] * im.size[1] * im.channels, np.float32); im.pixels.foreach_get(px); px = px.reshape(-1, im.channels)[::37, :3]; px = np.where(px <= .04045, px / 12.92, ((px + .055) / 1.055) ** 2.4) @ np.array([.2126, .7152, .0722], np.float32)
    a, b = np.percentile(px, (3, 97)); mr.inputs["From Min"].default_value = float(a); mr.inputs["From Max"].default_value = float(max(b, a + .02)); return m
SODIUM, CYAN, MOON, FRAMES = K.SODIUM, K.CYAN, K.MOON, K.FRAMES
LAYOUT = os.environ.get("CH3_LAYOUT") == "1"
SKYC = (.50, .56, .55)


def palms():
    """the farm's coconut palms (3 kinds, 8.5 to 14.5 m)"""
    with bpy.data.libraries.load(C.FARM, link=False) as (src, dst): dst.collections = ["ACV_palm_protos"]
    PP = dst.collections[0]; C.col().children.link(PP); bpy.context.view_layer.layer_collection.children[PP.name].exclude = True; return PP


def put(name, coll, pts, seed=1):
    """instances from (x, y, z, kind, scale) rows"""
    a = np.array(pts, np.float32); r = np.random.default_rng(seed)
    return C.scatter(name, coll, a[:, 0], a[:, 1], a[:, 3].astype(np.int32), a[:, 4], r.uniform(0, 6.283, len(a)).astype(np.float32), z=a[:, 2])


def green(amount=.5):
    """leaves and palm crowns half green; the palms' trunks stay grey"""
    for m in bpy.data.materials:
        if m.name.startswith("ACV_palm") and "trunk" in m.name: m.name = "ACV_ptrunk"
    return RC.green_leaves(amount, prefixes=("ACV_leaf", "ACV_palm", "ACV_coconut_frond"))


def tubes(name, runs, mat):
    """many tubes in one mesh: runs = [(pts, r0, r1, sides)], tapering"""
    V, F, U = [], [], []
    for pts, r0, r1, n in runs:
        ball, n = n < 0, abs(n); b = len(V); P._tube(pts, 1.0, n, V, F, U); m = len(pts)      # a negative number of sides = a ball: its rings follow a circle
        for i, p in enumerate(pts):
            r = r0 * (max(.02, 1 - ((p[2] - (pts[0][2] + pts[-1][2]) / 2) / r0) ** 2) ** .5) if ball else r0 + (r1 - r0) * i / (m - 1)
            for k in range(n): v = V[b + i * n + k]; V[b + i * n + k] = tuple(p[j] + (v[j] - p[j]) * r for j in range(3))
    return P._mesh(name, V, F, U, mat)


def bare_trees(mat, kinds=6, seed=93, whole=False):
    """dry-season trees of the Palar side: thin trunks, forked bare branches; about 1 unit high. whole=True closes every fork with a ball and rounds the limbs (for trees near the camera)"""
    rn = random.Random(seed); coll = bpy.data.collections.new("ACV_bare_protos"); C.col().children.link(coll)
    for k in range(kinds):
        runs = []
        def grow(p, d, l, r, dep):
            pts = [p]; q = p.copy(); dd = d.copy()
            for _ in range(4): dd = (dd + Vector((rn.gauss(0, .13), rn.gauss(0, .13), rn.gauss(.05, .06)))).normalized(); q = q + dd * l / 4; pts.append(q.copy())
            runs.append(([tuple(x) for x in (spline(pts, 10) if whole and dep < 3 else pts)], r, r * .62, (14 if dep < 2 else 9 if dep < 4 else 4) if whole else 7 if dep == 0 else 5 if dep < 3 else 3))
            if whole and dep < 5: b_ = r * .635; runs.append(([(q.x, q.y, q.z + b_ * z) for z in (-1.0, -.86, -.5, 0, .5, .86, 1.0)], b_, b_, -(12 if dep < 3 else 6)))
            if dep >= 5: return
            for i in range(2 if dep < 1 else rn.choice((2, 2, 3))):
                a = rn.uniform(0, 6.283); w = rn.uniform(.35, .85); s = (dd + Vector((math.cos(a) * w, math.sin(a) * w, rn.uniform(-.05, .35)))).normalized(); grow(q if i < 2 else pts[2], s, l * rn.uniform(.62, .86), r * .60, dep + 1)
        for _ in range(1 if k % 3 else 2): grow(Vector((rn.uniform(-.03, .03), rn.uniform(-.03, .03), -.02)), Vector((rn.gauss(0, .12), rn.gauss(0, .12), 1)).normalized(), rn.uniform(.24, .34), rn.uniform(.012, .019), 0)
        o = tubes(f"ACV_bare_{k}", runs, mat); C.col().objects.unlink(o); coll.objects.link(o)
    bpy.context.view_layer.layer_collection.children[coll.name].exclude = True; return coll


def tiles():
    return FB.photo_mat("ACV_roof_tile", FB.pbr_paths("ACV_tile_mangalore_wet", FB.VIL), (1.2, 1.2, 1), rough=(0.5, 0.85), bump=(0.7, 0.012), coat=(0, .3))


def quad(name, pts, uvs, mat, thick=0.0):
    bm = bmesh.new(); u = bm.loops.layers.uv.new("UVMap"); f = bm.faces.new([bm.verts.new(p) for p in pts])
    for lp, q in zip(f.loops, uvs): lp[u].uv = q
    o = FB.new_obj(name, bm, [mat])
    if thick: s = o.modifiers.new("t", "SOLIDIFY"); s.thickness = thick; s.offset = 0
    return o


def tiled_range(name, x, y, yaw, L, D, h, rise, wall, tile, z=0.0, over=.9, openings=None, wood=None, verandah=0.0):
    """a long low building: plastered walls, a tiled gable roof along its length, dark openings on its front (local -y); verandah = depth of a lean-to on posts"""
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, "Z"); W = lambda a, b, c: M @ Vector((a, b, c))
    b = C.box(name + "_walls", W(0, 0, h / 2), (L, D, h), wall, .03, rot_z=yaw); C.uv_metres(b); x1 = L / 2 + .45
    for s in (-1, 1):
        ye = s * (D / 2 + over); ze = h - rise * over / (D / 2); sl = math.hypot(D / 2 + over, rise + h - ze) * 1.0
        quad(f"{name}_roof{s}", [W(-x1, 0, h + rise), W(x1, 0, h + rise), W(x1, ye, ze), W(-x1, ye, ze)], [(0, 0), (2 * x1, 0), (2 * x1, sl), (0, sl)], tile, .07)
        g = quad(f"{name}_gable{s}", [W(s * (L / 2 + .003), -D / 2 + .03, h - .05), W(s * (L / 2 + .003), D / 2 - .03, h - .05), W(s * (L / 2 + .003), 0, h + rise - .04)], [(0, 0), (D, 0), (D / 2, rise)], wall)      # 5 cm over the wall's soft top edge, else a black line stays there
    C.cyl(name + "_ridge", W(-x1, 0, h + rise + .02), W(x1, 0, h + rise + .02), .11, tile, seg=8)
    if verandah:
        ya, yb = -D / 2, -D / 2 - verandah; za, zb = h - .25, h - .25 - verandah * .32
        quad(name + "_lean", [W(-x1, ya, za), W(x1, ya, za), W(x1, yb - .5, zb - .16), W(-x1, yb - .5, zb - .16)], [(0, 0), (2 * x1, 0), (2 * x1, verandah + .5), (0, verandah + .5)], tile, .06)
        n = max(2, int(L / 3.2))
        for i in range(n + 1): px = -L / 2 + .2 + (L - .4) * i / n; C.cyl(name + "_post", W(px, yb, 0), W(px, yb, zb), .085, wood or wall, seg=10)
    dark = bpy.data.materials.get("ACV_dark_opening") or solid("ACV_dark_opening", "#101413", .9)
    for px, w_, z0, hh in (openings or []):
        o = C.box(name + "_open", W(px, -D / 2 - .012, z0 + hh / 2), (w_, .05, hh), dark, 0, rot_z=yaw)
    return M


def air(mats, d0, d1, most, colour=SKYC, strength=1.0):
    """far things take the sky's colour: distance without noise (from build_fb1_dam_v5.py). Returns the emission nodes, so a dusk can fade"""
    out_ = []
    for m in mats:
        if not m.use_nodes or m.library: continue
        N, L = m.node_tree.nodes, m.node_tree.links; out = next((n for n in N if n.type == "OUTPUT_MATERIAL"), None)
        if not out or not out.inputs["Surface"].links or any(n.label == "ACV_air" for n in N): continue
        dst = out.inputs["Surface"]; sn = dst.links[0].from_node; sh = [i for i in sn.inputs if i.type == "SHADER"] if sn.type == "MIX_SHADER" else []
        if len(sh) == 2 and sh[0].links and sh[0].links[0].from_node.type == "BSDF_TRANSPARENT" and sh[1].links: dst = sh[1]                 # a leaf card: the haze goes on the leaf, never on the see-through part round it
        src = dst.links[0].from_socket; em = N.new("ShaderNodeEmission"); em.label = "ACV_air"; em.inputs[0].default_value = (*colour, 1); em.inputs[1].default_value = strength
        cd = N.new("ShaderNodeCameraData"); mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs[1].default_value = d0; mr.inputs[2].default_value = d1; mr.inputs[3].default_value = 0; mr.inputs[4].default_value = most
        mx = N.new("ShaderNodeMixShader"); L.new(cd.outputs["View Distance"], mr.inputs[0]); L.new(mr.outputs[0], mx.inputs[0]); L.new(src, mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], dst); m.cycles.emission_sampling = "NONE"; out_.append(em)
    return out_


def sky(top, low, strength, soft=.35):
    """a plain sky: lighter at the horizon, no clouds"""
    w = bpy.context.scene.world or bpy.data.worlds.new("world"); bpy.context.scene.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; N.clear()
    tc = N.new("ShaderNodeTexCoord"); s = N.new("ShaderNodeSeparateXYZ"); mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs[1].default_value = -.02; mr.inputs[2].default_value = soft
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*low, 1); mx.inputs[7].default_value = (*top, 1); bg = N.new("ShaderNodeBackground"); bg.inputs[1].default_value = strength; o = N.new("ShaderNodeOutputWorld")
    L.new(tc.outputs["Generated"], s.inputs[0]); L.new(s.outputs[2], mr.inputs[0]); L.new(mr.outputs[0], mx.inputs[0]); L.new(mx.outputs[2], bg.inputs[0]); L.new(bg.outputs[0], o.inputs[0]); return bg


def sun(energy, elev, azim, angle=1.0, colour=MOON):
    """elev above the horizon, azim = the compass side the light comes FROM (0 = +y, 90 = +x)"""
    d = bpy.data.lights.new("ACV_sun", "SUN"); d.energy = energy; d.angle = math.radians(angle); d.color = colour; o = bpy.data.objects.new("ACV_sun", d); C.col().objects.link(o)
    e, a = math.radians(elev), math.radians(azim); v = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))); o.rotation_euler = v.to_track_quat("Z", "Y").to_euler(); return o


def rain(m, amt=.35, wide=.55, speck=.15):
    """old rain marks on a plastered wall: a few broad runs of different width and length, never a curtain of lines; plus soft damp patches"""
    N, L = m.node_tree.nodes, m.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); src = B.inputs["Base Color"].links[0].from_socket; g = N.new("ShaderNodeNewGeometry")
    def noise(sc, sq, lo, hi, det=5):
        mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = sq; L.new(g.outputs["Position"], mp.inputs["Vector"]); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = sc; n.inputs["Detail"].default_value = det; L.new(mp.outputs[0], n.inputs["Vector"])
        r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; r.inputs[1].default_value = lo; r.inputs[2].default_value = hi; L.new(n.outputs["Fac"], r.inputs[0]); return r.outputs[0]
    def mul(a, b): q = N.new("ShaderNodeMath"); q.operation = "MULTIPLY"; L.new(a, q.inputs[0]); (L.new(b, q.inputs[1]) if hasattr(b, "links") else setattr(q.inputs[1], "default_value", b)); return q.outputs[0]
    runs = mul(noise(wide, (4, 4, .16), .50, .74, 7), noise(.35, (1, 1, 1.6), .42, .62, 3)); damp = noise(.28, (1, 1, 1), .46, .70, 8); fine = noise(38, (1, 1, 1), .52, .70, 3)
    for f, a in ((runs, amt), (damp, amt * .75), (fine, speck)):
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[7].default_value = (.36, .37, .36, 1); L.new(mul(f, a / .64), mx.inputs[0]); L.new(src, mx.inputs[6]); src = mx.outputs[2]
    L.new(src, B.inputs["Base Color"]); return m


def wet(m, scale=.5, lo=.50, hi=.60, rough=.05, dark=.45, y1=None):
    """wet patches with soft edges in the ground itself (no cut-out puddles): smooth and darker where a slow noise is high"""
    N, L = m.node_tree.nodes, m.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); g = N.new("ShaderNodeNewGeometry"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 6; L.new(g.outputs["Position"], n.inputs["Vector"])
    r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; r.inputs[1].default_value = lo; r.inputs[2].default_value = hi; L.new(n.outputs["Fac"], r.inputs[0]); f = r.outputs[0]
    for sock, to in (("Roughness", rough), ("Base Color", dark)):
        src = B.inputs[sock].links[0].from_socket; mx = N.new("ShaderNodeMix")
        if sock == "Roughness": mx.inputs[3].default_value = to; L.new(src, mx.inputs[2]); out = mx.outputs[0]
        else: mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[7].default_value = (to, to, to, 1); L.new(src, mx.inputs[6]); out = mx.outputs[2]
        L.new(f, mx.inputs[0]); L.new(out, B.inputs[sock])
    nm = B.inputs["Normal"].links[0].from_node; iv = N.new("ShaderNodeMath"); iv.operation = "MULTIPLY_ADD"; iv.inputs[1].default_value = -.95 * nm.inputs["Strength"].default_value; iv.inputs[2].default_value = nm.inputs["Strength"].default_value; L.new(f, iv.inputs[0]); L.new(iv.outputs[0], nm.inputs["Strength"]); return m


def spline(pts, n=48):
    """a smooth profile through the points (Catmull-Rom)"""
    p = np.array([pts[0], *pts, pts[-1]], float); out = []
    for t in np.linspace(0, len(pts) - 1 - 1e-6, n):
        i = int(t); u = t - i; a, b, c, d = p[i:i + 4]; out.append(tuple(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)))
    return out


def thrown_sheet(name, mat, w=.95, l=1.15, squeeze=(.62, .55), seed=1, n=64, frames=70, waves=(4.3, 3.4), bend=.06, thick=.003, pull=.05):
    """a real cloth drop: a thin sheet, pushed together, falls on the floor and folds by itself. Returns a still mesh, its middle at 0,0, floor at z 0"""
    sc = bpy.context.scene; fr0 = sc.frame_current; rn = np.random.default_rng(seed); bm = bmesh.new(); m_ = int(n * l / w); u, v = np.meshgrid(np.linspace(-.5, .5, n), np.linspace(-.5, .5, m_)); wob = fbm(u * 3 + seed, v * 3, 1.0, 3, seed)
    ku, kv = squeeze; au = .5 * w * math.sqrt(max(0, 1 / ku ** 2 - 1)) * ku / (2.1 * waves[0]); av = .5 * l * math.sqrt(max(0, 1 / kv ** 2 - 1)) * kv / (2.06 * waves[1])        # the waves hold the length the push takes away, so the cloth isn't squeezed
    x = u * w * ku + pull * wob; y = v * l * kv + pull * fbm(u * 3, v * 3 + seed, 1.0, 3, seed + 9); z = .16 + au * np.sin(2 * np.pi * (waves[0] * u + 1.1 * wob)) + av * np.sin(2 * np.pi * (waves[1] * v + .9 * wob + .3))
    V = [bm.verts.new((float(a), float(b), float(c))) for a, b, c in zip(x.ravel(), y.ravel(), z.ravel())]; [bm.faces.new((V[j * n + i], V[j * n + i + 1], V[(j + 1) * n + i + 1], V[(j + 1) * n + i])) for j in range(m_ - 1) for i in range(n - 1)]
    o = FB.new_obj(name + "_sim", bm, [mat], smooth=True); bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0)); fl = bpy.context.object; fl.modifiers.new("c", "COLLISION"); fl.collision.thickness_outer = .004; fl.collision.cloth_friction = 25
    c = o.modifiers.new("cloth", "CLOTH"); s = c.settings; s.quality = 8; s.mass = .22; s.tension_stiffness = s.compression_stiffness = 12; s.shear_stiffness = 6; s.bending_stiffness = bend; s.air_damping = 1.5; k = c.collision_settings; k.use_self_collision = True; k.self_distance_min = .004; k.distance_min = .004; k.collision_quality = 4; c.point_cache.frame_start = 1; c.point_cache.frame_end = frames
    for f in range(1, frames + 1): sc.frame_set(f)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); bpy.data.objects.remove(fl); r = bpy.data.objects.new(name, me); C.col().objects.link(r)
    for p in me.polygons: p.use_smooth = True
    t = r.modifiers.new("t", "SOLIDIFY"); t.thickness = thick; ss = r.modifiers.new("s", "SUBSURF"); ss.levels = 1; ss.render_levels = 2; sc.frame_set(fr0); return r


def blanket(name, mat, band, w=.96, l=1.25, back=.42, seed=1, n=110):
    """a cotton blanket thrown back towards the feet: it lies flat, its upper part is turned over once, a few long soft folds run out from one corner. Middle at 0,0, floor at z 0; the turned edge is at +y"""
    r_ = np.random.default_rng(seed); m = int(n * l / w); u = np.linspace(-.5, .5, n) * w; s = np.linspace(0, l, m); R_ = .013; y1 = l - back; arc = math.pi * R_; U_, S_ = np.meshgrid(u, s)
    turn = y1 + .05 * np.sin(U_ * 3.1 + r_.uniform(0, 6)) + .10 * (r_.random() - .5) * U_ / w; t = S_ - turn; y = np.where(t < 0, S_, np.where(t < arc, turn + R_ * np.sin(np.clip(t, 0, arc) / R_), turn - (t - arc))); z = np.where(t < 0, 0, np.where(t < arc, R_ * (1 - np.cos(np.clip(t, 0, arc) / R_)), 2 * R_)); x = U_ + np.where(t > arc, .05 * (t - arc) * (r_.random() - .3), 0)
    y = y - (l - back) / 2; side = r_.choice((-1, 1)); ox, oy = side * w * .55, (l - back) * .5; h = np.zeros_like(x)
    for a in np.linspace(.12, 1.25, 5) + r_.normal(0, .06, 5):                     # long folds, fanned out from one corner
        dx, dy = -side * math.cos(a), -math.sin(a); al = (x - ox) * dx + (y - oy) * dy; ac = (x - ox) * dy - (y - oy) * dx + .035 * np.sin(al * 5 + r_.uniform(0, 6)); wd = .022 + .050 * np.clip(al, 0, 1); q_ = np.clip((al - .10) / .30, 0, 1); h += r_.uniform(.016, .030) * np.exp(-(ac / wd) ** 2) * q_ * q_ * (3 - 2 * q_) * np.clip(1.15 - al / r_.uniform(.6, 1.0), 0, 1)
    for k in range(4):                                                             # and a few loose ones that wander across
        a = r_.uniform(-.7, .7) + (0 if k % 2 else 1.2); px_, py_ = r_.uniform(-.25, .25) * w, r_.uniform(-.35, .35) * (l - back); al = (x - px_) * math.cos(a) + (y - py_) * math.sin(a); ac = (x - px_) * math.sin(a) - (y - py_) * math.cos(a) + .05 * np.sin(al * r_.uniform(4, 7) + r_.uniform(0, 6)); h += r_.uniform(.012, .024) * np.exp(-(ac / r_.uniform(.024, .042)) ** 2) * np.exp(-(al / r_.uniform(.22, .38)) ** 4)
    h += .010 * (fbm(x, y, .38, 3, seed) + .7); ed_ = np.maximum(np.abs(U_ / w * 2), np.abs(S_ / l * 2 - 1)); h += .012 * np.clip((ed_ - .86) / .14, 0, 1) * np.clip(np.sin(x * 19 + y * 23 + seed), 0, 1); z = z + h + .004
    x, y = x + .055 * fbm(x + 3, y, .55, 2, seed + 1) + .012 * np.sin(y * 7 + seed), y + .055 * fbm(x, y + 5, .55, 2, seed + 2) + .10 * x * (r_.random() - .5); V = np.stack([x, y, z], -1).reshape(-1, 3)
    bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); vs = [bm.verts.new(tuple(map(float, p))) for p in V]
    for j in range(m - 1):
        b_ = any(abs(s[j] - q) < k for q, k in ((.07, .012), (.115, .006), (l - .07, .012), (l - .115, .006)))
        for i in range(n - 1):
            f = bm.faces.new((vs[j * n + i], vs[j * n + i + 1], vs[(j + 1) * n + i + 1], vs[(j + 1) * n + i])); f.material_index = int(b_); f.smooth = True
            for lp, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): lp[uv].uv = (a / n * w, b / m * l)
    o = FB.new_obj(name, bm, [mat, band], smooth=True); q = o.modifiers.new("t", "SOLIDIFY"); q.thickness = .004; q.offset = 1; return o


def fbm(X, Y, size, octaves=5, seed=0, ridged=False):
    """smooth land noise, about -1..1 (ridged: 0..1 with sharp crests); size = metres of the biggest shape"""
    X, Y = np.asarray(X, float), np.asarray(Y, float); tot = np.zeros(np.broadcast(X, Y).shape); amp, a = 1.0, 0.0; T = np.random.default_rng(seed).random((256, 256))
    for o in range(octaves):
        u, v = X / size * 2 ** o + 17.3 * o, Y / size * 2 ** o + 9.1 * o; i, j = np.floor(u).astype(int), np.floor(v).astype(int); f, g = u - i, v - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g); t = lambda a_, b_: T[a_ & 255, b_ & 255]
        n = (t(i, j) * (1 - f) + t(i + 1, j) * f) * (1 - g) + (t(i, j + 1) * (1 - f) + t(i + 1, j + 1) * f) * g; n = 1 - np.abs(2 * n - 1) if ridged else 2 * n - 1; tot += amp * n; a += amp; amp *= .5
    return tot / a


def finish(outb, still, smp, fr, exposure=1.0, log=print):
    """the usual finish, or with CH3_LAYOUT=1 a Workbench picture of the layout"""
    if not LAYOUT: return K.finish(outb, still, smp, fr, exposure, log)
    sc = bpy.context.scene; C.fix_paths(lambda *a: None); sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = exposure; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(outb), compress=True); sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x, sc.render.resolution_y = 960, 540; s = sc.display.shading; s.light = "STUDIO"; s.color_type = "MATERIAL"; s.show_cavity = True; s.show_shadows = False; sc.view_settings.look = "None"; sc.view_settings.exposure = 0; sc.view_settings.view_transform = "Standard"
    for o in bpy.data.objects:
        if any(k in o.name for k in ("haze", "mist", "ACV_light_")): o.hide_render = True
    for f in str(fr or "start,end").split(","):
        n = {"start": 1, "end": sc.frame_end}.get(f) or int(f); sc.frame_set(n); sc.render.filepath = still.replace(".png", f"_layout_{f}.png"); bpy.ops.render.render(write_still=True); log("LAYOUT", sc.render.filepath)
