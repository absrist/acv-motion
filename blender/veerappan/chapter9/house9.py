"""1 small tiled house for Chapters IX and X (Mac, 26 Dec 2026): real roof tiles, a verandah on posts, steps, a door of 2 leaves, shuttered windows. Our own houses, never a copy of a real one.
    H = house("ACV_gh", Matrix, L=11, D=5.4, ...) -> dict(root, shut, open, W) ; W(x, y, z) = place in the world. Front = local -y, the ground at z 0, the front wall at y 0."""
import ch03_common as Q, ch03_yard as Y
from ch03_common import *


def leaf(name, w, h, wood, dark):
    """1 door leaf: 4 boards, 3 battens; its hinge at x 0, it runs to +x, front = -y"""
    n = 4; o = [C.box(name, (w * (i + .5) / n, 0, h / 2), (w / n - .005, .032, h), wood, .004) for i in range(n)] + [C.box(name, (w / 2, .028, z), (w - .04, .028, .11), wood, .004) for z in (h * .14, h * .52, h * .88)]; o += [C.box(name, (w / 2, -.020, z), (w - .03, .012, .10), wood, .004) for z in (h * .30, h * .72)]
    e = bpy.data.objects.new(name + "_hinge", None); C.col().objects.link(e); [setattr(q, "parent", e) for q in o]; return e, o


