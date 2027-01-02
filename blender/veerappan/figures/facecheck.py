"""No faces (user, 2 Jan 2027, 18:05: "No faces please, somehow cover them."): also no dark outline of a nose and a chin from the side. This measures it.
  import facecheck as FC
  FC.check()                    after the camera stands: renders only our people for a second and prints for each one how much of the front half of his head the camera sees. Under 8 % of the head = clean; over 8 % = a cheek; over 20 % = a profile. Nothing else hides them here (no trees, no walls), so a man who is hidden by a trunk can be listed although nobody sees him
  FC.away(root, cam_location)   the turn (degrees to his left) that brings the back of his head exactly to the camera
  FC.turn_baked(obj, deg, nod)  turns the head of a walker whose steps are baked into shape keys already
Alone, for a finished scene:  blender -b X.blend -y --python facecheck.py -- <first> <last> <step> [name to leave out]"""
import bpy, os, sys, math, tempfile
import numpy as np
from mathutils import Vector


def top(o):
    while o.parent and o.parent.type == "EMPTY": o = o.parent
    return o


def check(pct=50, log=print, frame=None, keep=None, skip=()):
    sc = bpy.context.scene; vl = bpy.context.view_layer; r = sc.render; who = {}
    if frame is not None: sc.frame_set(frame)
    for o in sc.objects:
        if o.type == "MESH" and not o.hide_render and "noface" in o.data.attributes and not any(k in o.name for k in skip): who.setdefault(top(o).name, []).append(o)
    names = sorted(who); idx = {n: i + 1 for i, n in enumerate(names)}
    if not names: log("[faces] nobody here"); return []
    m = bpy.data.materials.get("ACV_facecheck") or bpy.data.materials.new("ACV_facecheck"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); out = N.new("ShaderNodeOutputMaterial"); em = N.new("ShaderNodeEmission"); cc = N.new("ShaderNodeCombineColor"); at = N.new("ShaderNodeAttribute"); at.attribute_name = "noface"; oi = N.new("ShaderNodeObjectInfo"); dv = N.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = 255; tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); gt = N.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = .842
    L.new(at.outputs["Fac"], cc.inputs[0]); L.new(oi.outputs["Object Index"], dv.inputs[0]); L.new(dv.outputs[0], cc.inputs[1]); L.new(tc.outputs["Object"], sp.inputs[0]); L.new(sp.outputs[2], gt.inputs[0]); L.new(gt.outputs[0], cc.inputs[2]); L.new(cc.outputs[0], em.inputs[0]); L.new(em.outputs[0], out.inputs[0])
    hid = {o: o.hide_render for o in sc.objects}; pi = {}; pre = ("ACV_towel", "ACV_cover")
    for o in sc.objects:
        t = top(o).name; ok = o.type == "MESH" and not o.hide_render and (t in idx or o.name.startswith(pre)); o.hide_render = not ok
        if ok: pi[o] = o.pass_index; o.pass_index = idx.get(t, 0) if "noface" in o.data.attributes else 0
    old = (vl.material_override, r.engine, sc.cycles.samples, sc.cycles.use_denoising, r.resolution_percentage, sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure, sc.view_settings.gamma, r.filepath, r.use_motion_blur, sc.camera.data.dof.use_dof, r.film_transparent, sc.world, sc.cycles.pixel_filter_type, r.image_settings.color_depth, r.use_compositing, sc.cycles.use_adaptive_sampling, sc.cycles.device)
    vl.material_override = m; sc.cycles.samples = 1; sc.cycles.use_denoising = False; r.resolution_percentage = pct; sc.view_settings.view_transform = "Raw"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0; sc.view_settings.gamma = 1; r.use_motion_blur = False; sc.camera.data.dof.use_dof = False; sc.world = None; sc.cycles.pixel_filter_type = "BOX"; r.image_settings.color_depth = "8"; r.use_compositing = False; sc.cycles.use_adaptive_sampling = False; p = os.path.join(tempfile.gettempdir(), "facecheck_%d.png" % os.getpid()); r.filepath = p
    bpy.ops.render.render(write_still=True)
    (vl.material_override, r.engine, sc.cycles.samples, sc.cycles.use_denoising, r.resolution_percentage, sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure, sc.view_settings.gamma, r.filepath, r.use_motion_blur, sc.camera.data.dof.use_dof, r.film_transparent, sc.world, sc.cycles.pixel_filter_type, r.image_settings.color_depth, r.use_compositing, sc.cycles.use_adaptive_sampling, sc.cycles.device) = old
    for o, h in hid.items(): o.hide_render = h
    for o, k in pi.items(): o.pass_index = k
    im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1]; bpy.data.images.remove(im); os.remove(p); G = np.rint(a[..., 1] * 255).astype(int); res = []
    for n in names:
        me = G == idx[n]; hd = me & (a[..., 2] > .5); fc = me & (a[..., 0] > .5); nh, nf = int(hd.sum()), int(fc.sum())
        if not (me.any()): continue
        ys, xs = np.nonzero(fc | hd) if (fc | hd).any() else np.nonzero(me); k = 100 / pct; sh = nf / max(nh, 1); res.append((n, sh, int(nf * k * k), (int(xs.min() * k), int(ys.min() * k), int(xs.max() * k), int(ys.max() * k)))); word = "clean" if sh < .08 or nf * k * k < 30 else "a cheek" if sh < .20 else "PROFILE"
        if keep is None or word != "clean": log("[faces]%s %-22s %4.0f %% of the head, %6d px, head at %s  %s" % ("" if frame is None else " %4d" % frame, n, sh * 100, nf * k * k, res[-1][3], word))
    return res


