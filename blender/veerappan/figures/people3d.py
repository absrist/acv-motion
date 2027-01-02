"""The detailed people (PC, 25 Dec 2026): ChatGPT picture from behind -> TRELLIS.2 -> .glb -> here. No faces: they are only ever seen from behind.
    import people3d as PP
    f = PP.person("ACV_man", "elder-white-dhoti", height=1.70)        an empty with the model under it: feet on z = 0, walks along +Y
    PP.look(f, "gold")                                                 looks: gold, red, teal, pale, guard
    PP.rifle(f)                                                        the old rifle on the right shoulder, with its sling"""
import bpy, os, math, random
import numpy as np, sys
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import clean_folds_v1 as CF
LIB = os.environ.get("ACV_PEOPLE", "S:/ACViO/Assets/_Channel Assets/Library/06 3D/People from behind (ChatGPT + TRELLIS, ours)")
LOOKS = {  # colour, how much of it, light of the cloth, glow at the edges, how far down it goes (share left at the feet)
    "gold": ((1.0, .57, .22), .84, .90, .06, .72), "red": ((.50, .026, .020), .92, .82, .08, .40), "red_bright": ((.66, .040, .028), .94, 1.25, .20, .55), "teal": ((.14, .56, .47), .90, 1.0, .10, .50),
    "white": ((.93, .92, .88), .55, 1.35, .03, .95), "pale": ((.70, .68, .60), .78, .60, .0, .85), "guard": ((.36, .42, .38), .60, .95, .0, .9)}
CLOTH = {"elder-white-dhoti": (.16, .34), "elder-namaste": (.16, .34), "elder-yoga": (.16, .34), "elder-kneeling": (.16, .34), "man-lungi": (.14, .26), "man-trousers": (.13, .24), "man-dhoti": (.14, .28), "leader-olive": (.022, .055), "leader-tall": (.022, .055), "gang-blanket": (.012, .03), "gang-lungi": (.012, .03), "leader-tall-sitting": (.022, .055), "gang-rifle-sitting": (.012, .03), "man-lungi-sitting": (.012, .03)}      # how light the cloth is in each model's own picture (from .. to)
WHITE = ("elder-white-dhoti", "elder-namaste", "elder-yoga", "elder-kneeling")
SEATED = {"elder-yoga": 1.87}          # he sits: his own height is only 1 / 1.87 of him standing, so his head is that much bigger in the model
SIT = {"leader-tall-sitting": dict(k=1.40, head=1.0), "gang-rifle-sitting": dict(k=1.36, head=.976, near=(0.0, -.128)), "man-lungi-sitting": dict(k=1.38, head=1.0)}      # men on a bench (27 Dec 2026), see seat3d.py: k = his height standing / sitting, so that head and shoulders lie where they lie in the standing models; head = top of his head as a share of the whole model (a rifle can stand higher)
PLAIN_STRAPS = ("leader-tall", "leader-tall-sitting")
BLACK_HAIR = ("leader-tall", "leader-tall-sitting")
_mesh = {}
DRY = os.environ.get("ACV_DRY", "0") == "1"      # 2 Jan 2027: True in scenes without rain: with the wet hair of the opening his head shone like plastic in the sun
AS_IS = ()          # models that already walk along +Y
FACE = os.environ.get("ACV_FACE", "smooth")      # 2 Jan 2027, 18:05, user: "No faces please, somehow cover them." smooth = no nose, no chin, no glasses, and every head turned away (facecheck.py measures it); the black outline of 27 Dec is only for the finished ambulance scenes. 27 Dec 2026, 18:19, user: "Or just show the face structure in silhouette, as all I see some rounded face." outline = forehead, nose and chin keep their shape and are pure black; smooth = the plain round front of the scenes before that


