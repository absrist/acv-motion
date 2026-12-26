"""Helpers for small rooms (from rooms_v1.py, 26 Dec 2026): pic = a picture on a sheet, sheet = a bent sheet with UVs, day_window = a pale window, shade = an enamel lamp shade, B_ = boxes.
  from roomkit6 import *      (after env FB1_FRAMES is set and C.reset() has run: call mats() once for the woods and metals)"""
import os
from kit6 import *
TX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex")
B_ = lambda n, it, m, r=.005: Y.boxes("ACV_rm_" + n, it, m, r)


def mats():
    """wood along x, y, z, iron, steel"""
    return [Y.grain_wood(f"ACV_rm_wood_{a}", "#241d17", "#5d5042", a, rough=(.35, .62)) for a in "xyz"] + [solid("ACV_rm_iron", "#1b201f", .45, .5), solid("ACV_rm_steel", "#8d9492", .24, 1.0)]


def pic(name, file, rough=.6, coat=0.0, crough=.15, bump=0.0, lift=1.0):
    """a picture on a sheet with its own UVs"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = crough; t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TX, file)); t.extension = "EXTEND"; L.new(t.outputs[0], b.inputs["Base Color"])
    if bump: n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 900; tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], n.inputs["Vector"]); q = N.new("ShaderNodeBump"); q.inputs["Strength"].default_value = bump; q.inputs["Distance"].default_value = .0006; L.new(n.outputs[0], q.inputs["Height"]); L.new(q.outputs[0], b.inputs["Normal"])
    return m


def sheet(name, f, mat, nx=2, ny=2, uv=lambda u, v: (u, v), thick=0.0, smooth=True):
    """a bent sheet: f(u, v) -> place; u to the right, v up"""
    V = [tuple(f(i / (nx - 1), j / (ny - 1))) for j in range(ny) for i in range(nx)]; F = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]; me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(mat); l = me.uv_layers.new(name="UVMap").data; UV = [uv(i / (nx - 1), j / (ny - 1)) for j in range(ny) for i in range(nx)]
    for p in me.polygons:
        p.use_smooth = smooth
        for li, vi in zip(p.loop_indices, p.vertices): l[li].uv = UV[vi]
    o = bpy.data.objects.new(name, me); C.col().objects.link(o)
    if thick: so = o.modifiers.new("t", "SOLIDIFY"); so.thickness = thick; so.offset = 0
    return o


def day_window(strength, size, loc, colour=(.80, .93, .92), name="ACV_day_window"):
    """a pale window as a light you can see: brighter in its middle. Returns its strength node"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o = N.new("ShaderNodeOutputMaterial"); em = N.new("ShaderNodeEmission"); em.inputs[0].default_value = (*colour, 1); L.new(em.outputs[0], o.inputs[0]); tc = N.new("ShaderNodeTexCoord"); d = N.new("ShaderNodeVectorMath"); d.operation = "DISTANCE"; d.inputs[1].default_value = (.12, 0, .10); L.new(tc.outputs["Object"], d.inputs[0]); r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; r.inputs[1].default_value = 0; r.inputs[2].default_value = max(size) * .75; r.inputs[3].default_value = 1; r.inputs[4].default_value = .35; L.new(d.outputs["Value"], r.inputs[0]); q = N.new("ShaderNodeMath"); q.operation = "MULTIPLY"; q.inputs[1].default_value = strength; L.new(r.outputs[0], q.inputs[0]); L.new(q.outputs[0], em.inputs[1]); w, h = size; p = sheet(name, lambda u, v: ((u - .5) * w, 0, (v - .5) * h), m); p.location = loc; return q


def shade(loc, r=.10, tilt=0.0, col="#2f4a45", name="ACV_rm_shade"):      # an enamel lamp shade
    s = K.lathe(name, [(.18 * r, 1.15 * r), (.20 * r, .85 * r), (.42 * r, .70 * r), (.88 * r, .20 * r), (r, -.05 * r), (.985 * r, -.07 * r), (.84 * r, .16 * r), (.40 * r, .62 * r), (.18 * r, .76 * r)], solid(name, col, .25), 48); s.location = loc; s.rotation_mode = "XYZ"; s.rotation_euler = (tilt, 0, 0); return s