def house(nm, M, L=11.0, D=5.4, ph=.55, hw=3.15, pit=.72, vd=2.6, door=(0, 1.16, 2.15), wins=((-3.3, .95, 1.15, .95), (3.3, .95, 1.15, .95)), lit=(), wall=None, band=None, wood=None, tile=None, floor=None, posts=4, steps=3, glow=None, chim=None, seed=1, over=.62, hip=False, rail=False):
    before = set(bpy.data.objects); wall = wall or photo_grey(nm + "_wall", "white_plaster_02", "#6e716b", "#a5a89e", (.85, .97), .45, nstr=.25); band = band or photo_grey(nm + "_band", "white_plaster_02", "#383e3c", "#565d59", (.8, .95), .45, nstr=.25)
    wood = wood or Y.grain_wood(nm + "_wood", "#2b2620", "#5e5344", "z", rough=(.5, .75), fine=40, long_=1.6); wx = Y.grain_wood(nm + "_woodx", "#2b2620", "#5e5344", "x", rough=(.5, .75), fine=40, long_=1.6); tile = tile or Y.tile_mat(nm + "_tile"); floor = floor or photo_grey(nm + "_floor", "concrete_floor_worn_001", "#4e524e", "#767b75", (.55, .85), .5, nstr=.3); blk = solid(nm + "_black", "#040505", 1.0)
    xa, xb = -L / 2, L / 2; z0, z1 = ph, ph + hw; dx, dw, dh = door; holes = [(dx - dw / 2, dx + dw / 2, z0 - .01, z0 + dh)] + [(x - w / 2, x + w / 2, z0 + s, z0 + s + h) for x, w, h, s in wins]; zb = z0 + .80
    C.box(nm + "_plinth", (0, (D - vd) / 2, ph / 2 - .25), (L + .16, D + vd + .10, ph + .5 - .02), band, .03); C.box(nm + "_verandahfloor", (0, -vd / 2 - .02, ph - .02), (L + .22, vd + .10, .05), floor, .012)
    Y.wall(nm + "_front", xa, xb, 0, zb, z1, .30, holes, wall); Y.wall(nm + "_frontband", xa, xb, -.010, z0, zb, .31, holes, band); Y.boxes(nm + "_ends", [((x, D / 2, (z0 + z1) / 2), (.30, D, hw)) for x in (xa + .15, xb - .15)] + [((0, D - .15, (z0 + z1) / 2), (L, .30, hw))], wall)
    for s in (-1, 1): Q.quad(f"{nm}_room", [(s * (dw / 2 + .9) + dx, .31, z0), (s * (dw / 2 + .9) + dx, D - .4, z0), (s * (dw / 2 + .9) + dx, D - .4, z1), (s * (dw / 2 + .9) + dx, .31, z1)], [(0, 0), (1, 0), (1, 1), (0, 1)], blk)
    Q.quad(nm + "_room", [(dx - dw / 2 - 1.0, D - .45, z0), (dx + dw / 2 + 1.0, D - .45, z0), (dx + dw / 2 + 1.0, D - .45, z1), (dx - dw / 2 - 1.0, D - .45, z1)], [(0, 0), (1, 0), (1, 1), (0, 1)], blk); C.box(nm + "_ceiling", (0, D / 2, z1 - .03), (L - .4, D - .4, .04), blk); C.box(nm + "_roomfloor", (0, D / 2 + .1, z0 - .02), (L - .6, D - .5, .05), floor); C.box(nm + "_sill", (dx, .10, z0 + .015), (dw + .1, .34, .05), wx, .008)
    # the roof: 2 slopes, or 4 with a hip
    yr = D / 2; ye = -over; rz = z1 + pit * (yr) + .02; run = yr + over; sl = math.hypot(run, pit * run); g = over + .10; hx = run if hip else 0
    if not hip:
        for s in (-1, 1): Y.slope(f"{nm}_roof{s}", (xa - g, yr, rz), (1, 0, 0), (0, s, -pit), L + 2 * g, sl, tile, wx, seed=seed + s); K.mesh(f"{nm}_gable", [(s * (L / 2 - q), y, z) for q in (0, .28) for y, z in ((.02, z1 - .02), (D - .02, z1 - .02), (yr, rz - .10))], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (0, 2, 5, 3)], wall, smooth=False)
        Y.ridge(nm + "_ridge", (xa - g - .04, yr, rz + .02), (xb + g + .04, yr, rz + .02), tile)
        for s in (-1, 1):      # the boards along the gable
            for t in (-1, 1): p0, p1 = Vector((s * (L / 2 + g - .03), yr, rz - .07)), Vector((s * (L / 2 + g - .03), yr + t * run, rz - pit * run - .07)); q = C.box(nm + "_barge", (p0 + p1) / 2, (.045, (p1 - p0).length, .17), wx, .005); q.rotation_euler.x = math.atan2(p1.z - p0.z, p1.y - p0.y) if t > 0 else math.atan2(p0.z - p1.z, p0.y - p1.y)
    else:
        for s in (-1, 1): o = Y.slope(f"{nm}_roof{s}", (xa - over, yr, rz), (1, 0, 0), (0, s, -pit), L + 2 * over, sl, tile, None, seed=seed + s); hipcut(o, xa - over, xb + over, yr, run, 0); o = Y.slope(f"{nm}_roofend{s}", (s * (L / 2 + over - run), ye, rz), (0, 1, 0), (s, 0, -pit), 2 * run, sl, tile, None, seed=seed + 5 + s); hipcut(o, ye, D + over, s * (L / 2 + over - run), run, 1, s)
        e0, e1 = xa - over + run, xb + over - run; Y.ridge(nm + "_ridge", (e0, yr, rz + .03), (e1, yr, rz + .03), tile); [Y.ridge(nm + "_hipridge", (e, yr, rz + .03), (e + s * run, yr + t * run, rz - pit * run + .04), tile, .11) for e, s in ((e0, -1), (e1, 1)) for t in (-1, 1)]; C.box(nm + "_soffit", (0, yr, z1 - .02), (L + 2 * over - .25, D + 2 * over - .25, .03), wx)
    # the verandah: a lean-to on posts
    if vd:
        zt, zl = z1 - .18, z1 - .18 - (vd + .45) * .33; skl = math.hypot(vd + .45, zt - zl); Y.slope(nm + "_skirt", (xa - .30, -.01, zt), (1, 0, 0), (0, -1, -.33), L + .60, skl, tile, wx, seed=seed + 9); zp = zt - .33 * (vd - .12) - .07; C.box(nm + "_beam", (0, -vd + .12, zp - .06), (L + .3, .13, .15), wx, .01); C.box(nm + "_fascia", (0, -vd - .42, zl - .05), (L + .56, .03, .13), wx, .005)
        px = [xa + .12 + (L - .24) * i / (posts - 1) for i in range(posts)] if not isinstance(posts, (list, tuple)) else posts
        for x in px: C.box(nm + "_post", (x, -vd + .12, (ph + zp - .13) / 2), (.13, .13, zp - .13 - ph), wood, .012); C.box(nm + "_postfoot", (x, -vd + .12, ph + .09), (.24, .24, .18), band, .02); [setattr(q := C.box(nm + "_brace", (x + s * .22, -vd + .12, zp - .36), (.60, .07, .08), wx, .008), "rotation_euler", (0, -s * math.radians(48), 0)) for s in (-1, 1)]
        for i in range(max(4, int(L / .8))): x = xa + .1 + (L - .2) * i / (max(4, int(L / .8)) - 1); q = C.box(nm + "_rafter", (x, -vd / 2 - .15, (zt + zl) / 2 - .085), (.07, vd + .35, .08), wood, .006); q.rotation_euler.x = math.atan(.33)
        if rail:
            for a, b in zip(px[:-1], px[1:]):
                if a < dx < b: continue
                C.box(nm + "_rail", ((a + b) / 2, -vd + .12, ph + .82), (b - a, .07, .07), wx, .008); [C.box(nm + "_baluster", (a + (b - a) * (i + 1) / 9, -vd + .12, ph + .42), (.035, .035, .78), wood, .004) for i in range(8)]
    for i in range(steps): h = ph * (steps - i) / (steps + 1); C.box(nm + "_step", (dx, -vd - .08 - .30 * (i + .5), h / 2 - .15), (1.9 + .12 * i, .32, h + .30), floor, .018)
    # frames, shutters, lit windows
    def frame(x, w, h, zf, t=.09): [C.box(nm + "_frame", (x + s * (w / 2 - t / 2 + .02), .03, zf + h / 2), (t, .16, h + .04), wood, .008) for s in (-1, 1)]; C.box(nm + "_frame", (x, .03, zf + h - t / 2 + .02), (w + .06, .16, t), wx, .008)
    frame(dx, dw, dh, z0)
    for i, (x, w, h, s) in enumerate(wins):
        frame(x, w, h, z0 + s, .07); C.box(nm + "_winsill", (x, -.03, z0 + s - .03), (w + .16, .22, .06), wx, .008)
        if i in lit: Q.quad("ACV_lantern_" + nm + "pane", [(x - w / 2, .20, z0 + s), (x + w / 2, .20, z0 + s), (x + w / 2, .20, z0 + s + h), (x - w / 2, .20, z0 + s + h)], [(0, 0), (1, 0), (1, 1), (0, 1)], glow); [C.cyl(nm + "_bar", (x - w / 2 + w * (k + 1) / 7, .06, z0 + s), (x - w / 2 + w * (k + 1) / 7, .06, z0 + s + h), .010, blk, 8) for k in range(6)]; [C.box(nm + "_shutter", (x + sg * (w / 2 + w * .23), -.045, z0 + s + h / 2), (w * .46, .03, h - .02), wood, .005) for sg in (-1, 1)]
        else:
            for sg in (-1, 1): C.box(nm + "_shutter", (x + sg * w * .235, .05, z0 + s + h / 2), (w * .45, .03, h - .09), wood, .005); [C.box(nm + "_shutterbar", (x + sg * w * .235, .028, z0 + s + h * q), (w * .43, .02, .07), wx, .004) for q in (.2, .8)]
    # the door twice: shut and open
    sets = {}
    for k, an in (("shut", (0, 180)), ("open", (100, 78))):
        obs = []
        for s, a in ((-1, an[0]), (1, an[1])): e, o = leaf(f"{nm}_door{k}{s}", dw / 2 - .035, dh - .10, wood, blk); e.location = (dx + s * (dw / 2 - .03), .11, z0 + .035); e.rotation_euler.z = math.radians(a); obs += o
        sets[k] = obs
    if chim: x, y, hc = chim; C.box(nm + "_chimney", (x, y, z1 + hc / 2), (.62, .62, hc + 1.4), wall, .02); C.box(nm + "_chimneycap", (x, y, z1 + hc + .72), (.80, .80, .10), band, .015); sets["chim"] = (x, y, z1 + hc + .8)
    root = bpy.data.objects.new(nm + "_root", None); C.col().objects.link(root)
    for o in set(bpy.data.objects) - before - {root}:
        if o.parent is None: o.parent = root
    root.matrix_world = M; bpy.context.view_layer.update(); return dict(root=root, W=lambda a, b, c: tuple(M @ Vector((a, b, c))), rz=rz, **sets)