def no_face(me, near=None):
    """TRELLIS invents a face on the side the picture didn't show. Nobody sees it: the front of the head is only a black outline (FACE = "outline"), or a plain, smooth shape ("smooth")"""
    n = len(me.vertices); a = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", a); a = a.reshape(-1, 3); top = a[(a[:, 2] > .955) & ((np.hypot(a[:, 0] - near[0], a[:, 1] - near[1]) < .10) if near else True)]; hx, hy = float(top[:, 0].mean()), float(top[:, 1].mean()); hd = (a[:, 2] > .838) & (np.abs(a[:, 0] - hx) < .075) & (np.abs(a[:, 1] - hy) < .11); back = float(a[hd & (a[:, 2] > .92), 1].min()); front = float(a[hd & (a[:, 2] > .93), 1].max()); cy = (back + front) / 2
    c = np.array([hx, cy, .915], np.float32); r = np.array([.046, (front - back) / 2 + .002, .080], np.float32); d = (a - c) / r; ln = np.linalg.norm(d, axis=1) + 1e-6; on = c + d / ln[:, None] * r; w = np.clip((a[:, 1] - cy - .004) / .014, 0, 1) * np.clip((a[:, 2] - .842) / .010, 0, 1) * np.clip((.985 - a[:, 2]) / .02, 0, 1) * hd * (ln < 1.9); a += (on - a) * w[:, None] if FACE == "smooth" else 0; me.vertices.foreach_set("co", a.ravel()); at = me.attributes.get("noface") or me.attributes.new("noface", "FLOAT", "POINT"); at.data.foreach_set("value", w.astype(np.float32)); me.update()


def load(kind):
    """1 mesh for each model, used again for every copy"""
    if kind in _mesh: return _mesh[kind]
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(LIB, kind + ".glb")); new = [o for o in bpy.data.objects if o not in old]; ms = [o for o in new if o.type == "MESH"]
    for o in ms: mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix.Identity(4); o.data.transform(mw)
    if len(ms) > 1:
        with bpy.context.temp_override(active_object=ms[0], object=ms[0], selected_objects=ms, selected_editable_objects=ms): bpy.ops.object.join()
    o = ms[0]; me = o.data
    for x in new:
        if x is not o and x.name in bpy.data.objects: bpy.data.objects.remove(x)
    n = len(me.vertices); a = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", a); a = a.reshape(-1, 3); me.transform(Matrix.Translation((-(a[:, 0].min() + a[:, 0].max()) / 2, -(a[:, 1].min() + a[:, 1].max()) / 2, -a[:, 2].min()))); h = float(a[:, 2].max() - a[:, 2].min())
    if kind != "rifle":
        me.transform(Matrix.Scale(1 / h, 4)); me.transform(Matrix.Rotation(math.pi, 4, "Z")) if kind not in AS_IS else None      # the model looks at us: turn it, so it walks away along +Y
        if kind in SIT: s_ = SIT[kind]; me.transform(Matrix.Scale(1 / s_["head"], 4)); me.transform(Matrix.Translation((0, 0, 1)) @ Matrix.Scale(1 / s_["k"], 4) @ Matrix.Translation((0, 0, -1))); no_face(me, s_.get("near"))
        elif kind in SEATED: k_ = SEATED[kind]; me.transform(Matrix.Translation((0, 0, 1)) @ Matrix.Scale(1 / k_, 4) @ Matrix.Translation((0, 0, -1))); no_face(me); me.transform(Matrix.Translation((0, 0, 1)) @ Matrix.Scale(k_, 4) @ Matrix.Translation((0, 0, -1)))
        elif kind == "elder-kneeling":      # his face is on the ground; his hair goes as dark as on the other models
            q = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", q); q = q.reshape(-1, 3); d = np.linalg.norm((q - np.array([0, .577, .347])) / np.array([.21, .20, .215]), axis=1); at = me.attributes.get("noface") or me.attributes.new("noface", "FLOAT", "POINT"); at.data.foreach_set("value", np.clip((1.06 - d) / .10, 0, 1).astype(np.float32))
        else: no_face(me)
        if kind == "elder-namaste":      # his fingertips are as high as his chin: they are no face
            q = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", q); q = q.reshape(-1, 3); at = me.attributes["noface"]; w = np.empty(n, np.float32); at.data.foreach_get("value", w); w[(q[:, 1] > float(q[q[:, 2] > .955, 1].mean()) + .066) & (q[:, 2] < .878)] = 0; at.data.foreach_set("value", w)
    else: me.transform(Matrix.Rotation(math.pi, 4, "Z"))      # muzzle to -X
    for p in me.polygons: p.use_smooth = True
    me.name = "PPL_" + kind; bpy.data.objects.remove(o); _mesh[kind] = me; return me


