"""Shared pieces for the Chapter II scenes built on the Mac (telephone, covered statue, elephant trick), 2026-12-23.
Sits on flashback/fb1_common.py (the ambulance road recipe). FB1_RES / FB1_FRAMES / FB1_GLOSS work as there.
    import ch02_mac_common as K; C, FB, AV, RC = K.C, K.FB, K.AV, K.RC"""
import bpy, bmesh, math, os, random, sys
import numpy as np
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(VEER, "flashback"))
_argv = sys.argv; sys.argv = [a for a in sys.argv if a != "--"] if "--" not in sys.argv else sys.argv[:sys.argv.index("--")]
import fb1_common as C
sys.argv = _argv
FB, AV, RC, ms = C.FB, C.AV, C.RC, C.ms
lin, solid, emit = AV.lin, AV.solid, AV.emit
TEX = os.path.expanduser("~/Documents/ACV-CLAUDE-Tools/blender-assets/polyhaven/textures") if os.name != "nt" else r"C:/Users/ACV/Documents/ACV-CLAUDE-Tools/blender-assets/polyhaven/textures"
FRAMES = int(os.environ.get("FB1_FRAMES", "384"))
SODIUM, CYAN, MOON = RC.SODIUM, RC.CYAN, RC.MOON


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return (a + [None, None, None, None])[:4]                  # out.blend, still.png, samples, frame


def photo_grey(name, stem, dark, light, rough, scale, coat=0.0, coat_r=0.1, nstr=0.6, rot=None):
    """a scan's light and shade only, laid between two greys (from chapter1/build_cassette_v1.py), box projected in metres"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3
    if rot: mp.inputs["Rotation"].default_value = rot
    L.new(tc.outputs["Object"], mp.inputs["Vector"])

    def img(kind, nc):
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, f"{stem}_{kind}_2k.jpg"), check_existing=True)
        if nc: t.image.colorspace_settings.name = "Non-Color"
        t.projection = "BOX"; t.projection_blend = 0.2; L.new(mp.outputs["Vector"], t.inputs["Vector"]); return t
    bw = N.new("ShaderNodeRGBToBW"); L.new(img("diff", False).outputs["Color"], bw.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Max"].default_value = 0.35; L.new(bw.outputs[0], mr.inputs["Value"])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*lin(dark), 1); mix.inputs[7].default_value = (*lin(light), 1)
    L.new(mr.outputs["Result"], mix.inputs[0]); L.new(mix.outputs[2], b.inputs["Base Color"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = rough
    L.new(img("rough", True).outputs["Color"], rr.inputs["Value"]); L.new(rr.outputs["Result"], b.inputs["Roughness"])
    nm = N.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = nstr
    L.new(img("nor_gl", True).outputs["Color"], nm.inputs["Color"]); L.new(nm.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = coat_r
    return m


def grain(m, scale=900.0, strength=0.12, dist=0.0002, rough=0.08):
    """a fine moulded grain on a plain material, so it never reads as flat colour"""
    N, L = m.node_tree.nodes, m.node_tree.links; B = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 3
    L.new(tc.outputs["Object"], n.inputs["Vector"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength; bp.inputs["Distance"].default_value = dist
    L.new(n.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], B.inputs["Normal"])
    n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = scale / 60; n2.inputs["Detail"].default_value = 5; L.new(tc.outputs["Object"], n2.inputs["Vector"])
    r0 = B.inputs["Roughness"].default_value; mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.3; mr.inputs["From Max"].default_value = 0.7
    mr.inputs["To Min"].default_value = max(0.05, r0 - rough); mr.inputs["To Max"].default_value = r0 + rough
    L.new(n2.outputs["Fac"], mr.inputs["Value"]); L.new(mr.outputs[0], B.inputs["Roughness"])
    return m


def stain(m, speck=(140.0, 0.45), blot=(1.3, 0.45), streak=0.0):
    """stone that isn't flat: dark specks, damp blotches and (streak) rain marks running down, multiplied over the colour it has"""
    N, L = m.node_tree.nodes, m.node_tree.links; B = next(n for n in N if n.type == "BSDF_PRINCIPLED"); tc = N.new("ShaderNodeTexCoord"); g = N.new("ShaderNodeNewGeometry")
    src = B.inputs["Base Color"].links[0].from_socket if B.inputs["Base Color"].links else None; base = tuple(B.inputs["Base Color"].default_value)
    for (sc_, amt), lo, hi, sq in ((speck, 0.38, 0.52, (1, 1, 1)), (blot, 0.35, 0.65, (1, 1, 1)), ((2.4, streak), 0.42, 0.62, (3.0, 3.0, 0.22))):
        if not amt: continue
        mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = sq; L.new(g.outputs["Position"], mp.inputs["Vector"])
        n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = sc_; n.inputs["Detail"].default_value = 6; L.new(mp.outputs[0], n.inputs["Vector"])
        r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = lo; r.inputs["From Max"].default_value = hi; r.inputs["To Min"].default_value = 1 - amt; r.inputs["To Max"].default_value = 1.0; L.new(n.outputs["Fac"], r.inputs["Value"])
        c = N.new("ShaderNodeCombineColor"); [L.new(r.outputs[0], c.inputs[i]) for i in range(3)]
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0; mx.inputs[6].default_value = base
        if src: L.new(src, mx.inputs[6])
        L.new(c.outputs[0], mx.inputs[7]); src = mx.outputs[2]
    L.new(src, B.inputs["Base Color"]); return m