def hipcut(o, a0, a1, r, run, ax, s=0):
    """cuts a slope to its hip: keeps the part between the 2 diagonals"""
    import bmesh as bm_; me = o.data; b = bm_.new(); b.from_mesh(me)
    if ax == 0: cuts = [((a0, r - run, 0), (-1, 1, 0)), ((a0, r + run, 0), (-1, -1, 0)), ((a1, r - run, 0), (1, 1, 0)), ((a1, r + run, 0), (1, -1, 0))]; c_ = sum((v.co.y for v in b.verts), 0) / len(b.verts); cuts = [cuts[0], cuts[2]] if c_ < r else [cuts[1], cuts[3]]
    else: cuts = [((r + s * run, a0, 0), (-s, -1, 0)), ((r + s * run, a1, 0), (-s, 1, 0))]
    for co, no in cuts: bm_.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=co, plane_no=no, clear_outer=True)
    b.to_mesh(me); b.free(); me.update()


def ground_mix(mat, name, dark=.34):
    """the point attribute `name` (0..1) lifts a ground material from dark to its own colour: a road, a yard"""
    N, L_ = mat.node_tree.nodes, mat.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); src = B.inputs["Base Color"].links[0].from_socket; at = N.new("ShaderNodeAttribute"); at.attribute_name = name; q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; q.blend_type = "MULTIPLY"; q.inputs[7].default_value = (dark, dark * 1.02, dark * .98, 1); iv = N.new("ShaderNodeMath"); iv.operation = "SUBTRACT"; iv.inputs[0].default_value = 1; L_.new(at.outputs["Fac"], iv.inputs[1]); L_.new(iv.outputs[0], q.inputs[0]); L_.new(src, q.inputs[6]); L_.new(q.outputs[2], B.inputs["Base Color"])


def set_attr(o, name, fn):
    n = len(o.data.vertices); co = np.empty(n * 3, np.float32); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3); a = o.data.attributes.new(name, "FLOAT", "POINT"); a.data.foreach_set("value", np.clip(fn(co[:, 0], co[:, 1]), 0, 1).astype(np.float32))


def toggle(objs, spans, frames):
    """objs are seen only in the frame spans [(first, last)]"""
    for o in objs:
        for f in sorted({1} | {a for a, b in spans} | {b + 1 for a, b in spans}): o.hide_render = not any(a <= f <= b for a, b in spans); o.keyframe_insert("hide_render", frame=f)