def person(name, kind, height=1.70, mirror=False, coll=None):
    root = bpy.data.objects.new(name, None); root.empty_display_size = .2; (coll or bpy.context.scene.collection).objects.link(root); o = bpy.data.objects.new(name + "_body", load(kind)); (coll or bpy.context.scene.collection).objects.link(o); o.parent = root; o.scale = (-height if mirror else height, height, height); root["height"] = height; root["mirror"] = mirror; root["kind"] = kind; return root


def head_turn(root, turn=0.0, nod=0.0):
    """a STANDING man's head is turned for good: turn = degrees to his left (seen from above), nod = degrees down. Hands and rifle beside the head stay where they are. For men who sit: seat3d.man(turn=)"""
    o = root.children[0]; me = o.data.copy(); me.name = o.data.name + "_head"; o.data = me; n = len(me.vertices); a = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", a); a = a.reshape(-1, 3); s = -1 if root["mirror"] else 1; top = a[a[:, 2] > .955]; N = np.array([float(top[:, 0].mean()), float(top[:, 1].mean()) - .01, .845]); E = lambda p, q, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - p) / (q - p), 0, 1)); h = E(.812, .868, a[:, 2]) * E(.128, .104, np.hypot(a[:, 0] - N[0], a[:, 1] - N[1])) * ~((a[:, 1] - N[1] > .076) & (a[:, 2] < .878))      # palms in front of the chin stay out of it
    for ax, deg in (("x", -nod), ("z", turn * s)):
        t = np.radians(deg) * h; q = a - N; c, k = np.cos(t), np.sin(t); i, j = {"x": (1, 2), "z": (0, 1)}[ax]; a = a.copy(); a[:, i], a[:, j] = N[i] + q[:, i] * c - q[:, j] * k, N[j] + q[:, i] * k + q[:, j] * c
    me.vertices.foreach_set("co", a.astype(np.float32).ravel()); me.update()