def mesh(name, verts, faces, mats, smooth=True, bevel=0.0, seg=2, ang=35):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces)
    for m_ in (mats if isinstance(mats, (list, tuple)) else [mats]): me.materials.append(m_)
    me.validate(); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); C.col().objects.link(ob)
    if bevel: FB.bevel(ob, bevel, seg, ang)
    return ob


def extrude_x(name, prof, w, mat, bevel=0.0, seg=3):
    """a closed (y, z) outline, width w along x, centred"""
    n = len(prof); v = [(-w / 2, y, z) for y, z in prof] + [(w / 2, y, z) for y, z in prof]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return mesh(name, v, f, mat, bevel=bevel, seg=seg)


def lathe(name, prof, mat, seg=40, bevel=0.0):
    """(r, z) profile turned round z; open ends"""
    v, f = [], []; k = len(prof)
    for i in range(seg):
        a = 2 * math.pi * i / seg; v += [(math.cos(a) * r, math.sin(a) * r, z) for r, z in prof]
    for i in range(seg):
        j = (i + 1) % seg; f += [(i * k + t, j * k + t, j * k + t + 1, i * k + t + 1) for t in range(k - 1)]
    return mesh(name, v, f, mat, bevel=bevel)


def tube(name, pts, r, mat, res=2, cyclic=False, kind="POLY"):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = res; cu.materials.append(mat); cu.use_fill_caps = True
    s = cu.splines.new(kind); s.points.add(len(pts) - 1)
    for p, c in zip(s.points, pts): p.co = (*c, 1)
    s.use_cyclic_u = cyclic; s.use_smooth = True
    if kind == "NURBS": s.order_u = 4; s.use_endpoint_u = True
    ob = bpy.data.objects.new(name, cu); C.col().objects.link(ob); return ob


def group(name, objs, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    e = bpy.data.objects.new(name, None); C.col().objects.link(e)
    for o in objs: o.parent = e
    e.location = loc; e.rotation_euler = tuple(math.radians(a) for a in rot); e.scale = (scale,) * 3
    return e


def lamp(name, kind, loc, energy, color, target=None, **k):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
    for a, v in k.items(): setattr(d, a, v)
    o = bpy.data.objects.new(name, d); C.col().objects.link(o); o.location = loc
    if target is not None: o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def haze(c, size, dens, aniso=0.6):
    hz = bpy.data.materials.new("ACV_beam_haze"); hz.use_nodes = True; N, L = hz.node_tree.nodes, hz.node_tree.links
    N.remove(N["Principled BSDF"]); pv = N.new("ShaderNodeVolumePrincipled"); pv.inputs["Density"].default_value = dens
    pv.inputs["Anisotropy"].default_value = aniso; pv.inputs["Color"].default_value = (0.9, 0.9, 0.9, 1); L.new(pv.outputs[0], N["Material Output"].inputs["Volume"])
    hb = C.box("ACV_beam_haze", c, size, hz, 0.0); hb.visible_shadow = False; return hb


def finish(out, still, samples, frame, exposure=1.0, log=print):
    """save, then render `frame` (or "start,end" as two stills with _start/_end names)"""
    C.finish(out, None, int(samples or 96), exposure, log)
    if not still: return
    sc = bpy.context.scene; gdev = "METAL" if sys.platform == "darwin" else "OPTIX"
    cp = bpy.context.preferences.addons["cycles"].preferences; cp.compute_device_type = gdev; cp.get_devices()
    for d in cp.devices: d.use = d.type == gdev
    sc.cycles.device = "GPU"; sc.render.image_settings.color_depth = "8"
    import time
    for f in str(frame or "start,end").split(","):
        n = {"start": 1, "end": sc.frame_end}.get(f) or int(f)
        sc.frame_set(n); p = still if len(str(frame or "start,end").split(",")) == 1 else still.replace(".png", f"_{f}.png")
        sc.render.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); log("RENDERED", p, "%.1f s" % (time.time() - t))