def away(root, cam, deg=0.0):
    """degrees to his left, so that we look at the back of his head exactly; deg = more than that"""
    b = root.matrix_world; f = (b.to_3x3() @ Vector((0, 1, 0))); v = b.translation - Vector(cam); t = math.degrees(math.atan2(f.x * v.y - f.y * v.x, f.x * v.x + f.y * v.y)); return t + math.copysign(deg, t)


def palms(me, R, N, log=print):
    """True for the folded hands before the face (elder-namaste): everything that hangs together with the palms, going up, without crossing the gap to the face"""
    z, y = R[:, 2], R[:, 1] - N[1]; n = len(R); _, ix = np.unique(np.round(R * 20000).astype(np.int64), axis=0, return_inverse=True); ix = ix.ravel(); e = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", e); e = ix[e.reshape(-1, 2)]; best = None
    for gap in (.030, .040, .048, .056, .062, .068, .074):      # the further out the cut, the surer the hands are alone
        c = (z > .76) & (y > gap) & (np.abs(R[:, 0] - N[0]) < .10); m = np.zeros(ix.max() + 1, bool); m[ix[c]] = True; k = e[m[e[:, 0]] & m[e[:, 1]]]; lab = np.arange(len(m))
        for _ in range(600):
            a = np.minimum(lab[k[:, 0]], lab[k[:, 1]]); new = lab.copy(); np.minimum.at(new, k[:, 0], a); np.minimum.at(new, k[:, 1], a); new = new[new]
            if (new == lab).all(): break
            lab = new
        sd = np.unique(lab[ix[c & (z < .80) & (y > .085)]]); on = np.isin(lab[ix], sd) & c
        if not on.any(): continue
        if (on & (z > .925)).sum() == 0: best = on; log("[palms] hands alone from gap %.3f: %d points, up to z %.3f" % (gap, on.sum(), z[on].max())); break
    return best if best is not None else np.zeros(n, bool)