def look(root, name, amount=None):
    """keeps the cloth's own light and shade and swaps its colour: folds, seams, checks and mud stay. The colour is strongest at the shoulders"""
    col, mix, gain, edge, feet = LOOKS[name]; mix = amount or mix
    for o in root.children:
        for sl in o.material_slots:
            m = sl.material.copy(); m.name = f"PPL_{name}_{root.name}_{o.name[-5:]}"; sl.link = "OBJECT"; sl.material = m; N, L = m.node_tree.nodes, m.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); bc = B.inputs["Base Color"]; bw = N.new("ShaderNodeRGBToBW")
            src = bc.links[0].from_socket if bc.links else None
            if src: fa = N.new("ShaderNodeAttribute"); fa.attribute_name = "noface"; pl = N.new("ShaderNodeMix"); pl.data_type = "RGBA"; L.new(fa.outputs["Fac"], pl.inputs[0]); L.new(src, pl.inputs[6]); pl.inputs[7].default_value = (.045, .028, .020, 1) if FACE == "smooth" else (.003, .003, .003, 1); src = pl.outputs[2]
            if src and root["kind"] in PLAIN_STRAPS: hs = N.new("ShaderNodeSeparateColor"); hs.mode = "HSV"; L.new(src, hs.inputs[0]); s1 = N.new("ShaderNodeMapRange"); s1.inputs[1].default_value = .20; s1.inputs[2].default_value = .34; s1.inputs[3].default_value = 1; s1.inputs[4].default_value = 0; L.new(hs.outputs[1], s1.inputs[0]); v1 = N.new("ShaderNodeMapRange"); v1.inputs[1].default_value = .07; v1.inputs[2].default_value = .14; L.new(hs.outputs[2], v1.inputs[0]); wm = N.new("ShaderNodeMath"); wm.operation = "MULTIPLY"; L.new(s1.outputs[0], wm.inputs[0]); L.new(v1.outputs[0], wm.inputs[1]); fx = N.new("ShaderNodeMix"); fx.data_type = "RGBA"; L.new(wm.outputs[0], fx.inputs[0]); L.new(src, fx.inputs[6]); fx.inputs[7].default_value = (.062, .055, .030, 1); src = fx.outputs[2]      # TRELLIS left the shoulder straps white: they get the shirt's olive
            if src: L.new(src, bw.inputs[0])
            else: bw.inputs[0].default_value = bc.default_value
            tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0]); hr = N.new("ShaderNodeMapRange"); hr.inputs[1].default_value = .12; hr.inputs[2].default_value = .66; hr.inputs[3].default_value = feet; hr.inputs[4].default_value = 1; hr.interpolation_type = "SMOOTHSTEP"; L.new(sp.outputs[2], hr.inputs[0])
            t = N.new("ShaderNodeMix"); t.data_type = "RGBA"; t.blend_type = "MULTIPLY"; t.inputs[0].default_value = 1; t.inputs[7].default_value = (*col, 1); L.new(bw.outputs[0], t.inputs[6]); g = N.new("ShaderNodeMix"); g.data_type = "RGBA"; g.blend_type = "MULTIPLY"; g.inputs[0].default_value = 1; g.clamp_result = False; L.new(t.outputs[2], g.inputs[6]); g.inputs[7].default_value = (gain * (3.4 if name.startswith(("red", "teal")) else 1),) * 3 + (1,)
            gy = N.new("ShaderNodeMix"); gy.data_type = "RGBA"; gy.inputs[0].default_value = .30 if name != "guard" else .62; L.new(src, gy.inputs[6]) if src else None; L.new(bw.outputs[0], gy.inputs[7]); dk = N.new("ShaderNodeMix"); dk.data_type = "RGBA"; dk.blend_type = "MULTIPLY"; dk.inputs[0].default_value = 1; L.new(gy.outputs[2], dk.inputs[6]); dk.inputs[7].default_value = (.70, .70, .70, 1) if name != "guard" else (.95, .95, .95, 1)
            cl = N.new("ShaderNodeMapRange"); lo, hi = CLOTH[root["kind"]]; cl.inputs[1].default_value = lo; cl.inputs[2].default_value = hi; cl.interpolation_type = "SMOOTHSTEP"; L.new(bw.outputs[0], cl.inputs[0]); hc = N.new("ShaderNodeMath"); hc.operation = "MULTIPLY"; L.new(hr.outputs[0], hc.inputs[0]); cm = cl.outputs[0]
            if src and root["kind"] in WHITE: hv = N.new("ShaderNodeSeparateColor"); hv.mode = "HSV"; L.new(src, hv.inputs[0]); lo_s = N.new("ShaderNodeMapRange"); lo_s.inputs[1].default_value = .22; lo_s.inputs[2].default_value = .36; lo_s.inputs[3].default_value = 1; lo_s.inputs[4].default_value = 0; L.new(hv.outputs[1], lo_s.inputs[0]); lum = N.new("ShaderNodeMapRange"); lum.inputs[1].default_value = .035; lum.inputs[2].default_value = .07; L.new(bw.outputs[0], lum.inputs[0]); an = N.new("ShaderNodeMath"); an.operation = "MULTIPLY"; L.new(lo_s.outputs[0], an.inputs[0]); L.new(lum.outputs[0], an.inputs[1]); mxm = N.new("ShaderNodeMath"); mxm.operation = "MAXIMUM"; L.new(an.outputs[0], mxm.inputs[0]); L.new(cm, mxm.inputs[1]); ng = N.new("ShaderNodeMapRange"); ng.inputs[1].default_value = .80; ng.inputs[2].default_value = .84; ng.inputs[3].default_value = 1; ng.inputs[4].default_value = 0; L.new(sp.outputs[2], ng.inputs[0]); nk = N.new("ShaderNodeMath"); nk.operation = "MULTIPLY"; L.new(mxm.outputs[0], nk.inputs[0]); L.new(ng.outputs[0], nk.inputs[1]); bk = N.new("ShaderNodeMath"); bk.operation = "MAXIMUM"; L.new(nk.outputs[0], bk.inputs[0]); L.new(cm, bk.inputs[1]); cm = bk.outputs[0]      # shaded white cloth is still cloth: white has no colour of its own, skin has; not above the collar (grey hair)
            L.new(cm, hc.inputs[1])      # hair and skin are darker than the cloth: they keep their own colour
            f = N.new("ShaderNodeMath"); f.operation = "MULTIPLY"; f.inputs[1].default_value = mix; L.new(hc.outputs[0], f.inputs[0]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(f.outputs[0], mx.inputs[0]); L.new(dk.outputs[2], mx.inputs[6]); L.new(g.outputs[2], mx.inputs[7]); out = mx.outputs[2]
            if src and root["kind"] in BLACK_HAIR: kv = N.new("ShaderNodeSeparateColor"); kv.mode = "HSV"; L.new(src, kv.inputs[0]); k1 = N.new("ShaderNodeMapRange"); k1.inputs[1].default_value = .10; k1.inputs[2].default_value = .16; k1.inputs[3].default_value = 1; k1.inputs[4].default_value = 0; L.new(kv.outputs[2], k1.inputs[0]); k2 = N.new("ShaderNodeMapRange"); k2.inputs[1].default_value = .838; k2.inputs[2].default_value = .850; L.new(sp.outputs[2], k2.inputs[0]); km = N.new("ShaderNodeMath"); km.operation = "MULTIPLY"; L.new(k1.outputs[0], km.inputs[0]); L.new(k2.outputs[0], km.inputs[1]); hb = N.new("ShaderNodeMix"); hb.data_type = "RGBA"; L.new(km.outputs[0], hb.inputs[0]); L.new(out, hb.inputs[6]); hb.inputs[7].default_value = (.0100, .0100, .0108, 1); out = hb.outputs[2]; iv = N.new("ShaderNodeMath"); iv.operation = "SUBTRACT"; iv.inputs[0].default_value = 1; L.new(km.outputs[0], iv.inputs[1]); fh = N.new("ShaderNodeMath"); fh.operation = "MULTIPLY"; L.new(f.outputs[0], fh.inputs[0]); L.new(iv.outputs[0], fh.inputs[1]); f = fh      # his hair stays black: no colour and no edge glow on it
            if src and FACE != "smooth":      # nothing in the face may catch light: no eyes, no lips, only the outline
                kf = N.new("ShaderNodeMix"); kf.data_type = "RGBA"; L.new(fa.outputs["Fac"], kf.inputs[0]); L.new(out, kf.inputs[6]); kf.inputs[7].default_value = (.003, .003, .003, 1); out = kf.outputs[2]
                for s, v_ in (("Specular IOR Level", .5), ("Coat Weight", .05)): mz = N.new("ShaderNodeMapRange"); mz.inputs[3].default_value = v_; mz.inputs[4].default_value = 0; L.new(fa.outputs["Fac"], mz.inputs[0]); L.new(mz.outputs[0], B.inputs[s])
            L.new(out, bc)
            for s in ("Metallic", "Roughness"):
                for k in list(B.inputs[s].links): L.remove(k)
            B.inputs["Metallic"].default_value = 0; B.inputs["Coat Weight"].default_value = .05; B.inputs["Coat Roughness"].default_value = .4; wet = N.new("ShaderNodeMapRange"); wet.inputs[1].default_value = .66; wet.inputs[2].default_value = .90; wet.inputs[3].default_value = .88; wet.inputs[4].default_value = (.52 if root["kind"] not in BLACK_HAIR else .34) + (.30 if DRY else 0); L.new(sp.outputs[2], wet.inputs[0]); L.new(wet.outputs[0], B.inputs["Roughness"])      # wet hair and shoulders
            if edge:
                lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .30; pw = N.new("ShaderNodeMath"); pw.operation = "MULTIPLY"; L.new(lw.outputs["Facing"], pw.inputs[0]); L.new(f.outputs[0], pw.inputs[1]); q = N.new("ShaderNodeMath"); q.operation = "MULTIPLY"; q.inputs[1].default_value = edge; L.new(pw.outputs[0], q.inputs[0]); mc = max(col); B.inputs["Emission Color"].default_value = (*(c / mc for c in col), 1); L.new(q.outputs[0], B.inputs["Emission Strength"])
            CF.clean(m)      # 28 Dec 2026: no black patches where arm and body touch (the model's own fold picture points the wrong way there)


def mirror_twin(root, colour, strength, coll=None):
    """a copy that only the wet ground sees: the man's own shape and colour in the mirror of the path, a little brighter than he is"""
    b = bpy.data.objects[root.name + "_body"]; o = bpy.data.objects.new(root.name + "_mirror", b.data); (coll or bpy.context.scene.collection).objects.link(o); o.parent = root; o.scale = b.scale * .985; b.visible_glossy = False; m = bpy.data.materials.new("PPL_mirror_" + root.name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); e = N.new("ShaderNodeEmission"); e.inputs[0].default_value = (*colour, 1); e.inputs[1].default_value = strength; q = N.new("ShaderNodeOutputMaterial")
    # PC, 26 Dec: the copy stands inside the man, and the lower half of his own head reflected it: gold hair under a dark top, like a cap. So it only shows to rays that start at the ground (under .22 m); for all others it isn't there
    g = N.new("ShaderNodeNewGeometry"); lp = N.new("ShaderNodeLightPath"); sc = N.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; L.new(g.outputs["Incoming"], sc.inputs[0]); L.new(lp.outputs["Ray Length"], sc.inputs["Scale"]); ad = N.new("ShaderNodeVectorMath"); L.new(g.outputs["Position"], ad.inputs[0]); L.new(sc.outputs[0], ad.inputs[1]); z = N.new("ShaderNodeSeparateXYZ"); L.new(ad.outputs[0], z.inputs[0])
    lt = N.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = .22; L.new(z.outputs[2], lt.inputs[0]); tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); L.new(lt.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], q.inputs[0])
    for sl in o.material_slots: sl.link = "OBJECT"; sl.material = m
    o.visible_camera = o.visible_diffuse = o.visible_shadow = o.visible_transmission = o.visible_volume_scatter = False; return o


def _strap(name, pts, mat, w=.032, t=.004, coll=None):
    V, F = [], []; P = [Vector(p) for p in pts]
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); side = d.cross(Vector((0, 1, 0)) if abs(d.y) < .8 else Vector((0, 0, 1))).normalized(); nn = side.cross(d); b = len(V); V += [tuple(p + side * sx * w / 2 + nn * sy * t / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        if i: F += [(b - 4 + k, b - 4 + (k + 1) % 4, b + (k + 1) % 4, b + k) for k in range(4)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); o = bpy.data.objects.new(name, me); (coll or bpy.context.scene.collection).objects.link(o); me.materials.append(mat); return o


def smooth(pts, n=8):
    P = [Vector(p) for p in pts]; out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for k in range(n): t = k / n; out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-1]]


def rifle(root, top=(.128, -.100, 1.045), butt=(.092, -.128, .398), shoulder=(.105, .815), coll=None):
    """places as shares of the man's height, on his right side; muzzle up, trigger to the outside"""
    h = root["height"]; s = -1 if root["mirror"] else 1; o = bpy.data.objects.new(root.name + "_rifle", load("rifle")); (coll or bpy.context.scene.collection).objects.link(o); a, b = Vector((top[0] * s, top[1], top[2])) * h, Vector((butt[0] * s, butt[1], butt[2])) * h; bb = [Vector(c) for c in o.bound_box]; ln = max(c.x for c in bb) - min(c.x for c in bb); k = (a - b).length / ln
    x = (b - a).normalized(); ra = math.radians(58); y = Vector((-math.cos(ra), -s * math.sin(ra), 0)); y = (y - x * y.dot(x)).normalized(); z = x.cross(y); zc = (max(c.z for c in bb) + min(c.z for c in bb)) / 2; o.parent = root; o.matrix_basis = Matrix.Translation((a + b) / 2) @ Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Scale(k, 4) @ Matrix.Translation((0, 0, -zc))
    for sl in o.material_slots:      # old dark wood, not orange
        m = bpy.data.materials.get("PPL_rifle")
        if not m:
            m = sl.material.copy(); m.name = "PPL_rifle"; N, L = m.node_tree.nodes, m.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); bc = B.inputs["Base Color"]; hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = .55; hs.inputs["Value"].default_value = .60
            if bc.links: L.new(bc.links[0].from_socket, hs.inputs["Color"]); L.new(hs.outputs[0], bc)
        sl.link = "OBJECT"; sl.material = m
    m = bpy.data.materials.get("PPL_sling")
    if not m: m = bpy.data.materials.new("PPL_sling"); m.use_nodes = True; B = m.node_tree.nodes["Principled BSDF"]; B.inputs["Base Color"].default_value = (.045, .045, .036, 1); B.inputs["Roughness"].default_value = .8
    sx, sz = shoulder[0] * s * h, shoulder[1] * h; d = b - a; q = _strap(root.name + "_sling", smooth([a + d * .22, (sx, -.055 * h, sz + .012 * h), (sx, .005 * h, sz + .022 * h), (sx, .060 * h, sz - .015 * h), (sx * 1.05, .082 * h, sz - .10 * h), (sx * 1.35, .045 * h, sz - .24 * h), a + d * .80]), m, coll=coll); q.parent = root; return o