def turn_baked(o, deg, nod=0.0, mirror=False, rad=(.128, .104), hands=False):
    """o = the body mesh of a walker (absolute shape keys, one for each pose of the step). Turns the head in all of them about the neck; the same shape of turn as people3d.head_turn. rad: smaller (.094, .084) when hands are folded before the face, or the fingertips bend with the head"""
    E = lambda p, q, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - p) / (q - p), 0, 1)); me = o.data; n = len(me.vertices); s = -1 if mirror else 1; B = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", B); B = B.reshape(-1, 3).astype(np.float64); HN = palms(me, B, [B[B[:, 2] > .955][:, 0].mean(), B[B[:, 2] > .955][:, 1].mean() - .01]) if hands else np.zeros(n, bool)
    def one(a, R):
        tp = R[R[:, 2] > .955]; N0 = np.array([tp[:, 0].mean(), tp[:, 1].mean() - .01, .845]); h = E(.812, .868, R[:, 2]) * E(rad[0], rad[1], np.hypot(R[:, 0] - N0[0], R[:, 1] - N0[1])) * ~((R[:, 1] - N0[1] > .070) & (R[:, 2] < .880)) * ~HN; tk = a[R[:, 2] > .955]; N = np.array([tk[:, 0].mean(), tk[:, 1].mean() - .01, .845 + tk[:, 2].mean() - tp[:, 2].mean()]); a = a.copy()
        for ax, d in (("x", -nod), ("z", deg * s)):
            if not d: continue
            t = np.radians(d) * h; q = a - N; c, k = np.cos(t), np.sin(t); i, j = {"x": (1, 2), "z": (0, 1)}[ax]; a[:, i], a[:, j] = N[i] + q[:, i] * c - q[:, j] * k, N[j] + q[:, i] * k + q[:, j] * c
        return a
    K = me.shape_keys
    for kb in (K.key_blocks if K else []): a = np.empty(n * 3, np.float32); kb.data.foreach_get("co", a); kb.data.foreach_set("co", one(a.reshape(-1, 3).astype(np.float64), B).astype(np.float32).ravel())
    me.vertices.foreach_set("co", one(B, B).astype(np.float32).ravel()); me.update()


def smooth_baked(o, near=None):
    """a figure of a finished scene (baked steps or not): the front of the head gets plain, without nose, chin and glasses, as people3d.no_face(FACE="smooth") does it. Before turn_baked"""
    me = o.data; n = len(me.vertices); B = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", B); B = B.reshape(-1, 3).astype(np.float64); tp = B[(B[:, 2] > .955) & ((np.hypot(B[:, 0] - near[0], B[:, 1] - near[1]) < .10) if near else True)]; hx, hy = tp[:, 0].mean(), tp[:, 1].mean(); hd = (B[:, 2] > .838) & (np.abs(B[:, 0] - hx) < .075) & (np.abs(B[:, 1] - hy) < .11); back = B[hd & (B[:, 2] > .92), 1].min(); front = B[hd & (B[:, 2] > .93), 1].max(); cy = (back + front) / 2
    c = np.array([hx, cy, .915]); r = np.array([.046, (front - back) / 2 + .002, .080]); d = (B - c) / r; ln = np.linalg.norm(d, axis=1) + 1e-6; on = c + d / ln[:, None] * r; w = np.clip((B[:, 1] - cy - .004) / .014, 0, 1) * np.clip((B[:, 2] - .842) / .010, 0, 1) * np.clip((.985 - B[:, 2]) / .02, 0, 1) * hd * (ln < 1.9); D = (on - B) * w[:, None]; K = me.shape_keys
    for kb in (K.key_blocks if K else []): a = np.empty(n * 3, np.float32); kb.data.foreach_get("co", a); kb.data.foreach_set("co", (a.reshape(-1, 3) + D).astype(np.float32).ravel())
    me.vertices.foreach_set("co", (B + D).astype(np.float32).ravel()); me.update()


if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]; cp = bpy.context.preferences.addons["cycles"].preferences; cp.compute_device_type = "OPTIX"; cp.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in cp.devices]; bpy.context.scene.cycles.device = "GPU"; W = {}
    for f in range(int(A[0]), int(A[1]) + 1, int(A[2])):
        for n, sh, px, bx in check(50, log=lambda *a: None, frame=f, skip=tuple(A[3:])):
            if px >= 30: W.setdefault(n, []).append((sh, f, px, bx))
    for n, v in sorted(W.items()): w = max(v); print("[faces] %-24s worst %3.0f %% at picture %d (%d px, head %s); over 8 %%: %s" % (n, w[0] * 100, w[1], w[2], w[3], " ".join("%d:%.0f" % (f, s * 100) for s, f, p, b in sorted(v, key=lambda q: q[1]) if s >= .08)), flush=True)
    print("[faces] done", os.path.basename(bpy.data.filepath), flush=True)