def rope(root, at=(.004, -.083, .524), r=(.043, .030), turns=4, coll=None, shine=True):
    """a few turns of thin rope round the crossed wrists of elder-white-dhoti (his hands were tied that night: his own account, Rediff 30 Jul 2001, and 2 witnesses in court); all sizes are shares of the height
    shine: deep red like Veerappan himself, wet and glowing (user, 25 Dec: "Make the tied rope shine and match the color of rope to Veerappan's model color")"""
    h = root["height"]; m = bpy.data.materials.get("PPL_rope_red" if shine else "PPL_rope")
    if not m and shine: m = bpy.data.materials.new("PPL_rope_red"); m.use_nodes = True; B = m.node_tree.nodes["Principled BSDF"]; B.inputs["Base Color"].default_value = (.30, .009, .008, 1); B.inputs["Roughness"].default_value = .24; B.inputs["Coat Weight"].default_value = .8; B.inputs["Coat Roughness"].default_value = .08; B.inputs["Emission Color"].default_value = (1.0, .030, .022, 1); B.inputs["Emission Strength"].default_value = .035
    if not m: m = bpy.data.materials.new("PPL_rope"); m.use_nodes = True; B = m.node_tree.nodes["Principled BSDF"]; B.inputs["Base Color"].default_value = (.20, .15, .09, 1); B.inputs["Roughness"].default_value = .9
    c = Vector(at) * h; cu = bpy.data.curves.new(root.name + "_rope", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .0030; cu.bevel_resolution = 2; n = 96 * turns; ring = []
    for i in range(n + 1): w = i / 96 * 6.2832; ring.append(c + Vector((r[0] * h * math.cos(w) * (1 + .05 * math.sin(2.3 * w)), r[1] * h * math.sin(w) * (1 + .06 * math.sin(1.7 * w + 1)), (i / n - .5) * .040 + .009 * math.cos(w) + .005 * math.sin(w * .5 + .6))))
    kn = c + Vector((.012 * h, -(r[1] + .006) * h, .002)); knot = smooth([kn + Vector(v) * h for v in ((-.010, .002, .006), (.002, -.006, .009), (.009, -.004, -.002), (-.002, -.009, -.007), (-.008, -.002, .001), (.004, -.007, .003), (.006, -.004, -.012))], 14)
    end = lambda sx, ln: smooth([kn, kn + Vector((sx * .008, -.006, -.018)) * h, kn + Vector((sx * .013, -.004, -.4 * ln)) * h, kn + Vector((sx * .010, -.006, -ln)) * h], 26)
    for path in (ring, knot, end(1, .066), end(-1, .043)):      # a real rope: 3 strands twisted round each other, a knot at the back, 2 loose ends
        far, L_ = 0.0, []
        for a, b in zip(path, path[1:] + path[-1:]): L_.append(far); far += (b - a).length
        for k in range(3):
            sp = cu.splines.new("POLY"); sp.points.add(len(path) - 1)
            for i, q in enumerate(path): d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized(); u = d.cross(Vector((0, 0, 1)) if abs(d.z) < .8 else Vector((1, 0, 0))).normalized(); v = d.cross(u); w = L_[i] / .021 * 6.2832 + k * 2.0944; sp.points[i].co = (*(q + (u * math.cos(w) + v * math.sin(w)) * .0031), 1)
    o = bpy.data.objects.new(root.name + "_rope", cu); (coll or bpy.context.scene.collection).objects.link(o); cu.materials.append(m); o.parent = root
    if shine: l = bpy.data.lights.new(root.name + "_ropelight", "POINT"); l.color = (1.0, .06, .045); l.energy = .07; l.shadow_soft_size = .03; q = bpy.data.objects.new(root.name + "_ropelight", l); (coll or bpy.context.scene.collection).objects.link(q); q.parent = root; q.location = c + Vector((0, -.075, .01))      # a breath of its red on the hands and the shirt
    return o
